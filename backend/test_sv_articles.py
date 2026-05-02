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

        articles = soup.select("article")
        print(f"Total articles: {len(articles)}")

        for i, art in enumerate(articles[:5]):
            # Remover style tags
            for tag in art.find_all("style"):
                tag.decompose()

            # Links
            links = art.find_all("a", href=True)
            hrefs = [a["href"] for a in links if "anuncio" in a.get("href", "")]

            # Imagens
            imgs = art.find_all("img")
            img_src = imgs[0].get("src", "") if imgs else ""

            # Textos
            texts = [t.strip() for t in art.stripped_strings if t.strip() and len(t.strip()) > 1]

            print(f"\n--- Card {i+1} ---")
            print(f"  URL: {hrefs[0] if hrefs else 'N/A'}")
            print(f"  Img: {img_src[:80]}")
            print(f"  Textos: {texts[:15]}")

        # Também verificar se há JSON de anúncios noutros scripts
        print("\n\n=== SCRIPTS COM DADOS ===")
        scripts = soup.find_all("script", type="application/json")
        print(f"Scripts application/json: {len(scripts)}")
        for s in scripts[:3]:
            try:
                d = json.loads(s.string)
                print(f"  Keys: {list(d.keys())[:5]} | Size: {len(s.string)}")
            except:
                pass

asyncio.run(test())
