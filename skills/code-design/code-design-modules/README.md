# code-design-modules

A shared vocabulary for designing deep modules: a lot of behaviour behind a small interface, placed at a clean seam, testable through that interface. It defines module, interface, implementation, depth, seam, adapter, leverage and locality, and the principles that go with them (the deletion test, the interface as the test surface, one adapter means a hypothetical seam).

It is a principle: the model loads it while code is being written or reviewed, whenever a module's interface or a seam is being decided. To sweep a whole codebase for deepening opportunities on purpose, use `code-sweep-modules`, which invokes this skill for its vocabulary.

Two reference files go further:

- [DEEPENING.md](DEEPENING.md): deepen a cluster of shallow modules given its dependencies (in-process, local-substitutable, remote but owned, true external), seam discipline, and replace-don't-layer testing.
- [DESIGN-IT-TWICE.md](DESIGN-IT-TWICE.md): explore radically different interfaces for one module with parallel subagents, then compare them on depth, locality and seam placement.

## Source

Imported from Matt Pocock's [`codebase-design`](https://github.com/mattpocock/skills/tree/3e16bfae7f8810fc16e49adce5e7fe0773c79762/skills/engineering/codebase-design) (`skills/engineering/codebase-design`), first at `c31e169`. The path is unchanged at `3e16bfa`, which this version is checked against. `DEEPENING.md` and `DESIGN-IT-TWICE.md` are unchanged.

Local changes, which make this a modified version of the upstream files:

- `SKILL.md`: the name is `code-design-modules`, and the H1 is "Code Design: Modules". The skill now sits in `skills/code-design/` with the other design principles, and the name keeps its prefix because skills install into one flat folder.
- `SKILL.md`: the description is rewritten so the model loads the skill while it writes or reviews code ("Apply when designing or changing a module's interface, …"). Upstream's "find deepening opportunities" and "when another skill needs the deep-module vocabulary" are dropped: the first is the job of `code-sweep-modules`, and a skill that needs the vocabulary invokes this one by name.
- `agents/openai.yaml`: the display name is "Code Design: Modules". `agents/openai.yaml` is upstream's Codex skill-picker metadata and is otherwise kept as it is.

Each modified file ends with a one-line notice that points here.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
