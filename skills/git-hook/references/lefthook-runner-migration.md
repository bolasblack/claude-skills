# Migrating From the Copied Lefthook Runner

Read this file only when [lefthook.md](lefthook.md) Step 1 finds the copied runner: the
YAML config sets `lefthook: sh ./<path>`, and the tracked script at `<path>` assigns
`trusted_release_version=`. That runner downloaded one Lefthook release, checked it
against checksums inside the script, and cached it under Git's private directory. The
config written with it usually also holds an exact `min_version` equal to that release,
`assert_lefthook_installed: true`, and `no_auto_install: true`.

The migration keeps the config's jobs and moves Lefthook's supply to an install
channel. Present it to the user as one change and apply it after their approval:

1. Choose the install channel with [lefthook.md](lefthook.md) Step 2.
2. Delete the tracked runner script and its line in the root `.gitattributes`
   (`/<path> text eol=lf`); delete that file only when the line was its sole content.
3. In the YAML config, replace `lefthook: sh ./<path>` with the value lefthook.md
   Step 3 gives for the channel (none for the system channel), and remove
   `assert_lefthook_installed` and `no_auto_install`, which existed for the runner.
   Keep `min_version`; it now acts as Lefthook's ordinary minimum.
4. Replace every `sh ./<path> install` in onboarding and setup entries with the
   channel's activation command, and remove any other reference to `<path>`.
5. Continue with lefthook.md Steps 3 to 5.

Hooks installed in existing clones still call `sh ./<path>`. Once the script is gone,
every commit in such a clone fails (`sh` reports, for example,
`cannot open ./<path>`) until the clone runs the channel's install and then the
activation command, the path onboarding documents; the activation command alone can
fail first, as `npm exec --no -- lefthook install` does before `npm install`. Tell the
user to warn contributors before merging the migration. Each clone may then delete the
runner's cache at `<git-common-dir>/lefthook/`, which was never tracked.

**Done when:** no tracked file references `<path>` or `trusted_release_version`, the
YAML holds neither runner key, onboarding names only the new install and activation
path, and the report tells the user that existing clones must run that path and that
contributors need warning before the merge.
