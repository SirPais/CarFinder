import asyncio
import httpx

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-PT,pt;q=0.9,en;q=0.8",
}

URLS = [
    # StandVirtual - várias tentativas
    ("sv_api_v1",   "GET", "https://www.standvirtual.com/api/search/v1/offers?limit=5&sort=price%3Aasc"),
    ("sv_api_v2",   "GET", "https://www.standvirtual.com/api/search/v2/offers?limit=5"),
    ("sv_html",     "GET", "https://www.standvirtual.com/carros?search[filter_float_price:to]=20000"),
    # OLX
    ("olx_api",     "GET", "https://www.olx.pt/api/v1/offers?category_id=256&limit=5"),
    ("olx_html",    "GET", "https://www.olx.pt/carros-motos-e-barcos/carros-ligeiros/"),
    # CustoJusto
    ("cj_path1",    "GET", "https://www.custojusto.pt/todo-o-pais/carros"),
    ("cj_path2",    "GET", "https://www.custojusto.pt/portugal/carros"),
    ("cj_path3",    "GET", "https://www.custojusto.pt/carros"),
    # PiscaPisca
    ("pp_html",     "GET", "https://www.piscapisca.pt/pesquisar/carros"),
    ("pp_root",     "GET", "https://www.piscapisca.pt/"),
]


async def test():
    async with httpx.AsyncClient(timeout=10, follow_redirects=True, headers=HEADERS) as client:
        for name, method, url in URLS:
            try:
                r = await client.request(method, url)
                preview = r.text[:200].replace("\n", " ").strip()
                print(f"[{r.status_code}] {name}: {preview[:120]}")
            except Exception as e:
                print(f"[ERR] {name}: {e}")

asyncio.run(test())
