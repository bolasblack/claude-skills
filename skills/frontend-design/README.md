# Frontend Design Skill

A Claude Code skill for creating distinctive, production-grade frontend interfaces with high design quality.

## Features

- **Design Thinking** — Bold aesthetic direction with intentional choices
- **Typography** — Distinctive, characterful font selections over generic defaults
- **Color & Theme** — Cohesive palettes with dominant colors and sharp accents
- **Spacing System** — 4pt/8pt grid for consistent rhythm
- **Responsive Design** — Mobile, tablet, and desktop support
- **Motion** — CSS animations, micro-interactions, scroll-triggered effects
- **Spatial Composition** — Asymmetry, overlap, grid-breaking layouts
- **Communication** — Plain-text wireframes for layout, a one-line notation for animations

## Usage

The skill activates when you mention:

- "Build a landing page"
- "Create a dashboard"
- "Design a React component"
- "Style this UI"

## Source

Adapted from Anthropic's [`frontend-design`](https://github.com/anthropics/skills/tree/00756142ab04c82a447693cf373c4e0c554d1005/skills/frontend-design) skill in `anthropics/skills` at `0075614`, with the rewording proposed by Justin Wetch in [anthropics/skills#210](https://github.com/anthropics/skills/pull/210) (commit `70f9ae7`; background in [Teaching Claude to Design Better](https://www.justinwetch.com/blog/improvingclaudefrontend)).

This version changes the upstream skill as follows:

- It takes the wording of #210 throughout: the tone list, the CRITICAL line, the output qualities, typography, color, spatial composition, backgrounds, the overused defaults and their INSTEAD line, the paragraph on varying designs, the implementation note and the closing reminder.
- It adds the Spacing System and Responsive Design guidelines, puts the overused defaults under their own "Avoid These" heading and the implementation note under an Implementation heading, and adds the Communicating with Users section: plain-text wireframes for layout and a one-line notation for animation.
- It shortens the description's trigger wording and adds `allowed-tools`.

The upstream repository uses the Apache License 2.0; a copy is included in [LICENSE.txt](LICENSE.txt).

The idea of sketching layouts as text wireframes and writing animations in a compact notation was inspired by [superdesigndev/superdesign](https://github.com/superdesigndev/superdesign). No text or examples are taken from it.
