import asyncio
from curl_cffi.requests import AsyncSession
from bs4 import BeautifulSoup

async def test():
    async with AsyncSession() as session:
        # Testar página de carros com filtros
        urls = [
            "https://www.piscapisca.pt/carros/?price_max=20000&year_min=2020",
            "https://www.piscapisca.pt/carros/?preco_max=20000&ano_min=2020",
            "https://www.piscapisca.pt/carros/?max_price=20000",
            "https://www.piscapisca.pt/pesquisar/?tipo=carros&preco_max=20000",
        ]
        for url in urls:
            r = await session.get(url, impersonate="chrome120")
            soup = BeautifulSoup(r.text, "lxml")
            cards = soup.select("article, .car-item, [class*='card'], [class*='listing']")
            print(f"[{r.status_code}] {url} → {len(cards)} cards")

        # Análise detalhada da página base
        print("\n=== Detalhes da 1ª card ===")
        r = await session.get("https://www.piscapisca.pt/carros/", impersonate="chrome120")
        soup = BeautifulSoup(r.text, "lxml")
        cards = soup.select("article, .car-item, [class*='card'], [class*='listing']")
        if cards:
            card = cards[0]
            for style in card.find_all("style"):
                style.decompose()

            links = card.find_all("a", href=True)
            imgs = card.find_all("img")
            texts = [t.strip() for t in card.stripped_strings if t.strip()]

            print(f"Links: {[a['href'] for a in links[:3]]}")
            print(f"Imgs: {[i.get('src', i.get('data-src', ''))[:80] for i in imgs[:2]]}")
            print(f"Textos: {texts[:12]}")

        # Ver URL de pesquisa com marca/modelo
        print("\n=== Testar URL de pesquisa ===")
        search_urls = [
            "https://www.piscapisca.pt/carros/volkswagen/",
            "https://www.piscapisca.pt/carros/volkswagen/golf/",
            "https://www.piscapisca.pt/pesquisar/carros/volkswagen/",
        ]
        for url in search_urls:
            r2 = await session.get(url, impersonate="chrome120")
            soup2 = BeautifulSoup(r2.text, "lxml")
            cards2 = soup2.select("article, .car-item, [class*='card'], [class*='listing']")
            print(f"[{r2.status_code}] {url} → {len(cards2)} cards")

asyncio.run(test())
