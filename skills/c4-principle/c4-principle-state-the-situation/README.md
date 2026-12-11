# c4-principle-state-the-situation

A hidden principle for contracts: routes, params, events, flags and names declare what is true, and a mechanism that means something else is never reused because it produces a similar result. It gives one check (would a stranger reading only this contract learn the actual situation?) and the signals worth investigating.

It is a hidden principle: the model does not see it in its skill list, and loads it through the `c4-principle` router when it bears on the work, alone or with other principles. You can still run it yourself as `/c4-principle-state-the-situation` (Codex: `$c4-principle-state-the-situation`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.
- `c4-principle-pass-facts-not-decisions`: which facts a caller sends and who decides, which this principle names as its neighbor. Without it, nothing here covers that ground.

## Source

Written for this collection, with no upstream. It is covered by the repository's MIT license.
