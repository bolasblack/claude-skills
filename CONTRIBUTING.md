# Extension Development Guide

Guide for importing or creating Claude Code skills, commands, and agents.

This repository installs to Claude Code, Codex, OpenCode, and pi.

## Directory Structure

```
claude-extensions/
├── skills/
│   ├── <skill-name>/
│   │   ├── SKILL.md          # Required
│   │   └── ...
│   └── <group>/              # Group folder: no SKILL.md of its own
│       └── <skill-name>/
│           └── SKILL.md
├── commands/
│   └── <command-name>/
│       ├── COMMAND.md        # Required
│       └── ...
├── agents/
│   └── <agent-name>/
│       ├── AGENT.md          # Required
│       └── ...
├── .githooks/
│   └── pre-commit            # Keeps the manifests' skill group entries in sync
├── scripts/
│   ├── install.sh            # Installation script
│   └── sync-skill-groups.py  # Checks skill names, writes groups into the c4 manifests
└── private/                  # (gitignored) author-private extensions;
                              # own git repo, same layout — see CLAUDE.md
```

## Setup

Enable the versioned git hooks once per clone:

```bash
git config core.hooksPath .githooks
```

The pre-commit hook runs `scripts/sync-skill-groups.py`, which writes each group folder into the `skills` list of the three c4 manifests. It reads the skills from the index, so a group folder left unstaged stays out of the manifests. When a manifest then differs from what is staged, the commit stops and names the manifest. The hook never stages anything: review the change with `git diff`, stage it, and commit again.

---

## Licenses

See [AGD-008](.agents/decisions/AGD-008_repository-and-imported-licenses.md) and [AGD-009](.agents/decisions/AGD-009_mit-repository-license.md).

Extensions written for this repository use its license: the [MIT License](./LICENSE).

An imported extension keeps the upstream license. Do not relicense it to MIT.

## Importing Extensions

### 1. Security Check (Important!)

Before importing, check source files for:
- Invisible characters (zero-width characters, etc.)
- Prompt injection risks
- Malicious code

### 2. Filter Necessary Files

See [AGD-008](.agents/decisions/AGD-008_repository-and-imported-licenses.md). Read the upstream license and any `NOTICE` before deleting files. If the license forbids this redistribution, do not import the extension.

Keep only essential files, remove:
- Plugin meta directories (e.g., `.claude-plugin/`)
- The upstream `README.md` and `CONTRIBUTING.md`, after copying any required attribution into the local README or a bundled `NOTICE`
- Test files, CI configs, etc.

**Keep when the upstream license requires it:**
- The license text recipients must receive (`LICENSE`, `LICENSE.md`, or the notice that license names)
- Copyright, patent, trademark, and attribution notices that pertain to the imported files
- The relevant lines from an upstream `NOTICE`. Omit notices that pertain only to parts we do not distribute

**Usually keep:**
- `SKILL.md` / `COMMAND.md` / `AGENT.md` - Required
- Core code files
- `package.json` (if dependencies exist)

When a kept file is modified, add the change notice the upstream license requires. Apache-2.0 requires a copy of the license in the installed directory and a prominent notice on each modified file.

### 3. Modify as Needed

Common modifications:
- Package manager preference (npm/bun/pnpm)
- Dependency installation strategy
- Default configuration adjustments

---

## Code Review

### Using Subagents

```
Let @agent-security-auditor and @agent-prompt-injection-auditor review the code in @<extension-dir>/
```

### Prioritize Issues

| Type | Action |
|------|--------|
| Actual bugs | Must fix |
| Design decisions | Evaluate then decide |
| Over-engineering suggestions | Usually ignore |

**Common "over-engineering":**
- Complete package.json metadata (skill is not an npm package)
- TypeScript rewrite
- Full test suites
- Complex logging systems
- Sandbox environments

---

## Testing Extensions

### 1. Basic Function Testing

Run core functionality directly, ensure:
- Dependencies install correctly
- Main features work properly
- Error handling is correct

### 2. Simulate Actual Usage

Pretend you're a user, give Claude a task to use the extension:

```
Help me test example.com display on mobile and desktop
```

Observe:
- Does Claude understand the SKILL.md/COMMAND.md/AGENT.md usage?
- Is the execution flow correct?
- Does output match expectations?

---

## Creating New Extensions

### Skills

1. Create directory: `skills/<skill-name>/`
2. Create `SKILL.md` with YAML frontmatter:
   ```yaml
   ---
   name: skill-name
   description: Brief description for activation detection
   ---
   ```
3. Add implementation files as needed

#### Skill groups

Related skills can share a group folder, `skills/<group>/<skill-name>/`. Every install is flat, so the skill's name must stay unique across the repository: give it the group name as its prefix (`<group>-<topic>`, or the bare group name).

The sync script, which the pre-commit hook runs, checks this: when two skill folders under `skills/` and `private/skills/` share a name, it fails and names both paths. Sunset skills and the Codex shims in `.codex-plugin/skills/` are not installed, so they are not checked.

To add a group:

1. Create `skills/<group>/` with no `SKILL.md` of its own, and put each skill in `skills/<group>/<skill-name>/`.
2. Write the harness pointer line, when the skill needs one, with `../../../docs/harness/` paths: the skill sits one level deeper than a flat one.
3. Run `python3 scripts/sync-skill-groups.py`, or commit and let the hook run it, then stage the manifest changes.
4. In `README.md`, add a `### <group>` section under Skills with its own table, one row per skill in the group.

#### Principles

A principle is a hidden skill that the `c4-principle` router loads by name ([AGD-013](.agents/decisions/AGD-013_principles-load-through-a-router.md)). To add one:

1. Create `skills/c4-principle/c4-principle-<name>/SKILL.md`. `<name>` is lowercase kebab case; the router also accepts it as one quoted phrase (`/c4-principle "fix root causes"`).
2. Hide it from the model in both places:
   - in the `SKILL.md` frontmatter, `disable-model-invocation: true` (Claude Code and Grok);
   - in `agents/openai.yaml`, beside `interface`:
     ```yaml
     policy:
       allow_implicit_invocation: false
     ```
     (Codex).
   The user can still type `/c4-principle-<name>` (Codex: `$c4-principle-<name>`).
3. Add a row to the `### c4-principle` table in `README.md`.

The router and the other principles need no edit: the router finds its sibling folders when it runs, so the new principle appears in `/c4-principle` with no name given.

A skill that uses a principle loads it through the router (the `Skill` tool on `c4-principle`, with the principle's name as the argument; several kebab-case names load in one call), never by the principle's own name. Its README has two sections:

- **Needs**: the router and the principle; without either, the skill stops and says which one is missing.
- **Works better with**: every other skill it uses. Each is optional: when one is not installed, the skill goes on and says in its result what it skipped.

Test the router's script after changing it:

```bash
python3 -I skills/c4-principle/c4-principle/scripts/principle_test.py
```

### Commands

1. Create directory: `commands/<command-name>/`
2. Create `COMMAND.md` with YAML frontmatter:
   ```yaml
   ---
   description: What the command does
   argument-hint: <arg1> [arg2]
   ---
   ```

### Agents

1. Create directory: `agents/<agent-name>/`
2. Create `AGENT.md` with YAML frontmatter:
   ```yaml
   ---
   name: agent-name
   description: What the agent does
   tools: Read, Write, Edit, Bash, Glob, Grep
   ---
   ```

---

## Installation

For end-user installation, follow the README flow: paste the install prompt into Claude Code, Codex, OpenCode, or any compatible AI coding agent.

Installation defaults to copies. Use `--mode symlink` for relative symlinks during local development. See [Private Extensions](CLAUDE.md#private-extensions) for source lookup and bulk-install scope.

For local development and testing after creating or importing an extension, run the repository script from the repo root:

```bash
./scripts/install.sh skills <skill-name>
./scripts/install.sh commands <command-name>
./scripts/install.sh agents <agent-name>
./scripts/install.sh pi-extensions <extension-name>
```

### Testing the c4 plugin in Claude Code

`claude --plugin-dir plugins/c4` loads neither grouped skills nor c4's agents: Claude Code rejects `./skills/<group>/` and the agent paths, which it reaches through the plugin's symlinks, as escaping the plugin directory. Install the plugin from this repository as a local-directory marketplace instead, which reads the plugin in place:

```bash
claude plugin marketplace add <path-to-this-repository>
claude plugin install c4@c4
```

For `--plugin-dir`, load a copy with the symlinks resolved: `cp -rL plugins/c4 <copy>`, then `claude --plugin-dir <copy>`.
