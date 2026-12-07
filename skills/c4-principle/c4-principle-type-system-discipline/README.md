# c4-principle-type-system-discipline

A hidden principle for designing types and signatures: make illegal states unrepresentable, build types as constructions, brand semantic primitives, parse external data at the boundary, refuse to lie to the compiler, exhaust variants, derive types from authoritative schemas, and strengthen a type only where partiality appears.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle type-system-discipline`). You can still run it yourself as `/c4-principle-type-system-discipline` (Codex: `$c4-principle-type-system-discipline`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-type-system-discipline` skill](https://github.com/cursor/plugins/blob/e5136d82418d2db3165ea1050d17577cd618cc05/pstack/skills/principle-type-system-discipline/SKILL.md) (`pstack/skills/principle-type-system-discipline/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `e5136d82418d2db3165ea1050d17577cd618cc05`, the parent of `99743e9c151c8537cbbf1f98bb38f34ef3368453`.

This is not upstream's HEAD (`bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a` when imported). Commit [`99743e9c`](https://github.com/cursor/plugins/commit/99743e9c151c8537cbbf1f98bb38f34ef3368453) (#634, "cut marginal sections from four skills") removed five of the principle's eight rules: make illegal states unrepresentable, types are constructions rather than restrictions, don't lie to the type system, exhaustive matching is the compiler's job, and strengthen a type only where partiality appears. HEAD keeps the other three (brand semantic primitives, parse external data at the boundary, derive types from authoritative schemas), which `2f87c85` (#1249) later shortened, while its description still promises illegal states made unrepresentable and exhausted variants. The version imported here is the last complete one: it holds all eight rules, each with its example, and the description that names them. When upstream restores what was cut, this import switches to upstream's HEAD.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-type-system-discipline`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged.
- A change notice ends `SKILL.md`.

References kept as upstream wrote them:

- It names the `typescript-best-practices` skill, a pstack skill that is not in this collection. The name is kept as upstream wrote it: it is plain text, not a link, so nothing breaks, and the agent uses that skill when it is installed.
- It names the **boundary-discipline** and **encode-lessons-in-structure** principle skills by their pstack names. Both are in this collection, and the router accepts the bare name, so both mentions are kept.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
