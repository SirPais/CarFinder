import asyncio
from curl_cffi.requests import AsyncSession
from bs4 import BeautifulSoup

async def test():
    async with AsyncSession() as session:
        r = await session.get("https://www.piscapisca.pt/carros/", impersonate="chrome120", timeout=15)
        soup = BeautifulSoup(r.text, "lxml")

        # Testar seletores de flip-card
        for sel in ["[class*='flip-card-front']", "[class*='flip-card ']", ".flip-card", "[class='flip-card']"]:
            els = soup.select(sel)
            print(f"  '{sel}': {len(els)} elementos")

        # Ver conteúdo da primeira flip-card-front
        fronts = soup.select("[class*='flip-card-front']")
        if fronts:
            front = fronts[0]
            for tag in front.find_all("style"):
                tag.decompose()

            # Links no elemento pai
            parent = front.parent.parent if front.parent else front
            links = parent.find_all("a", href=True)
            print(f"\nLinks: {[a['href'] for a in links[:3]]}")

            # Imagens
            imgs = front.find_all("img", src=True)
            print(f"Imagens: {[i['src'][:80] for i in imgs[:2]]}")

            # Textos
            texts = [t.strip() for t in front.stripped_strings if t.strip() and len(t.strip()) > 1]
            print(f"Textos: {texts[:15]}")

            print(f"\nHTML (primeiros 800 chars): {str(front)[:800]}")

asyncio.run(test())
