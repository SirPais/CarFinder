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
        print(f"Status: {r.status_code}")
        soup = BeautifulSoup(r.text, "lxml")

        # Testar vários seletores
        seletores = [
            ".flip-card",
            "[class*='flip-card']",
            "article",
            ".vehicle-card",
            ".car-card",
            "[class*='card']",
            "[class*='vehicle']",
            "[class*='listing']",
        ]
        for sel in seletores:
            els = soup.select(sel)
            if els:
                print(f"  '{sel}': {len(els)} elementos")

        # Ver estrutura geral da página
        print(f"\nTítulo: {soup.title.string if soup.title else 'N/A'}")

        # Classes únicas com potencial relevância
        all_classes = []
        for el in soup.find_all(True):
            for c in el.get("class", []):
                if any(k in c.lower() for k in ["card", "vehicle", "listing", "car", "item", "result", "flip"]):
                    all_classes.append(c)
        unique = sorted(set(all_classes))
        print(f"\nClasses relevantes: {unique[:20]}")

        # Guardar HTML para análise
        with open("/tmp/pp_page.html", "w") as f:
            f.write(r.text)
        print("\nHTML guardado em /tmp/pp_page.html")
        print(f"Tamanho HTML: {len(r.text)} chars")

asyncio.run(test())
