# Changelog

## 2026-12-06

### Sweep a codebase with the three code-sweep actions

- **Changed:** Add `code-sweep`, which runs `code-sweep-comments`, `code-sweep-prose` and `code-sweep-modules` in that order over one scope, invoking each by name, and gives one combined result: the files each pass changed, from working-tree snapshots, with the figures its report gave; one Open list of what the passes report as needing action, with an item filed under the modules candidate that covers its code; a Kept list of the judgment calls the prose pass kept; and the modules pass's question last. It supersedes the unpublished `structure-sweep` design.
- **Why:** The user wanted one skill that runs the comments, prose and module sweeps at once, while each still runs alone. Their default scopes differ and the modules pass ends in an open-ended conversation, so the sweep sets one scope, stops unattended without one, and runs that pass last. It edits nothing outside a pass, files a later pass's finding about an earlier pass's edits against the earlier pass, and tells the prose pass to keep the glossary terms and AGD decisions the modules pass reads. Comparing `git status` lines between passes misattributed a file a later pass edited again, so the sweep compares tree snapshots taken through a temporary index in a fresh temporary directory.
