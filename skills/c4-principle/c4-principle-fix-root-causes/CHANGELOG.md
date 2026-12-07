# Changelog

## 2026-12-07

### Add the root-cause principle from pstack

- **Changed:** Add `c4-principle-fix-root-causes`, pstack's `principle-fix-root-causes` from Cursor's plugins at `e47f6af1606775691aa53350127c70f156b16fd4` with the upstream MIT license. `SKILL.md` is upstream's text with only the `name` line changed, and keeps `disable-model-invocation: true`; a new `agents/openai.yaml` sets `policy: allow_implicit_invocation: false` for Codex. The model loads it through the `c4-principle` router (`/c4-principle fix root causes`), and a person can still invoke `/c4-principle-fix-root-causes`.
- **Why:** The user wanted the comment sweep's one-sentence root-cause rule replaced by pstack's root-cause principle, used the same way wherever a sweep fixes a defect, and loaded through the router like every other principle. AGD-008 keeps the upstream license and its notice in the extension directory.
