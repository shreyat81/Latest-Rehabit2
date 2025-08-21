/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  swcMinify: true,
  async rewrites() {
    return [
      {
        source: '/api/:path*',
        destination: 'http://localhost:8000/api/:path*'
      },
      {
        source: '/video_feed',
        destination: 'http://localhost:8000/video_feed'
      },
      {
        source: '/start_camera/:path*',
        destination: 'http://localhost:8000/start_camera/:path*'
      },
      {
        source: '/stop_camera',
        destination: 'http://localhost:8000/stop_camera'
      },
      {
        source: '/pause_camera',
        destination: 'http://localhost:8000/pause_camera'
      },
      {
        source: '/get_exercises',
        destination: 'http://localhost:8000/get_exercises'
      }
    ]
  },
  experimental: {
    appDir: false
  }
}

module.exports = nextConfig
