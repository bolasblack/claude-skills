# Changelog

## 2026-12-06

### Ship the upstream license

- **Changed:** Add the upstream MIT license and copyright notice in `LICENSE`. The README's Source section pins the upstream files to `3cca18b` and states what this version changes.
- **Why:** AGD-008 requires an import to keep its upstream license and notice in the extension directory. The skill was adapted from Matt Pocock's MIT-licensed skills repository without them.

## 2026-09-07

### Clarify the self-contained interview workflow

- **Changed:** Track decision dependencies, look up available facts, ask one question with a recommendation at a time, and finish with a summary of consequential decisions and remaining uncertainties. Reuse decisions and confirmation already supplied by the user.
- **Why:** The local skill must remain independently usable while incorporating the upstream decision-tree approach. Explicit dependency handling and a stopping condition keep the interview focused on choices that affect the user's plan.
