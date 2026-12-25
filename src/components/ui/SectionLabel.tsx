type Props = { index?: string; children: string; className?: string }

/** Small mono eyebrow with a red marker, as used above every section title. */
export function SectionLabel({ index, children, className = '' }: Props) {
  return (
    <p className={`mono-label flex items-center gap-3 ${className}`}>
      <span className="inline-block h-1.5 w-1.5 rounded-full bg-ember shadow-[0_0_12px_2px_rgba(255,59,31,0.6)]" />
      {index && <span className="text-soft">{index}</span>}
      {index && <span className="h-px w-8 bg-white/20" />}
      <span>{children}</span>
    </p>
  )
}
