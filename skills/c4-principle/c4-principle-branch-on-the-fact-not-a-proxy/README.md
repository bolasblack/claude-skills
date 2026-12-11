# c4-principle-branch-on-the-fact-not-a-proxy

A hidden principle for conditions: branch on the real domain fact, not a proxy that historically correlated with it, because a proxy breaks silently when the assumption behind the correlation changes. Its check asks whether a condition survives a change in cardinality, ordering or timing, and whether a declared payload field is really on the wire. Making the illegal state impossible to construct is left to `type-system-discipline`, and whether a guard belongs at all to `fix-root-causes`.

It is a hidden principle: the model does not see it in its skill list, and loads it through the `c4-principle` router when it bears on the work, alone or with other principles. You can still run it yourself as `/c4-principle-branch-on-the-fact-not-a-proxy` (Codex: `$c4-principle-branch-on-the-fact-not-a-proxy`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.
- `c4-principle-judge-by-what-it-does`: how to establish what the real payload carries. Without it, nothing here covers that ground.
- `c4-principle-type-system-discipline`: making the illegal state impossible to construct. Without it, nothing here covers that ground.
- `c4-principle-fix-root-causes`: whether a guard belongs at all. Without it, nothing here covers that ground.

## Source

Written for this collection, with no upstream. It is covered by the repository's MIT license.
