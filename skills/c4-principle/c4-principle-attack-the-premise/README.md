# c4-principle-attack-the-premise

A hidden principle for when two or more fixes that share one premise have failed the same gate: write the premise down and test it directly before writing another fix that assumes it.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle attack-the-premise`). You can still run it yourself as `/c4-principle-attack-the-premise` (Codex: `$c4-principle-attack-the-premise`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-attack-the-premise` skill](https://github.com/cursor/plugins/blob/b63c29ff846b972e26e88473919d9a2de5392224/pstack/skills/principle-attack-the-premise/SKILL.md) (`pstack/skills/principle-attack-the-premise/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `b63c29ff846b972e26e88473919d9a2de5392224`, the parent of `2f87c854fe3e2fcda44ca86b46ede35aad3c46b7`.

This is not upstream's HEAD (`bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a` when imported). Commit [`2f87c854`](https://github.com/cursor/plugins/commit/2f87c854fe3e2fcda44ca86b46ede35aad3c46b7) (#1249, "shorter skill texts, worker.md, and Opus-first routing capped at xhigh") removed rules from the principle: making the premise check rerunnable and, when the evidence confirms the premise, asking the next "why" because the earlier fixes may have treated a consequence instead of the cause. HEAD keeps writing the premise down, testing it through the distribution of failures, looking for what the failures share, removing the condition, and the stop rule. The version imported here is the last one with every rule upstream's largest version had: this is the largest version itself. When upstream restores what was cut, this import switches to upstream's HEAD.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-attack-the-premise`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged except as listed below.
- The link `[Build the Lever](../principle-build-the-lever/SKILL.md)` becomes its plain text, "Build the Lever". The link points at pstack's folder name, which this collection renames, and the repository's skill check refuses a link to another skill's `SKILL.md`; this collection holds that principle as `c4-principle-build-the-lever`, and the router loads it by this phrase.
- The link `[Fix Root Causes](../principle-fix-root-causes/SKILL.md)` becomes its plain text, "Fix Root Causes". The link points at pstack's folder name, which this collection renames, and the repository's skill check refuses a link to another skill's `SKILL.md`; this collection holds that principle as `c4-principle-fix-root-causes`, and the router loads it by this phrase.
- The link `[Laziness Protocol](../principle-laziness-protocol/SKILL.md)` becomes its plain text, "Laziness Protocol". That pstack principle is not in this collection, so the link would break; the name still says which idea is meant.
- The link `[Redesign from First Principles](../principle-redesign-from-first-principles/SKILL.md)` becomes its plain text, "Redesign from First Principles". The link points at pstack's folder name, which this collection renames, and the repository's skill check refuses a link to another skill's `SKILL.md`; this collection holds that principle as `c4-principle-redesign-from-first-principles`, and the router loads it by this phrase.
- A change notice ends `SKILL.md`.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
