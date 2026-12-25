import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { useGSAP } from '@gsap/react'

gsap.registerPlugin(ScrollTrigger, useGSAP)
gsap.defaults({ ease: 'expo.out', duration: 1.1 })

/**
 * Where content starts to appear: once its top is 80px inside the screen. A share of the
 * screen's height would leave the lower part of tall screens blank while scrolling.
 */
export const REVEAL = 'top bottom-=80'

export { gsap, ScrollTrigger, useGSAP }
