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

        # --- StandVirtual ---
        print("\n=== STANDVIRTUAL ===")
        r = await client.get("https://www.standvirtual.com/carros?search[filter_float_price:to]=20000")
        soup = BeautifulSoup(r.text, "lxml")
        # Procurar artigos/cards de listagem
        for sel in ["article", "[data-testid]", ".ooa-", ".e1oqyyyi", "section article"]:
            items = soup.select(sel)
            if items:
                print(f"  Selector '{sel}': {len(items)} elementos")
                print(f"  Primeiro: {str(items[0])[:300]}")
                break
        # Mostrar data-testid existentes
        testids = list({el.get('data-testid') for el in soup.select('[data-testid]') if el.get('data-testid')})[:10]
        print(f"  data-testid encontrados: {testids}")

        # --- CustoJusto ---
        print("\n=== CUSTOJUSTO ===")
        r = await client.get("https://www.custojusto.pt/portugal/carros?pe=20000&ys=2020")
        soup = BeautifulSoup(r.text, "lxml")
        for sel in ["article", ".listing", ".AdItem", "[class*='AdItem']", "[class*='listing']", "ul li"]:
            items = soup.select(sel)
            if items:
                print(f"  Selector '{sel}': {len(items)} elementos")
                print(f"  Primeiro: {str(items[0])[:300]}")
                break
        classes = list({c for el in soup.find_all(class_=True) for c in el.get('class', []) if 'item' in c.lower() or 'listing' in c.lower() or 'ad' in c.lower()})[:15]
        print(f"  Classes relevantes: {classes}")

        # --- OLX URLs ---
        print("\n=== OLX URLs ===")
        olx_urls = [
            "https://www.olx.pt/carros-motos-e-barcos/",
            "https://www.olx.pt/d/carros-motos-e-barcos/carros-ligeiros-usados/",
            "https://www.olx.pt/d/carros-motos-e-barcos/",
        ]
        for url in olx_urls:
            try:
                r = await client.get(url)
                print(f"  [{r.status_code}] {url}")
                if r.status_code == 200:
                    soup = BeautifulSoup(r.text, "lxml")
                    testids = list({el.get('data-testid') for el in soup.select('[data-testid]') if el.get('data-testid')})[:10]
                    print(f"    data-testid: {testids}")
            except Exception as e:
                print(f"  [ERR] {url}: {e}")

asyncio.run(test())
