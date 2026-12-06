# grill-me

A self-contained interviewing skill for stress-testing plans and designs through one question at a time, recommended answers, and a decision tree with a clear stopping condition.

## Source

Adapted from Matt Pocock's [`grill-me`](https://github.com/mattpocock/skills/blob/3cca18b368ae95cdbdebbff572ccafa662551015/skills/productivity/grill-me/SKILL.md) and [`grilling`](https://github.com/mattpocock/skills/blob/3cca18b368ae95cdbdebbff572ccafa662551015/skills/productivity/grilling/SKILL.md) (`skills/productivity/` at `3cca18b`, upstream `main` when this skill was written on 2026-09-07).

Upstream `grill-me` only hands the interview to the `grilling` skill. This version is rewritten as one self-contained skill: it asks one question at a time instead of a numbered round of questions, looks facts up itself instead of dispatching sub-agents, and ends with a summary of the agreed direction for the user to confirm. It needs neither the upstream `grilling` skill nor a sub-agent tool.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
