import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { EXRLoader } from 'three/addons/loaders/EXRLoader.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { Arm } from '../rig/arm.ts'
import { Face, fitFounder } from '../rig/face.ts'
import { ramp, pulse } from '../rig/motion.ts'

export async function mount(container: HTMLElement, name: string, revision: number) {
  const ui = document.createElement('div')
  ui.className = 'controls'
  const stage = document.createElement('div')
  stage.className = 'stage'
  container.append(stage)
  const scene = new T.Scene()
  const isFace = name === 'founder',
    bay = name === 'hangar'
  const camera = new T.PerspectiveCamera(36, 1, bay ? 0.092 : isFace ? 0.008 : 0.032, bay ? 50 : 20)
  const renderer = new T.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' })
  renderer.toneMapping = T.ACESFilmicToneMapping
  renderer.toneMappingExposure = bay ? 0.93 : 1
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.35))
  renderer.shadowMap.enabled = bay
  renderer.shadowMap.type = T.PCFShadowMap
  stage.append(renderer.domElement, ui)
  const controls = new OrbitControls(camera, renderer.domElement)
  const [studio, { scene: model }, pilot] = await Promise.all([
    new EXRLoader().loadAsync('./env/studio.exr'),
    new GLTFLoader().loadAsync('./models/' + name + '.glb?rev=' + revision),
    name === 'mark' ? new GLTFLoader().loadAsync('./models/founder.glb?fit=' + revision) : null,
  ])
  studio.mapping = T.EquirectangularReflectionMapping
  scene.environment = studio
  scene.environmentIntensity = bay ? 0.23 : isFace ? 0.48 : 0.98
  scene.environmentRotation.y = 0.62
  scene.add(model)
  function sun(c: number, power: number, x: number, y: number, z: number) {
    const l = new T.DirectionalLight(c, power)
    l.position.set(x, y, z)
    scene.add(l)
    return l
  }
  if (!bay) {
    sun(0xffe6ce, isFace ? 1.38 : 1.04, -2, 2.4, 3.8)
    sun(0x9bd5ff, isFace ? 2.3 : 2.6, 2, 1.23, -1)
    sun(0xffbe86, 0.7, -2, -0.6, -1.2)
  } else {
    model.traverse((o) => {
      if (o instanceof T.Mesh) {
        o.receiveShadow = !o.name.startsWith('RS_')
        o.castShadow = true
      }
    })
    const spot = new T.SpotLight(0xfff0d7, 91, 16, 1.35, 0.72)
    spot.position.set(-1.22, 3.92, 1.3)
    spot.castShadow = true
    spot.shadow.bias = -0.0002
    spot.shadow.normalBias = 0.012
    spot.shadow.mapSize.set(1024, 1024)
    scene.add(spot)
    for (const [x, y, z, c, power] of [
      [4, 3, -3.3, 0xace0ff, 28],
      [-5, 3, -3, 0xc0e5ff, 32],
      [0, 2.6, -6.5, 0xffac5d, 32],
      [0, 3.7, 7, 0x8acbff, 38],
    ]) {
      const lamp = new T.PointLight(c, power, 9)
      lamp.position.set(x, y, z)
      scene.add(lamp)
    }
  }
  const face = isFace ? new Face(model) : null
  const fitted = pilot ? fitFounder(model, pilot.scene) : null
  if (fitted) fitted.root.visible = false
  const arm = name === 'arm' ? new Arm(model) : null
  arm?.aim(1.11, 1.1, 0.04)
  face?.demo(0)
  const b = new T.Box3().setFromObject(model)
  const target = b.getCenter(new T.Vector3())
  const size = b.getSize(new T.Vector3())
  const wide = innerWidth > 720
  const distance = Math.max(size.y, size.x * (wide ? 0.83 : 1.87)) * 2.08
  camera.position.copy(target).add(new T.Vector3(0.29, 0.103, 1).multiplyScalar(distance))
  if (bay) {
    target.set(0, 1.3, -1)
    camera.position.set(1.7, 1.92, 5.6)
    camera.fov = 65
  }
  if (isFace) {
    target.set(0, 1.735, 0.04)
    camera.position.set(0.079, 1.757, wide ? 0.63 : 0.72)
    camera.fov = 32
  }
  if (arm) {
    target.set(0.39, 0.91, 0.01)
    camera.position.set(1.46, 1.36, wide ? 3.7 : 5)
  }
  controls.minDistance = bay ? 0.24 : isFace ? 0.115 : 0.145
  controls.maxDistance = bay ? 12 : isFace ? 1.3 : 7
  controls.target.copy(target)
  controls.update()
  controls.saveState()
  let disposed = false
  const render = () => {
    if (disposed || !stage.isConnected) return
    container.dataset.pose = JSON.stringify(
      [...camera.position.toArray(), ...controls.target.toArray()].map((v) => +v.toFixed(3)),
    )
    renderer.render(scene, camera)
  }
  const resize = () => {
    const w = container.clientWidth,
      h = container.clientHeight
    camera.aspect = w / h
    camera.setViewOffset(w, h, 0, w <= 720 ? h * 0.076 : h * 0.027, w, h)
    camera.updateProjectionMatrix()
    renderer.setSize(w, h)
    render()
  }
  const observer = new ResizeObserver(resize)
  observer.observe(container)
  controls.addEventListener('change', render)
  let playing = false,
    time = 0,
    last = 0,
    raf = 0
  const visor = model.getObjectByName('visor')
  function button(label: string, cb: () => void) {
    const el = document.createElement('button')
    el.textContent = label
    el.onclick = cb
    ui.append(el)
    return el
  }
  if (face || arm || visor || bay) {
    const label = face ? 'Mimika' : arm ? 'Ruch chwytaka' : bay ? 'Brama' : 'Wizjer'
    const duration = face ? 11.92 : arm ? 5.8 : 4
    function update(now: number) {
      if (disposed || !stage.isConnected || !playing) return
      if (last === 0) last = now
      time += Math.min(0.08, (now - last) / 1000)
      last = now
      face?.demo(time)
      if (arm) {
        const q = ramp(0.1, 2.05, time) - ramp(3.43, 5.75, time)
        arm.aim(
          1.11 + q * 0.4,
          1.1 - q * 0.65 + 0.104 * Math.sin(q * Math.PI),
          0.04 - q * 0.43,
          2.16 + 0.42 * q,
          1 - (ramp(1.99, 2.25, time) - ramp(3.18, 3.42, time)),
        )
      }
      if (visor)
        visor.rotation.x =
          -((84 * Math.PI) / 180) * (ramp(0.1, 1.23, time) - ramp(2.84, 3.54, time)) +
          0.015 * pulse(3.55, 0.18, time)
      if (fitted && visor) {
        fitted.root.visible = visor.rotation.x < -0.003
        fitted.pose(
          time,
          0.28 * Math.sin(time * 1.35),
          0.05,
          0,
          0.17,
          0.25 * pulse(1, 1.9, time),
          pulse(3.35, 0.24, time),
        )
      }
      if (bay)
        model.getObjectByName('Door')!.position.y = 4.48 * (ramp(0.1, 1.5, time) - ramp(2.4, 3.95, time))
      render()
      if (time < duration) raf = requestAnimationFrame(update)
      else {
        time = 0
        last = 0
        playing = false
        run.textContent = '▷ ' + label
      }
    }
    const run = button('▷ ' + label, () => {
      playing = !playing
      last = 0
      run.textContent = playing ? 'Ⅱ  Pauza' : '▷ ' + label
      if (playing) raf = requestAnimationFrame(update)
      else cancelAnimationFrame(raf)
    })
  }
  if (name === 'mark' || name === 'partial' || isFace) {
    button(isFace ? 'Oczy' : 'Hełm', () => {
      controls.target.set(0, isFace ? 1.743 : 1.72, 0.05)
      camera.position.set(0.087, 1.751, isFace ? 0.295 : 0.82)
      controls.update()
    })
  }
  if (bay)
    button('Auto', () => {
      controls.target.set(-5.4, 0.61, -3.7)
      camera.position.set(-2.87, 1.14, -0.38)
      controls.update()
    })
  button('Przywróć widok', () => controls.reset())
  resize()
  return () => {
    disposed = true
    cancelAnimationFrame(raf)
    observer.disconnect()
    controls.dispose()
    scene.traverse((n) => {
      if (n instanceof T.Mesh) {
        n.geometry.dispose()
        for (const m of [n.material].flat()) {
          for (const t of Object.values(m)) if (t instanceof T.Texture) t.dispose()
          m.dispose()
        }
      }
    })
    studio.dispose()
    renderer.dispose()
    renderer.forceContextLoss()
    stage.remove()
  }
}
