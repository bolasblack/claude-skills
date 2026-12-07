# c4-principle-never-block-on-the-human

A hidden principle for reversible work: proceed, then present the result and let the human correct course afterwards; irreversible actions still need confirmation.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle never-block-on-the-human`). You can still run it yourself as `/c4-principle-never-block-on-the-human` (Codex: `$c4-principle-never-block-on-the-human`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-never-block-on-the-human` skill](https://github.com/cursor/plugins/blob/bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a/pstack/skills/principle-never-block-on-the-human/SKILL.md) (`pstack/skills/principle-never-block-on-the-human/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a`.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-never-block-on-the-human`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged.
- A change notice ends `SKILL.md`.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
