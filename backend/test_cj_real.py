import asyncio
import httpx
import json
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-PT,pt;q=0.9,en;q=0.8",
}

BASE_YEAR = 1980  # hipótese: rs = ano - 1980

async def test():
    async with httpx.AsyncClient(timeout=15, follow_redirects=True, headers=HEADERS) as client:

        # URL original do utilizador
        print("=== URL original (alfa romeo, 2020, gasolina, manual) ===")
        url = "https://www.custojusto.pt/portugal/veiculos/carros-usados/alfa-romeo?rs=40&gb=1&fu=1"
        r = await client.get(url, headers=HEADERS)
        print(f"Status: {r.status_code} | URL final: {r.url}")
        soup = BeautifulSoup(r.text, "lxml")
        tag = soup.find("script", {"id": "__NEXT_DATA__"})
        if tag:
            data = json.loads(tag.string)
            items = data["props"]["pageProps"].get("listItems", [])
            print(f"listItems: {len(items)}")
            if items:
                print(f"1º item keys: {list(items[0].keys())}")
                print(f"1º item: {items[0]}")

        # Testar URL base de carros usados sem marca
        print("\n=== Base URL carros usados ===")
        r2 = await client.get("https://www.custojusto.pt/portugal/veiculos/carros-usados/?pe=20000", headers=HEADERS)
        print(f"Status: {r2.status_code}")
        soup2 = BeautifulSoup(r2.text, "lxml")
        tag2 = soup2.find("script", {"id": "__NEXT_DATA__"})
        if tag2:
            data2 = json.loads(tag2.string)
            items2 = data2["props"]["pageProps"].get("listItems", [])
            print(f"listItems: {len(items2)}")

        # Testar com rs para outros anos (confirmar fórmula)
        # rs=40 -> 2020, rs=41 -> 2021, rs=39 -> 2019?
        print("\n=== Confirmar fórmula do ano (rs) ===")
        for ano, rs in [(2019, 39), (2020, 40), (2021, 41), (2022, 42)]:
            r3 = await client.get(
                f"https://www.custojusto.pt/portugal/veiculos/carros-usados/?rs={rs}&re={rs}",
                headers=HEADERS
            )
            soup3 = BeautifulSoup(r3.text, "lxml")
            tag3 = soup3.find("script", {"id": "__NEXT_DATA__"})
            if tag3:
                data3 = json.loads(tag3.string)
                items3 = data3["props"]["pageProps"].get("listItems", [])
                anos_encontrados = [i.get("year") or i.get("ano") or "?" for i in items3[:3]]
                print(f"  rs={rs} (hipótese {ano}): {len(items3)} items | anos: {anos_encontrados}")

asyncio.run(test())
