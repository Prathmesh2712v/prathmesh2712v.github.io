import { displayFont, wordLayout } from './displayText'

/*
 * Turns the hero (name and photo) into dust that peels off, flies across and
 * writes the next section's title from left to right.
 *
 * Every frame is a pure function of progress, so scrolling back plays it in
 * reverse. Pixels are written straight into an image buffer: the cost is small,
 * the same on every machine, and needs no graphics card.
 */

/** Progress at which the dust has formed the title and the real one can take over. */
export const TITLE_FROM = 0.85
const DUST_GONE = 0.96

const TITLE_TRACKING = -0.035 // same as .chrome-3d
const JOIN = 0.74 // share of the dust that forms the title; the rest blows away
// Launch windows: the name goes first, then the photo. Both start on the side the dust flies to.
const NAME = { from: 0.015, span: 0.22 }
const PHOTO = { from: 0.1, span: 0.33 }
const FLIGHT = { min: 0.35, span: 0.07 }
const PHOTO_SHARE = 0.56 // of all grains
const EMBERS = 0.04 // share of glowing sparks in the site's accent colours

const EMBER_COLORS = [[255, 59, 31], [255, 122, 47], [255, 179, 71]]
// --chrome-grad from index.css: position, grey level (with a slight blue tint)
const CHROME: [number, number][] = [[0, 255], [0.3, 243], [0.47, 187], [0.53, 255], [0.7, 218], [1, 146]]

const SIN = Float32Array.from({ length: 1024 }, (_, i) => Math.sin((i / 1024) * Math.PI * 2))
const sin = (a: number) => SIN[(a * 162.9746617) & 1023]
const cos = (a: number) => SIN[(a * 162.9746617 + 256) & 1023]
const clamp = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v)

/** Small seeded generator, so a rebuild after a resize looks the same. */
function random(seed: number) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

/** Smooth 2D value noise, 0 to 1. */
function noise(x: number, y: number) {
  const ix = Math.floor(x)
  const iy = Math.floor(y)
  const hash = (a: number, b: number) => {
    const n = Math.sin(a * 127.1 + b * 311.7) * 43758.5453
    return n - Math.floor(n)
  }
  const fx = x - ix
  const fy = y - iy
  const u = fx * fx * (3 - 2 * fx)
  const v = fy * fy * (3 - 2 * fy)
  const top = hash(ix, iy) * (1 - u) + hash(ix + 1, iy) * u
  const bottom = hash(ix, iy + 1) * (1 - u) + hash(ix + 1, iy + 1) * u
  return top * (1 - v) + bottom * v
}

function chromeAt(t: number) {
  let i = 1
  while (i < CHROME.length - 1 && t > CHROME[i][0]) i++
  const [a, from] = CHROME[i - 1]
  const [b, to] = CHROME[i]
  return from + (to - from) * clamp((t - a) / (b - a))
}

/** Puts one see-through pixel over another (both as ABGR numbers). */
function over(top: number, under: number) {
  const a = (top >>> 24) / 255
  const ub = ((under >>> 24) / 255) * (1 - a)
  const sum = a + ub
  if (sum === 0) return 0
  const mix = (shift: number) => (((top >> shift) & 255) * a + ((under >> shift) & 255) * ub) / sum
  return ((sum * 255) << 24) | (mix(16) << 16) | (mix(8) << 8) | mix(0)
}

function sketch(width: number, height: number) {
  const canvas = document.createElement('canvas')
  canvas.width = Math.max(1, width)
  canvas.height = Math.max(1, height)
  return canvas.getContext('2d', { willReadFrequently: true })!
}

export type Dust = { draw: (progress: number) => void }

/**
 * Reads the hero and the title from the page as they are laid out now.
 * `budget` is the number of grains, `maxPixels` caps the canvas size.
 */
export function createDust(scene: HTMLElement, canvas: HTMLCanvasElement, budget: number, maxPixels: number): Dust | null {
  const layer = scene.querySelector<HTMLElement>('[data-hero-layer]')
  const name = scene.querySelector<HTMLCanvasElement>('[data-hero-name]')
  const photo = scene.querySelector<HTMLImageElement>('[data-hero-photo]')
  const title = scene.querySelector<HTMLElement>('[data-intro-title] .chrome')
  const out = canvas.getContext('2d', { willReadFrequently: true })
  if (!layer || !name || !photo?.naturalWidth || !title || !out) return null

  const area = layer.getBoundingClientRect()
  const scale = Math.min(window.devicePixelRatio || 1, 2, Math.sqrt(maxPixels / (area.width * area.height)))
  const W = Math.round(area.width * scale)
  const H = Math.round(area.height * scale)
  const rand = random(7)

  // ---- the hero at rest, in two layers ----
  const back = sketch(W, H)
  back.imageSmoothingQuality = 'high'
  back.drawImage(name, name.offsetLeft * scale, name.offsetTop * scale, name.offsetWidth * scale, name.offsetHeight * scale)
  const front = sketch(W, H)
  front.imageSmoothingQuality = 'high'
  const ph = photo.offsetHeight
  const pw = parseFloat(getComputedStyle(photo).width)
  front.drawImage(photo, photo.offsetLeft * scale, photo.offsetTop * scale, pw * scale, ph * scale)
  // same soft lower end as the mask on the <img>
  const fade = front.createLinearGradient(0, photo.offsetTop * scale, 0, (photo.offsetTop + ph) * scale)
  fade.addColorStop(0.82, '#000')
  fade.addColorStop(0.97, 'transparent')
  front.globalCompositeOperation = 'destination-in'
  front.fillStyle = fade
  front.fillRect(0, 0, W, H)
  const backData = back.getImageData(0, 0, W, H).data
  const frontData = front.getImageData(0, 0, W, H).data
  const backPx = new Uint32Array(backData.buffer)
  const frontPx = new Uint32Array(frontData.buffer)

  // ---- cut them into square grains ----
  let photoInk = 0
  let nameInk = 0
  for (let i = 3; i < backData.length; i += 4) {
    if (frontData[i] > 8) photoInk++
    else if (backData[i] > 8) nameInk++
  }
  const cellFor = (ink: number, count: number) => Math.max(2, Math.round(Math.sqrt(ink / count) + 0.2))
  const photoCell = cellFor(photoInk, budget * PHOTO_SHARE)
  const nameCell = cellFor(nameInk, budget * (1 - PHOTO_SHARE))
  type Grain = { x: number; y: number; r: number; g: number; b: number; a: number; photo: boolean; t0: number }
  const grains: Grain[] = []

  const cut = (el: HTMLElement, width: number, isPhoto: boolean) => {
    const cell = isPhoto ? photoCell : nameCell
    const data = isPhoto ? frontData : backData
    const left = el.offsetLeft * scale
    const top = el.offsetTop * scale
    const height = el.offsetHeight * scale
    const { from, span } = isPhoto ? PHOTO : NAME
    const right = Math.min(W, Math.ceil(left + width) + cell)
    const bottom = Math.min(H, Math.ceil(top + height) + cell)
    for (let y = Math.max(0, Math.floor(top)); y + cell <= bottom; y += cell) {
      for (let x = Math.max(0, Math.floor(left)); x + cell <= right; x += cell) {
        let r = 0, g = 0, b = 0, a = 0
        let visible = isPhoto // letters fully behind the photo are never seen
        for (let yy = 0; yy < cell; yy++) {
          for (let i = ((y + yy) * W + x) * 4, end = i + cell * 4; i < end; i += 4) {
            const alpha = data[i + 3]
            r += data[i] * alpha
            g += data[i + 1] * alpha
            b += data[i + 2] * alpha
            a += alpha
            if (frontData[i + 3] < 250) visible = true
          }
        }
        if (!a || !visible) continue
        // a front that crosses from left to right, made uneven by patches and single grains
        const across = (x - left) / width
        const sweep = isPhoto ? across * 0.76 + (1 - (y - top) / height) * 0.24 : across
        const patches = noise((x / scale) * 0.016, (y / scale) * 0.016) * 0.6 + noise((x / scale) * 0.06 + 9, (y / scale) * 0.06) * 0.4
        const order = clamp(sweep * 0.8 + patches * 0.14 + rand() * 0.06)
        grains.push({ x, y, r: r / a, g: g / a, b: b / a, a: a / (cell * cell), photo: isPhoto, t0: from + span * order })
      }
    }
  }
  cut(name, name.offsetWidth * scale, false)
  cut(photo, pw * scale, true)
  grains.sort((a, b) => a.t0 - b.t0) // then "launched" is simply a prefix of the list
  const n = grains.length

  // ---- the title: where the dust has to land ----
  const box = title.getBoundingClientRect()
  const size = parseFloat(getComputedStyle(title).fontSize) * scale
  const word = wordLayout(title.textContent ?? '', TITLE_TRACKING)
  const tw = Math.ceil(word.width * size) + 4
  const th = Math.ceil(box.height * scale)
  const ts = sketch(tw, th)
  ts.font = displayFont(size)
  const ascent = ts.measureText('I').fontBoundingBoxAscent
  word.letters.forEach((l) => ts.fillText(l.ch, l.x * size, ascent))
  const titleData = ts.getImageData(0, 0, tw, th).data
  let titleInk = 0
  for (let i = 3; i < titleData.length; i += 4) if (titleData[i] > 120) titleInk++
  const step = Math.max(0.8, Math.sqrt(titleInk / (n * JOIN)))
  const spots: { x: number; y: number; shade: number; key: number }[] = []
  for (let y = step / 2; y < th; y += step) {
    for (let x = step / 2; x < tw; x += step) {
      const jx = x + (rand() - 0.5) * step * 0.5
      const jy = y + (rand() - 0.5) * step * 0.5
      if (titleData[((jy | 0) * tw + (jx | 0)) * 4 + 3] > 120) {
        spots.push({ x: jx, y: jy, shade: chromeAt(jy / th), key: jx + rand() * tw * 0.2 })
      }
    }
  }
  const ox = (box.left - area.left) * scale
  const oy = (box.top - area.top) * scale

  // ---- pair grains with spots: first to leave is first in the word, so the title gets written ----
  const order = Array.from({ length: n }, (_, i) => i).filter((i) => grains[i].a > 90) // faint edges only blow away
  for (let i = order.length - 1; i > 0; i--) {
    const j = (rand() * (i + 1)) | 0
    ;[order[i], order[j]] = [order[j], order[i]]
  }
  const joining = Math.min(spots.length, Math.round(order.length * 0.88))
  const joiners = order.slice(0, joining).map((i) => ({ i, key: grains[i].t0 + rand() * 0.07 }))
  joiners.sort((a, b) => a.key - b.key)
  for (let i = spots.length - 1; i > 0 && spots.length > joining; i--) {
    const j = (rand() * (i + 1)) | 0
    ;[spots[i], spots[j]] = [spots[j], spots[i]]
  }
  spots.length = joining
  spots.sort((a, b) => a.key - b.key)
  const landing = new Int32Array(n).fill(-1)
  joiners.forEach((j, k) => (landing[j.i] = k))

  // ---- flat arrays for the draw loop ----
  const f = () => new Float32Array(n)
  const T0 = f(), SPEED = f(), SX = f(), SY = f(), DX = f(), DY = f(), ARC = f(), FLOW = f(), AMP = f(), JX = f(), JY = f(), DOT = f(), ALPHA = f(), SOLID = f()
  const FROM = new Uint8Array(n * 3), AIR = new Uint8Array(n * 3), TO = new Uint8Array(n * 3)
  const OFFSET = new Uint32Array(n)
  const FLAGS = new Uint8Array(n) // 1: from the photo, 2: joins the title
  const unit = Math.min(W, H)
  grains.forEach((s, i) => {
    const spot = landing[i] >= 0 ? spots[landing[i]] : null
    const cell = s.photo ? photoCell : nameCell
    const cx = s.x / scale
    const cy = s.y / scale
    const near = rand() ** 4 // a few grains close to the camera: bigger, brighter, on wider paths
    T0[i] = s.t0
    SPEED[i] = 1 / (FLIGHT.min + FLIGHT.span * rand())
    SX[i] = s.x + cell / 2
    SY[i] = s.y + cell / 2
    if (spot) {
      DX[i] = ox + spot.x - SX[i]
      DY[i] = oy + spot.y - SY[i]
    } else {
      DX[i] = -W * (0.06 + 0.3 * rand())
      DY[i] = -H * (0.05 + 0.45 * rand())
    }
    // neighbours share most of their path, so the dust moves in sheets and strands
    ARC[i] = Math.hypot(DX[i], DY[i]) * (0.04 + 0.2 * noise(cx * 0.006 + 40, cy * 0.006) + 0.05 * rand())
    FLOW[i] = noise(cx * 0.0065 + 3, cy * 0.0065) * 12
    AMP[i] = unit * (0.025 + 0.085 * noise(cx * 0.012 + 20, cy * 0.012) + 0.015 * rand() + 0.12 * near)
    const a = rand() * Math.PI * 2
    const d = unit * rand() * (0.022 + 0.09 * near)
    JX[i] = Math.cos(a) * d
    JY[i] = Math.sin(a) * d
    DOT[i] = scale * (1.35 + 0.6 * rand() + 1.6 * near)
    ALPHA[i] = s.a > 90 ? 185 + 70 * rand() : s.a
    SOLID[i] = s.a
    OFFSET[i] = s.y * W + s.x
    FLAGS[i] = (s.photo ? 1 : 0) | (spot ? 2 : 0)

    // in the air dark cloth and metal catch the light, or they would vanish on black
    const lum = (0.299 * s.r + 0.587 * s.g + 0.114 * s.b) / 255
    const lit = Math.min(1.1, 0.62 + 0.3 * rand() + 0.35 * lum + 0.3 * near)
    const ember = rand() < EMBERS ? EMBER_COLORS[(rand() * 3) | 0] : null
    const keep = s.photo ? 0.45 : 0.2
    const air = (v: number, light: number) => Math.min(255, v * keep + light * lit * (1 - keep) + 14)
    FROM.set([s.r, s.g, s.b], i * 3)
    AIR.set(ember ?? [air(s.r, 214), air(s.g, 218), air(s.b, 230)], i * 3)
    if (ember && s.a > 90) ALPHA[i] = 255
    if (spot) TO.set([spot.shade, spot.shade, Math.min(255, spot.shade + 5)], i * 3)
  })
  const landed = step * 1.35 // size of a settled grain: just enough to close the gaps

  canvas.width = W
  canvas.height = H
  const image = out.createImageData(W, H)
  const px = new Uint32Array(image.data.buffer)

  const draw = (p: number) => {
    px.fill(0)
    let launched = 0
    for (let lo = 0, hi = n; lo < hi; launched = lo) {
      const mid = (lo + hi) >> 1
      if (T0[mid] < p) lo = mid + 1
      else hi = mid
    }

    // still in place: the original pixels, letters first, then the photo over them
    for (let i = launched; i < n; i++) {
      if (FLAGS[i] & 1) continue
      for (let yy = 0, o = OFFSET[i]; yy < nameCell; yy++, o += W) {
        for (let xx = 0; xx < nameCell; xx++) px[o + xx] = backPx[o + xx]
      }
    }
    for (let i = launched; i < n; i++) {
      if (!(FLAGS[i] & 1)) continue
      for (let yy = 0, o = OFFSET[i]; yy < photoCell; yy++, o += W) {
        for (let xx = 0; xx < photoCell; xx++) {
          const top = frontPx[o + xx]
          const under = px[o + xx]
          px[o + xx] = under === 0 || top >>> 24 > 250 ? top : over(top, under)
        }
      }
    }

    const settle = 1 - clamp((p - TITLE_FROM - 0.03) / (DUST_GONE - TITLE_FROM - 0.03))
    for (let i = 0; i < launched; i++) {
      const u = Math.min(1, (p - T0[i]) * SPEED[i])
      const joins = FLAGS[i] & 2
      if (u === 1 && !joins) continue
      const v = 1 - u
      const e = 1 - v * v * v * (1 + 3 * u) // lifts off quickly, settles softly
      const swell = sin(u * Math.PI) // 0 at both ends, so it leaves and lands exactly
      const flow = FLOW[i] + u * 2.6
      const x = SX[i] + DX[i] * e + (cos(flow) * AMP[i] + JX[i]) * swell
      const y = SY[i] + DY[i] * e + (sin(flow) * AMP[i] + JY[i]) * swell - ARC[i] * sin(e * Math.PI)

      const cell = FLAGS[i] & 1 ? photoCell : nameCell
      const shrink = Math.min(1, u * 7) // full grain to dot
      const take = Math.min(1, u * 3.5) // original colour to lit dust
      const land = joins ? clamp((u - 0.7) / 0.3) : 0 // lit dust to chrome
      const s = (cell + (DOT[i] - cell) * shrink) * (1 - land) + landed * land
      let alpha = SOLID[i] + (ALPHA[i] - SOLID[i]) * shrink
      alpha = joins ? (alpha + (255 - alpha) * land) * settle : alpha * Math.min(1, v * 2.2)
      const c = i * 3
      const r = (FROM[c] + (AIR[c] - FROM[c]) * take) * (1 - land) + TO[c] * land
      const g = (FROM[c + 1] + (AIR[c + 1] - FROM[c + 1]) * take) * (1 - land) + TO[c + 1] * land
      const b = (FROM[c + 2] + (AIR[c + 2] - FROM[c + 2]) * take) * (1 - land) + TO[c + 2] * land
      const color = ((b | 0) << 16) | ((g | 0) << 8) | (r | 0)
      const overPhoto = FLAGS[i] & 1

      // square dot with soft edges, so it glides instead of hopping between pixels
      const left = x - s / 2
      const top = y - s / 2
      const ix = Math.floor(left)
      const iy = Math.floor(top)
      const fx = left - ix
      const fy = top - iy
      const ex = fx + s
      const ey = fy + s
      if (ix < 0 || iy < 0 || ix + ex >= W - 1 || iy + ey >= H - 1) continue
      for (let yy = 0; yy < ey; yy++) {
        const wy = Math.min(1, ey - yy) - (yy === 0 ? fy : 0)
        for (let xx = 0, o = (iy + yy) * W + ix; xx < ex; xx++, o++) {
          const a = (alpha * wy * (Math.min(1, ex - xx) - (xx === 0 ? fx : 0))) | 0
          const under = px[o]
          const ua = under >>> 24
          if (ua < 250) {
            if (a > ua) px[o] = (a << 24) | color
          } else if (overPhoto && a > 8) {
            // photo dust passes in front of what is left of the photo; the name's stays behind
            const k = a / 255
            const ur = under & 255
            const ug = (under >> 8) & 255
            const ub = (under >> 16) & 255
            px[o] = (255 << 24) | ((ub + (b - ub) * k) << 16) | ((ug + (g - ug) * k) << 8) | (ur + (r - ur) * k)
          }
        }
      }
    }
    out.putImageData(image, 0, 0)
  }

  return { draw }
}
