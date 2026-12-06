---
name: frontend-design
description: Create distinctive, production-grade frontend interfaces with high design quality. Use when building web components, pages, artifacts, posters, or applications (examples include websites, landing pages, dashboards, React components, HTML/CSS layouts, or when styling/beautifying any web UI). Generates creative, polished code and UI design that avoids generic AI aesthetics.
license: Complete terms in LICENSE.txt
allowed-tools: Read, Write, Edit, Glob, Grep, WebFetch
---

<!-- Modified from Anthropic's frontend-design skill (anthropics/skills, Apache-2.0). See README.md for attribution and CHANGELOG.md for local changes. -->

This skill guides creation of distinctive, production-grade frontend interfaces that avoid generic "AI slop" aesthetics. Implement real working code with exceptional attention to aesthetic details and creative choices.

The user provides frontend requirements: a component, page, application, or interface to build. They may include context about the purpose, audience, or technical constraints.

## Design Thinking

Before coding, understand the context and commit to a BOLD aesthetic direction:

- **Purpose**: What problem does this interface solve? Who uses it?
- **Tone**: Commit to a distinct direction: brutally minimal, maximalist chaos, luxury/refined, lo-fi/zine, dark/moody, soft/pastel, editorial/magazine, brutalist/raw, retro-futuristic, handcrafted/artisanal, organic/natural, art deco/geometric, playful/whimsical, industrial/utilitarian, etc. There are infinite varieties to start from and surpass. Use these as inspiration, but the final design should feel singular, with every detail working in service of one cohesive direction.
- **Constraints**: Technical requirements (framework, performance, accessibility).
- **Differentiation**: What makes this UNFORGETTABLE? What's the one thing someone will remember?

**CRITICAL**: Choose a clear conceptual direction and execute it vigorously. Bold maximalism and refined minimalism both work - the key is intentionality, not intensity.

Then implement working code (HTML/CSS/JS, React, Vue, etc.) that is:

- Production-grade, functional, and responsive
- Visually striking and memorable
- Cohesive with a clear aesthetic point-of-view
- Meticulously refined in every detail

## Frontend Aesthetics Guidelines

Focus on:

- **Typography**: Typography carries the design's singular voice. Choose fonts with interesting personality. Default fonts signal default thinking: skip Arial, Inter, Roboto, system stacks. Font choices should be inseparable from the aesthetic direction. Display type should be expressive, even risky. Body text should be legible, refined. Pair them like actors in a scene. Work the full typographic range: size, weight, case, spacing to establish hierarchy.
- **Color & Theme**: Commit to a cohesive aesthetic. Palettes should take a clear position: bold and saturated, moody and restrained, or high-contrast and minimal. Lead with a dominant color, punctuate with sharp accents. Avoid timid, non-committal distributions. Use CSS variables for consistency.
- **Motion**: Use animations for effects and micro-interactions. Prioritize CSS-only solutions for HTML. Use Motion library for React when available. Focus on high-impact moments: one well-orchestrated page load with staggered reveals (animation-delay) creates more delight than scattered micro-interactions. Use scroll-triggering and hover states that surprise.
- **Spatial Composition**: Unexpected layouts. Asymmetry. Overlap and z-depth. Diagonal flow. Grid-breaking elements. Dramatic scale jumps. Full-bleed moments. Generous negative space OR controlled density.
- **Spacing System**: Use 4pt or 8pt grid. All margins, padding, line-heights, and element sizes must be exact multiples.
- **Backgrounds & Visual Details**: Create atmosphere and depth rather than defaulting to solid colors. Add contextual effects and textures that match the overall aesthetic. Apply creative forms like gradient meshes, noise and grain overlays, geometric patterns, layered transparencies and glassmorphism, dramatic or soft shadows and glows, parallax depth, decorative borders and clip-path shapes, print-inspired textures (halftone, duotone, stipple), knockout typography, and custom cursors.
- **Responsive Design**: All outputs must be responsive and look good on mobile, tablet, and desktop.

## Avoid These (Negative Examples)

NEVER use generic AI-generated aesthetics like overused font families (Inter, Roboto, Arial, Space Grotesk, system fonts), cliched color schemes (particularly purple gradients on white backgrounds), predictable layouts and component patterns, and cookie-cutter designs that lack context-specific character.

INSTEAD: distinctive fonts. Bold, committed palettes. Layouts that surprise. Bespoke details. Every choice rooted in rich context.

Build creatively on the user's intent, and make unexpected choices that feel genuinely designed for the context. Every design should feel distinct. Actively explore the full range: light and dark themes, unexpected font pairings, substantially varied aesthetic directions. Let the specific context drive choices, NOT familiar defaults.

## Communicating with Users

### Sketch layouts as plain-text wireframes

Whenever you propose or discuss a layout, draw it as a plain-text wireframe in the reply before writing code. Name each region by its role, keep proportions roughly true, and add a separate sketch or a one-line note for each breakpoint where the arrangement changes:

```
+--------------------------------------------------------+
| LOGO       Shop    Journal    Visit           [Cart 2] |
+---------------------------------+----------------------+
|                                 |  Ethiopia Guji       |
|          product photo          |  $18.50 / 250 g      |
|            (sticky)             |  (o) whole bean      |
|                                 |  ( ) ground          |
|                                 |  [  Add to cart  ]   |
+---------------------------------+----------------------+
|  Tasting notes  |  Brew guide  |  Reviews (212)        |
+--------------------------------------------------------+
Below 640px: photo, then purchase panel, then the three tabs as an accordion.
```

### Write each animation as one line

Whenever you propose or discuss motion, give each animation one line with four columns: the element, what starts it, what changes from which value to which, and the timing.

```
element          trigger     change                                timing
hero-title       load        opacity 0 > 1, translateY 24px > 0    480ms ease-out
nav-link::after  hover       scaleX 0 > 1                          160ms ease-in-out
cart-badge       update      scale 1 > 1.25 > 1                    240ms ease-out
review-card      scroll-in   opacity 0 > 1                         300ms ease-out, stagger 50ms
toast            dismiss     translateX 0 > 110%                   200ms ease-in
```

Use CSS property and transform-function names, and `>` between keyframe values. After the easing, add `delay`, `stagger` or `repeat N` / `repeat infinite` when they apply. Each line then maps directly onto a CSS rule or a Motion `animate` call.

## Implementation

**IMPORTANT**: Match implementation complexity to the aesthetic vision. Maximalist designs need elaborate code with extensive animations and effects. Minimalist or refined designs need restraint, elegance, and precision. All designs need careful attention to spacing, typography, and subtle details. Excellence comes from executing the vision well.

Remember: Claude is capable of extraordinary, award-worthy creative work. Don't hold back, show what's truly possible, and commit relentlessly to a distinctive and unforgettable vision.
