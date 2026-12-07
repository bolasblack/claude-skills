---
title: Skills may sit one level down in group folders, listed in the c4 manifests by a synced script
description: "skills/<group>/<name>/ groups related skills under prefixed names; scripts/sync-skill-groups.py writes each group into the three c4 manifests, and a versioned pre-commit hook checks the result but never stages it."
tags: global
updates: AGD-010
updated_by: AGD-012, AGD-013
---

## Context

A family of related skills (principles and the actions that apply them) is easier to read as one folder than as scattered top-level folders. The repository had only flat skills, `skills/<name>/SKILL.md`, and every consumer assumed that depth: the install and uninstall scripts, the harness pointer line (`../../docs/harness/`), and the c4 manifests, which list no skills because each host scans `skills/` on its own.

Measured on 2026-12-06 with a dummy `skills/zz-demo-group/zz-demo-skill/` and Claude Code 2.1.337, Codex 0.172.0, Grok 1.0.100 and `npx skills`:

- Claude Code loads the nested skill only when `plugins/c4/.claude-plugin/plugin.json` lists `"skills": ["./skills/", "./skills/<group>/"]` (`claude plugin details c4` after a marketplace install: 28 skills with the entry, 27 without). Claude Code reads the listed paths only from the installed copy: `claude --plugin-dir plugins/c4` rejects every manifest path through the `skills` symlink as escaping the plugin directory, as it already does for the listed agents.
- Codex (`codex debug prompt-input`), Grok (`grok inspect`) and `npx skills add <repo> --list` find the nested skill with or without a group entry, and list it once either way. Their documentation shows only `skills/<name>/SKILL.md`; the nested scan is observed, not documented.

## Decision

1. A **group folder** is a folder directly under `skills/` (or `private/skills/`) that has no `SKILL.md` of its own and contains at least one child folder holding a `SKILL.md`. Skills may sit one level down in one: `skills/<group>/<name>/SKILL.md`. Deeper nesting is not supported.
2. A grouped skill keeps a repository-unique name with the group name as its prefix (`<group>-<topic>`, or the bare group name). Every install is flat (`~/.claude/skills/<name>`, `.agents/skills/<name>`), and the plugin namespaces by plugin, not by folder, so the folder adds no namespace.
3. `scripts/install.sh` and `scripts/uninstall.sh` find grouped skills by name and in `ALL` / `__ALL`, in the public, private and `_sunset/` roots they already scan. A group folder is never installed.
4. `scripts/sync-skill-groups.py` regenerates the group entries, `./skills/<group>/` in sorted order, in the `skills` list of all three c4 manifests: `plugins/c4/.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` and `.grok-plugin/plugin.json`. It keeps every other entry and key, and drops a list that would hold only `./skills/`, the default. Codex and Grok get the entries too although they find nested skills today: the `skills` field is each host's documented way to name skill folders, and the three manifests stay alike.
5. `.githooks/pre-commit`, enabled per clone with `git config core.hooksPath .githooks`, runs the sync script and fails the commit when a manifest differs from what is staged. It never stages anything: the committer reviews and stages the manifest change.
6. A grouped skill's harness pointer line starts both paths with `../../../` instead of `../../`.

## Consequences

- Adding or removing a group changes the manifests; a clone without the hook enabled can commit a stale manifest, and nothing else catches it.
- The sync reads the working tree, not the index: a group folder present on disk but left out of the commit still lands in the manifests.
- Developing with `claude --plugin-dir plugins/c4` does not load grouped skills; install the plugin from the local marketplace to test them.
- Skill names must be unique across all groups and flat skills; no tool checks this.
- If Codex or Grok ever stop scanning nested folders, their manifest entries already cover the groups.
