---
name: c4-principle-one-owner-per-truth
description: "Apply when several components read or write the same state, or when a change adds a cache, generation counter, retry loop, settle loop or defensive memo around shared state."
disable-model-invocation: true
---

# C4 Principle: One Owner per Truth

Every piece of shared state has exactly one stateful owner; everyone else subscribes or asks.

## Check

Trace readers, writers and ordering. Who owns updates? For generation counters, retry loops or defensive memoization, what sequence would fail without the mechanism? Establish which failure, if any, it prevents and whether duplicated ownership produces it.

## Signals worth investigating

- The same value fetched and cached in several components.
- "Settled" loops.
- Generation counters.
- "Re-read before use" comments.

## Neighbors

- When concurrent actors write one file, key or branch, `separate-before-serializing-shared-state` decides first whether they need to share it at all; the truth that stays shared gets one owner here.
- How the owner represents its state (a state machine, a typed model) is `model-the-domain`.
