# Changelog

## 2026-12-07

### Run every pass on one run branch

- **Changed:** The sweep makes one branch `code-sweep/<UTC timestamp>` from HEAD, or, when the working tree holds uncommitted or untracked changes, a git worktree on that branch under the temp directory, leaving those changes unswept, and tells the comments and prose passes to commit there instead of making their own; the modules pass explores the same directory. The working-tree snapshots through a temporary index are gone: the commits since the HEAD noted before a pass are that pass's, checked against its report. The combined result opens with the run branch and how to review it, and merges the passes' commits into one Changes list with `git revert <sha>` for each, all passes' flagged commits first. Outside a Git repository it skips the comments and prose passes. It no longer passes up-front approvals to the passes, which no longer ask about edits.
- **Why:** The user decided on 2026-12-07 that a sweep should make its changes on a branch, list them all, and let the user revert what they find wrong, rather than stop to ask; this is pstack's `principle-never-block-on-the-human` (cursor/plugins at `e47f6af1606775691aa53350127c70f156b16fd4`): reversible work proceeds and the human corrects it after the fact. A branch made for the run keeps the user's uncommitted work out of the sweep's commits, and one commit per change gives each change its own revert. A separate decision log in the style of pstack's `show-me-your-work` would repeat the commit list, so the commits are the log.

### Treat each pass as optional

- **Changed:** Each pass is optional: the sweep runs the ones that are available and lists, under a new Skipped heading, each pass that did not run or failed and each optional skill a pass reports it skipped. The README lists what the sweep needs and what it works better with.
- **Why:** People pick which skills to install into a project, so a missing pass or dependency is skipped and noted rather than failing the sweep.

## 2026-12-06

### Sweep a codebase with the three code-sweep actions

- **Changed:** Add `code-sweep`, which runs `code-sweep-comments`, `code-sweep-prose` and `code-sweep-modules` in that order over one scope, invoking each by name, and gives one combined result: the files each pass changed, from working-tree snapshots, with the figures its report gave; one Open list of what the passes report as needing action, with an item filed under the modules candidate that covers its code; a Kept list of the judgment calls the prose pass kept; and the modules pass's question last.
- **Why:** The user wanted one skill that runs the comments, prose and module sweeps at once, while each still runs alone. Their default scopes differ and the modules pass ends in an open-ended conversation, so the sweep sets one scope, stops unattended without one, and runs that pass last. It edits nothing outside a pass, files a later pass's finding about an earlier pass's edits against the earlier pass, and tells the prose pass to keep the glossary terms and AGD decisions the modules pass reads. A file two passes edit must count for both, so the sweep compares tree snapshots taken through a temporary index in a fresh temporary directory, which leave the user's index as it was.
