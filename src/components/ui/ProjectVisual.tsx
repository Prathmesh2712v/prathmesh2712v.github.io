import { useRef, type PointerEvent } from 'react'
import type { Project } from '../../data/projects'
import { useIsTouch, useReducedMotion } from '../../hooks/useMediaQuery'

type Props = {
  project: Pick<Project, 'image' | 'imageAlt'>
  tilt?: boolean
  /** `sizes` hint: how wide the picture is shown, so that each screen loads the smallest file that stays sharp. */
  sizes?: string
  className?: string
}

/** Project picture: a 3D render with sample data (sources in tools/pictures). */
export function ProjectVisual({ project, tilt = true, sizes = '(min-width: 1400px) 747px, (min-width: 1024px) 52vw, 92vw', className = '' }: Props) {
  const ref = useRef<HTMLDivElement>(null)
  const touch = useIsTouch()
  const reduced = useReducedMotion()
  const canTilt = tilt && !touch && !reduced

  const onMove = (e: PointerEvent<HTMLDivElement>) => {
    const el = ref.current
    if (!el) return
    const r = el.getBoundingClientRect()
    const x = (e.clientX - r.left) / r.width - 0.5
    const y = (e.clientY - r.top) / r.height - 0.5
    el.style.transform = `perspective(1100px) rotateY(${x * 10}deg) rotateX(${-y * 8}deg) translateZ(0)`
    el.style.setProperty('--gx', `${(x + 0.5) * 100}%`)
    el.style.setProperty('--gy', `${(y + 0.5) * 100}%`)
  }
  const onLeave = () => {
    if (ref.current) ref.current.style.transform = 'perspective(1100px) rotateY(0) rotateX(0)'
  }

  return (
    <div
      ref={ref}
      onPointerMove={canTilt ? onMove : undefined}
      onPointerLeave={canTilt ? onLeave : undefined}
      className={`group/visual relative aspect-[400/260] w-full overflow-hidden rounded-xl shadow-[0_40px_80px_-30px_rgba(0,0,0,0.9),0_0_0_1px_rgba(255,255,255,0.06)] transition-transform duration-500 ease-[var(--ease-expo)] ${className}`}
    >
      <img
        src={`/media/projects/${project.image}-1280.webp`}
        srcSet={[640, 1280, 1600].map((w) => `/media/projects/${project.image}-${w}.webp ${w}w`).join(', ')}
        sizes={sizes}
        alt={project.imageAlt}
        width={1280}
        height={832}
        loading="lazy"
        decoding="async"
        className="h-full w-full object-cover"
      />
      <span className="absolute bottom-2.5 left-3 rounded bg-black/70 px-2 py-0.5 font-mono text-[9px] uppercase tracking-[0.14em] text-white/80">
        Illustration · sample data
      </span>
      <div
        className="pointer-events-none absolute inset-0 opacity-0 transition-opacity duration-500 group-hover/visual:opacity-100"
        style={{ background: 'radial-gradient(400px circle at var(--gx,50%) var(--gy,50%), rgba(255,122,47,0.14), transparent 60%)' }}
      />
    </div>
  )
}
