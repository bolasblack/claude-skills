# Changelog

## 2026-12-27

### Render Mermaid diagrams with the strict security level

- **Changed:** The Mermaid initialization in `HTML-REPORT.md` no longer sets `securityLevel: "loose"`, so the report renders with Mermaid's default, strict. This ports upstream commit `7abba51febbd2ba636a1b9198192ab673f650af2` (mattpocock/skills #1652) and nothing else from upstream.
- **Why:** The report uses no HTML labels or click handlers, so nothing in it needs the loose level.

## 2026-12-07

### Load the deep-modules principle through the router

- **Changed:** The sweep loads `design-deep-modules` through the `c4-principle` router (the Skill tool on `c4-principle` with the principle's name), for the vocabulary and again for Design It Twice, and `HTML-REPORT.md` names that principle. The sweep stops, naming what to install, when the router or `c4-principle-design-deep-modules` is missing; `grill-me` and `agent-centric` are optional, and the reply notes what was skipped. The README lists what the sweep needs and what it works better with.
- **Why:** The user hid the principles behind one router so they cost almost no context, and wanted actions to load them only through it. People pick which skills to install into a project, so a missing principle or router stops the sweep and any other missing skill is skipped and noted.

## 2026-12-06

### Import the architecture sweep as code-sweep-modules

- **Changed:** Import Matt Pocock's `improve-codebase-architecture` (`skills/engineering/improve-codebase-architecture` at `3e16bfae7f8810fc16e49adce5e7fe0773c79762`) as `code-sweep-modules` in `skills/code-sweep/`, with `SKILL.md`, `HTML-REPORT.md`, `agents/openai.yaml` and the upstream MIT license. The vocabulary comes from the deep-modules principle; the grilling loop invokes `grill-me` in place of `grilling` and `domain-modeling`, and states in two sentences that the glossary and decision-record edits happen during the interview and what a glossary entry holds. Decision records are AGDs in `.agents/decisions/` instead of ADRs in `docs/adr/`: the sweep reads them, its report flags a conflict with one, and a load-bearing rejection is offered as an AGD recorded through `agent-centric`; when the project is not set up for AGDs, the reason stays in the reply and the sweep asks whether to set `agent-centric` up. `HTML-REPORT.md` names the deep-modules principle where it named `/codebase-design`, and its ADR callout is an AGD callout. `disable-model-invocation: true` and Codex's `allow_implicit_invocation: false` are removed, the description gains a trigger clause, and the harness pointer line is added.
- **Why:** The user wants the deep-module ideas used in two places: as the deep-modules principle while code is written or reviewed, and as this action when a codebase is swept on purpose. Each action invokes its principle by name and runs alone, and the `code-sweep` umbrella runs the actions in order over one scope through Claude Code's `Skill` tool, which refuses a skill with `disable-model-invocation: true`. The user keeps `grill-me` and removes `grilling` and `domain-modeling`, and records decisions as AGDs rather than ADRs. The collection's rules put the harness pointer line on every skill that names a Claude Code tool, and AGD-008 keeps the upstream license and its notice in the extension directory.
