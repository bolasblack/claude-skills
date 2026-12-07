# Changelog

## 2026-12-07

### Add the principle from pstack

- **Changed:** Add `c4-principle-explain-the-number`, pstack's `principle-explain-the-number` from Cursor's plugins at `bcb1b6a7e2ff21ce0adcc5810bf5fbfb5879805a`, with the upstream MIT license. `SKILL.md` is upstream's text with the `name` line changed, and keeps `disable-model-invocation: true`; a new `agents/openai.yaml` sets `policy: allow_implicit_invocation: false` for Codex. The link to pstack's `benchmark-checklist` skill, which is not in this collection, becomes the skill's plain name. The model loads it through the `c4-principle` router (`/c4-principle explain-the-number`), and a person can still invoke `/c4-principle-explain-the-number`.
- **Why:** The user wanted pstack's principles loadable on demand through the router without costing context. AGD-008 keeps the upstream license and its notice in the extension directory.
