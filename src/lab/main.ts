import { inspector } from './notes.ts'
const notes = import.meta.env.DEV ? inspector() : null
import './lab.css'
import portrait from '../../art/source/founder.png'
import helmet from '../../art/source/visor.png'

type Entry = [string, string, string, string, string?]
const refs: Record<string, Entry> = {
  visor: [
    'Hełm',
    'Mark 01',
    'Blender  /  Pierwszy odlew',
    'Panoramiczny wizjer i segmentowy pas optyczny',
    helmet,
  ],
  portrait: [
    'Portret',
    'Założyciel',
    'Projekt postaci  /  Materiał źródłowy',
    'Wzór skóry do modelu 3D',
    portrait,
  ],
}
const models: Record<string, Entry> = {
  partial: ['Prototyp', 'Mark 01', 'Zbroja  /  Pierwszy model 3D', 'Obróć myszką · Przybliż kółkiem'],
  mark: ['Zbroja', 'Mark 01', 'Zbroja  /  Model 3D', 'Obróć myszką · Przybliż kółkiem'],
  hangar: ['Warsztat', 'Warsztat', 'Malibu  /  Model 3D', 'Obróć myszką · Przesuń prawym przyciskiem'],
  founder: ['Twarz 3D', 'Założyciel', 'Postać  /  Model 3D', 'Obróć myszką · Przybliż kółkiem'],
  arm: ['Ramię', 'Montaż', 'Mechanizm  /  Model 3D', 'Obróć myszką · Przybliż kółkiem'],
}
const select = (id: string) => document.querySelector<HTMLElement>(id)!
const view = select('#view')
let revisions: Record<string, number> = {},
  entries = refs,
  active = '',
  ticket = 0,
  stop: undefined | (() => void)
async function show(key: string) {
  const request = ++ticket
  const e = entries[key] ?? entries[Object.keys(entries)[0]]
  active = key in entries ? key : Object.keys(entries)[0]
  notes?.set(active, String(revisions[active] || 'ref-1'), undefined, () => view.dataset.pose || '')
  sessionStorage.setItem('lab.key', active)
  select('#kind').textContent = e[2]
  select('#subject').textContent = e[1]
  select('#action').textContent = e[3]
  select('nav').replaceChildren(
    ...Object.entries(entries).map(([id, [label]]) => {
      const button = document.createElement('button')
      button.textContent = label
      button.setAttribute('aria-current', String(active === id))
      button.onclick = () => show(id)
      return button
    }),
  )
  select('nav button[aria-current=true]').scrollIntoView({ block: 'nearest', inline: 'nearest' })
  stop?.()
  stop = undefined
  view.dataset.pose = ''
  view.replaceChildren()
  if (e[4]) {
    const img = new Image()
    img.alt = e[1]
    img.className = 'source ' + active
    img.src = e[4]
    view.append(img)
  } else {
    try {
      const { mount } = await import('./studio.ts')
      if (request !== ticket) return
      const dispose = await mount(view, active, revisions[active])
      if (request !== ticket) dispose()
      else stop = dispose
    } catch (error) {
      console.error(error)
      select('#action').textContent = 'Trwa przygotowanie podglądu'
    }
  }
}
function go(by: number) {
  const ids = Object.keys(entries)
  show(ids[(ids.indexOf(active) + by + ids.length) % ids.length])
}
select('#prev').onclick = () => go(-1)
select('#next').onclick = () => go(1)
window.addEventListener('keydown', (e) => {
  if (e.key === 'ArrowRight') go(1)
  if (e.key === 'ArrowLeft') go(-1)
})
async function refresh() {
  let data: Record<string, number> = {}
  if (import.meta.env.DEV) {
    try {
      data = await (await fetch('/__models')).json()
    } catch {
      return
    }
  }
  const changed = Object.keys(models).filter((key) => data[key] && data[key] !== revisions[key])
  if (!active || (changed.length && !notes?.writing())) {
    revisions = data
    entries = { ...Object.fromEntries(Object.entries(models).filter(([id]) => data[id])), ...refs }
    const start = location.hash.slice(1) || sessionStorage.getItem('lab.key') || Object.keys(entries)[0]
    await show(active ? changed[0] : start)
  }
}
void refresh()
if (import.meta.env.DEV) setInterval(refresh, 3400)
