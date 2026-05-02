import asyncio
from curl_cffi.requests import AsyncSession
from bs4 import BeautifulSoup

async def test():
    async with AsyncSession() as session:
        r = await session.get(
            "https://www.piscapisca.pt/carros/renault/?ano-de=2020&preco-ate=22000",
            impersonate="chrome120",
            timeout=15
        )
        soup = BeautifulSoup(r.text, "lxml")
        cards = soup.select(".flip-card")
        print(f"Total cards: {len(cards)}\n")

        card = cards[0]
        for tag in card.find_all("style"):
            tag.decompose()

        # Links
        links = card.find_all("a", href=True)
        print(f"Links: {[a['href'] for a in links[:5]]}")

        # Link com /carros/usados/
        usados_link = next(
            (a for a in links if "/carros/usados/" in a.get("href", "")),
            None
        )
        print(f"Link /carros/usados/: {usados_link}")

        # flip-card-front
        front = card.select_one("[class*='flip-card-front']")
        print(f"\nfront encontrado: {front is not None}")

        if front:
            texts = [t.strip() for t in front.stripped_strings if t.strip() and len(t.strip()) > 1]
            print(f"Textos no front: {texts[:15]}")

            imgs = front.find_all("img", src=True)
            print(f"Imagens: {[i['src'][:80] for i in imgs[:2]]}")

        # HTML do card
        print(f"\nHTML do card (600 chars):\n{str(card)[:600]}")

asyncio.run(test())
