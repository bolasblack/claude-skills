# c4-principle-never-block-on-the-human

A hidden principle for reversible work: proceed, then present the result and let the human correct course afterwards; irreversible actions still need confirmation.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle never-block-on-the-human`). You can still run it yourself as `/c4-principle-never-block-on-the-human` (Codex: `$c4-principle-never-block-on-the-human`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-never-block-on-the-human` skill](https://github.com/cursor/plugins/blob/b42effe0aa50f59c693d7e2924714e015e00bf7c/pstack/skills/principle-never-block-on-the-human/SKILL.md) (`pstack/skills/principle-never-block-on-the-human/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `b42effe0aa50f59c693d7e2924714e015e00bf7c`, the parent of `b0b9c7a0baf8b6aa1d00bf77d4101e577d4ba411`.

This is not upstream's HEAD (`bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a` when imported). Commit [`b0b9c7a0`](https://github.com/cursor/plugins/commit/b0b9c7a0baf8b6aa1d00bf77d4101e577d4ba411) (#419, "cut 19 more instructions Opus 5.5 does not need") removed rules from the principle: "reserve questions for genuine ambiguity: ask only when you cannot infer intent from context" and "supervision is async: design workflows for review-after-the-fact". HEAD keeps proceed-then-present, self-healing and the boundaries, and `00b14f1` (#538) later dropped the description's summary of the rule. The version imported here is the last one with every rule upstream's largest version had: it holds every rule of the largest version (`24bd6eb`); the later edits dropped only reasoning ("code is cheap, attention is scarce") and wording. When upstream restores what was cut, this import switches to upstream's HEAD.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-never-block-on-the-human`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged.
- A change notice ends `SKILL.md`.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
