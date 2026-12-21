export const clamp = (n: number, min = 0, max = 1) => Math.max(min, Math.min(max, n))
export const mix = (a: number, b: number, t: number) => a + (b - a) * t
export function ramp(a: number, b: number, t: number) {
  const q = clamp((t - a) / (b - a))
  return q * q * (3 - 2 * q)
}
export function pulse(a: number, d: number, t: number) {
  const q = clamp((t - a) / d)
  return 16 * q * q * (1 - q) * (1 - q)
}
export function springValue(t: number, frequency: number, damping: number) {
  if (t <= 0) return 0
  const w = Math.PI * 2 * frequency
  const a = damping * w,
    b = w * Math.sqrt(1 - damping * damping)
  return 1 - Math.exp(-a * t) * (Math.cos(b * t) + (a / b) * Math.sin(b * t))
}
/** Exact critical damping step with a constant goal. Retargeting keeps velocity. */
export class Spring {
  value: number
  velocity = 0
  constructor(value = 0) {
    this.value = value
  }
  reset(value: number) {
    this.value = value
    this.velocity = 0
  }
  step(goal: number, dt: number, rate = 12) {
    const x = this.value - goal,
      c = this.velocity + rate * x
    const decay = Math.exp(-rate * dt)
    this.value = goal + (x + c * dt) * decay
    this.velocity = (this.velocity - rate * c * dt) * decay
    return this.value
  }
}
export function reach(x: number, y: number, z: number, angle: number) {
  const yaw = -Math.atan2(z, x)
  const dx = Math.hypot(x, z) - 0.306 * Math.sin(angle),
    dy = y - 0.42 - 0.306 * Math.cos(angle)
  const r = clamp(Math.hypot(dx, dy), 0.0201, 2.1799)
  const shoulder =
    Math.atan2(dx, dy) - Math.acos(clamp((1.1 ** 2 + r * r - 1.08 ** 2) / (2 * r * 1.1), -1, 1))
  const elbow = Math.acos(clamp((r * r - 1.1 ** 2 - 1.08 ** 2) / (2 * 1.1 * 1.08), -1, 1))
  return { yaw, boom: -shoulder, jib: -elbow, wrist: shoulder + elbow - angle }
}
