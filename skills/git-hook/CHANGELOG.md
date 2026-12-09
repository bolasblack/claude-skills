# Changelog

## 2026-12-09

### Run a tool-provisioned package manager through its tool manager

- **Changed:** When the project's tool manager also pins the language package manager that supplies Lefthook, every command of that package manager runs through the tool manager: the add command, its install, the YAML `lefthook` key, and so the documented activation command, as in `mise exec -- pnpm add -D lefthook`, `mise exec -- pnpm install`, and `mise exec -- pnpm exec lefthook`. The channel's install is now defined: the package manager's install, the tool manager's install, or both in order (`mise install`, then `mise exec -- pnpm install`) when the tool manager pins the package manager.
- **Why:** Git runs hooks with the environment of the program that runs Git. In a GUI client or a shell without mise's activation, `pnpm exec lefthook` failed every commit with `pnpm: not found`, and a `pnpm` of another version on the `PATH` broke the hook too; an agent's shell has the same gap when it adds or installs. Through mise, every command and hook job gets the project's pinned pnpm and Node.js.
- **Migration:** A repository set up with a bare language key keeps working wherever the package manager is on the `PATH`; to cover other Git clients, change the key and run the activation command again.

### Approve Lefthook's pnpm build by editing `allowBuilds`

- **Changed:** For pnpm, the agent adds `lefthook: true` under `allowBuilds` in `pnpm-workspace.yaml` by hand, then runs `pnpm add -D lefthook`, instead of `pnpm add -D --allow-build=lefthook lefthook`.
- **Why:** Before pnpm 11.23.0, `--allow-build` replaced every other `allowBuilds` entry and reordered the file.

### Install Lefthook through the project's own channel

- **Changed:** The Lefthook branch no longer copies a bundled runner into the target repository. The skill holds no Lefthook version, checksum, or downloader; the agent adds the version the project's dependency policy allows. The agent installs Lefthook through one of Lefthook's official channels: as a development dependency of the project's language package manager when Lefthook publishes to it (npm, PyPI, RubyGems, Go, Composer, Swift), else through a tool manager the project already uses (mise, devbox, a Nix dev shell, asdf, or similar). When neither exists, the agent stops and asks: it recommends a package manager or tool manager suited to the repository to add, and offers a system channel, where each developer installs Lefthook, as the alternative, used only on the user's explicit confirmation. A new reference, `references/lefthook-packages.md`, lists Lefthook's package name, add command, and `lefthook` key per manager, one grep-able line each. A directory the new dependency creates, such as `node_modules/`, is added to `.gitignore` when the repository does not already ignore it. With a pinning channel the YAML `lefthook` key runs the project's own copy; `min_version` is Lefthook's ordinary minimum, set for the system channel to the version the setup was verified with and optional where a lockfile or tool manager pins the version. Fresh-clone activation is `lefthook install` through that channel. Unlike the runner, which never ran `mise trust`, a tool manager may now write per-user state such as mise's trust record; the agent reports it.
- **Why:** The runner accepted exactly one Lefthook release, verified against checksums inside it, and required `min_version` to equal it, so the skill decided every project's Lefthook version: a project could not upgrade without a new skill release, and projects set up earlier stayed on the old version, one of them hitting a bug already fixed in a later Lefthook. The user decided that the skill should not manage the version and should not be tied to npm, since projects in any language must work. The user discourages system channels, which leave the version to each developer's machine, and wants one used only when confirmed.

### Recommend Lefthook by default

- **Changed:** Lefthook is the default recommendation. git-hook-pure is recommended only for ordered repository-owned executables or an explicit offline, self-contained, reviewable-vendoring, or minimum supply-chain requirement. A project with no channel that can supply Lefthook no longer leads to recommending git-hook-pure; the Lefthook branch asks which manager to add instead.
- **Why:** The user decided that git-hook-pure is for complex requirements and that ordinary projects use Lefthook; a missing install channel is solved by adding one, not by changing managers.

### Recommend from the repository, not the agent's machine

- **Changed:** A Lefthook binary on the current machine no longer counts toward recommending Lefthook; only the project's language package manager or adopted tool manager does.
- **Why:** The recommendation depended on which machine the agent ran on, although a binary found only there provisions no fresh clone.

### Ask for missing hook commands

- **Changed:** In both the Lefthook and git-hook-pure branches, when a requested hook has no command the repository owns, including a check described only in words, the agent proposes a concrete command and asks the user to confirm it instead of adopting one unasked.
- **Why:** A hook command the agent invents becomes repository policy that nobody chose.

### Document activation when the repository has no onboarding

- **Changed:** In both branches, when the repository has no setup or onboarding surface, the agent documents the fresh-clone activation command in a short README section, creating the README if there is none, still without adding a task system.
- **Why:** The activation steps assumed an existing onboarding surface, so a repository without one got no documented path from clone to installed hooks.

### Migrate repositories that use the copied runner

- **Changed:** When the Lefthook config runs a tracked script through `lefthook: sh ./<path>` and that script carries the runner's trusted release version, the agent recommends keeping Lefthook and moving its installation to an official channel, then follows a new migration reference: choose the channel, delete the runner and its `.gitattributes` line, replace the runner's `lefthook` value, drop `assert_lefthook_installed` and `no_auto_install`, keep `min_version` as an ordinary minimum, and point onboarding at the new activation command.
- **Why:** Repositories adopted with the runner stay pinned to the runner's single Lefthook release until they move to an install channel the project owns.
- **Migration:** Hooks installed in existing clones still call the deleted runner, so every commit there fails until the clone runs the channel's install and then the new activation command; warn contributors before merging the migration. The runner's cache under `<git-common-dir>/lefthook/` may then be deleted.
