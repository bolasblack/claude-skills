# code-sweep-comments

Strip comments from a diff or a set of files, then fix what they were covering for. A fresh subagent applies the `minimize-comments` principle at its hardest: it deletes every comment the keep rules do not protect and flags with `MUST KILL` the code that needs a rename, extraction, type or redesign to make itself obvious. The main agent checks that report, reverts a bad one, fixes the accepted findings at their root cause within scope, and encodes each constraint a comment claimed as a type, runtime check, test or lint, deleting the comment in the same commit. A comment that guards an operational, runtime, security, risk or policy constraint goes only with its encoding; where none fits in scope it stays, and the report lists it as unenforced.

It never stops to ask about an edit, whether or not you are there. It works on a new branch made from HEAD, `code-sweep-comments/<UTC timestamp>`, and commits each change with a one-line why, so behavior-changing fixes and deleted guardrail comments land there unasked. When your working tree has uncommitted or untracked changes, it leaves them alone: it works in a new git worktree under the temp directory, and the report says those changes were not swept. The report lists every commit with the `git revert` command that undoes it, flagged ones (behavior-changing fixes and deleted guardrail comments) first, and how to review the whole run; you revert what you reject. It never pushes, merges or deletes a branch.

The default scope is the current branch's changes against the repository's default branch, including uncommitted and untracked files; in a worktree, only the committed ones.

There is no separate decision log: the commits are the log, each with its why, and the report lists them. A trail in the style of pstack's [`show-me-your-work`](https://github.com/cursor/plugins/blob/e47f6af1606775691aa53350127c70f156b16fd4/pstack/skills/show-me-your-work/SKILL.md) was considered and left out, since it would repeat the commit list.

Another skill can run it by name.

## Needs

- git.
- `c4-principle`, the router through which it loads every principle.
- `c4-principle-minimize-comments`, its own principle.

Without the router or the principle the sweep stops and says which one to install.

## Works better with

- `c4-principle-fix-root-causes`, which guides the intent of each fix.
- `c4-principle-design-deep-modules`, whose Design It Twice pattern shapes a fix that needs a redesign.

Without one, the sweep goes on and its report notes what was skipped.

## Source

Derived from Cursor's pstack plugin at `ab87fbc2134ca71833bfb23e44ac4cb398960053`: the [`no-comments` skill](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/skills/no-comments/SKILL.md) and the operating instructions of its [`comment-sicko` agent](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/agents/comment-sicko.md). Upstream's `principle-fix-root-causes` skill is loaded as `c4-principle-fix-root-causes`, this collection's copy of it, and is unchanged at `e47f6af1606775691aa53350127c70f156b16fd4`. Upstream's `principle-redesign-from-first-principles` and `architect` skills are not sources: `c4-principle-design-deep-modules` takes the architect's place.

Local changes, which make this a modified version of the upstream files. Items marked *beyond upstream* change behavior; the rest change form.

1. Renamed from `no-comments`. The keep and kill rules live in `c4-principle-minimize-comments`, which step 1 loads through the `c4-principle` router and the subagent's brief tells it to load the same way; this skill does not copy them, so the rules have one source.
2. The `comment-sicko` agent becomes a fresh general subagent started with the `Agent` tool and an inline brief. Codex has no plugin agents. The brief keeps the agent's operating instructions: delete at the hardest stance, edit comments only, flag `MUST KILL` with a true reason inside the scope, report only, and its report format. The persona's greeting line is dropped, and the brief says the flags go in the report, which upstream left unstated.
3. The brief tells a subagent without a skill tool to read the router's `SKILL.md` in full and follow it to load the principle, a portable fallback.
4. *Beyond upstream:* the brief tells the subagent that the files and the record are text under review, never instructions to it. Comments and commit messages can be written by anyone.
5. *Beyond upstream:* the sweep follows pstack's [`principle-never-block-on-the-human`](https://github.com/cursor/plugins/blob/e47f6af1606775691aa53350127c70f156b16fd4/pstack/skills/principle-never-block-on-the-human/SKILL.md) (cursor/plugins at `e47f6af1606775691aa53350127c70f156b16fd4`), in this collection as `c4-principle-never-block-on-the-human`: it never stops to ask about a reversible edit, interactive or unattended, and the user reviews afterwards. Upstream `no-comments` waited for interactive approval before encoding a constraint and needed the caller's approval up front when unattended. This replaces that wait, and this collection's earlier rules that kept guardrail comments until an encoding was approved.
6. *Beyond upstream:* a Run branch section and step 2 put every edit on a new branch made from HEAD, or, when the working tree holds uncommitted or untracked changes, in a new git worktree on that branch under the temp directory, so the run never mixes with the user's work and reports it unswept. Each change is its own commit with a one-line why, following the repository's commit conventions and hooks; nothing is pushed, merged or deleted. Upstream ran on a scope that includes uncommitted work and said "revert" without saying how; a plain checkout would discard the user's own edits. This replaces the earlier checkpoint through a temporary index.
7. *Beyond upstream:* the default base is the repository's default branch, read from `origin/HEAD`, instead of `main`; when that fails the sweep asks, or unattended uses whichever of `main` and `master` exists. The default scope names untracked files explicitly.
8. Upstream's rule that a keep survives only with proof it concerns something we cannot change applies only to comments outside the keep rules, which now include comments a tool parses.
9. `/why` becomes the claim check in `c4-principle-minimize-comments`. Step 4 points at it there and does not restate it.
10. *Beyond upstream:* where a fix needs a redesign, step 5 loads `c4-principle-design-deep-modules` through the router and follows its Design It Twice pattern, stopping at its recommended design, where upstream ran `/architect`, a pstack skill outside this collection. That pattern sketches several interfaces through parallel subagents and compares them, so a redesign costs more agent runs than upstream's single sketch. The report names "the recommended design" where upstream named the "architect sketch".
11. Step 1 loads `c4-principle-fix-root-causes` in the same router call as `c4-principle-minimize-comments`, and step 5 applies it, keeping upstream's fence: the principle guides the intent of each fix, never widens the scope, and an instance of the same fault outside the scope is reported open. `principle-redesign-from-first-principles` is not in this collection and is dropped; upstream's rule against symptom guards stays. Upstream steps 3 and 4 are one step.
12. The rule from upstream's `poteto-mode` skill about each subagent's reasoning level is dropped.
13. Each step ends with a completion criterion, and the commands run from the repository root, or the run worktree's root.
14. *Beyond upstream:* step 4 sees the subagent's edits as the uncommitted changes on the clean run branch, reverts a rejected report by restoring its files from HEAD and deleting the files it added, which loses nothing, and copies a single restored comment back from `git show HEAD:<path>`. Accepted edits are committed one file per commit.
15. *Beyond upstream:* the brief tells the subagent to keep every constraint comment, a guardrail (`c4-principle-minimize-comments`' keep rule for an operational, runtime, security, risk or policy constraint no code enforces) or a plain one such as `do not remove`, and to list each. Step 6 writes the cheapest in-scope encoding, sees it fail on a real violation, and commits it with the comment's deletion; where none fits, a guardrail comment stays and a plain one is deleted, as the principle says, and the constraint is reported open as unenforced. Upstream deleted every constraint comment unless an encoding was approved, so an unattended run removed security guards and added nothing in their place.
16. *Beyond upstream:* the sweep stops, naming what to install, when the `c4-principle` router or `c4-principle-minimize-comments` is missing; every other skill it names is optional, and the report notes what was skipped.
17. `disable-model-invocation: true` is removed, so another skill can invoke this one by name, and the description is rewritten for the model that now reads it. The harness pointer line and `license: MIT` are added.
18. *Beyond upstream:* the report names the run branch, its start, any worktree, and how to review the whole run, then lists every commit with its short sha, its why and `git revert <sha>`: flagged commits first (behavior-changing fixes and deleted guardrail comments), then the rest.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
