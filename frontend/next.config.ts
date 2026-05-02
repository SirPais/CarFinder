import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  images: {
    remotePatterns: [
      { protocol: "https", hostname: "static.piscapisca.pt" },
      { protocol: "https", hostname: "**.standvirtual.com" },
      { protocol: "https", hostname: "**.olx.pt" },
      { protocol: "https", hostname: "**.custojusto.pt" },
      { protocol: "https", hostname: "images.unsplash.com" },
    ],
  },
};

export default nextConfig;
