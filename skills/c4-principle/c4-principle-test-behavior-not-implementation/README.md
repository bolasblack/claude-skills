# c4-principle-test-behavior-not-implementation

A hidden principle for writing, changing or keeping a test: assert what the code's users can observe, so the test fails when that behavior breaks and keeps passing when only the internals change.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle test-behavior-not-implementation`). You can still run it yourself as `/c4-principle-test-behavior-not-implementation` (Codex: `$c4-principle-test-behavior-not-implementation`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-test-behavior-not-implementation` skill](https://github.com/cursor/plugins/blob/bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a/pstack/skills/principle-test-behavior-not-implementation/SKILL.md) (`pstack/skills/principle-test-behavior-not-implementation/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a`.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-test-behavior-not-implementation`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged.
- A change notice ends `SKILL.md`.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
