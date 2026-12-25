import { Fragment, type HTMLAttributes } from 'react'

type Props = { text: string; className?: string } & Omit<HTMLAttributes<HTMLSpanElement>, 'children'>

/** Chrome display text with a filter-free extrusion layer. */
export function Chrome({ text, className = '', ...rest }: Props) {
  const words = text.split(' ')
  if (words.length === 1) {
    return (
      <span className={`chrome-3d ${className}`} data-text={text} {...rest}>
        <span className="chrome">{text}</span>
      </span>
    )
  }
  // Every word carries its own two layers. With one pair for the whole text, Firefox
  // wraps the front layer but not the extrusion, and the last word shows twice.
  return (
    <span className={`font-display font-extrabold tracking-[-0.035em] ${className}`} {...rest}>
      {words.map((word, i) => (
        <Fragment key={i}>
          {i > 0 && ' '}
          <Chrome text={word} />
        </Fragment>
      ))}
    </span>
  )
}
