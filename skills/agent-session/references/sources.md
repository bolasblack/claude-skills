# Session Sources

Read this file before acquiring an unseen coding-agent session.

## Reader interface

From the skill directory, run:

```text
python3 scripts/session_reader.py SOURCE list --cwd DIR --json
python3 scripts/session_reader.py SOURCE show SELECTOR --cwd DIR --view reply --json
python3 scripts/session_reader.py SOURCE show SELECTOR --cwd DIR --view session --json
```

`SOURCE` is one of `claude`, `codex`, `cursor`, `grok`, `pi`, or `opencode`.
`SELECTOR` is `latest`, a native session ID, an explicit store/transcript path,
or words that uniquely match available session metadata. File-backed sources
accept exported paths even when they are outside the default store. For
OpenCode, a database path selects that database's latest root session for the
cwd; use an ID for a particular session. For Cursor, use a CLI `meta.json`,
`store.db`, or role-tagged transcript path; a shared Desktop `state.vscdb` path
is provenance, not a unique session selector. Use `list` after a zero-match or
ambiguous-match error; ask the user to choose rather than guessing.

`reply` returns the selected round. `session` additionally returns normalized
user and assistant text turns. Both exclude thinking, tool calls, tool results,
and stored instructions.

The result includes:

```json
{
  "source": "grok",
  "session_id": "...",
  "path": "...",
  "cwd": "...",
  "selected_by": "latest|id|path|match",
  "completed_at": "...",
  "completeness": "completed|partial|unknown",
  "request": "...",
  "reply": "...",
  "warnings": []
}
```

Treat warnings as integrity limits. A malformed live tail, cancellation,
truncation, failure, missing boundary, empty reply, or unsupported content
prevents an unqualified completion claim.

## Native stores and completion evidence

| Source | Default store | `completed` evidence |
|---|---|---|
| Claude Code | `${CLAUDE_CONFIG_DIR:-~/.claude}/projects/**/*.jsonl` | `message.stop_reason == end_turn` on the active main chain |
| Codex | `${CODEX_HOME:-~/.codex}/sessions/**/*.jsonl` | `event_msg.task_complete` with a non-error `last_agent_message` |
| Cursor | CLI chat `meta.json`/`store.db`; Desktop `state.vscdb`; project transcripts when present | No stable local round marker; ordinary local candidates remain `unknown` |
| Grok | `${GROK_HOME:-~/.grok}/sessions/**/updates.jsonl` | `turn_completed` with `stop_reason == end_turn` |
| Pi | `${PI_CODING_AGENT_DIR:-~/.pi/agent}/sessions/**/*.jsonl` | Active-branch assistant message with `stopReason == stop` |
| OpenCode | `${XDG_DATA_HOME:-~/.local/share}/opencode/opencode.db` or `OPENCODE_DB` | Assistant `finish == stop`, `time.completed`, and no error |

Cursor discovery supports CLI `meta.json` plus read-only `store.db`
`meta`/`blobs`, and both Desktop `composerHeaders` and legacy
`ItemTable[composer.composerHeaders]` indexes. It prefers a role-tagged project
transcript, then falls back to role-tagged JSON in CLI `blobs` or Desktop
`cursorDiskKV`. Database fallback uses SQLite insertion order and reports
`database_order_inferred`; every Cursor result also reports
`completion_boundary_unavailable` rather than inferring completion.

Cursor and OpenCode databases are opened with SQLite read-only mode and
`query_only`; the reader never starts either CLI or runs migrations. Compressed
Codex `.jsonl.zst`, binary Cursor blobs without recoverable role-tagged JSON,
cloud-only sessions, and unknown future schemas must be reported as unsupported
rather than decoded heuristically.

For Codex, `list` includes the readable sessions for the requested cwd and
reports `unsupported_compressed_sessions:N` for compressed files in the store.
Their cwd is unknown. A readable ID or path remains selectable. `show latest`
reports a selection error if a compressed file could be the latest session.

## Selection rules

- Resolve the requested cwd once and require the source's stored cwd/directory to
  match it. Cursor CLI may fall back to its exact native workspace hash only when
  `store.db` omits cwd; a conflicting stored cwd always rejects the candidate.
- `latest` uses the source's update time or native file mtime with a stable path
  tie-break. Cursor uses the session ID when two sessions share a path and time.
- ID and path selection still verify cwd whenever the format exposes it.
- Free text must resolve to exactly one available title, first user request, or
  ID match.
- Select the latest session first, then its latest round. If that round is
  incomplete, return its `partial` or `unknown` result; neither an older session
  nor an older round is a fallback.

The reader is complete when its JSON identifies one session deterministically and
states the selected reply's real integrity boundary.
