"use client";

import { ChevronLeft, ChevronRight } from "lucide-react";

interface Props {
  page: number;
  totalPages: number;
  onChange: (page: number) => void;
  disabled?: boolean;
}

function buildRange(page: number, totalPages: number): (number | null)[] {
  if (totalPages <= 7) {
    return Array.from({ length: totalPages }, (_, i) => i + 1);
  }
  const pages: (number | null)[] = [1];
  const left = Math.max(2, page - 1);
  const right = Math.min(totalPages - 1, page + 1);
  if (left > 2) pages.push(null);
  for (let p = left; p <= right; p++) pages.push(p);
  if (right < totalPages - 1) pages.push(null);
  pages.push(totalPages);
  return pages;
}

const BASE =
  "press focus-ring h-10 min-w-10 rounded-full text-[13px] font-medium tabular transition-colors duration-200";
const INACTIVE =
  "border border-white/[0.07] bg-white/[0.02] text-zinc-300 hover:border-white/[0.18] hover:bg-white/[0.05] hover:text-white";
const ACTIVE =
  "bg-white text-zinc-900 hover:bg-zinc-100 border border-transparent";
const DISABLED = "opacity-30 cursor-not-allowed hover:bg-white/[0.02] hover:border-white/[0.07]";

export default function Pagination({ page, totalPages, onChange, disabled }: Props) {
  if (totalPages <= 1) return null;

  const pages = buildRange(page, totalPages);
  const prevDisabled = disabled || page <= 1;
  const nextDisabled = disabled || page >= totalPages;

  return (
    <nav
      className="mt-14 flex flex-wrap items-center justify-center gap-2"
      aria-label="Paginação"
    >
      <button
        type="button"
        onClick={() => onChange(page - 1)}
        disabled={prevDisabled}
        className={`${BASE} ${INACTIVE} ${prevDisabled ? DISABLED : ""} flex items-center gap-1.5 px-4`}
        aria-label="Página anterior"
      >
        <ChevronLeft size={15} strokeWidth={2.25} />
        <span className="hidden sm:inline">Anterior</span>
      </button>

      {pages.map((p, i) =>
        p === null ? (
          <span
            key={`gap-${i}`}
            className="px-1 text-zinc-600 select-none"
            aria-hidden
          >
            …
          </span>
        ) : (
          <button
            type="button"
            key={p}
            onClick={() => onChange(p)}
            disabled={disabled}
            aria-current={p === page ? "page" : undefined}
            className={`${BASE} ${p === page ? ACTIVE : INACTIVE} ${disabled ? DISABLED : ""} px-3`}
          >
            {p}
          </button>
        )
      )}

      <button
        type="button"
        onClick={() => onChange(page + 1)}
        disabled={nextDisabled}
        className={`${BASE} ${INACTIVE} ${nextDisabled ? DISABLED : ""} flex items-center gap-1.5 px-4`}
        aria-label="Página seguinte"
      >
        <span className="hidden sm:inline">Seguinte</span>
        <ChevronRight size={15} strokeWidth={2.25} />
      </button>
    </nav>
  );
}
