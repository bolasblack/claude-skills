# c4-principle

The router for code principles. Each principle (`c4-principle-<name>`) is a hidden skill: the model does not see it in its skill list, so an installed principle costs no context until it is used. This router is the one skill the model sees. It loads it while writing, reviewing or debugging code, lists the principles present with the line that says when each applies, and loads the ones that bear on the work. You can also ask for one by name: `/c4-principle design deep modules` (Codex: `$c4-principle design deep modules`); words and kebab case both work, with or without the `c4-principle-` prefix.

A bundled script, `scripts/principle.py`, finds the principle and prints its body after a line naming its folder. It looks beside the router first, then in the project's `.claude/skills` and `.agents/skills` (from the working directory up to the project root), then in your `$CLAUDE_CONFIG_DIR/skills` (default `~/.claude/skills`) and `~/.agents/skills`, then in the Claude Code and Codex plugin caches. The list with no name covers the same places, so whatever it shows also loads. When a principle cannot be found, the script says so and that it may not exist, and lists the principles it did find.

The `code-sweep-*` actions load their principles through this router.

## Needs

Nothing. Python 3 runs the script; it uses only the standard library.

## Works better with

The principles it loads. Install the ones you want beside it:

- `c4-principle-design-deep-modules`: deep modules, seams and testable interfaces.
- `c4-principle-minimize-comments`: which comments to write, keep or delete.
- `c4-principle-minimize-prose`: which agent instructions become checks, guardrails or short text.
- `c4-principle-fix-root-causes`: fix a fault where it starts, not where it surfaces.

Without any, the router lists none and loads none.
