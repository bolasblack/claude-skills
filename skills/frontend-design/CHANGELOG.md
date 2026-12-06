# Changelog

## 2026-12-06

### Ship the upstream license and rewrite the communication section

- **Changed:** Add Anthropic's Apache-2.0 license as `LICENSE.txt`, restore upstream's `license` frontmatter line, and mark `SKILL.md` as modified. Rewrite the Communicating with Users section in new words with new examples: a plain-text product-page wireframe, and a four-column animation line (element, trigger, change, timing) using CSS names. The README's Source section now names `anthropics/skills` at `0075614` and PR #210 as the sources, lists what this version changes, and drops the credit to `anthropics/claude-code`, which was not a source.
- **Why:** AGD-008 requires an Apache-2.0 import to carry the license and a change notice on each modified file. The old communication section reproduced the wireframe and animation examples of superdesign's agent prompt, which is AGPLv3, so it could not ship in this skill.
