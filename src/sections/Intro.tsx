import { useRef } from 'react'
import { gsap, REVEAL, useGSAP } from '../lib/gsap'
import { intro, stack } from '../data/profile'
import { RevealText } from '../components/ui/RevealText'
import { Chrome } from '../components/ui/Chrome'
import { SectionLabel } from '../components/ui/SectionLabel'
import { Marquee } from '../components/ui/Marquee'
import { useTier } from '../lib/device'
import { useReducedMotion } from '../hooks/useMediaQuery'

/** Highlights figures and product names inside resume sentences. */
function Emphasis({ text }: { text: string }) {
  const parts = text.split(/(3,886 automated tests|93% accuracy|ERP platform|Dairy POS|Control Panel|Hailo-8)/g)
  return (
    <>
      {parts.map((p, i) =>
        i % 2 ? (
          <strong key={i} className="font-semibold text-white">
            {p}
          </strong>
        ) : (
          p
        ),
      )}
    </>
  )
}

const TITLE = 'mt-5 block font-display text-[clamp(5rem,16vw,14rem)] leading-[0.85]'

/** `scene`: rendered inside Opening, which brings it in as the hero's dust settles. */
export function Intro({ scene = false }: { scene?: boolean }) {
  const section = useRef<HTMLElement>(null)
  const reduced = useReducedMotion()
  const flat = useTier() !== 'high'

  useGSAP(
    () => {
      if (reduced || scene) return
      gsap.from('[data-intro-card]', {
        y: 80,
        opacity: 0,
        duration: 1.4,
        scrollTrigger: { trigger: '[data-intro-card]', start: REVEAL, once: true },
      })
      gsap.from('[data-intro-p]', {
        y: 24,
        opacity: 0,
        stagger: 0.12,
        duration: 1.2,
        scrollTrigger: { trigger: '[data-intro-card]', start: REVEAL, once: true },
      })
    },
    { scope: section, dependencies: [reduced, scene] },
  )

  const rows = [stack.slice(0, 9), stack.slice(9, 18), stack.slice(18)]

  return (
    <section
      ref={section}
      id={scene ? undefined : 'intro'}
      className={`section-top relative overflow-hidden ${scene ? '' : 'bg-ink'}`}
    >
      <div className="mx-auto grid max-w-[1400px] gap-9 px-5 md:px-10 lg:grid-cols-12 lg:gap-10">
        <div className="lg:col-span-6">
          <div data-intro-label>
            <SectionLabel index="01">Who I am</SectionLabel>
          </div>
          {scene ? (
            <h2 data-intro-title className={TITLE}>
              <Chrome text="Intro" />
            </h2>
          ) : (
            <RevealText as="h2" text="Intro" className={TITLE} chrome stagger={0.06} />
          )}
        </div>

        <div className="lg:col-span-6 lg:pt-16">
          <div
            data-intro-card
            className="rounded-2xl border border-white/[0.08] bg-gradient-to-b from-white/[0.05] to-white/[0.01] p-6 md:p-9"
          >
            <p data-intro-p className="font-display text-xl font-medium leading-snug text-white md:text-2xl">
              {intro.lead}
            </p>
            <div className="mt-6 space-y-4 text-[15px] leading-relaxed text-soft md:text-base">
              {intro.body.map((b) => (
                <p key={b.text} data-intro-p>
                  <Emphasis text={b.text} />
                </p>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* perspective "floor" of the stack, after the reference's drifting words */}
      <div data-intro-floor className={`relative mt-6 md:mt-8 ${flat ? 'h-[190px] md:h-[250px]' : 'h-[130px] md:h-[190px]'}`} style={{ perspective: '700px' }} aria-label="Technology stack">
        <div
          data-floor
          className={`absolute inset-x-[-20%] bottom-[5%] space-y-5 md:space-y-7`}
          style={{ transform: flat ? undefined : 'rotateX(52deg)', transformOrigin: '50% 100%' }}
        >
          {rows.map((row, i) => (
            <Marquee key={i} duration={36 + i * 8} reverse={i % 2 === 1}>
              {row.map((t) => (
                <span
                  key={t}
                  className={`mx-6 whitespace-nowrap font-display text-3xl font-bold uppercase tracking-tight md:mx-10 md:text-5xl ${
                    i === 1 ? 'text-white/80' : 'text-white/35'
                  }`}
                >
                  {t}
                </span>
              ))}
            </Marquee>
          ))}
        </div>
        <div className="pointer-events-none absolute inset-0 bg-gradient-to-b from-ink via-transparent via-25% to-ink/60" />
        <div className="pointer-events-none absolute inset-0 bg-[linear-gradient(90deg,#050505,transparent_20%,transparent_80%,#050505)]" />
      </div>
    </section>
  )
}
