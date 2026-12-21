import test from 'node:test'
import assert from 'node:assert/strict'
import { Spring, reach, springValue } from '../src/rig/motion.ts'

test('tracking is frame independent and preserves velocity on target changes', () => {
  const results = [20, 30, 60, 120].map((rate) => {
    const f = new Spring()
    for (let i = 0; i < rate / 2; i++) f.step(i < rate / 5 ? 1 : -0.3, 1 / rate, 9)
    return [f.value, f.velocity]
  })
  for (const [x, v] of results) {
    assert.ok(Math.abs(results[0][0] - x) < 1e-8)
    assert.ok(Math.abs(results[0][1] - v) < 1e-8)
  }
  assert.equal(springValue(0, 7, 0.86), 0)
  assert.ok(Math.abs(springValue(1, 7, 0.86) - 1) < 1e-6)
})
test('paired end effectors seat correctly throughout the service envelope', () => {
  for (const side of [-1, 1])
    for (const [x, y, z, angle] of [
      [0.817, 1.49, 0.46, 2.1],
      [0.67, 0.965, 0.38, 2.43],
      [1.45, 1.842, 0.52, 1.34],
      [1.31, 0.37, 0.755, 2.21],
    ]) {
      const { boom, jib, wrist, yaw } = reach(side * x, y, z, angle)
      const length =
        -Math.sin(boom) * 1.1 - Math.sin(boom + jib) * 1.08 - Math.sin(boom + jib + wrist) * 0.306
      const height =
        0.42 + Math.cos(boom) * 1.1 + Math.cos(boom + jib) * 1.08 + Math.cos(boom + jib + wrist) * 0.306
      assert.ok(
        Math.hypot(x * side - length * Math.cos(yaw), height - y, z + length * Math.sin(yaw)) < 0.0001,
      )
    }
})
