# c4-principle-model-the-domain

A hidden principle for stateful or branch-heavy logic: encode the domain in a data structure (a state machine, typed model, registry or discriminated union) that makes invalid states unrepresentable and deletes branches.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle model-the-domain`). You can still run it yourself as `/c4-principle-model-the-domain` (Codex: `$c4-principle-model-the-domain`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-model-the-domain` skill](https://github.com/cursor/plugins/blob/b63c29ff846b972e26e88473919d9a2de5392224/pstack/skills/principle-model-the-domain/SKILL.md) (`pstack/skills/principle-model-the-domain/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `b63c29ff846b972e26e88473919d9a2de5392224`, the parent of `2f87c854fe3e2fcda44ca86b46ede35aad3c46b7`.

This is not upstream's HEAD (`bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a` when imported). Commit [`2f87c854`](https://github.com/cursor/plugins/commit/2f87c854fe3e2fcda44ca86b46ede35aad3c46b7) (#1249, "shorter skill texts, worker.md, and Opus-first routing capped at xhigh") removed rules from the principle: organizing a module around one body of domain knowledge instead of an execution sequence ("execution order is not ownership"), a small module boundary that gathers repeated behavior, ownership or invariants, what to do when no listed structure fits (work out what the code must never allow and how the data gets read, then find the structure that encodes exactly that), and temporal decomposition as a sign the step was skipped. HEAD keeps the core structures, not forcing an abstraction, and the if/else and second-boolean signs. The version imported here is the last one with every rule upstream's largest version had: it holds every rule of the largest version (`45c66fd`); `00b14f1` (#538) only merged the reasoning into the opening and dropped the description's restatement. When upstream restores what was cut, this import switches to upstream's HEAD.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-model-the-domain`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged.
- A change notice ends `SKILL.md`.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
