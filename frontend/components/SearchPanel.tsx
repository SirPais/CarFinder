"use client";

import { forwardRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ArrowRight, ChevronDown } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { SearchFilters, getModelos } from "@/lib/api";

const COMBUSTIVEIS = ["Gasolina", "Diesel", "Elétrico", "Híbrido", "GPL"];
const ANOS = Array.from({ length: 35 }, (_, i) => 2025 - i);
const PRECO_PRESETS = [5000, 10000, 15000, 20000, 30000, 50000, 75000, 100000];

const ALL_SOURCES = ["standvirtual", "olx", "custojusto", "piscapisca"];

const formatEuro = (v: number) => `${v.toLocaleString("pt-PT")} €`;
const parseNumericInput = (s: string): number | undefined => {
  const digits = s.replace(/\D/g, "");
  return digits ? Number(digits) : undefined;
};

interface Field {
  label: string;
  children: React.ReactNode;
}

function ConfigField({ label, children }: Field) {
  return (
    <div className="group relative flex min-w-0 flex-1 flex-col px-5 py-4 first:pl-7 last:pr-7">
      <span className="mb-1 text-[10px] font-medium uppercase tracking-[0.2em] text-zinc-500">
        {label}
      </span>
      <div className="relative">{children}</div>
    </div>
  );
}

const NATIVE_SELECT =
  "peer relative w-full appearance-none bg-transparent pr-6 text-[15px] font-medium tracking-tight text-white outline-none focus:outline-none";

const ChevronDecoration = () => (
  <ChevronDown
    size={14}
    strokeWidth={2}
    className="pointer-events-none absolute right-0 top-1/2 -translate-y-1/2 text-zinc-500 transition-colors peer-focus:text-white"
  />
);

interface Props {
  marcas: string[];
  loading: boolean;
  onSearch: (filters: SearchFilters, fontes: string[]) => void;
}

const SearchPanel = forwardRef<HTMLDivElement, Props>(
  ({ marcas, loading, onSearch }, ref) => {
    const [filters, setFilters] = useState<SearchFilters>({});

    const set = (key: keyof SearchFilters, value: string | number | undefined) => {
      setFilters((prev) => ({ ...prev, [key]: value || undefined }));
    };

    const { data: modelos = [], isFetching: loadingModelos } = useQuery({
      queryKey: ["modelos", filters.marca],
      queryFn: () => getModelos(filters.marca!),
      enabled: !!filters.marca,
    });

    const handleSubmit = (e: React.FormEvent) => {
      e.preventDefault();
      onSearch(filters, ALL_SOURCES);
    };

    return (
      <section
        id="search"
        ref={ref}
        className="relative scroll-mt-12 px-6 pt-32 pb-20 md:px-10 md:pt-40"
      >
        {/* Ambient warm glow above panel — counter-light, subtle */}
        <div
          aria-hidden
          className="pointer-events-none absolute inset-x-0 -top-20 h-[420px] -z-10"
          style={{
            background:
              "radial-gradient(ellipse 60% 50% at 50% 0%, color-mix(in oklch, var(--accent) 12%, transparent), transparent 70%)",
          }}
        />

        <div className="mx-auto max-w-7xl">
          {/* Section eyebrow + title */}
          <motion.div
            initial={{ opacity: 0, transform: "translateY(20px)" }}
            whileInView={{ opacity: 1, transform: "translateY(0px)" }}
            viewport={{ once: true, margin: "-100px" }}
            transition={{ duration: 0.8, ease: [0.22, 1, 0.36, 1] }}
            className="mb-12 flex flex-col items-start gap-6 md:mb-16 md:flex-row md:items-end md:justify-between"
          >
            <div>
              <div className="mb-5 flex items-center gap-2 text-[11px] uppercase tracking-[0.22em] text-zinc-500">
                <span className="font-mono tabular text-zinc-400">02</span>
                <span className="h-px w-6 bg-zinc-700" />
                Configurador
              </div>
              <h2 className="font-display text-[clamp(40px,6vw,72px)] leading-[0.95] tracking-[-0.025em] text-[var(--display-ink)]">
                Configura a tua{" "}
                <span className="italic text-white/75">pesquisa</span>
              </h2>
            </div>
            <p className="max-w-sm text-[14px] leading-relaxed text-zinc-500">
              Cinco campos. Resultados de quatro plataformas em segundos.
              Ajusta livremente a qualquer momento.
            </p>
          </motion.div>

          {/* Horizontal configurator panel */}
          <motion.form
            onSubmit={handleSubmit}
            initial={{ opacity: 0, transform: "translateY(24px)" }}
            whileInView={{ opacity: 1, transform: "translateY(0px)" }}
            viewport={{ once: true, margin: "-80px" }}
            transition={{ duration: 0.9, ease: [0.22, 1, 0.36, 1], delay: 0.1 }}
            className="group/panel relative overflow-hidden rounded-[28px] border border-white/[0.07] bg-gradient-to-b from-white/[0.04] to-white/[0.015] shadow-[0_40px_80px_-40px_rgba(0,0,0,0.7),inset_0_1px_0_rgba(255,255,255,0.06)] backdrop-blur-xl"
          >
            <div className="flex flex-col divide-y divide-white/[0.06] md:flex-row md:divide-x md:divide-y-0">
              <ConfigField label="Marca">
                <select
                  className={NATIVE_SELECT}
                  value={filters.marca || ""}
                  onChange={(e) =>
                    setFilters((prev) => ({
                      ...prev,
                      marca: e.target.value || undefined,
                      modelo: undefined,
                    }))
                  }
                >
                  <option value="" className="bg-zinc-900">
                    Qualquer
                  </option>
                  {marcas.map((m) => (
                    <option key={m} value={m} className="bg-zinc-900">
                      {m}
                    </option>
                  ))}
                </select>
                <ChevronDecoration />
              </ConfigField>

              <ConfigField label="Modelo">
                <select
                  className={`${NATIVE_SELECT} disabled:cursor-not-allowed disabled:text-zinc-600`}
                  value={filters.modelo || ""}
                  onChange={(e) => set("modelo", e.target.value)}
                  disabled={!filters.marca || loadingModelos}
                >
                  <option value="" className="bg-zinc-900">
                    {!filters.marca
                      ? "Escolhe a marca"
                      : loadingModelos
                      ? "A carregar…"
                      : "Qualquer"}
                  </option>
                  {modelos.map((m) => (
                    <option key={m} value={m} className="bg-zinc-900">
                      {m}
                    </option>
                  ))}
                </select>
                <ChevronDecoration />
              </ConfigField>

              <ConfigField label="Ano desde">
                <select
                  className={NATIVE_SELECT}
                  value={filters.ano_min || ""}
                  onChange={(e) =>
                    set("ano_min", e.target.value ? Number(e.target.value) : undefined)
                  }
                >
                  <option value="" className="bg-zinc-900">
                    Qualquer
                  </option>
                  {ANOS.map((a) => (
                    <option key={a} value={a} className="bg-zinc-900">
                      {a}
                    </option>
                  ))}
                </select>
                <ChevronDecoration />
              </ConfigField>

              <ConfigField label="Preço máximo">
                <input
                  type="text"
                  inputMode="numeric"
                  list="preco-max-presets"
                  placeholder="Sem limite"
                  className="w-full bg-transparent text-[15px] font-medium tracking-tight text-white outline-none placeholder:font-normal placeholder:text-zinc-500"
                  onChange={(e) =>
                    set("preco_max", parseNumericInput(e.target.value))
                  }
                />
                <datalist id="preco-max-presets">
                  {PRECO_PRESETS.map((v) => (
                    <option key={v} value={formatEuro(v)} />
                  ))}
                </datalist>
              </ConfigField>

              <ConfigField label="Combustível">
                <select
                  className={NATIVE_SELECT}
                  value={filters.combustivel || ""}
                  onChange={(e) => set("combustivel", e.target.value)}
                >
                  <option value="" className="bg-zinc-900">
                    Qualquer
                  </option>
                  {COMBUSTIVEIS.map((c) => (
                    <option
                      key={c}
                      value={c.toLowerCase()}
                      className="bg-zinc-900"
                    >
                      {c}
                    </option>
                  ))}
                </select>
                <ChevronDecoration />
              </ConfigField>

              {/* Search button — full-height, distinct surface */}
              <div className="flex shrink-0 p-2">
                <button
                  type="submit"
                  disabled={loading}
                  className="press focus-ring group relative inline-flex h-full w-full items-center justify-center gap-3 overflow-hidden rounded-[20px] bg-white px-6 py-4 text-[14px] font-semibold tracking-tight text-zinc-900 shadow-[0_8px_24px_-12px_rgba(255,255,255,0.4)] transition-colors hover:bg-zinc-100 disabled:cursor-not-allowed disabled:bg-white/40 disabled:text-zinc-600 md:min-w-[160px]"
                >
                  <AnimatePresence mode="wait" initial={false}>
                    {loading ? (
                      <motion.span
                        key="loading"
                        initial={{ opacity: 0, transform: "translateY(4px)" }}
                        animate={{ opacity: 1, transform: "translateY(0px)" }}
                        exit={{ opacity: 0, transform: "translateY(-4px)" }}
                        transition={{ duration: 0.18 }}
                        className="flex items-center gap-2"
                      >
                        <span className="h-3.5 w-3.5 animate-spin rounded-full border-[1.5px] border-zinc-900/30 border-t-zinc-900" />
                        A pesquisar
                      </motion.span>
                    ) : (
                      <motion.span
                        key="idle"
                        initial={{ opacity: 0, transform: "translateY(4px)" }}
                        animate={{ opacity: 1, transform: "translateY(0px)" }}
                        exit={{ opacity: 0, transform: "translateY(-4px)" }}
                        transition={{ duration: 0.18 }}
                        className="flex items-center gap-2"
                      >
                        Pesquisar
                        <ArrowRight
                          size={15}
                          strokeWidth={2.5}
                          className="transition-transform duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] group-hover:translate-x-0.5"
                        />
                      </motion.span>
                    )}
                  </AnimatePresence>
                </button>
              </div>
            </div>
          </motion.form>

          {/* Sources note — small, calm */}
          <motion.p
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.8, delay: 0.3 }}
            className="mt-6 flex flex-wrap items-center gap-x-5 gap-y-2 text-[11.5px] text-zinc-500"
          >
            <span className="uppercase tracking-[0.18em]">A pesquisar em</span>
            <span className="flex items-center gap-1.5">
              <span className="h-1 w-1 rounded-full bg-orange-400" />
              StandVirtual
            </span>
            <span className="flex items-center gap-1.5">
              <span className="h-1 w-1 rounded-full bg-violet-400" />
              OLX
            </span>
            <span className="flex items-center gap-1.5">
              <span className="h-1 w-1 rounded-full bg-emerald-400" />
              CustoJusto
            </span>
            <span className="flex items-center gap-1.5">
              <span className="h-1 w-1 rounded-full bg-rose-400" />
              Pisca Pisca
            </span>
          </motion.p>
        </div>
      </section>
    );
  }
);

SearchPanel.displayName = "SearchPanel";
export default SearchPanel;
