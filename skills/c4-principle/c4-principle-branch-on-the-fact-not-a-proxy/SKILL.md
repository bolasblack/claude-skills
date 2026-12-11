---
name: c4-principle-branch-on-the-fact-not-a-proxy
description: "Apply when writing or reviewing a condition, guard or branch that decides behavior from domain state, especially one that tests a side effect, a count or a payload field instead of the fact itself."
disable-model-invocation: true
---

# C4 Principle: Branch on the Fact, Not a Proxy

Branch on the real domain fact, not a proxy that historically correlated with it. Proxies break silently when the assumption behind the correlation changes.

## Check

Would this condition still be correct if a cardinality, ordering or timing assumption changed? When it depends on a declared payload field, check the real payload, keeping what the system does apart from what it should do (`judge-by-what-it-does`).

## Signals worth investigating

- "A shipment exists" standing in for "the order was paid".
- Checking a side effect instead of the state that causes it.
- Conditions that only work because "there can only be one".
- A typed, fixtured, documented field absent from the real payload.

## Neighbors

- Making the illegal state impossible to construct, so no condition is needed, is `type-system-discipline`.
- Whether a guard belongs at all, or hides a fault upstream, is `fix-root-causes`.
