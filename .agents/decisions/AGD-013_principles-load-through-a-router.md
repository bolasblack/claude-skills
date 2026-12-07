---
title: Principles are hidden skills that load through the c4-principle router
description: "skills/c4-principle/ holds one visible router, c4-principle, and hidden c4-principle-<name> principles; a script beside the router resolves one or more principles by name in one call and lists the installed ones; actions load principles only through the router, and need only the router and their own principle."
tags: global
updates: AGD-011
updated_by: AGD-015
---

## Context

A principle (a body of judgment applied while writing, reviewing or debugging code, such as deep-module design or when to keep a comment) is useful in many tasks, but each visible skill puts its description in the model's skill list on every turn. The user wants principles to cost almost no context, the way pstack hides its principle skills, without pstack's always-on poteto-mode, which loads a principle index into every session. People install the router plus whichever principles they pick, into a project or a user folder, so any skill that uses a principle has to cope with the others being absent.

The user also wants several principles loaded in one call (`/c4-principle prove-it-works "attack the premise"`), with the script parsing the whole argument string itself rather than relying on a host's positional arguments, and a found principle still printed when another name is missing.

Each host has its own field for keeping a skill out of the model's list while the user can still type it:

- Claude Code honours `disable-model-invocation: true` in a skill's frontmatter. Grok 1.0.100 honours the same field; its docs: "When true, only your slash command runs the skill -- the model cannot invoke it automatically".
- Codex reads `agents/openai.yaml` beside the skill; Codex 0.172.0's bundled skill-creator docs say `policy.allow_implicit_invocation: false` "keeps the skill available when explicitly invoked as `$skill-name` without adding it to the model context automatically".

## Decision

1. The group `skills/c4-principle/` (an AGD-011 group folder) holds the router `c4-principle` and the principles, each named `c4-principle-<name>`: `design-deep-modules`, `minimize-comments`, `minimize-prose` and `fix-root-causes`. Router and principles share the folder, so `../c4-principle-<name>/SKILL.md` from the router resolves the same in the repository, in the c4 plugin and in a flat install.
2. Every principle is hidden in both ways: `disable-model-invocation: true` in its frontmatter, and `agents/openai.yaml` with `policy.allow_implicit_invocation: false`. The user can still type `/c4-principle-<name>` (Codex: `$c4-principle-<name>`).
3. The router is the only principle-group skill in the model's list. Its description makes the model load it while writing, reviewing or debugging code. `/c4-principle <names>` takes one or more names in one argument string (`/c4-principle prove-it-works "attack the premise"`): each kebab-case word or quoted phrase is one name (`design-deep-modules`, `"design deep modules"`, or the full `c4-principle-design-deep-modules`), so an unquoted phrase is several names. The router passes the argument string exactly as given to `scripts/principle.py` in the router's folder (`CLAUDE_SKILL_DIR`, which the model resolves itself where the host does not fill it), on stdin through a quoted heredoc, so no shell quoting is lost and no host positional-argument support is needed.
4. The script, Python 3 standard library only:
   - with command-line arguments, takes each as one name; otherwise reads stdin (when it is not a terminal) and splits it with POSIX shell rules (`shlex`), an unclosed quote closing at the end of the string;
   - keeps the names in the given order and drops a later duplicate after normalizing (lowercase, runs of whitespace or underscores to `-`, a leading `c4-principle-` removed);
   - for each name found, prints the principle's body without frontmatter, after a header line naming the principle and the folder its relative links resolve against, a blank line between principles;
   - with no name (empty input), lists the installed principles, one per line with a one-line description: the live index, holding only what is installed;
   - checks the normalized name against `[a-z0-9]+(-[a-z0-9]+)*` before building any path;
   - looks in this order, first found wins: the router's sibling folders (from the script's own unresolved path, so a flat or plugin install finds its own siblings); the project's `.claude/skills` and `.agents/skills` in each folder from the working directory up to the project root; the user's `$CLAUDE_CONFIG_DIR/skills` (default `~/.claude/skills`) and `~/.agents/skills`; then the Claude Code and Codex plugin caches, searched at most 6 levels deep. Each skills root may hold a principle flat or one group folder down. The listing reads the same places in the same order, so every listed name resolves;
   - after the principles it found, prints one line per name it cannot find, saying the principle's content cannot be found and the principle may not exist, then lists the installed ones once, and exits 1; a found principle still prints when another name is missing. It prints no install instructions: the name may simply be wrong, and the user chose not to steer a typo toward an install.
5. An action (a `code-sweep-*` skill, or any other skill that applies a principle) loads a principle only through the router, the `Skill` tool on `c4-principle` with the principle's name as the argument, never by the principle's own name. An action that needs several principles at the same point loads them in one call, naming each in kebab case.
6. Dependencies:
   - Required: an action needs the router and its own principle. When either is missing (no `c4-principle` skill, or the router does not print the principle), the action stops and names the one it lacks; there it may say what to install. When one call also names an optional principle the router cannot find, the action follows the ones it printed and notes the missing one as skipped.
   - Optional: every other skill an action uses, other principles included, is used when installed; when it is not, the action goes on and says in its result what it skipped.
   - Each such skill's README lists its required skills under "Needs" and its optional ones under "Works better with".

## Consequences

- Hiding depends on each host honouring its field. Claude Code, Codex and Grok do; OpenCode and pi were not checked, so whether principles show in their skill lists is unverified.
- A model that tries to invoke a principle directly is refused by the host, so every caller goes through the router; a skill step that invokes a principle by its own name fails at that step.
- Adding a principle needs no edit to the router or to the other principles: the script lists and resolves siblings when it runs.
- The lookup outside the router's folder reads fixed skill roots and plugin caches; a host that installs skills elsewhere finds only the router's siblings.
- Each action carries a stop path for the two required skills and a skip note for each optional one.
