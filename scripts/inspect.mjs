import { readFile } from 'node:fs/promises'
import { basename } from 'node:path'
import { pathToFileURL } from 'node:url'
import { validateBytes } from 'gltf-validator'
import { parts, zones, effects, hinges, areas } from '../src/rig/catalog.ts'

export function requireNames(doc, model) {
  const errors = []
  const fail = (s) => errors.push(s)
  const nodes = doc.nodes || []
  const parent = new Map(),
    named = new Map()
  nodes.forEach((n, i) => {
    if (n.name) {
      if (named.has(n.name)) fail('Duplicated node ' + n.name)
      named.set(n.name, i)
    }
    for (const child of n.children || []) parent.set(child, i)
  })
  function check(name, ancestor, direct = false) {
    if (!named.has(name)) return fail('Missing node ' + name)
    let id = named.get(name)
    if (ancestor) {
      let up = parent.get(id)
      for (let j = 0; !direct && j < nodes.length && up !== undefined && nodes[up].name !== ancestor; j++)
        up = parent.get(up)
      if (nodes[up]?.name !== ancestor) fail(name + ' must be under ' + ancestor)
    }
    return nodes[id]
  }
  function aligned(n, identity = false) {
    if (!n) return
    for (const [key, def] of [
      ['scale', [1, 1, 1]],
      ['rotation', [0, 0, 0, 1]],
      ...(identity ? [['translation', [0, 0, 0]]] : []),
    ]) {
      if (n[key]?.some((v, i) => Math.abs((key === 'rotation' ? Math.abs(v) : v) - def[i]) > 0.0001))
        fail(n.name + ' has unexpected ' + key)
    }
    if (n.matrix) fail(n.name + ' must export TRS')
  }
  if (model === 'mark') {
    aligned(check('GI01'), true)
    for (const { slot, parent, anchor } of parts) {
      aligned(check('joint_' + slot, parent ? 'joint_' + parent : 'GI01', true))
      const shell = check('shell_' + slot, 'joint_' + slot, true)
      aligned(shell, true)
      if (shell && !shell.children?.length && shell.mesh === undefined) fail('Empty shell ' + slot)
      if (anchor) check('hp_' + slot, 'shell_' + slot)
    }
    for (const [key, slot] of Object.entries({ ...effects, ...hinges })) check(key, 'shell_' + slot)
    for (const zone of zones)
      if (!doc.materials?.some((m) => m.name === zone)) fail('Missing material ' + zone)
  } else if (model === 'hangar') {
    aligned(check('Hangar'), true)
    check('Door', 'Hangar')
    if (!doc.materials?.some((m) => m.name === 'Floor')) fail('Missing material Floor')
  } else if (model === 'founder') {
    aligned(check('Founder'), true)
    for (const name of ['Eye_L', 'Eye_R', 'Hair']) check(name, 'Founder')
    const morphs = new Set(doc.meshes?.flatMap((m) => m.extras?.targetNames || []))
    for (const name of [
      'eyeBlinkLeft',
      'eyeBlinkRight',
      'browInnerUp',
      'jawOpen',
      'mouthSmileLeft',
      'mouthSmileRight',
    ])
      if (!morphs.has(name)) fail('Missing morph ' + name)
  } else if (model === 'equipment') {
    check('Equipment')
    for (const group of areas) {
      for (const index of [1, 2]) {
        const key = group + '_' + index
        check(key, 'Equipment')
        check(key + '_port', key)
        check(key + '_body', key)
      }
    }
    for (const tertiary of ['beacon', 'stripe']) check(tertiary, 'Equipment')
  } else if (model === 'arm') {
    for (const key of ['Plinth', 'Boom', 'Jib', 'Wrist', 'JawA', 'JawB']) check(key)
  } else fail('No contract for ' + model)
  if (doc.cameras?.length || doc.extensions?.KHR_lights_punctual) fail('Unexpected cameras or lights')
  if (doc.images?.some((image) => image.uri) || doc.buffers?.some((buffer) => buffer.uri))
    fail('External dependency')
  return errors
}

export function parseGlb(bytes) {
  if (
    bytes.toString('utf8', 0, 4) !== 'glTF' ||
    bytes.readUInt32LE(4) !== 2 ||
    bytes.readUInt32LE(8) !== bytes.length ||
    bytes.toString('utf8', 16, 20) !== 'JSON'
  )
    throw Error('Invalid GLB header')
  return JSON.parse(bytes.toString('utf8', 20, 20 + bytes.readUInt32LE(12)))
}

export async function inspect(file) {
  const bytes = await readFile(file)
  const doc = parseGlb(bytes)
  const report = await validateBytes(new Uint8Array(bytes), { maxIssues: 25 })
  const errors = requireNames(doc, basename(file, '.glb'))
  const tri = doc.nodes.reduce(
    (sum, n) =>
      sum +
      (doc.meshes?.[n.mesh]?.primitives.reduce(
        (t, p) => t + doc.accessors[p.indices ?? p.attributes.POSITION].count / 3,
        0,
      ) || 0),
    0,
  )
  console.log(
    file,
    (bytes.length / 1048576).toFixed(2) + ' MiB',
    Math.round(tri) + ' triangles',
    doc.nodes.length + ' nodes',
    doc.materials?.length + ' materials',
    report.issues.numErrors + ' GLTF errors',
    report.issues.numWarnings + ' warnings',
  )
  for (const item of report.issues.messages.filter((i) => i.severity < 2).slice(0, 6))
    console.log(' ', item.message, item.pointer)
  for (const issue of errors) console.log(' ', issue)
  if (errors.length || report.issues.numErrors) process.exitCode = 1
}
if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const list = process.argv.slice(2)
  for (const f of list.length
    ? list
    : ['mark', 'hangar', 'founder', 'arm', 'equipment'].map((m) => 'public/models/' + m + '.glb'))
    await inspect(f)
}
