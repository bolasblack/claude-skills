# c4-principle-experience-first

A hidden principle for product, UX and feature-scope tradeoffs: choose the experience of whoever consumes the work over implementation convenience, and ship fewer polished features over more rough ones.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle experience-first`). You can still run it yourself as `/c4-principle-experience-first` (Codex: `$c4-principle-experience-first`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-experience-first` skill](https://github.com/cursor/plugins/blob/bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a/pstack/skills/principle-experience-first/SKILL.md) (`pstack/skills/principle-experience-first/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a`.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-experience-first`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged.
- A change notice ends `SKILL.md`.

References kept as upstream wrote them:

- "Foundational thinking" in its last paragraph names pstack's `principle-foundational-thinking`, which is not imported. The sentence is kept as upstream wrote it: it is plain text, not a link or a load instruction, and it reads as the idea it names.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
