# c4-principle

The router for principles: code design, testing, verification, planning, product judgment and how an agent works. Each principle (`c4-principle-<name>`) is a hidden skill: the model does not see it in its skill list, so an installed principle costs no context until it is used. This router is the one skill the model sees. It loads it while writing, reviewing or debugging code, planning or verifying work, or weighing product tradeoffs, lists the principles present with the line that says when each applies, and loads the ones that bear on the work. You can also ask for them by name, several in one call: `/c4-principle design-deep-modules "fix root causes"` (Codex: `$c4-principle design-deep-modules "fix root causes"`). Each kebab-case word or quoted phrase is one name, with or without the `c4-principle-` prefix; an unquoted phrase is several names. Typed with no names, `/c4-principle` only lists the principles present and loads none.

A bundled script, `scripts/principle.py`, reads the argument string on stdin, splits it the way a shell does, and prints each principle's body under a header naming the principle and its folder and a line with the principle's description, in the order given and once per principle. It looks beside the router first, then in the project's `.claude/skills` and `.agents/skills` (from the working directory up to the project root), then in your `$CLAUDE_CONFIG_DIR/skills` (default `~/.claude/skills`) and `~/.agents/skills`, then in the Claude Code and Codex plugin caches. The list with no name covers the same places, so whatever it shows also loads. Each name it cannot find gets its own line saying the principle cannot be found and may not exist, after the principles it did find; then it lists the principles present, once.

The `code-sweep-*` actions load their principles through this router.

## Needs

Nothing. Python 3 runs the script; it uses only the standard library.

## Works better with

The principles it loads. Install the ones you want beside it:

- `c4-principle-design-deep-modules`: deep modules, seams and testable interfaces.
- `c4-principle-minimize-comments`: which comments to write, keep or delete.
- `c4-principle-minimize-prose`: which agent instructions become checks, guardrails or short text.
- `c4-principle-fix-root-causes`: fix a fault where it starts, not where it surfaces.
- `c4-principle-attack-the-premise`: after repeated failed fixes, test the premise they share.
- `c4-principle-boundary-discipline`: validate at system boundaries, trust the types inside.
- `c4-principle-branch-on-the-fact-not-a-proxy`: branch on the real fact, not a correlated proxy.
- `c4-principle-build-the-lever`: build the tool that does or proves non-trivial work.
- `c4-principle-encode-lessons-in-structure`: turn a recurring lesson into a check, not more text.
- `c4-principle-experience-first`: choose the user's experience over implementation convenience.
- `c4-principle-explain-the-number`: find what limits a measured number before trusting it.
- `c4-principle-judge-by-what-it-does`: establish behavior by observing the running system.
- `c4-principle-make-operations-idempotent`: converge to the same state however often an operation runs.
- `c4-principle-migrate-callers-then-delete-legacy-apis`: migrate callers and delete the old API in one wave.
- `c4-principle-minimize-reader-load`: cut the layers and hidden state a reader must trace.
- `c4-principle-model-the-domain`: encode the domain in data structures instead of branches.
- `c4-principle-never-block-on-the-human`: proceed on reversible work; confirm only the irreversible.
- `c4-principle-one-owner-per-truth`: give each piece of shared state one owner.
- `c4-principle-pass-facts-not-decisions`: send complete facts and let the owner decide.
- `c4-principle-prove-it-works`: verify the real artifact before declaring done.
- `c4-principle-redesign-from-first-principles`: redesign as if a new requirement was there from the start.
- `c4-principle-separate-before-serializing-shared-state`: give each writer its own state before adding a lock.
- `c4-principle-sequence-verifiable-units`: work in small units that each end in a checked state.
- `c4-principle-state-the-situation`: name contracts after what is true.
- `c4-principle-subtract-before-you-add`: remove complexity first, then build.
- `c4-principle-test-behavior-not-implementation`: assert what users observe, not the internals.
- `c4-principle-type-system-discipline`: let the compiler reject impossible states.

Without any, the router lists none and loads none.
