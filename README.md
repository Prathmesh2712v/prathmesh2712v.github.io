# Prathmesh Shinde — Portfolio

Live at https://prathmesh2712v.github.io/

React + Vite + TypeScript, Tailwind CSS v4, GSAP + ScrollTrigger, Lenis, Three.js / React Three Fiber / Drei.

```bash
npm install
npm run dev       # http://localhost:5173
npm run build     # type-check + production build into dist/
npm run preview
```

## Structure

```
src/
  data/          profile.ts, capabilities.ts, projects.ts  ← all copy lives here (from the résumé)
  lib/           gsap.ts (plugin setup), smoothScroll.tsx (Lenis ↔ ScrollTrigger), breakout.ts (arcade engine), webgl.ts,
                 device.ts (performance tiers), heroLayout.ts (hero name and photo placement), displayText.ts (letter positions),
                 dust.ts (hero dissolves into dust that forms the Intro title)
  hooks/         useMediaQuery (reduced motion / touch / mobile), useInView (pauses canvases offscreen)
  components/
    layout/      Loader (dot → P → PRATHMESH), Nav, Footer
    ui/          RevealText, SectionLabel, HobbyIcon, Marquee, Arrow, ProjectVisual, ParticlePortrait, BackName (first name behind the photo), WebGLBoundary
  three/         CoreObject (about)
  sections/      Opening (pins Hero and Intro and runs the dust transition), Hero, Intro, Capabilities, Featured, Arcade, Projects, About, Contact
public/media/    portrait.webp, portrait-650.webp, portrait-1086.webp (the profile photo without its background, 433, 650 and 1086 px wide; the browser picks one by screen, so phones stay sharp), résumé PDF, projects/ (project pictures, 640 and 1280 px wide)
tools/pictures/  3D scenes and render script for the project pictures (not part of the site build)
```

## Placeholders to fill in

- `src/data/profile.ts`: LinkedIn URL. The icon stays hidden until the real address is set and `placeholder: true` is removed.

## Publishing

Every push to `main` builds the site and publishes it on GitHub Pages (`.github/workflows/deploy.yml`).

## Project pictures

The project pictures are 3D renders made with Blender. They look like photos, but every screen, person, device and room in them is modelled or invented, and all data on the screens is sample data. The site labels them that way.

To replace one with your own picture, save `<name>-640.webp`, `<name>-1280.webp` and `<name>-1600.webp` (20:13) in `public/media/projects/`, set `image: '<name>'` in `src/data/projects.ts`, and remove the caption in `ProjectVisual.tsx` if it no longer applies.

To render them again (needs Blender 4.5, python3 with Pillow, playwright-core and a Chromium binary):

```bash
BLENDER=<path to blender> PLAYWRIGHT=<folder containing node_modules/playwright-core> CHROME=<path to chrome> tools/pictures/make.sh [name...]
```

The sample app screens are in `tools/pictures/screens.html`, one 3D scene per picture in `scene_<name>.py`. The first run downloads the models, materials and light sources into `tools/pictures/work`, which is not part of the repository:

- furniture, plants, soil, materials and light sources: [Poly Haven](https://polyhaven.com), public domain (CC0)
- people: [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox), invented characters, MIT licence

## Performance tiers

`src/lib/device.ts` picks `high`, `low` or `min` from hardware hints and steps down if frames are slow. `low` uses native scrolling and 1x canvases; `min` also skips WebGL. Force one with `?perf=high|low|min`. Judge speed on `npm run build && npm run preview`, not on the dev server.

## Spacing

All sections share two utilities in `src/index.css`: `section-top` and `section-end`. Change them there to loosen or tighten the whole page. Content starts to appear at `REVEAL` (`src/lib/gsap.ts`), 80px inside the screen.

## Hero transition

On scroll the name and photo break into dust, which flies across and writes the "Intro" title. Scrolling back reverses it.

- Turn it off: set `DUST_SCENE = false` in `src/sections/Opening.tsx`. The hero then scrolls away normally. Add `?plain` to the address to compare without changing code.
- Length in screens: `LENGTH` in the same file. Timing, direction and look: the constants at the top of `src/lib/dust.ts`.
- It is drawn on a 2D canvas by the processor, so it works without a graphics card. It is timed once while the visitor looks at the hero, and slow devices get fewer grains.

## Behaviour notes

- Three.js is lazy-loaded; canvases stop rendering when offscreen.
- `prefers-reduced-motion`: no Lenis, no intro sequence, no dust transition, static portrait, no autoplay in the arcade.
- No WebGL: an SVG stand-in for the 3D core.
- The contact form sends through [Web3Forms](https://web3forms.com), which forwards each message to the inbox behind `formKey` in `src/data/profile.ts`. The key is meant to be public. With an empty key, the form opens Gmail with the message filled in.
