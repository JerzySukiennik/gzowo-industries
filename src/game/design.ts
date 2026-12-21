/** The same checked document drives the fitter, performance model and archive. */
import { areas, totalMass, version, type Area } from '../rig/catalog.ts'

export const assemblies = ['gantry', 'case', 'remote', 'weave'] as const
export type Assembly = (typeof assemblies)[number]
export type Kit = 0 | 1 | 2
export type Finish = 'brush' | 'paint' | 'matte'
export interface Fitting {
  part: Kit
  cap: Kit
}
export interface Design {
  version: typeof version
  assembly: Assembly
  fittings: Record<Area, Fitting>
  colors: [string, string, string, string]
  finish: Finish
  wear: number
}
export const finishes: Finish[] = ['brush', 'paint', 'matte']
export const presets: [string, Design['colors'], Finish][] = [
  ['Tytan', ['#b5b9bc', '#d5b68f', '#7c8790', '#a4e5ff'], 'brush'],
  ['Wiśnia', ['#930e21', '#dfaf64', '#3c4248', '#ffe0b6'], 'paint'],
  ['Północ', ['#293248', '#788a9e', '#141e29', '#70f4ff'], 'matte'],
  ['Porcelana', ['#e8e4da', '#b46d3b', '#44494d', '#83ecda'], 'paint'],
  ['Le Mans', ['#144957', '#d18c56', '#21323b', '#fcba61'], 'brush'],
  ['Żar', ['#dd461a', '#ece2d5', '#323740', '#f4f4ff'], 'paint'],
]
export const groups: Record<Area, [string, string, string, number, number]> = {
  chest: ['Rdzeń', 'Cewka', 'Dwa kanały', 0.9, 1.3],
  back: ['Plecy', 'Radiator', 'Turbiny', 2.4, 4.6],
  shoulder: ['Barki', 'Tarcze', 'Wyrzutnie', 1.6, 2.4],
  forearm: ['Przedramiona', 'Prowadnice', 'Dysze', 1.3, 1.82],
  shin: ['Łydki', 'Osłony', 'Hamulec', 1.0, 1.5],
}
export const caps = ['Bez dodatku', 'Oznaczenie', 'Światło']
export const zoneLabels = ['Pancerz', 'Stop', 'Detale', 'Światło']
export const capColors = [
  '#b5b9bc',
  '#ddac63',
  '#222e3d',
  '#910c22',
  '#e5e3d9',
  '#3a6772',
  '#d9572b',
  '#a1eaff',
]
export const fnames: Record<Finish, string> = { brush: 'Szczotkowany', paint: 'Lakier', matte: 'Satyna' }
export const styles: Record<Assembly, string> = {
  gantry: 'Ramiona',
  case: 'Walizka',
  remote: 'Moduły',
  weave: 'Nanowłókno',
}

export function factory(): Design {
  return {
    version,
    assembly: 'gantry',
    fittings: Object.fromEntries(areas.map((a) => [a, { part: 0, cap: 0 }])) as Design['fittings'],
    colors: [...presets[0][1]],
    finish: 'brush',
    wear: 0.08,
  }
}
function validKit(k: unknown): k is Kit {
  return k === 0 || k === 1 || k === 2
}
export function designFrom(value: unknown): Design | null {
  const d = value as Design
  if (
    !d ||
    d.version !== version ||
    !assemblies.includes(d.assembly) ||
    !finishes.includes(d.finish) ||
    !Number.isFinite(d.wear) ||
    d.wear < 0 ||
    d.wear > 1
  )
    return null
  if (
    !Array.isArray(d.colors) ||
    d.colors.length !== 4 ||
    !d.colors.every((c) => typeof c === 'string' && /^#[a-fA-F0-9]{6}$/.test(c))
  )
    return null
  const result = factory()
  for (const a of areas) {
    const v = d.fittings?.[a]
    if (!v || !validKit(v.part) || !validKit(v.cap) || (!v.part && v.cap)) return null
    result.fittings[a] = { part: v.part, cap: v.cap }
  }
  return { ...result, assembly: d.assembly, colors: [...d.colors], finish: d.finish, wear: d.wear }
}
export function stats(d: Design) {
  let mass = totalMass
  for (const a of areas) {
    const { part, cap } = d.fittings[a]
    if (part) mass += (part === 1 ? groups[a][3] : groups[a][4]) + (cap ? 0.13 : 0)
  }
  const f = d.fittings
  const ratio = (totalMass + 79) / (mass + 79)
  return {
    mass,
    boost: (96 + (f.back.part === 2 ? 24 : 0) + (f.chest.part === 2 ? 9 : 0)) * Math.sqrt(ratio),
    brake: (44 + (f.shin.part === 2 ? 19 : 0) + (f.forearm.part === 2 ? 8 : 0)) * ratio,
    thrust: (26 + (f.back.part === 2 ? 8 : 0) + (f.forearm.part === 2 ? 4 : 0)) * ratio,
    turn: (1 + (f.forearm.part === 1 ? 0.26 : 0)) * ratio,
    shield:
      100 + (f.shoulder.part === 1 ? 30 : 0) + (f.shin.part === 1 ? 15 : 0) + (f.chest.part === 1 ? 20 : 0),
    cooldown: f.back.part === 1 ? 0.65 : 1,
  }
}
export type Stats = ReturnType<typeof stats>
export type SavedMark = { serial: number; suit: Design }
export interface Profile {
  version: 1
  draft: Design
  marks: SavedMark[]
  completed: string[]
  flights: number
}
export const storageKey = 'gzowo.industries.pilot.1'
export function restore(raw: string | null): Profile {
  const result: Profile = { version: 1, draft: factory(), marks: [], completed: [], flights: 0 }
  if (!raw) return result
  try {
    const v = JSON.parse(raw)
    if (v?.version !== 1) return result
    const serials = new Set<number>()
    if (Array.isArray(v.marks))
      for (const m of v.marks) {
        const suit = designFrom(m?.suit)
        if (!suit || !Number.isSafeInteger(m.serial) || m.serial <= 0 || serials.has(m.serial)) continue
        result.marks.push({ serial: m.serial, suit })
        serials.add(m.serial)
      }
    result.marks.sort((a, b) => a.serial - b.serial)
    result.draft = designFrom(v.draft) ?? designFrom(result.marks.at(-1)?.suit) ?? factory()
    if (Array.isArray(v.completed))
      result.completed = v.completed.filter(
        (s: unknown) => typeof s === 'string' && /^[a-z0-9-]{1,24}$/.test(s),
      )
    if (Number.isSafeInteger(v.flights) && v.flights >= 0) result.flights = v.flights
  } catch {}
  return result
}
export function markNumber(p: Profile) {
  const key = JSON.stringify(p.draft)
  return p.marks.find((m) => JSON.stringify(m.suit) === key)?.serial ?? (p.marks.at(-1)?.serial ?? 0) + 1
}
export function archive(p: Profile) {
  const serial = markNumber(p)
  if (!p.marks.some((m) => m.serial === serial)) p.marks.push({ serial, suit: designFrom(p.draft)! })
  return serial
}
export const numberLabel = (serial: number) => 'Mark ' + String(serial).padStart(2, '0')
