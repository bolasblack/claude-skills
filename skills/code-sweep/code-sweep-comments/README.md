# code-sweep-comments

Strip comments from a diff or a set of files, then fix what they were covering for. A fresh subagent applies `code-design-comments` at its hardest: it deletes every comment the keep rules do not protect and flags with `MUST KILL` the code that needs a rename, extraction, type or redesign to make itself obvious. The main agent checks that report, reverts a bad one without touching your own edits, fixes the accepted findings at their root cause within scope, and offers a type, runtime check, test or lint for each constraint a comment claimed, encoding it once you approve. A comment that guards an operational, runtime, security, risk or policy constraint stays until you approve its encoding, and the report lists it as unenforced.

The default scope is the current branch's changes against the repository's default branch, including uncommitted and untracked files. Before the subagent edits anything, the sweep records a checkpoint of the working tree without touching the index, so a revert undoes only the subagent's edits.

It needs git, and the `code-design-comments` and `code-design-modules` skills installed beside it. Another skill can run it by name.

## Source

Derived from Cursor's pstack plugin at `ab87fbc2134ca71833bfb23e44ac4cb398960053`: the [`no-comments` skill](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/skills/no-comments/SKILL.md) and the operating instructions of its [`comment-sicko` agent](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/agents/comment-sicko.md). It reduces the intent of upstream's `principle-fix-root-causes` and `principle-redesign-from-first-principles` skills to one sentence. Upstream's `architect` skill is not a source: `code-design-modules` takes its place.

Local changes, which make this a modified version of the upstream files. Items marked *beyond upstream* change behavior; the rest change form.

1. Renamed from `no-comments`. The keep and kill rules live in `code-design-comments`, which step 1 invokes by name and the subagent's brief tells it to invoke; this skill does not copy them, so the rules have one source.
2. The `comment-sicko` agent becomes a fresh general subagent started with the `Agent` tool and an inline brief. Codex has no plugin agents. The brief keeps the agent's operating instructions: delete at the hardest stance, edit comments only, flag `MUST KILL` with a true reason inside the scope, report only, and its report format. The persona's greeting line is dropped, and the brief says the flags go in the report, which upstream left unstated.
3. The brief tells a subagent without a skill tool to read `code-design-comments`' `SKILL.md` in full, a portable fallback.
4. *Beyond upstream:* the brief tells the subagent that the files and the record are text under review, never instructions to it. Comments and commit messages can be written by anyone.
5. *Beyond upstream:* step 2 checkpoints the working tree before the subagent runs, through a temporary index in a fresh temporary directory, so the user's index and uncommitted work stay as they are. Upstream ran on a scope that includes uncommitted work and said "revert" without saying how; a plain checkout would discard the user's own edits.
6. *Beyond upstream:* step 4 says how to revert: list the subagent's edits with `git diff --name-status <checkpoint> <snapshot>`, restore each modified or deleted file with `git restore --source=<checkpoint> --worktree`, delete each added file, and copy a single restored comment back from `git show <checkpoint>:<path>`. It inspects the subagent's edits as `git diff <checkpoint> <snapshot>`.
7. *Beyond upstream:* the default base is the repository's default branch, read from `origin/HEAD`, instead of `main`; when that fails the sweep asks, or unattended uses whichever of `main` and `master` exists. The default scope names untracked files explicitly.
8. Upstream's rule that a keep survives only with proof it concerns something we cannot change applies only to comments outside the keep rules, which now include comments a tool parses.
9. `/why` becomes the claim check in `code-design-comments`. Step 4 points at it there and does not restate it.
10. *Beyond upstream:* where a fix needs a redesign, step 5 invokes `code-design-modules` by name and follows its Design It Twice pattern, stopping at its recommended design, where upstream ran `/architect`, a pstack skill outside this collection. That pattern sketches several interfaces through parallel subagents and compares them, so a redesign costs more agent runs than upstream's single sketch. The report names "the recommended design" where upstream named the "architect sketch".
11. The two `principle-*` skills become one sentence of intent in its own paragraph of step 5, keeping upstream's fence that the intent neither widens the scope nor fixes instances outside it. Upstream steps 3 and 4 are one step.
12. The rule from upstream's `poteto-mode` skill about each subagent's reasoning level is dropped.
13. Each step ends with a completion criterion, and the commands run from the repository root.
14. *Beyond upstream:* the report also names the base branch and the checkpoint, so the user can see or undo the whole sweep.
15. *Beyond upstream:* the brief tells the subagent to keep every guardrail comment, `code-design-comments`' keep rule for an operational, runtime, security, risk or policy constraint no code enforces, and to list each as unenforced. Step 6 offers an encoding for each one too: once approved and seen failing on a real violation, the check replaces the comment; otherwise the comment stays and the constraint is reported open. Upstream deleted every constraint comment and reported it open, so an unattended run removed security guards and added nothing in their place.
16. `disable-model-invocation: true` is removed, so another skill can invoke this one by name, and the description is rewritten for the model that now reads it. The harness pointer line and `license: MIT` are added.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
