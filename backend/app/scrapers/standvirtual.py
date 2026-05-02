import re
import json
import math
import asyncio
import httpx
from typing import Iterable
from bs4 import BeautifulSoup
from app.config import settings
from app.scrapers.base import BaseScraper, normalize_key
from app.models.listing import SearchFilters, SearchResult, Listing

BASE_URL = "https://www.standvirtual.com/carros"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-PT,pt;q=0.9,en;q=0.8",
}

COMBUSTIVEL_MAP = {
    "gasolina": "petrol",
    "diesel": "diesel",
    "eletrico": "electric",
    "hibrido": "hybrid",
    "gpl": "lpg",
}

TRANSMISSAO_MAP = {
    "manual": "manual",
    "automatico": "automatic",
}

MARCA_SLUGS = {
    "Alfa Romeo": "alfa-romeo",
    "Audi": "audi",
    "BMW": "bmw",
    "Chevrolet": "chevrolet",
    "Citroën": "citroen",
    "Cupra": "cupra",
    "Dacia": "dacia",
    "DS": "ds-automobiles",
    "Ferrari": "ferrari",
    "Fiat": "fiat",
    "Ford": "ford",
    "Honda": "honda",
    "Hyundai": "hyundai",
    "Jaguar": "jaguar",
    "Jeep": "jeep",
    "Kia": "kia",
    "Land Rover": "land-rover",
    "Lexus": "lexus",
    "Mazda": "mazda",
    "Mercedes-Benz": "mercedes-benz",
    "Mini": "mini",
    "Mitsubishi": "mitsubishi",
    "Nissan": "nissan",
    "Opel": "opel",
    "Peugeot": "peugeot",
    "Porsche": "porsche",
    "Renault": "renault",
    "SEAT": "seat",
    "Skoda": "skoda",
    "Smart": "smart",
    "Subaru": "subaru",
    "Suzuki": "suzuki",
    "Tesla": "tesla",
    "Toyota": "toyota",
    "Volkswagen": "volkswagen",
    "Volvo": "volvo",
}


def _walk_total_counts(obj) -> Iterable[int]:
    """Yield todos os valores `totalCount` numéricos numa árvore JSON."""
    if isinstance(obj, dict):
        v = obj.get("totalCount")
        if isinstance(v, int):
            yield v
        for child in obj.values():
            yield from _walk_total_counts(child)
    elif isinstance(obj, list):
        for child in obj:
            yield from _walk_total_counts(child)


def _extract_total_count(html: str) -> int | None:
    """Lê o totalCount do __NEXT_DATA__ → urqlState (GraphQL canónico do StandVirtual).
    Mais durável que classes CSS auto-geradas (emotion hashes mudam entre deploys)."""
    soup = BeautifulSoup(html, "lxml")
    tag = soup.find("script", {"id": "__NEXT_DATA__"})
    if not tag or not tag.string:
        return None
    try:
        data = json.loads(tag.string)
        urql = data["props"]["pageProps"]["urqlState"]
    except Exception:
        return None

    # urqlState contém múltiplas queries (search, facets, etc).
    # A query de search tem o totalCount mais alto — facets só contam por opção.
    max_total = -1
    for entry in urql.values():
        if not isinstance(entry, dict):
            continue
        raw = entry.get("data")
        if not isinstance(raw, str):
            continue
        try:
            inner = json.loads(raw)
        except Exception:
            continue
        for n in _walk_total_counts(inner):
            if n > max_total:
                max_total = n
    return max_total if max_total >= 0 else None


class StandVirtualScraper(BaseScraper):
    nome = "standvirtual"

    async def search(self, filters: SearchFilters) -> SearchResult:
        url, params = self._build_url(filters)
        timeout = settings.scraper_request_timeout

        try:
            async with httpx.AsyncClient(
                timeout=timeout,
                follow_redirects=True,
                headers=HEADERS,
            ) as client:
                # 1. Página 1: parse listings + extrai total
                r1 = await client.get(url, params=[*params, ("page", "1")])
                if r1.status_code != 200:
                    return SearchResult(
                        listings=[],
                        total=0,
                        fonte=self.nome,
                        erro=f"page 1 status {r1.status_code}",
                    )

                page1 = self._parse_html(r1.text)
                total = _extract_total_count(r1.text)

                seen: set[str] = {l.id for l in page1}
                all_listings: list[Listing] = list(page1)

                # Sem total fiável OU já temos tudo numa página
                if total is None or total <= len(page1):
                    final_total = total if total is not None else len(all_listings)
                    print(f"[SV] url={url} pages=1 total={final_total} unique={len(all_listings)}")
                    return SearchResult(listings=all_listings, total=final_total, fonte=self.nome)

                # 2. Calcular páginas restantes
                per_page = max(1, len(page1))
                total_pages = math.ceil(total / per_page)
                total_pages = min(total_pages, settings.scraper_safety_max_pages)

                # 3. Buscar 2..total_pages com semáforo
                sem = asyncio.Semaphore(settings.scraper_max_concurrent_pages)

                async def fetch_page(p: int) -> list[Listing]:
                    async with sem:
                        try:
                            r = await client.get(url, params=[*params, ("page", str(p))])
                            if r.status_code == 200:
                                return self._parse_html(r.text)
                            print(f"[SV] page {p} status {r.status_code}")
                        except Exception as e:
                            print(f"[SV] page {p} error: {e}")
                    return []

                tasks = [fetch_page(p) for p in range(2, total_pages + 1)]
                page_results = await asyncio.gather(*tasks)

                for listings in page_results:
                    for l in listings:
                        if l.id not in seen:
                            seen.add(l.id)
                            all_listings.append(l)

                print(
                    f"[SV] url={url} pages={total_pages} upstream_total={total} "
                    f"unique={len(all_listings)}"
                )
                return SearchResult(
                    listings=all_listings,
                    total=len(all_listings),
                    fonte=self.nome,
                )
        except Exception as e:
            return SearchResult(listings=[], total=0, fonte=self.nome, erro=str(e))

    def _build_url(self, f: SearchFilters) -> tuple[str, list]:
        path = BASE_URL
        if f.marca:
            slug = MARCA_SLUGS.get(f.marca, f.marca.lower().replace(" ", "-"))
            path = f"{path}/{slug}"
            if f.modelo:
                model_slug = f.modelo.lower().replace(" ", "-")
                path = f"{path}/{model_slug}"
        if f.ano_min:
            path = f"{path}/desde-{f.ano_min}"

        params = []
        if f.preco_min:
            params.append(("search[filter_float_price:from]", str(f.preco_min)))
        if f.preco_max:
            params.append(("search[filter_float_price:to]", str(f.preco_max)))
        if f.ano_max:
            params.append(("search[filter_float_first_registration_year:to]", str(f.ano_max)))
        if f.km_min:
            params.append(("search[filter_float_mileage:from]", str(f.km_min)))
        if f.km_max:
            params.append(("search[filter_float_mileage:to]", str(f.km_max)))
        if f.combustivel:
            sv_fuel = COMBUSTIVEL_MAP.get(normalize_key(f.combustivel), f.combustivel)
            params.append(("search[filter_enum_fuel_type][0]", sv_fuel))
        if f.transmissao:
            sv_gear = TRANSMISSAO_MAP.get(normalize_key(f.transmissao), f.transmissao)
            params.append(("search[filter_enum_gearbox][0]", sv_gear))
        if f.segmento:
            params.append(("search[filter_enum_body_type][0]", f.segmento))
        if f.potencia_min:
            params.append(("search[filter_float_engine_power:from]", str(f.potencia_min)))
        if f.potencia_max:
            params.append(("search[filter_float_engine_power:to]", str(f.potencia_max)))

        return path, params

    def _parse_html(self, html: str) -> list[Listing]:
        soup = BeautifulSoup(html, "lxml")
        articles = soup.select("article")
        listings = []
        for art in articles:
            listing = self._parse_article(art)
            if listing:
                listings.append(listing)
        return listings

    def _parse_article(self, art) -> Listing | None:
        for tag in art.find_all("style"):
            tag.decompose()

        links = art.find_all("a", href=True)
        url = next((a["href"] for a in links if "anuncio" in a.get("href", "")), None)
        if not url:
            return None

        img = art.find("img")
        imagem = img.get("src") if img else None
        if imagem and ";s=" in imagem:
            imagem = imagem.split(";s=")[0] + ";s=640x480"

        texts = [t.strip() for t in art.stripped_strings if t.strip() and len(t.strip()) > 1]
        if not texts:
            return None

        titulo = texts[0]

        KEYS = {"mileage", "fuel_type", "gearbox", "first_registration_year"}
        kv: dict[str, str] = {}
        for i, t in enumerate(texts):
            if t in KEYS and i + 1 < len(texts):
                kv[t] = texts[i + 1]

        potencia = None
        for t in texts[:5]:
            m = re.search(r"(\d+)\s*cv", t, re.IGNORECASE)
            if m:
                potencia = f"{m.group(1)} cv"
                break

        mileage_idx = next((i for i, t in enumerate(texts) if t == "mileage"), len(texts))
        preco = None
        preco_texto = ""
        if "EUR" in texts:
            eur_idx = texts.index("EUR")
            if eur_idx > 0:
                digits = re.sub(r"[^\d]", "", texts[eur_idx - 1])
                if digits and 3 <= len(digits) <= 7:
                    preco = int(digits)
        if not preco:
            for t in texts[1:mileage_idx]:
                if any(x in t for x in ["cm3", "cv", "•", "km", "EUR", "Promovido"]):
                    continue
                digits = re.sub(r"[^\d]", "", t)
                if digits and 3 <= len(digits) <= 7:
                    preco = int(digits)
                    break
        if preco:
            preco_texto = f"{preco:,} €".replace(",", " ")

        km = self._parse_km(kv.get("mileage", ""))

        ano_str = kv.get("first_registration_year", "")
        ano = int(ano_str) if ano_str and ano_str.isdigit() else None

        localizacao = ""
        if ano_str in texts:
            idx = texts.index(ano_str)
            if idx + 1 < len(texts):
                cand = texts[idx + 1]
                if not any(kw in cand.lower() for kw in ["profissional", "particular", "topo", "promovido", "seguir", "ver "]):
                    localizacao = cand

        ad_id = url.split("ID")[-1].split(".")[0] if "ID" in url else url.split("/")[-1]

        return Listing(
            id=f"sv_{ad_id}",
            titulo=titulo,
            preco=preco,
            preco_texto=preco_texto,
            ano=ano,
            km=km,
            combustivel=kv.get("fuel_type"),
            transmissao=kv.get("gearbox"),
            potencia=potencia,
            localizacao=localizacao,
            imagem=imagem,
            url=url,
            fonte=self.nome,
        )
