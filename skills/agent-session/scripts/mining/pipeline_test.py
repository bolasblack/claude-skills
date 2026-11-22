"""End-to-end public-CLI pipeline: distill -> batches -> evidence -> merge -> cluster."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MINING = Path(__file__).resolve().parent
PY = sys.executable
SECTIONS = [
    "task_categories",
    "repeated_tasks",
    "rewritten_prompts",
    "workflows",
    "antipatterns",
    "babysitting",
    "model_notes",
    "memorable_quotes",
]


def run_cli(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PY, "-B", str(MINING / script), *args],
        capture_output=True,
        text=True,
    )


def write_jsonl(path: Path, lines: list[object]) -> None:
    parts: list[str] = []
    for line in lines:
        if isinstance(line, str):
            parts.append(line)
        else:
            parts.append(json.dumps(line, ensure_ascii=False))
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def schema_evidence(batch_id: str, files: list[str]) -> dict:
    return {
        "batch_id": batch_id,
        "sessions_read": len(files),
        "task_categories": [
            {
                "category": "feature-impl",
                "session_count": len(files),
                "example": "export command",
            }
        ],
        "repeated_tasks": [
            {
                "pattern": "implement export",
                "occurrences": 2,
                "projects": ["projA"],
                "verbatim_examples": ["Please implement the export command carefully."],
            }
        ],
        "rewritten_prompts": [
            {
                "family": "careful implement",
                "why_manually_retyped": "habit",
                "verbatim_examples": ["Please implement the export command carefully."],
                "occurrences": 2,
            }
        ],
        "workflows": [
            {
                "name": "implement-tool",
                "trigger": "new command",
                "steps": ["design", "code", "test"],
                "tooling": ["Bash"],
                "frequency_evidence": "repeated prompts",
                "skill_candidate": True,
                "rationale": "recurring",
            }
        ],
        "antipatterns": [
            {
                "behavior": "interrupt mid-tool",
                "evidence_quote": "[Request interrupted by user]",
                "harm": "lost context",
                "seen_in": files[:1] or ["unknown.json"],
            }
        ],
        "babysitting": [
            {
                "what_user_had_to_do": "restate request",
                "quote": "Please implement the export command carefully.",
                "count": 2,
            }
        ],
        "model_notes": [
            {"model": "claude-sonnet", "observation": "used for impl", "quote": ""}
        ],
        "memorable_quotes": [
            {
                "quote": "Please implement the export command carefully.",
                "translation_en": "Please implement the export command carefully.",
                "context": "feature work",
                "digest_file": (files[0] if files else "unknown.json"),
            }
        ],
    }


class PipelineE2ETest(unittest.TestCase):
    def test_distill_batch_merge_cluster(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-pipeline-") as root:
            root_p = Path(root)
            claude = root_p / "claude" / "projA"
            pi = root_p / "pi" / "projB"
            out = root_p / "out"
            claude.mkdir(parents=True)
            pi.mkdir(parents=True)

            write_jsonl(
                claude / "sess1.jsonl",
                [
                    {
                        "type": "summary",
                        "summary": "Build feature",
                        "timestamp": "2026-05-01T00:00:00Z",
                    },
                    {
                        "type": "user",
                        "timestamp": "2026-05-01T01:00:00Z",
                        "message": {
                            "role": "user",
                            "content": "Please implement the export command carefully.",
                        },
                    },
                    {
                        "type": "user",
                        "timestamp": "2026-05-01T01:05:00Z",
                        "message": {
                            "role": "user",
                            "content": "Please implement the export command carefully.",
                        },
                    },
                    {
                        "type": "assistant",
                        "timestamp": "2026-05-01T02:00:00Z",
                        "message": {
                            "model": "claude-sonnet",
                            "content": [
                                {"type": "tool_use", "name": "Bash", "input": {}},
                                {"type": "text", "text": "Implemented export."},
                            ],
                        },
                    },
                    {
                        "type": "user",
                        "timestamp": "2026-05-01T03:00:00Z",
                        "message": {
                            "role": "user",
                            "content": "[Request interrupted by user]",
                        },
                    },
                ],
            )
            write_jsonl(
                pi / "sess2.jsonl",
                [
                    {"type": "session", "timestamp": "2026-05-02T00:00:00Z"},
                    {
                        "type": "model_change",
                        "provider": "openai",
                        "modelId": "gpt-4",
                        "timestamp": "2026-05-02T00:01:00Z",
                    },
                    {
                        "type": "message",
                        "timestamp": "2026-05-02T01:00:00Z",
                        "message": {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": "Refactor the parser module thoroughly.",
                                }
                            ],
                        },
                    },
                    {
                        "type": "message",
                        "timestamp": "2026-05-02T01:30:00Z",
                        "message": {
                            "role": "assistant",
                            "content": [
                                {"type": "toolCall", "name": "read"},
                                {"type": "text", "text": "Done refactor."},
                            ],
                        },
                    },
                    "{not-json",
                ],
            )

            distill = run_cli(
                "distill.py",
                "--sessions-dir",
                f"claude:{root_p / 'claude'}",
                "--sessions-dir",
                f"pi:{root_p / 'pi'}",
                "--out-dir",
                str(out),
            )
            self.assertEqual(distill.returncode, 0, msg=distill.stderr + distill.stdout)

            stats = json.loads((out / "stats.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["malformed_lines"], 1)
            self.assertGreaterEqual(stats["digests"], 2)
            digests = list((out / "digests").glob("*.json"))
            self.assertGreaterEqual(len(digests), 2)
            sources = {
                json.loads(p.read_text(encoding="utf-8"))["source"] for p in digests
            }
            self.assertIn("claude", sources)
            self.assertIn("pi", sources)
            prompts_path = out / "prompts.jsonl"
            self.assertTrue(prompts_path.is_file())
            prompt_lines = [
                ln for ln in prompts_path.read_text(encoding="utf-8").splitlines() if ln
            ]
            self.assertGreaterEqual(len(prompt_lines), 2)

            batches_proc = run_cli("make-batches.py", "--dir", str(out))
            self.assertEqual(
                batches_proc.returncode, 0, msg=batches_proc.stderr + batches_proc.stdout
            )
            self.assertTrue((out / "batches.json").is_file())
            batch_files = list((out / "batches").glob("batch-*.json"))
            self.assertGreaterEqual(len(batch_files), 1)
            self.assertTrue((out / "evidence").is_dir())

            for bf in batch_files:
                b = json.loads(bf.read_text(encoding="utf-8"))
                evidence = schema_evidence(b["id"], b.get("files") or [])
                (out / "evidence" / f"{b['id']}.json").write_text(
                    json.dumps(evidence, indent=1, ensure_ascii=False),
                    encoding="utf-8",
                )

            merge = run_cli("merge-evidence.py", "--dir", str(out))
            self.assertEqual(merge.returncode, 0, msg=merge.stderr + merge.stdout)
            for section in SECTIONS:
                path = out / "merged" / f"{section}.json"
                self.assertTrue(path.is_file(), section)
                json.loads(path.read_text(encoding="utf-8"))
            rollup = out / "merged" / "ROLLUP.md"
            self.assertTrue(rollup.is_file())
            self.assertIn("Evidence rollup", rollup.read_text(encoding="utf-8"))

            cluster = run_cli("cluster.py", "--dir", str(out))
            self.assertEqual(cluster.returncode, 0, msg=cluster.stderr + cluster.stdout)
            json.loads((out / "clusters.json").read_text(encoding="utf-8"))
            json.loads((out / "short-prompts.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
