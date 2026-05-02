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
        r = await client.get("https://www.standvirtual.com/carros?search[filter_float_price:to]=20000")
        soup = BeautifulSoup(r.text, "lxml")
        tag = soup.find("script", {"id": "__NEXT_DATA__"})
        data = json.loads(tag.string)

        urql = data["props"]["pageProps"]["urqlState"]
        print(f"urqlState keys: {list(urql.keys())}")

        for key, val in urql.items():
            if isinstance(val, dict) and "data" in val:
                inner = val["data"]
                if isinstance(inner, str):
                    inner = json.loads(inner)
                print(f"\nKey: {key}")
                print(f"  Data keys: {list(inner.keys()) if isinstance(inner, dict) else type(inner)}")
                if isinstance(inner, dict):
                    for k2, v2 in inner.items():
                        if isinstance(v2, dict):
                            print(f"    {k2}: dict keys {list(v2.keys())[:8]}")
                        elif isinstance(v2, list):
                            print(f"    {k2}: lista com {len(v2)} items")
                            if v2 and isinstance(v2[0], dict):
                                print(f"      1º item keys: {list(v2[0].keys())[:15]}")
                        else:
                            print(f"    {k2}: {str(v2)[:100]}")

asyncio.run(test())
