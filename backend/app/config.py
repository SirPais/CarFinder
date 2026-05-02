from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    redis_url: str = "redis://localhost:6379"
    database_url: str = "postgresql+asyncpg://carros:carros@localhost:5432/carros"
    cache_ttl: int = 1800  # 30 minutos

    # Scraping — todos configuráveis via env, sem hard-coding
    scraper_request_timeout: int = 25
    scraper_max_concurrent_pages: int = 8  # paralelismo por scraper (evita 429)
    # Sanity ceiling: protege contra extraction bugs (e.g. totalCount corrompido).
    # Não é cap de resultados; é uma rede de segurança. 1000 págs × ~70/pág = 70k+ anúncios.
    scraper_safety_max_pages: int = 1000
    # CustoJusto enriquece com fetch por anúncio (km, fuel, gearbox). Acima deste
    # threshold, salta enriquecimento para a busca não demorar minutos.
    scraper_enrich_max_listings: int = 200
    scraper_enrich_concurrency: int = 15

    class Config:
        env_file = ".env"


settings = Settings()
