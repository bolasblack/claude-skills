# c4 in Grok

c4 skills use Claude Code names. In Grok, read this file once per session, then map each Claude Code name in a skill with the tables below. `<plugin>` means the folder that holds `skills/` and `docs/`: the skill's absolute path is in the Available Skills list, and `<plugin>` is the folder that holds the `skills` folder in that path. If a name has no row, drop it and say so. Never pass a field the tool schema rejects.

Grok gives a session either snake_case tools or Cursor-style tools. The tables name the snake_case tool first and the Cursor-style one in brackets; use the one your tool list has.

## Tools

| Claude Code | Grok |
| --- | --- |
| `Read` | `read_file` [`Read`] |
| `Grep` | `grep` [`Grep`] |
| `Glob` | `list_dir`, the `glob` field of `grep`, or `find` in the shell [`Glob`] |
| `Bash` | `run_terminal_command` [`Shell`] |
| `Edit` | `search_replace` [`StrReplace`] |
| `Write` | `write` [`Write`] |
| `WebFetch` | `web_fetch` [`WebFetch`] |
| Invoke a skill by name (the `Skill` tool) | There is no skill tool. Read that skill's `SKILL.md` in full, at the absolute path the Available Skills list gives, and follow it. When the step passes an argument to the skill, read it as the input that skill's text refers to, such as the principle name for `c4-principle`. |
| `allowed-tools` in a skill's frontmatter, `tools` in an agent's | Map each tool name with this table. |

## Subagents

| Claude Code | Grok |
| --- | --- |
| `Agent` tool, "a subagent" | `spawn_subagent` with `prompt` and `description` [`Task`]. Omit `subagent_type` for a general-purpose agent. `background` defaults to `true`: pass `background: false` to wait for the answer. |
| Several subagents run concurrently | Spawn each with `background: true`, then collect every answer with `get_command_or_subagent_output` or `wait_commands_or_subagents` [`Await`]. |
| A read-only subagent (`Explore`) | The built-in `explore` type cannot be chosen by name. Omit `subagent_type`, put "read-only: do not edit files or run commands that change anything" in the prompt, and check `git status` afterward. |
| Run a c4 agent (`security-auditor`, `prompt-injection-auditor`) | `spawn_subagent` with `subagent_type: "c4:<name>"`, `prompt` (the task, scope and paths), `description`, and `background: false`. |

## Models

| Claude Code | Grok |
| --- | --- |
| `opus`, `sonnet`, `haiku`, `fable`, a `claude-*` model id, and an effort for one of them | Omit `model` so the agent runs on the session model, and say so. `spawn_subagent` takes no effort. |

## Skills and invocation

| Claude Code | Grok |
| --- | --- |
| `/<name>`, `/c4:<name>`, with any arguments after the name | `/<name>`, with the same arguments after it. Grok shows `/c4:<name>` only when the name collides with another skill or a built-in command. |
| `.claude/skills/`, `~/.claude/skills/` | Keep them: Grok reads both, beside `.grok/skills/` and `.agents/skills/`. A project's skills load once the folder is trusted. |

## Paths and config

| Claude Code | Grok |
| --- | --- |
| `CLAUDE.md` | Keep it: Grok reads `CLAUDE.md` and `AGENTS.md` in each folder from the repository root down to the working directory, and `~/.claude/CLAUDE.md`. |

## Hooks and environment variables

| Claude Code | Grok |
| --- | --- |
| `hooks:` in a skill's frontmatter | Not run: do that step by hand where the skill depends on it. |
| `CLAUDE_SKILL_DIR` | Grok fills `${CLAUDE_SKILL_DIR}` only when the user runs the skill as a slash command. Otherwise it is the folder that holds the skill's `SKILL.md`; set it yourself when a command uses it. |
| `CLAUDE_PROJECT_DIR` | Set only for hooks. In a command, set it yourself to the root of the project you are working in. |

## Claude Code-only features

When a step needs a Claude Code feature that has no row above and no Grok equivalent, put one line in your reply, `Skipped in Grok: <step>. <reason>.`, then go on to the next step. Do not stop, ask, or retry. When a later step needs what the skipped step made, leave a placeholder and name it in the line.
