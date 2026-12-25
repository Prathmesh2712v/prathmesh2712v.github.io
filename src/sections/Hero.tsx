import { useEffect, useMemo, useRef, useState, type RefObject } from 'react'
import { gsap, useGSAP } from '../lib/gsap'
import { profile } from '../data/profile'
import { BackName } from '../components/ui/BackName'
import { ParticlePortrait } from '../components/ui/ParticlePortrait'
import { getTier } from '../lib/device'
import { displayFont, wordLayout } from '../lib/displayText'
import { heroLayout, WIDE } from '../lib/heroLayout'
import { useIsMobile, useMediaQuery, useReducedMotion } from '../hooks/useMediaQuery'

const FIRST = profile.firstName.toUpperCase()
const NAME_TRACKING = -0.02
const PHOTO = { natW: 433, natH: 577 }

type Props = {
  ready: boolean
  /** Rendered inside Opening, which pins the hero and animates it on scroll. */
  scene?: boolean
}

export function Hero({ ready, scene = false }: Props) {
  const stage = useRef<HTMLDivElement>(null)
  const textWrap = useRef<HTMLDivElement>(null)
  const [box, setBox] = useState({ w: 0, h: 0, textTop: 0 })
  const [fontReady, setFontReady] = useState(false)
  const wide = useMediaQuery(WIDE)
  const reduced = useReducedMotion()
  const mobile = useIsMobile()
  // fixed at load so a later tier change can't restart the intro
  const [particles] = useState(() => (reduced ? 0 : getTier() === 'high' && !mobile ? 9000 : 3500))

  // name and photo are placed from the hero's size and where the role text starts
  useEffect(() => {
    const el = stage.current
    const wrap = textWrap.current
    if (!el || !wrap) return
    const measure = () => setBox({ w: el.clientWidth, h: el.clientHeight, textTop: wrap.offsetTop })
    measure()
    const ro = new ResizeObserver(measure)
    ro.observe(el)
    ro.observe(wrap)
    document.fonts.load(displayFont(100)).finally(() => {
      setFontReady(true)
      measure()
    })
    return () => ro.disconnect()
  }, [])

  // measured again once the font is in
  const word = useMemo(() => wordLayout(FIRST, NAME_TRACKING), [fontReady])
  const layout = heroLayout({ ...box, wide, nameEm: word.width, inkEm: word.ink, ...PHOTO })

  // without the scene the hero simply sinks and fades as it scrolls away
  useGSAP(
    () => {
      if (reduced || scene) return
      gsap
        .timeline({
          scrollTrigger: { trigger: stage.current, start: 'top top', end: 'bottom top', scrub: true },
          defaults: { ease: 'none' },
        })
        .to('[data-hero-portrait]', { yPercent: 14, opacity: 0 }, 0)
        .to('[data-hero-text]', { y: -60, opacity: 0 }, 0)
    },
    { scope: stage, dependencies: [reduced, scene] },
  )

  useGSAP(
    () => {
      if (!ready) return
      gsap.fromTo('[data-hero-meta]', { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 1.2, delay: 0.6, stagger: 0.1 })
      gsap.fromTo('[data-spot]', { opacity: 0 }, { opacity: 1, duration: 2.4, ease: 'power2.out' })
      // arrives as the particles turn into the photo
      gsap.fromTo(
        '[data-hero-name-in]',
        { opacity: 0, y: reduced ? 0 : 40 },
        { opacity: 1, y: 0, duration: 1.6, delay: reduced ? 0 : 1.1, ease: 'power3.out', clearProps: 'transform' },
      )
    },
    { scope: stage, dependencies: [ready, reduced] },
  )

  // in the scene the surrounding track carries the id, since a pinned element has no fixed position to link to
  const Root = scene ? 'div' : 'section'

  return (
    <Root
      ref={stage as RefObject<HTMLDivElement>}
      id={scene ? undefined : 'home'}
      data-hero-layer
      className={`${scene ? 'absolute inset-x-0 top-0' : 'relative'} h-[100svh] min-h-[320px] w-full overflow-hidden bg-ink`}
      aria-label={scene ? undefined : 'Introduction'}
    >
      {/* spotlight cone from above; wider than the screen on phones, or its sides would show as edges */}
      <div data-hero-light className="pointer-events-none absolute inset-x-0 top-0 h-[85%]">
        <div
          data-spot
          className="relative left-1/2 h-full w-[max(100%,790px)] -translate-x-1/2 opacity-0"
          style={{
            background:
              'radial-gradient(ellipse 38% 60% at 50% 0%, rgba(255,255,255,0.13), rgba(255,255,255,0.03) 55%, transparent 75%)',
          }}
        />
      </div>

      <div data-hero-figure className="pointer-events-none absolute inset-0">
        {/* first name behind the portrait */}
        <div data-hero-name-in className="absolute inset-0 opacity-0">
          {fontReady && box.h > 0 && <BackName word={word} stageWidth={box.w} {...layout.name} />}
        </div>
        <div data-hero-portrait className="absolute inset-0">
          <ParticlePortrait
            src={profile.portrait}
            srcSet={profile.portraitSet}
            alt={`${profile.fullName}, portrait`}
            {...PHOTO}
            box={layout.photo}
            play={ready}
            particles={particles}
          />
        </div>
      </div>

      {/* labels: under the nav, or above the bottom-corner texts on wide screens */}
      <div
        data-hero-text
        className="absolute inset-x-0 top-[5.5rem] flex items-end justify-between px-5 md:px-10 wide:bottom-[calc(5svh+5.25rem)] wide:top-auto wide:px-[calc(2rem+1.2vw)]"
      >
        <p data-hero-meta className="mono-label opacity-0">
          {profile.location}
        </p>
        <p data-hero-meta className="mono-label hidden text-right leading-relaxed opacity-0 sm:block wide:max-w-[15rem]">
          {profile.availability}
        </p>
      </div>

      <h1 className="sr-only">
        {profile.fullName} — {profile.title}
      </h1>

      {/* role and scroll cue */}
      <div ref={textWrap} data-hero-text className="absolute inset-x-0 bottom-[7svh] px-3 md:bottom-[5svh] md:px-8">
        <div className="flex flex-col items-start justify-between gap-3 px-2 sm:flex-row sm:items-end md:px-[1.2vw]">
          <p data-hero-meta className="opacity-0">
            <span className="block font-display text-lg font-semibold text-white md:text-2xl wide:max-lg:text-lg">{profile.heroRole}</span>
            <span className="serif-italic text-base text-soft md:text-xl wide:max-lg:text-base">{profile.subtitle}</span>
          </p>
          <p data-hero-meta className="mono-label flex items-center gap-3 opacity-0">
            <span className="relative block h-8 w-px overflow-hidden bg-white/15">
              <span className="absolute inset-x-0 top-0 h-1/2 animate-[scrollcue_1.8s_ease-in-out_infinite] bg-ember" />
            </span>
            Scroll to explore
          </p>
        </div>
      </div>
    </Root>
  )
}
