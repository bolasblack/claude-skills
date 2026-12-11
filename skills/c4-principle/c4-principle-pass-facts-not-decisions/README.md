# c4-principle-pass-facts-not-decisions

A hidden principle for boundaries between a caller and the code that decides what happens: the caller sends the complete facts it knows and keeps every distinction that can need a different outcome, and the surface that owns the outcome decides. It gives the check (is this caller informing the decider, or overriding it?) and the signals worth investigating, such as a list collapsed to its first item or unknown, empty and error collapsed to `null`.

It is a hidden principle: the model does not see it in its skill list, and loads it through the `c4-principle` router when it bears on the work, alone or with other principles. You can still run it yourself as `/c4-principle-pass-facts-not-decisions` (Codex: `$c4-principle-pass-facts-not-decisions`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.

## Source

Written for this collection, with no upstream. It is covered by the repository's MIT license.
