# Relay Branch

A relay is one hop: one frozen reply, one or more requested lenses, and one answer
from the current agent.

## Freeze the reply

Use, in order, the reply the user pasted or attached, a visible reply the user
identified precisely, or the reader's selected reply. For wrapped output such as
`CODEX SAYS`, keep the model answer and exclude wrapper commentary, IDs, and token
counts. Preserve any failure, truncation, fallback, or reader warning.

The reply is frozen when its exact text and provenance cannot be confused with
adjacent user requests, tool output, or current-agent commentary.

## Apply the requested lens

If no lens was requested, ask: "Translate, explain, audit, or take a fresh angle?"

### Translate

Translate every substantive prose segment into the requested language, defaulting
to the user's current language. Preserve structure, code, commands, paths,
identifiers, diagnostic text, severity, and uncertainty. Return only the
translation after provenance unless the user requests the original too.

Translation is complete when every prose segment appears once in faithful form
and every code-like segment is preserved.

### Explain

Lead with the bottom line. For every material claim or recommendation, state its
plain-language meaning, basis, assumptions, evidence boundary, practical
implication, and uncertainty. Inspect independently selected repository evidence
when needed.

Explanation is complete when every material claim and recommendation has all six
parts.

### Audit

Extract every material factual and causal claim. Mark each `SUPPORTED`,
`CONTRADICTED`, or `UNVERIFIED` against independently selected primary evidence;
when primary evidence is unavailable, assess internal coherence and state the
proof boundary. Transcript completion claims are testimony, not acceptance.

When the user asks whether work is actually complete, give only the original
requirement and current workspace to a fresh validator that has not seen the
source reply. If that information boundary cannot be created, leave completion
`UNVERIFIED`.

Audit is complete when every material claim has a status and evidence basis.

### Fresh angle

Name the requested lens, or choose the strongest orthogonal lens supported by the
original question and primary evidence. Form a view before comparing it with the
source. If either input is unavailable, label the pass `PAYLOAD-ONLY`. Mark each
material conclusion `AGREE`, `CHALLENGE`, `OUTSIDE LENS`, or `UNVERIFIED`, then
give the alternative reading and bottom line.

The fresh-angle pass is complete when every material conclusion has a status and
basis.

For another explicit read-only transformation, keep the frozen reply and requested
deliverable as its entire scope. It is complete when every requested input is
accounted for and each omission or uncertainty is stated. Multiple lenses remain
separate and follow the user's order.
