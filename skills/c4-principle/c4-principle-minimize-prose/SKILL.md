---
name: c4-principle-minimize-prose
description: "Apply when writing or editing agent-facing instructions (a skill, CLAUDE.md, AGENTS.md, a rules file or a prompt), or when an agent needs the same correction again."
disable-model-invocation: true
license: MIT
---

# C4 Principle: Minimize Prose

In Codex or Grok, read the adapter for your host once per session before you follow this skill: `../../../docs/harness/codex.md` or `../../../docs/harness/grok.md`, relative to this file. If it is missing, follow the skill as written.

Prose here is agent-facing instruction text: skills, `CLAUDE.md` and `AGENTS.md`, rules files, prompts, agent docs. An agent can skip or misread a sentence and nothing reports it; a check fails every time its rule is broken. Prose holds only what no structure can hold.

## Four kinds of claim

Judge each claim on its own, not the file it sits in:

- **Restates.** It repeats what one file or one command already tells the agent: code, types, a package script, `--help` output, or a rule an existing compiler or linter check enforces. Delete it; the source stays true and the copy drifts.
- **Enforceable.** A type, typed API, lint, test, hook, metadata flag, runtime check or script can catch a violation. Encode it as that check and delete the prose. A lint whose error message names the replacement teaches the rule at the moment it is broken.
- **Hard rule.** A violation must block, but no check can catch it: an operational, runtime, security, risk or policy rule. In a repository that uses the guardrails framework (it has `.agents/guardrails/index.md`), it becomes a GRL rule: invoke the `guardrails` skill by name through your host's skill mechanism to write it, then delete the prose. When that skill is not available, the rule stays as prose and you report that it was not moved. Elsewhere it stays as prose, in the narrowest place that every task it governs still reads.
- **Judgment.** A call a reviewer may reasonably make either way. It stays as text, as short as it can be.

## Encode lessons in structure

Load the `encode-lessons-in-structure` principle through the `c4-principle` router (invoke the `c4-principle` skill by name with `encode-lessons-in-structure` as its argument), unless this session already has it, and follow it with this one. When the router cannot find it, go on and say that it was skipped. Prose left beside its check is a second copy that drifts.

A rule is encoded once its check fails on a real violation; until then, its prose stays. A hard rule leaves prose only for a GRL rule, or for real enforcing code that exists and passes verification. A sketch of code you have not read replaces none of them.

Its advice to make a lesson more prominent applies only to a lesson agents keep breaking; every other survivor stays concise.

## Where survivors live

Always-on root files such as `AGENTS.md` and `CLAUDE.md` hold only the survivors that bear on nearly every task. Task-specific judgment goes in an on-demand skill or a path-scoped rule.

<!-- Modified from cursor/plugins pstack/skills/no-prose/SKILL.md at ab87fbc2134ca71833bfb23e44ac4cb398960053 (MIT, Copyright (c) 2026 Lauren Tan); changes listed in README.md. -->
