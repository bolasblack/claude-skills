# c4-principle-sequence-verifiable-units

A hidden principle for multi-step work and stacked commits: break the work into small units that each end in a checkable state, check each before the next, and order delivery so the sequence proves itself.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle sequence-verifiable-units`). You can still run it yourself as `/c4-principle-sequence-verifiable-units` (Codex: `$c4-principle-sequence-verifiable-units`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-sequence-verifiable-units` skill](https://github.com/cursor/plugins/blob/bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a/pstack/skills/principle-sequence-verifiable-units/SKILL.md) (`pstack/skills/principle-sequence-verifiable-units/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a`.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-sequence-verifiable-units`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged.
- A change notice ends `SKILL.md`.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
