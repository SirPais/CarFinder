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

        # --- StandVirtual - interior de um article ---
        print("\n=== STANDVIRTUAL - 1ª card ===")
        r = await client.get("https://www.standvirtual.com/carros?search[filter_float_price:to]=20000")
        soup = BeautifulSoup(r.text, "lxml")
        articles = soup.select("article")
        if articles:
            a = articles[0]
            print(str(a)[:2000])

        # --- CustoJusto - cards ---
        print("\n=== CUSTOJUSTO - 1ª card ===")
        r = await client.get("https://www.custojusto.pt/portugal/carros?pe=20000&ys=2020")
        soup = BeautifulSoup(r.text, "lxml")
        cards = soup.select("[class*='itemCard_card']")
        if cards:
            print(f"  {len(cards)} cards encontradas")
            print(str(cards[0])[:2000])
        else:
            # Tentar wrapper
            wrapper = soup.select("[class*='listItemsCards_wrapper']")
            print(f"  Wrapper: {len(wrapper)} elementos")
            if wrapper:
                print(str(wrapper[0])[:2000])

        # --- OLX - interior das cards ---
        print("\n=== OLX - 1ª card ===")
        r = await client.get("https://www.olx.pt/carros-motos-e-barcos/?search[filter_float_price:to]=20000")
        soup = BeautifulSoup(r.text, "lxml")
        # Tentar data-testid de listing
        cards = soup.select("[data-testid='l-card']")
        if not cards:
            cards = soup.select("[data-cy='l-card']")
        if not cards:
            cards = soup.select("li[data-testid]")
        print(f"  {len(cards)} cards encontradas")
        if cards:
            print(str(cards[0])[:2000])

asyncio.run(test())
