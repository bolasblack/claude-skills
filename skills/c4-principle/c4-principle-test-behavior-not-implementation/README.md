# c4-principle-test-behavior-not-implementation

A hidden principle for writing, changing or keeping a test: assert what the code's users can observe, so the test fails when that behavior breaks and keeps passing when only the internals change.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle test-behavior-not-implementation`). You can still run it yourself as `/c4-principle-test-behavior-not-implementation` (Codex: `$c4-principle-test-behavior-not-implementation`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-test-behavior-not-implementation` skill](https://github.com/cursor/plugins/blob/b63c29ff846b972e26e88473919d9a2de5392224/pstack/skills/principle-test-behavior-not-implementation/SKILL.md) (`pstack/skills/principle-test-behavior-not-implementation/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `b63c29ff846b972e26e88473919d9a2de5392224`, the parent of `2f87c854fe3e2fcda44ca86b46ede35aad3c46b7`.

This is not upstream's HEAD (`bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a` when imported). Commit [`2f87c854`](https://github.com/cursor/plugins/commit/2f87c854fe3e2fcda44ca86b46ede35aad3c46b7) (#1249, "shorter skill texts, worker.md, and Opus-first routing capped at xhigh") removed rules from the principle: a restated constant or prompt string that never runs the code reading it as a test that proves nothing, "assert what the contract promises, no less and no more" (with the empty-list case), and pinning an invariant, such as a key in two tables or a compile-time type check, as behavior. HEAD keeps the definition of behavior, the two imagined edits, driving the public interface, deriving the expected value from the requirement, the external-payload rule, pairing a never-happens case, and asserting the error type. The version imported here is the last one with every rule upstream's largest version had: this is the largest version itself. When upstream restores what was cut, this import switches to upstream's HEAD.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-test-behavior-not-implementation`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged.
- A change notice ends `SKILL.md`.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
