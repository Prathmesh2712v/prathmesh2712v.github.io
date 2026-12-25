/*
 * Renders the dummy project pictures into public/media/projects/*.webp.
 *   PLAYWRIGHT=<dir with playwright-core> CHROME=<chrome binary> node tools/mockups/render.mjs [scene...]
 * Needs ffmpeg on the PATH.
 */
import http from 'node:http'
import fs from 'node:fs'
import path from 'node:path'
import { execFileSync } from 'node:child_process'
import { createRequire } from 'node:module'
const { chromium } = createRequire(path.join(process.env.PLAYWRIGHT || process.cwd(), 'x.js'))('playwright-core')
const root = path.resolve(import.meta.dirname, '../..')
const out = path.join(import.meta.dirname, 'out')
const dest = path.join(root, 'public/media/projects')
fs.mkdirSync(out, { recursive: true }); fs.mkdirSync(dest, { recursive: true })
const types = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.json': 'application/json', '.woff2': 'font/woff2' }
const server = http.createServer((q, r) => {
  const f = path.join(root, decodeURIComponent(new URL(q.url, 'http://x').pathname))
  if (!f.startsWith(root + path.sep) || !fs.existsSync(f)) return r.writeHead(404).end()
  r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r)
}).listen(0, '127.0.0.1')
await new Promise((r) => server.once('listening', r))
const base = `http://127.0.0.1:${server.address().port}/tools/mockups/`
const browser = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] })
const only = process.argv.slice(2)
const want = (n) => !only.length || only.includes(n)
async function shot(url, w, h, name, scale = 1) {
  const p = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: scale })
  p.on('pageerror', (e) => console.log(name, 'ERROR', e.message)); p.on('console', (m) => m.type() === 'error' && console.log(name, m.text()))
  await p.goto(base + url)
  if (url.startsWith('scenes')) { await p.waitForFunction('window.done', null, { timeout: 90000 }); const b = await p.evaluate('window.boxes'); if (b) fs.writeFileSync(path.join(out, name + '.json'), JSON.stringify(b)) }
  else await p.evaluate('window.ready')
  await p.screenshot({ path: path.join(out, name + '.png') }); await p.close()
}
// two at a time: software rendering uses every core
async function pool(jobs) { const q = [...jobs]; await Promise.all([0, 1].map(async () => { while (q.length) await q.shift()() })) }
await pool([...Array(6).keys()].map((i) => 'cam' + i).filter(want).map((n) => () => shot(`scenes.html?scene=${n}`, 640, 400, n)).concat(
  [['field', 990, 800], ['cafe', 980, 800]].filter(([n]) => want(n)).map(([n, w, h]) => () => shot(`scenes.html?scene=${n}`, w, h, n))))
await pool(['erp', 'panel', 'llm', 'vision', 'robot', 'pos', 'table', 'kiosk', 'mirror'].map((n) => () => { const p = n === 'kiosk' || n === 'mirror'; return shot(`screens.html?s=${n}`, p ? 800 : 1280, p ? 1280 : 800, n, 1.5) }))
const finals = ['erp', 'panel', 'llm', 'vision', 'table', 'pos', 'kiosk', 'mirror', 'trunna'].filter(want)
await pool(finals.map((n) => () => shot(`scenes.html?scene=${n}`, 1600, 1040, 'final-' + n)))
await browser.close(); server.close()
// light film grain + vignette, two sizes
for (const n of [...finals, ...(want('robot') ? ['robot'] : [])]) {
  const src = path.join(out, (n === 'robot' ? '' : 'final-') + n + '.png')
  const fx = n === 'robot' ? 'crop=ih*20/13:ih:0:0' : 'vignette=PI/5.5,noise=alls=4:allf=t'
  for (const w of [1280, 640]) execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', src, '-vf', `${fx},scale=${w}:-2:flags=lanczos`, '-quality', '80', path.join(dest, `${n}-${w}.webp`)])
}
