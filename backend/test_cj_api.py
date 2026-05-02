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

        # Ver o que está no pageProps.search
        print("=== pageProps.search ===")
        r = await client.get("https://www.custojusto.pt/?t=auto")
        soup = BeautifulSoup(r.text, "lxml")
        tag = soup.find("script", {"id": "__NEXT_DATA__"})
        data = json.loads(tag.string)
        page_props = data["props"]["pageProps"]
        print(json.dumps(page_props.get("search", {}), indent=2)[:2000])
        print("\nadCategories:", json.dumps(page_props.get("adCategories", []), indent=2)[:500])

        # Tentar API endpoints conhecidos do CustoJusto
        print("\n=== Testar API endpoints ===")
        api_urls = [
            "https://www.custojusto.pt/api/ads?t=auto&pe=20000&size=10",
            "https://www.custojusto.pt/api/search?t=auto&pe=20000&size=10",
            "https://www.custojusto.pt/api/listings?t=auto&pe=20000",
            "https://www.custojusto.pt/api/ads/search?t=auto",
        ]
        for url in api_urls:
            try:
                r2 = await client.get(url, headers={**HEADERS, "Accept": "application/json"})
                print(f"  [{r2.status_code}] {url}")
                if r2.status_code == 200:
                    print(f"    Preview: {r2.text[:200]}")
            except Exception as e:
                print(f"  [ERR] {url}: {e}")

asyncio.run(test())
