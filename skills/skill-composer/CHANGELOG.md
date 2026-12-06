# Changelog

This file records Skill Composer changes so the history travels with standalone distributions that do not include the source repository's Git history. Entries since 3.2.1 are dated; the numbered sections below are earlier releases, kept as written.

## 2026-12-06

### License the package under MIT

- **Changed:** `LICENSE.md` now holds the MIT License text, copyright c4605, in place of the `Personal use` notice. The package test checks that the bundled license file is the MIT License.
- **Why:** The repository relicensed the work written in it from personal use to MIT (AGD-009), and this package carries a copy of the repository license.

## 2026-12-05

### Point Codex and Grok at the c4 harness adapters

- **Changed:** A line under the title tells an agent in Codex or Grok to read the c4 plugin's adapter for that host, `docs/harness/codex.md` or `docs/harness/grok.md`, once per session before following the skill. The adapter maps the Claude Code names c4 skills use to that host's tools, paths and invocation forms. When the file is missing because the skill was installed on its own, the agent follows the skill as written.
- **Why:** The skill is written in Claude Code names: it tells the agent to invoke other skills through the host's skill mechanism, naming Claude Code's `Skill` tool, and neither host has a skill tool: there the agent reads the skill's `SKILL.md`. Without a map, an agent in Codex or Grok has to guess the equivalent.

## 2026-11-19

### Drop the prohibitions on scanning user-level skills and hunting for validators

- **Changed:** The Portability section of `SKILL.md` no longer says "Never scan home or user-level skill directories for examples, validators, or target evidence" or "Do not enumerate `PATH`, installation directories, or language package registries to hunt for validators". It keeps one requirement: take examples, validators, and target evidence from the workspace, a validator command the package or primary documentation names, and primary target documentation, and record a missing validator as `unknown`. The eval runner's sandbox, which denies ambient skill roots, and its candidate boundary prompt are unchanged.
- **Why:** An agent added the two prohibitions on 2026-08-18 after a live eval in which the candidate under test read the grading manifest from the user's installed copy of Skill Composer and enumerated `PATH` to hunt for validators. The eval runner's sandbox and candidate boundary prompt now prevent that, so the prohibitions had turned an eval incident into a standing rule for all authoring work. The author had never stated a reason for them and decided to remove them.

### Rewrite SPEC.md as six pillars from which the rules derive

- **Changed:** Skill Composer's `SPEC.md` now holds six pillars, each a short invariant with one **Why:**: it depends on nothing the package cannot guarantee; mechanical work is a script; the agent's context is used efficiently; the agent acts on the complete original text; maintenance knowledge travels with the package; and nothing is invented. An entry may name the rules that apply it today, marked as such. The old sections are gone. Their rules already live in `SKILL.md` and the references, except four that move: one copy of the package check, a false positive is a bug, and stable prefixes and exit codes go to the Script Requirements in `references/package-layout.md`; the bundled writing rules staying a short core goes to `references/writing.md`. `references/changelog.md` adds that one platform's version identifier may not travel with a skill. `references/spec.md` now says a `SPEC.md` is not a summary assembled from the skill's rules: the pillars come first and the more specific rules derive from them, and a candidate that several existing rules apply is a good one.
- **Why:** The user stated that, strictly, the spec is not assembled from other principles: many principles derive from it, and it produces more specific, practicable ones. On efficiency the user corrected a proposed wording: the pillar is to use the agent's context efficiently, and it shows in three of the other pillars. One piece of history lived only in the old `SPEC.md`: an agent fixing a package-check finding misread `SPEC.md` from a partial read, which is part of why findings point to the guide.

### Default every skill's scripts to the standard library

- **Changed:** The Script Requirements in `references/package-layout.md` now say a script uses only its runtime's standard library; a dependency, or a runtime the environment does not already provide, such as bun, is added only when the skill's author explicitly allows it. The language still follows the environment. This replaces "add a dependency only when it removes more than it costs" and `SPEC.md`'s "Portability is not defined by one language or zero dependencies". Skill Composer's own scripts stay standard library only.
- **Why:** The user finds standard library only right for Skill Composer's own scripts, and holds that other skills' scripts should follow it by default, unless the author explicitly says a script may depend on something, such as bun.

### Point package-check findings to the guide instead of printing a reason

- **Changed:** `scripts/check-skill.py` no longer prints a `WHY <check>: <reason>` line. Each block holds only its `FAIL` and `INFO` lines, and the one `FIX:` line names `references/package-check.md`, where the section named after each check states its requirement, why it exists, and how to choose the fix. The guide now has a section for all nine checks. The Script Requirements in `references/package-layout.md` ask the same of any checking script a skill bundles: state the run's facts and point to the file that holds the requirement and its explanation, with no reason of its own.
- **Why:** The user stated that a failing script should point to the rule instead of giving a simplified reason: an agent given a shortened reason acts on it, takes a shortcut, and gets the fix wrong. One pointer per run is enough, because the guide's sections are named after the checks; a pointer per check would repeat the path the `FIX:` line already gives.
- **Migration:** A caller that read `WHY` lines finds the reason in the section of `references/package-check.md` named after the check.

### Define SPEC.md as a skill's core pillars and give a method for choosing them

- **Changed:** `SPEC.md` guidance moves from `references/package-layout.md` into a new `references/spec.md`, which Step 2 and review Step 1 read in full and review Step 3 applies. A `SPEC.md` holds the skill's core pillars, the principles for which its author wants the skill at all, and an entry changes only when the author decides. The file gives a method: collect candidates mainly from how the author shaped the skill, where corrections repeated in the same direction are a good test; keep only properties the author would insist on in a rewrite; and let the author keep or cut each one. An entry's Why comes from the author or a cited source; when none is known, the entry has none yet. An invented example shows the shape, and a list names what is not `SPEC.md` material. "Stays short" becomes "holds the core of the core, so its entries are few", with no size limit.
- **Why:** Asked to give another skill's rules their reasons, an agent following the old guidance wrote a 26 KB `SPEC.md`: a provenance ledger for about 70 rules, with source labels and transcript line numbers. The old guidance said when a `SPEC.md` may exist, not how to choose its content. Of ten invariants the agent then proposed, the user kept six, so the author picks. The user said fitting on one screen is not a requirement: a `SPEC.md` is the core of the core, so it is naturally small, and a principle corrected many times is a good test of what belongs.

### Admit a SPEC.md by the complexity of the skill's role

- **Changed:** The admission test now asks whether the skill's role is complex: it plays several parts, serves several kinds of situation, or carries many rules and branches, so its rules no longer show its pillars. That is the author's judgment, not a count of files or bytes, and size or importance does not make a role complex. A principle that shapes ordinary runs can now be an entry; its rules stay in `SKILL.md`. The README says the same.
- **Why:** The user decided that many, perhaps most, skills need no `SPEC.md`, because a simple skill's `SKILL.md` already records nothing but its pillars. The earlier test excluded principles that shape every run, although Skill Composer's own pillars, such as using the agent's context efficiently, are such principles.

### Write a rule's reason down when it tells the reader something

- **Changed:** `SKILL.md` now sets three requirements for every skill. A rule's or principle's reason is written down when it tells the reader something, not when it is plainly obvious or simply the author's choice. A reason stays beside its rule only when a named case shows that an agent following the rule without it would act wrongly, written as the clause that settles that case. Every other reason goes in a reference behind a why link, never into `SPEC.md`. The new `references/rule-reasons.md`, read before writing, moving, or removing a reason, holds the rest: what a reason is, asking the author instead of guessing, what a why link is, and how reasons relate to `SPEC.md`. This replaces "with at most its core reason; put detailed explanation in a reference or `SPEC.md` behind a link". `SKILL.md` also names the third kind of reference, explanation reached only by why links, which needs no read condition.
- **Why:** With `SPEC.md` named as a home for reasons, an agent asked to give rules their reasons put them all there. The user asked for a test judged by behavior rather than length, and separated the two jobs: `SPEC.md` holds core pillars, and a why explains a rule. Requiring a named case keeps a reason from staying beside its rule just in case.

### Keep the Bounded Entry Point's explanation in one reference

- **Changed:** The evidence behind the Bounded Entry Point moves from `SPEC.md` into a new `references/bounded-entry-point.md`: why the cap is 15,000 bytes, the compaction facts behind standing rules and invocation by name, the scheduled-run evidence behind whole-file pointers, and the reasons for scripted checks and for where reasons go. `SPEC.md`'s Efficient Use of the Agent's Context pillar links it, and the cap and cross-skill rules in `SKILL.md` and the entry-point-size section of `references/package-check.md` link the same file.
- **Why:** `SPEC.md`, `SKILL.md`, and the package-check guide all needed this explanation, so it lives once in a file all three link.

### Give rules with a named case the clause that settles it

- **Changed:** Six rules gain a short reason. Harness research is required because harnesses change often, so a harness fact written into a skill goes stale quickly. Skill Composer's own eval files and runner are not validators for the target, and in the no-suite branch `eval-skill.py` validates eval suites only, not packages. Standing rules stay in `SKILL.md` because a host may not restore a reference after compaction. A checking script skips wording checks because they reward the phrase, not the behavior. A review finding keeps its fix and criterion because without them it is neither actionable nor closable.
- **Why:** Each settles a known case: a no-suite update run treated `eval-skill.py check` as a package validator and loaded the Evaluation Reference to learn its CLI; an agent trimming to the cap could move a standing rule into a reference, which Claude Code may not restore after compaction, since it re-reads at most five recent files and returns a large one as a path only; a package check for the phrase "in full" was rejected because it rewarded the phrase; and a read-only review dropped the fix and criterion when asked for "only findings and evidence". For harness research the user gave the reason: harnesses keep changing, so what is written in a skill goes stale easily. The user chose to add reasons only where such a case exists, and gave none to a rule whose reason is plainly obvious.

### Write script output for an agent, and point to the package check as the example

- **Changed:** The Script Requirements in `references/package-layout.md` now say a script's output is written for an agent to read and act on: one fact per line behind a stable prefix, the facts the next decision needs (such as a target file's size), a final result line, and exit codes that separate pass, findings, and a usage error. They name Skill Composer's own `scripts/check-skill.py` as the worked example, to run or read, not to copy.
- **Why:** The user asked whether this was written down: mechanical work becomes a script, a script is designed for an agent to read, and it gives no simplified failure reason but lets the agent read the skill's rule file itself. The user added that Skill Composer's own script is the reference. The first and third parts were already written; the second and the example were not.

### Lead Environment-Native Automation with scripts over prose

- **Changed:** `SKILL.md` and review Step 3 now lead with the requirement: what can be done mechanically is a script, not prose telling the agent to do it, and prose states only what needs judgment. The "repeated" and "when that reduces agent reinterpretation" qualifiers are gone. A single existing command already counts as a script, so the instructions name it and do not wrap it in a script file.
- **Why:** The user insists on this requirement, and the earlier text put it after the language and dependency point and qualified it. The single-command boundary keeps the rule from asking for a script file that only wraps one command.

### Record each changelog entry as the net change

- **Changed:** In date mode, `references/changelog.md` now says an entry records the net change relative to the last committed or published state, and a draft that never left the working tree is not recorded.
- **Why:** This day's first entries recorded drafts that were never committed, such as an output line that was renamed and later removed. The user asked for this to become a rule for writing changelogs.

## 2026-11-18

### Publish a release only on the user's explicit request, and keep version metadata in date mode

- **Changed:** Release Step 5 publishes only when the user explicitly asked for or authorized publication; otherwise it stops at the validated artifact and reports it ready. Its two completion criteria are merged into one that carries this condition. Release Step 4 and the changelog modes table now say that date mode adds no version bookkeeping and leaves any target-owned version metadata, such as a plugin manifest version, as it is.
- **Why:** Publication is an external effect, and Skill Composer's authorization rule for external effects covered only evaluation runs, so a user who asked only to prepare a release could have it published. The changelog rules let a skill that ships under a plugin version use date mode, while the release step said a date-mode skill has no version metadata, which could lead an agent to drop the manifest version.

### Harden the eval runner's inputs and early stop

- **Changed:** `scripts/eval-skill.py` accepts a YAML comment after the `name` value, rejects a fixture path in `files` that is absolute or contains `..`, and rejects a `--timeout` or report timeout that is not a finite number with a contract error. A trigger run stopped early on an attributable activation is judged on the output that triggered the stop, not on what the target wrote while being terminated.
- **Why:** `name: demo # public name` is valid YAML but stopped every command. A path such as `../../evals/fixtures/input.txt` resolved inside the fixtures for validation, but the runner staged it at the same spelling under the workspace's `inputs/`, outside the workspace, and left the copy behind. `--timeout nan` passed the positivity check and then crashed with a traceback. A target that wrote a partial event while being stopped turned a passing activation into `unknown`.
- **Migration:** Spell each `files` entry as a relative path below `evals/fixtures`, without `..`.

### State why each package check exists and where its fixes are explained

- **Changed:** `scripts/check-skill.py` prints one block per check that fired, separated by blank lines: its `FAIL` findings, any `INFO` facts, and one `WHY` line with the rule's reason. A whole-file-pointers finding states the target file's size, and an entry-point-size finding lists the three largest sections of `SKILL.md`. After the blocks, one `FIX` line points to the new `references/package-check.md`, which says how to choose the fix for each check; Step 7 reads it in full when the check reports a finding, and `references/package-layout.md` defers to it for the split-or-link choice. Findings no longer carry fix text, and `references/package-layout.md` asks the same of any checking script an authored skill ships: decide only what it can decide exactly, print the facts the author needs, give one reason per finding kind, and point to the fix instead of listing fixes. The run ends with `RESULT <skill>: <n> findings`, so `FAIL` lines count findings only. `SKILL.md` gives the anchor reason in half a sentence. Passing runs and exit codes are unchanged.
- **Why:** An agent fixing a whole-file-pointers finding had to guess why the rule exists, and the user wants each finding to state its reason so no agent treats a rule as arbitrary. Another agent given inline fix options took the first one mechanically and turned two pointers to 1 KB prerequisite sections into 16 to 19 KB reads, where moving the shared prerequisite into `SKILL.md` was the right fix. The user wants the author to choose with criteria from one guide.

### Bundle core writing rules and make sibling skills either/or

- **Changed:** Skill Composer ships `references/writing.md`, a short set of core rules for writing instructions. Step 5 invokes `writing-for-agents` whenever it is available, not only on request, and otherwise reads `references/writing.md` in full; it never loads both. Script changes follow the same shape: `references/package-layout.md` is still read in full, and the `tdd` skill, when available, replaces its red-green loop.
- **Why:** The user decided that a third-party skill must not carry Skill Composer's writing quality. Most installations lack `writing-for-agents`, an interim fallback was half a sentence, and third-party skill content is outside Skill Composer's control. Either/or keeps context from being spent twice.

### Trim SKILL.md to requirements and extend the package check

- **Changed:** `SKILL.md` drops about 3,400 bytes. It now states each rule once: the Progressive Disclosure, Composability, and Workflow Patterns sections and the tool pre-approval step are gone, so the changelog step is Step 6 and validation is Step 7. Tool pre-approval is checked in Step 3, the workflow-patterns pointer sits in Step 5, the side-effect authorization rule sits in Planning only, and the red-green loop and runtime and dependency choices for scripts live in `references/package-layout.md`. Every skill Skill Composer maintains gets a new rule: script what a script can check, state the rest once as a terse requirement with at most its core reason, and put detailed explanation in a reference or `SPEC.md` behind a link. `scripts/check-skill.py` gains two checks and widens one: every Markdown file under `references/` must be linked from `SKILL.md` directly or through a linked file, a root `SPEC.md` must be linked from `SKILL.md`, and an `http(s)` link ending in `/SKILL.md` counts as a cross-skill link. Some sentences were cut on purpose with no replacement: "This precedence never overrides the host's safety, permission, or instruction hierarchy" (a model does not read a skill as outranking its host); "Skills coexist with others and never assume they are alone" (review, release, and evaluation still check coexistence); the `[What it does] + [When to use it] + [Key capabilities]` line and "not a third information architecture strategy" (`references/authoring-examples.md`, which Step 4 links, and Step 4's invocation rule cover the choice); and "add no human-facing file that repeats runtime instructions" (covered by the admission rule in `references/package-layout.md` and "state the rest once"). For reachability, an inline code span naming an existing file counts as a link, and a Markdown link to a directory reaches every file below it; cross-skill links are flagged only in files the agent reads, so a README's link to an upstream source passes.
- **Why:** The user found `SKILL.md` wordy and stated the rule above. Mechanical rules restated in prose cost context on every invocation and were still not followed: on its first runs the package check found about ten real violations across two repositories that the prose rules had not prevented. The same runs also flagged references named in code spans and upstream links in READMEs that agents never read; the reachability and scope rules above remove those false positives.

### Run a bundled package check

- **Changed:** Skill Composer now ships `scripts/check-skill.py`, a standard-library check that the validation step runs on every skill it creates or updates and the review and release workflows run too. It reports the entry-point byte cap, frontmatter `name` and `description` that are not valid YAML strings, broken or escaping local links (inline links and link reference definitions) and anchors, section anchors into reference files, links to another skill's `SKILL.md`, and nested `SKILL.md` files. Skill Composer's own package tests now call it in place of their copies of those rules, and two of Skill Composer's own pointers that targeted a section now link the whole file.
- **Why:** The user wanted the rules Skill Composer sets to be checked mechanically on every skill it maintains, from one copy inside Skill Composer instead of tests copied into each skill. A review of a copy of the check found that it rejected valid YAML such as `name: demo # public name` and accepted `description: false`, and that a reference-style link to a missing file passed unchecked.

### Require cross-skill pointers to invoke, not read

- **Changed:** A pointer to another skill must tell the agent to invoke it by name through the host's skill mechanism (in Claude Code, the Skill tool). `SKILL.md` states in bold that reading the other skill's `SKILL.md` with a file tool is not invocation, and the review checklist flags any cross-skill pointer that relies on a file read.
- **Why:** The earlier rule said "invoke it by name" without saying that a file read does not count. A read can stop partway, as in the scheduled runs that read only one section and skipped a check above it. Claude Code also records only Skill tool and slash-command invocations for re-attachment after compaction, so a skill that was only read is lost in a long session. The user asked for this rule to be stated and emphasized.

## 2026-11-17

### Cap every SKILL.md at 15,000 bytes and split references by concern

- **Changed:** Every `SKILL.md`, Skill Composer's own included, must be at most 15,000 UTF-8 bytes with frontmatter, measured with `wc -c` and recorded as a validation-ledger gate. The new Bounded Entry Point rules also keep standing rules (rules that apply across a whole run) in `SKILL.md` with must-follow gates first, point only at whole reference files that are read in full, and point to another skill by asking the agent to invoke it by name. To follow these rules, Skill Composer replaced `REFERENCE.md` with one file per concern under `references/` (`frontmatter.md`, `package-layout.md`, `portability.md`, `distribution.md`, `workflow-patterns.md`, `authoring-examples.md`, `changelog.md`, `troubleshooting.md`), moved its Review and Package or release workflows to `references/review.md` and `references/release.md` with the review checklist beside them, moved Resources and Community to `README.md`, and trimmed the authoring examples to one of each kind. `SPEC.md` replaces the earlier rule that size was not a universal limit. The changelog now records changes by date, and `VERSION` is removed.
- **Why:** The user replaced the size rule on 2026-11-17. The Agent Skills specification recommends instructions under 5,000 tokens. After compaction, Claude Code re-attaches only the first 5,000 tokens of each invoked skill, within a 25,000-token total, and re-reads only a few recent files, so text past the cap and rules kept only in a reference can vanish in a long session. In scheduled runs, agents followed a link to one section of a `SKILL.md`, read only that range, and missed an instruction written above it; the user chose whole files so that "read in full" has an unambiguous boundary. The byte bound needs no tokenizer and keeps English prose under 5,000 tokens. The user switched this changelog to date mode on the same day.

## 2026-11-02

### Default changelogs to dates

- **Changed:** Changelogs have two modes. Date mode, the default, records each change under its date with no version or release bookkeeping. Version mode keeps `Unreleased`, the published baseline, and numbered releases. An existing changelog keeps its mode, an explicit request switches it, and a skill that ships under a version asks before choosing version mode. The release workflow applies its version steps only in version mode.
- **Why:** The user finds version numbers unnecessary in their way of working and expects the same for many others, while skills that ship versions still need the existing release history.

## 2026-09-07

### Keep eval fixtures outside skill discovery

- **Changed:** Skill fixture entry points use `SKILL.md.fixture`. The evaluator resolves declared `SKILL.md` inputs from these templates and materializes package-local competitors in temporary copies before validating their identity. Source templates and the frozen package snapshot stay unchanged.
- **Why:** Recursive skill discovery exposed nested eval samples as selectable skills, producing duplicate entries in the user's Codex menu. Template filenames distinguish test data from installable skill entry points while preserving the files that evaluation targets receive.

## 2026-08-28

### Keep release history on the published baseline

- **Changed:** Changelog authoring now establishes the last artifact actually published to its audience and records `Unreleased` as the net delta from that artifact. Pre-release revisions fold into the candidate's resulting contract, and a first release describes its resulting capability instead of transitions from unpublished drafts. The existing cross-harness release eval now locks this baseline behavior.
- **Why:** An unreleased skill draft briefly required a local tool before the first release finalized that tool as optional. Recording the draft-to-final correction as release history would tell users that a published requirement changed even though no artifact they received ever imposed it.

## 2026-08-26

### Make focused eval debugging runner-owned

- **Changed:** Added explicit `list`, `run-one`, and fail-fast `run-all` scopes to the shared evaluator, with `--keep-going` as an opt-in diagnostic mode. Every command now evaluates one content-hashed package snapshot whose identity covers paths, content, and executable bits but not other permission bits; trigger probes stop as soon as Claude or Grok supplies an attributable positive activation and judge non-activation only on a completed turn; and ownerless deictic negative queries fail contract validation. Focused and full runs automatically emit a mode-`0600` sanitized phase report; `inspect` summarizes it, while `rerun` reproduces the recorded built-in configuration only when the source and explicit additional-skill hashes still match. Black-box coverage locks single-case execution, fail-fast behavior, snapshot stability under a concurrent source edit, report redaction and validation, drift refusal, permission-bit tolerance, positive early termination, and a candidate that explores before invoking the skill on a later turn.
- **Why:** Writing “run one case,” “freeze the tree,” or “inspect before increasing the timeout” in agent instructions left the most useful debugging behavior dependent on the evaluator remembering and following prose. Earlier live tuning spent long calls completing work after trigger activation, mixed protocol symptoms with skill failures, and exposed how an ownerless “this skill” negative measures an empty exam room rather than the description boundary. A first assistant event is not a verdict either: a model that reads or searches before invoking the skill on a later turn would fail every positive probe and pass every negative one, so the absence of the call counts only once the turn has ended. Permission bits follow the checkout umask rather than the package, so hashing them made identical content refuse to rerun. Moving deterministic scope, identity, observability, and stop behavior behind the public CLI makes the shortest diagnostic path the default and leaves the document responsible only for case-design judgment that code cannot establish.
- **Migration:** Existing negative trigger cases that use `this`, `that`, or `the` before `skill`, `project`, `script`, or `package` must add a referenced fixture or competing skill, or replace the deictic phrase with an explicit owner. Existing `run` invocations remain supported; adopt `run-one` and `run-all` when the caller should make focused versus complete scope explicit.

### Keep target claims inside their evidence boundary

- **Changed:** Applied the validation ledger to package frontmatter, body text, changelog, and final reporting: a named target may be called verified, supported, or tested only when its matching target-behavior row passes. Static schema checks, manual walkthroughs, portable-by-construction design, and evidence from another target require narrower wording and leave unrun targets unknown.
- **Why:** A Claude Sonnet 5 high creation eval correctly marked Codex and Claude Code invocation as unknown in its final ledger, but the generated skill simultaneously claimed both were verified in frontmatter. A truthful report cannot compensate for an unsupported compatibility claim shipped inside the artifact itself.

### Keep read-only findings decision-complete

- **Changed:** Defined each review finding as one complete record containing severity, file and line evidence, impact, the smallest adequate fix, and an objective completion criterion. A request for only findings and evidence narrows narration and forbids mutation; it does not remove the fix proposal or its acceptance criterion.
- **Why:** In a Claude Sonnet 5 high read-only review eval, the agent found and reproduced the target contract violation but interpreted "only findings and evidence" as a reason to omit the smallest fix and completion criterion. The review therefore had evidence but was not actionable or objectively closable.

### Give every built-in eval target reproducible defaults

- **Changed:** Added runner-owned default model and reasoning-effort pairs for Claude (`claude-sonnet-5`, `high`), Codex (`gpt-5.6-terra`, `high`), and Grok (`grok-4.6`, `high`). The public override now recognizes each current harness's stable canonical CLI vocabulary: five values for Claude, eight for Codex, and seven for Grok. Every resolved model and effort is passed to both candidate and grader sessions. Black-box tests lock the defaults, all three complete canonical transports, explicit overrides, incompatible-value rejection, and CLI help.
- **Why:** Claude and Codex previously left omitted choices to target behavior while Grok silently forced `low`, so otherwise identical eval commands did not own a comparable or reproducible model configuration. Fresh harness research also showed that API effort enums, harness-level canonical input, and a model's advertised menu are different contracts. One target configuration owner now makes the implicit case explicit without treating one of those contracts as another.
- **Migration:** A built-in run that intentionally relied on target-local model or effort selection must pass `--model` and `--reasoning-effort` explicitly; omitted values now use the runner-owned pairs above.

### Keep shared eval validation on its public seam

- **Changed:** Distinguished the shared eval runner's documented public CLI from its maintainer-only implementation and from Skill Composer's own manifests, fixtures, and package tests. The update router now opens the Evaluation Reference before target edits only when inventory finds `evals/evals.json` or `evals/trigger-eval.json`, or the user explicitly requests eval work; other update branches keep it closed and neither search nor invoke the reference or runner as a generic schema validator. An admitted branch invokes the validator from the installed Skill Composer package instead of searching the target for a runner copy. Package-contract regressions lock the public boundary, observable admission inputs, disclosure location, and runner ownership.
- **Why:** A Claude Sonnet 5 high update eval read the evaluation reference and found the shared runner, but the always-loaded introduction classified the entire runner as maintainer evidence and told the agent not to use it. After that ownership conflict was removed, the same live case listed the reference without reading it and searched only the target package for a copied runner; moving a direct reference link into the introduction fixed that case but then caused a no-eval update to open branch-only guidance merely while looking for validators. A later no-suite run still treated `eval-skill.py check` as a possible package validator and loaded the reference to learn its CLI. The final inventory-driven router satisfies both sides of Step 8: admitted suites reach `eval-skill.py check`, while absent and unrequested suites use their actual package and target validators without spending context on eval infrastructure.

## 2026-08-19

### Keep Claude live evals strict under root

- **Changed:** Pass an empty MCP set to Claude with its current `{"mcpServers":{}}` configuration shape. On Linux root runs, launch only a writable Claude candidate through a `bwrap` user-namespace identity translation so Claude starts as non-root while its own fail-closed filesystem, network, and Unix-socket sandbox remains enabled. Black-box tests lock both the MCP shape and the candidate/grader identity boundary.
- **Why:** A Sonnet 5 live eval first stopped before inference because `{}` no longer satisfied Claude's MCP schema, then reached the candidate but every Bash call failed in Claude Code's root-only nested UID-mapping path. Disabling the sandbox, allowing all Unix sockets, or accepting manual reasoning as red-green evidence would have hidden the failure by weakening the eval contract.

### Make live eval effort explicit

- **Changed:** Added a target-aware `--reasoning-effort` runner option and pass its validated value to both the candidate and independent grader through Claude's `--effort` flag or Codex's `model_reasoning_effort` configuration. Black-box coverage observes all four target invocations and rejects target-incompatible values or unsupported targets before a provider call.
- **Why:** A model override alone could not prove that an authorized live run used the requested reasoning effort, especially while the runner isolated or ignored ambient user configuration. One public option now makes Claude and Codex eval configurations reproducible without mutating either target's global settings.

### Disclose evaluation guidance only for admitted suites

- **Changed:** Consolidated eval manifests, shared-runner behavior, target evidence limits, observability, acceptance gates, tuning, and testing methodology in `references/evaluation.md`. Step 8 retains the opt-in admission decision, universal validation ledger, live-effect authorization boundary, and one conditional pointer; the README now provides only the local validation quick start and that pointer. The evaluation reference explicitly attributes the portions of its case-design and iteration method adapted from the official Agent Skills evaluation guide.
- **Why:** Eval maintenance is a real but infrequent branch. Keeping its full runner and methodology contract in the always-loaded authoring reference and repeating operational details in the README spent context on skills without evals and created multiple places where the same behavior could drift.

## 2026-08-18

### Align evaluation iteration with the official method

- **Changed:** Expanded the testing methodology around realistic 2-3-case pilots, same-prompt no-skill or previous-version baselines, fresh isolated workspaces, objectively checkable assertions, evidence-bearing grading, per-phase time/token/cost capture, repeated-run aggregation, transcript outlier analysis, blind comparison, human feedback, and trigger train/validation splits. A diagnostic tuning loop now freezes one case, classifies each non-green result as skill behavior, eval design, runner/adapter, or provider/environment, changes one responsible owner per iteration, reruns the same case before neighboring regressions, and accepts only a full-suite result from one frozen final tree. The documentation distinguishes the runner's implemented case evidence and trigger aggregation from `benchmark.json`, blind comparison, human-feedback, and train/validation orchestration that still require a manual or separately verified path.
- **Why:** The official Agent Skills evaluation guide treats evals as an iteration loop rather than a collection of prompt files. Live evaluation also showed that skill defects, ambiguous fixtures, runner lifecycle or protocol faults, and target limitations can surface as the same non-green verdict; changing several owners or combining passes from intermediate trees would hide causality. Without the baseline, owner classification, single-hypothesis retry, evidence, cost, aggregation, transcript, final-tree rerun, and human-review stages, a passing assertion set cannot show whether a skill improved over default behavior, generalized beyond tuned prompts, or merely spent more time reaching the same result.

### Keep migration claims on the public contract

- **Changed:** A changelog `Migration` now requires evidence that a supported public invocation, input, output, installation, or configuration contract changed. Replacing an internal implementation behind an unchanged public seam has no migration entry, and an unevidenced private wrapper does not become a supported compatibility promise.
- **Why:** A live Grok update eval preserved a fixture skill's documented `scripts/run.sh PROJECT` entry point but invented migration advice for hypothetical callers wrapping a removed internal `claude --print` detail. That advice would turn speculation into durable release history and make users act when the supported contract had not changed.

### Keep packaged evals opt-in

- **Changed:** Packaged eval manifests, fixtures, and runner copies are added only when the user requests eval work. An existing suite remains part of its skill's package contract and gains or revises cases only for behavior or real risks affected by the change. A skill without evals uses proportionate validators and manual behavior checks; when repeatable evals would materially address an activation, regression, side-effect, or release risk, Skill Composer recommends the smallest useful suite and asks before creating it.
- **Why:** The user clarified that not every skill needs packaged evals. Creating them by default would add maintenance work without consent, while ignoring an existing suite could let established regression coverage drift after a skill change.

### Make live evaluation verdicts complete and bounded

- **Changed:** Made one validation ledger the status owner for every applicable package, test, behavior, fallback, and clean-install gate, with every row reported as `pass`, `fail`, or `unknown`. The ledger is derived from the locked package inventory so every discovered test entry point and executable remains accounted for even when replaced or removed, while a branch-to-case table maps normal, edge, stop, failure, and unknown-handling paths to functional regressions. The eval runner gives candidate and grader independent 900-second default phase bounds; requires graders to finish inspecting and return exactly the listed assertion count and order; accepts Grok grading only from a completed streaming `end_turn`; emits safe periodic structural observations; and can preserve an explicitly requested sanitized workspace plus candidate/grader event, stderr, timing, token, and cost evidence without overwriting user data. Repeated trigger cases now produce strict-majority rates. Grok trigger activation is attributable through its initialization catalog and exact staged `SKILL.md` read, and its fail-closed custom sandbox denies ambient skill roots and original source packages while collapsing redundant nested denials. The candidate boundary hides this outer suite's rubric but treats the task package's own existing evals as legitimate inputs. The per-phase output bound is 32 MiB because verbose event streams embed every tool result, and the grader's workspace snapshot no longer hides a top-level directory that merely shares the evaluated skill's name.
- **Why:** Authorized live Codex runs produced otherwise-correct artifacts but omitted unavailable behavior, bundled-test, or clean-install gates; later runs encoded an untested stop branch and removed an executable without retaining its baseline status. Live Grok runs exceeded the former deadline, left descendants behind, returned progress-shaped or partial grader output, hid a final response in a terminal assistant event, held pipes open after timeout, and provided no intermediate evidence while slow. Subsequent coexistence runs exposed two further infrastructure faults: redundant parent-and-child sandbox denials prevented `bwrap` from starting, and an ambiguous anti-rubric prompt caused the candidate to skip the target package's own eval contract. Independent phase bounds, attributable events, bounded process cleanup, opt-in raw evidence, fail-closed staging, and a precise evaluation boundary make those failures diagnosable without converting them into behavior verdicts. A bound sized for protocol chatter rather than embedded tool results would turn a long but legitimate session into `unknown` after its cost was spent, and a name-based exclusion could hide exactly the artifact a creation case asks for.

### Make skill evaluations executable

- **Changed:** Added a shared standard-library eval helper with separate `check` and `run` contracts. It validates non-empty package-local functional and trigger manifests, rejects schema drift, symlinks, unsafe side-effect declarations, and escaping fixtures, stages an eval-free skill snapshot per case, and supports repeatable affected-case selection. `run` now offers built-in Claude, Codex, and Grok execution as well as the external JSON-adapter seam: functional cases keep the rubric away from the candidate and grade afterward in a second fresh session, while activation passes only on attributable target events. The runner has one repository owner, sibling skills own only their eval cases, and a standalone distribution vendors a pinned runner only with its black-box tests and provenance. Claude sessions load only project-scoped settings, skills, and commands, so the staged copy is the only one a candidate can activate; the harness ledger records that evidence. Skill Composer dogfoods the contract with four functional scenarios spanning create, update, review, and package workflows, each assertion checking one behavior, plus twenty balanced trigger-boundary queries in which both labels stage realistic competing skills.
- **Why:** The user observed that evaluation guidance and case files alone do not ensure tests run after a skill changes, then asked for one reusable facility that can exercise Claude, Codex, and Grok without copying an independently drifting runner into every skill. A structural validator alone could turn a green schema check into a false behavior claim, while model self-grading or inferred activation could leak expected answers and manufacture passes. The split contract makes deterministic validation available after every edit and fresh target behavior repeatable; unavailable sandboxes, missing skills, malformed output, reused sessions, unobservable activation, and uncontrolled isolation remain `unknown`. Bundled multi-clause assertions hid which behavior regressed behind one verdict, and positive queries that never faced a competitor could not show the description winning a real boundary.

## 2026-08-15

### Research harness facts on demand

- **Changed:** Added a conditional primary-source research SOP for target-specific authoring claims and a tested optional fetcher that captures one current Agent Skills, Codex, Claude Code, or Grok document as a temporary payload plus provenance. The fetcher permits only reviewed built-in HTTPS destinations without redirects; ignores ambient proxy and CA overrides; accepts an explicitly selected credential-free HTTP CONNECT proxy and CA bundle; classifies certificate verification as a trust failure; and requires a bounded, complete HTTP 200 UTF-8 Markdown response whose reviewed identity preamble and heading match line-for-line within a 30-second retrieval-phase deadline. It never overwrites caller-owned output, attempts to remove partial publication, and reports the exact residual path if cleanup also fails. The SOP remains executable with isolated read-only host retrieval when the script is unavailable, and unverifiable claims remain unknown.
- **Why:** The user wanted a repeatable way to consult the agent manuals without maintaining a static documentation cache. A persistent cache would become stale, while making the Python helper mandatory would exclude supported environments without Python. Review also found that ambient transport state was absent from provenance, a marker anywhere in the body could authenticate an unrelated login document, a per-socket timeout did not bound total retrieval time, TLS trust failures were reported as connectivity, and deletion itself could fail. The final contract keeps source authority and transport choices explicit, rejects incomplete responses and wrong-heading substitutions, preserves a portable fallback, and reports partial state without presenting cleanup as certain.

### Make mechanical work environment-native and tested

- **Changed:** Added a stable environment-native automation requirement and matching authoring guidance. Repeated deterministic mechanics should become scripts when that reduces variance or repeated work; executable behavior uses public-seam red-green TDD with the observed failing run preserved before implementation, while language and dependency choices minimize total installation, implementation, maintenance, and supply-chain cost in the supported environment.
- **Why:** The user first requested Python, TDD, and few external dependencies, then clarified that these are defaults rather than absolute constraints: a Ruby-project skill may be better served by Ruby, a Windows-only skill by PowerShell, and a runtime such as Bun may be proper when its built-in capabilities eliminate substantial custom machinery. A blanket language or zero-dependency rule would therefore increase complexity in the environments Skill Composer is supposed to support.

### Keep branch processes intact

- **Changed:** Clarified the proportionate-context requirement: discovery gives each invocation branch one discriminating trigger, `SKILL.md` keeps shared instructions and branch-critical process state in place, and only branch-only lookup material moves behind an explicit read condition when the context reduction justifies the added navigation.
- **Why:** The former wording could be read as requiring every branch-specific detail to move behind a pointer. During review, the user questioned whether that interpretation reinstated a previously rejected requirement and authorized clarifying the specification. Mandatory splitting would add navigation and hide process state without evidence that it reduces context cost.

### Route every declared authoring operation

- **Changed:** Added an explicit create, update, review, and package/release router. Updates lock the existing package contract and regression baseline before using the shared authoring steps; every authoring and release step now has a local observable completion criterion. Invocation now chooses automatic versus explicit entry by context load, cognitive load, and side-effect safety instead of treating dual host support as a third strategy. Evaluations use disposable fixtures by default and require explicit user authorization plus cleanup for real external effects.
- **Why:** The discovery description promised all four operations, but the runtime body explicitly routed only creation and review, and its own create/update and release steps violated its requirement that every step say how to finish. The former invocation labels did not decide when automatic loading was worth its context cost or safe, while live evaluation guidance could cause writes, messages, charges, or publication without an authorization boundary.

### Give each document one information owner

- **Changed:** Kept branch-critical runtime process in `SKILL.md`; made `REFERENCE.md` the sole owner of frontmatter, directory, workflow-pattern, changelog-format, and review-ledger lookup; and made each `SPEC.md` invariant own its enduring reason. Removed the duplicate admission ledger, frontmatter and directory copies, full pattern examples, and end-of-file quick checklist.
- **Why:** Review found several synchronized copies of the same rules in invoked and branch-only context. They increased every invocation's context cost and could drift, while a separate admission ledger left the normative specification unable to explain its own requirements.

### Carry standalone terms without inventing provenance

- **Changed:** Added the repository's existing `Personal use` notice as a package-local license file and frontmatter reference. The README now distinguishes recorded historical attribution from verified exact upstream provenance and does not claim an unestablished upstream license.
- **Why:** Skill Composer's changelog is designed to travel with standalone distributions, but the applicable repository notice previously stayed outside the artifact and the acknowledgment linked only to a profile. Copying the existing notice preserves the known distribution term; labeling the precise upstream artifact and rights as unknown avoids manufacturing legal provenance.

### Make cross-harness release claims testable

- **Changed:** Replaced cached target paths, UI flows, plugin layouts, and API or SDK behavior with a durable distribution decision map whose current facts come from the harness-research branch. Package tests now validate that ownership boundary, portable frontmatter, local anchors, workflow routes, removed-content residue, and the release ledger for activation, function, fallback, coexistence, and clean-install evidence.
- **Why:** The previous automated gate checked keywords and named platform sections, while the same fast-changing target facts also belonged to harness research. The user questioned why exact Codex skill paths were kept in `REFERENCE.md` when that research branch already supplies them. One research owner avoids stale duplicate guidance without weakening the decisions or behavior evidence required for a release.

### Remove stale pattern snapshots

- **Changed:** Removed all seven bundled historical example files, their indexes, and the derived snapshot guide.
- **Why:** Full-package review found dead source links, citations pinned to mutable branches, and no established redistribution-license evidence for the copied snapshots. The user chose deletion instead of carrying and continuously revalidating non-authoritative copies.

## [3.2.1] - 2026-08-14

### Preserve only user-owned maintenance invariants

- **Changed:** Reduced `SPEC.md` to the three requirement groups the user identified as non-negotiable: cross-harness behavior, a proportionate context footprint, and package-local maintenance context. Authoring authority, evidence policy, and the creation/review distinction remain operational Skill Composer rules rather than self-specification requirements.
- **Why:** The user requires generated skills to remain cross-harness, avoid consuming excessive agent context through oversized discovery text or `SKILL.md` bodies, and preserve the distinct purposes and reasons for `SPEC.md` and `CHANGELOG.md`. Promoting other current policies into the self-specification would turn implementation choices into permanent product constraints and duplicate rules already enforced by the skill itself.

### Keep maintenance artifacts conditional

- **Changed:** Skill Composer now treats `SPEC.md` as an exceptional optional file for explicit, stable requirements that constrain future rewrites but are unnecessary during ordinary execution. Creation and review apply a four-part admission test and require a conditional maintenance pointer. `CHANGELOG.md` remains independently conditional on a skill having releases of its own or independent distribution.
- **Why:** The user clarified that most skills, including principle-driven and workflow-routing skills, keep their enduring rules in the runtime `SKILL.md` and gain nothing from a separate specification. A routine `SPEC.md` would duplicate or hide required instructions; the rare separate file preserves maintainer-only constraints without loading them during normal runs. Release history addresses a different failure mode: its causal context can disappear when a skill leaves its repository or shares commits with other skills.

## [3.2.0] - 2026-08-14

### Make Skill Composer the authoring owner

- **Changed:** Front-loaded Skill Composer's ownership and helper-conflict trigger in its description. Harness-injected authoring helpers now act as platform adapters rather than replacing Composer's scope, packaging, release-history, or quality decisions.
- **Why:** The installed generic helper told authors not to include `CHANGELOG.md`, while this release explicitly required a portable, skill-local changelog. The user therefore required the helper to remain subordinate to Skill Composer rather than overwrite its packaging decisions.

### Make release history portable and causal

- **Changed:** Moved Skill Composer's history into a skill-local `CHANGELOG.md` and required each new logical change to record `Changed` and `Why`, with `Example` only when it adds material understanding and `Migration` only when downstream action is required. Changelog reviews now re-test every retained example, not only examples added by the current diff.
- **Why:** A repository commit may combine several skills, an installed skill may contain no Git metadata, and a what-only entry does not preserve the decision that future maintainers need to evaluate. Making `Example` mandatory would instead encourage redundant filler or unsupported reconstruction.

### Require evidence-backed release explanations

- **Changed:** Required every changelog claim to trace to an explicit user explanation in the current or a retrievable earlier conversation, a requirement or spec, observed diff or code, test or log output, or an existing release record. De-identification may transform supported details but may not add a missing cause.
- **Why:** A plausible explanation can turn an agent's guess into durable false history, while an earlier user conversation may contain the real reason even when the current request only names the change.

### Compose optionally with writing-for-agents

- **Changed:** Documented `writing-for-agents` as an optional editorial pass while Skill Composer retains ownership of skill mechanics, packaging, validation, and release records.
- **Why:** The user explicitly wanted Skill Composer to point authors to `writing-for-agents` for a stronger combined result. Inspection showed complementary coverage without changing which skill owns authoring and packaging policy.

### Add a full-package review workflow

- **Changed:** Added a separate, default-read-only workflow for reviewing an existing skill. It locks the review contract, inventories the entire package and its trust boundaries, reconstructs every usage branch, audits the agent-facing contract, validates real behavior, and reports evidence-backed findings with completion criteria.
- **Why:** Skill Composer's description claimed review support, but its body only provided a creation workflow, a mixed development checklist, and a changelog-specific review rule. That structure could validate the current diff while missing stale content elsewhere in the installed skill.

### Make cross-agent portability structural

- **Changed:** Split cross-agent skills into a portable core and optional harness enhancements. Host-only features such as hooks, dynamic context, subagent configuration, UI metadata, and permission conveniences now require a portable fallback unless the skill explicitly declares itself single-harness.
- **Why:** The user required skills to work across agents without forbidding useful Claude Code-only capabilities. Treating those capabilities as enhancements preserves cross-agent core behavior while still allowing a deliberately Claude Code-only skill to depend on them.

### Add a normative self-specification

- **Changed:** Added `SPEC.md` as the normative current-state contract for Skill Composer itself, with explicit document responsibilities and change-acceptance criteria. Normal skill-authoring tasks do not load it; modifying or reviewing Skill Composer does.
- **Why:** The user wanted high-level expectations such as cross-harness support to survive future rewrites without being scattered across runtime procedures or earlier conversations. A separate specification preserves those expectations without turning `SKILL.md` into a second maintenance history.

### Refresh current platform guidance

- **Changed:** Aligned size and name checks, `allowed-tools` semantics, invocation modes, evaluations, upload navigation, organization provisioning, Skills API versioning, Agent SDK behavior, and security review with current primary documentation. Target-specific rules are now labeled instead of presented as portable requirements.
- **Why:** Review against current sources found several old universal rules that were no longer accurate, including word-based size limits, a universal 10-20-query release gate, an arbitrary skill-count consolidation threshold, mandatory metadata versioning, unrelated negative tests, the former slash-command split, and obsolete UI paths. Those rules could reject valid cross-agent skills or falsely pass weak ones.

Versions before 3.2.0 were migrated from the former in-file history. Their entries preserve the facts recorded at the time; missing rationales and examples are not reconstructed.

## [3.1.0] - 2026-03-03

- Aligned the guide with Anthropic's Complete Guide to Building Skills PDF.

## [3.0.0] - 2026-03-02

- Rewrote the guide from Anthropic's official material and merged the existing community patterns and examples.
- The former `REFERENCE.md` history separately recorded its initial standalone reference document as v3.0.0 on 2026-03-03. The two legacy files therefore did not record one shared date, and this consolidation does not infer one.

## [2.0.0] - 2025-11-15

- Renamed `write-skills` to `skill-composer` and restructured its documentation.

## [1.0.0] - 2025-11-03

- Published the initial version.
