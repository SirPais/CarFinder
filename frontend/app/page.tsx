"use client";

import { useEffect, useRef, useState } from "react";
import { Car } from "lucide-react";
import { motion, AnimatePresence, type Variants } from "framer-motion";
import Hero from "@/components/Hero";
import SearchPanel from "@/components/SearchPanel";
import ListingCard from "@/components/ListingCard";
import ResultsHeader from "@/components/ResultsHeader";
import Pagination from "@/components/Pagination";
import { SkeletonGrid } from "@/components/SkeletonCard";
import { SearchFilters, searchCarros, getMarcas } from "@/lib/api";
import { useQuery, keepPreviousData } from "@tanstack/react-query";

const PAGE_SIZE = 24;

function smoothScrollTo(target: HTMLElement | string, offset = 0) {
  if (typeof window === "undefined") return;
  const el =
    typeof target === "string" ? document.getElementById(target) : target;
  if (!el) return;

  const top = el.getBoundingClientRect().top + window.scrollY - offset;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    window.scrollTo(0, top);
    return;
  }

  const startY = window.scrollY;
  const distance = top - startY;
  const duration = Math.min(900, 380 + Math.abs(distance) * 0.22);
  const start = performance.now();
  const easeOutQuint = (t: number) => 1 - Math.pow(1 - t, 5);

  const step = (now: number) => {
    const t = Math.min((now - start) / duration, 1);
    window.scrollTo(0, startY + distance * easeOutQuint(t));
    if (t < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

const fadeIn: Variants = {
  hidden: { opacity: 0, transform: "translateY(8px)" },
  visible: {
    opacity: 1,
    transform: "translateY(0px)",
    transition: { duration: 0.36, ease: [0.23, 1, 0.32, 1] },
  },
  exit: {
    opacity: 0,
    transition: { duration: 0.18, ease: [0.4, 0, 1, 1] },
  },
};

const gridVariants: Variants = {
  hidden: {},
  visible: {
    transition: {
      staggerChildren: 0.05,
      delayChildren: 0.05,
    },
  },
};

export default function Home() {
  const [searchInput, setSearchInput] = useState<{
    filters: SearchFilters;
    fontes: string[];
  } | null>(null);
  const [page, setPage] = useState(1);
  const [sortBy, setSortBy] = useState("preco_asc");

  const resultsRef = useRef<HTMLElement>(null);

  const { data: marcas = [] } = useQuery({
    queryKey: ["marcas"],
    queryFn: getMarcas,
  });

  const searchQuery = useQuery({
    queryKey: ["search", searchInput, page, sortBy],
    queryFn: () =>
      searchCarros(searchInput!.filters, searchInput!.fontes, {
        page,
        page_size: PAGE_SIZE,
        sort: sortBy,
      }),
    enabled: !!searchInput,
    placeholderData: keepPreviousData,
  });

  // Auto-scroll to results once a search has been issued
  useEffect(() => {
    if (searchInput && resultsRef.current) {
      smoothScrollTo(resultsRef.current, 24);
    }
  }, [searchInput]);

  const handleExplore = () => smoothScrollTo("search", 12);

  const handleSearch = (filters: SearchFilters, fontes: string[]) => {
    setPage(1);
    setSearchInput({ filters, fontes });
  };

  const handleSortChange = (sort: string) => {
    setPage(1);
    setSortBy(sort);
  };

  const handlePageChange = (next: number) => {
    setPage(next);
    if (resultsRef.current) smoothScrollTo(resultsRef.current, 24);
  };

  const results = searchQuery.data;
  const isLoading = searchQuery.isPending && !!searchInput;
  const isFetching = searchQuery.isFetching;
  const hasSearched = !!searchInput;

  return (
    <div className="relative min-h-[100dvh] bg-[var(--background)] text-[var(--foreground)]">
      {/* HERO */}
      <Hero onExplore={handleExplore} />

      {/* SEARCH */}
      <SearchPanel
        marcas={marcas}
        loading={isLoading}
        onSearch={handleSearch}
      />

      {/* RESULTS */}
      <section
        id="results"
        ref={resultsRef}
        className="relative scroll-mt-12 px-6 pb-32 md:px-10"
      >
        <div className="mx-auto max-w-7xl">
          {/* Section eyebrow + title — only when search has been issued */}
          <AnimatePresence mode="wait" initial={false}>
            {hasSearched ? (
              <motion.div
                key="results-header"
                variants={fadeIn}
                initial="hidden"
                animate="visible"
                exit="exit"
                className="mb-12 md:mb-16"
              >
                <div className="mb-5 flex items-center gap-2 text-[11px] uppercase tracking-[0.22em] text-zinc-500">
                  <span className="font-mono tabular text-zinc-400">03</span>
                  <span className="h-px w-6 bg-zinc-700" />
                  Resultados
                </div>
                <h2 className="font-display text-[clamp(36px,5vw,60px)] leading-[0.95] tracking-[-0.025em] text-[var(--display-ink)]">
                  O teu mercado em{" "}
                  <span className="italic text-white/75">tempo real</span>
                </h2>
              </motion.div>
            ) : (
              <motion.div
                key="results-empty"
                variants={fadeIn}
                initial="hidden"
                animate="visible"
                exit="exit"
                className="hairline mt-4"
              />
            )}
          </AnimatePresence>

          <AnimatePresence mode="wait" initial={false}>
            {isLoading ? (
              <motion.div
                key="loading"
                variants={fadeIn}
                initial="hidden"
                animate="visible"
                exit="exit"
              >
                <div className="mb-8 flex items-center gap-3 text-[12.5px] text-zinc-500">
                  <span className="h-3.5 w-3.5 animate-spin rounded-full border-[1.5px] border-zinc-700 border-t-white" />
                  A pesquisar nas quatro plataformas…
                </div>
                <SkeletonGrid count={9} />
              </motion.div>
            ) : searchQuery.isError ? (
              <motion.div
                key="error"
                variants={fadeIn}
                initial="hidden"
                animate="visible"
                exit="exit"
                className="rounded-2xl border border-rose-500/20 bg-rose-500/[0.06] p-8 text-center"
              >
                <p className="font-medium text-rose-200">Erro ao pesquisar</p>
                <p className="mt-1 text-[13px] text-rose-300/80">
                  Verifica se o backend está a correr em localhost:8000
                </p>
              </motion.div>
            ) : results ? (
              <motion.div
                key="results"
                variants={fadeIn}
                initial="hidden"
                animate="visible"
                exit="exit"
              >
                <ResultsHeader
                  results={results}
                  sortBy={sortBy}
                  onSortChange={handleSortChange}
                />

                {results.listings.length === 0 ? (
                  <div className="flex flex-col items-center justify-center rounded-2xl border border-dashed border-white/[0.08] py-28 text-center">
                    <Car
                      size={40}
                      strokeWidth={1.25}
                      className="mb-3 text-zinc-700"
                    />
                    <p className="font-display text-2xl text-zinc-300">
                      Sem resultados
                    </p>
                    <p className="mt-2 text-[13px] text-zinc-500">
                      Tenta ajustar os filtros acima
                    </p>
                  </div>
                ) : (
                  <div
                    className={`transition-opacity duration-200 ${
                      isFetching ? "opacity-60" : ""
                    }`}
                  >
                    <motion.div
                      key={`page-${results.page}`}
                      variants={gridVariants}
                      initial="hidden"
                      animate="visible"
                      className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-3"
                    >
                      {results.listings.map((listing) => (
                        <ListingCard key={listing.id} listing={listing} />
                      ))}
                    </motion.div>

                    <Pagination
                      page={results.page}
                      totalPages={results.total_pages}
                      onChange={handlePageChange}
                      disabled={isFetching}
                    />
                  </div>
                )}
              </motion.div>
            ) : (
              <motion.div
                key="initial"
                variants={fadeIn}
                initial="hidden"
                animate="visible"
                exit="exit"
                className="grid grid-cols-1 gap-6 py-16 md:grid-cols-3"
              >
                {[
                  {
                    n: "01",
                    title: "Quatro fontes",
                    body: "StandVirtual, OLX, CustoJusto e Pisca Pisca, em paralelo.",
                  },
                  {
                    n: "02",
                    title: "Sem ruído",
                    body: "Resultados deduplicados, ordenáveis, sem anúncios patrocinados.",
                  },
                  {
                    n: "03",
                    title: "Tempo real",
                    body: "Cada pesquisa devolve o mercado tal como está agora.",
                  },
                ].map((item) => (
                  <div key={item.n} className="flex flex-col gap-4">
                    <span className="font-mono tabular text-[11px] uppercase tracking-[0.22em] text-zinc-500">
                      {item.n}
                    </span>
                    <h3 className="font-display text-[28px] leading-tight tracking-tight text-[var(--display-ink)]">
                      {item.title}
                    </h3>
                    <p className="text-[14px] leading-relaxed text-zinc-500">
                      {item.body}
                    </p>
                  </div>
                ))}
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Footer mark */}
        <div className="mx-auto mt-32 flex max-w-7xl items-center justify-between border-t border-white/[0.06] pt-8 text-[11.5px] text-zinc-500">
          <span>
            <span className="font-display italic text-zinc-400">CarFinder</span>
            {", "}
            mercado português
          </span>
          <span className="font-mono tabular tracking-wide">
            v.01 · 2026
          </span>
        </div>
      </section>
    </div>
  );
}
