import asyncio
import httpx
import json
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-PT,pt;q=0.9,en;q=0.8",
}

def extract_next_data(html: str, label: str):
    soup = BeautifulSoup(html, "lxml")
    tag = soup.find("script", {"id": "__NEXT_DATA__"})
    if not tag:
        print(f"  [{label}] Sem __NEXT_DATA__")
        return
    data = json.loads(tag.string)
    print(f"  [{label}] __NEXT_DATA__ keys: {list(data.keys())}")
    # Tentar encontrar listings dentro dos props
    text = json.dumps(data)
    # Mostrar uma amostra
    print(f"  [{label}] Tamanho JSON: {len(text)} chars")
    # Procurar por campos típicos de anúncios
    for keyword in ["listing", "offers", "ads", "items", "results", "carros", "vehicles"]:
        if keyword in text.lower():
            print(f"  [{label}] Contém '{keyword}'")
    # Mostrar props.pageProps keys
    page_props = data.get("props", {}).get("pageProps", {})
    print(f"  [{label}] pageProps keys: {list(page_props.keys())[:10]}")
    # Mostrar primeiro nível de cada key
    for k, v in list(page_props.items())[:5]:
        if isinstance(v, list):
            print(f"    {k}: lista com {len(v)} items")
            if v:
                print(f"      1º item keys: {list(v[0].keys()) if isinstance(v[0], dict) else str(v[0])[:100]}")
        elif isinstance(v, dict):
            print(f"    {k}: dict com keys {list(v.keys())[:8]}")
        else:
            print(f"    {k}: {str(v)[:100]}")

async def test_olx_card(html: str):
    """Extrai texto das cards OLX ignorando CSS-in-JS"""
    soup = BeautifulSoup(html, "lxml")
    cards = soup.select("[data-cy='l-card']")
    print(f"\n=== OLX - {len(cards)} cards ===")
    if cards:
        card = cards[0]
        # Só texto e links, sem style tags
        for style in card.find_all("style"):
            style.decompose()
        links = card.find_all("a", href=True)
        print(f"  Links: {[a['href'] for a in links[:3]]}")
        # Textos
        texts = [t.strip() for t in card.stripped_strings if t.strip()]
        print(f"  Textos: {texts[:15]}")
        # Imagens
        imgs = card.find_all("img", src=True)
        print(f"  Imgs: {[i['src'][:80] for i in imgs[:2]]}")

async def test():
    async with httpx.AsyncClient(timeout=15, follow_redirects=True, headers=HEADERS) as client:

        print("\n=== STANDVIRTUAL __NEXT_DATA__ ===")
        r = await client.get("https://www.standvirtual.com/carros?search[filter_float_price:to]=20000")
        extract_next_data(r.text, "standvirtual")

        print("\n=== CUSTOJUSTO __NEXT_DATA__ ===")
        r = await client.get("https://www.custojusto.pt/portugal/carros?pe=20000&ys=2020")
        extract_next_data(r.text, "custojusto")

        print("\n=== OLX CARDS ===")
        r = await client.get("https://www.olx.pt/carros-motos-e-barcos/?search[filter_float_price:to]=20000")
        await test_olx_card(r.text)

asyncio.run(test())
