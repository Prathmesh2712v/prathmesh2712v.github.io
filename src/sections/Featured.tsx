import { useRef } from 'react'
import { gsap, REVEAL, useGSAP } from '../lib/gsap'
import { featured, type Project } from '../data/projects'
import { RevealText } from '../components/ui/RevealText'
import { SectionLabel } from '../components/ui/SectionLabel'
import { ProjectVisual } from '../components/ui/ProjectVisual'
import { Arrow } from '../components/ui/Arrow'
import { Chrome } from '../components/ui/Chrome'
import { useReducedMotion } from '../hooks/useMediaQuery'

function FeaturedRow({ project, flip }: { project: Project; flip: boolean }) {
  return (
    <article id={`feature-${project.slug}`} data-feature className="grid items-center gap-8 lg:grid-cols-12 lg:gap-14">
      <div className={`lg:col-span-7 ${flip ? 'lg:order-2' : ''}`}>
        <div data-feature-media className="relative">
          <div className="absolute -inset-8 -z-10 rounded-[2rem] bg-[radial-gradient(closest-side,rgba(255,255,255,0.07),transparent)]" />
          <div data-feature-parallax>
            <ProjectVisual project={project} />
          </div>
        </div>
      </div>

      {/* tablets: title and figures on the left, details on the right, under a full-width picture */}
      <div
        className={`gap-x-10 md:max-lg:grid md:max-lg:grid-cols-2 md:max-lg:grid-rows-[auto_1fr_auto] lg:col-span-5 ${flip ? 'lg:order-1' : ''}`}
      >
        <div>
          <p data-feature-text className="mono-label flex items-center gap-3">
            <span className="text-ember">{project.index}</span>
            <span className="h-px w-8 bg-white/25" />
            {project.category}
          </p>
          <h3 data-feature-text className="mt-4">
            <Chrome text={project.title} className="block text-[clamp(2.4rem,5vw,4.6rem)] uppercase leading-[0.92]" />
            <span className="serif-italic mt-1 block text-[clamp(1.5rem,2.6vw,2.4rem)] leading-tight text-white/90">
              {project.tagline}
            </span>
          </h3>
        </div>
        <div className="md:max-lg:col-start-2 md:max-lg:row-span-2 md:max-lg:row-start-1">
          <p data-feature-text className="mt-5 text-[15px] leading-relaxed text-soft md:text-base md:max-lg:mt-0">
            {project.description}
          </p>
          {project.points && (
            <ul data-feature-text className="mt-5 space-y-2.5">
              {project.points.map((pt) => (
                <li key={pt} className="flex gap-3 text-sm leading-relaxed text-mute">
                  <span className="mt-2 h-1 w-1 shrink-0 rounded-full bg-ember" />
                  {pt}
                </li>
              ))}
            </ul>
          )}
        </div>
        {project.stats && (
          <dl
            data-feature-text
            className="mt-7 flex flex-wrap gap-x-9 gap-y-4 border-t border-white/10 pt-6 md:max-lg:col-start-1 md:max-lg:row-span-2 md:max-lg:row-start-2 md:max-lg:self-start"
          >
            {project.stats.map((s) => (
              <div key={s.label}>
                <dt className="sr-only">{s.label}</dt>
                <dd className="font-display text-3xl font-bold text-white">{s.value}</dd>
                <dd className="mono-label mt-1 !text-[10px]">{s.label}</dd>
              </div>
            ))}
          </dl>
        )}
        <div className="md:max-lg:col-start-2 md:max-lg:row-start-3">
          <ul data-feature-text className="mt-6 flex flex-wrap gap-1.5">
            {project.tech.map((t) => (
              <li key={t} className="rounded-md bg-white/[0.05] px-2.5 py-1 font-mono text-[10.5px] text-soft">
                {t}
              </li>
            ))}
          </ul>
          {project.link && (
            <a
              data-feature-text
              href={project.link}
              target="_blank"
              rel="noreferrer"
              className="group mt-7 inline-flex items-center gap-2 font-mono text-xs uppercase tracking-[0.2em] text-white"
            >
              <span className="border-b border-ember pb-1">Visit live</span>
              <Arrow className="h-4 w-4 -rotate-90 text-ember transition-transform group-hover:rotate-[-45deg]" />
            </a>
          )}
        </div>
      </div>
    </article>
  )
}

export function Featured() {
  const section = useRef<HTMLElement>(null)
  const reduced = useReducedMotion()

  useGSAP(
    () => {
      if (reduced) return
      gsap.utils.toArray<HTMLElement>('[data-feature]').forEach((row) => {
        const media = row.querySelector('[data-feature-media]')
        const para = row.querySelector('[data-feature-parallax]')
        gsap.fromTo(
          media,
          { clipPath: 'inset(18% 12% 18% 12% round 24px)', opacity: 0.2 },
          {
            clipPath: 'inset(0% 0% 0% 0% round 12px)',
            opacity: 1,
            duration: 1.6,
            ease: 'expo.inOut',
            scrollTrigger: { trigger: row, start: REVEAL, once: true },
          },
        )
        gsap.fromTo(para, { yPercent: 4 }, { yPercent: -4, ease: 'none', scrollTrigger: { trigger: row, start: 'top bottom', end: 'bottom top', scrub: true } })
        gsap.from(row.querySelectorAll('[data-feature-text]'), {
          y: 40,
          opacity: 0,
          stagger: 0.08,
          duration: 1.2,
          scrollTrigger: { trigger: row, start: REVEAL, once: true },
        })
      })
    },
    { scope: section, dependencies: [reduced] },
  )

  return (
    <section ref={section} id="work" className="section-top section-end relative overflow-x-clip bg-ink">
      <div className="mx-auto max-w-[1400px] px-5 md:px-10">
        <SectionLabel index="03">Production systems</SectionLabel>
        <RevealText
          as="h2"
          text="Featured Engineering"
          split="words"
          className="mt-6 block max-w-[12ch] font-display text-[clamp(3rem,8.5vw,8rem)] uppercase leading-[0.88]"
          chrome
        />
        <div className="mt-12 space-y-20 md:mt-16 md:space-y-28">
          {featured.map((p, i) => (
            <FeaturedRow key={p.slug} project={p} flip={i % 2 === 1} />
          ))}
        </div>
      </div>
    </section>
  )
}
