# Changelog

## 2026-12-06

- **Changed:** `mise-env` is now its own plugin, `mise-env@c4`, in the `c4` marketplace, at `plugins/mise-env/` in the repository: the plugin root holds `.claude-plugin/plugin.json`, `hooks/hooks.json` and `scripts/`, and the skill sits at `plugins/mise-env/skills/mise-env/`. The `c4` plugin no longer carries the skill or its hook. `scripts/install.sh` and `npx skills add` no longer install it; its frontmatter sets `metadata.internal: "true"`, which keeps `npx skills` from listing it.
- **Why:** Adding the repository as a marketplace on claude.ai failed with `marketplace_sync_multiple_manifests`, because the `c4` plugin, rooted at the repository, contained this skill's own `.claude-plugin/plugin.json`. Claude Code loads a skills-directory skill's hook only through that manifest, so the skill cannot drop it and stay a working hook in the `c4` plugin; it became a plugin of its own. A copy installed by the script or `npx skills` would have the skill without its hook and scripts.
- **Migration:** If the install script put the skill in a skills directory (`mise-env@skills-dir`), remove it with `./scripts/uninstall.sh --tools claude skills mise-env` (`skills ALL` no longer finds it), then run `claude plugin install mise-env@c4`. A `c4@c4` install no longer runs the hook: also install `mise-env@c4`.

## 2026-12-05

- **Changed:** `SKILL.md` now says that, installed from the `c4` marketplace, the `c4` plugin runs the same `SessionStart` hook from the repository's root `hooks/hooks.json`, and how to check that case (`c4@c4` enabled in `claude plugin list`).
- **Why:** The repository now ships as the `c4` plugin, in which the hook is declared by that plugin rather than by `mise-env@skills-dir`, so the old check would report a working install as missing.

## 2026-11-20

- Added `mise-env`: a SessionStart hook that makes each Bash command see the mise environment of the directory it runs in.
