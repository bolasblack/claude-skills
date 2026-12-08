---
name: c4-principle
description: "Load the principles that bear on the work. Use while writing, reviewing or debugging code, planning or verifying work, weighing product tradeoffs, or for /c4-principle <names>."
---

# C4 Principle

In Codex or Grok, read the adapter for your host once per session before you follow this skill: `../../../docs/harness/codex.md` or `../../../docs/harness/grok.md`, relative to this file. If it is missing, follow the skill as written.

A principle is a hidden skill that this router loads; the model's skill list does not show it. Resolve `CLAUDE_SKILL_DIR` to the folder that holds this `SKILL.md`; supply that path yourself when the host does not fill it.

## With names

The names are this skill's argument string, from the user (`/c4-principle prove-it-works "attack the premise"`) or from the skill that sent you here. Each kebab-case word or quoted phrase is one name, and one call loads several. Put the argument string between the heredoc lines exactly as given, quotes included:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/principle.py" <<'ARGS'
<the argument string, exactly as given>
ARGS
```

It prints each principle under a header line that names it and its folder, followed by the principle's description, which says when it applies. Follow every printed principle for the rest of the task, and resolve its relative links against the folder in its header.

## With no name

Run the same command with nothing between the heredoc lines. It lists the principles present, each with the line that says when it applies.

- When the user typed `/c4-principle` with no names, show them that list and stop: load nothing.
- When you loaded this skill yourself, or a skill sent you here without names, pick every principle that bears on the work at hand, run the command once with their names, and follow them as above.

## When a principle cannot be found

After the principles it found, the script prints one line for each name it cannot find, saying the principle cannot be found and may not exist, then the list of principles present, and exits 1. Follow the principles it printed. Tell whoever asked which names are missing: the user, or the skill that sent you here, which decides what happens next. A principle's content is only what the script prints; never write one from memory.
