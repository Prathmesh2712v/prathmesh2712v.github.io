import { profile } from '../../data/profile'
import { useScrollTo } from '../../lib/smoothScroll'

export function Footer() {
  const scrollTo = useScrollTo()
  return (
    <footer className="relative bg-ink px-5 pb-8 md:px-10">
      <div className="flex flex-col gap-4 border-t border-white/[0.08] pt-6 font-mono text-[11px] uppercase tracking-[0.16em] text-mute sm:flex-row sm:items-center sm:justify-between">
        <p>
          © {new Date().getFullYear()} {profile.fullName}
        </p>
        <p className="text-white/40">Built with React, Three.js & GSAP</p>
        <button type="button" onClick={() => scrollTo('#home')} className="text-left text-white transition-colors hover:text-ember sm:text-right">
          Back to top ↑
        </button>
      </div>
    </footer>
  )
}
