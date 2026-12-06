# Blinded ablation

How to count step 3's runs, keep them blind, run them, and grade them. Step 3 sets the tasks, the prune rule and the conditions. Scale the design to the change: use only the controls that can change the prune decision.

## Cost

Count the runs before asking: tasks × 3 conditions × 3 replicates, with a negative-control task counted as a task, times the number of models when each task repeats per model; plus 1 pilot run, and 1 judge run, or 2 for pairwise judging, unless the probe tests decide. One task on one model is 9 + 1 + 1 = 11 runs; two tasks with a negative control, 27 + 1 + 1 = 29.

## Blinding

- No `eval`, `test`, `judge`, `experiment`, `rubric`, `score`, `compare`, `benchmark`, `candidate`, `ablation` or `condition` in any directory, file, branch or prompt you create that a candidate sees.
- The candidate prompt looks like an organic user request. State the goal, not the meta.
- No chain-eliciting cues. Don't ask the candidate which skills, rules or files it applied. Ask for design notes generally, and grade rule-following from code shape and the files it really read, not self-report.
- Use project-shaped directory names a user might pick.
- Don't tell a candidate other candidates exist.
- The judge can know it's judging, but sees outputs by sanitized label only, never by condition or model name.
- One judge scores every condition in a single pass on one scale, blind to which condition each output came from. For pairwise judging, swap A/B order across two passes (count order flips as ties) to cancel position bias, and check whether winners are simply longer (verbosity bias).

## Set up

1. Freeze the conditions, tasks, probe tests, exclusion rule and prune rule before any run. Write a 3-6 criterion rubric only for subjective dimensions a judge must score. Hold both back from candidates. Add a negative-control task when the prose could over-trigger or bloat unrelated work.
2. Give each run its own copy of the repository, outside it: the tree as step 2 left it, with that condition's text removed, committed as the only commit of a fresh `git init`, so its history holds no other condition.
3. Pilot one Condition A run first. Rule out ceiling or floor effects, confirm from its transcript that it read its own copy's instructions and skills, and note what it inherited from your session.

## Run

Spawn each candidate as a fresh subagent of this session (in Claude Code, the `Agent` tool) that gets only its prompt from you, all of them at once and in the background where the host allows, each in its own copy with the same prompt. Candidates are always subagents, never separate agent sessions. A subagent inherits what your session loaded, such as the user's own configuration and skills, so every condition carries that text and Condition C is approximate; state this caveat with the scorecard. Use the same model for every condition, by default your session's; when the repository's instructions serve several models, repeat each task on each model the host offers. When a run produces nothing, carry on with the rest and report the dropout. Report totals over all assigned runs before any slice that drops runs, and call a gap inside the replicate spread inconclusive.

## Grade

1. Run the probe tests first. When they decide the prune rule, skip the judge.
2. Otherwise spawn one fresh read-only subagent as the judge, with the sanitized outputs and the rubric only. It scores each output on each rubric criterion. When your host offers another model, give the judge a model other than the candidates' (in Claude Code, the `Agent` tool's `model`). A judge from the candidates' own vendor shares their training: it tends to prefer outputs that read like its own and to miss the errors they share. Report which model judged and whether it shares the candidates' vendor, and let the probe tests outweigh it.
3. For the transcript audit, read the record of each candidate's tool calls that your host keeps for that run. Read only the runs you started; never search across other sessions' or projects' transcripts, which hold unrelated private work. When the host keeps no transcript you can read, report that the audit did not run.
4. Read every candidate output yourself, end to end, and compare it with the judge's verdict. Disagreement means a biased model or an ambiguous rubric. When the output is prose or judgment a person reads, include blinded pairs from Conditions A and C so the user can judge quality directly.
5. Delete the copies once step 4's report is written.

<!-- Modified from cursor/plugins pstack/skills/poteto-mode/playbooks/eval.md and pstack/skills/arena/SKILL.md at ab87fbc2134ca71833bfb23e44ac4cb398960053 (MIT, Copyright (c) 2026 Lauren Tan); changes listed in README.md. -->
