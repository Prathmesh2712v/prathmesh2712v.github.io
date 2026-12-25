import { useCallback, useEffect, useState } from 'react'
import { SmoothScroll, useLenis } from './lib/smoothScroll'
import { ScrollTrigger } from './lib/gsap'
import { watchFrameRate } from './lib/device'
import { Loader } from './components/layout/Loader'
import { Nav } from './components/layout/Nav'
import { Footer } from './components/layout/Footer'
import { Opening } from './sections/Opening'
import { Capabilities } from './sections/Capabilities'
import { Featured } from './sections/Featured'
import { Arcade } from './sections/Arcade'
import { Projects } from './sections/Projects'
import { About } from './sections/About'
import { Contact } from './sections/Contact'

function Site() {
  const [ready, setReady] = useState(false)
  const lenis = useLenis()

  // hold scroll while the intro plays
  useEffect(() => {
    document.documentElement.classList.toggle('intro-playing', !ready)
    if (ready) lenis?.start()
    else lenis?.stop()
  }, [ready, lenis])

  useEffect(() => {
    if ('scrollRestoration' in history) history.scrollRestoration = 'manual'
    window.scrollTo(0, 0)
    // fonts change text metrics; recompute trigger positions once they land
    document.fonts?.ready.then(() => ScrollTrigger.refresh())
  }, [])

  // once the intro is over, step quality down if this device can't keep up
  useEffect(() => (ready ? watchFrameRate() : undefined), [ready])

  const onDone = useCallback(() => setReady(true), [])

  return (
    <>
      <a
        href="#intro"
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-[200] focus:rounded-md focus:bg-white focus:px-4 focus:py-2 focus:text-ink"
      >
        Skip to content
      </a>
      <Loader onDone={onDone} />
      <Nav visible={ready} />
      <main>
        <Opening ready={ready} />
        <Capabilities />
        <Featured />
        <Arcade />
        <Projects />
        <About />
        <Contact />
      </main>
      <Footer />
    </>
  )
}

export default function App() {
  return (
    <SmoothScroll>
      <Site />
    </SmoothScroll>
  )
}
