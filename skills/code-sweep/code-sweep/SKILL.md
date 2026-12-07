---
name: code-sweep
description: "Sweep one scope with code-sweep-comments, code-sweep-prose and code-sweep-modules, in that order, and give one combined result. Use for /code-sweep, or when asked to run the comments, prose and module sweeps over a codebase together."
---

# Code Sweep

In Codex or Grok, read the adapter for your host once per session before you follow this skill: `../../../docs/harness/codex.md` or `../../../docs/harness/grok.md`, relative to this file. If it is missing, follow the skill as written.

A sweep runs three passes over one scope and merges what they report into one result. Each pass is a skill that owns its method, its questions and its report; the sweep owns the scope, the run branch, the order and the merge. Invoke each by name through the host's skill mechanism (in Claude Code, the `Skill` tool).

## Scope

Take the files, directories or diff the user names. When they name none, ask once which scope to sweep: the current diff against the base branch, a directory, or the whole repository. When no one can answer, stop and report that the sweep needs a scope. Every pass gets this same scope in place of its own default.

## Steps

Run every command from the repository root, or the run worktree's root once there is one.

1. Set up one **run branch** for all passes. The comments and prose passes commit their edits there, each with a one-line why, and the user reviews the run afterwards and reverts what they reject; never push, merge, delete a branch, or run anything else that cannot be undone. Note `<start>` (`git rev-parse --short HEAD`) and the branch you are on, take `<ts>` from `date -u +%Y%m%dT%H%M%SZ`, and name the branch `code-sweep/<ts>`. On a clean tree (`git status --porcelain` prints nothing), run `git switch -c <branch>`; the run's directory is the repository root. When the tree holds uncommitted or untracked changes, leave them alone: run `git worktree add -b <branch> "${TMPDIR:-/tmp}/code-sweep-<ts>" HEAD`; that worktree is the run's directory, and the uncommitted changes are not swept.

   Outside a Git repository there is no run branch: say so, skip the comments and prose passes, which commit their edits, and note them under Skipped.

   **Done when:** you hold the run branch, its directory and `<start>`, or have said why there is none.

2. Note the run branch's HEAD, then invoke `code-sweep-comments` with the scope, the run branch and its directory, telling it to work there instead of making its own. Let it run to its report. `git log --oneline <noted HEAD>..HEAD` lists its commits.

   **Done when:** its report is in and each of its commits is in its report or noted as missing from it.

3. Note HEAD again, then invoke `code-sweep-prose` the same way, also telling it to keep the `GLOSSARY.md` terms and the AGD decisions in `.agents/decisions/`, because the modules pass reads them next. Let it run to its report and list its commits the same way.

   **Done when:** its report is in and each of its commits is in its report or noted as missing from it.

4. Invoke `code-sweep-modules` within the scope, in the run's directory. Name the scope as its direction unless it is the whole repository; then name none, so it finds the hot spots itself. When it has written its HTML report and comes to ask which candidate to explore, give the combined result in that reply, ending with its question. The conversation after the user's pick belongs to it.

   **Done when:** the combined result is given and ends with its question.

Each pass is optional: if its skill is available, run it; otherwise, or when it fails, go on to the next pass and note in the combined result what was skipped. The sweep edits nothing itself: a defect a later pass finds in an earlier pass's edits goes under Open, attributed to the earlier pass.

## Combined result

- **Run:** the run branch, `<start>`, the branch you started on, the worktree path when there is one with a note that the uncommitted changes in the original checkout were not swept, and how to review the whole run: `git log --oneline <start>..<branch>` and `git diff <start>..<branch>`.
- **Changes:** one list of every pass's commits, each with its pass, short sha, why and `git revert <sha>`, run in the run's directory: the flagged commits of all passes first (behavior-changing fixes, and deleted security, operational or policy comments or rules), then the rest. After it, per pass, the figures its report gave.
- **Open:** one list of the items the passes report as needing action, such as the comments pass's unenforced constraints and other open work, the prose pass's proposed GRL moves and ablation, the modules pass's candidates, and any commit a pass left out of its report. An open item about code or docs a candidate covers goes under that candidate, the first one when it touches two, since deepening that module may settle it.
- **Kept:** a short list of the judgment calls the prose pass kept.
- **Skipped:** each pass that did not run or failed, and each optional skill a pass reports it skipped.
- **Next:** the modules report's path and its question.

Every item and commit a pass reported appears exactly once.
