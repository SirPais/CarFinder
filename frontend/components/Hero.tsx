"use client";

import Image from "next/image";
import { useRef } from "react";
import { motion, useScroll, useTransform, useReducedMotion } from "framer-motion";
import { ArrowDown } from "lucide-react";

const HERO_IMAGE =
  "https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?auto=format&fit=crop&w=2400&q=80";

interface Props {
  onExplore: () => void;
}

export default function Hero({ onExplore }: Props) {
  const ref = useRef<HTMLElement>(null);
  const reduced = useReducedMotion();

  const { scrollY } = useScroll();

  // Parallax: image drifts up at ~40% scroll speed; subtle scale-up keeps edges covered.
  const imageY = useTransform(scrollY, [0, 800], [0, reduced ? 0 : 220]);
  const imageScale = useTransform(scrollY, [0, 800], [1, reduced ? 1 : 1.08]);

  // Content fades & lifts away as user scrolls past hero
  const contentY = useTransform(scrollY, [0, 600], [0, reduced ? 0 : -60]);
  const contentOpacity = useTransform(scrollY, [0, 360, 560], [1, 1, 0]);

  // Vignette deepens slightly as user scrolls (reads as "settling into the page")
  const vignetteOpacity = useTransform(scrollY, [0, 600], [1, 1.15]);

  return (
    <section
      ref={ref}
      className="relative isolate flex h-[100svh] min-h-[640px] w-full items-center justify-center overflow-hidden"
    >
      {/* Parallax image layer — extends 20% beyond section bounds so translation doesn't reveal bg */}
      <motion.div
        aria-hidden
        className="absolute -inset-y-[20%] inset-x-0 -z-20"
        style={{ y: imageY, scale: imageScale }}
      >
        <Image
          src={HERO_IMAGE}
          alt=""
          fill
          priority
          sizes="100vw"
          className="object-cover object-center"
          unoptimized
        />
      </motion.div>

      {/* Vignette — radial darken at edges, fade-to-bg at bottom for seamless handoff */}
      <motion.div
        aria-hidden
        className="absolute inset-0 -z-10 hero-vignette"
        style={{ opacity: vignetteOpacity }}
      />

      {/* Top brand row */}
      <div className="absolute inset-x-0 top-0 z-10 flex items-center justify-between px-6 py-6 md:px-10 md:py-8">
        <div className="flex items-baseline gap-2">
          <span className="font-display text-[22px] leading-none text-[var(--display-ink)]">
            Car<span className="italic">Finder</span>
          </span>
          <span className="hidden text-[10px] uppercase tracking-[0.18em] text-white/45 sm:inline">
            / pt
          </span>
        </div>
        <nav className="hidden items-center gap-7 text-[12px] tracking-wide text-white/60 md:flex">
          <a href="#search" className="transition-colors hover:text-white">
            Pesquisa
          </a>
          <a href="#results" className="transition-colors hover:text-white">
            Anúncios
          </a>
          <span className="h-3 w-px bg-white/15" />
          <span className="font-mono tabular text-[11px] text-white/45">
            4 fontes · PT
          </span>
        </nav>
      </div>

      {/* Center stage */}
      <motion.div
        style={{ y: contentY, opacity: contentOpacity }}
        className="relative z-10 mx-auto flex max-w-5xl flex-col items-center px-6 text-center"
      >
        {/* Eyebrow */}
        <motion.div
          initial={{ opacity: 0, transform: "translateY(8px)" }}
          animate={{ opacity: 1, transform: "translateY(0px)" }}
          transition={{ duration: 0.7, ease: [0.22, 1, 0.36, 1], delay: 0.05 }}
          className="mb-7 flex items-center gap-3 text-[11px] uppercase tracking-[0.32em] text-white/55"
        >
          <span className="h-px w-8 bg-white/40" />
          Mercado Português
          <span className="h-px w-8 bg-white/40" />
        </motion.div>

        {/* Title — serif, with italic accent on second word */}
        <motion.h1
          initial={{ opacity: 0, transform: "translateY(18px)" }}
          animate={{ opacity: 1, transform: "translateY(0px)" }}
          transition={{ duration: 0.95, ease: [0.22, 1, 0.36, 1], delay: 0.1 }}
          className="font-display text-[clamp(64px,12vw,176px)] font-normal leading-[0.92] tracking-[-0.03em] text-[var(--display-ink)]"
        >
          Car <span className="italic font-light text-white/85">Finder</span>
        </motion.h1>

        {/* Subtitle */}
        <motion.p
          initial={{ opacity: 0, transform: "translateY(10px)" }}
          animate={{ opacity: 1, transform: "translateY(0px)" }}
          transition={{ duration: 0.8, ease: [0.22, 1, 0.36, 1], delay: 0.25 }}
          className="mt-7 max-w-xl text-[15.5px] leading-relaxed text-white/65"
        >
          Encontra o carro ideal para ti. Pesquisa simultânea em StandVirtual,
          OLX, CustoJusto e Pisca Pisca, num só sítio.
        </motion.p>

        {/* CTA */}
        <motion.div
          initial={{ opacity: 0, transform: "translateY(10px)" }}
          animate={{ opacity: 1, transform: "translateY(0px)" }}
          transition={{ duration: 0.8, ease: [0.22, 1, 0.36, 1], delay: 0.4 }}
          className="mt-10 flex items-center gap-4"
        >
          <button
            onClick={onExplore}
            className="press focus-ring group relative inline-flex items-center gap-3 overflow-hidden rounded-full bg-white pl-7 pr-2 py-2 text-[14px] font-medium tracking-tight text-zinc-900 shadow-[0_20px_60px_-20px_rgba(0,0,0,0.6)] transition-colors hover:bg-white/95"
          >
            <span>Explorar</span>
            <span className="grid h-9 w-9 place-items-center rounded-full bg-zinc-900 text-white transition-transform duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] group-hover:translate-x-0.5">
              <ArrowDown size={15} strokeWidth={2.25} />
            </span>
          </button>
          <a
            href="#search"
            className="text-[13.5px] tracking-tight text-white/60 underline-offset-[6px] transition-colors hover:text-white hover:underline"
          >
            ou pesquisa diretamente
          </a>
        </motion.div>
      </motion.div>

      {/* Bottom-left meta — confidence signal */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 1, delay: 0.7 }}
        className="absolute bottom-8 left-6 z-10 hidden items-center gap-2 text-[11px] uppercase tracking-[0.22em] text-white/45 md:flex md:left-10"
      >
        <span className="font-mono tabular text-white/70">01</span>
        <span className="h-px w-6 bg-white/30" />
        Pesquisa
      </motion.div>

      {/* Bottom-right scroll cue */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 1, delay: 0.7 }}
        className="absolute bottom-8 right-6 z-10 flex flex-col items-center gap-3 md:right-10"
      >
        <span className="text-[10px] uppercase tracking-[0.24em] text-white/45">
          Scroll
        </span>
        <span className="block h-10 w-px overflow-hidden bg-white/15">
          <span className="block h-full w-full bg-white/85 scroll-cue" />
        </span>
      </motion.div>
    </section>
  );
}
