/** Canvas font string for the heavy display face. */
export const displayFont = (size: number) => `800 ${size}px 'Outfit Variable', sans-serif`

/** Width of a word and the left edge of each letter, in em, kerning and tracking included. */
export function wordLayout(word: string, tracking: number) {
  const ctx = document.createElement('canvas').getContext('2d')
  if (ctx) ctx.font = displayFont(100)
  const measure = (s: string) => (ctx ? ctx.measureText(s).width / 100 : s.length * 0.7)
  const letters = word.split('')
  const first = ctx?.measureText(letters[0])
  const last = ctx?.measureText(letters[letters.length - 1])
  // empty space before the first and after the last letter
  const sides = first && last ? (last.width - last.actualBoundingBoxRight - first.actualBoundingBoxLeft) / 100 : 0
  const width = measure(word) + letters.length * tracking
  return {
    width,
    /** Width of the visible letters alone. */
    ink: width - sides - tracking,
    letters: letters.map((ch, i) => ({ ch, x: measure(word.slice(0, i + 1)) - measure(ch) + i * tracking })),
  }
}
export type WordLayout = ReturnType<typeof wordLayout>
