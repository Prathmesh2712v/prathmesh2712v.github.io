import { useRef, useState, type PointerEvent } from 'react'
import { gsap, REVEAL, useGSAP } from '../lib/gsap'
import { featured, selected, type Project } from '../data/projects'
import { useScrollTo } from '../lib/smoothScroll'

type ListItem = Project & { isFeatured?: boolean }

// Every résumé project: the four featured ones first (marked, linking up to
// their full rows), then the rest. Numbered in list order.
const all: ListItem[] = [...featured.map((p) => ({ ...p, isFeatured: true })), ...selected].map((p, i) => ({
  ...p,
  index: String(i + 1).padStart(2, '0'),
}))
import { RevealText } from '../components/ui/RevealText'
import { SectionLabel } from '../components/ui/SectionLabel'
import { ProjectVisual } from '../components/ui/ProjectVisual'
import { Arrow } from '../components/ui/Arrow'
import { useIsTouch, useReducedMotion } from '../hooks/useMediaQuery'

// How wide the pictures are in an opened project, so that the browser loads the right file.
const ROW_PICTURE = '(min-width: 1400px) 694px, (min-width: 1024px) 47vw, 92vw'

export function Projects() {
  const section = useRef<HTMLElement>(null)
  const preview = useRef<HTMLDivElement>(null)
  const [hovered, setHovered] = useState<number | null>(null)
  const [open, setOpen] = useState<string | null>(null)
  const scrollTo = useScrollTo()
  const touch = useIsTouch()
  const reduced = useReducedMotion()
  const follow = !touch && !reduced
  const quick = useRef<{ x: (v: number) => void; y: (v: number) => void } | null>(null)

  useGSAP(
    () => {
      if (preview.current && follow) {
        quick.current = {
          x: gsap.quickTo(preview.current, 'x', { duration: 0.6, ease: 'power3' }),
          y: gsap.quickTo(preview.current, 'y', { duration: 0.6, ease: 'power3' }),
        }
      }
      if (reduced) return
      gsap.from('[data-proj-row]', {
        y: 60,
        opacity: 0,
        stagger: 0.08,
        duration: 1.2,
        scrollTrigger: { trigger: '[data-proj-list]', start: REVEAL, once: true },
      })
    },
    { scope: section, dependencies: [follow, reduced] },
  )

  const onMove = (e: PointerEvent) => {
    if (!quick.current || !section.current) return
    const r = section.current.getBoundingClientRect()
    quick.current.x(e.clientX - r.left)
    quick.current.y(e.clientY - r.top)
  }

  return (
    <section ref={section} id="projects" className="section-top section-end relative bg-ink" onPointerMove={follow ? onMove : undefined}>
      <div className="mx-auto max-w-[1400px] px-5 md:px-10">
        <div className="flex flex-wrap items-end justify-between gap-6">
          <div>
            <SectionLabel index="05">Selected work</SectionLabel>
            <RevealText
              as="h2"
              text="Selected Projects"
              split="words"
              className="mt-6 block font-display text-[clamp(3rem,8.5vw,8rem)] uppercase leading-[0.88]"
              chrome
            />
          </div>
          <p className="font-mono text-sm text-mute">({String(all.length).padStart(2, '0')})</p>
        </div>

        <ul data-proj-list className="mt-10 md:mt-14" onPointerLeave={() => setHovered(null)}>
          {all.map((p, i) => {
            const isOpen = open === p.slug
            const dim = hovered !== null && hovered !== i
            return (
              <li key={p.slug} data-proj-row className="border-t border-white/[0.12] last:border-b">
                <button
                  type="button"
                  onPointerEnter={() => setHovered(i)}
                  onFocus={() => setHovered(i)}
                  onClick={() => setOpen(isOpen ? null : p.slug)}
                  aria-expanded={isOpen}
                  aria-controls={`proj-${p.slug}`}
                  className={`group grid w-full grid-cols-[2.2rem_1fr_auto] items-center gap-4 py-6 text-left transition-opacity duration-500 md:grid-cols-[4rem_1fr_16rem_2rem] md:gap-8 md:py-8 ${
                    dim ? 'opacity-35' : 'opacity-100'
                  }`}
                >
                  <span className="font-mono text-xs text-mute">{p.index}</span>
                  <span className="min-w-0">
                    <span className="chrome-flat block text-balance text-[clamp(1.6rem,4.6vw,4.4rem)] uppercase transition-[transform,color] duration-700 ease-[var(--ease-expo)] group-hover:translate-x-4 group-hover:text-white">
                      {p.title}
                    </span>
                    <span className="serif-italic mt-1 block text-base text-soft md:text-xl">{p.tagline}</span>
                  </span>
                  <span className="hidden font-mono text-[11px] uppercase leading-relaxed tracking-[0.16em] text-mute md:block">
                    {p.category}
                    {p.isFeatured && <span className="mt-1 block text-flame">Featured</span>}
                  </span>
                  <Arrow
                    className={`h-6 w-6 text-ember transition-transform duration-500 ease-[var(--ease-expo)] md:h-7 md:w-7 ${
                      isOpen ? 'rotate-0' : '-rotate-90 group-hover:rotate-0'
                    }`}
                  />
                </button>
                <div
                  id={`proj-${p.slug}`}
                  inert={!isOpen} // the Tab key and screen readers skip closed projects
                  className={`grid transition-[grid-template-rows,opacity] duration-700 ease-[var(--ease-expo)] ${
                    isOpen ? 'grid-rows-[1fr] opacity-100' : 'grid-rows-[0fr] opacity-0'
                  }`}
                >
                  <div className="overflow-hidden">
                    {/* one picture: wide on the left, text beside it; two pictures: side by side, text below in two columns */}
                    <div className="grid gap-8 pb-12 md:ml-[6rem] lg:grid-cols-12 lg:gap-12">
                      <div className={p.extraImage ? 'grid gap-4 lg:col-span-12 lg:grid-cols-2' : 'lg:col-span-7'}>
                        <ProjectVisual project={p} sizes={ROW_PICTURE} />
                        {p.extraImage && <ProjectVisual project={p.extraImage} sizes={ROW_PICTURE} />}
                      </div>
                      <div className={p.extraImage ? 'lg:col-span-12 lg:grid lg:grid-cols-2 lg:gap-12' : 'lg:col-span-5'}>
                        <div>
                          <p className="mono-label md:hidden">
                            {p.category}
                            {p.isFeatured && <span className="text-flame"> · Featured</span>}
                          </p>
                          <p className="mt-3 text-[15px] leading-relaxed text-soft md:mt-0 md:text-lg">{p.description}</p>
                        </div>
                        <div>
                          {p.points && (
                            <ul className={`mt-5 space-y-2.5 ${p.extraImage ? 'lg:mt-1' : ''}`}>
                              {p.points.map((pt) => (
                                <li key={pt} className="flex gap-3 text-sm leading-relaxed text-mute">
                                  <span className="mt-2 h-1 w-1 shrink-0 rounded-full bg-ember" />
                                  {pt}
                                </li>
                              ))}
                            </ul>
                          )}
                          <ul className="mt-6 flex flex-wrap gap-1.5">
                            {p.tech.map((t) => (
                              <li key={t} className="rounded-md bg-white/[0.05] px-2.5 py-1 font-mono text-[10.5px] text-soft">
                                {t}
                              </li>
                            ))}
                          </ul>
                          {p.isFeatured && (
                            <button
                              type="button"
                              onClick={() => scrollTo(`#feature-${p.slug}`, -110)}
                              className="group mt-7 inline-flex items-center gap-2 font-mono text-xs uppercase tracking-[0.2em] text-white"
                            >
                              <span className="border-b border-ember pb-1">Full case study</span>
                              <span className="text-ember transition-transform group-hover:-translate-y-0.5">↑</span>
                            </button>
                          )}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </li>
            )
          })}
        </ul>
      </div>

      {/* cursor-following preview (desktop only) */}
      {follow && (
        <div
          ref={preview}
          aria-hidden="true"
          className="pointer-events-none absolute left-0 top-0 z-20 hidden w-[340px] -translate-x-1/2 -translate-y-1/2 md:block"
        >
          <div
            className={`transition-[opacity,transform] duration-500 ease-[var(--ease-expo)] ${
              hovered !== null && open !== all[hovered]?.slug ? 'scale-100 opacity-100' : 'scale-75 opacity-0'
            }`}
            style={{ rotate: hovered !== null ? `${(hovered % 2 ? 1 : -1) * 4}deg` : '0deg' }}
          >
            {all.map((p, i) => (
              <div key={p.slug} className={i === hovered ? 'block' : 'hidden'}>
                <ProjectVisual project={p} tilt={false} sizes="340px" />
              </div>
            ))}
          </div>
        </div>
      )}
    </section>
  )
}
