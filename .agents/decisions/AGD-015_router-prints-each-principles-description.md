---
title: "The router prints each principle's description under its header"
description: "principle.py prints a loaded principle's frontmatter description on the line under its header, before the body, because many principles keep their trigger and a summary of the rule only there."
tags: global
updates: AGD-013
---

## Context

AGD-013 §4 has `principle.py` print each found principle's body without frontmatter, after a header line. On 2026-12-07 the collection imported 18 of pstack's principles. pstack often puts a principle's trigger and a one-line summary of its rule only in the `description` field: `encode-lessons-in-structure` says when it applies nowhere in its body, and `prove-it-works` says only in its description that it applies after a task and before declaring it done. A principle loaded through the router lost that text, though the router's no-name listing shows it.

## Decision

1. For each found principle, `principle.py` prints the header line, then the principle's frontmatter `description` on the next line, then a blank line and the body without frontmatter. The description is read the same way the listing reads it.
2. A principle with no description gets no description line; the blank line and body follow the header.
3. The rest of AGD-013 §4 stands: no other frontmatter is printed, and the order, duplicates, not-found lines and listing are unchanged.

## Consequences

- A loaded principle carries its trigger and summary, so a principle whose body assumes them reads as its author wrote it.
- Each loaded principle costs one more line of context.
- A principle's description is now part of what the model follows, not only what the listing shows, so a description that promises more than the body (as type-system-discipline's did at upstream HEAD) shows the gap to the model.
