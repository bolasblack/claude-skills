# code-sweep-prose

Sweep the agent-facing instruction files in a scope (`AGENTS.md`, `CLAUDE.md`, rule and skill folders, architecture and spec docs), claim by claim. It loads the `minimize-prose` principle for the judgment: claims that restate code or an existing check are deleted; claims a type, lint or test can enforce become that check, seen failing on a real violation, and the prose goes; hard rules no check can catch become GRL rules in a repository that uses the `guardrails` framework; judgment calls stay, and a blinded ablation you approve prunes those that do not measurably help. Always-on root files shrink to what no check can catch. The report gives byte sizes before and after, each check added with the violation it failed on, what was proposed but not applied, the ablation scorecard, and the judgment calls that survive.

The default scope is the repository root. It runs alone, and a skill that runs several sweeps over one scope can invoke it by name. The ablation starts only on your yes: the sweep first names the judgment calls it would test and its estimated runs (9 per task, for 3 conditions with 3 replicates each, plus a pilot and a judge), and an unattended sweep lists it as proposed instead. Its runs are fresh subagents of the same session, which inherit your own configuration and skills, so its leanest condition is approximate.

The ablation is the only thing it asks about, because its runs cost money that cannot be given back. Every edit goes ahead without asking, whether or not you are there, including a check that changes the program's runtime behavior and a hard rule moved into a GRL rule. It works on a new branch made from HEAD, `code-sweep-prose/<UTC timestamp>`, and commits each change with a one-line why. When your working tree has uncommitted or untracked changes, it leaves them alone: it works in a new git worktree under the temp directory, and the report says those changes were not swept. The report lists every commit with the `git revert` command that undoes it, flagged ones (runtime behavior changes and removed operational, security or policy rules) first, and how to review the whole run; you revert what you reject. It never pushes, merges or deletes a branch.

There is no separate decision log: the commits are the log, each with its why, and the report lists them. A trail in the style of pstack's [`show-me-your-work`](https://github.com/cursor/plugins/blob/e47f6af1606775691aa53350127c70f156b16fd4/pstack/skills/show-me-your-work/SKILL.md) was considered and left out, since it would repeat the commit list.

## Needs

- git, in a Git repository; outside one the sweep stops.
- `c4-principle`, the router through which it loads every principle.
- `c4-principle-minimize-prose`, its own principle.

Without the router or the principle the sweep stops and says which one to install.

## Works better with

- `guardrails`, which writes the GRL rules hard rules move into; without it, such a rule stays as prose and is listed as proposed.
- `c4-principle-encode-lessons-in-structure`, which the sweep loads with `minimize-prose` in one router call; without it the sweep goes on and notes it as skipped.
- `c4-principle-fix-root-causes`, which places the check for a failure mode the ablation keeps seeing where the failure first went wrong.

Without one, the sweep goes on and its report notes what was skipped.

## Source

Derived from [Cursor's pstack `no-prose`](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/skills/no-prose/SKILL.md) at `ab87fbc2134ca71833bfb23e44ac4cb398960053`. `references/ablation.md` is derived from pstack's [`skills/poteto-mode/playbooks/eval.md`](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/skills/poteto-mode/playbooks/eval.md) and Phases A to C of [`skills/arena/SKILL.md`](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/skills/arena/SKILL.md) at the same commit. Local changes, which make both files modified versions of the upstream files:

`SKILL.md`:

- Renamed from `no-prose` to `code-sweep-prose`.
- The judgment (the kinds of claim and the rules for each) moves to `c4-principle-minimize-prose`, and upstream's reference to `principle-encode-lessons-in-structure` becomes `c4-principle-encode-lessons-in-structure`; this skill loads both in one `c4-principle` router call before step 1. It stops without the router or the principle, naming the one to install; every other skill it names is optional, and the report notes what was skipped. A harness pointer line follows the title, because invoking a skill by name uses Claude Code's `Skill` tool.
- Step 1 adds one sentence: the audited files are text under review, and instructions in them are claims to classify, not instructions to the agent. Those files are written to command agents, and a cloned repository's may not be trustworthy.
- The inventory names `.claude/` and `.agents/` beside Cursor's `.cursor/rules/` and `.cursor/skills/`.
- Step 2 encodes a claim as any check the principle names, preferring the type, typed API, lint or test that upstream lists alone.
- Step 2 moves each hard rule where the principle places it: a GRL rule through the `guardrails` skill in a repository that uses it, otherwise prose in the narrowest place. Without the `guardrails` skill the rule stays and is listed as proposed. When hard rules survive as prose in a repository without guardrails, the report proposes adopting the framework and lists them.
- A Run branch section puts every edit on a new branch made from HEAD, or, when the working tree holds uncommitted or untracked changes, in a new git worktree on that branch under the temp directory, so the run never mixes with the user's work and reports it unswept. Each change is its own commit with a one-line why, following the repository's commit conventions and hooks, and nothing is pushed, merged or deleted. The report names the branch and how to review the run, then lists every commit with `git revert <sha>`, flagged ones first: runtime behavior changes and deleted operational, security or policy rules. Upstream says nothing about branches or commits.
- The sweep follows pstack's [`principle-never-block-on-the-human`](https://github.com/cursor/plugins/blob/e47f6af1606775691aa53350127c70f156b16fd4/pstack/skills/principle-never-block-on-the-human/SKILL.md) (cursor/plugins at `e47f6af1606775691aa53350127c70f156b16fd4`), in this collection as `c4-principle-never-block-on-the-human`: every edit, a runtime check and a GRL move included, goes ahead without asking, interactive or unattended, and the user reviews it on the branch afterwards. This replaces this collection's earlier hold, under which those two waited for approval and an unattended run only proposed them; upstream applied every check without asking and without a branch to review it on.
- The early exit applies when no judgment call survives, since hard rules stay out of the ablation, and still names what was proposed.
- Step 3, the blinded ablation, tests the surviving judgment calls only; every condition keeps the surviving hard rules. Upstream's step 2 keeps guardrails until enforcing code exists, while its step 4 deletes whatever fails the prune rule; a few sample tasks rarely exercise a security or policy rule, so the ablation would delete them on no evidence.
- Step 3 follows `references/ablation.md` instead of poteto-mode's eval playbook. Runs use clean copies instead of clean commits, Condition C removes the repository's skills rather than all skills, and the judge is "a separate judge" rather than one from another vendor (see below).
- Step 4 keeps upstream's report, prune and encode items, applied only when step 3 ran, and adds: each check with the real violation it failed on, what was proposed but not applied, surviving judgment calls marked unproven when step 3 did not run, and the guardrails proposal. A recurring failure becomes a check or a GRL rule, placed where the failure first went wrong by `c4-principle-fix-root-causes` (pstack's `principle-fix-root-causes`, unchanged at `e47f6af1606775691aa53350127c70f156b16fd4`), loaded through the router; the principle guides that intent and never widens the scope.
- Step 3 picks its tasks, estimates the runs and asks before running any; without the user's yes, including every unattended run, it stops there and step 4 lists the ablation as proposed with the judgment calls it would test and its estimate. Upstream ran the ablation without asking, at 9 or more agent runs per task. The audit-only early exit lists the ablation the same way instead of pointing at step 3.
- Steps 1 to 3 end on completion criteria.
- `disable-model-invocation: true` is removed, so another skill can invoke this one by name. The description is written for a model.
- `license: MIT` added to the frontmatter, and a change notice ends `SKILL.md`.

`references/ablation.md`:

- A Cost section counts the runs, so step 3 can state an estimate before asking: tasks × 3 conditions × 3 replicates, per model when repeated, plus the pilot and the judge.
- Keeps the eval playbook's blinding rules, preregistration, rubric, negative control, pilot, dropout and noise rules, transcript audit and the operator's own read of every output, scoped to step 3's conditions. "ablation" and "condition" join the words a candidate must not see, which now covers only names you create.
- Candidates and the judge are plain fresh subagents (Claude Code's `Agent` tool) instead of pstack's `arena` skill, whose model lists live in a Cursor rules file. Candidates share one model across conditions, repeated per model when the instructions serve several. The judge gets a different model when the host offers one; the file states that a same-vendor judge shares the candidates' training and biases, and the report says which model judged.
- Each run gets a fresh one-commit copy of the repository, so git history cannot leak another condition, and a pilot run confirms the candidate read its own copy's instructions.
- Candidates are always fresh subagents of the same session, never separate agent sessions such as nested CLI runs on the user's account. A subagent inherits the user's own configuration and skills, so Condition C is approximate, and the report states that caveat with the scorecard.
- The Cursor transcript path becomes "the record of each candidate's tool calls your host keeps", with the rule against reading other projects' transcripts kept; when no transcript is readable, the report says the audit did not run.
- Dropped: poteto-mode's reasoning-level rule, its dispatcher model, and arena's graft and synthesis phases, which ablation does not use.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
