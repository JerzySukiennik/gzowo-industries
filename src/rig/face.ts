import { Mesh, Object3D } from 'three'
import { clamp, ramp, pulse } from './motion.ts'
type Binding = [number[], number]
const laterality = ['Left', 'Right']
const smileSides = [1, 0.72]
/** Animates the authored head, including the matching brow, occlusion, beard and lash targets. */
export class Face {
  binds: Record<string, Binding[]> = {}
  left: Object3D
  right: Object3D
  hair: Object3D
  root: Object3D
  constructor(root: Object3D) {
    this.root = root
    this.left = root.getObjectByName('Eye_L')!
    this.right = root.getObjectByName('Eye_R')!
    this.hair = root.getObjectByName('Hair')!
    root.traverse((n) => {
      if (n instanceof Mesh && n.morphTargetDictionary && n.morphTargetInfluences) {
        for (const [name, index] of Object.entries(n.morphTargetDictionary)) {
          ;(this.binds[name] ??= []).push([n.morphTargetInfluences, index as number])
        }
      }
    })
  }
  set(name: string, value: number) {
    const binds = this.binds[name]
    if (!binds) return
    for (let i = 0; i < binds.length; i++) binds[i][0][binds[i][1]] = clamp(value)
  }
  pose(t: number, lookX = 0, lookY = 0, load = 0, alarm = 0, smile = 0, impact = 0, turn = 0) {
    const phase = t % 11.927
    let blink = impact * 0.82
    for (const start of [1.71, 5.84, 6.17, 10.22]) {
      const d = phase - start
      if (d >= 0 && d < 0.241) blink = Math.max(blink, ramp(0, 0.068, d) * (1 - ramp(0.082, 0.231, d)))
    }
    const tx = clamp(0.24 * lookX + 0.018 * Math.sin(0.63 * t) + 0.0023 * Math.sin(13 * t), -0.3, 0.3)
    const ty = clamp(-0.18 * lookY + 0.012 * Math.sin(1.05 * t), -0.18, 0.18)
    this.left.rotation.set(ty, tx - 0.019, 0, 'YXZ')
    this.right.rotation.set(ty, tx + 0.019, 0, 'YXZ')
    const down = Math.max(0, ty * 4.8)
    this.set('browInnerUp', 0.052 + 0.05 * Math.sin(t * 0.97) + 0.56 * alarm + 0.07 * smile)
    this.set('jawOpen', 0.025 + 0.015 * Math.sin(t * 1.9) + 0.125 * alarm + 0.045 * smile + 0.067 * load)
    this.set('jawForward', load * 0.15)
    this.set('mouthClose', load * 0.26)
    this.set('mouthPucker', 0.21 * load)
    this.set('swallow', pulse(7.23, 0.67, phase))
    this.set('loadDown', load)
    this.set('loadLeft', Math.max(0, turn))
    this.set('loadRight', Math.max(0, -turn))
    for (let i = 0; i < 2; i++) {
      const side = laterality[i]
      const sx = i === 0 ? 1 : -1
      const squint = (0.048 + load * 0.42 + impact * 0.34 + smile * 0.19) * (1 - blink)
      this.set('eyeBlink' + side, blink + (1 - blink) * 0.12 * down)
      this.set('eyeLookIn' + side, -sx * tx * 3.1)
      this.set('eyeLookOut' + side, sx * tx * 3.1)
      this.set('eyeLookDown' + side, down)
      this.set('eyeLookUp' + side, -ty * 4)
      this.set('eyeSquint' + side, squint)
      this.set('eyeWide' + side, 0.42 * alarm * (1 - blink))
      this.set('browDown' + side, 0.13 + 0.37 * load + 0.28 * impact - 0.1 * alarm)
      this.set('browOuterUp' + side, 0.075 + 0.37 * alarm + smile * (i === 0 ? 0.34 : 0.045))
      this.set('cheekSquint' + side, 0.07 + 0.22 * load + 0.12 * impact + 0.43 * smile * smileSides[i])
      this.set('noseSneer' + side, 0.15 * load + 0.18 * impact)
      this.set('mouthSmile' + side, smile * smileSides[i])
      this.set('mouthPress' + side, 0.29 * load + 0.38 * impact)
      this.set('mouthDimple' + side, smile * 0.38)
      this.set('mouthFrown' + side, 0.15 * alarm + 0.17 * load)
      this.set('mouthStretch' + side, 0.19 * load)
    }
  }
  demo(t: number) {
    const p = t % 11.927
    const glance = ramp(0.72, 0.83, p) - ramp(2.34, 2.5, p)
    const shift = ramp(5.3, 5.4, p) - ramp(7.2, 7.33, p)
    this.pose(
      t,
      0.75 * glance - 0.86 * shift,
      0.19 * glance - 0.52 * shift,
      pulse(8, 2.51, p) * 0.86,
      pulse(0.75, 1.8, p) * 0.6,
      pulse(2.4, 3.8, p) * 0.85,
    )
  }
}

/** Preserve the bind pose in metres, then follow the neck through every shot. */
export function fitFounder(suit: Object3D, model: Object3D) {
  const hinge = suit.getObjectByName('joint_head')
  if (!hinge) throw Error('Missing head pivot')
  hinge.attach(model)
  const face = new Face(model)
  face.hair.visible = false
  face.pose(0)
  return face
}
