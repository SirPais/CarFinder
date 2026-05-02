import asyncio
import httpx
from bs4 import BeautifulSoup
import json

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-PT,pt;q=0.9,en;q=0.8",
}

def get_anuncio_ids(html):
    soup = BeautifulSoup(html, "lxml")
    articles = soup.select("article")
    ids = []
    for art in articles:
        for tag in art.find_all("style"):
            tag.decompose()
        links = art.find_all("a", href=True)
        url = next((a["href"] for a in links if "anuncio" in a.get("href", "")), None)
        if url and "ID" in url:
            ids.append(url.split("ID")[-1].split(".")[0])
    return ids

async def test():
    async with httpx.AsyncClient(timeout=15, follow_redirects=True, headers=HEADERS) as client:

        # Verificar se page= muda os resultados
        print("=== StandVirtual - IDs por página ===")
        base = "https://www.standvirtual.com/carros?search[filter_float_price:to]=20000"
        r1 = await client.get(f"{base}&page=1")
        r2 = await client.get(f"{base}&page=2")
        ids1 = set(get_anuncio_ids(r1.text))
        ids2 = set(get_anuncio_ids(r2.text))
        print(f"  page=1: {len(ids1)} IDs únicos")
        print(f"  page=2: {len(ids2)} IDs únicos")
        print(f"  Overlap: {len(ids1 & ids2)} | Novos em page=2: {len(ids2 - ids1)}")

        # Testar parâmetros alternativos de paginação
        print("\n=== StandVirtual - testar outros params de página ===")
        page_params = [
            "search[paging][current_page]=2",
            "search[offset]=32",
            "search[paging][offset]=32",
            "offset=32",
        ]
        for param in page_params:
            r = await client.get(f"{base}&{param}")
            ids = set(get_anuncio_ids(r.text))
            overlap = len(ids & ids1)
            print(f"  {param}: {len(ids)} IDs | overlap com p1: {overlap} | novos: {len(ids - ids1)}")

        # Segmentos corretos no StandVirtual
        print("\n=== StandVirtual - testar segmentos ===")
        segs = ["suv", "sedan", "hatchback", "estate", "coupe", "convertible",
                "minivan", "pickup", "van", "small-car", "compact", "saloon",
                "station-wagon", "off-road", "cabriolet"]
        for seg in segs:
            r = await client.get(
                f"https://www.standvirtual.com/carros?search[filter_enum_body_type][0]={seg}"
            )
            ids = set(get_anuncio_ids(r.text))
            print(f"  {seg}: {len(ids)} anúncios")

        # CustoJusto paginação
        print("\n=== CustoJusto - paginação ===")
        cj_base = "https://www.custojusto.pt/portugal/veiculos/carros-usados?pe=20000"
        for param in ["page=2", "offset=40", "pg=2"]:
            r = await client.get(f"{cj_base}&{param}")
            soup = BeautifulSoup(r.text, "lxml")
            tag = soup.find("script", {"id": "__NEXT_DATA__"})
            if tag:
                data = json.loads(tag.string)
                items = data["props"]["pageProps"].get("listItems", [])
                ids_cj = {i["listID"] for i in items}
                print(f"  {param}: {len(items)} items")

asyncio.run(test())
