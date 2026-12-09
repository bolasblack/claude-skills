# Lefthook Branch

Read this file only after the user selects Lefthook.

Lefthook reaches the repository through one of its official install channels,
preferring one the project already uses, and that channel owns the Lefthook version.
This skill holds no Lefthook version, binary, or checksum. Lefthook's official install
docs start at <https://lefthook.dev/install>, with one page per channel such as
<https://lefthook.dev/installation/node/>; read the selected channel's page at adoption
time, because package names and commands there change between releases.

## Branch Ownership

- The repository's one YAML Lefthook config owns hook jobs, remotes, script references,
  and any `min_version`.
- The selected install channel owns the Lefthook version and binary: the lockfile of a
  language dependency, the config of an adopted tool manager, or each developer's own
  system install.
- The repository's existing setup surface owns fresh-clone activation.

## Workflow

### Step 1: Resolve the config owner

Use one of Lefthook's supported YAML main-config names:

- `lefthook.yml`
- `lefthook.yaml`
- `.lefthook.yml`
- `.lefthook.yaml`
- `.config/lefthook.yml`
- `.config/lefthook.yaml`

Preserve an existing config and all existing jobs. If the repository has multiple main
configs, or only a TOML/JSON config, stop and surface the ownership decision instead of
creating a competing YAML file. When no config exists, follow an observed repository
convention or use `lefthook.yml` as the fallback.

When the config sets `lefthook: sh ./<path>` and the tracked script at `<path>` assigns
`trusted_release_version=`, the repository uses the runner an earlier release of this
skill copied in. Read [lefthook-runner-migration.md](lefthook-runner-migration.md) in
full and follow it alongside the steps below.

Reconfirm that every existing non-sample hook and every visible `core.hooksPath` value
was disclosed before the user selected Lefthook. `lefthook install` renames an existing
non-Lefthook hook to `<hook>.old` and installs its own wrapper without chaining the old
hook, so a force-free install is not automatic migration protection.

**Done when:** exactly one YAML config owner is selected, every existing job and hook
owner is preserved or covered by the user's migration decision, and no incompatible
`core.hooksPath` remains unresolved.

### Step 2: Choose the install channel

[lefthook-packages.md](lefthook-packages.md) lists, per manager, its channel, Lefthook's
package name, the add command, and the `lefthook` key. Look a manager up there rather
than reading the file:

```sh
grep -iE '^\| Manager|^(\| |- )<manager>[ :]' <this skill's directory>/references/lefthook-packages.md
```

A manager with no row is not a Lefthook channel.

Take the first channel that applies:

1. **Language dependency.** The project manages development dependencies with a
   package manager that has a `language` row. Add Lefthook as a development dependency
   there; the lockfile then pins the exact version. When several qualify, use the one
   the existing onboarding runs at the repository root, or ask.
2. **Adopted tool manager.** The project already provisions its tools with a tool
   manager it actually uses that has a `tool` row. Add Lefthook there, pinned the way
   that manager pins the project's other tools.
3. **Ask the user.** Otherwise stop and ask. Recommend one package manager or tool
   manager with a row to add to the project, chosen from repository evidence: its
   languages, its existing tooling, and its contributors' platforms where visible, such
   as a CI matrix or setup docs. Offer a `system` row, where each developer installs
   Lefthook themselves, as the alternative. Never choose a system channel without the
   user's explicit confirmation. A manager the user approves adding is then channel 1
   or 2. List the candidates with the command below; add `language|` to the group when
   the project's language has a row but no package manager yet:

   ```sh
   grep -E '^\| Manager|\| (tool|system) \|' <this skill's directory>/references/lefthook-packages.md
   ```

Use only package managers, tool managers, and task systems the project already has or
the user approved in item 3. State the selected channel and its evidence before
editing.

When the project's tool manager (a `tool` row) also pins the item 1 package manager,
run every command of that package manager in this branch through the tool manager:
the add command, its install, and the `lefthook` key. The prefix is the tool manager's
key without its final `lefthook`, as in `mise exec -- pnpm add -D lefthook`,
`mise exec -- pnpm install`, and `mise exec -- pnpm exec lefthook`. A shell without
the tool manager's activation, such as an agent's shell or a GUI Git client running a
hook, finds no project `pnpm` (`pnpm: not found`) or a different version; through
the tool manager, every command and every hook job gets the project's pinned package
manager and runtime.

The channel's install, in Steps 4 and 5, installs Lefthook from what the project
records: the package manager's install for item 1 (such as `pnpm install`), the tool
manager's install for item 2 (such as `mise install`), or each developer's own install
for a system channel. When a tool manager pins the package manager, it is both, in
order: `mise install`, then `mise exec -- pnpm install`.

**Done when:** one channel is selected from repository evidence or the user's answer in
item 3, and every channel earlier in the list is shown not to apply.

### Step 3: Configure Lefthook, then add it

Write the YAML config before adding Lefthook. Lefthook's npm package runs
`lefthook install` from its `postinstall` script outside CI; with no config yet, that
writes a commented example `lefthook.yml` and installs a placeholder
`prepare-commit-msg` hook.

In the selected YAML config, preserve all existing hooks and set Lefthook's official
keys:

- `lefthook`: for a language dependency or tool manager, the command that runs the
  project's own Lefthook, from the manager's row in the package file. Generated hooks
  otherwise run the first `lefthook` on `PATH`, which may be a different version than
  the one the project pins. Leave it unset for the system channel. Route it through a
  tool manager that pins the package manager, as Step 2 says.
- `min_version`: Lefthook's ordinary minimum, which rejects older binaries and accepts
  every newer one. For the system channel, set it to the version `lefthook version`
  reports in Step 5, the version this setup was verified with. A pinning channel
  already fixes the version, so add none there; keep an existing value and make sure
  the pinned version satisfies it.

Keep jobs grounded in commands the repository already owns. Reuse existing task entry
points and extract a script only when several hooks need the same real logic.

Then, for a language dependency or tool manager, add Lefthook with the row's add
command, routed as Step 2 says and checked against the channel's upstream page,
letting it update the manifest and lockfile, and follow any note under the table for
that manager. The add commands
name no version, so they take the latest; pick the version the project's dependency
policy allows, such as a minimum release age. This skill chooses no version. Give a
tool manager that exact version, never `latest`, even where its upstream page shows
`@latest`: `mise use lefthook@latest` writes `lefthook = "latest"`, which pins nothing.
When that
creates a directory the ecosystem conventionally ignores, such as `node_modules/` or
`.venv/`, and the repository does not ignore it, add it to `.gitignore`.

**Done when:** the channel's manifest and lockfile (if any) record Lefthook, any
directory the dependency created is ignored, the YAML sets `lefthook` exactly when the
channel pins the version, any `min_version` is satisfied by the installed version,
existing jobs remain, and every job resolves to a real repository command or script.

### Step 4: Wire fresh-clone onboarding

The activation command is `lefthook install` run through the selected channel: the
`lefthook` command from Step 3 for a pinning channel, or plain `lefthook install` after
installing Lefthook for the system channel. This direct command is the documented
path. Lefthook's npm `postinstall` is only a convenience: `--ignore-scripts` skips it,
and pnpm runs it only when the project allows it (the pnpm note in
lefthook-packages.md).

Make an existing setup or bootstrap entry run the channel's install (Step 2) and the
activation command; both carry the Step 2 tool-manager prefix where it applies. Keep
the direct command discoverable in the existing README, CONTRIBUTING guide, or
equivalent, or as SKILL.md Step 3 says when there is none. For the system
channel, link the upstream install docs there; for a package manager or tool manager
added in Step 2 item 3, link that manager's own install docs. Create no new task system or package
lifecycle script for Git hooks.

**Done when:** a new contributor has one documented path from clone to installed hooks,
and any existing bootstrap entry delegates without duplicating setup logic.

### Step 5: Install and verify

Run the channel's install (Step 2), then the activation command, then
`lefthook validate`, `lefthook check-install`, and `lefthook version`, each through the
same command.

Inspect repository status and diff. A tool manager may record per-user state outside
the repository, such as mise's trust record (the mise note in
[lefthook-packages.md](lefthook-packages.md)); that is not global configuration, but
report it. Exercise a real hook only when its commands and possible file mutations
are safe for the task; otherwise report live hook behavior as `unknown`.

**Done when:** each command exits zero, the reported version satisfies any
`min_version`, no global Git or tool configuration changed and any per-user state the
tool manager wrote is reported, tracked diffs contain only the approved adoption, and
every unrun hook or platform behavior remains explicit.

## Failure Contract

- `lefthook install` refuses when `core.hooksPath` is set or a `<hook>.old` file
  exists. Report that blocker and resolve its owner with the user; `--force` and
  `--reset-hooks-path` are the user's explicit decision, never a default.
- A failed install through the selected channel is a blocker to report. Moving to
  another channel is the user's decision.
