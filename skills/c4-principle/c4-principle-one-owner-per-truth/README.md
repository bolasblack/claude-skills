# c4-principle-one-owner-per-truth

A hidden principle for shared state: every piece of it has exactly one stateful owner, and everyone else subscribes or asks. Its check traces readers, writers and ordering, and asks what sequence would fail without a generation counter, retry loop or defensive memo, before blaming the mechanism on duplicated ownership. It names its boundaries with `separate-before-serializing-shared-state` and `model-the-domain`.

It is a hidden principle: the model does not see it in its skill list, and loads it through the `c4-principle` router when it bears on the work, alone or with other principles. You can still run it yourself as `/c4-principle-one-owner-per-truth` (Codex: `$c4-principle-one-owner-per-truth`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.
- `c4-principle-separate-before-serializing-shared-state`: whether concurrent writers need to share one target at all. Without it, nothing here covers that ground.
- `c4-principle-model-the-domain`: how the owner represents its state. Without it, nothing here covers that ground.

## Source

Written for this collection, with no upstream. It is covered by the repository's MIT license.
