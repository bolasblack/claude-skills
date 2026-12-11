# c4-principle-judge-by-what-it-does

A hidden principle for evidence, after POSIWID (the purpose of a system is what it does): establish what a system does from wire payloads, logs and the running system, never from types, fixtures, comments or intent, and keep that observed behavior apart from the contract a domain or spec says it should meet. Verifying your own change before calling it done is `prove-it-works`.

It is a hidden principle: the model does not see it in its skill list, and loads it through the `c4-principle` router when it bears on the work, alone or with other principles. You can still run it yourself as `/c4-principle-judge-by-what-it-does` (Codex: `$c4-principle-judge-by-what-it-does`).

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.
- `c4-principle-prove-it-works`: verifying your own change before calling it done. Without it, nothing here covers that ground.

## Source

Written for this collection, with no upstream. It is covered by the repository's MIT license.
