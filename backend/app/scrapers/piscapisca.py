from curl_cffi.requests import AsyncSession
from bs4 import BeautifulSoup
from app.scrapers.base import BaseScraper
from app.models.listing import SearchFilters, SearchResult, Listing

BASE_URL = "https://www.piscapisca.pt/carros"

COMBUSTIVEL_MAP = {
    "gasolina": "Gasolina",
    "diesel": "Diesel",
    "eletrico": "Elétrico",
    "hibrido": "Híbrido",
    "gpl": "GPL",
}

TRANSMISSAO_MAP = {
    "manual": "Manual",
    "automatico": "Automático",
}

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


class PiscaPiscaScraper(BaseScraper):
    nome = "piscapisca"

    async def search(self, filters: SearchFilters) -> SearchResult:
        url = self._build_url(filters)
        try:
            async with AsyncSession() as session:
                resp = await session.get(url, impersonate="chrome120", timeout=15)
                print(f"[PP] URL: {resp.url} | Status: {resp.status_code}")
                if resp.status_code != 200 or "Just a moment" in resp.text:
                    return SearchResult(listings=[], total=0, fonte=self.nome, erro="Cloudflare bloqueou o acesso")
                listings = self._parse_html(resp.text)
                print(f"[PP] Anúncios encontrados: {len(listings)}")
                return SearchResult(listings=listings, total=len(listings), fonte=self.nome)
        except Exception as e:
            return SearchResult(listings=[], total=0, fonte=self.nome, erro=str(e))

    def _build_url(self, f: SearchFilters) -> str:
        # Caminho: /carros/{marca-slug}/{modelo-slug}
        path = BASE_URL
        if f.marca:
            slug = MARCA_SLUGS.get(f.marca, f.marca.lower().replace(" ", "-"))
            path = f"{BASE_URL}/{slug}"
            if f.modelo:
                model_slug = f.modelo.lower().replace(" ", "-")
                path = f"{path}/{model_slug}"

        params = []
        if f.combustivel:
            val = COMBUSTIVEL_MAP.get(f.combustivel.lower())
            if val:
                params.append(f"combustivel={val}")
        if f.transmissao:
            val = TRANSMISSAO_MAP.get(f.transmissao.lower())
            if val:
                params.append(f"caixa={val}")
        if f.km_min:
            params.append(f"km-de={f.km_min}")
        if f.km_max:
            params.append(f"km-ate={f.km_max}")
        if f.ano_min:
            params.append(f"ano-de={f.ano_min}")
        if f.ano_max:
            params.append(f"ano-ate={f.ano_max}")
        if f.preco_min:
            params.append(f"preco-de={f.preco_min}")
        if f.preco_max:
            params.append(f"preco-ate={f.preco_max}")
        if f.potencia_min:
            params.append(f"potencia-de={f.potencia_min}")
        if f.potencia_max:
            params.append(f"potencia-ate={f.potencia_max}")

        # Garantir barra final antes dos query params
        if not path.endswith("/"):
            path = f"{path}/"
        query = "&".join(params)
        return f"{path}?{query}" if query else path

    def _parse_html(self, html: str) -> list[Listing]:
        soup = BeautifulSoup(html, "lxml")
        cards = soup.select(".flip-card")
        listings = []
        for card in cards:
            listing = self._parse_card(card)
            if listing:
                listings.append(listing)
        return listings

    def _parse_card(self, card) -> Listing | None:
        for tag in card.find_all("style"):
            tag.decompose()

        # URL — link com /carros/usados/
        link = next(
            (a for a in card.find_all("a", href=True) if "/carros/usados/" in a.get("href", "")),
            card.find("a", href=True),
        )
        if not link:
            return None
        href = link["href"]
        url = f"https://www.piscapisca.pt{href}" if href.startswith("/") else href
        url = url.split("?")[0]  # remover tracking params

        # Imagem — procurar no flip-card-front
        front = card.select_one("[class*='flip-card-front']")
        img = front.find("img", src=True) if front else card.find("img", src=True)
        imagem = None
        if img and img.get("src") and "svg" not in img["src"] and "logo" not in img["src"].lower():
            imagem = img["src"]

        # Textos do flip-card-front
        source = front if front else card
        texts = [t.strip() for t in source.stripped_strings if t.strip() and len(t.strip()) > 1]
        if not texts:
            return None

        titulo = texts[0]

        # Specs: "37 605 km • Manual • Gasolina • 2024"
        specs_text = next((t for t in texts if "km" in t and "•" in t), "")
        parts = [p.strip() for p in specs_text.split("•")]
        km = self._parse_km(parts[0]) if parts else None
        transmissao = parts[1] if len(parts) > 1 else None
        combustivel = parts[2] if len(parts) > 2 else None
        ano_str = parts[3].strip() if len(parts) > 3 else ""
        ano = int(ano_str) if ano_str and ano_str.isdigit() else None

        # Preço: número com \xa0 como separador de milhares (ex: '18\xa0980')
        preco = None
        preco_texto = ""
        # Método 1: antes de '€'
        if "€" in texts:
            eur_idx = texts.index("€")
            if eur_idx > 0:
                raw = texts[eur_idx - 1].replace("\xa0", "").replace(" ", "").replace(".", "")
                if raw.isdigit():
                    preco = int(raw)
        # Método 2: texto com \xa0 que parece preço (4-6 dígitos)
        if not preco:
            for t in texts:
                if "\xa0" in t and "km" not in t and "•" not in t:
                    raw = t.replace("\xa0", "").replace(" ", "").replace(".", "")
                    if raw.isdigit() and 3 <= len(raw) <= 7:
                        preco = int(raw)
                        break
        if preco:
            preco_texto = f"{preco:,} €".replace(",", " ")

        # Localização
        localizacao = ""
        if specs_text in texts:
            idx = texts.index(specs_text)
            if idx + 1 < len(texts):
                cand = texts[idx + 1]
                if len(cand) < 60 and "Ver todos" not in cand:
                    localizacao = cand

        # Potência: no flip-card-back há key-value 'Potência', '60 cv'
        potencia = None
        all_texts = [t.strip() for t in card.stripped_strings if t.strip() and len(t.strip()) > 1]
        for i, t in enumerate(all_texts):
            if t.lower() == "potência" and i + 1 < len(all_texts):
                val = all_texts[i + 1]
                if "cv" in val.lower() and val.lower() != "n.d":
                    potencia = val
                break

        ad_id = url.rstrip("/").split("/")[-1]

        return Listing(
            id=f"pp_{ad_id}",
            titulo=titulo,
            preco=preco,
            preco_texto=preco_texto,
            ano=ano,
            km=km,
            combustivel=combustivel,
            transmissao=transmissao,
            potencia=potencia,
            localizacao=localizacao,
            imagem=imagem,
            url=url,
            fonte=self.nome,
        )
