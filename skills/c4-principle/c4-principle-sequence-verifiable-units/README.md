# c4-principle-sequence-verifiable-units

A hidden principle for multi-step work and stacked commits: break the work into small units that each end in a checkable state, check each before the next, and order delivery so the sequence proves itself.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle sequence-verifiable-units`). You can still run it yourself as `/c4-principle-sequence-verifiable-units` (Codex: `$c4-principle-sequence-verifiable-units`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-sequence-verifiable-units` skill](https://github.com/cursor/plugins/blob/b63c29ff846b972e26e88473919d9a2de5392224/pstack/skills/principle-sequence-verifiable-units/SKILL.md) (`pstack/skills/principle-sequence-verifiable-units/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `b63c29ff846b972e26e88473919d9a2de5392224`, the parent of `2f87c854fe3e2fcda44ca86b46ede35aad3c46b7`.

This is not upstream's HEAD (`bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a` when imported). Commit [`2f87c854`](https://github.com/cursor/plugins/commit/2f87c854fe3e2fcda44ca86b46ede35aad3c46b7) (#1249, "shorter skill texts, worker.md, and Opus-first routing capped at xhigh") removed rules from the principle: "rebase onto clean trunk first so every check measures against the real baseline", with the reasoning and the delivery examples. HEAD keeps the unit bracket, the per-unit check under a tool, and the delivery order. The version imported here is the last one with every rule upstream's largest version had: it holds every rule of the largest version (`27daaa3`); the earlier edits dropped the restated Pattern list and reasoning. When upstream restores what was cut, this import switches to upstream's HEAD.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-sequence-verifiable-units`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged.
- A change notice ends `SKILL.md`.

References kept as upstream wrote them:

- It names the **prove-it-works** and **build-the-lever** principle skills by their pstack names. Both are in this collection, and the router accepts the bare name, so both mentions are kept.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
