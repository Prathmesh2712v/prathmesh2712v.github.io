import Lenis from 'lenis'
import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { gsap, ScrollTrigger } from './gsap'
import { useTier } from './device'
import { useIsTouch, useReducedMotion } from '../hooks/useMediaQuery'

const LenisContext = createContext<Lenis | null>(null)

export function SmoothScroll({ children }: { children: ReactNode }) {
  const reduced = useReducedMotion()
  const touch = useIsTouch()
  // native scrolling runs off the main thread, so it stays smooth on slow machines
  const native = useTier() !== 'high' || touch || reduced
  const [lenis, setLenis] = useState<Lenis | null>(null)

  useEffect(() => {
    if (native) return
    const instance = new Lenis({ duration: 1.15, easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)) })
    instance.on('scroll', ScrollTrigger.update)
    const tick = (time: number) => instance.raf(time * 1000)
    gsap.ticker.add(tick)
    gsap.ticker.lagSmoothing(0)
    setLenis(instance)
    return () => {
      gsap.ticker.remove(tick)
      instance.destroy()
      setLenis(null)
    }
  }, [native])

  return <LenisContext.Provider value={lenis}>{children}</LenisContext.Provider>
}

export const useLenis = () => useContext(LenisContext)

/** Scroll to a section id, smoothly when Lenis is active. */
export function useScrollTo() {
  const lenis = useLenis()
  return (target: string, offset = 0) => {
    const el = document.querySelector(target)
    if (!el) return
    if (lenis) lenis.scrollTo(el as HTMLElement, { offset, duration: 1.6 })
    else
      window.scrollTo({
        top: el.getBoundingClientRect().top + window.scrollY + offset,
        behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth',
      })
  }
}
