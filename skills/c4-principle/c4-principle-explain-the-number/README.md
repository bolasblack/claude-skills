# c4-principle-explain-the-number

A hidden principle for a measured number (a speedup, regression, latency or eval result): write the decision before the run, find what limits the result, and rule out that it measured something other than the work.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle explain-the-number`). You can still run it yourself as `/c4-principle-explain-the-number` (Codex: `$c4-principle-explain-the-number`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-explain-the-number` skill](https://github.com/cursor/plugins/blob/b63c29ff846b972e26e88473919d9a2de5392224/pstack/skills/principle-explain-the-number/SKILL.md) (`pstack/skills/principle-explain-the-number/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `b63c29ff846b972e26e88473919d9a2de5392224`, the parent of `2f87c854fe3e2fcda44ca86b46ede35aad3c46b7`.

This is not upstream's HEAD (`bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a` when imported). Commit [`2f87c854`](https://github.com/cursor/plugins/commit/2f87c854fe3e2fcda44ca86b46ede35aad3c46b7) (#1249, "shorter skill texts, worker.md, and Opus-first routing capped at xhigh") removed rules from the principle: mapping the limiter to source, and the check that you skipped this principle (a run started without the result that would change a decision, evidence with no run count, spread or limiter, or time saved larger than the time the changed piece took). HEAD keeps writing the decision first, "why not double?", ruling out what else the number could measure, keeping the evidence with the number, and the eval questions. The version imported here is the last one with every rule upstream's largest version had: it holds every rule of the largest version (`23e4138`) plus "write the decision before you run", which `ab1f702` (#986) added. When upstream restores what was cut, this import switches to upstream's HEAD.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-explain-the-number`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged except as listed below.
- The link `[benchmark-checklist](../benchmark-checklist/SKILL.md)` becomes the plain skill name `` `benchmark-checklist` ``. That pstack skill is not in this collection, so the relative link would break, and the repository's skill check refuses a link to another skill's `SKILL.md`. The sentence still names the skill, which the agent uses when it is installed; upstream's is at [`pstack/skills/benchmark-checklist/`](https://github.com/cursor/plugins/tree/bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a/pstack/skills/benchmark-checklist).
- The link `[Prove It Works](../principle-prove-it-works/SKILL.md)` becomes its plain text, "Prove It Works". The link points at pstack's folder name, which this collection renames, and the repository's skill check refuses a link to another skill's `SKILL.md`; this collection holds that principle as `c4-principle-prove-it-works`, and the router loads it by this phrase.
- A change notice ends `SKILL.md`.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
