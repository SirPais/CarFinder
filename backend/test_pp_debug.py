import asyncio
from curl_cffi.requests import AsyncSession
from bs4 import BeautifulSoup

async def test():
    async with AsyncSession() as session:
        # Testar o URL exato que o scraper gera (com barra final + filtros)
        urls = [
            "https://www.piscapisca.pt/carros/?ano-de=2020&preco-ate=22000",
            "https://www.piscapisca.pt/carros/?preco-ate=22000",
            "https://www.piscapisca.pt/carros/",
        ]

        for url in urls:
            r = await session.get(url, impersonate="chrome120", timeout=15)
            soup = BeautifulSoup(r.text, "lxml")

            articles = soup.select("article")
            print(f"\n[{r.status_code}] {url}")
            print(f"  article: {len(articles)}")

            if articles:
                art = articles[0]
                for tag in art.find_all("style"):
                    tag.decompose()
                texts = [t.strip() for t in art.stripped_strings if t.strip()]
                print(f"  1º textos: {texts[:8]}")
            else:
                # Mostrar o que existe na página
                all_tags = [(el.name, el.get("class", [])) for el in soup.find_all(True) if el.get("class")]
                classes_unicas = list({" ".join(c) for _, c in all_tags if any("card" in x.lower() or "vehicle" in x.lower() or "listing" in x.lower() or "car" in x.lower() for x in c)})[:10]
                print(f"  Classes relevantes: {classes_unicas}")
                print(f"  Título da página: {soup.title.string if soup.title else 'N/A'}")

asyncio.run(test())
