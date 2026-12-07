/** @type {import('next').NextConfig} */
const backend = process.env.BACKEND_URL || 'http://localhost:8000'

const nextConfig = {
  async rewrites() {
    return [{ source: '/api/v1/:path*', destination: `${backend}/api/v1/:path*` }]
  },
}

module.exports = nextConfig
