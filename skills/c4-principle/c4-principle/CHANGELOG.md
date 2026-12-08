# Changelog

## 2026-12-08

### List only when the user asks with no names

- **Changed:** When the user types `/c4-principle` with no names, the router shows the list of principles present and loads nothing. When the model loads the router on its own, or another skill sends it without names, it still picks the principles that bear on the work and loads them.
- **Why:** A user who types the bare command usually wants to see what is installed; loading principles they did not choose adds context they did not ask for.

## 2026-12-07

### Print each principle's description under its header

- **Changed:** `scripts/principle.py` prints a loaded principle's frontmatter description on the line under its `===` header, before the body; a principle with no description gets no such line. The router's `SKILL.md` says so.
- **Why:** The script prints bodies without frontmatter, and pstack's principles often keep their trigger and a summary of the rule only in the description (`encode-lessons-in-structure` says when it applies nowhere else), so a loaded principle lost them. AGD-015 records this.

### Widen the router beyond code

- **Changed:** The description reads "Load the principles that bear on the work. Use while writing, reviewing or debugging code, planning or verifying work, weighing product tradeoffs, or for /c4-principle <names>." With no name given, the model picks the principles that bear on the work at hand rather than the code at hand. The README lists the 18 principles imported from pstack beside the first four.
- **Why:** The user imported 18 of pstack's principles, and some are not about code: `experience-first` governs product tradeoffs, `never-block-on-the-human` how an agent works, `prove-it-works` and `explain-the-number` verification. The router's script and tests needed no change: it lists and resolves whatever principles sit beside it.

### Add the c4-principle router

- **Changed:** Add `c4-principle`, the one visible skill of the `skills/c4-principle/` group. Its bundled `scripts/principle.py` takes several principles in one call (`/c4-principle prove-it-works "attack the premise"`): the model passes the skill's argument string on stdin through a quoted heredoc, and the script splits it the way a POSIX shell does, so each kebab-case word or quoted phrase is one name, with or without the `c4-principle-` prefix, and an unclosed quote closes at the end. It keeps the given order, drops later duplicates, and prints each principle's body under a header naming it and its folder; with no name it lists the principles present with their descriptions. It looks beside the router, then in the project's and the user's `.claude/skills` and `.agents/skills`, flat or in one group folder, then in the Claude Code and Codex plugin caches at most 6 folders deep. Each name that is not found, or is not kebab case after normalizing, gets its own line saying the principle cannot be found and may not exist, after the principles that were found; the list follows once, and the script exits 1. It prints no install instructions. The model loads the router while writing, reviewing or debugging code, and the `code-sweep-*` actions load their principles through it.
- **Why:** The user wanted principles to cost almost no context, the way pstack hides its principle skills, without pstack's always-on mode: principles stay hidden from the model's skill list, and one small router loads whichever are installed. People pick which skills to install into a project, so the list shows only what is present. The user chose not to print install instructions when a principle is missing, because the name may simply be wrong. The user wanted several principles loaded in one call, with the script parsing the whole argument string itself rather than relying on the host's positional arguments, so a found principle still prints when another name is missing.
