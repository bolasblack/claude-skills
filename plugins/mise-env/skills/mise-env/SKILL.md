---
name: mise-env
description: Gives each Claude Code Bash command the mise environment of the directory it runs in, through a SessionStart hook the mise-env plugin ships. Use when Bash commands show mise variables or tool versions from the wrong directory, such as one inherited from a shared `claude --bg` daemon, or when asked how mise env works in Claude Code sessions.
compatibility: Claude Code only, installed as the mise-env plugin from the c4 marketplace. Needs mise on PATH and bash.
metadata:
  internal: "true"
---

# mise-env

This skill and its hook ship as the `mise-env` plugin of the `c4` marketplace (`mise-env@c4`). The plugin's `SessionStart` hook runs `scripts/mise-env-hook.sh` at the plugin root (`../../scripts/` from this file), which appends

```
eval "$(mise hook-env -s bash -q)"
```

to the file named by `$CLAUDE_ENV_FILE`. Claude Code sources that file before each Bash command, so mise recomputes the environment for the command's starting directory. Without it, a session keeps the mise variables of the directory where Claude Code or the shared `claude --bg` daemon started.

The hook does nothing, silently, when `CLAUDE_ENV_FILE` is empty or `mise` is not on PATH, and it always exits 0, so a session start never breaks. The cost is about 8 ms per command.

## Gaps

- `cd X && cmd` inside one command still runs `cmd` with the old environment: the sync happens before the command starts. The next command is correct.
- The Claude process, other hooks and MCP servers keep their inherited environment. Only Bash tool commands are corrected.

## Check that it works

1. `claude plugin list` (or `/plugin`) lists `mise-env@c4` as enabled.
2. In a directory with a `.mise.toml` that sets `X=a`, then a directory without one, run these as separate Bash commands: `echo $X`, `cd <dir with .mise.toml>`, `echo $X`, `cd <other dir>`, `echo $X`. Expect unset, then `a`, then unset.
3. `bash ../../scripts/mise-env-hook.test.sh`, run from this file's directory, passes.

The user switches the hook off in `/plugin` by disabling `mise-env@c4`. An agent leaves the plugin files as they are.
