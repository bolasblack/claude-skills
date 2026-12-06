---
name: prompt-injection-auditor
description: "Runs the c4 prompt-injection-auditor agent as a subagent (Codex only): finds prompt injection, invisible characters, attempts to bypass AI security review, and other LLM-specific risks in code, prompts, skills and configs. Use when the user asks to check a prompt, file, skill or config for prompt injection or hidden characters, or names the prompt-injection-auditor agent."
---

# prompt-injection-auditor

Hands the task to the c4 `prompt-injection-auditor` agent in a subagent. The agent's `AGENT.md` holds all of its instructions, and the Codex adapter holds how to spawn it; this skill only finds the two files and spawns the subagent.

1. Resolve this skill's directory to an absolute path, and from it the agent file `../../../agents/prompt-injection-auditor/AGENT.md` and the Codex adapter `../../../docs/harness/codex.md`. Read both in full; if either is missing, tell the user the c4 plugin install is incomplete and stop.
   Done when: you hold the absolute path of an `AGENT.md` you have read, and have read the adapter.
2. Spawn one subagent exactly as the adapter's "Run a c4 agent" row in its Subagents table says, with the `AGENT.md` path from step 1 in the message's first line. The adapter's row for `spawn_agent` that takes `fork_context` covers older models. After that first line, give the user's task and the context the agent needs: the paths or scope to audit and what the user said about them. Then wait for the agent and relay its report to the user.
   Done when: the report is relayed.
3. If `spawn_agent` is not available, follow the `AGENT.md` yourself in this session, under the tool limits its frontmatter `tools` line sets.
