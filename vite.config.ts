import { defineConfig } from 'vite'
import { createReadStream } from 'node:fs'
import { stat } from 'node:fs/promises'
import { resolve } from 'node:path'
import { localNotes } from './scripts/feedback.mjs'

export default defineConfig({
  base: './',
  server: {
    fs: {
      deny: [
        '.env',
        '.env.*',
        '**/*.{crt,pem}',
        '**/.git/**',
        '**/.feedback/**',
        '**/references/**',
        '**/Niepotrzebne/**',
        '**/research/**',
        '**/BRIEF.md',
        '**/PROMPT.md',
      ],
    },
    watch: {
      ignored: [
        '**/.feedback/**',
        '**/Niepotrzebne/**',
        '**/references/**',
        '**/research/**',
        '**/*.blend*',
        '**/public/models/**',
      ],
    },
  },
  plugins: [
    {
      name: 'live-inspection',
      configureServer(server) {
        server.middlewares.use('/models', async (req, res, next) => {
          const id = req.url?.split('?')[0] ?? ''
          if (!/^\/[a-z0-9_-]+\.glb$/i.test(id)) return next()
          const path = resolve('public/models', id.slice(1))
          try {
            const info = await stat(path)
            res.setHeader('content-type', 'model/gltf-binary')
            res.setHeader('content-length', info.size)
            res.setHeader('cache-control', 'no-store')
            if (req.method === 'HEAD') return res.end()
            createReadStream(path)
              .on('error', () => res.destroy())
              .pipe(res)
          } catch {
            res.statusCode = 404
            res.end()
          }
        })
        server.middlewares.use('/__notes', localNotes().handle)
        server.middlewares.use('/__models', async (_req, res) => {
          const rev: Record<string, number> = {}
          await Promise.all(
            ['mark', 'hangar', 'arm', 'founder', 'partial'].map(async (name) => {
              try {
                const info = await stat(resolve('public/models/' + name + '.glb'))
                if (info.size > 1024 && Date.now() - info.mtimeMs > 750) rev[name] = Math.round(info.mtimeMs)
              } catch {}
            }),
          )
          res.setHeader('content-type', 'application/json')
          res.setHeader('cache-control', 'no-store')
          res.end(JSON.stringify(rev))
        })
      },
    },
  ],
})
