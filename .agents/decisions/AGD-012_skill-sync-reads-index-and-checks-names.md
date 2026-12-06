---
title: "The skill group sync reads the index and refuses skill names shared by two skills"
description: "scripts/sync-skill-groups.py finds skills in the index, not the working tree, and fails naming both paths when two skills under skills/ and private/skills/ share a name."
tags: global
updates: AGD-011
---

## Context

AGD-011 left two gaps in its consequences: the sync read the working tree, so a group folder on disk but left out of a commit still landed in that commit's manifests; and nothing checked that skill names stay unique, though every install is flat and a grouped skill can take the name of a flat one.

## Decision

1. `scripts/sync-skill-groups.py` finds skills in the index (`git ls-files`) when the repository root is the top of a git work tree, so a commit's manifests list the groups that commit holds. Outside a git work tree, or without git, it reads the working tree.
2. Before writing the manifests, the same script checks that no two skill folders share a name: flat `skills/<name>/`, grouped `skills/<group>/<name>/`, and the same under `private/skills/`. On a duplicate it writes nothing, exits non-zero and names both paths, so the pre-commit hook fails the commit. `private/` is its own repository, so it is read from its own index when it is one, else from its working tree. Sunset skills and the Codex shims in `.codex-plugin/skills/` are not installed and are not checked.
3. The check lives in the sync script rather than a second script or the hook, because the sync script already holds the one definition of where skills live and already runs in the hook; a second script would copy that definition.

## Consequences

- A group folder left unstaged stays out of the manifests until it is staged.
- Running the sync by hand also reports duplicate names, and refuses to update the manifests until they are fixed.
- The script's name says sync while it also checks names.
