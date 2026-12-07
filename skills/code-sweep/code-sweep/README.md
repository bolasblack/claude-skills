# code-sweep

Run the three code-sweep actions over one scope in one go and get one combined result:

1. `code-sweep-comments` strips comments and fixes the code they covered for.
2. `code-sweep-prose` turns enforceable rules in agent-facing prose into checks and deletes what restates code.
3. `code-sweep-modules` finds shallow modules worth deepening and asks which one to explore.

The first two replace text with structure: a comment or a rule becomes a name, a type, a test or a lint. The third improves the structure itself. Each action also runs alone.

The sweep never stops to ask about an edit, whether or not you are there; only the prose pass's blinded ablation, which spends money, asks first. All edits land on one new branch made from HEAD, `code-sweep/<UTC timestamp>`, one commit per change with a one-line why, or in a new git worktree on that branch under the temp directory when your working tree has uncommitted or untracked changes, which are then not swept. The combined result lists every commit from every pass with the `git revert` command that undoes it, all flagged ones first (behavior-changing fixes and deleted security, operational or policy comments or rules), and how to review the whole run; you revert what you reject. Nothing is pushed, merged or deleted.

There is no separate decision log: the commits are the log, each with its why, and the combined result lists them. A trail in the style of pstack's [`show-me-your-work`](https://github.com/cursor/plugins/blob/e47f6af1606775691aa53350127c70f156b16fd4/pstack/skills/show-me-your-work/SKILL.md) was considered and left out, since it would repeat the commit list. The never-ask rule follows pstack's [`principle-never-block-on-the-human`](https://github.com/cursor/plugins/blob/e47f6af1606775691aa53350127c70f156b16fd4/pstack/skills/principle-never-block-on-the-human/SKILL.md) (cursor/plugins at `e47f6af1606775691aa53350127c70f156b16fd4`), in this collection as `c4-principle-never-block-on-the-human` and replaces the approvals the sweep used to pass to every pass up front.

## Needs

At least one of the three actions, with what that action's own README lists under Needs. Outside a Git repository it runs only the modules pass, since the other two commit their edits.

## Works better with

All three actions. Each pass is optional: the sweep runs whichever are installed and notes the rest as skipped.

## What the sweep owns

- **One scope** for all three. Their own defaults disagree (the current branch's diff, the repository root, recently changed code), so the sweep asks once when the user names none, stops when no one can answer, and passes the answer to every pass.
- **One run branch** for all three. The sweep makes it, or its worktree, and tells each pass to work there instead of making its own, so the whole run is one branch to review.
- **The order.** Comments first, because that pass edits code and its root-cause fixes change what the other two read. Prose second, so its "restates the code" test compares prose against the cleaned code; the sweep tells it to keep the `GLOSSARY.md` terms and the AGD decisions in `.agents/decisions/`, which the modules pass reads next. Modules last, because it reads the code after both and ends in an open-ended conversation about one candidate, which would otherwise hold the other two passes behind it. On a whole-repository scope the sweep names no direction, so the modules pass still finds the hot spots in the commit history.
- **The merge, and nothing else.** The sweep edits no file itself; a defect a later pass finds in an earlier pass's edits is reported against the earlier pass. Each pass commits its own edits, so the commits since the HEAD noted before a pass are that pass's, even on a file another pass already changed; the sweep checks them against the pass's report. It merges the passes' commit lists into one, all flagged commits first, lists every item needing action once under Open, filing an item under the first modules candidate that covers its code, and lists the judgment calls the prose pass kept separately under Kept.

Everything else stays with the three actions: how each pass works, the questions each asks, and each pass's report. The sweep repeats none of their rules.
