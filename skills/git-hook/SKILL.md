---
name: git-hook
description: "Assess, adopt, or harden repository-local Git-hook automation. Use when setting up or standardizing project hooks, choosing between Lefthook and git-hook-pure, migrating an existing hook manager, reusing hook configuration or scripts, or bootstrapping hooks for fresh clones."
---

# Git Hook

When modifying or reviewing this skill, read [SPEC.md](SPEC.md) first. It holds the
user-owned requirements that must survive tool branches and rewrites; ordinary Git-hook
adoption does not need it.

This skill automates two explicit manager branches: Lefthook and git-hook-pure. A
generic setup request starts with assessment and recommendation, not installation. The
user owns the manager choice. If the request already names a manager, that choice gate
is satisfied unless it conflicts with an existing hook owner.

The git-hook-pure branch requires Git 2.31 or newer and a POSIX/Bourne-compatible
shell; its supported Windows surface is Git Bash. Lefthook's platforms are those its
install channels support.

Both managers stay upstream-owned: the target repository gets Lefthook through one of
Lefthook's official install channels, and git-hook-pure from an exact upstream version.
This skill bundles neither.

## Ownership

- The user owns the manager selection and every migration decision.
- An existing hook manager, `core.hooksPath`, or hand-written hook remains the current
  owner until the user explicitly chooses replacement or composition.
- The selected manager branch owns its installation and runtime model.
- The repository owns hook policy, commands, tracked configuration, and handler
  scripts.
- Git owns clone-local hooks under its resolved hooks directory. CI or server-side
  checks remain the enforcement owner because fresh clones have no installed hooks.

## Workflow

### Step 1: Inspect without mutation

Read repository guidance and inspect the worktree before recommending a manager. Find:

- unrelated dirty or staged files that must be preserved;
- existing hook-manager configs, executable non-sample files in Git's resolved hooks
  directory, and every visible `core.hooksPath` scope;
- repository-owned commands and the hooks that should run them;
- tracked script or executable directories and their naming conventions;
- the existing setup, bootstrap, devcontainer, or onboarding entry point;
- the language package manager that holds the project's development dependencies,
  and any tool manager the project actually uses, such as mise, devbox, a Nix dev
  shell, or asdf, and whether either already supplies Lefthook or can pin it;
- whether `lefthook` is available on the current `PATH`;
- explicit requirements for custom executable handlers, offline or self-contained
  operation, auditable vendoring, minimum hook-manager supply-chain surface, or code
  provenance.

Do not treat the mere presence of a tool-manager file as project adoption; check
repository guidance and actual usage. A `lefthook` executable found only on the current
machine is local convenience evidence, not fresh-clone provisioning.
git-hook-pure v4's upstream documentation discloses substantial AI assistance; when a
repository has a provenance policy, surface that compatibility fact before recommending
the branch.

**Done when:** repository rules, dirty state, current hook owner, available commands,
onboarding owner, Lefthook supply evidence, and any custom or supply-chain constraint
are each known or explicitly absent, with no repository mutation performed.

### Step 2: Recommend one manager and wait

Apply these rules in order; do not score the repository or build a comparison matrix:

1. When a hook manager already owns the repository, recommend preserving it. Migration
   requires an explicit user decision. When the Lefthook config's `lefthook` key runs
   a tracked script that assigns `trusted_release_version=`, the runner an earlier
   release of this skill copied in, recommend keeping Lefthook and moving its
   installation to an official channel.
2. Otherwise recommend **git-hook-pure** only when the hooks are best expressed as
   ordered, repository-owned executables, or when the user or repository explicitly
   requires offline/self-contained operation, reviewable vendoring, or minimum manager
   supply-chain surface.
3. Otherwise recommend **Lefthook**, the default.

A project with no package manager or tool manager that can supply Lefthook is no
reason to recommend git-hook-pure: say so, and the Lefthook branch asks the user which
manager to add. When only a current-machine Lefthook binary exists, disclose that
other contributors and fresh clones still need a documented install channel.

Report exactly:

- the current hook owner, if any;
- the recommendation and the observed facts supporting it;
- the alternative and when it would fit better;
- the fresh-clone and supply-chain consequence of each option:
  - Lefthook: installed through the selected channel, which pins its version in the
    project unless it is a system channel; a fresh clone runs the channel's install,
    then `lefthook install` through it; trust covers Lefthook's package and that
    channel.
  - git-hook-pure: a standalone executable from an exact upstream tag, committed to
    the repository; a fresh clone runs `./<manager-path> install`, and hooks need no
    package manager or network; trust covers the upstream publisher and its
    installer;
- any migration or compatibility decision still required.

Then stop. Do not add configuration or dependencies, install hooks, alter a toolchain
file, or change Git configuration until the user selects a manager. If the
user's original request explicitly selected a manager, report the assessment and
continue without asking them to repeat that selection.

**Done when:** one recommendation and its alternative are explained from repository
evidence, and the user has either explicitly selected a manager or the workflow is
waiting without mutation.

### Step 3: Run only the selected branch

- For **Lefthook**, read [references/lefthook.md](references/lefthook.md) completely,
  then follow it.
- For **git-hook-pure**, read
  [references/git-hook-pure.md](references/git-hook-pure.md) completely, then follow it.
- For another manager, identify its native repository owner and stop before using
  either documented branch's installation path. This skill does not automate that
  branch yet.

Perform the selected branch's compatibility checks before mutation. A failed check is
a blocker to report, not permission to switch managers silently.

In either branch:

- When a requested hook has no command the repository owns, including a check given
  only in words such as "syntax-check the shell scripts", propose a concrete command
  and ask the user to confirm it; do not adopt one unconfirmed.
- When the repository has no setup or onboarding surface to document the fresh-clone
  activation command, add a short section to the README, creating the README if there
  is none. Create no new task system for it.

**Done when:** exactly one selected branch has completed its own installation and
verification contract, or the branch has stopped with an evidence-backed blocker and
no unapproved fallback.

### Step 4: Report the resulting repository

Report the selected manager, tracked files changed, the direct fresh-clone activation
command, and every verification result. Distinguish a tested hook from configuration
or installation checks; unsafe or unrun hook behavior remains `unknown`. Confirm that
no global Git or tool configuration changed and that required checks remain enforced
outside local hooks.

**Done when:** the user can see what owns hook policy, how a fresh clone activates it,
what was actually tested, and any remaining unknown without relying on earlier status
updates.

## Failure Contract

- Never reset, override, or silently follow an existing `core.hooksPath`.
- Never replace or compose with an existing hook owner without the user's explicit
  decision.
- Never use a different manager because the selected branch fails installation.
- Preserve unrelated dirty and staged files throughout adoption.
- Local hooks are convenience and feedback; they are not the sole enforcement path.
