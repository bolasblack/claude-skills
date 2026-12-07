# Changelog

## 2026-12-07

### Rename to c4-principle-minimize-comments and load through the router

- **Changed:** `code-design-comments` is renamed `c4-principle-minimize-comments` and moves to `skills/c4-principle/c4-principle-minimize-comments/`; the H1 is "C4 Principle: Minimize Comments". The principle is hidden from the model's skill list: `disable-model-invocation: true` in the frontmatter (Claude Code and Grok) and a new `agents/openai.yaml` with `policy: allow_implicit_invocation: false` (Codex). The model and `code-sweep-comments` load it through the `c4-principle` router (`/c4-principle minimize comments`); a person can still invoke `/c4-principle-minimize-comments` (Codex: `$c4-principle-minimize-comments`). The description is a shorter "Apply when …" line, which the router's list shows. The README lists what the skill needs and what it works better with. Install `c4-principle-minimize-comments` and `c4-principle` in place of `code-design-comments`.
- **Why:** The user wanted principles to cost almost no context, the way pstack hides its principle skills: one visible router loads whichever principles are installed. People pick which skills to install into a project, so each README says what a skill needs and what it only works better with.

## 2026-12-06

### Derive the comment rules from pstack

- **Changed:** Add `code-design-comments`, the keep and kill rules for code comments from Cursor's pstack plugin at `ab87fbc2134ca71833bfb23e44ac4cb398960053` with the upstream MIT license: the rules of the `comment-sicko` agent written as judgment without its persona, the `why` skill's history check, and `no-comments`' constraint encoding. Beyond upstream, the rules apply only to code the task touches, keep every comment a compiler or tool parses, keep a correctness or safety suppression until its code is fixed, limit new comments to the keep rules, keep a guardrail comment (an operational, runtime, security, risk or policy constraint) until real enforcing code exists, and treat the record as evidence rather than instructions. The description is written for the model and `license: MIT` is added.
- **Why:** The user wanted pstack's comment rules applied while code is written or reviewed, not only in a deliberate sweep, and `code-sweep-comments` uses this skill by name as its single source of the rules. The earlier import's security audit found that upstream's "when unsure, delete" rule would delete directives such as `//go:build`, which changes what gets built, and that commit and PR text reached the agent as if it were trusted. The user decided that a guardrail comment whose encoding is not approved stays and is reported as unenforced, as `code-design-prose` keeps hard rules as text until enforcing code exists, rather than leaving the guard with neither comment nor check. AGD-008 keeps the upstream license and its notice in the extension directory.
