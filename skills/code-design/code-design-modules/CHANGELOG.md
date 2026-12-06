# Changelog

## 2026-12-06

### Rename to code-design-modules and load while writing code

- **Changed:** `codebase-design` is renamed `code-design-modules` and moves from `skills/codebase-design/` to `skills/code-design/code-design-modules/`. Its description now asks the model to apply it while designing or changing a module's interface, deciding where a seam goes, making code testable through its interface, or reviewing a change for shallow modules; it no longer claims "find deepening opportunities". `agents/openai.yaml` shows "Code Design: Modules". The vocabulary, principles, `DEEPENING.md` and `DESIGN-IT-TWICE.md` are unchanged. Install `code-design-modules` in place of `codebase-design`, and invoke it by the new name.
- **Why:** The user wants the deep-module ideas used in two places: as a principle while code is written or reviewed, and as an action when a codebase is swept on purpose. Principles live in `skills/code-design/` and actions in `skills/code-sweep/`, and names keep their prefix because installs are flat. The sweep is `code-sweep-modules`, so the principle's description leaves deepening sweeps to it, and the two descriptions do not compete.

### Import the deep-module design vocabulary

- **Changed:** Import `codebase-design` from Matt Pocock's skills repository at `c31e1691f9d22911b0819d8bf8e4624fdf190a9f`: `SKILL.md`, `DEEPENING.md`, `DESIGN-IT-TWICE.md` and `agents/openai.yaml`, unchanged, with the upstream MIT license.
- **Why:** The user wanted the deep-module vocabulary (module, interface, depth, seam, adapter, leverage, locality) available as a skill of its own. AGD-008 keeps the upstream license and its notice in the extension directory.
