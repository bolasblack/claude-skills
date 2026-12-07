# c4-principle-minimize-reader-load

A hidden principle for code that is hard to trace: count the layers between question and answer and the hidden state a reader must hold, collapse one-caller wrappers and shrink mutable scope.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle minimize-reader-load`). You can still run it yourself as `/c4-principle-minimize-reader-load` (Codex: `$c4-principle-minimize-reader-load`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Copied from the [`principle-minimize-reader-load` skill](https://github.com/cursor/plugins/blob/b63c29ff846b972e26e88473919d9a2de5392224/pstack/skills/principle-minimize-reader-load/SKILL.md) (`pstack/skills/principle-minimize-reader-load/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `b63c29ff846b972e26e88473919d9a2de5392224`, the parent of `2f87c854fe3e2fcda44ca86b46ede35aad3c46b7`.

This is not upstream's HEAD (`bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a` when imported). Commit [`2f87c854`](https://github.com/cursor/plugins/commit/2f87c854fe3e2fcda44ca86b46ede35aad3c46b7) (#1249, "shorter skill texts, worker.md, and Opus-first routing capped at xhigh") removed rules from the principle: "demand interface compression: prefer boundaries that hide meaningful decisions", "make adjacent layers change the abstraction" (HEAD keeps only collapsing pass-through methods), and "before adding a layer or a piece of state, ask whether it reduces reader load elsewhere by at least as much". HEAD keeps the two axes, collapsing forwarding layers, shrinking state scope, naming an invariant once, and the 30-second test. The version imported here is the last one with every rule upstream's largest version had: it holds every rule of the largest version (`45c66fd`); `00b14f1` (#538) only merged the reasoning into the opening. When upstream restores what was cut, this import switches to upstream's HEAD.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-minimize-reader-load`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged except as listed below.
- The link `[Guard the Context Window](../principle-guard-the-context-window/SKILL.md)` becomes its plain text, "Guard the Context Window". That pstack principle is not in this collection, so the link would break; the name still says which idea is meant.
- A change notice ends `SKILL.md`.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
