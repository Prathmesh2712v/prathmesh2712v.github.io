import type { ReactNode } from 'react'

/** Line drawings keyed by the names in `hobbies` (data/profile.ts). */
const shapes: Record<string, ReactNode> = {
  Cricket: (
    <>
      <g transform="rotate(45 16 16)">
        <path d="M16 9V1.5" />
        <rect x="12.4" y="9" width="7.2" height="19" rx="2.2" />
      </g>
      <circle cx="25" cy="25" r="3" />
    </>
  ),
  Reading: (
    <>
      <path d="M16 9c-3-2.4-7-3-12-3v18c5 0 9 .6 12 3 3-2.4 7-3 12-3V6c-5 0-9 .6-12 3z" />
      <path d="M16 9v18" />
    </>
  ),
  Travelling: (
    <>
      <path d="M28 4 3.5 13.5l9 4 4 9z" />
      <path d="M28 4 12.5 17.5" />
    </>
  ),
  Gym: <path d="M10 16h12M7 9.5v13M10 7.5v17M22 7.5v17M25 9.5v13M4 13.5v5M28 13.5v5" />,
}

/** Draws nothing for a hobby without a drawing, so the list can be edited freely. */
export function HobbyIcon({ name, className = '' }: { name: string; className?: string }) {
  if (!shapes[name]) return null
  return (
    <svg
      viewBox="0 0 32 32"
      className={className}
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {shapes[name]}
    </svg>
  )
}
