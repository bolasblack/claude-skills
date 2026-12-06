# Changelog

Changes are recorded by date, newest first. Entries dated 2026-07-29 were moved from `SKILL.md` and are kept as written.

## 2026-12-05

### Point Codex and Grok at the c4 harness adapters

- **Changed:** A line under the title tells an agent in Codex or Grok to read the c4 plugin's adapter for that host, `docs/harness/codex.md` or `docs/harness/grok.md`, once per session before following the skill. The adapter maps the Claude Code names c4 skills use to that host's tools, paths and invocation forms. When the file is missing because the skill was installed on its own, the agent follows the skill as written.
- **Why:** The skill is written in Claude Code names: its examples use `.claude/skills/` paths and `CLAUDE.md`, which Codex reads only as `.agents/skills/` and `AGENTS.md`. Without a map, an agent in Codex or Grok has to guess the equivalent.

## 2026-11-19

### Link the companion skill by repository URL

- **Changed:** The README links the agent-centric companion skill by its repository URL instead of a relative path to a sibling directory.
- **Why:** A relative link that leaves the skill points at nothing when the skill is installed on its own.

### Ship the review-metadata instruction catalog under `assets/`

- **Changed:** The per-category instruction files that `review-metadata` prints moved from `references/review-metadata-instructions/` to `assets/review-metadata-instructions/`. The CLI resolves the catalog there, so `scripts/` and `assets/` must stay siblings. Command output is unchanged.
- **Why:** The catalog is data the CLI reads and prints, not a reference the agent reads. Under `references/` it looked like agent documentation that no instruction linked.
- **Migration:** A copy that installs the skill's directories selectively must include `assets/` next to `scripts/`; edits to the catalog in an installed copy move to the new directory.

## 2026-07-29

- Consolidated enforcement doctrine into `references/schema.md` and CLI semantics into `references/tooling.md`, with pointers replacing the duplicated passages; routed the existing-codebase audit workflow to `references/auditing.md`; added a troubleshooting section to `references/tooling.md`; `render --detail` is accepted in any argument position; hardened the skill-local test suite.
- Initial public release of the rendered guardrail framework skill.
