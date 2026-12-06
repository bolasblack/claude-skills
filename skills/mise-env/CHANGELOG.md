# Changelog

## 2026-12-05

- **Changed:** `SKILL.md` now says that, installed from the `c4` marketplace, the `c4` plugin runs the same `SessionStart` hook from the repository's root `hooks/hooks.json`, and how to check that case (`c4@c4` enabled in `claude plugin list`).
- **Why:** The repository now ships as the `c4` plugin, in which the hook is declared by that plugin rather than by `mise-env@skills-dir`, so the old check would report a working install as missing.

## 2026-11-20

- Added `mise-env`: a SessionStart hook that makes each Bash command see the mise environment of the directory it runs in.
