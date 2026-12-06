---
title: Claude Code plugins live in plugins/, and hook skills ship as their own plugin
description: The Claude marketplace lists plugins/c4 (symlinks to skills/, agents/, commands/) and plugins/mise-env; Codex and Grok keep the c4 plugin rooted at the repository.
tags: global
updates: AGD-009
updated_by: AGD-011
---

## Context

The repository was one plugin, `c4`, rooted at the repository for Claude Code, Codex and Grok. Its root `hooks/hooks.json` mirrored the hook of `mise-env`, and `skills/mise-env/` kept its own `.claude-plugin/plugin.json`, because Claude Code loads a skills-directory skill's hook only through that manifest.

Adding the repository as a marketplace on claude.ai failed: the sync rejected the `c4` plugin with `marketplace_sync_multiple_manifests` ("plugin.json must be at .claude-plugin/plugin.json at the plugin root; found nested: 'skills/mise-env/.claude-plugin/plugin.json'"), although `claude plugin validate` passed. On 2026-12-06 the author chose a `plugins/` directory holding symlinks, with `mise-env` as a plugin of its own.

Measured with Claude Code 2.1.337, Codex 0.172.0 and Grok 1.0.100: Claude Code follows a symlinked folder in a plugin read in place from a local marketplace and copies it as real files when it installs from git; Codex and Grok drop symlinks when they install.

## Decision

1. `.claude-plugin/marketplace.json` lists two plugins: `c4` at `./plugins/c4` and `mise-env` at `./plugins/mise-env`. The repository root is no longer a Claude Code plugin, and the root `.claude-plugin/plugin.json` and `hooks/hooks.json` are gone.
2. `plugins/c4/` holds the c4 manifest, `.claude-plugin/plugin.json`, and symlinks to the real `skills/`, `agents/`, `commands/` and `LICENSE`. Skills, agents and commands stay at their top-level paths, so `scripts/install.sh` and `npx skills` read them unchanged.
3. Codex and Grok keep the c4 plugin rooted at the repository. Codex reads its own marketplace, `.agents/plugins/marketplace.json` (it takes precedence over `.claude-plugin/marketplace.json`), with `source: "./"`, and `.codex-plugin/plugin.json`. Grok keeps `.grok-plugin/`.
4. A skill that needs a plugin hook ships as its own Claude Code plugin in `plugins/<name>/`, with the hook's manifest and scripts at the plugin root and the skill in `plugins/<name>/skills/<name>/`. It is Claude Code only, installs only as a plugin, and sets `metadata.internal: "true"` so `npx skills`, which also reads `.claude-plugin/marketplace.json`, leaves it out. No folder under `skills/` holds a `.claude-plugin/`.
5. This updates AGD-009 decision 2: the manifests that declare `"license": "MIT"` are now `plugins/c4/.claude-plugin/plugin.json`, `plugins/mise-env/.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` and `.grok-plugin/plugin.json`.

## Consequences

- Each Claude Code plugin folder holds one manifest, its own, which is what the claude.ai sync requires.
- A `c4@c4` install no longer runs the `mise-env` hook; Claude Code users install `mise-env@c4` for it. Codex and Grok get no `mise-env` and no plugin hooks from c4.
- Claude Code users install the c4 skills through symlinks. `claude plugin validate plugins/c4` cannot read through them and warns; validate the real folders for content.
- The c4 entry exists in two marketplace files, `.claude-plugin/` and `.agents/plugins/`, and must be kept in step by hand.
- GitHub does not browse into the symlinked folders of `plugins/c4/`.
