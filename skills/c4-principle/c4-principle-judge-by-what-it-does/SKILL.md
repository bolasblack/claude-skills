---
name: c4-principle-judge-by-what-it-does
description: "Apply when establishing what a system does now (to debug it, review a change, or rely on a field or behavior), especially when types, fixtures, comments or intent are the only evidence."
disable-model-invocation: true
---

# C4 Principle: Judge by What It Does

The purpose of a system is what it does (POSIWID). Establish what the current system demonstrably does from wire payloads, logs and the running system. Types, fixtures, comments and intent are not proof of runtime behavior.

Observed behavior is evidence of execution, not automatically the desired contract: an authoritative domain or spec contract may still define what should happen. Keep the two apart: the actual and the required.

Verifying your own change before you call it done is `prove-it-works`; this principle establishes what the system does in the first place.
