import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'

export async function mount(container: HTMLElement, name: string, revision: number) {
  const scene = new T.Scene()
  const camera = new T.PerspectiveCamera(36, 1, 0.005, 150)
  const renderer = new T.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' })
  renderer.toneMapping = T.ACESFilmicToneMapping
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5))
  container.append(renderer.domElement)
  const controls = new OrbitControls(camera, renderer.domElement)
  const room = new RoomEnvironment()
  const pmrem = new T.PMREMGenerator(renderer)
  const studio = pmrem.fromScene(room, 0.03)
  scene.environment = studio.texture
  pmrem.dispose()
  room.dispose()
  const { scene: model } = await new GLTFLoader().loadAsync('./models/' + name + '.glb?t=' + revision)
  scene.add(model)
  const key = new T.DirectionalLight(0xffe6c6, 1.95)
  key.position.set(-2, 3, 3)
  const rim = new T.DirectionalLight(0x9deafa, 3)
  rim.position.set(1, 2, -2)
  scene.add(key, rim)
  const b = new T.Box3().setFromObject(model)
  const target = b.getCenter(new T.Vector3())
  const size = b.getSize(new T.Vector3()).length()
  camera.position.copy(target).add(new T.Vector3(0.58, 0.13, 1.54).multiplyScalar(size))
  if (name === 'hangar') {
    target.set(0, 1.3, -1)
    camera.position.set(2.2, 1.8, 5.6)
    camera.fov = 65
  }
  controls.target.copy(target)
  controls.update()
  const render = () => {
    container.dataset.pose = JSON.stringify(
      [...camera.position.toArray(), ...controls.target.toArray()].map((v) => +v.toFixed(3)),
    )
    renderer.render(scene, camera)
  }
  const resize = () => {
    const w = container.clientWidth,
      h = container.clientHeight
    camera.aspect = w / h
    camera.setViewOffset(w, h, w > 900 ? -w * 0.02 : 0, 0, w, h)
    camera.updateProjectionMatrix()
    renderer.setSize(w, h)
    render()
  }
  const observer = new ResizeObserver(resize)
  observer.observe(container)
  controls.addEventListener('change', render)
  resize()
  return () => {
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
    renderer.domElement.remove()
  }
}
