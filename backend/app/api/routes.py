import json
import httpx
import redis.asyncio as aioredis
from bs4 import BeautifulSoup
from curl_cffi.requests import AsyncSession
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import Response
from app.config import settings
from app.models.listing import SearchFilters
from app.aggregator import search_all
from app.scrapers.standvirtual import MARCA_SLUGS as SV_MARCA_SLUGS

router = APIRouter()

MARCAS = [
    "Abarth", "Alfa Romeo", "Audi", "BMW", "Chevrolet", "Chrysler", "Citroën",
    "Cupra", "Dacia", "DS", "Ferrari", "Fiat", "Ford", "Honda", "Hyundai",
    "Jaguar", "Jeep", "Kia", "Lamborghini", "Land Rover", "Lexus", "Maserati",
    "Mazda", "Mercedes-Benz", "Mini", "Mitsubishi", "Nissan", "Opel", "Peugeot",
    "Porsche", "Renault", "SEAT", "Skoda", "Smart", "Subaru", "Suzuki",
    "Tesla", "Toyota", "Volkswagen", "Volvo",
]


@router.post("/search")
async def search(
    filters: SearchFilters,
    fontes: list[str] | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=24, ge=1, le=100),
    sort: str = Query(default="preco_asc"),
):
    return await search_all(filters, fontes, page=page, page_size=page_size, sort=sort)


@router.get("/marcas")
async def get_marcas():
    return {"marcas": MARCAS}


_MODELOS_TTL = 86400  # 24h — listas de modelos mudam raramente


def _extract_sv_models(html: str) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    tag = soup.find("script", {"id": "__NEXT_DATA__"})
    if not tag:
        return []
    try:
        data = json.loads(tag.string)
        urql = data["props"]["pageProps"]["urqlState"]
    except Exception:
        return []

    def find_models(obj):
        if isinstance(obj, dict):
            if obj.get("name") == "models" and isinstance(obj.get("links"), list):
                return obj["links"]
            for v in obj.values():
                r = find_models(v)
                if r is not None:
                    return r
        elif isinstance(obj, list):
            for v in obj:
                r = find_models(v)
                if r is not None:
                    return r
        return None

    for entry in urql.values():
        if not isinstance(entry, dict):
            continue
        raw = entry.get("data")
        if not isinstance(raw, str) or '"name":"models"' not in raw:
            continue
        try:
            inner = json.loads(raw)
        except Exception:
            continue
        links = find_models(inner)
        if links:
            return [l.get("title", "") for l in links if l.get("title")]
    return []


def _strip_marca_prefix(titulo: str, marca: str) -> str:
    if titulo.lower().startswith(marca.lower() + " "):
        return titulo[len(marca) + 1:].strip()
    return titulo.strip()


@router.get("/modelos")
async def get_modelos(marca: str):
    if marca not in MARCAS:
        raise HTTPException(status_code=404, detail="marca desconhecida")
    # SV não tem todas as marcas no mapping; cair para slug derivado quando faltar
    slug = SV_MARCA_SLUGS.get(marca, marca.lower().replace(" ", "-"))

    redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    cache_key = f"modelos:{slug}"
    cached = await redis.get(cache_key)
    if cached:
        await redis.aclose()
        return {"marca": marca, "modelos": json.loads(cached)}

    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept-Language": "pt-PT,pt;q=0.9,en;q=0.8",
    }
    try:
        async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
            r = await client.get(f"https://www.standvirtual.com/carros/{slug}", headers=headers)
    except Exception as e:
        await redis.aclose()
        raise HTTPException(status_code=502, detail=str(e))

    if r.status_code != 200:
        await redis.aclose()
        raise HTTPException(status_code=r.status_code, detail="falha a obter modelos")

    modelos_raw = _extract_sv_models(r.text)
    modelos = list(dict.fromkeys(_strip_marca_prefix(m, marca) for m in modelos_raw if m))
    await redis.setex(cache_key, _MODELOS_TTL, json.dumps(modelos))
    await redis.aclose()
    return {"marca": marca, "modelos": modelos}


@router.get("/fontes")
async def get_fontes():
    return {
        "fontes": [
            {"id": "standvirtual", "nome": "StandVirtual", "url": "https://www.standvirtual.com"},
            {"id": "olx", "nome": "OLX", "url": "https://www.olx.pt"},
            {"id": "custojusto", "nome": "CustoJusto", "url": "https://www.custojusto.pt"},
            {"id": "piscapisca", "nome": "Pisca Pisca", "url": "https://www.piscapisca.pt"},
        ]
    }


@router.get("/health")
async def health():
    return {"status": "ok"}


# Hosts cujos servidores de imagens exigem Referer da própria origem (hotlink protection)
_IMG_PROXY_REFERERS = {
    "static.piscapisca.pt": "https://www.piscapisca.pt/",
}


@router.get("/img-proxy")
async def img_proxy(url: str):
    parsed_host = url.split("/")[2] if url.startswith("https://") and "/" in url[8:] else ""
    if parsed_host not in _IMG_PROXY_REFERERS:
        raise HTTPException(status_code=400, detail="host não permitido")

    headers = {
        "Referer": _IMG_PROXY_REFERERS[parsed_host],
        "Accept": "image/avif,image/webp,image/png,image/svg+xml,image/*;q=0.8,*/*;q=0.5",
    }
    try:
        async with AsyncSession() as session:
            r = await session.get(url, impersonate="chrome120", timeout=15, headers=headers)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

    if r.status_code != 200:
        raise HTTPException(status_code=r.status_code, detail="upstream error")
    return Response(
        content=r.content,
        media_type=r.headers.get("content-type", "image/jpeg"),
        headers={"Cache-Control": "public, max-age=86400"},
    )
