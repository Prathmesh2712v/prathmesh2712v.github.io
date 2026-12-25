import { useRef, useState } from 'react'
import { gsap, useGSAP } from '../../lib/gsap'
import { useReducedMotion } from '../../hooks/useMediaQuery'

const NAME = 'PRATHMESH'.split('')
const SEEN_KEY = 'ps-intro-seen'

/*
 * Opening sequence: a glowing dot swells into the letter P, the rest of
 * PRATHMESH tumbles in around it, and the curtain lifts onto the hero. Plays in full once per session.
 */
export function Loader({ onDone }: { onDone: () => void }) {
  const root = useRef<HTMLDivElement>(null)
  const [gone, setGone] = useState(false)
  const reduced = useReducedMotion()

  useGSAP(
    () => {
      const finish = () => {
        sessionStorage.setItem(SEEN_KEY, '1')
        setGone(true)
      }
      const short = reduced || sessionStorage.getItem(SEEN_KEY) === '1'
      if (short) {
        gsap.to(root.current, { autoAlpha: 0, duration: 0.5, delay: 0.15, onStart: onDone, onComplete: finish })
        return
      }

      const q = gsap.utils.selector(root)
      const rows = q('[data-rows]')[0] as HTMLElement
      const p = q('[data-p]')[0] as HTMLElement
      const nameRest = q('[data-name] [data-letter]:not([data-p])')
      const dot = q('[data-dot]')

      // centre the P on screen before the name forms around it
      const offset = () => {
        const r = p.getBoundingClientRect()
        const rr = rows.getBoundingClientRect()
        return rr.width / 2 - (r.left - rr.left + r.width / 2)
      }

      gsap.set(rows, { x: offset })
      gsap.set(p, { opacity: 0, scale: 0.15, transformOrigin: '50% 40%' })
      gsap.set(nameRest, {
        opacity: 0,
        x: () => gsap.utils.random(-420, 420),
        y: () => gsap.utils.random(-260, 260),
        z: () => gsap.utils.random(-600, 200),
        rotateX: () => gsap.utils.random(-180, 180),
        rotateY: () => gsap.utils.random(-180, 180),
        rotateZ: () => gsap.utils.random(-90, 90),
      })

      const tl = gsap.timeline({ onComplete: finish })
      tl.fromTo(dot, { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.5, ease: 'back.out(3)' })
        .to(q('[data-glow]'), { opacity: 1, scale: 1, duration: 0.8, ease: 'power2.out' }, '<')
        .to(dot, { scale: 1.5, duration: 0.18, yoyo: true, repeat: 1, ease: 'power1.inOut' })
        // dot swells into the P
        .to(dot, { scale: 7, opacity: 0, duration: 0.55, ease: 'power3.in' }, '+=0.1')
        .to(p, { opacity: 1, scale: 1, duration: 0.8, ease: 'expo.out' }, '-=0.25')
        // rest of the name tumbles in while the row slides to centre
        .to(rows, { x: 0, duration: 1.1, ease: 'expo.inOut' }, '+=0.15')
        .to(
          nameRest,
          { opacity: 1, x: 0, y: 0, z: 0, rotateX: 0, rotateY: 0, rotateZ: 0, duration: 1.15, ease: 'expo.out', stagger: 0.045 },
          '<0.15',
        )
        .to(q('[data-glow]'), { opacity: 0.35, duration: 0.6 }, '<')
        .add(onDone, '+=0.55')
        .to(root.current, { clipPath: 'inset(0 0 100% 0)', duration: 1.1, ease: 'expo.inOut' }, '<')

      const skip = () => tl.progress(1)
      root.current?.addEventListener('click', skip)
      window.addEventListener('keydown', skip, { once: true })
      return () => window.removeEventListener('keydown', skip)
    },
    { scope: root },
  )

  if (gone) return null

  const row = 'flex items-baseline whitespace-nowrap [transform-style:preserve-3d]'

  return (
    <div
      ref={root}
      className="fixed inset-0 z-[100] flex cursor-pointer items-center justify-center overflow-hidden bg-ink"
      style={{ clipPath: 'inset(0 0 0% 0)' }}
      role="status"
      aria-label="Loading portfolio"
    >
      <div
        data-glow
        className="pointer-events-none absolute left-1/2 top-1/2 h-[60vmin] w-[60vmin] -translate-x-1/2 -translate-y-1/2 scale-50 rounded-full opacity-0"
        style={{ background: 'radial-gradient(circle, rgba(255,255,255,0.16), rgba(255,255,255,0.03) 45%, transparent 70%)' }}
      />
      <div
        data-dot
        className="pointer-events-none absolute left-1/2 top-1/2 -ml-[0.6rem] -mt-[0.6rem] h-5 w-5 rounded-full bg-white opacity-0 shadow-[0_0_40px_12px_rgba(255,255,255,0.5)]"
      />
      <div className="relative" style={{ perspective: '900px' }}>
        <div data-rows className="relative text-[clamp(2.6rem,12.5vw,11.5rem)]">
          <div data-name className={row}>
            {NAME.map((ch, i) => (
              <span key={i} data-letter data-p={i === 0 ? '' : undefined} className="chrome-3d origin-bottom" data-text={ch}>
                <span className="chrome">{ch}</span>
              </span>
            ))}
          </div>
        </div>
      </div>
      <p className="mono-label absolute bottom-8 left-1/2 -translate-x-1/2 opacity-60">Click to skip</p>
    </div>
  )
}
