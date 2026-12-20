import test from 'node:test'
import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { mkdtemp, rm } from 'node:fs/promises'
import { resolve } from 'node:path'
import { localNotes } from '../scripts/feedback.mjs'

test('private feedback appends, survives restart, tracks review and rejects foreign posts', async (t) => {
  const dir = await mkdtemp(resolve('.feedback-test-'))
  const notes = localNotes(dir)
  const server = createServer(notes.handle)
  await new Promise((done) => server.listen(0, '127.0.0.1', done))
  t.after(async () => {
    server.close()
    await rm(dir, { recursive: true })
  })
  const url = 'http://127.0.0.1:' + server.address().port
  const post = (body, origin = url) =>
    fetch(url, {
      method: 'POST',
      headers: { 'content-type': 'application/json', origin },
      body: JSON.stringify(body),
    })
  const entry = { item: 'mark', rev: 'test', area: 'Hełm', score: 4, note: 'Test', view: '[1,2,3]' }
  assert.equal((await post(entry, 'https://example.org')).status, 403)
  for (const payload of [
    { score: 6 },
    { score: -1 },
    { note: '', score: 0 },
    { note: 'n'.repeat(5000) },
    { area: 4 },
    { item: '../path' },
  ])
    assert.equal((await post({ ...entry, ...payload })).status, 400)
  const saved = await (await post(entry)).json()
  assert.ok(saved.id)
  assert.equal((await post({ ...entry, item: 'hangar', note: '', score: 5 })).status, 201)
  const persisted = localNotes(dir)
  const data = await persisted.all()
  assert.equal(data.length, 2)
  assert.equal(data[0].area, entry.area)
  assert.equal(data[0].read, false)
  await notes.mark([saved.id])
  assert.deepEqual(
    (await (await fetch(url)).json()).map((x) => x.read),
    [true, false],
  )
})
