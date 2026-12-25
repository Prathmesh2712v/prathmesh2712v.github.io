import { useEffect, useRef, useState } from 'react'
import { gsap, ScrollTrigger, useGSAP } from '../../lib/gsap'
import { useLenis, useScrollTo } from '../../lib/smoothScroll'
import { profile } from '../../data/profile'

export const NAV_ITEMS = [
  { id: 'home', label: 'Home' },
  { id: 'intro', label: 'Intro' },
  { id: 'capabilities', label: 'Services' },
  { id: 'work', label: 'Work' },
  { id: 'arcade', label: 'Play' },
  { id: 'projects', label: 'Projects' },
  { id: 'about', label: 'About' },
  { id: 'contact', label: 'Contact' },
] as const

export function Nav({ visible }: { visible: boolean }) {
  const [active, setActive] = useState<string>('home')
  const [open, setOpen] = useState(false)
  const [scrolled, setScrolled] = useState(false)
  const bar = useRef<HTMLDivElement>(null)
  const menu = useRef<HTMLDivElement>(null)
  const scrollTo = useScrollTo()
  const lenis = useLenis()

  // active section + progress bar
  useGSAP(() => {
    const triggers = NAV_ITEMS.map(({ id }, i) =>
      ScrollTrigger.create({
        trigger: `#${id}`,
        start: 'top 45%',
        // up to the next section, since the hero's last screen is overlapped by it
        endTrigger: `#${(NAV_ITEMS[i + 1] ?? NAV_ITEMS[i]).id}`,
        end: i < NAV_ITEMS.length - 1 ? 'top 45%' : 'bottom 45%',
        onToggle: (self) => self.isActive && setActive(id),
      }),
    )
    const progress = ScrollTrigger.create({
      start: 0,
      end: 'max',
      onUpdate: (self) => {
        if (bar.current) bar.current.style.transform = `scaleX(${self.progress})`
        setScrolled(self.scroll() > 40)
      },
    })
    return () => {
      triggers.forEach((t) => t.kill())
      progress.kill()
    }
  }, [])

  // mobile menu
  useEffect(() => {
    if (open) lenis?.stop()
    else lenis?.start()
    document.documentElement.classList.toggle('menu-open', open)
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && setOpen(false)
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open, lenis])

  useGSAP(
    () => {
      if (!open || !menu.current) return
      gsap.fromTo(
        menu.current.querySelectorAll('[data-menu-item]'),
        { yPercent: 110, opacity: 0 },
        { yPercent: 0, opacity: 1, stagger: 0.05, duration: 0.9 },
      )
    },
    { dependencies: [open] },
  )

  const go = (id: string) => {
    setOpen(false)
    // wait a frame so Lenis is running again before scrolling
    requestAnimationFrame(() => scrollTo(`#${id}`))
  }

  return (
    <>
      <header
        className={`fixed inset-x-0 top-0 z-50 transition-[transform,background-color] duration-700 ease-[var(--ease-expo)] ${
          visible ? 'translate-y-0' : '-translate-y-full'
        } ${scrolled ? 'bg-ink/95' : 'bg-transparent'}`}
      >
        <nav className="mx-auto flex h-16 items-center justify-between px-5 md:h-[72px] md:px-10" aria-label="Primary">
          <a
            href="#home"
            onClick={(e) => {
              e.preventDefault()
              go('home')
            }}
            className="font-display text-sm font-extrabold uppercase tracking-[0.14em] text-white md:text-[15px]"
          >
            {profile.firstName} {profile.lastName}
          </a>

          <ul className="hidden items-center gap-6 lg:flex xl:gap-7">
            {NAV_ITEMS.map(({ id, label }) => (
              <li key={id}>
                <a
                  href={`#${id}`}
                  onClick={(e) => {
                    e.preventDefault()
                    go(id)
                  }}
                  aria-current={active === id ? 'true' : undefined}
                  className={`group relative py-2 font-mono text-[11px] uppercase tracking-[0.2em] transition-colors ${
                    active === id ? 'text-ember' : 'text-soft hover:text-white'
                  }`}
                >
                  {label}
                  <span
                    className={`absolute -bottom-0.5 left-0 h-px w-full origin-left bg-ember transition-transform duration-500 ease-[var(--ease-expo)] ${
                      active === id ? 'scale-x-100' : 'scale-x-0 group-hover:scale-x-100'
                    }`}
                  />
                </a>
              </li>
            ))}
          </ul>

          <button
            type="button"
            className="font-mono text-[11px] uppercase tracking-[0.22em] text-white lg:hidden"
            aria-expanded={open}
            aria-controls="mobile-menu"
            onClick={() => setOpen((v) => !v)}
          >
            {open ? 'Close' : 'Menu'}
            <span className="ml-2 inline-block h-1.5 w-1.5 rounded-full bg-ember align-middle" />
          </button>
        </nav>
        <div className="relative h-px w-full bg-white/[0.07]">
          <div ref={bar} className="absolute inset-0 origin-left scale-x-0 bg-ember" />
        </div>
      </header>

      {open && (
        <div
          id="mobile-menu"
          ref={menu}
          className="fixed inset-0 z-40 flex flex-col justify-center bg-ink px-6 pt-16 lg:hidden"
        >
          <ul className="space-y-2">
            {NAV_ITEMS.map(({ id, label }, i) => (
              <li key={id} className="overflow-hidden">
                <a
                  data-menu-item
                  href={`#${id}`}
                  onClick={(e) => {
                    e.preventDefault()
                    go(id)
                  }}
                  className={`flex items-baseline gap-4 font-display text-[clamp(2.4rem,11vw,4rem)] font-extrabold uppercase leading-none tracking-tight ${
                    active === id ? 'text-ember' : 'text-white'
                  }`}
                >
                  <span className="font-mono text-xs font-normal text-mute">0{i + 1}</span>
                  {label}
                </a>
              </li>
            ))}
          </ul>
          <p className="mono-label mt-12">{profile.email}</p>
        </div>
      )}
    </>
  )
}
