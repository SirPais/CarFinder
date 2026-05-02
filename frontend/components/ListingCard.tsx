"use client";

import {
  ArrowUpRight,
  MapPin,
  Gauge,
  Calendar,
  Fuel,
  Settings,
} from "lucide-react";
import { motion, type Variants } from "framer-motion";
import { Listing } from "@/lib/api";
import Image from "next/image";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const PROXIED_IMG_HOSTS = new Set(["static.piscapisca.pt"]);

function resolveImageSrc(src: string): string {
  try {
    const u = new URL(src);
    if (PROXIED_IMG_HOSTS.has(u.hostname)) {
      return `${API_URL}/api/img-proxy?url=${encodeURIComponent(src)}`;
    }
  } catch {
    return src;
  }
  return src;
}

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

const formatEuro = (v: number) => `${v.toLocaleString("pt-PT")} €`;

export const cardVariants: Variants = {
  hidden: { opacity: 0, transform: "translateY(12px)" },
  visible: {
    opacity: 1,
    transform: "translateY(0px)",
    transition: { duration: 0.5, ease: [0.22, 1, 0.36, 1] },
  },
};

interface Props {
  listing: Listing;
}

export default function ListingCard({ listing }: Props) {
  const fonteLabel = FONTE_LABELS[listing.fonte] ?? listing.fonte;
  const fonteDot = FONTE_DOTS[listing.fonte] ?? "bg-zinc-500";
  const duplicados = listing.duplicados ?? [];
  const hasDups = duplicados.length > 0;

  return (
    <motion.article
      variants={cardVariants}
      className="group relative flex flex-col overflow-hidden rounded-[20px] border border-white/[0.06] bg-white/[0.02] press hover-lift transition-colors hover:border-white/[0.12] hover:bg-white/[0.035]"
    >
      {/* Stretched primary link — covers card; nested links use higher z-index to override */}
      <a
        href={listing.url}
        target="_blank"
        rel="noopener noreferrer"
        aria-label={`Ver no ${fonteLabel}: ${listing.titulo}`}
        className="focus-ring absolute inset-0 z-10"
      />

      {/* Image */}
      <div className="relative aspect-[16/11] overflow-hidden bg-[var(--surface)]">
        {listing.imagem ? (
          <Image
            src={resolveImageSrc(listing.imagem)}
            alt={listing.titulo}
            fill
            sizes="(min-width: 1280px) 33vw, (min-width: 640px) 50vw, 100vw"
            className="object-cover transition-transform duration-[700ms] ease-[cubic-bezier(0.22,1,0.36,1)] group-hover:scale-[1.045]"
            unoptimized
          />
        ) : (
          <div className="flex h-full w-full items-center justify-center text-zinc-700">
            <svg
              className="h-16 w-16"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              aria-hidden
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={1}
                d="M9 17a2 2 0 11-4 0 2 2 0 014 0zM19 17a2 2 0 11-4 0 2 2 0 014 0z"
              />
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={1}
                d="M13 16V6a1 1 0 00-1-1H4a1 1 0 00-1 1v10l1 1h9l1-1zM13 6l3 4 3 1v5l-1 1h-2"
              />
            </svg>
          </div>
        )}

        <div
          aria-hidden
          className="pointer-events-none absolute inset-x-0 bottom-0 h-20 bg-gradient-to-t from-black/55 via-black/15 to-transparent"
        />

        {/* Source badge — combined with "+N" indicator for duplicates */}
        <span className="pointer-events-none absolute left-4 top-4 z-20 inline-flex items-center gap-1.5 rounded-full bg-black/40 px-2.5 py-1 text-[10.5px] font-medium uppercase tracking-[0.14em] text-white/90 backdrop-blur-md">
          <span className={`h-1 w-1 rounded-full ${fonteDot}`} />
          {fonteLabel}
          {hasDups && (
            <span className="ml-0.5 inline-flex items-center gap-1 border-l border-white/20 pl-1.5 text-white/70">
              <span className="font-mono tabular text-[10px]">
                +{duplicados.length}
              </span>
            </span>
          )}
        </span>

        {listing.ano && (
          <span className="pointer-events-none absolute bottom-4 left-4 z-20 font-mono tabular text-[12px] tracking-wide text-white/85">
            {listing.ano}
          </span>
        )}

        <span className="pointer-events-none absolute bottom-4 right-4 z-20 grid h-9 w-9 place-items-center rounded-full bg-white/10 text-white opacity-0 backdrop-blur-md transition-all duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] group-hover:opacity-100 group-hover:bg-white group-hover:text-zinc-900">
          <ArrowUpRight size={15} strokeWidth={2.25} />
        </span>
      </div>

      {/* Body */}
      <div className="relative flex flex-1 flex-col gap-4 p-5">
        <h3 className="text-[14.5px] font-medium leading-snug tracking-tight text-zinc-100 line-clamp-2 transition-colors group-hover:text-white">
          {listing.titulo}
        </h3>

        <div className="flex items-baseline gap-1.5">
          <span className="font-display text-[34px] leading-none tracking-[-0.02em] text-[var(--display-ink)]">
            {listing.preco
              ? listing.preco.toLocaleString("pt-PT")
              : listing.preco_texto || "—"}
          </span>
          {listing.preco && (
            <span className="font-display italic text-[20px] text-white/50">
              €
            </span>
          )}
        </div>

        <dl className="mt-auto grid grid-cols-2 gap-x-4 gap-y-2 border-t border-white/[0.05] pt-4 text-[12px] text-zinc-400">
          {listing.km !== null && listing.km !== undefined && (
            <div className="flex items-center gap-1.5">
              <Gauge size={12} className="text-zinc-600" strokeWidth={1.75} />
              <span className="tabular">
                {listing.km.toLocaleString("pt-PT")} km
              </span>
            </div>
          )}
          {listing.combustivel && (
            <div className="flex items-center gap-1.5 capitalize">
              <Fuel size={12} className="text-zinc-600" strokeWidth={1.75} />
              {listing.combustivel}
            </div>
          )}
          {listing.transmissao && (
            <div className="flex items-center gap-1.5 capitalize">
              <Settings
                size={12}
                className="text-zinc-600"
                strokeWidth={1.75}
              />
              {listing.transmissao}
            </div>
          )}
          {!listing.transmissao && listing.ano && (
            <div className="flex items-center gap-1.5">
              <Calendar
                size={12}
                className="text-zinc-600"
                strokeWidth={1.75}
              />
              <span className="tabular">{listing.ano}</span>
            </div>
          )}
          {listing.localizacao && (
            <div className="col-span-2 flex items-center gap-1.5 truncate">
              <MapPin
                size={12}
                className="shrink-0 text-zinc-600"
                strokeWidth={1.75}
              />
              <span className="truncate">{listing.localizacao}</span>
            </div>
          )}
        </dl>

        {/* Cross-site duplicates — z-20 punches through the stretched primary link */}
        {hasDups && (
          <div className="relative z-20 -mb-1 flex flex-wrap items-center gap-x-2 gap-y-1.5 border-t border-white/[0.05] pt-3.5 text-[11px]">
            <span className="uppercase tracking-[0.16em] text-zinc-600">
              Também em
            </span>
            {duplicados.map((d) => (
              <a
                key={d.url}
                href={d.url}
                target="_blank"
                rel="noopener noreferrer"
                onClick={(e) => e.stopPropagation()}
                className="focus-ring inline-flex items-center gap-1.5 rounded-full border border-white/[0.06] bg-white/[0.02] px-2 py-0.5 text-zinc-400 transition-colors hover:border-white/20 hover:bg-white/[0.06] hover:text-white"
              >
                <span
                  className={`h-1 w-1 rounded-full ${
                    FONTE_DOTS[d.fonte] ?? "bg-zinc-500"
                  }`}
                />
                <span>{FONTE_LABELS[d.fonte] ?? d.fonte}</span>
                {d.preco !== null && d.preco !== undefined && (
                  <span className="font-mono tabular text-zinc-500">
                    {formatEuro(d.preco)}
                  </span>
                )}
              </a>
            ))}
          </div>
        )}

        <div className="-mb-1 mt-1 flex items-center gap-1 text-[12px] text-zinc-500 transition-colors group-hover:text-white">
          <span>Ver no {fonteLabel}</span>
          <ArrowUpRight
            size={13}
            strokeWidth={2}
            className="transition-transform duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] group-hover:translate-x-0.5 group-hover:-translate-y-0.5"
          />
        </div>
      </div>
    </motion.article>
  );
}
