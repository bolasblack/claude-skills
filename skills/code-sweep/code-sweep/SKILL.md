---
name: code-sweep
description: "Sweep one scope with code-sweep-comments, code-sweep-prose and code-sweep-modules, in that order, and give one combined result. Use for /code-sweep, or when asked to run the comments, prose and module sweeps over a codebase together."
---

# Code Sweep

In Codex or Grok, read the adapter for your host once per session before you follow this skill: `../../../docs/harness/codex.md` or `../../../docs/harness/grok.md`, relative to this file. If it is missing, follow the skill as written.

A sweep runs three passes over one scope and merges what they report into one result. Each pass is a skill that owns its method, its questions and its report; the sweep owns the scope, the order and the merge. Invoke each by name through the host's skill mechanism (in Claude Code, the `Skill` tool).

## Scope

Take the files, directories or diff the user names. When they name none, ask once which scope to sweep: the current diff against the base branch, a directory, or the whole repository. When no one can answer, stop and report that the sweep needs a scope. Every pass gets this same scope in place of its own default, along with any approval the user gave up front, such as approval to encode a constraint or to add a check that changes runtime behavior.

## Steps

Run every command from the repository root.

1. Take a **snapshot** of the working tree without touching the index, and keep the tree id it prints:

   ```sh
   d=$(mktemp -d) && {
     cp "$(git rev-parse --git-path index)" "$d/index" 2>/dev/null
     GIT_INDEX_FILE="$d/index" git add -A && GIT_INDEX_FILE="$d/index" git write-tree
     rm -rf "$d"
   }
   ```

   Outside a Git repository, say that the passes' edits cannot be told apart and skip every snapshot.

   **Done when:** you hold a tree id, or have said why there is none.

2. Invoke `code-sweep-comments` with the scope and let it run to its report. Take a snapshot; `git diff --name-status <previous tree> <new tree>` lists this pass's files.

   **Done when:** its report is in and its files are listed.

3. Invoke `code-sweep-prose` with the scope, telling it to keep the `GLOSSARY.md` terms and the AGD decisions in `.agents/decisions/`, because the modules pass reads them next. Let it run to its report, then take a snapshot and list its files the same way.

   **Done when:** its report is in and its files are listed.

4. Invoke `code-sweep-modules` within the scope. Name the scope as its direction unless it is the whole repository; then name none, so it finds the hot spots itself. When it has written its HTML report and comes to ask which candidate to explore, give the combined result in that reply, ending with its question. The conversation after the user's pick belongs to it.

   **Done when:** the combined result is given and ends with its question.

Each pass is optional: if its skill is available, run it; otherwise, or when it fails, go on to the next pass and note in the combined result what was skipped. The sweep edits nothing itself: a defect a later pass finds in an earlier pass's edits goes under Open, attributed to the earlier pass.

## Combined result

- **Changed:** per pass, the files its snapshots show and the figures its report gave.
- **Open:** one list of the items the passes report as needing action, such as the comments pass's unenforced constraints and other open work, the prose pass's proposed runtime checks and ablation, and the modules pass's candidates. An open item about code or docs a candidate covers goes under that candidate, the first one when it touches two, since deepening that module may settle it.
- **Kept:** a short list of the judgment calls the prose pass kept.
- **Skipped:** each pass that did not run or failed, and each optional skill a pass reports it skipped.
- **Next:** the modules report's path and its question.

Every item a pass reported appears exactly once.
