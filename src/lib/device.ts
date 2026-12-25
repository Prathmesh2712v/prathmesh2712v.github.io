import { useSyncExternalStore } from 'react'

/*
 * Decides how much visual work this device gets.
 *   high  everything
 *   low   native scrolling, flat marquee, 1x canvases
 *   min   as low, and no WebGL (software renderer, or measured slow)
 * Starts from hardware hints; watchFrameRate() steps down if frames are slow.
 */
export type Tier = 'high' | 'low' | 'min'

const ORDER: Tier[] = ['high', 'low', 'min']

function softwareGL(): boolean {
  try {
    const gl = document.createElement('canvas').getContext('webgl')
    if (!gl) return true
    const info = gl.getExtension('WEBGL_debug_renderer_info')
    const name = String(gl.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : gl.RENDERER))
    gl.getExtension('WEBGL_lose_context')?.loseContext()
    return /swiftshader|llvmpipe|softpipe|software|basic render/i.test(name)
  } catch {
    return true
  }
}

function detect(): Tier {
  // ?perf=high|low|min forces a tier, for testing
  const forced = new URLSearchParams(location.search).get('perf') as Tier | null
  if (forced && ORDER.includes(forced)) return forced
  const nav = navigator as Navigator & { deviceMemory?: number; connection?: { saveData?: boolean } }
  if (nav.connection?.saveData || softwareGL()) return 'min'
  if ((nav.hardwareConcurrency || 8) <= 4 || (nav.deviceMemory ?? 8) <= 4) return 'low'
  return 'high'
}

let tier: Tier = detect()
const listeners = new Set<() => void>()

export const getTier = () => tier

export function useTier(): Tier {
  return useSyncExternalStore(
    (cb) => {
      listeners.add(cb)
      return () => listeners.delete(cb)
    },
    () => tier,
  )
}

/** Samples frame times for a few seconds; steps down one tier if the page can't hold ~40 fps. */
export function watchFrameRate() {
  let raf = 0
  let last = 0
  let frames: number[] = []
  let windows = 0
  const tick = (now: number) => {
    // gaps over 500ms mean the tab was hidden, not slow
    if (last && now - last < 500) frames.push(now - last)
    last = now
    if (frames.length >= 90) {
      const median = frames.sort((a, b) => a - b)[45]
      frames = []
      windows++
      if (median > 25 && tier !== 'min') {
        tier = ORDER[ORDER.indexOf(tier) + 1]
        listeners.forEach((l) => l())
      }
      if (windows >= 8 || tier === 'min') return
    }
    raf = requestAnimationFrame(tick)
  }
  raf = requestAnimationFrame(tick)
  return () => cancelAnimationFrame(raf)
}
