# c4-principle-minimize-prose

A hidden principle for agent-facing instruction text (skills, `CLAUDE.md`, `AGENTS.md`, rules files, prompts). It decides what must not be prose at all: a claim that restates code or an existing check is deleted, a rule a type, lint, test, hook or script can enforce becomes that check, a hard rule no check can catch becomes a GRL rule in a repository that uses the `guardrails` framework, and only judgment calls stay as text. A lesson agents keep breaking is encoded in structure, by the `encode-lessons-in-structure` principle, which this one loads through the router. The model loads it through the `c4-principle` router while such text is being written or edited, and `code-sweep-prose` loads it the same way to sweep existing files on purpose. You can still run it yourself as `/c4-principle-minimize-prose` (Codex: `$c4-principle-minimize-prose`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.
- `c4-principle-encode-lessons-in-structure`: the principle this one loads through the router for a lesson that keeps coming back. Without it, this principle goes on and says it was skipped.
- `code-sweep-prose`: the action that sweeps existing instruction files with this principle.
- `guardrails`: in a repository that uses the guardrails framework, hard rules become GRL rules through it. Without it, they stay as prose and the principle reports that they were not moved.

## Source

Derived from the judgment in [`skills/no-prose/SKILL.md`](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/skills/no-prose/SKILL.md) of [Cursor's pstack plugin](https://github.com/cursor/plugins/tree/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack) at `ab87fbc2134ca71833bfb23e44ac4cb398960053`. It used to carry all of pstack's `principle-encode-lessons-in-structure` as well; that principle is now in this collection as `c4-principle-encode-lessons-in-structure`, upstream's text at `ea32d9562a1c9f077d7cdd3be53d07383eb18866`, the last version before upstream cut its core rules, and this one loads it through the router instead. Local changes, which make `SKILL.md` a modified version of `no-prose`:

- From `no-prose` it takes the kinds of claim (step 1) and the rules of step 2: delete restated claims, encode enforceable ones and delete their prose, keep guardrails until real enforcing code exists, keep always-on root files to universal survivors. `no-prose`'s procedure lives in `code-sweep-prose`.
- "Prose" is defined as agent-facing instruction text, and the opening states why a check beats a sentence. Both are new.
- "Restates" covers what one file or one command already tells the agent, so the principle agrees with guidance that keeps a written copy of an expensive lookup. Upstream deletes any claim that restates code.
- "Hook" joins the kinds of check, beside upstream's types, lints, tests, metadata flags, runtime checks and scripts.
- A fourth kind, the hard rule, splits off upstream's "operational, runtime, security, risk and policy guardrails": a rule whose violation must block but that no check can catch. In a repository with `.agents/guardrails/index.md` it becomes a GRL rule through the `guardrails` skill, invoked by name, and stays as prose, reported as not moved, when that skill is not available; elsewhere it stays as prose in the narrowest place every task it governs still reads. "Judgment" is defined as a call a reviewer may reasonably make either way, the same line the `guardrails` skill draws between a practice note and a guardrail. Because it invokes a skill by name, the skill has the harness pointer line.
- A rule counts as encoded once its check fails on a real violation, and its prose stays until then. Upstream states the verification for new checks and the wait for guardrails only.
- The "Encode lessons in structure" section loads `encode-lessons-in-structure` through the `c4-principle` router, unless the session already has it, and goes on, saying it was skipped, when the router cannot find it. Around that pointer it keeps two local lines: prose left beside its check is a second copy that drifts, and the principle's "more prominent, with an example" advice applies only to lessons agents keep breaking, so it does not contradict keeping survivors concise. The description keeps the trigger "when an agent needs the same correction again", the case that principle covers.
- `disable-model-invocation: true`, set on the upstream principle, is kept, and `agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`, so Claude Code, Grok and Codex keep the principle out of the model's skill list. The model and `code-sweep-prose` load it through the `c4-principle` router, and a person can still invoke it by name. The name is `c4-principle-minimize-prose`, the H1 is "C4 Principle: Minimize Prose", and the description is one "Apply when …" line, which the router's list of principles shows.
- `license: MIT` added to the frontmatter, and a change notice ends `SKILL.md`.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
