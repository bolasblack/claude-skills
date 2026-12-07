---
name: c4-principle
description: "Load the code principles that bear on the work. Use while writing, reviewing or debugging code, or for /c4-principle <name>."
---

# C4 Principle

In Codex or Grok, read the adapter for your host once per session before you follow this skill: `../../../docs/harness/codex.md` or `../../../docs/harness/grok.md`, relative to this file. If it is missing, follow the skill as written.

A principle is a hidden skill that this router loads; the model's skill list does not show it. Resolve `CLAUDE_SKILL_DIR` to the folder that holds this `SKILL.md`; supply that path yourself when the host does not fill it.

## With a name

The name is this skill's argument, from the user (`/c4-principle design deep modules`) or from the skill that sent you here. Words and kebab case both work. Run the command with that name:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/principle.py" <name>
```

It prints one line naming the principle's folder, then the principle. Follow the printed principle for the rest of the task, and resolve its relative links against that folder.

## With no name

Run the same command with no name. It lists the principles present, each with the line that says when it applies. For each principle that bears on the code at hand, run the command again with its name and follow it as above.

## When a principle cannot be found

The script exits 1 and says the principle cannot be found. Say so to whoever asked: the user, or the skill that sent you here, which decides what happens next. A principle's content is only what the script prints; never write one from memory.
