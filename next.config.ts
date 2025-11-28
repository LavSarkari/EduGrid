import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  trailingSlash: true,
  async rewrites() {
    return [
      {
        // Handle requests that already have a trailing slash (preserve it)
        source: '/api/v1/:path*/',
        destination: 'http://127.0.0.1:8000/api/v1/:path*/',
      },
      {
        // Handle requests that don't have a trailing slash (add it)
        source: '/api/v1/:path*',
        destination: 'http://127.0.0.1:8000/api/v1/:path*/',
      },
    ];
  },
};

export default nextConfig;
