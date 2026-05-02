import asyncio
import sys
sys.path.insert(0, "/app")

from app.scrapers.piscapisca import PiscaPiscaScraper
from app.models.listing import SearchFilters

async def test():
    scraper = PiscaPiscaScraper()
    filters = SearchFilters(marca="Renault", ano_min=2020, preco_max=22000)

    print(f"URL: {scraper._build_url(filters)}")

    result = await scraper.search(filters)
    print(f"Total: {result.total}")
    print(f"Erro: {result.erro}")
    if result.listings:
        print(f"Primeiro: {result.listings[0]}")

    # Testar parse direto
    from curl_cffi.requests import AsyncSession
    from bs4 import BeautifulSoup

    async with AsyncSession() as session:
        r = await session.get(
            "https://www.piscapisca.pt/carros/renault/?ano-de=2020&preco-ate=22000",
            impersonate="chrome120",
            timeout=15
        )
        soup = BeautifulSoup(r.text, "lxml")
        cards = soup.select(".flip-card")
        print(f"\nCards encontrados: {len(cards)}")

        for i, card in enumerate(cards[:3]):
            result_card = scraper._parse_card(card)
            print(f"  Card {i}: {result_card}")

asyncio.run(test())
