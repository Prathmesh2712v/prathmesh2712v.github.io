import { useLayoutEffect, useRef } from 'react'
import { displayFont, type WordLayout } from '../../lib/displayText'
import { CAP, type HeroLayout } from '../../lib/heroLayout'

const SMALL = 90 // px; below this (phones) the metal is a little lighter, or the name sinks into the black

type Props = { word: WordLayout; stageWidth: number } & HeroLayout['name']

/**
 * First name in satin titanium, behind the portrait. Painted once on a canvas
 * so the scroll effect can take over from exactly these pixels.
 */
export function BackName({ word, stageWidth, size, capTop, baseline }: Props) {
  const ref = useRef<HTMLCanvasElement>(null)
  const dpr = Math.min(3, window.devicePixelRatio || 1)
  // on whole screen pixels, or the browser would blur the letters while fitting them in
  const snap = (v: number) => Math.round(v * dpr) / dpr
  const pad = Math.ceil(size * 0.04)
  const width = snap(Math.ceil(word.width * size) + pad * 2)
  const height = snap(Math.ceil(size * CAP) + pad * 2)
  const left = snap((stageWidth - width) / 2)
  const top = snap(capTop - pad)

  useLayoutEffect(() => {
    const canvas = ref.current
    const ctx = canvas?.getContext('2d')
    if (!canvas || !ctx) return
    canvas.width = Math.round(width * dpr)
    canvas.height = Math.round(height * dpr)
    ctx.scale(dpr, dpr)
    ctx.font = displayFont(size)
    const y = pad + size * CAP
    const metal = (stops: [number, string][]) => {
      const g = ctx.createLinearGradient(0, pad, 0, y)
      stops.forEach(([o, c]) => g.addColorStop(o, c))
      return g
    }
    // edge first, then the face over it: hides the font's overlapping contours
    ctx.lineJoin = 'round'
    ctx.lineWidth = Math.max((dpr > 1 ? 2 : 1.5) / dpr, size * 0.009) // a hairline at any size
    ctx.strokeStyle = metal([[0, '#d6d6de'], [0.35, '#74747f'], [1, '#2b2b31']])
    word.letters.forEach((l) => ctx.strokeText(l.ch, pad + l.x * size, y))
    ctx.fillStyle = metal(
      size < SMALL
        ? [[0, '#94949f'], [0.4, '#5f5f69'], [0.75, '#34343b'], [1, '#18181c']]
        : [[0, '#7d7d88'], [0.4, '#4a4a53'], [0.75, '#26262b'], [1, '#111114']],
    )
    word.letters.forEach((l) => ctx.fillText(l.ch, pad + l.x * size, y))
  }, [word, size, width, height, pad, baseline, dpr])

  return <canvas ref={ref} data-hero-name aria-hidden="true" className="absolute max-w-none" style={{ left, top, width, height }} />
}
