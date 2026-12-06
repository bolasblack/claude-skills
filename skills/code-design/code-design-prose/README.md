# code-design-prose

A principle for agent-facing instruction text (skills, `CLAUDE.md`, `AGENTS.md`, rules files, prompts). It decides what must not be prose at all: a claim that restates code or an existing check is deleted, a rule a type, lint, test, hook or script can enforce becomes that check, a hard rule no check can catch becomes a GRL rule in a repository that uses the `guardrails` framework, and only judgment calls stay as text. A lesson agents keep breaking is encoded in structure. It loads while such text is being written or edited; `code-sweep-prose` invokes it to sweep existing files on purpose.

## Source

Derived from two skills of [Cursor's pstack plugin](https://github.com/cursor/plugins/tree/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack) at `ab87fbc2134ca71833bfb23e44ac4cb398960053`: the judgment in [`skills/no-prose/SKILL.md`](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/skills/no-prose/SKILL.md) and all of [`skills/principle-encode-lessons-in-structure/SKILL.md`](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/skills/principle-encode-lessons-in-structure/SKILL.md). Local changes, which make `SKILL.md` a modified version of those files:

- The two are merged into one principle. From `no-prose` it takes the kinds of claim (step 1) and the rules of step 2: delete restated claims, encode enforceable ones and delete their prose, keep guardrails until real enforcing code exists, keep always-on root files to universal survivors. `no-prose`'s procedure lives in `code-sweep-prose`.
- "Prose" is defined as agent-facing instruction text, and the opening states why a check beats a sentence. Both are new.
- "Restates" covers what one file or one command already tells the agent, so the principle agrees with guidance that keeps a written copy of an expensive lookup. Upstream deletes any claim that restates code.
- "Hook" joins the kinds of check, beside upstream's types, lints, tests, metadata flags, runtime checks and scripts.
- A fourth kind, the hard rule, splits off upstream's "operational, runtime, security, risk and policy guardrails": a rule whose violation must block but that no check can catch. In a repository with `.agents/guardrails/index.md` it becomes a GRL rule through the `guardrails` skill, invoked by name; elsewhere it stays as prose in the narrowest place every task it governs still reads. "Judgment" is defined as a call a reviewer may reasonably make either way, the same line the `guardrails` skill draws between a practice note and a guardrail. Because it invokes a skill by name, the skill has the harness pointer line.
- A rule counts as encoded once its check fails on a real violation, and its prose stays until then. Upstream states the verification for new checks and the wait for guardrails only.
- The encode-lessons principle's trigger (writing an instruction a second time, a recurring correction) moves into the body and the description. Its "more prominent, with an example" advice applies only to lessons agents keep breaking, so it does not contradict keeping survivors concise.
- `disable-model-invocation: true` (set on the upstream principle) is not carried, so a model loads this while writing instructions and `code-sweep-prose` can invoke it by name. The description is written for a model.
- `license: MIT` added to the frontmatter, and a change notice ends `SKILL.md`.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
