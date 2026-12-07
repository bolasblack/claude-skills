# c4-principle-migrate-callers-then-delete-legacy-apis

A hidden principle for a new internal API that replaces an old one: inventory and migrate the callers and delete the old API in the same wave instead of keeping compatibility layers, when no external user depends on it.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle migrate-callers-then-delete-legacy-apis`). You can still run it yourself as `/c4-principle-migrate-callers-then-delete-legacy-apis` (Codex: `$c4-principle-migrate-callers-then-delete-legacy-apis`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-migrate-callers-then-delete-legacy-apis` skill](https://github.com/cursor/plugins/blob/e5136d82418d2db3165ea1050d17577cd618cc05/pstack/skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md) (`pstack/skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `e5136d82418d2db3165ea1050d17577cd618cc05`, the parent of `99743e9c151c8537cbbf1f98bb38f34ef3368453`.

This is not upstream's HEAD (`bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a` when imported). Commit [`99743e9c`](https://github.com/cursor/plugins/commit/99743e9c151c8537cbbf1f98bb38f34ef3368453) (#634, "cut marginal sections from four skills") removed the principle's core: its opening rule (migrate callers and remove the old API in the same refactor wave), the inventory-migrate-delete steps, the line on temporary adapters, and the closing reason. HEAD keeps only the test-update line and the "When this applies" list. The version imported here is the last complete one: it holds the rule, its steps, the conditions and the reason, and differs from the first version (`24bd6eb`) by one word. When upstream restores the rule, this import switches to upstream's HEAD.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-migrate-callers-then-delete-legacy-apis`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged.
- A change notice ends `SKILL.md`.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
