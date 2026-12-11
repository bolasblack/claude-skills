---
name: c4-principle-state-the-situation
description: "Apply when naming or choosing a route, param, event, flag or field, or when reusing an existing mechanism because it produces a similar result."
disable-model-invocation: true
---

# C4 Principle: State the Situation

Routes, params, events, flags and names declare what is true. Never reuse a mechanism that means something else because it produces a similar result. A link that opens a shared document read-only and passes `preview=true`, because the preview screen also hides the toolbar, has borrowed a mechanism; `access=read-only` states the situation.

## Check

If a stranger read only this contract (the URL, the event name, the param), would they learn the actual situation?

## Signals worth investigating

- A param documented for purpose A passed for purpose B.
- A flag named after a screen instead of a fact.
- "It happens to work because X also does Y."

Which facts a caller sends, and who decides what happens with them, is the `pass-facts-not-decisions` principle.
