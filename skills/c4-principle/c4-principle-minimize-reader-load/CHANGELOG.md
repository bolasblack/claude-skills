# Changelog

## 2026-12-07

### Add the principle from pstack

- **Changed:** Add `c4-principle-minimize-reader-load`, pstack's `principle-minimize-reader-load` from Cursor's plugins at `b63c29ff846b972e26e88473919d9a2de5392224`, the last version with every rule before upstream cut some in `2f87c854`, with the upstream MIT license. `SKILL.md` is upstream's text with the `name` line changed, and keeps `disable-model-invocation: true`; a new `agents/openai.yaml` sets `policy: allow_implicit_invocation: false` for Codex. Links that would break become their plain text, as the README lists. The model loads it through the `c4-principle` router (`/c4-principle minimize-reader-load`), and a person can still invoke `/c4-principle-minimize-reader-load`.
- **Why:** The user wanted pstack's principles loadable on demand through the router without costing context. AGD-008 keeps the upstream license and its notice in the extension directory. Upstream's HEAD lost rules in `2f87c854`, so the user chose the last version that has every rule until upstream restores them.
