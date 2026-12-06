---
title: MIT license for work written in this repository
description: Extensions, scripts, and docs written here are MIT, replacing personal use. Imported extensions still keep their upstream license.
tags: global
updates: AGD-008
updated_by: AGD-010
---

## Context

AGD-008 put the work written in this repository under personal use and had no license file. Claude's plugin marketplace validation fails without a root license (`claude plugin validate --strict` reports `LICENSE_MISSING`), so adding `bolasblack/claude-skills` as a marketplace reported a plugin that failed validation. The author decided on 2026-12-06 to license everything written here under MIT, and to leave imported extensions under their original authors' licenses.

## Decision

1. Extensions, scripts, and docs written for this repository are under the MIT License, copyright c4605. The root `LICENSE` file holds the text. This replaces AGD-008 decision 1's personal use.
2. The plugin manifests (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `.grok-plugin/plugin.json`) declare `"license": "MIT"`.
3. A package that carries its own copy of the repository license, such as `skills/skill-composer/LICENSE.md`, carries the MIT text.
4. AGD-008 decisions 2 to 7 stand: an imported extension keeps its upstream license, its license text and required attribution live in its directory, and the import does not relicense it to MIT.

## Consequences

- The README and `CONTRIBUTING.md` state MIT for work written here and the upstream license for each import.
- The repository passes the plugin validator's license check.
- Work released earlier under personal use is now also available under MIT.
