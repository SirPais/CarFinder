"use client";

import { SearchResponse } from "@/lib/api";
import { AlertCircle } from "lucide-react";

const FONTE_LABELS: Record<string, string> = {
  standvirtual: "StandVirtual",
  olx: "OLX",
  custojusto: "CustoJusto",
  piscapisca: "Pisca Pisca",
};

const FONTE_DOTS: Record<string, string> = {
  standvirtual: "bg-orange-400",
  olx: "bg-violet-400",
  custojusto: "bg-emerald-400",
  piscapisca: "bg-rose-400",
};

const ERROS_IGNORADOS = ["olx", "piscapisca"];

interface Props {
  results: SearchResponse;
  sortBy: string;
  onSortChange: (sort: string) => void;
}

export default function ResultsHeader({ results, sortBy, onSortChange }: Props) {
  const errosReais = Object.entries(results.erros).filter(
    ([fonte]) => !ERROS_IGNORADOS.includes(fonte)
  );

  const fontesAtivas = Object.entries(results.por_fonte).filter(
    ([fonte, count]) =>
      count > 0 || (!ERROS_IGNORADOS.includes(fonte) && !results.erros[fonte])
  );

  return (
    <div className="mb-10 space-y-5">
      <div className="flex flex-col items-start justify-between gap-5 md:flex-row md:items-end">
        <div className="flex flex-col gap-3">
          <div className="flex items-baseline gap-2.5">
            <span className="font-display text-[44px] leading-none tracking-[-0.025em] text-[var(--display-ink)]">
              {results.total.toLocaleString("pt-PT")}
            </span>
            <span className="text-[13px] tracking-tight text-zinc-500">
              {results.total === 1 ? "anúncio único" : "anúncios únicos"}
            </span>
            {results.total_duplicados_removidos > 0 && (
              <span className="text-[12px] tracking-tight text-zinc-600">
                ({results.total_duplicados_removidos.toLocaleString("pt-PT")}{" "}
                duplicado
                {results.total_duplicados_removidos === 1 ? "" : "s"} agrupado
                {results.total_duplicados_removidos === 1 ? "" : "s"})
              </span>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-x-4 gap-y-1.5 text-[11.5px] text-zinc-500">
            {fontesAtivas.map(([fonte, count]) => (
              <span key={fonte} className="flex items-center gap-1.5">
                <span
                  className={`h-1 w-1 rounded-full ${FONTE_DOTS[fonte] ?? "bg-zinc-500"}`}
                />
                <span className="tracking-wide">
                  {FONTE_LABELS[fonte] ?? fonte}
                </span>
                <span className="font-mono tabular text-zinc-400">
                  {count.toLocaleString("pt-PT")}
                </span>
              </span>
            ))}
          </div>
        </div>

        <div className="flex items-center gap-2.5">
          <label
            htmlFor="sort"
            className="text-[10.5px] uppercase tracking-[0.2em] text-zinc-500"
          >
            Ordenar
          </label>
          <select
            id="sort"
            className="rounded-full border border-white/[0.08] bg-white/[0.02] px-4 py-2 text-[12.5px] text-zinc-200 transition-colors hover:border-white/[0.18] focus:border-white/40 focus:outline-none"
            value={sortBy}
            onChange={(e) => onSortChange(e.target.value)}
          >
            <option value="preco_asc" className="bg-zinc-900">
              Preço: mais barato
            </option>
            <option value="preco_desc" className="bg-zinc-900">
              Preço: mais caro
            </option>
            <option value="ano_desc" className="bg-zinc-900">
              Ano: mais recente
            </option>
            <option value="km_asc" className="bg-zinc-900">
              Km: menos quilómetros
            </option>
          </select>
        </div>
      </div>

      {errosReais.length > 0 && (
        <div className="flex items-start gap-2 rounded-2xl border border-amber-500/20 bg-amber-500/[0.05] px-4 py-3 text-[12px] text-amber-300">
          <AlertCircle size={14} className="mt-0.5 shrink-0" strokeWidth={2} />
          <div>
            <span className="font-medium">Alguns sites não responderam: </span>
            {errosReais.map(([fonte], i) => (
              <span key={fonte} className="font-medium text-amber-200">
                {FONTE_LABELS[fonte] ?? fonte}
                {i < errosReais.length - 1 ? ", " : ""}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
