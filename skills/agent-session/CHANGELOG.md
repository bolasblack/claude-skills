# Changelog

## 2026-11-22

### Publish `agent-session`

- **Changed** — Added Relay, Resume, and Mine to the public skills collection. Relay works with a selected reply, Resume reconstructs one session, and Mine finds recurring work across sessions. The bundled reader covers the local transcript formats listed in [Session Sources](references/sources.md).
- **Why** — Users who work across coding agents need to trace a result back to the selected session and know how much of the original work they can recover. The skill reports the source and completeness, and snapshot mining checks batch coverage before writing a rollup.
