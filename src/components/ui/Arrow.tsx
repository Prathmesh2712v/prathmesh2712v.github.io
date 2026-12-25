export function Arrow({ className = '' }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path d="M6 6l12 12M18 8v10H8" stroke="currentColor" strokeWidth="2.2" strokeLinecap="square" />
    </svg>
  )
}
