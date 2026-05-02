"use client";

import { useState } from "react";
import { Search } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { useQuery } from "@tanstack/react-query";
import { SearchFilters, getModelos } from "@/lib/api";

const COMBUSTIVEIS = ["Gasolina", "Diesel", "Elétrico", "Híbrido", "GPL"];
const TRANSMISSOES = ["Manual", "Automático"];
const ANOS = Array.from({ length: 35 }, (_, i) => 2025 - i);

// Presets para combobox (datalist) — valores típicos do mercado PT
const PRECO_MIN_PRESETS = [1000, 2500, 5000, 7500, 10000, 15000, 20000, 25000, 30000, 50000];
const PRECO_MAX_PRESETS = [5000, 10000, 15000, 20000, 25000, 30000, 40000, 50000, 75000, 100000];
const KM_MIN_PRESETS = [0, 25000, 50000, 75000, 100000, 150000];
const KM_MAX_PRESETS = [25000, 50000, 75000, 100000, 150000, 200000, 250000];
const POTENCIA_MIN_PRESETS = [75, 100, 130, 150, 200, 250, 300];
const POTENCIA_MAX_PRESETS = [100, 150, 200, 250, 300, 400, 500];

const formatEuro = (v: number) => `${v.toLocaleString("pt-PT")} €`;
const formatKm = (v: number) => `${v.toLocaleString("pt-PT")} km`;
const formatCv = (v: number) => `${v} cv`;

// Extrai o número de uma string como "25 000 €" ou "150 km" → 25000 / 150
const parseNumericInput = (s: string): number | undefined => {
  const digits = s.replace(/\D/g, "");
  return digits ? Number(digits) : undefined;
};
const SEGMENTOS = [
  { valor: "suv", label: "SUV / Todo-o-terreno" },
  { valor: "hatchback", label: "Hatchback" },
  { valor: "sedan", label: "Berlina (Sedan)" },
  { valor: "estate", label: "Carrinha (Estate)" },
  { valor: "coupe", label: "Coupé" },
  { valor: "convertible", label: "Cabrio / Descapotável" },
  { valor: "minivan", label: "Monovolume (MPV)" },
  { valor: "pickup", label: "Pickup" },
];

interface Props {
  marcas: string[];
  onSearch: (filters: SearchFilters, fontes: string[]) => void;
  loading: boolean;
}

const FONTES = [
  { id: "standvirtual", label: "StandVirtual" },
  { id: "olx", label: "OLX" },
  { id: "custojusto", label: "CustoJusto" },
  { id: "piscapisca", label: "Pisca Pisca" },
];

const FIELD =
  "w-full rounded-lg border border-zinc-700/80 bg-zinc-800/60 px-3 py-2 text-sm text-zinc-100 transition-colors duration-150 placeholder:text-zinc-500 hover:border-zinc-600 focus:border-blue-500/80 focus:outline-none focus:ring-2 focus:ring-blue-500/20";

const NUM_FIELD = `${FIELD} font-mono tabular`;

const LABEL = "mb-1.5 block text-[11.5px] font-medium uppercase tracking-wide text-zinc-400";

export default function SearchForm({ marcas, onSearch, loading }: Props) {
  const [filters, setFilters] = useState<SearchFilters>({});
  const [fontesAtivas, setFontesAtivas] = useState<string[]>(
    FONTES.map((f) => f.id)
  );

  const set = (key: keyof SearchFilters, value: string | number | undefined) => {
    setFilters((prev) => ({ ...prev, [key]: value || undefined }));
  };

  const { data: modelos = [], isFetching: loadingModelos } = useQuery({
    queryKey: ["modelos", filters.marca],
    queryFn: () => getModelos(filters.marca!),
    enabled: !!filters.marca,
  });

  const toggleFonte = (id: string) => {
    setFontesAtivas((prev) =>
      prev.includes(id) ? prev.filter((f) => f !== id) : [...prev, id]
    );
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSearch(filters, fontesAtivas);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      {/* Sites a pesquisar */}
      <div>
        <p className={LABEL}>Pesquisar em</p>
        <div className="flex flex-wrap gap-1.5">
          {FONTES.map((fonte) => {
            const active = fontesAtivas.includes(fonte.id);
            return (
              <button
                key={fonte.id}
                type="button"
                onClick={() => toggleFonte(fonte.id)}
                aria-pressed={active}
                className={`press rounded-full px-3 py-1.5 text-[12.5px] font-medium ring-1 ring-inset transition-colors duration-150 ${
                  active
                    ? "bg-blue-500/15 text-blue-300 ring-blue-400/30"
                    : "bg-zinc-800/60 text-zinc-400 ring-zinc-700/60 hover:text-zinc-200 hover:ring-zinc-600"
                }`}
              >
                {fonte.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* Marca e Modelo */}
      <div className="grid grid-cols-2 gap-3">
        <div>
          <label className={LABEL}>Marca</label>
          <select
            className={FIELD}
            onChange={(e) =>
              setFilters((prev) => ({
                ...prev,
                marca: e.target.value || undefined,
                modelo: undefined,
              }))
            }
            value={filters.marca || ""}
          >
            <option value="">Todas</option>
            {marcas.map((m) => (
              <option key={m} value={m}>
                {m}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className={LABEL}>Modelo</label>
          <select
            className={`${FIELD} disabled:cursor-not-allowed disabled:opacity-50`}
            onChange={(e) => set("modelo", e.target.value)}
            value={filters.modelo || ""}
            disabled={!filters.marca || loadingModelos}
          >
            <option value="">
              {!filters.marca
                ? "Escolhe a marca"
                : loadingModelos
                ? "A carregar..."
                : "Todos"}
            </option>
            {modelos.map((m) => (
              <option key={m} value={m}>
                {m}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Preço */}
      <div>
        <label className={LABEL}>Preço (€)</label>
        <div className="grid grid-cols-2 gap-2">
          <input
            type="text"
            inputMode="numeric"
            list="preco-min-presets"
            placeholder="Mínimo"
            className={NUM_FIELD}
            onChange={(e) => set("preco_min", parseNumericInput(e.target.value))}
          />
          <input
            type="text"
            inputMode="numeric"
            list="preco-max-presets"
            placeholder="Máximo"
            className={NUM_FIELD}
            onChange={(e) => set("preco_max", parseNumericInput(e.target.value))}
          />
          <datalist id="preco-min-presets">
            {PRECO_MIN_PRESETS.map((v) => (
              <option key={v} value={formatEuro(v)} />
            ))}
          </datalist>
          <datalist id="preco-max-presets">
            {PRECO_MAX_PRESETS.map((v) => (
              <option key={v} value={formatEuro(v)} />
            ))}
          </datalist>
        </div>
      </div>

      {/* Ano */}
      <div>
        <label className={LABEL}>Ano</label>
        <div className="grid grid-cols-2 gap-2">
          <select
            className={NUM_FIELD}
            onChange={(e) => set("ano_min", Number(e.target.value))}
            value={filters.ano_min || ""}
          >
            <option value="">De</option>
            {ANOS.map((a) => (
              <option key={a} value={a}>
                {a}
              </option>
            ))}
          </select>
          <select
            className={NUM_FIELD}
            onChange={(e) => set("ano_max", Number(e.target.value))}
            value={filters.ano_max || ""}
          >
            <option value="">Até</option>
            {ANOS.map((a) => (
              <option key={a} value={a}>
                {a}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Quilómetros */}
      <div>
        <label className={LABEL}>Quilómetros</label>
        <div className="grid grid-cols-2 gap-2">
          <input
            type="text"
            inputMode="numeric"
            list="km-min-presets"
            placeholder="Mínimo"
            className={NUM_FIELD}
            onChange={(e) => set("km_min", parseNumericInput(e.target.value))}
          />
          <input
            type="text"
            inputMode="numeric"
            list="km-max-presets"
            placeholder="Máximo"
            className={NUM_FIELD}
            onChange={(e) => set("km_max", parseNumericInput(e.target.value))}
          />
          <datalist id="km-min-presets">
            {KM_MIN_PRESETS.map((v) => (
              <option key={v} value={formatKm(v)} />
            ))}
          </datalist>
          <datalist id="km-max-presets">
            {KM_MAX_PRESETS.map((v) => (
              <option key={v} value={formatKm(v)} />
            ))}
          </datalist>
        </div>
      </div>

      {/* Combustível e Transmissão */}
      <div className="grid grid-cols-2 gap-3">
        <div>
          <label className={LABEL}>Combustível</label>
          <select
            className={FIELD}
            onChange={(e) => set("combustivel", e.target.value)}
            value={filters.combustivel || ""}
          >
            <option value="">Todos</option>
            {COMBUSTIVEIS.map((c) => (
              <option key={c} value={c.toLowerCase()}>
                {c}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className={LABEL}>Transmissão</label>
          <select
            className={FIELD}
            onChange={(e) => set("transmissao", e.target.value)}
            value={filters.transmissao || ""}
          >
            <option value="">Todas</option>
            {TRANSMISSOES.map((t) => (
              <option key={t} value={t.toLowerCase()}>
                {t}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Potência */}
      <div>
        <label className={LABEL}>Potência (cv)</label>
        <div className="grid grid-cols-2 gap-2">
          <input
            type="text"
            inputMode="numeric"
            list="potencia-min-presets"
            placeholder="Mínimo"
            className={NUM_FIELD}
            onChange={(e) => set("potencia_min", parseNumericInput(e.target.value))}
          />
          <input
            type="text"
            inputMode="numeric"
            list="potencia-max-presets"
            placeholder="Máximo"
            className={NUM_FIELD}
            onChange={(e) => set("potencia_max", parseNumericInput(e.target.value))}
          />
          <datalist id="potencia-min-presets">
            {POTENCIA_MIN_PRESETS.map((v) => (
              <option key={v} value={formatCv(v)} />
            ))}
          </datalist>
          <datalist id="potencia-max-presets">
            {POTENCIA_MAX_PRESETS.map((v) => (
              <option key={v} value={formatCv(v)} />
            ))}
          </datalist>
        </div>
      </div>

      {/* Segmento */}
      <div>
        <label className={LABEL}>Segmento</label>
        <select
          className={FIELD}
          onChange={(e) => set("segmento", e.target.value)}
          value={filters.segmento || ""}
        >
          <option value="">Todos</option>
          {SEGMENTOS.map((s) => (
            <option key={s.valor} value={s.valor}>
              {s.label}
            </option>
          ))}
        </select>
      </div>

      <button
        type="submit"
        disabled={loading || fontesAtivas.length === 0}
        className="press focus-ring relative w-full overflow-hidden rounded-lg bg-blue-500 px-6 py-2.5 text-sm font-semibold text-white shadow-[0_8px_24px_-8px_rgba(59,130,246,0.5)] transition-all duration-200 hover:bg-blue-400 disabled:cursor-not-allowed disabled:bg-zinc-700 disabled:text-zinc-400 disabled:shadow-none"
      >
        <AnimatePresence mode="wait" initial={false}>
          {loading ? (
            <motion.span
              key="loading"
              initial={{ opacity: 0, transform: "translateY(4px)" }}
              animate={{ opacity: 1, transform: "translateY(0px)" }}
              exit={{ opacity: 0, transform: "translateY(-4px)" }}
              transition={{ duration: 0.18, ease: [0.23, 1, 0.32, 1] }}
              className="flex items-center justify-center gap-2"
            >
              <span className="h-3.5 w-3.5 animate-spin rounded-full border-[1.5px] border-white/40 border-t-white" />
              A pesquisar...
            </motion.span>
          ) : (
            <motion.span
              key="idle"
              initial={{ opacity: 0, transform: "translateY(4px)" }}
              animate={{ opacity: 1, transform: "translateY(0px)" }}
              exit={{ opacity: 0, transform: "translateY(-4px)" }}
              transition={{ duration: 0.18, ease: [0.23, 1, 0.32, 1] }}
              className="flex items-center justify-center gap-2"
            >
              <Search size={16} strokeWidth={2.25} />
              Pesquisar
            </motion.span>
          )}
        </AnimatePresence>
      </button>
    </form>
  );
}
