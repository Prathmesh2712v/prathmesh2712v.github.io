import { useRef, type ReactNode } from 'react'
import { useInView } from '../../hooks/useInView'

/** Seamless CSS marquee. Content is rendered twice; the track slides by -50%. */
export function Marquee({
  children,
  duration = 40,
  reverse = false,
  className = '',
}: {
  children: ReactNode
  duration?: number
  reverse?: boolean
  className?: string
}) {
  const ref = useRef<HTMLDivElement>(null)
  const inView = useInView(ref, '0px')
  return (
    <div ref={ref} className={`overflow-hidden ${inView ? '' : 'marquee-paused'} ${className}`}>
      <div
        className="marquee-track flex w-max"
        style={{ ['--marquee-duration' as string]: `${duration}s`, animationDirection: reverse ? 'reverse' : 'normal' }}
      >
        <div className="flex shrink-0">{children}</div>
        <div className="flex shrink-0" aria-hidden="true">
          {children}
        </div>
      </div>
    </div>
  )
}
