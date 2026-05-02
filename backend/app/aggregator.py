import asyncio
import json
import hashlib
import math
import re
import unicodedata
import redis.asyncio as aioredis

from app.config import settings
from app.models.listing import SearchFilters, Listing, SearchResult
from app.scrapers.standvirtual import StandVirtualScraper
from app.scrapers.olx import OlxScraper
from app.scrapers.custojusto import CustoJustoScraper
from app.scrapers.piscapisca import PiscaPiscaScraper

SCRAPERS = [
    StandVirtualScraper(),
    OlxScraper(),
    CustoJustoScraper(),
    PiscaPiscaScraper(),
]

DEFAULT_PAGE_SIZE = 24
MAX_PAGE_SIZE = 100

# Cache version — bump to invalidate old entries when the aggregate schema changes.
CACHE_VERSION = "v3"

# Dedup tunables
KM_TOLERANCE = 1500            # both listings have km → must be within this delta
TITLE_OVERLAP_RATIO = 0.6      # one or both km missing → require token Jaccard ≥ this
TITLE_OVERLAP_MIN = 3          # ...AND at least this many shared tokens

_INF = float("inf")

# Stopwords that don't differentiate listings
_TITLE_STOPWORDS = {
    "para", "com", "sem", "muito", "bem", "novo", "nova", "novos",
    "carro", "carros", "venda", "vende", "vendo", "como", "mais", "melhor",
    "preco", "preço", "negociavel", "negociável", "estado", "estado-",
    "impecavel", "impecável", "anos", "ano", "kms", "km", "cv", "cilindrada",
    "auto", "automatico", "automático", "manual",
    "diesel", "gasolina", "hibrido", "híbrido", "eletrico", "elétrico", "gpl",
    "garantia", "ficha", "completa", "todos", "extras", "full", "novo!",
}


def _normalize_title_tokens(title: str) -> set[str]:
    """Lowercase, strip accents+punct, drop short words and stopwords."""
    if not title:
        return set()
    title = unicodedata.normalize("NFKD", title)
    title = "".join(c for c in title if not unicodedata.combining(c))
    title = title.lower()
    title = re.sub(r"[^\w\s]", " ", title)
    return {t for t in title.split() if len(t) >= 3 and t not in _TITLE_STOPWORDS}


def _are_duplicates(a: dict, b: dict) -> bool:
    """Two listings are the same car when:
    - preco and ano are identical (mandatory), AND
    - if both have km: km within KM_TOLERANCE
    - else (km missing on at least one): titles share enough distinctive tokens
    """
    if a["preco"] != b["preco"] or a["ano"] != b["ano"]:
        return False

    a_km, b_km = a.get("km"), b.get("km")
    if a_km is not None and b_km is not None:
        return abs(a_km - b_km) <= KM_TOLERANCE

    ta = _normalize_title_tokens(a.get("titulo", ""))
    tb = _normalize_title_tokens(b.get("titulo", ""))
    if not ta or not tb:
        return False
    shared = ta & tb
    if len(shared) < TITLE_OVERLAP_MIN:
        return False
    return len(shared) / min(len(ta), len(tb)) >= TITLE_OVERLAP_RATIO


def _cluster_group(items: list[dict]) -> list[list[dict]]:
    """Greedy clustering within a (preco, ano) group, splitting into duplicate clusters."""
    clusters: list[list[dict]] = []
    remaining = items[:]
    while remaining:
        seed = remaining.pop(0)
        cluster = [seed]
        leftover = []
        for cand in remaining:
            if _are_duplicates(seed, cand):
                cluster.append(cand)
            else:
                leftover.append(cand)
        clusters.append(cluster)
        remaining = leftover
    return clusters


def _merge_cluster(cluster: list[dict]) -> tuple[list[dict], int]:
    """Convert one cluster into emitted listings + removed count.
    Same-fonte items don't merge (probably distinct listings sharing specs)."""
    if len(cluster) == 1:
        return cluster, 0

    by_fonte: dict[str, list[dict]] = {}
    for it in cluster:
        by_fonte.setdefault(it["fonte"], []).append(it)

    if len(by_fonte) == 1:
        return cluster, 0

    per_fonte_cheapest = sorted(
        (sorted(g, key=lambda l: l["preco"])[0] for g in by_fonte.values()),
        key=lambda l: (l["preco"], l["fonte"]),
    )
    primary = {
        **per_fonte_cheapest[0],
        "duplicados": [
            {"fonte": l["fonte"], "url": l["url"], "preco": l["preco"]}
            for l in per_fonte_cheapest[1:]
        ],
    }
    removed = len(per_fonte_cheapest) - 1

    out = [primary]
    for fonte_group in by_fonte.values():
        out.extend(sorted(fonte_group, key=lambda l: l["preco"])[1:])
    return out, removed


def _dedupe(listings: list[dict]) -> tuple[list[dict], int]:
    """Group by (preco, ano), then cluster within groups by km/title proximity."""
    groups: dict[tuple, list[dict]] = {}
    standalone: list[dict] = []

    for l in listings:
        if l.get("preco") is None or l.get("ano") is None:
            standalone.append(l)
            continue
        groups.setdefault((l["preco"], l["ano"]), []).append(l)

    deduped: list[dict] = []
    removed = 0

    for items in groups.values():
        if len(items) == 1:
            deduped.append(items[0])
            continue
        for cluster in _cluster_group(items):
            merged, dropped = _merge_cluster(cluster)
            deduped.extend(merged)
            removed += dropped

    deduped.extend(standalone)
    return deduped, removed


def _cache_key(filters: SearchFilters, fontes: list[str] | None) -> str:
    payload = {
        "filters": json.loads(filters.model_dump_json()),
        "fontes": sorted(fontes) if fontes else None,
    }
    data = json.dumps(payload, sort_keys=True)
    return f"search:{CACHE_VERSION}:{hashlib.md5(data.encode()).hexdigest()}"


async def _aggregate(filters: SearchFilters, fontes: list[str] | None) -> dict:
    """Corre os scrapers, junta resultados, faz dedup cross-site e cacheia.
    Paginação/ordenação são aplicadas em cima do cache, não re-fazem scraping."""
    redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    key = _cache_key(filters, fontes)
    cached = await redis.get(key)
    if cached:
        await redis.aclose()
        return json.loads(cached)

    scrapers = SCRAPERS
    if fontes:
        scrapers = [s for s in SCRAPERS if s.nome in fontes]

    tasks = [scraper.search(filters) for scraper in scrapers]
    results: list[SearchResult] = await asyncio.gather(*tasks, return_exceptions=False)

    raw_listings: list[Listing] = []
    erros: dict[str, str] = {}

    for result in results:
        if result.erro:
            print(f"[ERRO] {result.fonte}: {result.erro}")
            erros[result.fonte] = result.erro
        else:
            raw_listings.extend(result.listings)

    raw_dicts = [l.model_dump() for l in raw_listings]
    deduped, removed = _dedupe(raw_dicts)
    print(f"[DEDUP] bruto={len(raw_dicts)} unicos={len(deduped)} removidos={removed}")

    aggregate = {
        "listings": deduped,
        "total": len(deduped),
        "total_bruto": len(raw_dicts),
        "total_duplicados_removidos": removed,
        "por_fonte": {r.fonte: r.total for r in results},
        "erros": erros,
    }

    ttl = settings.cache_ttl if not erros else 60
    await redis.setex(key, ttl, json.dumps(aggregate))
    await redis.aclose()

    return aggregate


def _sort_listings(listings: list[dict], sort: str) -> list[dict]:
    if sort == "preco_desc":
        return sorted(listings, key=lambda l: l["preco"] if l["preco"] is not None else -_INF, reverse=True)
    if sort == "ano_desc":
        return sorted(listings, key=lambda l: l["ano"] if l["ano"] is not None else -_INF, reverse=True)
    if sort == "km_asc":
        return sorted(listings, key=lambda l: l["km"] if l["km"] is not None else _INF)
    return sorted(listings, key=lambda l: l["preco"] if l["preco"] is not None else _INF)


async def search_all(
    filters: SearchFilters,
    fontes: list[str] | None = None,
    page: int = 1,
    page_size: int = DEFAULT_PAGE_SIZE,
    sort: str = "preco_asc",
) -> dict:
    page = max(1, page)
    page_size = max(1, min(page_size, MAX_PAGE_SIZE))

    aggregate = await _aggregate(filters, fontes)
    listings = _sort_listings(aggregate["listings"], sort)

    total = aggregate["total"]
    total_pages = max(1, math.ceil(total / page_size)) if total else 0
    start = (page - 1) * page_size
    end = start + page_size

    return {
        "listings": listings[start:end],
        "total": total,
        "total_bruto": aggregate.get("total_bruto", total),
        "total_duplicados_removidos": aggregate.get("total_duplicados_removidos", 0),
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "sort": sort,
        "por_fonte": aggregate["por_fonte"],
        "erros": aggregate["erros"],
    }
