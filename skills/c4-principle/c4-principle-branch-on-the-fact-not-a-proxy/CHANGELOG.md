# Changelog

## 2026-12-11

### Add the principle

- **Changed:** Add `c4-principle-branch-on-the-fact-not-a-proxy`, a hidden principle in the `c4-principle` group: `disable-model-invocation: true` in its frontmatter and `policy: allow_implicit_invocation: false` in `agents/openai.yaml`. The model loads it through the `c4-principle` router; a person can still invoke it by name.
- **Why:** The user wanted this engineering judgment available on its own as a principle, loaded through the router whenever it bears on the work, instead of only inside a larger skill, with one home for its text.
