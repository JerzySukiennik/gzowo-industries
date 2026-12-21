/** Print a private comparison board of supplied frames without including them in the game. */
import { chromium } from 'playwright-core'
import { readFile, mkdir } from 'node:fs/promises'
import path from 'node:path'
const [name, heading, size, layout, ...inputs] = process.argv.slice(2)
const [cols, ratio] = layout.split('x').map(Number)
const width = Number(size),
  rows = inputs.length / 2 / cols
if (!/^[-a-z0-9._]+$/i.test(name) || !Number.isInteger(rows))
  throw Error('Missing matching image & caption pairs')
const root = 'Niepotrzebne/m0'
await mkdir(root, { recursive: true })
const height = Math.ceil((width - 48 - (cols - 1) * 12) / cols / ratio)
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--disable-gpu'] })
try {
  const page = await browser.newPage({ viewport: { width, height: rows * (height + 60) + 105 } })
  const url = async (src) =>
    'data:' +
    (src.endsWith('svg')
      ? 'image/svg+xml'
      : src.endsWith('.woff2')
        ? 'font/woff2'
        : src.endsWith('.png')
          ? 'image/png'
          : 'image/jpeg') +
    ';base64,' +
    (await readFile(src)).toString('base64')
  const sources = []
  for (let i = 0; i < inputs.length; i += 2) sources.push([await url(inputs[i]), inputs[i + 1]])
  await page.setContent(
    `<meta charset=utf-8><style>@font-face{font-family:Archive;src:url(${await url('node_modules/@fontsource-variable/archivo/files/archivo-latin-standard-normal.woff2')})}body{background:#0b141a;margin:0;padding:0 24px;color:#e8f0f3;font-family:Archive,Helvetica,Arial,sans-serif}header{display:flex;align-items:center;height:87px;gap:12px;font-size:20px;letter-spacing:-.3px}header b{font-weight:860}header img{width:48px}h1{font-size:20px;font-weight:450;margin-left:auto}main{display:grid;grid-template-columns:repeat(${cols},1fr);gap:0 12px}figure{padding:0;margin:0}figure img{background:#101820;display:block;width:100%;height:${height}px;object-fit:cover}figcaption{font-size:16px;line-height:43px;height:60px;color:#cadbe3}figcaption span{color:#8ed8eb;letter-spacing:.07em;margin-right:13px;font:14px monospace}</style><header><img src="${await url('public/gi.svg')}"><div><b>GZOWO</b> INDUSTRIES</div><h1></h1></header><main></main>`,
  )
  await page.evaluate(
    async ({ heading, sources }) => {
      document.querySelector('h1').textContent = heading
      for (const [i, [url, label]] of sources.entries()) {
        const figure = document.createElement('figure'),
          image = new Image(),
          caption = document.createElement('figcaption'),
          index = document.createElement('span')
        image.src = url
        index.textContent = String.fromCharCode(i + 65)
        caption.append(index, document.createTextNode(label))
        figure.append(image, caption)
        document.querySelector('main').append(figure)
        await image.decode()
      }
      await document.fonts.ready
    },
    { heading, sources },
  )
  await page.screenshot({ path: path.join(root, name + '.jpg'), quality: 96 })
} finally {
  await browser.close()
}
