import asyncio
import httpx
import json
import re
from bs4 import BeautifulSoup
from app.config import settings
from app.scrapers.base import BaseScraper, normalize_key
from app.models.listing import SearchFilters, SearchResult, Listing

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-PT,pt;q=0.9,en;q=0.8",
}


def _extract_total_pages(html: str) -> tuple[int | None, int | None]:
    """Devolve (totalAds, totalPages) lidos do __NEXT_DATA__ do CustoJusto."""
    soup = BeautifulSoup(html, "lxml")
    tag = soup.find("script", {"id": "__NEXT_DATA__"})
    if not tag or not tag.string:
        return None, None
    try:
        data = json.loads(tag.string)
        resources = data["props"]["pageProps"]["initialState"]["search"]["resources"]
    except Exception:
        return None, None
    total_ads = resources.get("totalAds") if isinstance(resources.get("totalAds"), int) else None
    total_pages = resources.get("totalPages") if isinstance(resources.get("totalPages"), int) else None
    return total_ads, total_pages

_TITLE_YEAR_SUFFIX = re.compile(r"\s+-\s+(\d{2})\s*$")
_TITLE_CV = re.compile(r"(\d{2,3})\s*cv\b", re.IGNORECASE)

BASE_URL = "https://www.custojusto.pt/portugal/veiculos/carros-usados"

# CustoJusto codifica o ano como: rs = ano - 1980  (ex: 2020 → rs=40)
BASE_YEAR = 1980

# fu=1 gasolina, fu=2 diesel, fu=3 elétrico, fu=4 híbrido, fu=5 GPL
COMBUSTIVEL_MAP = {
    "gasolina": "1",
    "diesel": "2",
    "eletrico": "3",
    "hibrido": "4",
    "gpl": "5",
}

# gb=1 manual, gb=2 automático
TRANSMISSAO_MAP = {
    "manual": "1",
    "automatico": "2",
}

# pws/pwe são índices categóricos para potência (cv): 1=50, 2=75, 3=100, 4=125, 5=150, 6=200, 7=300, 8=500
POTENCIA_STEPS = [(1, 50), (2, 75), (3, 100), (4, 125), (5, 150), (6, 200), (7, 300), (8, 500)]


def _potencia_min_to_pws(p: int) -> int | None:
    # maior degrau ≤ p (não exclui valores válidos)
    candidates = [idx for idx, val in POTENCIA_STEPS if val <= p]
    return candidates[-1] if candidates else None


def _potencia_max_to_pwe(p: int) -> int | None:
    # menor degrau ≥ p (não exclui valores válidos)
    candidates = [idx for idx, val in POTENCIA_STEPS if val >= p]
    return candidates[0] if candidates else None

MARCA_SLUGS = {
    "Abarth": "abarth",
    "Alfa Romeo": "alfa-romeo",
    "Audi": "audi",
    "BMW": "bmw",
    "Chevrolet": "chevrolet",
    "Chrysler": "chrysler",
    "Citroën": "citroen",
    "Cupra": "cupra",
    "Dacia": "dacia",
    "DS": "ds",
    "Ferrari": "ferrari",
    "Fiat": "fiat",
    "Ford": "ford",
    "Honda": "honda",
    "Hyundai": "hyundai",
    "Jaguar": "jaguar",
    "Jeep": "jeep",
    "Kia": "kia",
    "Lamborghini": "lamborghini",
    "Land Rover": "land-rover",
    "Lexus": "lexus",
    "Maserati": "maserati",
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


class CustoJustoScraper(BaseScraper):
    nome = "custojusto"

    async def search(self, filters: SearchFilters) -> SearchResult:
        url = self._build_url(filters)
        sep = "&" if "?" in url else "?"

        try:
            async with httpx.AsyncClient(
                timeout=settings.scraper_request_timeout,
                follow_redirects=True,
                headers=HEADERS,
            ) as client:
                # 1. Página 1 → parse listings + descobrir totalPages.
                # CustoJusto usa `o=N` para paginação (não `page=N`); confirmado via
                # <link rel="next"> no HTML. `page=N` é silenciosamente ignorado.
                r1 = await client.get(url)
                if r1.status_code != 200:
                    return SearchResult(
                        listings=[],
                        total=0,
                        fonte=self.nome,
                        erro=f"page 1 status {r1.status_code}",
                    )

                page1 = self._parse_next_data(r1.text)
                _, total_pages = _extract_total_pages(r1.text)

                seen_ids: set[str] = {l.id for l in page1}
                all_listings: list[Listing] = list(page1)

                # 2. Buscar páginas 2..N com semáforo (sem cap fixo de páginas)
                if total_pages and total_pages > 1:
                    last_page = min(total_pages, settings.scraper_safety_max_pages)
                    sem = asyncio.Semaphore(settings.scraper_max_concurrent_pages)

                    async def fetch_page(p: int) -> list[Listing]:
                        async with sem:
                            try:
                                r = await client.get(f"{url}{sep}o={p}")
                                if r.status_code == 200:
                                    return self._parse_next_data(r.text)
                                print(f"[CJ] o={p} status {r.status_code}")
                            except Exception as e:
                                print(f"[CJ] o={p} error: {e}")
                        return []

                    tasks = [fetch_page(p) for p in range(2, last_page + 1)]
                    page_results = await asyncio.gather(*tasks)

                    for listings in page_results:
                        for l in listings:
                            if l.id not in seen_ids:
                                seen_ids.add(l.id)
                                all_listings.append(l)

                # 3. Enriquecimento por detalhe — caro (1 fetch/anúncio).
                # Salta se passar do threshold para a busca não demorar minutos.
                if len(all_listings) <= settings.scraper_enrich_max_listings:
                    await self._enrich_with_details(client, all_listings)
                else:
                    print(
                        f"[CJ] skipping enrichment ({len(all_listings)} > "
                        f"{settings.scraper_enrich_max_listings})"
                    )

            print(f"[CJ] url={url} pages={total_pages or 1} unique={len(all_listings)}")
            return SearchResult(listings=all_listings, total=len(all_listings), fonte=self.nome)
        except Exception as e:
            return SearchResult(listings=[], total=0, fonte=self.nome, erro=str(e))

    async def _enrich_with_details(self, client, listings: list[Listing]) -> None:
        sem = asyncio.Semaphore(settings.scraper_enrich_concurrency)

        async def fetch(listing: Listing):
            async with sem:
                try:
                    r = await client.get(listing.url, timeout=10)
                    if r.status_code != 200:
                        return
                    self._merge_detail(listing, r.text)
                except Exception:
                    pass

        await asyncio.gather(*(fetch(l) for l in listings), return_exceptions=True)

    def _merge_detail(self, listing: Listing, html: str) -> None:
        soup = BeautifulSoup(html, "lxml")
        tag = soup.find("script", {"id": "__NEXT_DATA__"})
        if not tag:
            return
        try:
            data = json.loads(tag.string)
            pp = data["props"]["pageProps"]
            base = pp.get("base") or {}
            ad_params = (pp.get("adData") or {}).get("params") or {}
        except Exception:
            return

        fuel = base.get("fuel")
        if isinstance(fuel, dict) and fuel.get("name"):
            listing.combustivel = fuel["name"]
        gear = base.get("gearbox")
        if isinstance(gear, dict) and gear.get("name"):
            listing.transmissao = gear["name"]

        mileage = base.get("mileage")
        if mileage:
            # Pode ser intervalo ("300 000 - 349 999") ou número exato
            # Tiramos espaços (incluindo \xa0) de cada parte separada por " - "
            parts = str(mileage).replace("\xa0", " ").split(" - ", 1)
            lower = re.sub(r"\D", "", parts[0])
            if lower:
                listing.km = int(lower)

        power = ad_params.get("power")
        if power and str(power).isdigit():
            listing.potencia = f"{power} cv"

        regdate = ad_params.get("regdate")
        if regdate and str(regdate).isdigit() and not listing.ano:
            listing.ano = int(regdate)

    def _build_url(self, f: SearchFilters) -> str:
        # Caminho base com marca opcional
        path = BASE_URL
        if f.marca:
            slug = MARCA_SLUGS.get(f.marca, f.marca.lower().replace(" ", "-"))
            path = f"{BASE_URL}/{slug}"

        params = []

        # Pesquisa por modelo (query)
        if f.modelo:
            params.append(f"q={f.modelo.replace(' ', '+')}")

        # Preço — CustoJusto usa milhares (pe=22 para 22000€)
        if f.preco_min:
            params.append(f"ps={f.preco_min // 1000}")
        if f.preco_max:
            params.append(f"pe={f.preco_max // 1000}")

        # Ano → rs/re = ano - 1980
        if f.ano_min:
            params.append(f"rs={f.ano_min - BASE_YEAR}")
        if f.ano_max:
            params.append(f"re={f.ano_max - BASE_YEAR}")

        # Quilómetros
        if f.km_max:
            params.append(f"me={f.km_max}")

        # Combustível
        if f.combustivel:
            fu = COMBUSTIVEL_MAP.get(normalize_key(f.combustivel))
            if fu:
                params.append(f"fu={fu}")

        # Transmissão
        if f.transmissao:
            gb = TRANSMISSAO_MAP.get(normalize_key(f.transmissao))
            if gb:
                params.append(f"gb={gb}")

        # Potência (cv) — CustoJusto só aceita degraus discretos
        if f.potencia_min:
            pws = _potencia_min_to_pws(f.potencia_min)
            if pws:
                params.append(f"pws={pws}")
        if f.potencia_max:
            pwe = _potencia_max_to_pwe(f.potencia_max)
            if pwe:
                params.append(f"pwe={pwe}")

        query = "&".join(params)
        return f"{path}?{query}" if query else path

    def _parse_next_data(self, html: str) -> list[Listing]:
        soup = BeautifulSoup(html, "lxml")
        tag = soup.find("script", {"id": "__NEXT_DATA__"})
        if not tag:
            return []

        try:
            data = json.loads(tag.string)
            items = data["props"]["pageProps"].get("listItems", [])
            return [self._parse_item(item) for item in items if item.get("title")]
        except Exception:
            return []

    def _parse_item(self, item: dict) -> Listing:
        preco_raw = item.get("price")
        preco = int(preco_raw) if preco_raw and str(preco_raw).isdigit() else self._parse_preco(str(preco_raw or ""))

        url = item.get("url", "")
        if url and not url.startswith("http"):
            url = f"https://www.custojusto.pt{url}"

        # locationNames pode ser dict ou lista
        loc = item.get("locationNames", {})
        if isinstance(loc, dict):
            parts = [loc.get("district", ""), loc.get("county", "")]
            localizacao = ", ".join(p for p in parts if p)
        elif isinstance(loc, list):
            localizacao = ", ".join(str(l) for l in loc if l)
        else:
            localizacao = str(loc) if loc else ""

        # CustoJusto não expõe specs no JSON da listagem — extraímos do título
        # (ex: "Tesla Model 3 Long Range - 20" → ano=2020; "Audi A1 95cv" → potencia=95cv)
        raw_title = item.get("title", "")
        ano = None
        m_year = _TITLE_YEAR_SUFFIX.search(raw_title)
        if m_year:
            yy = int(m_year.group(1))
            ano = 2000 + yy if yy <= 50 else 1900 + yy
            titulo = _TITLE_YEAR_SUFFIX.sub("", raw_title)
        else:
            titulo = raw_title

        m_cv = _TITLE_CV.search(titulo)
        potencia = f"{m_cv.group(1)} cv" if m_cv else None

        return Listing(
            id=f"cj_{item.get('listID', '')}",
            titulo=titulo,
            preco=preco,
            preco_texto=f"{preco:,} €".replace(",", " ") if preco else "",
            ano=ano,
            potencia=potencia,
            localizacao=localizacao,
            imagem=item.get("imageFullURL", ""),
            url=url,
            fonte=self.nome,
        )
