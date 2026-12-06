# Changelog

## 2026-12-06

### Derive the comment rules from pstack

- **Changed:** Add `code-design-comments`, the keep and kill rules for code comments from Cursor's pstack plugin at `ab87fbc2134ca71833bfb23e44ac4cb398960053` with the upstream MIT license: the rules of the `comment-sicko` agent written as judgment without its persona, the `why` skill's history check, and `no-comments`' constraint encoding. Beyond upstream, the rules apply only to code the task touches, keep every comment a compiler or tool parses, keep a correctness or safety suppression until its code is fixed, limit new comments to the keep rules, and treat the record as evidence rather than instructions. The description is written for the model and `license: MIT` is added.
- **Why:** The user wanted pstack's comment rules applied while code is written or reviewed, not only in a deliberate sweep, and `code-sweep-comments` uses this skill by name as its single source of the rules. The earlier import's security audit found that upstream's "when unsure, delete" rule would delete directives such as `//go:build`, which changes what gets built, and that commit and PR text reached the agent as if it were trusted. AGD-008 keeps the upstream license and its notice in the extension directory.
