# Claude Extensions

Personal collection of Claude Code skills, commands, and agents.
Compatible with **Claude Code**, **Codex**, **OpenCode**, and **pi**.

Legend: `⭐` recommended, `🌐` imported or adapted from an external source.

## Installation

Paste this into Claude Code, Codex, OpenCode, or any compatible AI coding agent:

> Read https://raw.githubusercontent.com/bolasblack/claude-skills/master/llms.install.md and follow the instructions to install extensions.

The agent will analyze your project, recommend relevant extensions, and walk you through the installation interactively.

> [!TIP]
> Prefer manual installation? See [Manual Installation](#manual-installation).

Skills can also be installed with the [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add bolasblack/claude-skills --skill <skill-name>
```

### Plugin marketplace

Claude Code, Codex and Grok can install the whole collection at once as the `c4` plugin, from the `c4` marketplace in this repository. In Claude Code the marketplace also offers [`mise-env`](./plugins/mise-env/skills/mise-env/) as a plugin of its own:

| CLI | Install | Update |
|-----|---------|--------|
| Claude Code | `claude plugin marketplace add bolasblack/claude-skills`<br>`claude plugin install c4@c4`<br>`claude plugin install mise-env@c4` (optional) | `claude plugin marketplace update c4`<br>`claude plugin update c4@c4`<br>`claude plugin update mise-env@c4` |
| Codex | `codex plugin marketplace add bolasblack/claude-skills`<br>`codex plugin add c4@c4` | `codex plugin marketplace upgrade c4` |
| Grok | `grok plugin marketplace add bolasblack/claude-skills`<br>`grok plugin install c4 --trust` | `grok plugin update c4` (Grok also updates plugins at session start) |

- Where the CLI prefixes plugin skills, invoke them with the plugin name: `/c4:guardrails` in Claude Code, `$c4:guardrails` in Codex. The bare name works when it is unique.
- The `c4` plugin carries every public skill, agent and command. Codex has no plugin agents, so it gets each agent as a Codex-only skill of the same name that runs the agent in a subagent: `$c4:security-auditor`. Pi extensions are not in the plugin; install them with the [installer](#manual-installation).
- `mise-env` is a Claude Code hook plugin, `mise-env@c4`, and installs only as a plugin: the install script and `npx skills` do not carry it. A copy the install script placed earlier in a skills directory comes out with `./scripts/uninstall.sh --tools claude skills mise-env`.
- Grok installs the plugin from the GitHub repository (its marketplace entry points at the repo URL), so in Grok the plugin follows what is pushed, never local edits. Claude Code and Codex read the marketplace's own copy.
- Use one install method per machine. A skill or agent installed both as a plugin and by another method appears twice, and a skill's hooks run twice.

## Skills

Skills in a group folder (`skills/<group>/<skill>/`) are listed under a section per group, after this table. Install them by name like any other skill.

| Skill | Description |
|-------|-------------|
| ⭐ [agent-centric](./skills/agent-centric/) | Framework for agent-centric development with AGD (decision records) tracking, validation and indexing |
| ⭐ [guardrails](./skills/guardrails/) | Rendered guardrail framework for bounded agent context. Keeps hard project rules in one-rule-per-file GRL sources behind a compact router, with a Bun CLI to validate, render on demand, and review changes |
| ⭐ [mcp-skill-generator](./skills/mcp-skill-generator/) | Convert MCP servers to Claude Code skills with progressive disclosure. Generates programmatic API for AI to write code that calls MCP tools |
| ⭐ [skill-composer](./skills/skill-composer/) | **Create and maintain skills that work across agents—with repeatable eval infrastructure built in.** [See the full comparison →](./skills/skill-composer/README.md#beyond-scaffolding) |
| [agent-session](./skills/agent-session/) | Relay another coding agent's reply, reconstruct a previous session, or find recurring work across session history |
| [git-hook](./skills/git-hook/) | Assess and adopt repository-local Git hooks with Lefthook, installed through the project's own package or tool manager, or git-hook-pure, with a fresh-clone setup path |
| [dependency-safety-check](./skills/dependency-safety-check/) | Screen third-party dependencies for vulnerabilities and supply-chain risk with a bundled `check-deps.py` gate before installation |
| [mise-env](./plugins/mise-env/skills/mise-env/) | Claude Code plugin only (`mise-env@c4`, see [Plugin marketplace](#plugin-marketplace)): each Bash command sees the mise environment of the directory it runs in, not the one the session or `claude --bg` daemon started in |
| [design-md](./skills/design-md/) | Create, update, validate, diff, or export DESIGN.md files following Google's [Stitch DESIGN.md spec](https://stitch.withgoogle.com/docs/design-md/overview) |
| 🌐 [frontend-design](./skills/frontend-design/) | Create distinctive, production-grade frontend interfaces with high design quality |
| 🌐 [caveman](./skills/caveman/) | Terse caveman voice: answer first, drop ceremony, keep every technical fact. Stays on until "stop caveman" |
| 🌐 [grill-me](./skills/grill-me/) | Stress-test plans and designs one question at a time, resolving decision dependencies and confirming shared understanding |
| 🌐 [teach-me](./skills/teach-me/) | Learn an unfamiliar topic through a beginner-friendly HTML explainer with large visuals and concise captions |
| 🌐 [show-me](./skills/show-me/) | See the current structure, flow, or change through concise diagrams, code sketches, and focused HTML artifacts |
| 🌐 [create-verification-skill](./skills/create-verification-skill/) | Generate a project-local `verify-<app>` skill that launches, drives, and proves the real app the way a user does, with a seeded feature map. Companion to `maintain-verification-skill` |
| 🌐 [maintain-verification-skill](./skills/maintain-verification-skill/) | Periodic upkeep pass for a verification skill and its feature map: parallel source readers, one live pass over every feature, at most one PR of proven corrections |
| 🌐 [create-formal-verification-skill](./skills/create-formal-verification-skill/) | Generate a project-local skill that formally verifies the code where a bug costs the most, with whichever tool fits, and proves it by catching a scratch break. Companion to `maintain-formal-verification-skill` |
| 🌐 [maintain-formal-verification-skill](./skills/maintain-formal-verification-skill/) | Bring formal verification back in line after the code changes: update the model from the code, rerun, and separate drift in the verification from bugs in the code |
| 🌐 [statechart](./skills/statechart/) | Check a TLA+ model and draw it as a Mermaid statechart, with a shortest path for each rule that breaks |
| [pi-extension-dev](./skills/pi-extension-dev/) | Guide for developing, debugging, and shipping pi-coding-agent extensions and packages |
| 🌐 [seo-site-audit](./skills/seo-site-audit/) | Website SEO / technical SEO audit with engineering-ready backlog. Covers robots.txt, sitemap, canonical, redirects, meta tags, OG/Twitter, JSON-LD, internal linking, Core Web Vitals |
| 🌐 [seo-article-optimizer](./skills/seo-article-optimizer/) | Single article/landing page SEO optimization. Includes keyword analysis, readability scoring, heading structure, meta title/description, URL slug, internal links, featured snippet opportunities |
| [mcp-context7](./skills/mcp-context7/) | Query up-to-date library documentation and code examples using Context7 |
| [mcp-deepwiki](./skills/mcp-deepwiki/) | Access and query GitHub repository documentation using DeepWiki's AI-powered knowledge base |
| [mcp-fetch](./skills/mcp-fetch/) | Web content fetching and conversion to markdown for efficient LLM consumption |
| [mcp-grep](./skills/mcp-grep/) | Search GitHub repositories for real-world code examples using grep.app |
| [playwright](./skills/playwright/) | Complete browser automation with Playwright. Auto-detects dev servers, writes test scripts, takes screenshots, validates web functionality |

### c4-principle

Install `c4-principle` and the principles you want. In Claude Code, Codex and Grok only the router is in the model's skill list; it lists the installed principles and loads them by name. The principles stay hidden: they load through the router, or when you type `/c4-principle-<name>`.

| Skill | Description |
|-------|-------------|
| [c4-principle](./skills/c4-principle/c4-principle/) | Router for principles while writing, reviewing or debugging code, planning or verifying work, or weighing product tradeoffs: `/c4-principle <name>...` loads installed principles, several in one call, `/c4-principle` lists them |
| 🌐 [c4-principle-design-deep-modules](./skills/c4-principle/c4-principle-design-deep-modules/) | Hidden principle: deep-module design vocabulary (module, interface, depth, seam, adapter, leverage, locality) applied while writing or reviewing code, with guides to deepening shallow modules and designing an interface twice |
| 🌐 [c4-principle-minimize-comments](./skills/c4-principle/c4-principle-minimize-comments/) | Hidden principle for code comments while writing or reviewing code: keep only license headers, foreign gotchas, tool-parsed directives, API docs and issue links; check claims against the code's history; encode constraints as types, tests, runtime checks or lints |
| 🌐 [c4-principle-minimize-prose](./skills/c4-principle/c4-principle-minimize-prose/) | Hidden principle for agent-facing instructions (skills, CLAUDE.md, AGENTS.md, rules, prompts): a rule a check can enforce becomes that check, a hard rule no check can catch becomes a guardrail in repos that use them, prose that restates code or checks goes, only judgment calls stay as text |
| 🌐 [c4-principle-fix-root-causes](./skills/c4-principle/c4-principle-fix-root-causes/) | Hidden principle for debugging: trace each symptom back to the first place the system went wrong and fix it there; a guard is a fix only when the state it handles is legitimate |
| 🌐 [c4-principle-attack-the-premise](./skills/c4-principle/c4-principle-attack-the-premise/) | Hidden principle: after two or more fixes sharing one premise fail the same gate, write the premise down and test it before the next fix; imported from the last upstream version that has all its rules |
| 🌐 [c4-principle-boundary-discipline](./skills/c4-principle/c4-principle-boundary-discipline/) | Hidden principle: validate, narrow types and handle errors where data crosses a system boundary; trust the types inside and keep business logic in pure functions; imported from the last upstream version that has all its rules |
| 🌐 [c4-principle-branch-on-the-fact-not-a-proxy](./skills/c4-principle/c4-principle-branch-on-the-fact-not-a-proxy/) | Hidden principle: branch on the real domain fact, not a proxy that historically correlated with it; making the illegal state unrepresentable stays with `type-system-discipline` |
| 🌐 [c4-principle-build-the-lever](./skills/c4-principle/c4-principle-build-the-lever/) | Hidden principle: for non-trivial work, build the smallest tool that does or proves it (codemod, script, generator, delegate skill) instead of working by hand |
| 🌐 [c4-principle-encode-lessons-in-structure](./skills/c4-principle/c4-principle-encode-lessons-in-structure/) | Hidden principle: encode a recurring lesson as a lint, metadata flag, runtime check or script instead of more text; `minimize-prose` loads it; imported from the last upstream version that has all its rules |
| 🌐 [c4-principle-experience-first](./skills/c4-principle/c4-principle-experience-first/) | Hidden principle: in product, UX and scope tradeoffs, choose the experience of whoever consumes the work over implementation convenience |
| 🌐 [c4-principle-explain-the-number](./skills/c4-principle/c4-principle-explain-the-number/) | Hidden principle: before trusting a measured number, write the decision first, find what limits it, and rule out that it measured something else; imported from the last upstream version that has all its rules |
| 🌐 [c4-principle-judge-by-what-it-does](./skills/c4-principle/c4-principle-judge-by-what-it-does/) | Hidden principle (POSIWID): establish what a system does from wire payloads, logs and the running system, not types, fixtures, comments or intent, and keep it apart from what a contract says it should do |
| 🌐 [c4-principle-make-operations-idempotent](./skills/c4-principle/c4-principle-make-operations-idempotent/) | Hidden principle: derive each step from the state that exists so a command or loop converges however many times it runs and wherever it stopped |
| 🌐 [c4-principle-migrate-callers-then-delete-legacy-apis](./skills/c4-principle/c4-principle-migrate-callers-then-delete-legacy-apis/) | Hidden principle: migrate callers and delete the old internal API in the same wave instead of keeping compatibility layers; imported from before upstream cut its core rule |
| 🌐 [c4-principle-minimize-reader-load](./skills/c4-principle/c4-principle-minimize-reader-load/) | Hidden principle: count the layers and hidden state a reader must trace; collapse one-caller wrappers and shrink mutable scope; imported from the last upstream version that has all its rules |
| 🌐 [c4-principle-model-the-domain](./skills/c4-principle/c4-principle-model-the-domain/) | Hidden principle: encode the domain in a data structure (state machine, typed model, registry, discriminated union) instead of scattered branches; imported from the last upstream version that has all its rules |
| 🌐 [c4-principle-never-block-on-the-human](./skills/c4-principle/c4-principle-never-block-on-the-human/) | Hidden principle: on reversible work, proceed and present the result instead of asking; irreversible actions still need confirmation; imported from the last upstream version that has all its rules |
| 🌐 [c4-principle-one-owner-per-truth](./skills/c4-principle/c4-principle-one-owner-per-truth/) | Hidden principle: every piece of shared state has one stateful owner and everyone else subscribes or asks; trace what a counter, retry or memo prevents before blaming duplicated ownership |
| 🌐 [c4-principle-pass-facts-not-decisions](./skills/c4-principle/c4-principle-pass-facts-not-decisions/) | Hidden principle: a caller sends the complete facts it knows and keeps every distinction that can need a different outcome; the surface that owns the outcome decides |
| 🌐 [c4-principle-prove-it-works](./skills/c4-principle/c4-principle-prove-it-works/) | Hidden principle: before declaring done, verify the real artifact (run it, read the value, inspect the diff), not a proxy or self-report; imported from the last upstream version that has all its rules |
| 🌐 [c4-principle-redesign-from-first-principles](./skills/c4-principle/c4-principle-redesign-from-first-principles/) | Hidden principle: integrate a new requirement by redesigning as if it had been a foundational assumption, then deliver incrementally |
| 🌐 [c4-principle-separate-before-serializing-shared-state](./skills/c4-principle/c4-principle-separate-before-serializing-shared-state/) | Hidden principle: give concurrent writers their own file, key or branch first; serialize structurally only when one shared writer is a real invariant |
| 🌐 [c4-principle-sequence-verifiable-units](./skills/c4-principle/c4-principle-sequence-verifiable-units/) | Hidden principle: break multi-step work and stacked commits into small units that each end in a checked state, in an order that proves itself; imported from the last upstream version that has all its rules |
| 🌐 [c4-principle-state-the-situation](./skills/c4-principle/c4-principle-state-the-situation/) | Hidden principle: routes, params, events, flags and names declare what is true; never reuse a mechanism that means something else because it produces a similar result |
| 🌐 [c4-principle-subtract-before-you-add](./skills/c4-principle/c4-principle-subtract-before-you-add/) | Hidden principle: remove dead code, speculative guards and stub references first, then build on the simpler base |
| 🌐 [c4-principle-test-behavior-not-implementation](./skills/c4-principle/c4-principle-test-behavior-not-implementation/) | Hidden principle: assert what the code's users can observe, so a test fails when behavior breaks and survives internal changes; imported from the last upstream version that has all its rules |
| 🌐 [c4-principle-type-system-discipline](./skills/c4-principle/c4-principle-type-system-discipline/) | Hidden principle: make illegal states unrepresentable, brand semantic primitives, parse external data at the boundary, refuse to lie to the compiler, exhaust variants and derive types from authoritative schemas; imported from before upstream cut five of its eight rules |

### code-sweep

| Skill | Description |
|-------|-------------|
| 🌐 [code-sweep-modules](./skills/code-sweep/code-sweep-modules/) | Sweep a codebase for deepening opportunities, present them as a visual HTML report, then grill through the one you pick, offering to record a load-bearing rejection as an AGD. Uses `c4-principle` (design deep modules), and `grill-me` and `agent-centric` when installed |
| 🌐 [code-sweep-comments](./skills/code-sweep/code-sweep-comments/) | Sweep comments out of a diff or files with a fresh subagent, revert only its edits when its report fails review, fix the code it flags, and encode claimed constraints as checks, each change a commit on a new branch you review afterwards. Uses `c4-principle` (minimize comments) |
| 🌐 [code-sweep-prose](./skills/code-sweep/code-sweep-prose/) | Sweep a scope's agent instruction files claim by claim: encode enforceable rules as checks seen failing on a real violation, move hard rules to guardrails, delete dead prose, prune surviving judgment calls by a blinded ablation you approve, and report byte sizes, each edit a commit on a new branch you review afterwards. Uses `c4-principle` (minimize prose) |
| [code-sweep](./skills/code-sweep/code-sweep/) | Run the comments, prose and module sweeps over one scope in order and get one combined result: every commit the passes made on one new branch, with how to revert it, what is still open, and which deepening candidate to explore next |

## Agents

| Agent | Description |
|-------|-------------|
| [security-auditor](./agents/security-auditor/) | Expert security auditor specializing in comprehensive security assessments, compliance validation, and risk management |
| [prompt-injection-auditor](./agents/prompt-injection-auditor/) | Expert in detecting prompt injection attacks, invisible characters, AI security review bypasses, and LLM-specific security risks |

## Pi Extensions

| Extension | Description |
|-----------|-------------|
| [permission-guard](./pi-extensions/permission-guard/) | Tool permission guard with deny-by-confirmation policy and persisted allow rules |
| [system-notify](./pi-extensions/system-notify/) | System-level notifications for pi events, used by permission-guard for action prompts |
| [web-search](./pi-extensions/web-search/) | Multi-provider web search tool for pi with automatic retry and zero external dependencies |

## Manual Installation

The installer copies extensions by default. Use `--mode symlink` for relative symlinks during local development; copied installations need reinstalling after source changes. Without `--project`, installation targets detected tools under the home directory; use `--tools` to select explicit targets.

Skills use the tools' native discovery directories:

| Targets | Home installation | Project installation |
|---------|-------------------|----------------------|
| `agents`, [Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills), [OpenCode](https://opencode.ai/docs/skills/#place-files), [pi](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md#locations) | `~/.agents/skills` | `.agents/skills` |
| [Claude Code](https://code.claude.com/docs/en/skills#choose-where-skills-load) | `~/.claude/skills` | `.claude/skills` |

Selecting several targets that share a directory installs each skill once. Skills in the shared directory are available to all tools that read it; uninstalling a shared skill affects all of those tools.

After a successful shared installation, the installer removes matching copies or links managed by this repository from the selected tools' individual skill directories. Uninstall checks both locations. Unmanaged entries are preserved and reported. Commands, agents, and pi extensions use their tool-specific directories.

```bash
git clone --depth 1 https://github.com/bolasblack/claude-skills.git ~/.c4-skills
cd ~/.c4-skills

./scripts/install.sh ALL                    # Install all public extensions of all types
./scripts/install.sh __ALL                  # Also include supported private entries (see below)
./scripts/install.sh skills ALL             # Install all public skills
./scripts/install.sh skills __ALL           # Install all skills including private
./scripts/install.sh skills guardrails      # Install specific skill
./scripts/install.sh commands ALL           # Install all public commands
./scripts/install.sh agents security-auditor  # Install specific agent
./scripts/install.sh pi-extensions ALL      # Install all public pi extensions
./scripts/install.sh --mode symlink skills guardrails  # Install using relative symlinks

# Install to explicit tools (agents, claude, codex, opencode, pi):
./scripts/install.sh --tools claude,pi skills ALL

# Install to a specific project directory:
./scripts/install.sh --project /path/to/myapp --tools agents,claude skills ALL
```

`ALL` scans public extensions. For skills, commands, and agents, `<type> __ALL` also scans the matching `private/` directory; private entries can also be installed by name, with public names taking precedence. Top-level `__ALL` only visits types whose public directory exists, and private pi extensions are not supported by these scripts. See [Private Extensions](CLAUDE.md#private-extensions) for details.

## Compatibility

| Type     | Claude Code | Codex | OpenCode | pi |
|----------|-------------|-------|----------|----|
| Skills   | ✓           | ✓     | ✓        | ✓  |
| Commands | ✓           | ✗     | ✓        | ✗  |
| Agents   | ✓           | ✗     | ✓        | ✓  |
| Pi Extensions | ✗      | ✗     | ✗        | ✓  |

## Structure

```
.
├── .claude-plugin/
│   └── marketplace.json  # the c4 marketplace for Claude Code: the c4 and mise-env plugins in plugins/
├── plugins/              # Claude Code plugins
│   ├── c4/               # the c4 plugin: its .claude-plugin/plugin.json, plus symlinks to skills/, agents/, commands/
│   └── mise-env/         # the mise-env plugin: manifest, hooks/, scripts/, skills/mise-env/
├── .agents/plugins/
│   └── marketplace.json  # the c4 marketplace for Codex, with the c4 plugin rooted at the repository
├── .codex-plugin/        # Codex's c4 plugin
│   ├── plugin.json       # the c4 plugin: skills/ plus the agent shim skills
│   └── skills/<agent>/   # one Codex-only skill per agent, running agents/<agent>/AGENT.md
├── .grok-plugin/         # Grok
│   ├── marketplace.json  # the c4 marketplace; its plugin entry points at the repo URL
│   └── plugin.json       # the c4 plugin, rooted at the repository, with agents listed as folders
├── docs/harness/         # codex.md, grok.md: map the Claude Code names in skills to each host
├── skills/
│   ├── guardrails/
│   │   ├── SKILL.md
│   │   └── ...
│   ├── <group>/          # group folder: no SKILL.md, skills one level down
│   │   └── <skill>/
│   │       └── SKILL.md
│   └── ...
├── commands/
│   └── <command-name>/
│       └── COMMAND.md
├── agents/
│   ├── security-auditor/
│   │   └── AGENT.md
│   └── ...
├── pi-extensions/
│   ├── permission-guard/
│   │   └── index.ts
│   ├── system-notify/
│   │   └── index.ts
│   └── web-search/
│       └── index.ts
├── .githooks/
│   └── pre-commit        # syncs the manifests' group entries; enable with git config core.hooksPath .githooks
├── scripts/
│   ├── install.sh
│   └── sync-skill-groups.py  # writes each group folder into the three c4 manifests
└── _sunset/              # retired extensions, same layout; not installable
```

Every skill and command is in the `c4` plugin automatically: Claude Code reads them through the symlinks in `plugins/c4/`, which it follows locally and copies as real files when it installs from git, while Codex and Grok, which drop symlinks, read the repository root as the plugin. The manifests never list a single skill, only group folders: `scripts/sync-skill-groups.py` writes `./skills/<group>/` into the `skills` list of all three, and the pre-commit hook runs it and stops a commit whose manifests are not staged in sync. A new agent needs three entries: its `AGENT.md` path in the `agents` list of `plugins/c4/.claude-plugin/plugin.json`, its folder in the `agents` list of `.grok-plugin/plugin.json`, and a shim skill in `.codex-plugin/skills/<name>/` (copy an existing one and change the name and description; the `AGENT.md` stays the only copy of the agent's instructions). Keep the metadata of `.codex-plugin/plugin.json` (name, description, author, homepage, repository, keywords) in step with the other two c4 manifests, and the c4 entry of `.agents/plugins/marketplace.json` in step with the one in `.claude-plugin/marketplace.json`. A skill that needs a plugin hook ships as its own Claude Code plugin, as `mise-env` does: `plugins/<name>/` holds `.claude-plugin/plugin.json`, `hooks/hooks.json` and the hook's scripts, the skill sits in `plugins/<name>/skills/<name>/` with `metadata: {internal: "true"}` in its frontmatter so `npx skills` leaves it out, and `.claude-plugin/marketplace.json` lists the plugin. Never put a `.claude-plugin/` folder under `skills/`: the c4 plugin would then contain a second manifest, which claude.ai's marketplace sync rejects. A skill or agent that uses a Claude Code name (a tool, path, environment variable, hook, invocation form or model that Codex or Grok lacks) carries the harness pointer line, copied word for word from an existing skill, directly under its H1 (an agent: under its frontmatter), with `../../../` in place of `../../` for a skill in a group folder; a Claude Code name newly used by a skill or agent needs a row in both `docs/harness/codex.md` and `docs/harness/grok.md`.

## Sunset

Sunset extensions are no longer installable and will be removed in the future. To remove an old install, run `./scripts/uninstall.sh <type> <name>`.

| Extension | Why | Use instead |
|-----------|-----|-------------|
| [codex](./_sunset/skills/codex/) | Wrapped the vendor's headless CLI with its own flags and stream parser, which broke with CLI updates and could not guarantee the read-only behaviour it promised | The runner's built-in code review, or gstack's `/codex` skill for a Codex second opinion |
| [grok](./_sunset/skills/grok/) | Wrapped the vendor's headless CLI with its own flags and stream parser, which broke with CLI updates and could not guarantee the read-only behaviour it promised; on Grok 1.0.70, plan mode does not block shell writes | The runner's built-in code review, or gstack's `/codex` skill for a Codex second opinion |
| [command-creator](./_sunset/skills/command-creator/) | Claude Code merged custom slash commands into the skill system, so new commands should be written as skills | [skill-composer](./skills/skill-composer/) |
| 🌐 [parallel-agent-workflow](./_sunset/skills/parallel-agent-workflow/) | Claude Code now runs subagents in their own git worktrees (`isolation: "worktree"`) and orchestrates them with Workflows, so a hand-rolled worktree workflow adds little | Claude Code's built-in worktree isolation and Workflows |
| [code-reviewer](./_sunset/agents/code-reviewer/) | A persona-style reviewer with no change scope, no spec, no requirement to verify findings, and no rule for what happens to a finding, so its reviews mostly produce nitpicks and design suggestions nobody needs | The code review built into your agent runner (Claude Code's `/code-review`, Codex's `codex review`, and the like) |
| 🌐 [js-code-simplifier](./_sunset/agents/js-code-simplifier/) | An unmodified import of Anthropic's official `code-simplifier` agent that presents one upstream project's code style (prefer the `function` keyword, explicit return types, and so on) as if it were the current project's standards, and tells itself to run proactively without being asked | The simplify command built into your agent runner (Claude Code's `/simplify`), or the upstream [`code-simplifier`](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-simplifier) plugin for the original |

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines on importing or creating extensions.

## License

Extensions, scripts, and docs written in this repository are under the [MIT License](./LICENSE).

Imported extensions keep their own upstream licenses. The license text and attribution live with the imported extension. See [AGD-008](.agents/decisions/AGD-008_repository-and-imported-licenses.md) and [AGD-009](.agents/decisions/AGD-009_mit-repository-license.md).
