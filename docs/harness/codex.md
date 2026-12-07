# c4 in Codex

c4 skills use Claude Code names. In Codex, read this file once per session, then map each Claude Code name in a skill with the tables below. `<plugin>` means the folder that holds `skills/` and `docs/`: in the skill catalog's skill-root alias table, it is the parent of the `skills` root. If a name has no row, drop it and say so. Never pass a field the tool schema rejects.

## Tools

| Claude Code | Codex |
| --- | --- |
| `Read`, `Grep`, `Glob` | `exec_command` with `cat`, `rg`, `find`. In code mode it is `tools.exec_command` inside `exec`. |
| `Bash` | `exec_command`. |
| `Edit`, `Write` | `apply_patch`. |
| `WebFetch` | None: fetch with `curl` through `exec_command`. The sandbox blocks the network by default, so ask for escalation. |
| Invoke a skill by name (the `Skill` tool) | There is no skill tool. Read that skill's `SKILL.md` in full through the shell, at the path the skill catalog gives, and follow it. When the step passes an argument to the skill, read it as the input that skill's text refers to, such as the principle name for `c4-principle`. |
| `allowed-tools` in a skill's frontmatter, `tools` in an agent's | Codex ignores both. Read them as the kinds of tools the skill or agent expects, mapped with this table. |

## Subagents

Codex spawns a subagent only when a skill or the user asks for one; a skill step that says to use a subagent is that request.

| Claude Code | Codex |
| --- | --- |
| `Agent` tool, "a subagent" | `spawn_agent` with `task_name` and `message`. Pass `fork_turns: "none"` for a fresh agent that sees only the message. It returns at once; call `wait_agent`, and the agent's final answer arrives as a message to you. |
| Several subagents run concurrently | Call `spawn_agent` once per agent, then `wait_agent` until every final answer has arrived. |
| A read-only subagent (`Explore`) | No role is read-only. Put "read-only: do not edit files or run commands that change anything" in the message, and check `git status` afterward. |
| Run a c4 agent (`security-auditor`, `prompt-injection-auditor`) | `spawn_agent` with `task_name`, `fork_turns: "none"`, and a `message` whose first line is `Read <plugin>/agents/<name>/AGENT.md (absolute path) before anything else and act as the agent it defines; its frontmatter tools line lists the only kinds of tools you may use (Read, Grep and Glob mean read-only inspection with cat, rg and find; run other commands only if the line lists Bash)`, followed by the task, scope and paths. Codex does not enforce that tools line. Then `wait_agent` and relay the final message. |
| `spawn_agent` that takes `fork_context` and no `task_name` (older models) | Pass `message` and `fork_context: false` instead of `task_name` and `fork_turns`. |

## Models

| Claude Code | Codex |
| --- | --- |
| `opus`, `sonnet`, `haiku`, `fable`, a `claude-*` model id, and an effort for one of them | Omit `model` and `reasoning_effort` so the agent runs on the session model, and say so. |

## Skills and invocation

| Claude Code | Codex |
| --- | --- |
| `/<name>`, `/c4:<name>`, with any arguments after the name | `$<name>`, `$c4:<name>`, with the same arguments after it. `/skills` lists the skills. |
| `.claude/skills/` | `.agents/skills/`, read from the working directory up to the repository root. |
| `~/.claude/skills/` | `~/.agents/skills/`. |

## Paths and config

| Claude Code | Codex |
| --- | --- |
| `CLAUDE.md`, the project's or user's instruction file | `AGENTS.md`. Codex reads `CLAUDE.md` only when `project_doc_fallback_filenames` lists it. A file a skill manages under the name `CLAUDE.md`, such as agent-centric's `.agents/CLAUDE.md`, keeps its name. |

## Hooks and environment variables

| Claude Code | Codex |
| --- | --- |
| `hooks:` in a skill's frontmatter | Not run: do that step by hand where the skill depends on it. |
| `CLAUDE_SKILL_DIR` | None: the folder that holds the skill's `SKILL.md`, from the skill catalog. Set it yourself when a command uses it. |
| `CLAUDE_PROJECT_DIR` | None: the root of the project you are working in. Set it yourself when a command uses it. |

## Claude Code-only features

When a step needs a Claude Code feature that has no row above and no Codex equivalent, put one line in your reply, `Skipped in Codex: <step>. <reason>.`, then go on to the next step. Do not stop, ask, or retry. When a later step needs what the skipped step made, leave a placeholder and name it in the line.
