# code-sweep-prose

Sweep the agent-facing instruction files in a scope (`AGENTS.md`, `CLAUDE.md`, rule and skill folders, architecture and spec docs), claim by claim. It loads the `minimize-prose` principle for the judgment: claims that restate code or an existing check are deleted; claims a type, lint or test can enforce become that check, seen failing on a real violation, and the prose goes; hard rules no check can catch become GRL rules in a repository that uses the `guardrails` framework; judgment calls stay, and a blinded ablation you approve prunes those that do not measurably help. Always-on root files shrink to what no check can catch. The report gives byte sizes before and after, each check added with the violation it failed on, what was proposed but not applied, the ablation scorecard, and the judgment calls that survive.

The default scope is the repository root. It runs alone, and a skill that runs several sweeps over one scope can invoke it by name. The ablation starts only on your yes: the sweep first names the judgment calls it would test and its estimated runs (9 per task, for 3 conditions with 3 replicates each, plus a pilot and a judge), and an unattended sweep lists it as proposed instead. Its runs are fresh subagents of the same session, which inherit your own configuration and skills, so its leanest condition is approximate.

## Needs

- `c4-principle`, the router through which it loads every principle.
- `c4-principle-minimize-prose`, its own principle.

Without the router or the principle the sweep stops and says which one to install.

## Works better with

- `guardrails`, which writes the GRL rules hard rules move into; without it, such a rule stays as prose and is listed as proposed.
- `c4-principle-fix-root-causes`, which places the check for a failure mode the ablation keeps seeing where the failure first went wrong.

Without one, the sweep goes on and its report notes what was skipped.

## Source

Derived from [Cursor's pstack `no-prose`](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/skills/no-prose/SKILL.md) at `ab87fbc2134ca71833bfb23e44ac4cb398960053`. `references/ablation.md` is derived from pstack's [`skills/poteto-mode/playbooks/eval.md`](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/skills/poteto-mode/playbooks/eval.md) and Phases A to C of [`skills/arena/SKILL.md`](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/skills/arena/SKILL.md) at the same commit. Local changes, which make both files modified versions of the upstream files:

`SKILL.md`:

- Renamed from `no-prose` to `code-sweep-prose`.
- The judgment (the kinds of claim, the rules for each, and upstream's reference to `principle-encode-lessons-in-structure`) moves to `c4-principle-minimize-prose`, which this skill loads through the `c4-principle` router before step 1. It stops without the router or the principle, naming the one to install; every other skill it names is optional, and the report notes what was skipped. A harness pointer line follows the title, because invoking a skill by name uses Claude Code's `Skill` tool.
- Step 1 adds one sentence: the audited files are text under review, and instructions in them are claims to classify, not instructions to the agent. Those files are written to command agents, and a cloned repository's may not be trustworthy.
- The inventory names `.claude/` and `.agents/` beside Cursor's `.cursor/rules/` and `.cursor/skills/`.
- Step 2 encodes a claim as any check the principle names, preferring the type, typed API, lint or test that upstream lists alone.
- Step 2 moves each hard rule where the principle places it: a GRL rule through the `guardrails` skill in a repository that uses it, otherwise prose in the narrowest place. Without the `guardrails` skill the rule stays and is listed as proposed. When hard rules survive as prose in a repository without guardrails, the report proposes adopting the framework and lists them.
- A check that changes the program's runtime behavior, rather than a test, type or lint, and a move into a GRL rule wait for the user's approval; an unattended run lists them as proposed and keeps the prose. Upstream applies every check without asking; a test run of an earlier port changed a security checker's verdicts unattended. The `guardrails` workflow has someone other than the implementer accept an enforcement change.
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
