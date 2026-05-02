from app.scrapers.base import BaseScraper
from app.models.listing import SearchFilters, SearchResult

# OLX Portugal redireciona anúncios de carros para StandVirtual (mesma empresa).
# Os resultados já estão incluídos no scraper do StandVirtual.


class OlxScraper(BaseScraper):
    nome = "olx"

    async def search(self, filters: SearchFilters) -> SearchResult:
        return SearchResult(
            listings=[],
            total=0,
            fonte=self.nome,
            erro="OLX Portugal redireciona carros para StandVirtual (já incluído)",
        )
