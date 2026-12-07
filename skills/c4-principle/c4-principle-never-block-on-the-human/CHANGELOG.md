# Changelog

## 2026-12-07

### Add the principle from pstack

- **Changed:** Add `c4-principle-never-block-on-the-human`, pstack's `principle-never-block-on-the-human` from Cursor's plugins at `b42effe0aa50f59c693d7e2924714e015e00bf7c`, the last version with every rule before upstream cut some in `b0b9c7a0`, with the upstream MIT license. `SKILL.md` is upstream's text with the `name` line changed, and keeps `disable-model-invocation: true`; a new `agents/openai.yaml` sets `policy: allow_implicit_invocation: false` for Codex. The model loads it through the `c4-principle` router (`/c4-principle never-block-on-the-human`), and a person can still invoke `/c4-principle-never-block-on-the-human`.
- **Why:** The user wanted pstack's principles loadable on demand through the router without costing context. AGD-008 keeps the upstream license and its notice in the extension directory. Upstream's HEAD lost rules in `b0b9c7a0`, so the user chose the last version that has every rule until upstream restores them.
