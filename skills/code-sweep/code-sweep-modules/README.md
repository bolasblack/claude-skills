# code-sweep-modules

Sweep a codebase for deepening opportunities (shallow modules that would be easier to change and test as deep ones), present them as a visual HTML report written to the OS temp directory, then grill through the candidate you pick. It weights recently changed code first, uses the project's `GLOSSARY.md` for the domain, and respects the project's AGDs in `.agents/decisions/`. During the grilling it adds settled terms to `GLOSSARY.md` and offers an AGD when you reject a candidate for a reason a later sweep would need.

It is an action: run it on purpose, alone or through the `code-sweep` umbrella.

## Needs

- `c4-principle`, the router through which it loads every principle.
- `c4-principle-design-deep-modules`, the principle that supplies the architecture vocabulary.

Without the router or the principle the sweep stops and says which one to install.

## Works better with

- `grill-me`, for the interview about the candidate you pick.
- `agent-centric`, which records an AGD when you accept the offer to record one.

Without one, the sweep goes on and notes in its reply what was skipped.

## Source

Imported from Matt Pocock's [`improve-codebase-architecture`](https://github.com/mattpocock/skills/tree/3e16bfae7f8810fc16e49adce5e7fe0773c79762/skills/engineering/improve-codebase-architecture) (`skills/engineering/improve-codebase-architecture` at `3e16bfa`; the path is the same at `c31e169`, where `codebase-design` was imported).

Local changes, which make this a modified version of the upstream files:

- `SKILL.md`: the name is `code-sweep-modules` and the H1 is "Code Sweep: Modules". The skill sits in `skills/code-sweep/` with the other sweeps, and the name keeps its prefix because skills install into one flat folder.
- `SKILL.md`: `disable-model-invocation: true` is removed, and the description gains a trigger clause ("Use for /code-sweep-modules, or when asked to sweep or review a codebase's architecture for deepening opportunities"). The `code-sweep` umbrella invokes this skill through Claude Code's `Skill` tool, which refuses a skill that sets the field, and once it is gone the model reads the description to decide when to load the skill.
- `SKILL.md`: the collection's harness pointer line is added under the H1, because the skill names Claude Code's `Skill` tool.
- `SKILL.md`: the vocabulary comes from `c4-principle-design-deep-modules` (upstream `codebase-design`, renamed here), loaded through the `c4-principle` router: the Skill tool on `c4-principle` with `design-deep-modules` as its argument. The bullet that loads it no longer lists the terms and principles or the words to avoid, since the invoked skill states them; it keeps "use its terms exactly". The design-it-twice step loads it again only if it has left the context. The sweep stops, naming what to install, when the router or that principle is missing; `grill-me` and `agent-centric` are optional, and the reply notes what was skipped.
- `SKILL.md`: the grilling loop invokes this collection's `grill-me` instead of upstream's `grilling` and `domain-modeling`; the skill depends on neither. Two sentences cover what the loop needs: the glossary and decision-record edits are part of the user's request, so they happen during the interview (`grill-me` otherwise holds back changes until the user confirms), and a glossary entry is a bolded term with a one- or two-sentence definition, `_Avoid_:` synonyms and no implementation detail.
- `SKILL.md`: decision records are the project's AGDs in `.agents/decisions/` instead of ADRs in `docs/adr/`, because the user records decisions with `agent-centric`. The sweep reads the AGDs about the area it explores, the report's conflict callout names an AGD, and a load-bearing rejection is offered as an AGD recorded through `agent-centric`. When `agent-centric` reports the project is not set up, the reason stays in the reply and the sweep asks whether to set it up; it writes no ADR.
- `HTML-REPORT.md`: its three references to the `/codebase-design` skill name the `design-deep-modules` principle, and the card's "ADR callout" is an "AGD callout". The Mermaid initialization drops `securityLevel: "loose"`, as upstream later did in [`7abba51`](https://github.com/mattpocock/skills/commit/7abba51febbd2ba636a1b9198192ab673f650af2), so diagrams render with Mermaid's default, strict. Nothing else changes, including the Tailwind and Mermaid CDN scripts.
- `agents/openai.yaml`: the display name is "Code Sweep: Modules", and the `allow_implicit_invocation: false` policy is removed, so the skill is reachable the same way on Codex as on Claude Code.

Each modified file ends with a one-line notice that points here.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
