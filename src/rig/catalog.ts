/** Data is in metres, kilograms and seconds. Positive Z faces the sea. */
export const version = 1 as const
export const sides = ['L', 'R'] as const
export type Side = (typeof sides)[number]
export const areas = ['chest', 'back', 'shoulder', 'forearm', 'shin'] as const
export type Area = (typeof areas)[number]
type Single = 'pelvis' | 'abdomen' | 'chest' | 'back' | 'head'
type Paired = 'foot' | 'shin' | 'thigh' | 'shoulder' | 'upperarm' | 'forearm' | 'hand'
export type Slot = Single | `${Paired}_${Side}`
export interface Part {
  slot: Slot
  parent: Slot | null
  offset: [number, number, number]
  seat: number
  travel: number
  mass: number
  anchor?: Area
}
const fixed: Part[] = [
  { slot: 'pelvis', parent: null, offset: [0, -0.55, 0.62], seat: 4.2, travel: 0.94, mass: 5.7 },
  { slot: 'abdomen', parent: 'pelvis', offset: [0, 0.1, 0.79], seat: 5.06, travel: 0.91, mass: 4.5 },
  {
    slot: 'back',
    parent: 'chest',
    offset: [0, 0.31, -0.86],
    seat: 6.14,
    travel: 1.04,
    mass: 8.6,
    anchor: 'back',
  },
  {
    slot: 'chest',
    parent: 'abdomen',
    offset: [0, 0.16, 0.89],
    seat: 7.39,
    travel: 1.23,
    mass: 10.4,
    anchor: 'chest',
  },
  { slot: 'head', parent: 'chest', offset: [0, 0.67, -0.1], seat: 13.05, travel: 1.47, mass: 3.8 },
]
function paired(side: Side): Part[] {
  const d = side === 'L' ? 1 : -1
  const t = side === 'L' ? 0 : 0.102
  return [
    {
      slot: `foot_${side}`,
      parent: `shin_${side}`,
      offset: [0.03 * d, -0.52, 0.07],
      seat: 1.08 + t,
      travel: 0.74,
      mass: 2.1,
    },
    {
      slot: `shin_${side}`,
      parent: `thigh_${side}`,
      offset: [0.61 * d, -0.28, 0.44],
      seat: 2.03 + t,
      travel: 0.91,
      mass: 3.8,
      anchor: 'shin',
    },
    {
      slot: `thigh_${side}`,
      parent: 'pelvis',
      offset: [0.74 * d, 0.1, 0.15],
      seat: 3.19 + t,
      travel: 1.01,
      mass: 4.1,
    },
    {
      slot: `upperarm_${side}`,
      parent: `shoulder_${side}`,
      offset: [0.76 * d, 0.08, -0.14],
      seat: 8.53 + t,
      travel: 0.91,
      mass: 1.75,
    },
    {
      slot: `forearm_${side}`,
      parent: `upperarm_${side}`,
      offset: [0.89 * d, -0.06, 0.12],
      seat: 9.58 + t,
      travel: 0.96,
      mass: 2.75,
      anchor: 'forearm',
    },
    {
      slot: `hand_${side}`,
      parent: `forearm_${side}`,
      offset: [0.32 * d, -0.48, 0.21],
      seat: 10.27 + t,
      travel: 0.69,
      mass: 1.3,
    },
    {
      slot: `shoulder_${side}`,
      parent: 'chest',
      offset: [0.7 * d, 0.38, -0.04],
      seat: 11.35 + t,
      travel: 0.93,
      mass: 1.9,
      anchor: 'shoulder',
    },
  ]
}
export const parts = [...fixed, ...sides.flatMap(paired)].sort((a, b) => a.seat - b.seat)
export const zones = ['GI_Paint', 'GI_Alloy', 'GI_Trim', 'GI_Glow', 'GI_Glass', 'GI_Suit'] as const
export const effects: Record<string, Slot> = {
  cell: 'chest',
  optic: 'head',
  palm_L: 'hand_L',
  palm_R: 'hand_R',
  sole_L: 'foot_L',
  sole_R: 'foot_R',
}
export const hinges: Record<string, Slot> = { visor: 'head', flap_L: 'back', flap_R: 'back' }
export const totalMass = parts.reduce((m, p) => m + p.mass, 0)
export const timeline = { visor: 14.42, power: 14.72, hud: 15.38, full: 18.5, quick: 3.8 } as const
