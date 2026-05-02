import asyncio
from curl_cffi.requests import AsyncSession
from bs4 import BeautifulSoup
import json

async def test():
    async with AsyncSession() as session:
        print("=== PiscaPisca - testar acesso ===")
        r = await session.get("https://www.piscapisca.pt/carros/", impersonate="chrome120")
        print(f"Status: {r.status_code}")
        print(f"Título: {BeautifulSoup(r.text, 'lxml').title.string if BeautifulSoup(r.text, 'lxml').title else 'N/A'}")

        if r.status_code == 200 and "Just a moment" not in r.text:
            soup = BeautifulSoup(r.text, "lxml")

            # Tentar __NEXT_DATA__
            tag = soup.find("script", {"id": "__NEXT_DATA__"})
            if tag:
                data = json.loads(tag.string)
                page_props = data["props"]["pageProps"]
                print(f"__NEXT_DATA__ pageProps keys: {list(page_props.keys())[:10]}")
                items = page_props.get("listItems") or page_props.get("items") or page_props.get("ads") or []
                print(f"Items encontrados: {len(items)}")
                if items:
                    print(f"1º item: {items[0]}")
            else:
                # Tentar scraping HTML
                articles = soup.select("article, .car-item, .listing-item, [class*='card'], [class*='listing']")
                print(f"Cards HTML: {len(articles)}")
                if articles:
                    for style in articles[0].find_all("style"):
                        style.decompose()
                    texts = [t.strip() for t in articles[0].stripped_strings if t.strip()]
                    print(f"1º card textos: {texts[:10]}")

        else:
            print("BLOQUEADO pelo Cloudflare")
            print(r.text[:200])

asyncio.run(test())
