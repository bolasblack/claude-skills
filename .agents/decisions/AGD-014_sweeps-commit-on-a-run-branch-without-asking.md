---
title: "Sweeps commit every edit on a run branch without asking"
description: "code-sweep-comments, code-sweep-prose and code-sweep never stop mid-run to ask about a reversible edit; they commit each change on a branch made for the run, or a worktree when the tree is dirty, and report every commit with its revert command, flagged ones first. The blinded ablation is the one exception."
tags: global
related: AGD-013
---

## Context

The comments and prose sweeps used to hold some edits for approval. The comments pass offered an encoding for each constraint comment and waited for a yes, and an unattended run needed approval given up front; until then it kept every guardrail comment (an operational, runtime, security, risk or policy constraint). The prose pass held a check that changes runtime behavior and a move into a GRL rule, and an unattended run only proposed them. `code-sweep` passed up-front approvals to the passes for these holds. So a sweep either stopped to ask or, unattended, left the work undone.

On 2026-12-07 the user chose a different shape, in their words: "先在一个分支上改了，然后把改的都列出来，让用户确认有没有什么问题，用户觉得有问题的就改回来" (make the changes on a branch first, then list everything that changed, let the user check for problems, and revert what the user thinks is wrong). This matches pstack's `principle-never-block-on-the-human` (cursor/plugins at `e47f6af1606775691aa53350127c70f156b16fd4`, `pstack/skills/principle-never-block-on-the-human/SKILL.md`): reversible work proceeds, the result is presented, and the human corrects course afterwards; irreversible actions still need confirmation.

## Decision

1. The comments pass, the prose pass and `code-sweep` never stop mid-run to ask about a reversible edit, with or without a user present. That covers fixes that change runtime behavior, deleting security, operational or policy constraint comments, runtime checks, GRL moves and prose edits. Asking for the scope (or base branch) when none is given is not an edit and stays.
2. Constraint comments in the comments pass: the pass writes the cheapest in-scope type, test, runtime check or lint, sees it fail on a real violation, and deletes the comment in the same commit. A deleted guardrail comment is flagged. Where no encoding fits in scope, a guardrail comment stays and is reported unenforced. A plain constraint comment (`do not remove` and its kin) follows the same flow and is flagged only when its encoding changes runtime behavior. The principle `c4-principle-minimize-comments` is unchanged.
3. Run branch. Run alone, each pass makes a branch from HEAD named `<skill>/<UTC timestamp>` and commits there. When the working tree holds uncommitted or untracked changes, it adds a git worktree from HEAD on that branch under the system temp directory and works there, never mixing with those changes, and the report says they were not swept and gives the worktree path. `code-sweep` makes the one run branch (or worktree) itself and tells each pass to work on it. Nothing is pushed, merged or deleted, and nothing else irreversible is run. The run branch's commits replace the working-tree checkpoints and snapshots taken through a temporary index: the comments pass's subagent edits are the uncommitted changes on the clean run branch, and a rejected report is reverted by restoring its files from HEAD.
4. One commit per change, or per tightly coupled group, each message with a one-line why, following the repository's commit conventions and hooks. A failing hook is fixed or reported, never bypassed.
5. The report names the run branch, any worktree, and how to review the whole run (`git log` and `git diff` from the start commit to the branch), then lists every commit with its short sha and `git revert <sha>`: flagged commits first (behavior-changing fixes; deleted security, operational or policy comments or rules), then the rest, then the existing items. `code-sweep` merges the passes' lists into one in the same order and keeps its Open, Kept and Skipped structure.
6. There is no separate decision log; the commit list with its one-line whys is the log. pstack's `show-me-your-work` TSV trail was considered and not adopted, since it would repeat the commits.
7. Exception: the prose pass's blinded ablation still asks first and never runs unattended. It spends paid agent runs, which cannot be undone.

## Consequences

- The user reviews after the fact, on a branch: behavior-changing fixes, runtime checks, GRL moves and deleted guardrail comments land there unasked, flagged at the top of the report, and each reverts with one command.
- A sweep run on a dirty tree sweeps only what HEAD holds, and works in a worktree that has no ignored files such as installed dependencies, so a check that needs them cannot be seen failing there and its constraint stays unenforced.
- The comments and prose passes need a Git repository; outside one they stop, and `code-sweep` runs only the modules pass. The prose pass ran outside Git before.
- A run that starts on a clean tree leaves the user's checkout on the run branch; the report names the branch they started on.
- The ablation remains the one place a sweep waits for a person, because its cost is the one thing a revert cannot give back.
