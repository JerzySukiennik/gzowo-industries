import test from 'node:test'
import assert from 'node:assert/strict'
import { parts, totalMass, effects, hinges, zones, timeline } from '../src/rig/catalog.ts'
import { requireNames, parseGlb } from '../scripts/inspect.mjs'

test('all plates join an acyclic articulated tree and seat by visor closure', () => {
  const keys = new Map(parts.map((p) => [p.slot, p]))
  assert.equal(keys.size, 19)
  assert.equal(parts.length, 19)
  assert.equal(parts.filter((p) => !p.parent).length, 1)
  assert.ok(totalMass > 50 && totalMass < 120)
  for (const part of parts) {
    const chain = new Set()
    let node = part
    while (node.parent) {
      assert.ok(!chain.has(node.slot))
      chain.add(node.slot)
      node = keys.get(node.parent)
      assert.ok(node)
    }
    assert.equal(node.slot, 'pelvis')
    assert.ok(part.travel > 0 && part.seat >= part.travel && part.seat < timeline.visor)
    assert.ok(part.offset.every(Number.isFinite))
  }
})

test('asset inspection catches contract regressions beyond glTF validity', () => {
  const src = { nodes: [], materials: zones.map((name) => ({ name })) }
  const index = new Map()
  function add(name, parent) {
    index.set(name, src.nodes.length)
    src.nodes.push({ name, parent, children: [] })
  }
  add('GI01')
  for (const { slot, parent, anchor } of parts) {
    add('joint_' + slot, parent ? 'joint_' + parent : 'GI01')
    add('shell_' + slot, 'joint_' + slot)
    add('detail_' + slot, 'shell_' + slot)
    if (anchor) add('hp_' + slot, 'shell_' + slot)
  }
  for (const [name, slot] of Object.entries({ ...effects, ...hinges })) add(name, 'shell_' + slot)
  for (const n of src.nodes) if (n.parent) src.nodes[index.get(n.parent)].children.push(index.get(n.name))
  assert.deepEqual(requireNames(src, 'mark'), [])
  src.nodes[index.get('shell_head')].translation = [1, 0, 0]
  src.nodes[index.get('joint_foot_R')].rotation = [0, 0, 0.2, 0.98]
  src.nodes[index.get('hp_back')].name = 'other'
  src.nodes[index.get('cell')].name = 'other'
  src.nodes[index.get('shell_head')].children.push(index.get('palm_L'))
  const issues = requireNames(src, 'mark').join(' ')
  for (const text of ['Duplicated', 'cell', 'hp_back', 'rotation', 'translation', 'palm_L'])
    assert.ok(issues.includes(text))
  assert.throws(() => parseGlb(Buffer.from('test')))
})
