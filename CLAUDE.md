# Claude Extensions

Personal collection of Claude Code skills, commands, and agents.
Compatible with Claude Code, Codex, OpenCode, and pi.

**See [.agents/CLAUDE.md](.agents/CLAUDE.md) for the Agent Centric framework.**

## Structure

```
.
├── .claude-plugin/  # c4 marketplace for Claude Code: lists the plugins in plugins/
├── plugins/         # Claude Code plugins: c4/ (manifest + symlinks to skills/, agents/, commands/), mise-env/
├── .agents/plugins/ # c4 marketplace for Codex; its c4 plugin is rooted at the repo
├── .codex-plugin/   # Codex's c4 plugin manifest, plus skills/: one Codex-only shim skill per agent
├── .grok-plugin/    # c4 marketplace + plugin manifests (Grok); entry points at the repo URL
├── docs/harness/    # c4 adapters mapping the Claude Code names in skills to Codex and Grok
├── .githooks/       # Versioned git hooks: pre-commit keeps the manifests' skill group entries in sync
├── skills/          # Skill definitions (SKILL.md): skills/<name>/, or skills/<group>/<name>/ in a group folder
├── commands/        # Command definitions (COMMAND.md)
├── agents/          # Agent definitions (AGENT.md)
├── pi-extensions/   # Pi extension files and directories
├── scripts/         # Installation and utility scripts
├── _sunset/         # Sunset (retired) public extensions, same layout — not installable, removed later
└── private/         # (gitignored) author-private extensions — its own git repo, same layout
```

To sunset, deprecate, or retire a public extension, invoke the project skill `sunset-extension` (`.claude/skills/sunset-extension/`).

## Private Extensions

`private/` is gitignored by this public repo and versioned as its own git repository (rooted at `private/`, private remote). Personal, unpublished extensions live there, mirroring the top-level layout (`private/skills/`, `private/commands/`, `private/agents/`). Never reference private extension names from public files.

- **Setup order matters.** On a new machine: clone this public repo first, then clone the private repo into it as `private/` (`git clone <private-repo-url> private` from the repo root). Never clone the private repo standalone — the tooling assumes it lives at `claude-skills/private/`. If `private/` is missing, the working copy is still fully functional for public extensions.
- Full setup and install instructions live in `private/README.md` (once cloned).

- For skills, commands, and agents, named installs search the public directories first, then `private/<type>/`, each including the skills in its group folders. Private entries can be installed by name. `ALL` scans public entries; `<type> __ALL` also scans that type's private directory.
- Top-level `__ALL` only visits types whose public directory exists. Use `<type> __ALL` for a type that exists only under `private/`.
- Pi extensions are read from the public `pi-extensions/` directory (or its `extensions/` subdirectory). The install and uninstall scripts do not scan `private/pi-extensions/`.
- For skills, commands, and agents, `uninstall.sh <type> ALL` scans public, private, and `_sunset/` source directories and removes matching managed installs. It does not discover entries already removed from those source directories.
- The private repo root contains `skills/<name>/SKILL.md`, so the skills CLI also works against it: `npx skills add <private-repo-url>` or `npx skills add ./private`.
- To publish a private extension: `mv private/<type>/<name> <type>/<name>`, add a README row, then commit the addition here and the removal in `private/`.

## Usage

For end-user installation, follow the README flow: paste the install prompt into Claude Code, Codex, OpenCode, or any compatible AI coding agent.

Use `./scripts/install.sh` from the repo root for repository maintenance and local installation. The default mode is `copy`; use `--mode symlink` for relative symlinks. Reinstall copied extensions after changing their source files.

Without `--project`, installation targets detected tools under the home directory. Use `--project` to install into a project and `--tools` to select explicit targets.

```bash
./scripts/install.sh ALL                    # Install all public extensions of all types
./scripts/install.sh __ALL                  # Also include supported private entries (see above)
./scripts/install.sh skills ALL             # Install all public skills
./scripts/install.sh skills __ALL           # Install all skills including private
./scripts/install.sh skills guardrails      # Install specific skill
./scripts/install.sh commands ALL           # Install all public commands
./scripts/install.sh agents security-auditor  # Install specific agent
./scripts/install.sh pi-extensions ALL      # Install all public pi extensions
./scripts/install.sh --mode symlink skills guardrails  # Install using relative symlinks
./scripts/install.sh --tools claude,pi skills ALL  # Install to explicit tools
./scripts/install.sh --project /path/to/myapp --tools agents,claude skills ALL  # Install to a project
```

## Compatibility

| Type     | Claude Code | Codex | OpenCode | pi |
| -------- | ----------- | ----- | -------- | -- |
| Skills   | ✓           | ✓     | ✓        | ✓  |
| Commands | ✓           | ✗     | ✓        | ✗  |
| Agents   | ✓           | ✗     | ✓        | ✓  |
| Pi Extensions | ✗      | ✗     | ✗        | ✓  |

## Guidelines

- Keep each extension focused and single-purpose
- Write prompts in English for consistency
- Use the installation script for copies or explicit `--mode symlink` installs
- Update README.md whenever adding or removing any command, agent, or skill
- A **group folder** is a folder directly under `skills/` (or `private/skills/`) that has no `SKILL.md` of its own and holds skill folders one level down: `skills/<group>/<name>/SKILL.md`. Every install is flat (`~/.claude/skills/<name>`), so a skill name stays unique across the repository: a grouped skill keeps the group name as its prefix (`<group>-<topic>`, or the bare group name). The install scripts and `npx skills` find grouped skills by name; a group folder is never installed. To add a group, see CONTRIBUTING.
- A **principle** is a hidden skill in the `skills/c4-principle/` group, `c4-principle-<name>`: its frontmatter sets `disable-model-invocation: true` (Claude Code, Grok) and its `agents/openai.yaml` sets `policy.allow_implicit_invocation: false` (Codex). Another skill loads a principle only through the `c4-principle` router, with the principle's kebab-case name as the argument (several names load in one call), never by the principle's own name. Such a skill requires the router and its own principle, and stops naming the one it lacks; every other skill it uses is optional: use it when installed, else go on and say in the result what was skipped. Its README lists them under "Needs" and "Works better with". See AGD-013; to add a principle, see CONTRIBUTING.
- Every skill and command joins the `c4` plugin automatically; never list skills or commands in the manifests. Group folders are the exception: Claude Code loads a nested skill only when its manifest lists the group, so `scripts/sync-skill-groups.py` writes `./skills/<group>/` into the `skills` list of all three c4 manifests, and the versioned pre-commit hook (`git config core.hooksPath .githooks`) runs it and stops a commit whose manifests differ from what is staged. It never stages: review and stage the change yourself. Claude Code reads the c4 plugin at `plugins/c4/` through its symlinks to `skills/`, `agents/` and `commands/`; Codex and Grok drop symlinks, so for them the c4 plugin is rooted at the repository. Codex has no plugin agents; it gets each agent through a Codex-only shim skill in `.codex-plugin/skills/<name>/` that spawns a subagent to run the agent's `AGENT.md`, the single source of its instructions. A new agent needs (i) its `AGENT.md` path in the `agents` list of `plugins/c4/.claude-plugin/plugin.json`, (ii) its folder in the `agents` list of `.grok-plugin/plugin.json`, and (iii) a shim skill in `.codex-plugin/skills/<name>/`. Keep the metadata of `.codex-plugin/plugin.json` in step with the other two c4 manifests, and the c4 entry of `.agents/plugins/marketplace.json` in step with the one in `.claude-plugin/marketplace.json`. A skill that needs a plugin hook ships as its own Claude Code plugin, like `mise-env`: `plugins/<name>/` holds `.claude-plugin/plugin.json`, `hooks/hooks.json` and the hook's scripts; the skill sits in `plugins/<name>/skills/<name>/` with `metadata: {internal: "true"}` so `npx skills` leaves it out; `.claude-plugin/marketplace.json` lists the plugin; README and `llms.install.md` say it installs only as a plugin. Keep `skills/` free of `.claude-plugin/` folders: claude.ai's marketplace sync rejects a plugin that contains a second manifest. A skill or agent that uses a Claude Code name (a tool, path, environment variable, hook, invocation form or model that Codex or Grok lacks) carries the harness pointer line, copied word for word from an existing skill, directly under its H1 (an agent: under its frontmatter); a skill in a group folder sits one level deeper, so both of its paths start with `../../../` instead of `../../`. A Claude Code name newly used by a skill or agent needs a row in both `docs/harness/codex.md` and `docs/harness/grok.md`. Pi extensions are not in the plugin.
- Environment-specific or unpublished skills live in the private repo (`private/skills/`), not in the public list — see Private Extensions

## Thinking Principles

- Reason from first principles, not by analogy or convention.
- POSIWID: the purpose of a system is what it does. Judge designs by actual outcomes, not stated intentions.

## Task Delegation

- **Interactive tasks** (code changes, refactoring, debugging): do them directly in the main conversation.
- **Independent background work** (research, codebase exploration, analysis): delegate when the task benefits from parallel work and the current host supports it. Use the host's available subagent API and inherit the current model and context where supported. Otherwise, do the work in the main conversation.

## Testing

- Red/green TDD: write a failing test first, then write the minimum code to make it pass.
- Tests describe and verify expected behavior, not implementation details.
- Test files colocated with source:
  - Python: `[name]_test.py`.
  - Others: `[name].test.[ext]`

## Modifying Agent Centric Scripts

**IMPORTANT:** Files in `.agents/scripts/` are auto-managed by the `agent-centric` skill. Do NOT edit them directly.

To modify these scripts:

1. Edit the source files in `skills/agent-centric/scripts/`
2. From the repository root, sync this initialized project's managed files directly from the repository source:

   ```bash
   CLAUDE_PROJECT_DIR="$PWD" \
   CLAUDE_SKILL_DIR="$PWD/skills/agent-centric" \
   bash skills/agent-centric/scripts/sync-scripts.sh
   ```

3. Review the generated changes. The sync respects `disableAutoUpdateScripts` in `.agents/config.json` and also refreshes the managed `.agents/CLAUDE.md` template and `.agents/.gitignore`.

Installing `agent-centric` updates the skill in agent installation directories; it does not run this project sync. The skill calls for this sync only after its required setup check passes for the target project.
