import unicodedata
from abc import ABC, abstractmethod
from app.models.listing import SearchFilters, SearchResult


def normalize_key(s: str) -> str:
    """Lowercase + strip de diacríticos. Garante que 'Automático', 'AUTOMATICO',
    'automático' e 'automatico' caem todos no mesmo bucket de filtros."""
    if not s:
        return ""
    return "".join(
        c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn"
    )


class BaseScraper(ABC):
    nome: str = ""

    @abstractmethod
    async def search(self, filters: SearchFilters) -> SearchResult:
        pass

    def _parse_preco(self, texto: str) -> int | None:
        if not texto:
            return None
        numeros = "".join(c for c in texto if c.isdigit())
        return int(numeros) if numeros else None

    def _parse_km(self, texto: str) -> int | None:
        if not texto:
            return None
        numeros = "".join(c for c in texto if c.isdigit())
        return int(numeros) if numeros else None

    def _parse_ano(self, texto: str) -> int | None:
        if not texto:
            return None
        for part in texto.split():
            if part.isdigit() and len(part) == 4:
                return int(part)
        return None
