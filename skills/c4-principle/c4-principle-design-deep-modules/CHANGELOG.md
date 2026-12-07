# Changelog

## 2026-12-07

### Rename to c4-principle-design-deep-modules and load through the router

- **Changed:** `code-design-modules` is renamed `c4-principle-design-deep-modules` and moves to `skills/c4-principle/c4-principle-design-deep-modules/`; the H1 is "C4 Principle: Design Deep Modules" and `agents/openai.yaml` shows that name. The principle is hidden from the model's skill list: `disable-model-invocation: true` in the frontmatter (Claude Code and Grok) and `policy: allow_implicit_invocation: false` in `agents/openai.yaml` (Codex). The model and `code-sweep-modules` load it through the `c4-principle` router (`/c4-principle design deep modules`); a person can still invoke `/c4-principle-design-deep-modules` (Codex: `$c4-principle-design-deep-modules`). The description is one "Apply when …" line, which the router's list shows. The README lists what the skill needs and what it works better with. Install `c4-principle-design-deep-modules` and `c4-principle` in place of `code-design-modules`.
- **Why:** The user wanted principles to cost almost no context, the way pstack hides its principle skills: one visible router loads whichever principles are installed. People pick which skills to install into a project, so each README says what a skill needs and what it only works better with.

## 2026-12-06

### Rename to code-design-modules and load while writing code

- **Changed:** `codebase-design` is renamed `code-design-modules` and moves from `skills/codebase-design/` to `skills/code-design/code-design-modules/`. Its description now asks the model to apply it while designing or changing a module's interface, deciding where a seam goes, making code testable through its interface, or reviewing a change for shallow modules; it no longer claims "find deepening opportunities". `agents/openai.yaml` shows "Code Design: Modules". The vocabulary, principles, `DEEPENING.md` and `DESIGN-IT-TWICE.md` are unchanged. Install `code-design-modules` in place of `codebase-design`, and invoke it by the new name.
- **Why:** The user wants the deep-module ideas used in two places: as a principle while code is written or reviewed, and as an action when a codebase is swept on purpose. Principles live in `skills/code-design/` and actions in `skills/code-sweep/`, and names keep their prefix because installs are flat. The sweep is `code-sweep-modules`, so the principle's description leaves deepening sweeps to it, and the two descriptions do not compete.

### Import the deep-module design vocabulary

- **Changed:** Import `codebase-design` from Matt Pocock's skills repository at `c31e1691f9d22911b0819d8bf8e4624fdf190a9f`: `SKILL.md`, `DEEPENING.md`, `DESIGN-IT-TWICE.md` and `agents/openai.yaml`, unchanged, with the upstream MIT license.
- **Why:** The user wanted the deep-module vocabulary (module, interface, depth, seam, adapter, leverage, locality) available as a skill of its own. AGD-008 keeps the upstream license and its notice in the extension directory.
