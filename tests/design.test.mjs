import test from 'node:test'
import assert from 'node:assert/strict'
import { archive, restore, markNumber, designFrom, stats, factory } from '../src/game/design.ts'
import { areas } from '../src/rig/catalog.ts'

test('draft, pilot archive and recall never share references', () => {
  const p = restore(null)
  assert.equal(archive(p), 1)
  assert.equal(archive(p), 1)
  assert.equal(p.marks.length, 1)
  p.draft.colors[0] = '#aa4213'
  p.draft.fittings.shoulder = { part: 1, cap: 2 }
  assert.equal(p.marks[0].suit.fittings.shoulder.part, 0)
  assert.equal(markNumber(p), 2)
  archive(p)
  p.draft = designFrom(p.marks[0].suit)
  assert.equal(markNumber(p), 1)
  const loaded = restore(JSON.stringify(p))
  assert.deepEqual(loaded, p)
  loaded.draft.colors[0] = '#0f0f0f'
  assert.notEqual(loaded.draft.colors[0], loaded.marks[0].suit.colors[0])
})

test('incompatible sockets, broken saves and unknown schema versions cannot reach the pilot', () => {
  const d = factory()
  for (const a of areas) {
    d.fittings[a].cap = 1
    assert.equal(designFrom(d), null)
    d.fittings[a].part = 2
    assert.deepEqual(designFrom(d), d)
  }
  for (const v of [
    null,
    9,
    undefined,
    {},
    [],
    { ...d, version: 4 },
    { ...d, colors: ['x', 4, '', ''] },
    { ...d, wear: NaN },
    { ...d, finish: 'default' },
    { ...d, assembly: 'x' },
  ])
    assert.equal(designFrom(v), null)
  const p = restore(
    JSON.stringify({
      version: 1,
      draft: {},
      marks: [null, { suit: d, serial: 8 }, { suit: d, serial: 8 }, { suit: {}, serial: 1 }],
    }),
  )
  assert.equal(p.marks.length, 1)
  assert.equal(p.marks[0].serial, 8)
  assert.equal(markNumber(p), 8)
  assert.deepEqual(restore('{"v":1,'), restore(null))
})
test('all 16807 combined attachment choices produce finite flight limits', () => {
  const d = factory(),
    baseline = stats(d)
  for (let n = 0; n < 7 ** 5; n++) {
    areas.forEach((v, i) => {
      const digit = Math.floor(n / 7 ** i) % 7
      d.fittings[v] = { part: digit ? 1 + (digit % 2) : 0, cap: digit ? Math.floor((digit - 1) / 2) : 0 }
    })
    const perf = stats(d)
    assert.ok(Object.values(perf).every((v) => Number.isFinite(v) && v > 0))
    assert.ok(perf.mass >= baseline.mass)
    if (d.fittings.back.part === 2) assert.ok(perf.boost > baseline.boost)
    if (d.fittings.shin.part === 2) assert.ok(perf.brake > baseline.brake)
  }
})
