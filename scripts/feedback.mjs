import { appendFile, readFile, mkdir } from 'node:fs/promises'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
import { randomUUID } from 'node:crypto'

async function read(path) {
  try {
    return await readFile(path, 'utf8')
  } catch (e) {
    if (e.code === 'ENOENT') return ''
    throw e
  }
}
export function localNotes(directory = resolve('.feedback')) {
  const file = resolve(directory, 'notes.jsonl'),
    seen = resolve(directory, 'read.txt')
  async function all() {
    const marked = new Set((await read(seen)).split('\n'))
    return (await read(file))
      .split('\n')
      .filter(Boolean)
      .map((line) => {
        const note = JSON.parse(line)
        return { ...note, read: marked.has(note.id) }
      })
  }
  async function mark(ids) {
    if (ids.length) await appendFile(seen, ids.join('\n') + '\n', { mode: 0o600 })
  }
  async function handle(req, res) {
    function send(data, status = 200) {
      res.statusCode = status
      res.setHeader('content-type', 'application/json; charset=utf-8')
      res.setHeader('cache-control', 'no-store')
      res.end(JSON.stringify(data))
    }
    const host = req.headers.host
    if (
      !/^(localhost|127\.0\.0\.1|\[::1\])(:[0-9]+)?$/.test(host) ||
      (req.headers.origin && req.headers.origin !== 'http://' + host) ||
      req.headers['sec-fetch-site'] === 'cross-site'
    )
      return send({}, 403)
    try {
      if (req.method === 'GET') return send(await all())
      if (req.method !== 'POST' || !req.headers['content-type']?.startsWith('application/json'))
        return send({}, 405)
      const chunks = []
      let size = 0
      for await (const buf of req) {
        size += buf.length
        if (size > 24000) return send({}, 413)
        chunks.push(buf)
      }
      let payload
      try {
        payload = JSON.parse(Buffer.concat(chunks).toString('utf8'))
      } catch {
        return send({}, 400)
      }
      const { item, rev, area, score, note, view } = payload || {}
      if (
        typeof item !== 'string' ||
        !/^[a-zA-Z0-9_.-]{1,60}$/.test(item) ||
        typeof rev !== 'string' ||
        rev.length > 80 ||
        typeof area !== 'string' ||
        !area.trim() ||
        area.length > 100 ||
        !Number.isInteger(score) ||
        score < 0 ||
        score > 5 ||
        typeof note !== 'string' ||
        note.length > 4000 ||
        (!score && !note.trim()) ||
        typeof view !== 'string' ||
        view.length > 600
      )
        return send({}, 400)
      const entry = {
        id: randomUUID(),
        time: new Date().toISOString(),
        item,
        rev,
        area,
        score,
        note: note.trim(),
        view,
      }
      await mkdir(directory, { recursive: true, mode: 0o700 })
      await appendFile(file, JSON.stringify(entry) + '\n', { mode: 0o600 })
      send(entry, 201)
    } catch {
      send({}, 500)
    }
  }
  return { all, mark, handle }
}
if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const notes = localNotes()
  const records = (await notes.all()).filter((n) => !n.read || process.argv.includes('--all'))
  if (records.length) console.log(JSON.stringify(records, null, 2))
  else console.log('No new playtest notes.')
  if (process.argv.includes('--read')) await notes.mark(records.filter((n) => !n.read).map((n) => n.id))
}
