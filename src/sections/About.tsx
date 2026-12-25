import { lazy, Suspense, useEffect, useRef, useState } from 'react'
import { gsap, REVEAL, useGSAP } from '../lib/gsap'
import { certifications, education, experience, hobbies, profile, skills } from '../data/profile'
import { RevealText } from '../components/ui/RevealText'
import { SectionLabel } from '../components/ui/SectionLabel'
import { HobbyIcon } from '../components/ui/HobbyIcon'
import { WebGLBoundary } from '../components/ui/WebGLBoundary'
import { hasWebGL } from '../lib/webgl'
import { useTier } from '../lib/device'
import { useInView } from '../hooks/useInView'
import { useIsMobile, useReducedMotion } from '../hooks/useMediaQuery'

const CoreObject = lazy(() => import('../three/CoreObject'))

/** Still drawing of the 3D core for devices without usable WebGL. */
function CoreFallback() {
  return (
    <svg viewBox="-100 -100 200 200" className="absolute inset-0 h-full w-full" aria-hidden="true">
      <ellipse rx="88" ry="20" fill="none" stroke="#fff" strokeOpacity="0.45" strokeDasharray="0.8 3" transform="rotate(14)" />
      <polygon points="0,-40 35,-20 21,10" fill="#e8e8ee" />
      <polygon points="0,-40 21,10 -21,10" fill="#a3a3ad" />
      <polygon points="0,-40 -21,10 -35,-20" fill="#6b6b75" />
      <polygon points="35,-20 35,20 21,10" fill="#8c8c96" />
      <polygon points="-35,-20 -21,10 -35,20" fill="#4a4a53" />
      <polygon points="21,10 35,20 0,40" fill="#c4452c" />
      <polygon points="-21,10 21,10 0,40" fill="#5a5a64" />
      <polygon points="-21,10 0,40 -35,20" fill="#36363d" />
      <g fill="none" stroke="#ff4a24" strokeOpacity="0.6" strokeWidth="0.7">
        <polygon points="0,-64 55,-32 55,32 0,64 -55,32 -55,-32" />
        <polygon points="0,-64 33,16 -33,16" />
        <path d="M55,-32 33,16 55,32M-55,-32 -33,16 -55,32M33,16 0,64 -33,16M0,-64 55,-32M0,-64 -55,-32" />
      </g>
    </svg>
  )
}

export function About() {
  const section = useRef<HTMLElement>(null)
  const stage = useRef<HTMLDivElement>(null)
  const reduced = useReducedMotion()
  const mobile = useIsMobile()
  const near = useInView(stage, '50px')
  const tier = useTier()
  // mounted once, then only paused, so scrolling past doesn't rebuild the scene
  const [mounted, setMounted] = useState(false)
  useEffect(() => {
    if (near) setMounted(true)
  }, [near])
  const [webgl] = useState(() => hasWebGL())

  useGSAP(
    () => {
      if (reduced) return
      gsap.utils.toArray<HTMLElement>('[data-about-block]').forEach((el) =>
        gsap.from(el, { y: 50, opacity: 0, duration: 1.2, scrollTrigger: { trigger: el, start: REVEAL, once: true } }),
      )
      gsap.from('[data-skill-row]', {
        x: -30,
        opacity: 0,
        stagger: 0.06,
        duration: 1,
        scrollTrigger: { trigger: '[data-skills]', start: REVEAL, once: true },
      })
    },
    { scope: section, dependencies: [reduced] },
  )

  const job = experience[0]

  return (
    <section ref={section} id="about" className="section-top section-end relative bg-ink">
      <div className="mx-auto max-w-[1400px] px-5 md:px-10">
        <SectionLabel index="06">About & technologies</SectionLabel>
        <h2 className="mt-6">
          <RevealText
            text="About"
            className="block font-display text-[clamp(4rem,12vw,11rem)] uppercase leading-[0.85]"
            chrome
          />
          <span className="serif-italic block text-[clamp(1.8rem,4vw,3.6rem)] leading-none text-soft">& the stack behind the work</span>
        </h2>

        <div className="mt-10 grid gap-12 lg:mt-14 lg:grid-cols-12 lg:gap-16">
          {/* 3D core and hobbies: side by side on tablets, sticky on desktop, where the
              core gets shorter on low screens so the whole column stays visible */}
          <div className="lg:col-span-5">
            <div className="gap-6 md:max-lg:grid md:max-lg:grid-cols-2 lg:sticky lg:top-28">
              <div
                ref={stage}
                className="relative mx-auto aspect-square w-full max-w-[460px] overflow-hidden rounded-3xl lg:max-h-[max(280px,calc(100svh-26.5rem))] border border-white/[0.06] bg-[radial-gradient(circle_at_50%_40%,#17171a,#050505_70%)]"
              >
                {webgl && tier !== 'min' ? (
                  <WebGLBoundary fallback={<CoreFallback />}>
                    <Suspense fallback={<CoreFallback />}>
                      {mounted && <CoreObject active={near} lite={mobile || tier === 'low'} reduced={reduced} />}
                    </Suspense>
                  </WebGLBoundary>
                ) : (
                  <CoreFallback />
                )}
                <p className="mono-label pointer-events-none absolute bottom-5 left-5">{profile.basedIn}</p>
                <p className="mono-label pointer-events-none absolute bottom-5 right-5 flex items-center gap-2">
                  <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-[#35d07f]" /> Open to work
                </p>
              </div>
              <div className="mx-auto mt-6 max-w-[460px] overflow-hidden rounded-2xl border border-white/[0.06] md:max-lg:mx-0 md:max-lg:mt-0 md:max-lg:flex md:max-lg:max-w-none md:max-lg:flex-col">
                <p className="mono-label px-5 py-3.5">Outside work</p>
                <ul className="grid grid-cols-2 gap-px bg-white/[0.06] pt-px md:max-lg:flex-1">
                  {hobbies.map((h) => (
                    <li key={h} className="flex flex-col justify-center bg-ink p-5">
                      <HobbyIcon name={h} className="mb-2.5 h-[30px] w-[30px] text-flame" />
                      <span className="font-display text-[22px] font-bold leading-[1.1] text-white">{h}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>

          <div className="space-y-12 lg:col-span-7">
            <div data-about-block>
              <p className="font-display text-2xl font-medium leading-snug text-white md:text-3xl">
                I build software that leaves the laptop: ERP platforms people run a company on, point-of-sale products shops pay for, and
                vision models that run on a <span className="text-flame">Raspberry Pi</span> in the field.
              </p>
              <p className="mt-5 text-[15px] leading-relaxed text-soft md:text-base">
                Two years at {job.company} taking products from schema to systemd: backends in FastAPI and Node.js, frontends in React and
                TypeScript, and edge AI on the Hailo-8.
              </p>
            </div>

            {/* experience */}
            <div data-about-block>
              <p className="mono-label">Experience</p>
              <div className="mt-5 rounded-2xl border border-white/[0.08] p-6 md:p-8">
                <div className="flex flex-wrap items-baseline justify-between gap-3">
                  <div>
                    <h3 className="font-display text-2xl font-bold text-white">{job.role}</h3>
                    <p className="serif-italic text-lg text-soft">
                      {job.company}, {job.place}
                    </p>
                  </div>
                  <span className="rounded-full border border-ember/40 px-3 py-1 font-mono text-[11px] uppercase tracking-[0.16em] text-flame">
                    {job.period}
                  </span>
                </div>
                <ul className="mt-6 space-y-3">
                  {job.points.map((pt) => (
                    <li key={pt} className="flex gap-3 text-sm leading-relaxed text-soft md:text-[15px]">
                      <span className="mt-2 h-1 w-1 shrink-0 rounded-full bg-ember" />
                      {pt}
                    </li>
                  ))}
                </ul>
              </div>
            </div>

            {/* skills */}
            <div data-about-block>
              <p className="mono-label">Technologies</p>
              <dl data-skills className="mt-5 divide-y divide-white/[0.08] border-y border-white/[0.08]">
                {skills.map((g) => (
                  <div key={g.group} data-skill-row className="grid gap-3 py-5 md:grid-cols-[11rem_1fr] md:gap-6">
                    <dt className="font-display text-sm font-semibold uppercase tracking-wider text-white">{g.group}</dt>
                    <dd className="flex flex-wrap gap-1.5">
                      {g.items.map((s) => (
                        <span
                          key={s}
                          className="rounded-full border border-white/10 px-3 py-1 text-[13px] text-soft transition-colors duration-300 hover:border-ember/60 hover:text-white"
                        >
                          {s}
                        </span>
                      ))}
                    </dd>
                  </div>
                ))}
              </dl>
            </div>

            {/* education */}
            <div data-about-block className="grid gap-8 md:grid-cols-2">
              <div>
                <p className="mono-label">Education</p>
                <ul className="mt-5 space-y-5">
                  {education.map((e) => (
                    <li key={e.degree}>
                      <p className="font-display text-lg font-semibold text-white">{e.degree}</p>
                      <p className="text-sm text-soft">{e.school}</p>
                      <p className="mt-1 font-mono text-[11px] uppercase tracking-[0.14em] text-mute">{e.period}</p>
                    </li>
                  ))}
                </ul>
              </div>
              <div>
                <p className="mono-label">Certification</p>
                <ul className="mt-5 space-y-2">
                  {certifications.map((c) => (
                    <li key={c} className="font-display text-lg font-semibold text-white">
                      {c}
                    </li>
                  ))}
                </ul>
                <a
                  href={profile.resumeUrl}
                  download
                  className="group mt-8 inline-flex items-center gap-3 rounded-full border border-white/15 px-5 py-3 font-mono text-xs uppercase tracking-[0.18em] text-white transition-colors hover:border-ember hover:bg-ember/10"
                >
                  Download résumé
                  <span className="transition-transform group-hover:translate-y-0.5">↓</span>
                </a>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
