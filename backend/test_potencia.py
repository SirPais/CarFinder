import asyncio
import httpx
import json
from bs4 import BeautifulSoup
from curl_cffi.requests import AsyncSession

async def test_sv():
    print("=== StandVirtual ===")
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    }
    async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
        r = await client.get("https://www.standvirtual.com/carros/renault/desde-2020?search[filter_float_price:to]=22000", headers=headers)
        soup = BeautifulSoup(r.text, "lxml")
        art = soup.select("article")
        if art:
            for tag in art[0].find_all("style"):
                tag.decompose()
            texts = [t.strip() for t in art[0].stripped_strings if t.strip() and len(t.strip()) > 1]
            print(f"Textos 1º anúncio: {texts[:20]}")

async def test_cj():
    print("\n=== CustoJusto ===")
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    }
    async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
        r = await client.get("https://www.custojusto.pt/portugal/veiculos/carros-usados/renault?rs=40&pe=22", headers=headers)
        soup = BeautifulSoup(r.text, "lxml")
        tag = soup.find("script", {"id": "__NEXT_DATA__"})
        if tag:
            data = json.loads(tag.string)
            items = data["props"]["pageProps"].get("listItems", [])
            if items:
                print(f"Campos do 1º item: {list(items[0].keys())}")
                print(f"Params: {items[0].get('params', {})}")
                print(f"Item completo: {json.dumps(items[0], indent=2)[:800]}")

async def test_pp():
    print("\n=== PiscaPisca ===")
    async with AsyncSession() as session:
        r = await session.get(
            "https://www.piscapisca.pt/carros/renault/?ano-de=2020&preco-ate=22000",
            impersonate="chrome120",
            timeout=15
        )
        soup = BeautifulSoup(r.text, "lxml")
        cards = soup.select(".flip-card")
        if cards:
            card = cards[0]
            for tag in card.find_all("style"):
                tag.decompose()
            texts = [t.strip() for t in card.stripped_strings if t.strip() and len(t.strip()) > 1]
            print(f"Textos 1º card: {texts[:20]}")

async def main():
    await test_sv()
    await test_cj()
    await test_pp()

asyncio.run(main())
