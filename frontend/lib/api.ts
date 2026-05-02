import axios from "axios";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const api = axios.create({
  baseURL: `${API_URL}/api`,
  timeout: 30000,
  paramsSerializer: (params) => {
    const parts: string[] = [];
    for (const [key, value] of Object.entries(params)) {
      if (Array.isArray(value)) {
        value.forEach((v) => parts.push(`${key}=${encodeURIComponent(v)}`));
      } else {
        parts.push(`${key}=${encodeURIComponent(String(value))}`);
      }
    }
    return parts.join("&");
  },
});

export interface SearchFilters {
  marca?: string;
  modelo?: string;
  ano_min?: number;
  ano_max?: number;
  preco_min?: number;
  preco_max?: number;
  km_min?: number;
  km_max?: number;
  combustivel?: string;
  transmissao?: string;
  potencia_min?: number;
  potencia_max?: number;
  portas?: number;
  distrito?: string;
  segmento?: string;
}

export interface DuplicateRef {
  fonte: string;
  url: string;
  preco: number | null;
}

export interface Listing {
  id: string;
  titulo: string;
  preco: number | null;
  preco_texto: string;
  ano: number | null;
  km: number | null;
  combustivel: string | null;
  transmissao: string | null;
  potencia: string | null;
  localizacao: string | null;
  imagem: string | null;
  url: string;
  fonte: string;
  duplicados: DuplicateRef[];
}

export interface SearchResponse {
  listings: Listing[];
  total: number;
  total_bruto: number;
  total_duplicados_removidos: number;
  page: number;
  page_size: number;
  total_pages: number;
  sort: string;
  por_fonte: Record<string, number>;
  erros: Record<string, string>;
}

export interface SearchOptions {
  page?: number;
  page_size?: number;
  sort?: string;
}

export async function searchCarros(
  filters: SearchFilters,
  fontes?: string[],
  options: SearchOptions = {}
): Promise<SearchResponse> {
  const params: Record<string, unknown> = {};
  if (fontes) params.fontes = fontes;
  if (options.page) params.page = options.page;
  if (options.page_size) params.page_size = options.page_size;
  if (options.sort) params.sort = options.sort;
  const { data } = await api.post<SearchResponse>("/search", filters, { params });
  return data;
}

export async function getMarcas(): Promise<string[]> {
  const { data } = await api.get<{ marcas: string[] }>("/marcas");
  return data.marcas;
}

export async function getModelos(marca: string): Promise<string[]> {
  const { data } = await api.get<{ marca: string; modelos: string[] }>("/modelos", {
    params: { marca },
  });
  return data.modelos;
}
