import * as T from 'three'
import { parts, sides, type Slot, type Area } from '../rig/catalog.ts'
import { fitFounder, type Face } from '../rig/face.ts'
import { ramp, pulse, clamp } from '../rig/motion.ts'
import { type Design } from './design.ts'

export function named(root: T.Object3D, name: string): T.Object3D {
  const result = root.getObjectByName(name)
  if (!result) throw new Error('Missing mechanical node ' + name)
  return result
}
export function equipmentOn(
  root: T.Object3D,
  template: T.Object3D,
  zone: Area,
  slot: Slot,
  part: number,
  cap: number,
) {
  const mount = named(root, 'hp_' + slot)
  mount.clear()
  if (!part) return
  const side = slot.endsWith('_L') ? 1 : -1
  const ref = zone + '_' + part,
    attachment = named(template, ref).clone()
  if (zone === 'back') attachment.rotation.y = Math.PI
  if (zone === 'shoulder') {
    attachment.rotation.set(-0.51, (side * Math.PI) / 2, 0, 'YXZ')
    attachment.position.set(0.007 * side, -0.014, 0)
  }
  if (zone === 'forearm') attachment.rotation.set(-0.091, (side * Math.PI) / 2, 0, 'YXZ')
  if (zone === 'shin') attachment.rotation.x = 0.06
  mount.add(attachment)
  if (cap) named(attachment, ref + '_port').add(named(template, cap === 1 ? 'stripe' : 'beacon').clone())
}
type PBR = T.MeshPhysicalMaterial
export class Suit {
  root = new T.Group()
  body: T.Group
  equipment: T.Group
  joints = {} as Record<Slot, T.Object3D>
  shell = {} as Record<Slot, T.Object3D>
  visor: T.Object3D
  flaps: T.Object3D[]
  mats: Record<string, PBR> = {}
  face: Face | null = null
  emitters: T.Object3D[]
  mounts = {} as Record<Area, T.Object3D>
  previous = ''
  constructor(mark: T.Group, equipment: T.Group, founder?: T.Group) {
    this.body = mark.clone()
    this.equipment = equipment.clone()
    this.root.rotation.order = 'YZX'
    this.root.add(this.body)
    for (const { slot, anchor } of parts) {
      this.joints[slot] = named(this.body, 'joint_' + slot)
      this.shell[slot] = named(this.body, 'shell_' + slot)
      if (anchor && !this.mounts[anchor]) this.mounts[anchor] = named(this.body, 'hp_' + slot)
    }
    const localMaterials = (mesh: T.Object3D) => {
      if (!(mesh instanceof T.Mesh)) return
      const m: PBR = mesh.material
      // Archive copies share geometry and maps. Colour and wear are per suit.
      mesh.material = this.mats[m.name] ??= m.clone()
      mesh.castShadow = true
      mesh.receiveShadow = false
    }
    this.body.traverse(localMaterials)
    this.equipment.traverse(localMaterials)
    this.visor = named(this.body, 'visor')
    this.flaps = sides.map((s) => named(this.body, 'flap_' + s))
    this.emitters = ['sole_L', 'sole_R', 'palm_L', 'palm_R', 'cell', 'optic'].map((n) => named(this.body, n))
    if (founder) {
      this.face = fitFounder(this.body, founder)
      this.face.root.visible = false
    }
    this.body.position.y = -1
    this.root.position.y = 1
  }
  fit(d: Design) {
    const changed = JSON.stringify(d.fittings)
    if (this.previous !== changed) {
      this.previous = changed
      for (const { slot, anchor } of parts) {
        if (!anchor) continue
        const { part, cap } = d.fittings[anchor]
        equipmentOn(this.body, this.equipment, anchor, slot, part, cap)
      }
    }
    const [base, alloy, trim, light] = d.colors
    const paint = this.mats.GI_Paint,
      glow = this.mats.GI_Glow
    paint.color.set(base)
    this.mats.GI_Alloy.color.set(alloy)
    this.mats.GI_Trim.color.set(trim)
    glow.color.set(light)
    glow.emissive.set(light)
    const coat = d.finish === 'paint',
      matte = d.finish === 'matte'
    paint.roughness = (matte ? 1.54 : coat ? 0.82 : 0.962) + d.wear * 0.44
    paint.metalness = (coat ? 0.63 : matte ? 0.73 : 0.93) - 0.11 * d.wear
    paint.clearcoat = coat ? 1 : matte ? 0.06 : 0.16
    paint.clearcoatRoughness = (coat ? 0.122 : matte ? 0.43 : 0.19) + 0.21 * d.wear
    this.mats.GI_Alloy.roughness = 0.97 + d.wear * 0.54
    this.mats.GI_Trim.roughness = 1 + d.wear * 0.49
  }
  power(q: number) {
    this.mats.GI_Glow.emissiveIntensity = 0.018 + 5.8 * q
  }
  /** Start each authored pose from a known bind pose, including when seeking. */
  reset() {
    for (const { slot } of parts) {
      this.joints[slot].rotation.set(0, 0, 0)
      const shell = this.shell[slot]
      shell.visible = true
      shell.position.set(0, 0, 0)
      shell.rotation.set(0, 0, 0)
      shell.scale.setScalar(1)
    }
    this.root.position.set(0, 1, 0)
    this.root.rotation.set(0, 0, 0, 'YZX')
    this.visor.rotation.x = 0
    for (const flap of this.flaps) flap.rotation.x = 0
    this.power(1)
    if (this.face) {
      this.face.root.visible = false
      this.face.hair.visible = false
    }
  }
  stand(t: number, seed = 0, open = 0) {
    const j = this.joints,
      b = Math.sin(t * 1.72 + seed)
    j.chest.rotation.x = 0.01 * b - 0.012
    j.abdomen.rotation.y = -0.054 + Math.sin(0.57 * t + seed) * 0.021
    j.head.rotation.x = 0.038 - 0.014 * b
    j.head.rotation.y = 0.126 + Math.sin(0.63 * t + seed) * 0.063
    j.head.rotation.z = 0.022 * Math.sin(t * 0.38 + seed)
    for (const s of sides) {
      const k = s === 'L' ? 1 : -1
      j[`upperarm_${s}`].rotation.z = k * (0.086 + 0.012 * b)
      j[`forearm_${s}`].rotation.x = -0.14 - 0.03 * k
      j[`hand_${s}`].rotation.z = 0.15 * k
      j[`hand_${s}`].rotation.x = 0.046 * k
    }
    this.visor.rotation.x = -1.466 * open
    if (this.face) {
      this.face.root.visible = open > 0.001
      if (open > 0.001)
        this.face.pose(t, 0.34 * Math.sin(t), -0.13 + 0.16 * b, 0, 0, 0.24 * pulse(0, 2.4, t % 4))
    }
    this.power(0.96 + 0.044 * b)
  }
  /** Pivot the chest into the airflow. The legs trail the hips and the visor holds the horizon. */
  air(
    t: number,
    speed: number,
    turn: number,
    braking: number,
    climb: number,
    lift: number,
    acceleration: number,
    boost: number,
    shock: number,
    land = 0,
  ) {
    const j = this.joints
    const glide = ramp(2, 34, speed),
      cruise = glide * (1 - braking * 0.49),
      bank = turn * (0.13 + 0.92 * glide)
    const bow = cruise * (1.203 - 0.645 * climb) + boost * 0.107 - 0.28 * braking
    const breath = Math.sin(t * 1.95) * 0.013
    this.root.rotation.z = bank
    this.root.rotation.x = bow + breath - 0.13 * shock
    j.pelvis.rotation.x = 0.084 * acceleration + 0.14 * land
    j.abdomen.rotation.x = 0.092 * cruise + 0.16 * braking + 0.32 * land
    j.abdomen.rotation.y = -0.146 * turn
    j.chest.rotation.x = -0.098 * cruise - 0.12 * shock + 0.093 * land
    j.chest.rotation.z = -turn * 0.125
    j.head.rotation.x = -clamp(bow * 0.83, -0.25, 1.08) - breath + 0.031 * braking + 0.13 * land
    j.head.rotation.y = 0.34 * turn + 0.037 * Math.sin(t * 0.83)
    j.head.rotation.z = -0.49 * bank
    for (let i = 0; i < 2; ++i) {
      const s = sides[i],
        k = i === 0 ? 1 : -1
      const out = clamp(-k * turn)
      const drag = 0.08 * Math.sin(t * 2.7 + 0.62 * i) + 0.055 * Math.cos(t * 1.13)
      j[`shoulder_${s}`].rotation.z = k * (0.03 + 0.132 * braking + 0.06 * out)
      j[`upperarm_${s}`].rotation.set(
        0.21 + 0.21 * cruise - 0.44 * braking + 0.084 * lift + drag * 0.27,
        -k * (0.19 + 0.44 * cruise),
        k * (0.19 + 0.31 * (1 - glide) + 0.77 * braking + 0.28 * out + 0.21 * land + 0.041 * drag),
      )
      j[`forearm_${s}`].rotation.x = -0.18 - 0.25 * braking - 0.25 * out - 0.33 * land + 0.025 * k
      j[`hand_${s}`].rotation.set(
        -0.067 - 0.19 * braking + 0.063 * boost,
        k * (0.27 + 0.54 * cruise),
        k * (0.83 - 0.41 * glide + 0.17 * lift - 0.14 * drag),
      )
      const trail = (1 - cruise) * (0.104 + 0.087 * k + drag * 0.31)
      j[`thigh_${s}`].rotation.set(
        -trail - 0.41 * braking - 0.026 * cruise - 0.059 * k * turn - (0.8 + 0.28 * k) * land,
        0,
        k * (0.03 + 0.071 * braking + 0.066 * out),
      )
      j[`shin_${s}`].rotation.x = trail * 1.67 + 0.102 * glide + 0.38 * braking + 0.13 * out + 1.26 * land
      j[`foot_${s}`].rotation.x = 0.087 + glide * 0.74 + 0.147 * boost - 0.19 * braking - 0.45 * land
      this.flaps[i].rotation.x =
        -(0.94 * braking + 0.51 * out + 0.158 * boost + 0.019 * Math.sin(t * 3.4 + i)) * lift
    }
    this.power(0.93 + 0.37 * boost + 0.17 * Math.sin(13 * t) * shock)
  }
}
