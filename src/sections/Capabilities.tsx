import { useRef, useState } from 'react'
import { gsap, REVEAL, useGSAP } from '../lib/gsap'
import { capabilities } from '../data/capabilities'
import { RevealText } from '../components/ui/RevealText'
import { SectionLabel } from '../components/ui/SectionLabel'
import { Arrow } from '../components/ui/Arrow'
import { useReducedMotion } from '../hooks/useMediaQuery'

export function Capabilities() {
  const section = useRef<HTMLElement>(null)
  const [open, setOpen] = useState<string | null>('01')
  const reduced = useReducedMotion()

  useGSAP(
    () => {
      if (reduced) return
      gsap.from('[data-cap-row]', {
        y: 50,
        opacity: 0,
        stagger: 0.09,
        duration: 1.2,
        scrollTrigger: { trigger: '[data-cap-list]', start: REVEAL, once: true },
      })
      gsap.from('[data-cap-line]', {
        scaleX: 0,
        transformOrigin: 'left',
        stagger: 0.09,
        duration: 1.4,
        ease: 'expo.inOut',
        scrollTrigger: { trigger: '[data-cap-list]', start: REVEAL, once: true },
      })
    },
    { scope: section, dependencies: [reduced] },
  )

  return (
    <section ref={section} id="capabilities" className="section-top section-end relative bg-ink">
      <div className="mx-auto max-w-[1400px] px-5 md:px-10">
        <SectionLabel index="02">Capabilities</SectionLabel>
        <RevealText
          as="h2"
          text="What I can do"
          split="words"
          className="mt-6 block font-display text-[clamp(3rem,8.5vw,8rem)] uppercase leading-[0.88]"
          chrome
        />

        <ul data-cap-list className="mt-10 md:mt-14">
          {capabilities.map((c) => {
            const isOpen = open === c.id
            return (
              <li key={c.id} data-cap-row className="relative">
                <span data-cap-line className="absolute inset-x-0 top-0 h-px bg-white/[0.12]" />
                <button
                  type="button"
                  onClick={() => setOpen(isOpen ? null : c.id)}
                  aria-expanded={isOpen}
                  aria-controls={`cap-${c.id}`}
                  className="group relative flex w-full items-center gap-5 overflow-hidden py-6 text-left md:gap-10 md:py-8"
                >
                  <span className="absolute inset-0 origin-left scale-x-0 bg-gradient-to-r from-white/[0.05] to-transparent transition-transform duration-700 ease-[var(--ease-expo)] group-hover:scale-x-100" />
                  <span className="relative w-10 font-display text-2xl font-bold text-white/70 md:w-16 md:text-4xl">{c.id}</span>
                  <span
                    className={`chrome-flat relative flex-1 text-[clamp(1.3rem,3.6vw,3rem)] uppercase transition-transform duration-700 ease-[var(--ease-expo)] group-hover:translate-x-3 ${
                      isOpen ? 'text-white' : 'text-white/85'
                    }`}
                  >
                    {c.title}
                  </span>
                  <Arrow
                    className={`relative h-6 w-6 shrink-0 text-ember transition-transform duration-500 ease-[var(--ease-expo)] md:h-8 md:w-8 ${
                      isOpen ? 'rotate-0' : '-rotate-90 group-hover:rotate-0'
                    }`}
                  />
                </button>
                <div
                  id={`cap-${c.id}`}
                  className={`grid transition-[grid-template-rows,opacity] duration-700 ease-[var(--ease-expo)] ${
                    isOpen ? 'grid-rows-[1fr] opacity-100' : 'grid-rows-[0fr] opacity-0'
                  }`}
                >
                  <div className="overflow-hidden">
                    <div className="grid gap-6 pb-10 md:ml-[6.5rem] md:grid-cols-12 md:gap-10">
                      <p className="text-[15px] leading-relaxed text-soft md:col-span-7 md:text-lg">{c.summary}</p>
                      <div className="md:col-span-5">
                        <p className="font-mono text-xs uppercase leading-relaxed tracking-[0.14em] text-flame">{c.proof}</p>
                        <ul className="mt-4 flex flex-wrap gap-2">
                          {c.tools.map((t) => (
                            <li key={t} className="rounded-full border border-white/10 px-3 py-1 font-mono text-[11px] text-soft">
                              {t}
                            </li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  </div>
                </div>
              </li>
            )
          })}
          <li className="h-px bg-white/[0.12]" aria-hidden="true" />
        </ul>
      </div>
    </section>
  )
}
