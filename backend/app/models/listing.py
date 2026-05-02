from pydantic import BaseModel
from typing import Optional


class SearchFilters(BaseModel):
    marca: Optional[str] = None
    modelo: Optional[str] = None
    ano_min: Optional[int] = None
    ano_max: Optional[int] = None
    preco_min: Optional[int] = None
    preco_max: Optional[int] = None
    km_min: Optional[int] = None
    km_max: Optional[int] = None
    combustivel: Optional[str] = None  # gasolina, diesel, eletrico, hibrido
    transmissao: Optional[str] = None  # manual, automatico
    potencia_min: Optional[int] = None
    potencia_max: Optional[int] = None
    portas: Optional[int] = None
    distrito: Optional[str] = None
    segmento: Optional[str] = None  # suv, hatchback, sedan, estate, coupe, convertible, minivan, pickup


class DuplicateRef(BaseModel):
    fonte: str
    url: str
    preco: Optional[int] = None


class Listing(BaseModel):
    id: str
    titulo: str
    preco: Optional[int] = None
    preco_texto: str = ""
    ano: Optional[int] = None
    km: Optional[int] = None
    combustivel: Optional[str] = None
    transmissao: Optional[str] = None
    potencia: Optional[str] = None
    localizacao: Optional[str] = None
    imagem: Optional[str] = None
    url: str
    fonte: str  # standvirtual | olx | custojusto | piscapisca
    # Cross-site duplicates: same car listed on other fontes
    duplicados: list[DuplicateRef] = []


class SearchResult(BaseModel):
    listings: list[Listing]
    total: int
    fonte: str
    erro: Optional[str] = None
