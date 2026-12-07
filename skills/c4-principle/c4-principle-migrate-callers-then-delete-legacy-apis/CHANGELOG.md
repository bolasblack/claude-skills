# Changelog

## 2026-12-07

### Add the principle from pstack

- **Changed:** Add `c4-principle-migrate-callers-then-delete-legacy-apis`, pstack's `principle-migrate-callers-then-delete-legacy-apis` from Cursor's plugins at `e5136d82418d2db3165ea1050d17577cd618cc05`, the last version before upstream cut its core rule, with the upstream MIT license. `SKILL.md` is upstream's text with the `name` line changed, and keeps `disable-model-invocation: true`; a new `agents/openai.yaml` sets `policy: allow_implicit_invocation: false` for Codex. The model loads it through the `c4-principle` router (`/c4-principle migrate-callers-then-delete-legacy-apis`), and a person can still invoke `/c4-principle-migrate-callers-then-delete-legacy-apis`.
- **Why:** The user wanted pstack's principles loadable on demand through the router without costing context. AGD-008 keeps the upstream license and its notice in the extension directory. Upstream's HEAD lost the rule in `99743e9c`, so the user chose the last complete version until upstream restores it.
