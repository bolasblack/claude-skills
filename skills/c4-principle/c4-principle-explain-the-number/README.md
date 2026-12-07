# c4-principle-explain-the-number

A hidden principle for a measured number (a speedup, regression, latency or eval result): write the decision before the run, find what limits the result, and rule out that it measured something other than the work.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle explain-the-number`). You can still run it yourself as `/c4-principle-explain-the-number` (Codex: `$c4-principle-explain-the-number`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-explain-the-number` skill](https://github.com/cursor/plugins/blob/bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a/pstack/skills/principle-explain-the-number/SKILL.md) (`pstack/skills/principle-explain-the-number/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a`.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-explain-the-number`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged except as listed below.
- The link `[benchmark-checklist](../benchmark-checklist/SKILL.md)` becomes the plain skill name `` `benchmark-checklist` ``. That pstack skill is not in this collection, so the relative link would break, and the repository's skill check refuses a link to another skill's `SKILL.md`. The sentence still names the skill, which the agent uses when it is installed; upstream's is at [`pstack/skills/benchmark-checklist/`](https://github.com/cursor/plugins/tree/bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a/pstack/skills/benchmark-checklist).
- A change notice ends `SKILL.md`.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
