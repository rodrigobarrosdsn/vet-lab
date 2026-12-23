import type { NextConfig } from "next";

// Where this server finds the FastAPI service. In Docker Compose it is the
// `api` service; running `npm run dev` on the host, it is the published port.
const apiUrl = process.env.API_URL ?? "http://localhost:8000";

const nextConfig: NextConfig = {
  // A self-contained server in .next/standalone, for web/Dockerfile.prod.
  output: "standalone",
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${apiUrl}/:path*` }];
  },
};

export default nextConfig;
