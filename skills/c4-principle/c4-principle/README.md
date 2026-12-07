# c4-principle

The router for code principles. Each principle (`c4-principle-<name>`) is a hidden skill: the model does not see it in its skill list, so an installed principle costs no context until it is used. This router is the one skill the model sees. It loads it while writing, reviewing or debugging code, lists the principles present with the line that says when each applies, and loads the ones that bear on the work. You can also ask for them by name, several in one call: `/c4-principle design-deep-modules "fix root causes"` (Codex: `$c4-principle design-deep-modules "fix root causes"`). Each kebab-case word or quoted phrase is one name, with or without the `c4-principle-` prefix; an unquoted phrase is several names.

A bundled script, `scripts/principle.py`, reads the argument string on stdin, splits it the way a shell does, and prints each principle's body under a header naming the principle and its folder, in the order given and once per principle. It looks beside the router first, then in the project's `.claude/skills` and `.agents/skills` (from the working directory up to the project root), then in your `$CLAUDE_CONFIG_DIR/skills` (default `~/.claude/skills`) and `~/.agents/skills`, then in the Claude Code and Codex plugin caches. The list with no name covers the same places, so whatever it shows also loads. Each name it cannot find gets its own line saying the principle cannot be found and may not exist, after the principles it did find; then it lists the principles present, once.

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
