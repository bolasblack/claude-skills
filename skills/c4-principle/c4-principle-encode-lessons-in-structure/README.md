# c4-principle-encode-lessons-in-structure

A hidden principle for a lesson that keeps coming back: encode it as a lint, metadata flag, runtime check or script instead of more text, and when the fix is structural, use only the structural fix.

The model does not see it in its skill list. It loads it through the `c4-principle` router (`/c4-principle encode-lessons-in-structure`). You can still run it yourself as `/c4-principle-encode-lessons-in-structure` (Codex: `$c4-principle-encode-lessons-in-structure`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.
- `c4-principle-minimize-prose`, which loads this principle through the router for its structural fixes.
- `code-sweep-prose`, which loads it with `minimize-prose` in one router call.

## Source

Copied from the [`principle-encode-lessons-in-structure` skill](https://github.com/cursor/plugins/blob/ea32d9562a1c9f077d7cdd3be53d07383eb18866/pstack/skills/principle-encode-lessons-in-structure/SKILL.md) (`pstack/skills/principle-encode-lessons-in-structure/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `ea32d9562a1c9f077d7cdd3be53d07383eb18866`, the parent of `08bd59b37834550f5e8fa0bb5e8852204a7534cf`.

This is not upstream's HEAD (`bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a` when imported). Commit [`08bd59b3`](https://github.com/cursor/plugins/commit/08bd59b37834550f5e8fa0bb5e8852204a7534cf) (#571, "cut unneeded sections from seven skills") removed rules from the principle: the opening rule (encode recurring fixes in mechanisms instead of textual instructions, and treat every error, correction and unexpected outcome as a signal to capture, route and close), the three-step pattern (ask whether the instruction can be a lint rule, metadata flag, runtime check or script; if so, encode it and delete the instruction), picking the strongest mechanism, the routing of a correction by whether it is a one-off, a recurring fix or a systemic issue, closing the loop, and the three anti-patterns. HEAD keeps only the fallback for a lesson that needs judgment and the corollary. The version imported here is the last one with every rule upstream's largest version had: it holds every rule of the largest version (`64fe014`); `00b14f1` (#538) only shortened its reasoning paragraph. When upstream restores what was cut, this import switches to upstream's HEAD.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-encode-lessons-in-structure`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged.
- A change notice ends `SKILL.md`.

References kept as upstream wrote them:

- "Brain note", in the routing rule and an anti-pattern, is pstack's name for a note an agent keeps across sessions. It is kept as upstream wrote it: it is plain text that reads as such a note, and the rule routes a one-off correction there whatever the host calls it.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
