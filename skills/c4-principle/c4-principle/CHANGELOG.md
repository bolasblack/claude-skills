# Changelog

## 2026-12-07

### Add the c4-principle router

- **Changed:** Add `c4-principle`, the one visible skill of the `skills/c4-principle/` group. Its bundled `scripts/principle.py` prints a principle's body after a line naming its folder (`/c4-principle design deep modules`; words or kebab case, with or without the `c4-principle-` prefix), or with no name lists the principles present with their descriptions. It looks beside the router, then in the project's and the user's `.claude/skills` and `.agents/skills`, flat or in one group folder, then in the Claude Code and Codex plugin caches at most 6 folders deep. A name that is not found, or is not kebab case after normalizing, exits 1 with a message that the principle cannot be found and may not exist, followed by the list; it prints no install instructions. The model loads the router while writing, reviewing or debugging code, and the `code-sweep-*` actions load their principles through it.
- **Why:** The user wanted principles to cost almost no context, the way pstack hides its principle skills, without pstack's always-on mode: principles stay hidden from the model's skill list, and one small router loads whichever are installed. People pick which skills to install into a project, so the list shows only what is present. The user chose not to print install instructions when a principle is missing, because the name may simply be wrong.
