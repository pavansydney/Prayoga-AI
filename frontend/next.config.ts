import type { NextConfig } from "next";

const backendUrl = process.env.BACKEND_URL ?? "http://127.0.0.1:8000";

const nextConfig: NextConfig = {
  // Project guidance lives in .github/copilot-instructions.md; don't generate AGENTS.md.
  agentRules: false,
  experimental: { agentUpgrade: false },
  // The floating dev badge sits on top of the mobile bottom navigation.
  devIndicators: false,
  // The browser only talks to this origin; API calls are proxied to FastAPI.
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${backendUrl}/api/:path*` }];
  },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
