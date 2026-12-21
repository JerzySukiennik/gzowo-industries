import { Object3D } from 'three'
import { reach } from './motion.ts'

export class Arm {
  base: Object3D
  boom: Object3D
  jib: Object3D
  wrist: Object3D
  left: Object3D
  right: Object3D
  root: Object3D
  constructor(root: Object3D) {
    this.root = root
    this.base = root.getObjectByName('Plinth')!
    this.boom = root.getObjectByName('Boom')!
    this.jib = root.getObjectByName('Jib')!
    this.wrist = root.getObjectByName('Wrist')!
    this.left = root.getObjectByName('JawA')!
    this.right = root.getObjectByName('JawB')!
  }
  aim(x: number, y: number, z: number, toolAngle = 2.16, open = 1) {
    const p = this.root.position
    const r = reach(x - p.x, y - p.y, z - p.z, toolAngle)
    this.base.rotation.y = r.yaw
    this.boom.rotation.z = r.boom
    this.jib.rotation.z = r.jib
    this.wrist.rotation.z = r.wrist
    this.left.position.x = -0.043 - 0.038 * open
    this.right.position.x = -this.left.position.x
    this.left.rotation.z = 0.138 * open - 0.052
    this.right.rotation.z = -this.left.rotation.z
  }
}
