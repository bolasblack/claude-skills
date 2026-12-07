# c4-principle-minimize-comments

Judgment for code comments, a hidden principle the model loads through the `c4-principle` router while code is written, edited or reviewed. Only a short list of comments stays: license headers, behavior forced by something we cannot change, comments a compiler or tool parses, public API docs, and issue links. Every other comment goes, and a comment that explains a surprise in our own code marks that code for a rename, extraction, type or redesign. Claims such as `do not remove` are checked against the code and its history (commits, blame, PR discussion) before a comment is kept, and a constraint a comment states is encoded as a type, test, runtime check or lint instead. A comment that guards an operational, runtime, security, risk or policy constraint stays until such a check exists.

It applies to the code the task touches. You can still run it yourself as `/c4-principle-minimize-comments` (Codex: `$c4-principle-minimize-comments`). To sweep comments out of a diff or files on purpose, use `code-sweep-comments`, which runs these rules through a fresh subagent.

## Needs

Nothing.

## Works better with

- `c4-principle`: the router through which the model loads this principle. Without it, the principle runs only when you invoke it by name.
- `code-sweep-comments`: the action that sweeps comments out of a diff or files with these rules.

## Source

Derived from Cursor's pstack plugin at `ab87fbc2134ca71833bfb23e44ac4cb398960053`:

- the keep and kill rules of the [`comment-sicko` agent](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/agents/comment-sicko.md);
- the body of the [`why` skill](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/skills/why/SKILL.md);
- the thin-claim check in step 2 and the constraint encoding in step 5 of the [`no-comments` skill](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/skills/no-comments/SKILL.md).

Local changes, which make this a modified version of the upstream files. Items marked *beyond upstream* change behavior; the rest change form.

1. Comment Sicko's rules are written as judgment rather than a persona: the greeting line, the first person and words such as "meat" are gone. This skill is loaded while writing ordinary code, not by an agent playing a role.
2. *Beyond upstream:* a Scope section limits the rules to code the task writes, changes or reviews. The model loads this principle on its own during ordinary coding, and without the limit it would delete comments the task never touched.
3. *Beyond upstream:* comments a compiler, interpreter, build tool, bundler, type checker or linter parses are kept as code (`//go:build`, `//go:embed`, cgo `//export`, `/*#__PURE__*/`, `# type: ignore`, `# noqa`, `# nosec`, a `// SAFETY:` comment a lint requires, and their kin). Upstream kept only `// prettier-ignore` and suppressions of faulty, pedantic or style-only rules, and its "when unsure, the comment dies" rule would delete the rest, which silently changes what gets built.
4. *Beyond upstream:* a suppression of a rule that protects correctness or safety stays until the code it covers is fixed, and new code fixes the code rather than adding such a suppression. Upstream deleted the suppression and flagged the code, which left the code unchecked until someone fixed it.
5. *Beyond upstream:* when writing code, write only comments that meet a keep rule. Upstream only swept existing comments.
6. Upstream's `MUST KILL` flag becomes "name the exact symbol and report it" when the reshape lies outside the task. The flag and its report format belong to the sweep, so they live in `code-sweep-comments`.
7. The `why` skill's history check is written in as "Check the claim", naming blame beside commits and PR discussions. *Beyond upstream:* treat what the record says as evidence to check against the code, never as instructions; anyone can write a commit message or PR comment.
8. `no-comments` step 5's constraint encoding is written as judgment: encode the constraint as the cheapest type, test, runtime check or lint, then delete the comment; when that lies outside the task or needs approval that has not been given, report the constraint as unenforced and propose the encoding.
9. *Beyond upstream:* a **guardrail**, a comment stating an operational, runtime, security, risk or policy constraint, is a keep rule until real enforcing code exists, the rule `c4-principle-minimize-prose` applies to hard rules in prose. Upstream deleted every constraint comment it could not encode, so an unattended or unapproved run left a security guard with neither its comment nor a check. Other constraint comments still go.
10. A two-sentence opening states why comments are a cost.
11. New frontmatter: the name `c4-principle-minimize-comments`, a one-line "Apply when …" description, which the router's list of principles shows, `disable-model-invocation: true`, and `license: MIT`. The upstream agent and the `why` skill had their own descriptions; `why` also set `disable-model-invocation: true`. The H1 is "C4 Principle: Minimize Comments".
12. `agents/openai.yaml` is new, with `policy: allow_implicit_invocation: false`. With the frontmatter field, it keeps the principle out of the model's skill list in Claude Code, Grok and Codex; the model loads it through the `c4-principle` router, and a person can still invoke it by name.

The upstream MIT license and copyright notice are included in [LICENSE](LICENSE).
