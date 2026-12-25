import { useEffect, useRef, useState, type KeyboardEvent } from 'react'
import { Breakout, type GameState } from '../lib/breakout'
import { RevealText } from '../components/ui/RevealText'
import { SectionLabel } from '../components/ui/SectionLabel'
import { useInView } from '../hooks/useInView'
import { useReducedMotion } from '../hooks/useMediaQuery'

export function Arcade() {
  const canvas = useRef<HTMLCanvasElement>(null)
  const frame = useRef<HTMLDivElement>(null)
  const game = useRef<Breakout | null>(null)
  const reduced = useReducedMotion()
  const inView = useInView(frame, '0px')
  const seen = useRef(false)
  const [state, setState] = useState<GameState>({ lives: 3, mode: reduced ? 'player' : 'auto', waiting: false, message: null })

  useEffect(() => {
    const el = canvas.current
    if (!el) return
    const g = new Breakout(el, { reduced, onState: setState })
    game.current = g
    g.resize()
    const ro = new ResizeObserver(() => g.resize())
    ro.observe(el)
    return () => {
      ro.disconnect()
      g.destroy()
      game.current = null
    }
  }, [reduced])

  // run only while visible; replay the build-in the first time it appears
  useEffect(() => {
    const g = game.current
    if (!g) return
    if (inView) {
      if (!seen.current) {
        seen.current = true
        g.replayIntro()
      }
      g.start()
    } else g.stop()
  }, [inView, reduced])

  const toCanvasX = (clientX: number) => clientX - (canvas.current?.getBoundingClientRect().left ?? 0)

  const onKeyDown = (e: KeyboardEvent) => {
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      e.preventDefault()
      game.current?.key(e.key === 'ArrowLeft' ? -1 : 1)
    } else if (e.key === ' ' || e.key === 'Enter') {
      e.preventDefault()
      game.current?.launch()
    }
  }
  const onKeyUp = (e: KeyboardEvent) => {
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') game.current?.key(0)
  }

  return (
    <section id="arcade" className="section-top section-end relative overflow-hidden bg-ink">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_60%_50%_at_50%_55%,rgba(255,59,31,0.07),transparent_70%)]" />
      <div className="relative mx-auto max-w-[1200px] px-5 md:px-10">
        <div className="text-center">
          <SectionLabel index="04" className="justify-center">
            Interactive arcade
          </SectionLabel>
          <RevealText
            as="h2"
            text="Break it if you can"
            split="words"
            className="mt-5 block font-display text-[clamp(2.2rem,5.5vw,4.8rem)] uppercase leading-none"
            chrome
          />
          <p className="mx-auto mt-4 max-w-md text-sm text-mute">
            Production systems, not demos. Move your mouse or drag to take the paddle, or focus the game and use the arrow keys.
          </p>
        </div>

        <div ref={frame} className="mt-8 overflow-hidden rounded-2xl border border-white/[0.08] bg-ink-2/80 md:mt-10">
          <div className="flex items-center justify-between border-b border-white/[0.06] px-4 py-3 md:px-6">
            <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-soft">
              <span className="border-b border-ember pb-1">Destructible 5×7 bitmap matrix</span>
            </p>
            <div className="flex items-center gap-4 font-mono text-[10px] uppercase tracking-[0.18em] text-mute">
              <span className={state.mode === 'player' ? 'text-flame' : ''}>{state.mode === 'player' ? 'You' : 'Autopilot'}</span>
              <span className="flex items-center gap-1.5" aria-label={`${state.lives} balls left`}>
                Balls
                {[0, 1, 2].map((i) => (
                  <span key={i} className={`h-1.5 w-1.5 rounded-full ${i < state.lives ? 'bg-ember' : 'bg-white/15'}`} />
                ))}
              </span>
            </div>
          </div>
          <div className="relative">
            <h3 className="sr-only">AI that ships</h3>
            <canvas
              ref={canvas}
              tabIndex={0}
              role="img"
              aria-label="Breakout game. The bricks spell AI THAT SHIPS. Arrow keys move the paddle, Space launches the ball."
              className="block h-[340px] w-full cursor-none touch-pan-y outline-none focus-visible:ring-1 focus-visible:ring-flame/60 sm:h-[420px] md:h-[500px]"
              onPointerMove={(e) => game.current?.pointer(toCanvasX(e.clientX))}
              onPointerDown={(e) => {
                game.current?.pointer(toCanvasX(e.clientX))
                game.current?.launch()
              }}
              onKeyDown={onKeyDown}
              onKeyUp={onKeyUp}
            />
            {state.waiting && (
              <p className="pointer-events-none absolute inset-x-0 bottom-14 text-center font-mono text-[11px] uppercase tracking-[0.2em] text-soft">
                Click, tap or press Space to launch
              </p>
            )}
          </div>
        </div>
      </div>
    </section>
  )
}
