import asyncio
from curl_cffi.requests import AsyncSession
from bs4 import BeautifulSoup

async def test():
    async with AsyncSession() as session:

        # Confirmar o URL do user e testar variações de filtros
        tests = [
            # URL do utilizador - base
            ("base gasolina+manual+2020",
             "https://www.piscapisca.pt/carros/combustivel/gasolina?caixa=Manual&ano-de=2020"),
            # Tentar preço
            ("preco-ate",
             "https://www.piscapisca.pt/carros/?preco-ate=20000"),
            ("preco_ate",
             "https://www.piscapisca.pt/carros/?preco_ate=20000"),
            ("preco-de + preco-ate",
             "https://www.piscapisca.pt/carros/?preco-de=5000&preco-ate=20000"),
            # Tentar km
            ("km-ate",
             "https://www.piscapisca.pt/carros/?km-ate=100000"),
            ("quilometros-ate",
             "https://www.piscapisca.pt/carros/?quilometros-ate=100000"),
            # Ano
            ("ano-ate",
             "https://www.piscapisca.pt/carros/?ano-de=2020&ano-ate=2023"),
            # Marca com filtros
            ("volkswagen + filtros",
             "https://www.piscapisca.pt/carros/volkswagen/?caixa=Manual&ano-de=2020"),
            # Diesel
            ("diesel",
             "https://www.piscapisca.pt/carros/combustivel/diesel?ano-de=2020"),
        ]

        for label, url in tests:
            r = await session.get(url, impersonate="chrome120", timeout=10)
            soup = BeautifulSoup(r.text, "lxml")
            cards = soup.select("article")
            # Ver preços dos primeiros cards para confirmar se filtro funciona
            precos = []
            for card in cards[:3]:
                texts = [t.strip() for t in card.stripped_strings if t.strip()]
                if "€" in texts:
                    idx = texts.index("€")
                    if idx > 0:
                        precos.append(texts[idx-1].replace("\xa0", " "))
            print(f"[{r.status_code}] {label}: {len(cards)} cards | preços: {precos}")

asyncio.run(test())
