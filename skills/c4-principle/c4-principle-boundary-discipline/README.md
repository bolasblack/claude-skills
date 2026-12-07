# c4-principle-boundary-discipline

A hidden principle for validation, error handling and framework adapters: guard where data crosses a system boundary, trust the types inside, and keep business logic in pure functions behind a thin shell.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle boundary-discipline`). You can still run it yourself as `/c4-principle-boundary-discipline` (Codex: `$c4-principle-boundary-discipline`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-boundary-discipline` skill](https://github.com/cursor/plugins/blob/b63c29ff846b972e26e88473919d9a2de5392224/pstack/skills/principle-boundary-discipline/SKILL.md) (`pstack/skills/principle-boundary-discipline/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `b63c29ff846b972e26e88473919d9a2de5392224`, the parent of `2f87c854fe3e2fcda44ca86b46ede35aad3c46b7`.

This is not upstream's HEAD (`bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a` when imported). Commit [`2f87c854`](https://github.com/cursor/plugins/commit/2f87c854fe3e2fcda44ca86b46ede35aad3c46b7) (#1249, "shorter skill texts, worker.md, and Opus-first routing capped at xhigh") removed rules from the principle: "keep general-purpose mechanism inside and special-purpose policy at the edge", with the reasoning and the pure-function applications (parse functions, prompt construction, scoring). HEAD keeps validating at the boundary, trusting types inside, parsing into domain types, keeping wire types off the public surface, pure business logic, and the two tests. The version imported here is the last one with every rule upstream's largest version had: it holds every rule of the largest version (`45c66fd`); the edits between them dropped one sentence of reasoning. When upstream restores what was cut, this import switches to upstream's HEAD.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-boundary-discipline`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged.
- A change notice ends `SKILL.md`.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
