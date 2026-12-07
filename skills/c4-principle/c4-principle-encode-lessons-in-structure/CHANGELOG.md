# Changelog

## 2026-12-07

### Add the principle from pstack

- **Changed:** Add `c4-principle-encode-lessons-in-structure`, pstack's `principle-encode-lessons-in-structure` from Cursor's plugins at `ea32d9562a1c9f077d7cdd3be53d07383eb18866`, the last version with every rule before upstream cut some in `08bd59b3`, with the upstream MIT license. `SKILL.md` is upstream's text with the `name` line changed, and keeps `disable-model-invocation: true`; a new `agents/openai.yaml` sets `policy: allow_implicit_invocation: false` for Codex. The model loads it through the `c4-principle` router (`/c4-principle encode-lessons-in-structure`), and a person can still invoke `/c4-principle-encode-lessons-in-structure`.
- **Why:** The user wanted pstack's principles loadable on demand through the router without costing context. AGD-008 keeps the upstream license and its notice in the extension directory. Upstream's HEAD lost rules in `08bd59b3`, so the user chose the last version that has every rule until upstream restores them.
