# c4-principle-prove-it-works

A hidden principle for declaring work done: check the real artifact (run the feature, read the actual value, inspect the diff), not a proxy or a self-report, and script the check when you can.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle prove-it-works`). You can still run it yourself as `/c4-principle-prove-it-works` (Codex: `$c4-principle-prove-it-works`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-prove-it-works` skill](https://github.com/cursor/plugins/blob/b42effe0aa50f59c693d7e2924714e015e00bf7c/pstack/skills/principle-prove-it-works/SKILL.md) (`pstack/skills/principle-prove-it-works/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `b42effe0aa50f59c693d7e2924714e015e00bf7c`, the parent of `b0b9c7a0baf8b6aa1d00bf77d4101e577d4ba411`.

This is not upstream's HEAD (`bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a` when imported). Commit [`b0b9c7a0`](https://github.com/cursor/plugins/commit/b0b9c7a0baf8b6aa1d00bf77d4101e577d4ba411) (#419, "cut 19 more instructions Opus 5.5 does not need") removed rules from the principle: the checks for code and features (building is necessary but not sufficient; run the actual feature path; check that data flows from input to output; test an integration's full communication path end to end) and the rule for delegated work (inspect the artifact, such as the diff, the files or the runtime behavior, not the delegate's summary); `2f87c85` (#1249) later also dropped checking process liveness directly. HEAD keeps checking the real thing over a proxy, reading the actual value, suspecting the observation method first, and scripting the check. The version imported here is the last one with every rule upstream's largest version had: it holds every rule of the largest version (`35f3392`); `70b2dc8` dropped only the opening question, which the description still carries, and a line of reasoning. When upstream restores what was cut, this import switches to upstream's HEAD.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-prove-it-works`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged.
- A change notice ends `SKILL.md`.

References kept as upstream wrote them:

- It names pstack's **show-me-your-work** skill, which is not in this collection, as the way to commit a verification trail. The name is kept as upstream wrote it: it is plain text, not a link, so nothing breaks, and the rule it illustrates (commit the trail only when it must be auditable) stands without the skill.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
