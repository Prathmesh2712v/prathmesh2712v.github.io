import { useRef, type ElementType } from 'react'
import { gsap, REVEAL, useGSAP } from '../../lib/gsap'
import { useReducedMotion } from '../../hooks/useMediaQuery'
import { Chrome } from './Chrome'

type Props = {
  text: string
  as?: ElementType
  className?: string
  /** Class applied to every animated unit. */
  unitClassName?: string
  /** Render each unit as extruded chrome text. */
  chrome?: boolean
  split?: 'chars' | 'words'
  /** Start on scroll (default) or when `play` turns true. */
  trigger?: 'scroll' | 'manual'
  play?: boolean
  delay?: number
  stagger?: number
  /** Scroll start position for the trigger. */
  start?: string
}

/**
 * Masked split-text reveal. Each word sits in an overflow-hidden mask and its
 * units rise into place with a slight 3D tilt. Screen readers get the plain string.
 */
export function RevealText({
  text,
  as: Tag = 'span',
  className = '',
  unitClassName = '',
  chrome = false,
  split = 'chars',
  trigger = 'scroll',
  play = true,
  delay = 0,
  stagger,
  start = REVEAL,
}: Props) {
  const ref = useRef<HTMLElement>(null)
  const reduced = useReducedMotion()

  useGSAP(
    () => {
      const units = ref.current?.querySelectorAll<HTMLElement>('[data-unit]')
      if (!units?.length) return
      if (reduced) {
        gsap.set(units, { yPercent: 0, opacity: 1, rotateX: 0 })
        return
      }
      if (trigger === 'manual' && !play) {
        gsap.set(units, { yPercent: 115, opacity: 0, rotateX: -70 })
        return
      }
      gsap.fromTo(
        units,
        { yPercent: 115, opacity: 0, rotateX: -70 },
        {
          yPercent: 0,
          opacity: 1,
          rotateX: 0,
          duration: 1.25,
          delay,
          stagger: stagger ?? (split === 'chars' ? 0.035 : 0.06),
          ease: 'expo.out',
          clearProps: 'transform,opacity',
          scrollTrigger: trigger === 'scroll' ? { trigger: ref.current, start, once: true } : undefined,
        },
      )
    },
    { scope: ref, dependencies: [reduced, play, trigger] },
  )

  const words = text.split(' ')

  return (
    <Tag ref={ref} className={className} aria-label={text}>
      {words.map((word, wi) => (
        <span key={wi} aria-hidden="true" className="split-line inline-block! align-top" style={{ perspective: '600px' }}>
          {split === 'chars' ? (
            word.split('').map((ch, ci) => (
              <span key={ci} data-unit className={`split-char origin-bottom ${unitClassName}`}>
                {chrome ? <Chrome text={ch} /> : ch}
              </span>
            ))
          ) : (
            <span data-unit className={`split-word origin-bottom ${unitClassName}`}>
              {chrome ? <Chrome text={word} /> : word}
            </span>
          )}
          {wi < words.length - 1 && <span className="inline-block">&nbsp;</span>}
        </span>
      ))}
    </Tag>
  )
}
