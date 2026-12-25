import { useEffect, useRef, useState } from 'react'
import type { HeroLayout } from '../../lib/heroLayout'

type Props = {
  src: string
  /** The photo in other sizes, for sharper screens. */
  srcSet: string
  alt: string
  natW: number
  natH: number
  /** Photo position in hero pixels. */
  box: HeroLayout['photo']
  /** Start assembling. */
  play: boolean
  /** Particle budget; 0 skips straight to the photo. */
  particles: number
}

const DURATION = 2300
const REVEAL_AT = 0.6
const SHADES = 6

/**
 * Particles fly in and form the portrait, then the photo fades in and the
 * canvas is removed, so an idle hero costs nothing. Plain 2D canvas: this
 * needs no three.js and runs fine without a GPU.
 */
export function ParticlePortrait({ src, srcSet, alt, natW, natH, box, play, particles }: Props) {
  const canvas = useRef<HTMLCanvasElement>(null)
  const img = useRef<HTMLImageElement>(null)
  const [loaded, setLoaded] = useState(false)
  const [revealed, setRevealed] = useState(false)
  const [done, setDone] = useState(false)
  const boxRef = useRef(box)
  boxRef.current = box

  useEffect(() => {
    if (img.current?.complete) setLoaded(true)
  }, [])

  useEffect(() => {
    if (!play || !loaded || done) return
    const el = canvas.current
    const ctx = el?.getContext('2d')
    if (!el || !ctx || !img.current || particles === 0) {
      setRevealed(true)
      setDone(true)
      return
    }
    const W = (el.width = el.clientWidth)
    const H = (el.height = el.clientHeight)
    const { left, top, height } = boxRef.current
    const scale = height / natH

    // sample the photo once
    const off = document.createElement('canvas')
    off.width = natW
    off.height = natH
    const octx = off.getContext('2d', { willReadFrequently: true })!
    octx.drawImage(img.current, 0, 0, natW, natH)
    const px = octx.getImageData(0, 0, natW, natH).data
    const step = Math.max(2, Math.sqrt((natW * natH * 0.45) / particles))
    const buckets: number[][] = Array.from({ length: SHADES }, () => [])
    for (let y = 0; y < natH; y += step) {
      for (let x = 0; x < natW; x += step) {
        const jx = Math.min(natW - 1, Math.floor(x + Math.random() * step))
        const jy = Math.min(natH - 1, Math.floor(y + Math.random() * step))
        const i = (jy * natW + jx) * 4
        if (px[i + 3] < 90) continue
        const lum = (0.299 * px[i] + 0.587 * px[i + 1] + 0.114 * px[i + 2]) / 255
        const a = Math.random() * Math.PI * 2
        const r = (0.35 + Math.random() * 0.75) * Math.max(W, H) * 0.6
        // target x/y, start x/y, delay
        buckets[Math.min(SHADES - 1, Math.floor(lum * SHADES))].push(
          left + jx * scale, top + jy * scale, W / 2 + Math.cos(a) * r, H / 2 + Math.sin(a) * r, (1 - lum) * 0.2 + Math.random() * 0.25,
        )
      }
    }

    let raf = 0
    let start = 0
    const size = Math.max(1.4, step * scale * 0.55)
    const frame = (now: number) => {
      start ||= now
      const t = Math.min(1, (now - start) / DURATION)
      ctx.clearRect(0, 0, W, H)
      const fade = t < 0.75 ? 1 : 1 - (t - 0.75) / 0.25
      buckets.forEach((b, s) => {
        // one fillStyle per shade keeps state changes to a handful per frame
        ctx.globalAlpha = (0.3 + (s / (SHADES - 1)) * 0.7) * fade
        ctx.fillStyle = '#fff'
        for (let i = 0; i < b.length; i += 5) {
          const p = Math.min(1, Math.max(0, (t * 1.35 - b[i + 4]) / 0.55))
          if (p === 0) continue
          const inv = (1 - p) * (1 - p) * (1 - p)
          ctx.fillRect(b[i] + (b[i + 2] - b[i]) * inv, b[i + 1] + (b[i + 3] - b[i + 1]) * inv, size, size)
        }
      })
      if (t >= REVEAL_AT) setRevealed(true)
      if (t < 1) raf = requestAnimationFrame(frame)
      else setDone(true)
    }
    raf = requestAnimationFrame(frame)
    return () => cancelAnimationFrame(raf)
  }, [play, loaded, done, particles, natW, natH])

  return (
    <>
      <img
        ref={img}
        data-hero-photo
        // until the hero is measured: about what it will be, so the right file is fetched at once
        sizes={box.width ? `${Math.round(box.width)}px` : '(min-width: 600px) 433px, 92vw'}
        srcSet={srcSet}
        src={src}
        alt={alt}
        width={natW}
        height={natH}
        decoding="async"
        fetchPriority="high"
        onLoad={() => setLoaded(true)}
        className={`absolute max-w-none [mask-image:linear-gradient(#000_82%,transparent_97%)] transition-opacity duration-1000 ${revealed ? 'opacity-100' : 'opacity-0'}`}
        style={box}
      />
      {!done && <canvas ref={canvas} data-assembly aria-hidden="true" className="pointer-events-none absolute inset-0 h-full w-full" />}
    </>
  )
}
