import asyncio
import httpx
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-PT,pt;q=0.9,en;q=0.8",
}

async def test():
    async with httpx.AsyncClient(timeout=15, follow_redirects=True, headers=HEADERS) as client:

        # Testar paginação StandVirtual
        print("=== StandVirtual - paginação ===")
        for page in [1, 2, 3]:
            r = await client.get(
                f"https://www.standvirtual.com/carros?search[filter_float_price:to]=20000&page={page}"
            )
            soup = BeautifulSoup(r.text, "lxml")
            articles = soup.select("article")
            print(f"  page={page}: {len(articles)} artigos | status={r.status_code}")

        # Testar segmento/body_type no StandVirtual
        print("\n=== StandVirtual - segmento body_type ===")
        segments = ["suv", "sedan", "hatchback", "estate", "coupe", "convertible", "minivan", "pickup"]
        for seg in segments:
            r = await client.get(
                f"https://www.standvirtual.com/carros?search[filter_enum_body_type][0]={seg}&search[filter_float_price:to]=30000"
            )
            soup = BeautifulSoup(r.text, "lxml")
            articles = soup.select("article")
            print(f"  body_type={seg}: {len(articles)} artigos | status={r.status_code}")

        # Testar segmento CustoJusto
        print("\n=== CustoJusto - paginação ===")
        for page in [1, 2]:
            r = await client.get(
                f"https://www.custojusto.pt/portugal/veiculos/carros-usados?pe=20000&page={page}"
            )
            soup = BeautifulSoup(r.text, "lxml")
            import json
            tag = soup.find("script", {"id": "__NEXT_DATA__"})
            if tag:
                data = json.loads(tag.string)
                items = data["props"]["pageProps"].get("listItems", [])
                print(f"  page={page}: {len(items)} items")

asyncio.run(test())
