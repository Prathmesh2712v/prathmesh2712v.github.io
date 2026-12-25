/*
 * "AI THAT SHIPS" breakout. The headline is drawn in a 5x7 bitmap font and
 * every lit pixel is a brick. An autopilot plays until the visitor takes the
 * paddle (pointer, touch or arrow keys) and comes back after a few idle seconds.
 */

import { getTier } from './device'

const FONT: Record<string, string[]> = {
  A: ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
  I: ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '#####'],
  T: ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'],
  H: ['#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
  S: ['.####', '#....', '#....', '.###.', '....#', '....#', '####.'],
  P: ['####.', '#...#', '#...#', '####.', '#....', '#....', '#....'],
  ' ': ['.....', '.....', '.....', '.....', '.....', '.....', '.....'],
}

const EMBER = '#ff3b1f'
const FLAME = '#ff7a2f'
const IDLE_MS = 5000

type Brick = { x: number; y: number; s: number; alive: boolean; born: number }
type Debris = { x: number; y: number; vx: number; vy: number; life: number; color: string; s: number }

export type GameState = { lives: number; mode: 'auto' | 'player'; waiting: boolean; message: string | null }

type Options = { reduced: boolean; onState: (s: GameState) => void }

export class Breakout {
  private ctx: CanvasRenderingContext2D
  private w = 0
  private h = 0
  private dpr = 1
  private bricks: Brick[] = []
  private debris: Debris[] = []
  private trail: { x: number; y: number }[] = []
  private ball = { x: 0, y: 0, vx: 0, vy: 0, r: 6, speed: 500, stuck: true }
  private paddle = { x: 0, w: 120, h: 10, y: 0, target: 0, keyDir: 0 }
  private lives = 3
  private mode: 'auto' | 'player' = 'auto'
  private lastInput = 0
  private message: string | null = null
  private messageUntil = 0
  private relaunchAt = 0
  private raf = 0
  private last = 0
  private running = false
  private time = 0
  private lastEmitted = ''

  constructor(private canvas: HTMLCanvasElement, private opts: Options) {
    this.ctx = canvas.getContext('2d')!
    if (opts.reduced) this.mode = 'player'
  }

  resize() {
    const r = this.canvas.getBoundingClientRect()
    this.dpr = Math.min(window.devicePixelRatio || 1, getTier() === 'high' ? 1.5 : 1)
    this.w = r.width
    this.h = r.height
    this.canvas.width = Math.round(r.width * this.dpr)
    this.canvas.height = Math.round(r.height * this.dpr)
    this.ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0)
    this.paddle.w = Math.max(72, Math.min(150, this.w * 0.14))
    this.paddle.h = Math.max(8, this.h * 0.018)
    this.paddle.y = this.h - this.paddle.h - 18
    this.paddle.x = this.paddle.target = this.w / 2
    this.buildBricks(true)
    this.resetBall()
    if (!this.running) this.draw()
  }

  private buildBricks(instant = false) {
    const lines = this.w < 640 ? ['AI', 'THAT', 'SHIPS'] : ['AI THAT', 'SHIPS']
    const cols = Math.max(...lines.map((l) => l.length * 6 - 1))
    const rows = lines.length * 7 + (lines.length - 1) * 2
    const s = Math.floor(Math.min((this.w * 0.84) / cols, (this.h * 0.56) / rows))
    const top = Math.max(16, this.h * 0.1)
    const bricks: Brick[] = []
    lines.forEach((line, li) => {
      const lineCols = line.length * 6 - 1
      const left = (this.w - lineCols * s) / 2
      const y0 = top + li * 9 * s
      line.split('').forEach((ch, ci) => {
        const glyph = FONT[ch] ?? FONT[' ']
        glyph.forEach((row, ry) =>
          row.split('').forEach((px, rx) => {
            if (px !== '#') return
            const x = left + (ci * 6 + rx) * s
            bricks.push({ x, y: y0 + ry * s, s, alive: true, born: instant || this.opts.reduced ? -1 : this.time + (x / this.w) * 0.9 + ry * 0.03 })
          }),
        )
      })
    })
    this.bricks = bricks
    this.ball.r = Math.max(4.5, s * 0.3)
    this.ball.speed = Math.max(320, Math.min(720, this.h * 1.15))
  }

  /** Re-run the brick build-in animation (when the section scrolls into view). */
  replayIntro() {
    if (this.opts.reduced) return
    this.bricks.forEach((b) => (b.born = this.time + (b.x / this.w) * 0.9 + ((b.y / this.h) % 1) * 0.3))
  }

  private resetBall() {
    this.ball.stuck = true
    this.ball.x = this.paddle.x
    this.ball.y = this.paddle.y - this.ball.r - 1
    this.trail = []
    if (this.mode === 'auto') this.relaunchAt = this.time + 0.9
  }

  launch() {
    if (!this.ball.stuck) return
    const a = (Math.random() * 0.5 - 0.25) * Math.PI * 0.5
    this.ball.vx = Math.sin(a) * this.ball.speed
    this.ball.vy = -Math.cos(a) * this.ball.speed
    this.ball.stuck = false
  }

  // ---- input ----
  pointer(x: number) {
    this.paddle.target = x
    this.takeControl()
  }
  key(dir: number) {
    this.paddle.keyDir = dir
    if (dir !== 0) this.takeControl()
  }
  private takeControl() {
    this.lastInput = performance.now()
    if (this.mode !== 'player') {
      this.mode = 'player'
      this.emit()
    }
  }

  start() {
    if (this.running) return
    this.running = true
    this.last = performance.now()
    const loop = (now: number) => {
      if (!this.running) return
      const dt = Math.min(0.033, (now - this.last) / 1000)
      this.last = now
      this.update(dt, now)
      this.draw()
      this.raf = requestAnimationFrame(loop)
    }
    this.raf = requestAnimationFrame(loop)
  }
  stop() {
    this.running = false
    cancelAnimationFrame(this.raf)
  }
  destroy() {
    this.stop()
  }

  private update(dt: number, now: number) {
    this.time += dt
    const p = this.paddle
    const b = this.ball

    if (this.mode === 'player' && !this.opts.reduced && now - this.lastInput > IDLE_MS) {
      this.mode = 'auto'
      if (b.stuck) this.relaunchAt = this.time + 0.6
    }

    // paddle
    if (this.mode === 'auto') {
      // aim slightly off-centre so the ball sweeps across the letters
      const aim = b.vy > 0 || b.stuck ? b.x + Math.sin(this.time * 0.7) * p.w * 0.3 : this.w / 2 + (b.x - this.w / 2) * 0.4
      const maxSpeed = this.w * 1.4
      const d = aim - p.x
      p.x += Math.sign(d) * Math.min(Math.abs(d), maxSpeed * dt)
    } else {
      if (p.keyDir !== 0) p.target += p.keyDir * this.w * 1.3 * dt
      p.x += (p.target - p.x) * Math.min(1, dt * 18)
    }
    p.x = Math.max(p.w / 2, Math.min(this.w - p.w / 2, p.x))
    p.target = Math.max(p.w / 2, Math.min(this.w - p.w / 2, p.target))

    if (b.stuck) {
      b.x = p.x
      b.y = p.y - b.r - 1
      if (this.mode === 'auto' && this.time > this.relaunchAt && !this.message) this.launch()
    } else {
      const dist = Math.hypot(b.vx, b.vy) * dt
      const steps = Math.max(1, Math.ceil(dist / (b.r * 0.7)))
      for (let i = 0; i < steps; i++) if (this.step(dt / steps)) break
      this.trail.push({ x: b.x, y: b.y })
      if (this.trail.length > 10) this.trail.shift()
    }

    // debris
    for (const d of this.debris) {
      d.vy += 900 * dt
      d.x += d.vx * dt
      d.y += d.vy * dt
      d.life -= dt
    }
    this.debris = this.debris.filter((d) => d.life > 0)

    if (this.message && this.time > this.messageUntil) {
      this.message = null
      this.emit()
    }
    this.emit()
  }

  /** Advances the ball one substep. Returns true if the ball was lost. */
  private step(dt: number): boolean {
    const b = this.ball
    const p = this.paddle
    const px = b.x
    const py = b.y
    b.x += b.vx * dt
    b.y += b.vy * dt

    if (b.x < b.r) (b.x = b.r), (b.vx = Math.abs(b.vx))
    if (b.x > this.w - b.r) (b.x = this.w - b.r), (b.vx = -Math.abs(b.vx))
    if (b.y < b.r) (b.y = b.r), (b.vy = Math.abs(b.vy))

    // paddle
    if (b.vy > 0 && b.y + b.r >= p.y && b.y + b.r <= p.y + p.h + b.r && b.x >= p.x - p.w / 2 - b.r && b.x <= p.x + p.w / 2 + b.r) {
      const off = Math.max(-1, Math.min(1, (b.x - p.x) / (p.w / 2)))
      const a = off * (Math.PI / 3)
      b.vx = Math.sin(a) * b.speed
      b.vy = -Math.cos(a) * b.speed
      b.y = p.y - b.r
    }

    // bricks
    for (const k of this.bricks) {
      if (!k.alive) continue
      if (b.x + b.r < k.x || b.x - b.r > k.x + k.s || b.y + b.r < k.y || b.y - b.r > k.y + k.s) continue
      k.alive = false
      this.burst(k)
      const wasOutsideX = px + b.r <= k.x || px - b.r >= k.x + k.s
      const wasOutsideY = py + b.r <= k.y || py - b.r >= k.y + k.s
      if (wasOutsideX && !wasOutsideY) b.vx = -b.vx
      else b.vy = -b.vy
      b.x = px
      b.y = py
      if (!this.bricks.some((x) => x.alive)) this.win()
      break
    }

    if (b.y - b.r > this.h) {
      this.lose()
      return true
    }
    return false
  }

  private burst(k: Brick) {
    const n = 7
    for (let i = 0; i < n; i++) {
      this.debris.push({
        x: k.x + k.s / 2,
        y: k.y + k.s / 2,
        vx: (Math.random() - 0.5) * 380,
        vy: (Math.random() - 0.9) * 320,
        life: 0.5 + Math.random() * 0.5,
        color: Math.random() > 0.55 ? EMBER : Math.random() > 0.5 ? FLAME : '#ffffff',
        s: Math.max(1.5, k.s * (0.15 + Math.random() * 0.25)),
      })
    }
  }

  private lose() {
    this.lives -= 1
    if (this.lives <= 0) {
      this.lives = 3
      this.say('REBOOTING…', 1.4)
      this.buildBricks()
    }
    this.resetBall()
    if (this.message) this.relaunchAt = this.messageUntil + 0.3
  }

  private win() {
    this.say('SHIPPED.', 1.8)
    this.lives = 3
    this.buildBricks()
    this.resetBall()
    this.relaunchAt = this.messageUntil + 0.3
  }

  private say(text: string, seconds: number) {
    this.message = text
    this.messageUntil = this.time + seconds
  }

  private emit() {
    const s: GameState = { lives: this.lives, mode: this.mode, waiting: this.ball.stuck && this.mode === 'player', message: this.message }
    const key = `${s.lives}${s.mode}${s.waiting}${s.message}`
    if (key !== this.lastEmitted) {
      this.lastEmitted = key
      this.opts.onState(s)
    }
  }

  private draw() {
    const c = this.ctx
    c.clearRect(0, 0, this.w, this.h)

    // bricks
    for (const k of this.bricks) {
      if (!k.alive) continue
      let scale = 1
      if (k.born > 0) {
        const t = Math.max(0, Math.min(1, (this.time - k.born) / 0.5))
        if (t <= 0) continue
        scale = 1 - Math.pow(1 - t, 3)
      }
      const g = k.s * 0.8 * scale
      const off = (k.s - g) / 2
      c.fillStyle = scale < 1 ? FLAME : '#f4f4f5'
      c.beginPath()
      c.roundRect(k.x + off, k.y + off, g, g, Math.max(1, g * 0.18))
      c.fill()
    }

    // debris
    for (const d of this.debris) {
      c.globalAlpha = Math.max(0, Math.min(1, d.life * 1.6))
      c.fillStyle = d.color
      c.fillRect(d.x, d.y, d.s, d.s)
    }
    c.globalAlpha = 1

    // trail + ball
    const b = this.ball
    this.trail.forEach((t, i) => {
      c.globalAlpha = (i / this.trail.length) * 0.35
      c.fillStyle = EMBER
      c.beginPath()
      c.arc(t.x, t.y, b.r * (i / this.trail.length), 0, Math.PI * 2)
      c.fill()
    })
    c.globalAlpha = 1
    // soft halo: a second translucent disc is far cheaper than shadowBlur
    c.fillStyle = 'rgba(255,59,31,0.22)'
    c.beginPath()
    c.arc(b.x, b.y, b.r * 2.1, 0, Math.PI * 2)
    c.fill()
    c.fillStyle = EMBER
    c.beginPath()
    c.arc(b.x, b.y, b.r, 0, Math.PI * 2)
    c.fill()

    // paddle
    const p = this.paddle
    const grad = c.createLinearGradient(p.x - p.w / 2, 0, p.x + p.w / 2, 0)
    grad.addColorStop(0, EMBER)
    grad.addColorStop(1, FLAME)
    c.fillStyle = grad
    c.beginPath()
    c.roundRect(p.x - p.w / 2, p.y, p.w, p.h, p.h / 2)
    c.fill()

    if (this.message) {
      c.fillStyle = '#ffffff'
      c.font = `700 ${Math.max(14, this.w * 0.025)}px "JetBrains Mono Variable", monospace`
      c.textAlign = 'center'
      c.fillText(this.message, this.w / 2, this.h * 0.8)
    }
  }
}
