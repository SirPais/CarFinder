import asyncio
import httpx
import json
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-PT,pt;q=0.9,en;q=0.8",
}

async def test():
    async with httpx.AsyncClient(timeout=15, follow_redirects=True, headers=HEADERS) as client:

        # Testar URL base de carros
        print("=== CustoJusto ?t=auto ===")
        r = await client.get("https://www.custojusto.pt/?t=auto")
        print(f"Status: {r.status_code} | URL final: {r.url}")
        soup = BeautifulSoup(r.text, "lxml")
        tag = soup.find("script", {"id": "__NEXT_DATA__"})
        if tag:
            data = json.loads(tag.string)
            page_props = data["props"]["pageProps"]
            print(f"pageProps keys: {list(page_props.keys())[:10]}")
            items = page_props.get("listItems", [])
            print(f"listItems: {len(items)} items")
            if items:
                print(f"1º item: {items[0]}")

        # Testar com filtros
        print("\n=== CustoJusto ?t=auto com filtros ===")
        r2 = await client.get("https://www.custojusto.pt/?t=auto&pe=20000&ys=2020&q=volkswagen+golf")
        print(f"Status: {r2.status_code} | URL final: {r2.url}")
        soup2 = BeautifulSoup(r2.text, "lxml")
        tag2 = soup2.find("script", {"id": "__NEXT_DATA__"})
        if tag2:
            data2 = json.loads(tag2.string)
            items2 = data2["props"]["pageProps"].get("listItems", [])
            print(f"listItems com filtros: {len(items2)} items")
            if items2:
                print(f"1º item: {items2[0]}")

        # Verificar ano no StandVirtual
        print("\n=== StandVirtual - testar filtro de ano ===")
        urls_ano = [
            "https://www.standvirtual.com/carros?search[filter_float_year:from]=2020&search[filter_float_price:to]=20000",
            "https://www.standvirtual.com/carros?search[filter_float_first_registration_year:from]=2020&search[filter_float_price:to]=20000",
        ]
        for url in urls_ano:
            r3 = await client.get(url)
            soup3 = BeautifulSoup(r3.text, "lxml")
            articles = soup3.select("article")
            # Pegar anos dos primeiros 3 artigos
            anos = []
            for art in articles[:5]:
                for style in art.find_all("style"):
                    style.decompose()
                texts = [t.strip() for t in art.stripped_strings if t.strip()]
                for i, t in enumerate(texts):
                    if t == "first_registration_year" and i+1 < len(texts):
                        anos.append(texts[i+1])
            print(f"  URL: ...{url[50:]}")
            print(f"  Anos encontrados: {anos}")

asyncio.run(test())
