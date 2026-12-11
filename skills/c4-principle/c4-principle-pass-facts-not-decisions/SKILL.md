---
name: c4-principle-pass-facts-not-decisions
description: "Apply when a caller passes data to the code that decides what happens (a function call, event, request or route): send the complete facts, and leave the decision with its owner."
disable-model-invocation: true
---

# C4 Principle: Pass Facts, Not Decisions

A caller sends the complete facts it knows ("the member has two overdue books") and preserves every demonstrated distinction that can require a different outcome; the surface that owns the outcome decides what to do. Collapsing facts makes valid situations indistinguishable; dictating the outcome makes stale knowledge uncorrectable.

## Check

Is this caller informing the decider, or overriding it? Could two valid situations requiring different decisions become the same value at this boundary?

## Signals worth investigating

- A list collapsed to its first item.
- Unknown, empty and error collapsed to `null`.
- The caller picks the destination's branch.
- The same decision duplicated at every call site.
