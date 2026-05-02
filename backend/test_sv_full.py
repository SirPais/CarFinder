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
        print(f"Total keys no urqlState: {len(urql)}")

        # Mostrar todos os tipos de __typename presentes
        typenames = {}
        for key, val in urql.items():
            if isinstance(val, dict):
                d = val.get("data")
                if isinstance(d, str):
                    d = json.loads(d)
                if isinstance(d, dict):
                    tn = d.get("__typename", "?")
                    typenames[tn] = typenames.get(tn, 0) + 1

        print(f"__typename counts: {typenames}")

        # Procurar chaves que pareçam anúncios
        for key, val in list(urql.items())[:5]:
            if isinstance(val, dict):
                d = val.get("data")
                if isinstance(d, str):
                    try:
                        d = json.loads(d)
                    except:
                        pass
                if isinstance(d, dict) and d.get("__typename") not in ["Query", None]:
                    print(f"\nKey: {key}")
                    print(f"  {json.dumps(d)[:500]}")

        # Mostrar o advertSearch completo
        for key, val in urql.items():
            if isinstance(val, dict):
                d = val.get("data")
                if isinstance(d, str):
                    d = json.loads(d)
                if isinstance(d, dict) and "advertSearch" in d:
                    print(f"\nFULL advertSearch:")
                    print(json.dumps(d["advertSearch"])[:3000])

asyncio.run(test())
