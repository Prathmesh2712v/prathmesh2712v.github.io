import { useEffect, useRef } from 'react'
import { gsap, useGSAP } from '../lib/gsap'
import { getTier } from '../lib/device'
import { createDust, TITLE_FROM, type Dust } from '../lib/dust'
import { useReducedMotion } from '../hooks/useMediaQuery'
import { Hero } from './Hero'
import { Intro } from './Intro'

/** Set to false for a plain hero that scrolls away normally. `?plain` in the address does the same, for comparing. */
const DUST_SCENE = true
const PLAIN = !DUST_SCENE || new URLSearchParams(location.search).has('plain')

/** How far the visitor scrolls through the transition, in screens. */
const LENGTH = 1.4
const TRAVEL = `calc(max(100svh, 320px) * ${LENGTH})` // 320px: the hero's min-height

/** Grains of dust, and the most pixels to draw them on. */
const BUDGET = { high: [26000, 3.4e6], low: [21000, 2.1e6], min: [12000, 1.9e6] } as const
const FRAME_MS = 12 // a device that needs longer than this for one frame gets less dust

/** Hero and Intro. On scroll the hero turns to dust, and the dust forms the Intro title. */
export function Opening({ ready }: { ready: boolean }) {
  const reduced = useReducedMotion()
  if (PLAIN || reduced) {
    return (
      <>
        <Hero ready={ready} />
        <Intro />
      </>
    )
  }
  return <DustScene ready={ready} />
}

/*
 * Both sections share one pinned box, so the dust, the hero and the title never
 * drift apart while the browser scrolls. When the transition is over the box is
 * released and the Intro scrolls on as usual.
 */
function DustScene({ ready }: { ready: boolean }) {
  const track = useRef<HTMLElement>(null)
  const scene = useRef<HTMLDivElement>(null)
  const canvas = useRef<HTMLCanvasElement>(null)
  const dust = useRef<Dust | null>(null)
  const state = useRef({ p: 0 })
  const share = useRef(1) // of the budget, for slow devices

  const build = () => {
    if (dust.current || !scene.current || !canvas.current) return
    const [grains, pixels] = BUDGET[getTier()]
    dust.current = createDust(scene.current, canvas.current, grains * share.current, pixels * Math.max(0.6, share.current))
  }

  /** Builds the dust while nobody scrolls and times it, so slow devices can start with less. */
  const prepare = () => {
    build()
    if (state.current.p > 0) return
    let ms = Infinity // the best of a few: other programs and unoptimised first runs only make it look slower
    for (const p of [0.25, 0.32, 0.39, 0.46, 0.53]) {
      const start = performance.now()
      dust.current?.draw(p)
      ms = Math.min(ms, performance.now() - start)
    }
    if (ms > FRAME_MS && share.current === 1) {
      share.current = Math.max(0.35, FRAME_MS / ms)
      dust.current = null
      build()
    }
  }

  const render = () => {
    const box = scene.current
    if (!box) return
    const { p } = state.current
    let phase = p < 0.001 ? 'hero' : p > 0.99 ? 'intro' : 'moving'
    if (phase === 'moving') {
      build()
      if (!dust.current) phase = 'hero' // the photo hasn't loaded yet: keep the page's own hero
    }
    if (box.dataset.phase !== phase) {
      // scrolled before the photo finished assembling: blend instead of cutting
      box.toggleAttribute('data-early', phase === 'moving' && !!box.querySelector('[data-assembly]'))
      box.dataset.phase = phase
    }
    if (phase === 'moving') dust.current?.draw(p)
  }

  /** Distance from the middle of the screen to the middle of the title. */
  const toTitle = () => {
    const title = scene.current?.querySelector<HTMLElement>('[data-intro-title] .chrome')
    if (!title) return 0
    const { left, width } = title.getBoundingClientRect()
    return left + width / 2 - document.documentElement.clientWidth / 2
  }

  useGSAP(
    () => {
      const tl = gsap.timeline({
        defaults: { ease: 'none' },
        onUpdate: render,
        scrollTrigger: {
          trigger: track.current,
          start: 'top top',
          end: () => `+=${(scene.current?.querySelector('[data-hero-layer]')?.clientHeight ?? window.innerHeight) * LENGTH}`,
          invalidateOnRefresh: true,
          scrub: 0.6, // evens out mouse-wheel steps
        },
      })
      // the first values are set right away: a tween whose turn hasn't come would leave its target visible
      const show = (target: string, from: gsap.TweenVars, to: gsap.TweenVars, at: number) => {
        gsap.set(target, from)
        tl.fromTo(target, from, to, at)
      }
      tl.to(state.current, { p: 1, duration: 1 }, 0)
        .fromTo('[data-hero-text]', { opacity: 1 }, { opacity: 0, duration: 0.12 }, 0.01)
        // the spotlight follows the dust over to the title
        .fromTo('[data-hero-light]', { x: 0 }, { x: toTitle, duration: 0.55, ease: 'power1.inOut' }, 0.15)
        .fromTo('[data-hero-light]', { opacity: 1 }, { opacity: 0, duration: 0.35 }, 0.6)
      show('[data-intro-card]', { opacity: 0, y: 80 }, { opacity: 1, y: 0, duration: 0.26, ease: 'power2.out' }, 0.56)
      show('[data-intro-p]', { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.12, stagger: 0.035 }, 0.62)
      show('[data-intro-label]', { opacity: 0 }, { opacity: 1, duration: 0.12 }, 0.7)
      show('[data-intro-floor]', { opacity: 0 }, { opacity: 1, duration: 0.18 }, 0.76)
      show('[data-intro-title]', { opacity: 0 }, { opacity: 1, duration: 0.06 }, TITLE_FROM)
    },
    { scope: track },
  )

  // The dust is made from the page's pixels, so a new size needs new dust. It is made
  // while the visitor looks at the hero, or the first scroll would stutter.
  useEffect(() => {
    const layer = scene.current?.querySelector('[data-hero-layer]')
    if (!layer || !ready) return
    let timers: number[] = []
    let wait = 3200 // the photo has assembled by then
    const refresh = () => {
      dust.current = null
      timers.forEach(clearTimeout)
      timers = [window.setTimeout(render, 60), window.setTimeout(prepare, wait)]
    }
    const ro = new ResizeObserver(() => {
      refresh()
      wait = 500
    })
    ro.observe(layer)
    return () => {
      ro.disconnect()
      timers.forEach(clearTimeout)
    }
  }, [ready])

  return (
    <section ref={track} id="home" className="relative bg-ink" aria-label="Introduction">
      <div ref={scene} data-phase="hero" className="dust-scene sticky top-0">
        <Hero ready={ready} scene />
        <Intro scene />
        <canvas ref={canvas} aria-hidden="true" className="pointer-events-none absolute inset-x-0 top-0 h-[100svh] min-h-[320px] w-full" />
      </div>
      <div aria-hidden="true" style={{ height: TRAVEL }} />
      {/* link target: where the Intro is fully there */}
      <div id="intro" className="absolute" style={{ top: TRAVEL }} />
    </section>
  )
}
