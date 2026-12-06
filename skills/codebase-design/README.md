# codebase-design

A shared vocabulary for designing deep modules: a lot of behaviour behind a small interface, placed at a clean seam, testable through that interface. It defines module, interface, implementation, depth, seam, adapter, leverage and locality, and the principles that go with them (the deletion test, the interface as the test surface, one adapter means a hypothetical seam).

Two reference files go further:

- [DEEPENING.md](DEEPENING.md): deepen a cluster of shallow modules given its dependencies (in-process, local-substitutable, remote but owned, true external), seam discipline, and replace-don't-layer testing.
- [DESIGN-IT-TWICE.md](DESIGN-IT-TWICE.md): explore radically different interfaces for one module with parallel subagents, then compare them on depth, locality and seam placement.

Other skills can load it when they need the deep-module vocabulary.

## Source

Imported unchanged from Matt Pocock's [`codebase-design`](https://github.com/mattpocock/skills/tree/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/skills/engineering/codebase-design) (`skills/engineering/codebase-design` at `c31e169`). `agents/openai.yaml` is upstream's Codex skill-picker metadata (display name and short description) and is kept as it is.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
