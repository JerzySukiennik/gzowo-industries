import './notes.css'

interface Note {
  item: string
  rev: string
  area: string
  score: number
  note: string
  time: string
  read: boolean
}
const labels: Record<string, string[]> = {
  visor: ['Hełm', 'Wizjer', 'Lakier', 'Szczęka', 'Światło'],
  portrait: ['Portret', 'Oczy', 'Włosy', 'Zarost', 'Rysy twarzy'],
  partial: ['Prototyp', 'Hełm', 'Wizjer', 'Lakier', 'Tułów', 'Rdzeń', 'Plecy'],
  mark: [
    'Zbroja',
    'Hełm',
    'Wizjer',
    'Tułów',
    'Rdzeń',
    'Plecy',
    'Barki',
    'Ramiona',
    'Przedramiona',
    'Dłonie',
    'Brzuch',
    'Biodra',
    'Uda',
    'Kolana',
    'Łydki',
    'Buty',
    'Lakier',
  ],
  founder: ['Twarz 3D', 'Oczy', 'Włosy', 'Skóra', 'Usta', 'Mimika'],
  hangar: ['Warsztat', 'Oświetlenie', 'Stół', 'Podest', 'Samochód', 'Brama', 'Podłoga', 'Sufit'],
  arm: ['Ramię', 'Chwytak', 'Mechanizm', 'Wykończenie'],
  rig: ['Mocowania', 'Kolejność', 'Czas montażu'],
}
type Context = { item: string; rev: string; labels: string[]; getView: () => string }
export function inspector() {
  let context: Context = { item: '', rev: '', labels: [], getView: () => '' }
  let records: Note[] = []
  let score = 0,
    busy = false
  const root = document.createElement('aside')
  root.id = 'review'
  root.setAttribute('aria-label', 'Twoje uwagi')
  root.innerHTML = `
    <button class="toggle" type="button" aria-expanded="true" aria-controls="editor">
     <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M4 4h16v13H9l-5 4z"/><path d="M8 9h8M8 12h5"/></svg>
     <span>Twoje uwagi</span><em></em><b>−</b>
    </button>
    <form id="editor">
      <select aria-label="Co oceniasz?"></select>
      <div class="stars" role="group" aria-label="Ocena od 1 do 5"></div>
      <textarea maxlength="4000" rows="2" placeholder="Dopisz uwagę…" aria-label="Dopisz uwagę"></textarea>
      <div class="send"><span role="status"></span><button type="submit">Zapisz</button></div>
      <details><summary></summary><div class="history"></div></details>
    </form>`
  document.body.append(root)
  const find = <T extends HTMLElement>(sel: string) => root.querySelector<T>(sel)!
  const form = find<HTMLFormElement>('form'),
    note = find<HTMLTextAreaElement>('textarea'),
    area = find<HTMLSelectElement>('select')
  const toggle = find<HTMLButtonElement>('.toggle'),
    status = find('span[role]'),
    submit = find<HTMLButtonElement>('button[type=submit]')
  const stars = Array.from({ length: 5 }, (_, i) => {
    const el = document.createElement('button')
    el.type = 'button'
    el.setAttribute('aria-label', i + 1 + ' z 5')
    el.innerHTML =
      '<svg viewBox="0 0 24 24" width="21" height="21" stroke-width="1.3" stroke="currentColor" aria-hidden="true"><path d="m12 2 3.1 6.4 7 1-5.05 5 1.2 7L12 18l-6.25 3.4 1.2-7-5.05-5 7-1Z"/></svg>'
    el.onclick = () => {
      score = score === i + 1 ? 0 : i + 1
      saveDraft()
    }
    find('.stars').append(el)
    return el
  })
  function update() {
    submit.disabled = busy || !(score || note.value.trim())
    stars.forEach((s, i) => s.setAttribute('aria-pressed', String(i < score)))
  }
  function draftKey() {
    return 'gi.playtest.' + context.item
  }
  function saveDraft() {
    status.textContent = ''
    try {
      localStorage.setItem(draftKey(), JSON.stringify({ area: area.value, score, note: note.value }))
    } catch {}
    update()
  }
  function open(on: boolean) {
    form.hidden = !on
    toggle.setAttribute('aria-expanded', String(on))
    find('b').textContent = on ? '−' : '+'
    root.classList.toggle('collapsed', !on)
  }
  toggle.onclick = () => {
    open(Boolean(form.hidden))
    sessionStorage.setItem('lab.expanded', String(!form.hidden))
  }
  open((sessionStorage.getItem('lab.expanded') ?? String(innerWidth > 900 && innerHeight > 600)) === 'true')
  note.oninput = saveDraft
  area.onchange = saveDraft
  root.addEventListener('keydown', (e) => {
    e.stopPropagation()
    if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
      e.preventDefault()
      if (!submit.disabled) form.requestSubmit()
    }
    if (e.key === 'Escape') {
      open(false)
      toggle.blur()
    }
  })
  function history() {
    const items = records.filter((n) => n.item === context.item).reverse()
    find('em').textContent = items.length ? String(items.length) : ''
    find('details').hidden = !items.length
    find('summary').textContent = 'Zapisane (' + items.length + ')'
    find('.history').replaceChildren(
      ...items.map((n) => {
        const row = document.createElement('div')
        const head = document.createElement('strong')
        head.textContent =
          n.area + (n.score ? '  ·  ' + n.score + '/5' : '') + '  ·  ' + (n.read ? 'Odczytane' : 'Zapisane')
        const date = document.createElement('time')
        date.textContent =
          new Date(n.time).toLocaleString('pl-PL') + (n.rev !== context.rev ? '  ·  Starsza wersja' : '')
        row.append(head, document.createTextNode(n.note), date)
        return row
      }),
    )
  }
  async function reload() {
    try {
      const data = await (await fetch('/__notes', { cache: 'no-store' })).json()
      if (Array.isArray(data)) {
        records = data
        history()
      }
    } catch {}
  }
  form.onsubmit = async (e) => {
    e.preventDefault()
    if (busy || submit.disabled) return
    busy = true
    update()
    const old = context
    const saved = {
      item: old.item,
      rev: old.rev,
      area: area.value,
      score,
      note: note.value,
      view: old.getView().slice(0, 600),
    }
    status.textContent = 'Zapisywanie…'
    try {
      const res = await fetch('/__notes', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(saved),
      })
      if (!res.ok) throw Error()
      const entry = await res.json()
      if (!entry.id) throw Error()
      if (
        context === old &&
        score === saved.score &&
        note.value === saved.note &&
        area.value === saved.area
      ) {
        score = 0
        note.value = ''
        saveDraft()
        status.textContent = 'Zapisano ✓'
        note.blur()
      }
      records.push(entry)
      history()
    } catch {
      if (context === old) status.textContent = 'Błąd zapisu. Spróbuj ponownie.'
    } finally {
      busy = false
      update()
    }
  }
  void reload()
  setInterval(() => {
    if (!document.hidden) void reload()
  }, 15000)
  return {
    set(item: string, rev: string, options = labels[item] ?? [item], getView = () => location.hash) {
      if (context.item === item && context.rev === rev) return
      context = { item, rev, labels: options, getView }
      area.replaceChildren(...options.map((x) => new Option(x, x)))
      let draft
      try {
        draft = JSON.parse(localStorage.getItem(draftKey()) ?? 'null')
      } catch {}
      if (draft?.area && options.includes(draft.area)) area.value = draft.area
      score = draft?.score ?? 0
      note.value = draft?.note ?? ''
      status.textContent = ''
      find<HTMLDetailsElement>('details').open = false
      update()
      history()
    },
    pick(label: string) {
      if (context.labels.includes(label) && !note.value && !score) area.value = label
    },
    writing() {
      return busy || !!note.value || !!score || root.contains(document.activeElement)
    },
    open,
  }
}
