# c4-principle-fix-root-causes

A hidden principle for debugging: trace each symptom back to the first place the system went wrong and fix it there. A guard, retry, swallowed error or clamped value is a fix only when the state it handles is legitimate; otherwise it hides the bug. Fix the pattern rather than the instance, and when the deciding fact took a deep dig, propose the cheap signal that would have shown it at first look.

The model does not see it in its skill list. It loads it through the `c4-principle` router while debugging, and the `code-sweep-*` actions load it the same way when they fix a defect. You can still run it yourself as `/c4-principle-fix-root-causes` (Codex: `$c4-principle-fix-root-causes`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.
- The `code-sweep-*` actions, which load it through the router when they fix a defect.

## Source

Copied from the [`principle-fix-root-causes` skill](https://github.com/cursor/plugins/blob/e47f6af1606775691aa53350127c70f156b16fd4/pstack/skills/principle-fix-root-causes/SKILL.md) (`pstack/skills/principle-fix-root-causes/SKILL.md`) of Cursor's pstack plugin in [cursor/plugins](https://github.com/cursor/plugins) at `e47f6af1606775691aa53350127c70f156b16fd4`.

Local changes, which make `SKILL.md` a modified version of the upstream file:

- The `name` line is `c4-principle-fix-root-causes`, so the principle sits beside the `c4-principle` router under one prefix and stays unique in a flat install. The rest of `SKILL.md`, including `disable-model-invocation: true`, is upstream's text unchanged.
- A change notice ends `SKILL.md`.

`agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Codex also keeps the principle out of the model's skill list.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
