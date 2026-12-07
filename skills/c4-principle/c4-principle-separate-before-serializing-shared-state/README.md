# c4-principle-separate-before-serializing-shared-state

A hidden principle for concurrent writers to one file, branch, key or object: give each actor its own state first, and serialize structurally only when one shared writer is a real invariant.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle separate-before-serializing-shared-state`). You can still run it yourself as `/c4-principle-separate-before-serializing-shared-state` (Codex: `$c4-principle-separate-before-serializing-shared-state`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-separate-before-serializing-shared-state` skill](https://github.com/cursor/plugins/blob/bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a/pstack/skills/principle-separate-before-serializing-shared-state/SKILL.md) (`pstack/skills/principle-separate-before-serializing-shared-state/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a`.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-separate-before-serializing-shared-state`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged.
- A change notice ends `SKILL.md`.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
