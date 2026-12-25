/*
 * Places the hero: first name at the back, photo in front of it, its lower end
 * fading out near the bottom. All values are CSS pixels.
 */
const MARGIN = 20 // the page's side margin on phones
const HAIR = 0.08 // empty space above the hair, as a fraction of the photo's height
export const CAP = 0.7 // Outfit cap height, in em

/** Texts sit in the bottom corners, beside the photo. Matches the `wide` variant in index.css. */
export const WIDE = '(min-width: 1024px), (orientation: landscape) and (max-height: 600px)'

type Input = {
  /** Size of the hero. */
  w: number
  h: number
  wide: boolean
  /** Top of the role text at the bottom of the hero. */
  textTop: number
  /** Width of the name, in em, and of its visible letters alone. */
  nameEm: number
  inkEm: number
  natW: number
  natH: number
}

export type HeroLayout = {
  photo: { left: number; top: number; width: number; height: number }
  name: { size: number; capTop: number; baseline: number }
}

export function heroLayout({ w, h, wide, textTop, nameEm, inkEm, natW, natH }: Input): HeroLayout {
  const landscape = w > h
  // Phones have little width: there the letters run from margin to margin.
  const phone = !wide && w < 600
  const size = phone ? (w - MARGIN * 2) / inkEm : (w * (landscape ? 0.68 : 0.82)) / nameEm
  const cap = size * CAP
  // On portrait screens the head covers several letters, so more of the name shows above it.
  const above = cap * (landscape ? 0.45 : 0.68)
  const minTop = wide ? (h < 600 ? 84 : 98) : 124

  // On narrow screens the photo ends at the role text, its faded tail just behind it.
  const floor = wide ? h : textTop
  const tail = wide ? 0 : 0.1
  const visible = 1 - tail - HAIR

  // The photo's native size keeps it sharp. Tall wide screens (tablets, phones showing the desktop
  // site) may enlarge it by up to half, or it gets lost. Never wider than the screen.
  const enlarge = !wide && w >= 600 ? 1 + Math.min(0.5, Math.max(0, h / w - 1.3)) : 1
  const room = (floor - minTop - above) / visible
  const height = Math.round(Math.max(0, Math.min(natH * enlarge, (w * 0.92 * natH) / natW, room)))
  const width = (height * natW) / natH
  // Space to spare: centre the group on tablets and on phones showing the desktop site, else lift it a little.
  const spare = Math.max(0, floor - minTop - above - height * visible)
  const lift = !wide && w >= 600 ? spare * 0.5 : Math.min(spare * 0.35, floor * 0.1)
  // Whole pixels keep the photo sharp.
  const top = Math.round(floor + tail * height - height - lift)
  const capTop = top + HAIR * height - above
  return {
    photo: { left: Math.round((w - width) / 2), top, width, height },
    name: { size, capTop, baseline: capTop + cap },
  }
}
