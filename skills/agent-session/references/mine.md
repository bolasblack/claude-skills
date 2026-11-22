# Mine Branch

Mine multiple agent sessions for evidence about recurring work. Session content
can contain secrets and private project data; keep generated artifacts outside
version control and review them before sharing.

## Project-scale mining

For each requested source, use the reader's `list` command for the project cwd,
then `show --view session` for every selected session. Carry inventory warnings
into the coverage report. Build evidence from the normalized turns:

- task categories;
- repeated requests and near-duplicate prompts;
- recurring multi-step workflows;
- interruptions, retries, tool failures, and repeated corrections;
- candidate skills or automation, supported by occurrence counts and examples.

Keep source and session ID attached to every excerpt. Preserve its timestamp
when the normalized source exposes one; otherwise state the session-level time
boundary and never invent excerpt precision. Treat counts as session counts
unless another unit is stated.

Project mining is complete when every selected session was read or appears in an
explicit failure list, and every conclusion points back to session evidence.

## Large Claude/Pi snapshot corpora

For legacy snapshots that intentionally analyze every record rather than the
active branch, run the bundled Python pipeline from the skill directory. Keep
its output outside every repository; substitute one newly created temporary
directory for `OUT_DIR`:

```text
python3 scripts/mining/distill.py --sessions-dir claude:/path/to/claude-sessions --sessions-dir pi:/path/to/pi-sessions --out-dir OUT_DIR
python3 scripts/mining/make-batches.py --dir OUT_DIR
```

For each batch ID in `OUT_DIR/batches.json`, open its manifest under
`OUT_DIR/batches/`. Read [the extraction prompt](../scripts/mining/extract-prompt.md)
in full, apply it to the batch, and validate the result with
[the evidence schema](../scripts/mining/evidence-schema.json). Save one JSON
result per batch under `OUT_DIR/evidence/`, then run:

```text
python3 scripts/mining/merge-evidence.py --dir OUT_DIR
```

Optionally run `python3 scripts/mining/cluster.py --dir OUT_DIR` after
distillation when lexical prompt clusters themselves are useful; its cluster
files are exploratory and are not inputs to batching or evidence merging. The
pipeline accepts Claude and Pi snapshot layouts; use the normalized
project-scale reader for the other sources and for any active-branch claim.

Large-corpus mining is complete when all readable files were distilled, the merge
exits successfully with exactly one result per batch and the expected session count,
parse failures were counted, and the conclusions cite their corpus evidence.
