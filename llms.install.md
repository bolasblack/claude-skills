# Installation Guide for AI Agents

You are helping a user install extensions from the claude-skills collection.
Follow this workflow step by step.

## Step 0: Choose the install method

Ask the user to pick one, unless their message already names it:

> Install with:
> 1. **The `c4` plugin**: every public skill, agent and command at once, for Claude Code, Codex or Grok. Updates through the CLI.
> 2. **The install script**: pick individual extensions, or install pi extensions, for OpenCode or pi, or into one project.

Codex has no plugin agents, so in Codex the plugin brings each agent as a skill of the same name that runs the agent in a subagent. Pi extensions always go through the install script. The `mise-env` skill installs only as its own Claude Code plugin, `mise-env@c4`; the install script and `npx skills` do not carry it, so when the user wants it, use the plugin install for it. Use one method per machine: a skill or agent installed both ways appears twice, and a skill's hooks run twice.

- **Plugin** → follow [Plugin install](#plugin-install) instead of Steps 1–4.
- **Install script** → continue with Step 1.

## Step 1: Gather context, present options, and confirm install target

Do these three things together, before asking the user anything else:

1. **Check for existing repository clone**: `test -d ~/.c4-skills/.git`
2. **Analyze the current working directory**: Is this a project directory (has `package.json`, `Cargo.toml`, `go.mod`, `.git`, `pyproject.toml`, `Makefile`, etc.)? If so, scan briefly: languages, frameworks, existing tooling, test setup, CI config. Note the project root path.
3. **Read the README**: Fetch `https://raw.githubusercontent.com/bolasblack/claude-skills/master/README.md` to get the full list of available skills, agents, commands, and pi-extensions with their descriptions.

Then present your findings and ask the user **three things at once**:

### What to install

If the user specified a type in their original message (e.g. "install skills"), only list that type.

**If in a project directory** — recommend the most relevant extensions based on your project analysis, with a brief reason for each:

> I've analyzed your project (TypeScript + React, uses Playwright). Here are my recommendations:
>
> **Skills:**
> A) playwright — You already use Playwright; this automates browser testing with AI
> B) frontend-design — React project, helps create production-grade UI
> C) skill-composer — Useful if you want to create custom skills for this project
> D) dependency-safety-check — npm project; screens new packages for known vulnerabilities and supply-chain risk before installing them

**If in a home directory or non-project directory** — show at least 10 generally useful extensions across all types with brief descriptions.

### Where to install

**If in a project directory**, also ask:

> Install to:
> 1. Home directory (available in all projects)
> 2. This project only (`<project_dir>`)

**If in a home directory**, skip this question — install to home directory.

### Which tools to install for

Ask which target tools should receive the extensions:

> Install for which tools?
> - **Auto-detect** existing tool directories (default)
> - `agents` — shared `.agents/skills` directory (home or project)
> - `claude` — Claude Code
> - `codex` — Codex skills
> - `opencode` — OpenCode
> - `pi` — pi skills, agents, and extensions

If installing to a project directory, recommend explicit tools instead of auto-detect so the installer can create the intended project-local directories. Good defaults:
- Skills for broad project sharing: `agents,claude`
- Claude Code only: `claude`
- Pi extensions: `pi`

### How to respond

Tell the user:

> Pick extensions by letter or name (e.g. "A, C, D" or "playwright, dependency-safety-check").
> Pick tools by name or say "auto" (e.g. "install A and D to this project for agents,claude").
> Say **"show all"** to see the complete list, or **"all"** / **"__all"** to install everything.

Wait for the user's response before proceeding.

## Step 2: Set up local repository

If `~/.c4-skills` exists, update it:

```bash
cd ~/.c4-skills && git pull
```

Set `REPO_DIR=~/.c4-skills`.

If it doesn't exist, clone to a temporary location:

```bash
git clone --depth 1 https://github.com/bolasblack/claude-skills.git /tmp/c4-skills
```

Set `REPO_DIR=/tmp/c4-skills`.

## Step 3: Install chosen extensions

Run the install script based on the user's choices from Step 1.

Use `--tools <comma-separated-tools>` when the user chose explicit tools. Omit `--tools` only for auto-detect.

```bash
# Home directory, auto-detect existing tool directories:
cd $REPO_DIR && ./scripts/install.sh skills <name1> <name2> ...

# Home directory, explicit tools:
cd $REPO_DIR && ./scripts/install.sh --tools claude,pi skills <name1> <name2> ...

# Project directory, explicit tools recommended:
cd $REPO_DIR && ./scripts/install.sh --project <project_dir> --tools agents,claude skills <name1> <name2> ...

# Same pattern for other types:
cd $REPO_DIR && ./scripts/install.sh [--project <dir>] [--tools <tools>] agents <name1> <name2> ...
cd $REPO_DIR && ./scripts/install.sh [--project <dir>] [--tools <tools>] commands <name1> <name2> ...
cd $REPO_DIR && ./scripts/install.sh [--project <dir>] [--tools pi] pi-extensions <name1> <name2> ...

# Or everything:
cd $REPO_DIR && ./scripts/install.sh [--project <dir>] [--tools <tools>] ALL
```

Show the install output to the user.

## Step 4: Persist repository and confirm

If the repository was cloned to `/tmp/c4-skills` (not already at `~/.c4-skills`), ask:

> Would you like to keep the repository at `~/.c4-skills` for faster updates next time?

- If yes: `mv /tmp/c4-skills ~/.c4-skills`
- If no: `rm -rf /tmp/c4-skills`

Tell the user:
- What was installed
- Skills/agents are ready to use immediately
- To update later: re-run the same process (if `~/.c4-skills` exists, it will `git pull` automatically)

## Plugin install

1. **Check for skills and agents the install script already placed**: `.managed-by` files that name `claude-skills` (one inside each skill directory, one `.<name>.managed-by` beside each agent file), or symlinks into a claude-skills clone:

   ```bash
   grep -ls claude-skills ~/.claude/skills/*/.managed-by ~/.agents/skills/*/.managed-by ~/.codex/skills/*/.managed-by .claude/skills/*/.managed-by .agents/skills/*/.managed-by ~/.claude/agents/.*.managed-by .claude/agents/.*.managed-by
   ```

   If any turn up, tell the user these would appear twice beside the plugin, and let them decide whether to remove them. To remove, set up `REPO_DIR` as in Step 2, then run:

   ```bash
   cd $REPO_DIR && ./scripts/uninstall.sh [--project <dir>] --tools <tools> skills ALL   # or skill names instead of ALL; `agents ALL` for agents
   ```

   `--tools claude` clears `.claude/skills`; `--tools codex` clears `.agents/skills` and `.codex/skills`, which other tools may also read.

2. **Install**: run the commands for the user's CLI:

   ```bash
   # Claude Code
   claude plugin marketplace add bolasblack/claude-skills
   claude plugin install c4@c4
   claude plugin install mise-env@c4   # only if the user wants mise-env

   # Codex
   codex plugin marketplace add bolasblack/claude-skills
   codex plugin add c4@c4

   # Grok
   grok plugin marketplace add bolasblack/claude-skills
   grok plugin install c4 --trust
   ```

3. **Confirm**: tell the user:
   - Claude Code invokes plugin skills with the plugin prefix (`/c4:<skill>`), Codex too (`$c4:<skill>`); the bare name works when it is unique.
   - In Codex, the agents come as skills of the same name: `$c4:security-auditor` runs the security-auditor agent in a subagent.
   - To update later: `claude plugin marketplace update c4` then `claude plugin update c4@c4` and, if installed, `claude plugin update mise-env@c4` (Claude Code), `codex plugin marketplace upgrade c4` (Codex), `grok plugin update c4` (Grok).
   - Grok installs from the GitHub repository, so in Grok the plugin follows what is pushed, never local edits.
   - For pi extensions, continue with Step 1, offering only that type.
