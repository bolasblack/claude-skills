# code-sweep

Run the three code-sweep actions over one scope in one go and get one combined result:

1. `code-sweep-comments` strips comments and fixes the code they covered for.
2. `code-sweep-prose` turns enforceable rules in agent-facing prose into checks and deletes what restates code.
3. `code-sweep-modules` finds shallow modules worth deepening and asks which one to explore.

The first two replace text with structure: a comment or a rule becomes a name, a type, a test or a lint. The third improves the structure itself. Each action also runs alone.

## Needs

At least one of the three actions, with what that action's own README lists under Needs. Outside a Git repository it still runs, but cannot tell the passes' edits apart.

## Works better with

All three actions. Each pass is optional: the sweep runs whichever are installed and notes the rest as skipped.

## What the sweep owns

- **One scope** for all three. Their own defaults disagree (the current branch's diff, the repository root, recently changed code), so the sweep asks once when the user names none, stops when no one can answer, and passes the answer to every pass with any approval the user gave up front.
- **The order.** Comments first, because that pass edits code and its root-cause fixes change what the other two read. Prose second, so its "restates the code" test compares prose against the cleaned code; the sweep tells it to keep the `GLOSSARY.md` terms and the AGD decisions in `.agents/decisions/`, which the modules pass reads next. Modules last, because it reads the code after both and ends in an open-ended conversation about one candidate, which would otherwise hold the other two passes behind it. On a whole-repository scope the sweep names no direction, so the modules pass still finds the hot spots in the commit history.
- **The merge, and nothing else.** The sweep edits no file itself; a defect a later pass finds in an earlier pass's edits is reported against the earlier pass. It snapshots the working tree between passes, through a temporary index, so each pass's files can be told apart, even a file another pass already changed. It lists every item needing action once under Open, filing an item under the first modules candidate that covers its code, and lists the judgment calls the prose pass kept separately under Kept.

The comments pass takes its own checkpoint of the working tree before its subagent edits anything. The sweep's first snapshot is the same tree, and both commands give the same tree id, but the sweep still takes its own: reusing the checkpoint would tie the sweep to how that pass words its report, and leave the sweep without a starting tree whenever that pass is missing or fails early. The extra snapshot is one command.

Everything else stays with the three actions: how each pass works, the questions each asks, and each pass's report. The sweep repeats none of their rules.
