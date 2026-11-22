"""Public-CLI tests for distill.py — subprocess only, no implementation imports."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MINING = Path(__file__).resolve().parent
DISTILL = MINING / "distill.py"
PY = sys.executable


def run_distill(*args: str, check: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PY, "-B", str(DISTILL), *args],
        capture_output=True,
        text=True,
        check=check,
    )


def _write_jsonl(path: Path, records: list[dict | str]) -> None:
    lines = []
    for r in records:
        if isinstance(r, str):
            lines.append(r)
        else:
            lines.append(json.dumps(r, ensure_ascii=False))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


class DistillMalformedTest(unittest.TestCase):
    def test_counts_malformed_jsonl_records(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-distill-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "project"
            output = root_p / "output"
            project.mkdir(parents=True)
            (project / "session.jsonl").write_text(
                json.dumps(
                    {
                        "type": "user",
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {"role": "user", "content": "Inspect this."},
                    }
                )
                + "\n{broken\n",
                encoding="utf-8",
            )

            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)

            stats = json.loads((output / "stats.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["parse_errors"], 1)
            self.assertEqual(stats["malformed_lines"], 1)
            self.assertEqual(stats["file_errors"], 0)


class DistillClaudeTest(unittest.TestCase):
    def test_snapshot_keeps_each_digest_when_session_basenames_repeat(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-distill-") as root:
            corpus = Path(root) / "corpus"
            output = Path(root) / "output"
            transcripts = [corpus / "project" / branch / "same.jsonl" for branch in ("a", "b")]
            for transcript in transcripts:
                transcript.parent.mkdir(parents=True)
                _write_jsonl(
                    transcript,
                    [{"type": "user", "message": {"content": f"Inspect branch {transcript.parent.name}."}}],
                )

            proc = run_distill("--sessions-dir", f"claude:{corpus}", "--out-dir", str(output))

            self.assertEqual(proc.returncode, 0, proc.stderr)
            digests = [json.loads(path.read_text()) for path in (output / "digests").glob("*.json")]
            self.assertEqual(json.loads(proc.stdout)["digests"], len(digests))
            self.assertCountEqual([str(path) for path in transcripts], [d["file"] for d in digests])

    def test_claude_digest_and_prompts(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-claude-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "myproj"
            output = root_p / "output"
            project.mkdir(parents=True)
            _write_jsonl(
                project / "sess-abc.jsonl",
                [
                    {
                        "type": "summary",
                        "summary": "Fix the build",
                        "timestamp": "2026-01-01T00:00:00Z",
                    },
                    {
                        "type": "user",
                        "timestamp": "2026-01-01T01:00:00Z",
                        "isMeta": True,
                        "message": {"role": "user", "content": "meta ignore"},
                    },
                    {
                        "type": "user",
                        "timestamp": "2026-01-01T02:00:00Z",
                        "message": {
                            "role": "user",
                            "content": "This session is being continued from a previous conversation that ran out of context.",
                        },
                    },
                    {
                        "type": "user",
                        "timestamp": "2026-01-01T03:00:00Z",
                        "message": {"role": "user", "content": "Please fix the flaky test."},
                    },
                    {
                        "type": "user",
                        "timestamp": "2026-01-01T03:01:00Z",
                        "message": {"role": "user", "content": "Please fix the flaky test."},
                    },
                    {
                        "type": "user",
                        "timestamp": "2026-01-01T03:02:00Z",
                        "message": {
                            "role": "user",
                            "content": "[Request interrupted by user for tool use]",
                        },
                    },
                    {
                        "type": "user",
                        "timestamp": "2026-01-01T03:03:00Z",
                        "isSidechain": True,
                        "message": {
                            "role": "user",
                            "content": "sidechain only",
                        },
                    },
                    {
                        "type": "user",
                        "timestamp": "2026-01-01T03:04:00Z",
                        "message": {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": "<command-name>/compact</command-name><command-args></command-args>",
                                }
                            ],
                        },
                    },
                    {
                        "type": "user",
                        "timestamp": "2026-01-01T03:05:00Z",
                        "message": {
                            "role": "user",
                            "content": [
                                {
                                    "type": "tool_result",
                                    "is_error": True,
                                    "content": "boom",
                                }
                            ],
                        },
                    },
                    {
                        "type": "assistant",
                        "timestamp": "2026-01-01T04:00:00Z",
                        "message": {
                            "model": "claude-opus",
                            "content": [
                                {
                                    "type": "tool_use",
                                    "name": "Task",
                                    "input": {
                                        "subagent_type": "Explore",
                                        "description": "scan repo",
                                    },
                                },
                                {
                                    "type": "tool_use",
                                    "name": "Skill",
                                    "input": {"skill": "review"},
                                },
                                {"type": "text", "text": "Done fixing."},
                            ],
                        },
                    },
                ],
            )

            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)

            digests = list((output / "digests").glob("*.json"))
            self.assertEqual(len(digests), 1)
            d = json.loads(digests[0].read_text(encoding="utf-8"))
            self.assertEqual(d["source"], "claude")
            self.assertEqual(d["project"], "myproj")
            self.assertEqual(d["session_id"], "sess-abc")
            self.assertTrue(d["continued_from_previous"])
            self.assertEqual(d["summaries"], ["Fix the build"])
            self.assertEqual(d["n_sidechain_msgs"], 1)
            self.assertEqual(d["n_tool_errors"], 1)
            self.assertEqual(d["n_interrupts"], 1)
            self.assertIn("/compact", d["commands_used"])
            self.assertIn("skill:review", d["commands_used"])
            self.assertEqual(d["tool_counts"].get("Task"), 1)
            self.assertEqual(d["models"], ["claude-opus"])
            self.assertEqual(d["final_assistant_text"], "Done fixing.")
            self.assertEqual(len(d["subagent_tasks"]), 1)
            self.assertEqual(d["subagent_tasks"][0]["type"], "Explore")

            # One prompt (with repeat), one interrupt, command not in prompts.jsonl
            prompts = [
                json.loads(line)
                for line in (output / "prompts.jsonl").read_text(encoding="utf-8").splitlines()
                if line
            ]
            kinds = [p["kind"] for p in prompts]
            self.assertIn("prompt", kinds)
            self.assertIn("interrupt", kinds)
            self.assertNotIn("command", kinds)
            prompt_row = next(p for p in prompts if p["kind"] == "prompt")
            self.assertEqual(prompt_row["repeat"], 2)
            self.assertEqual(prompt_row["text"], "Please fix the flaky test.")

            stats = json.loads((output / "stats.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["digests"], 1)
            self.assertEqual(stats["total_user_prompts"], d["n_user_prompts"])

    def test_skips_empty_session(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-empty-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            _write_jsonl(
                project / "empty.jsonl",
                [{"type": "summary", "summary": "nothing", "timestamp": "2026-01-01T00:00:00Z"}],
            )
            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            stats = json.loads((output / "stats.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["digests"], 0)
            self.assertEqual(stats["skipped_empty"], 1)


class DistillPiTest(unittest.TestCase):
    def test_pi_digest_and_prompts(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-pi-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "piproj"
            output = root_p / "output"
            project.mkdir(parents=True)
            _write_jsonl(
                project / "pi-sess.jsonl",
                [
                    {"type": "session", "timestamp": "2026-02-01T00:00:00Z"},
                    {
                        "type": "model_change",
                        "provider": "anthropic",
                        "modelId": "claude-sonnet",
                        "timestamp": "2026-02-01T00:01:00Z",
                    },
                    {"type": "compact", "timestamp": "2026-02-01T00:02:00Z"},
                    {
                        "type": "message",
                        "timestamp": "2026-02-01T01:00:00Z",
                        "message": {
                            "role": "user",
                            "content": [{"type": "text", "text": "Refactor the parser."}],
                        },
                    },
                    {
                        "type": "message",
                        "timestamp": "2026-02-01T01:01:00Z",
                        "message": {
                            "role": "assistant",
                            "content": [
                                {"type": "toolCall", "name": "bash"},
                                {"type": "text", "text": "Refactored."},
                            ],
                        },
                    },
                    {
                        "type": "message",
                        "timestamp": "2026-02-01T01:02:00Z",
                        "message": {"role": "toolResult", "isError": True, "content": "fail"},
                    },
                ],
            )

            proc = run_distill(
                "--sessions-dir",
                f"pi:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)

            digests = list((output / "digests").glob("*.json"))
            self.assertEqual(len(digests), 1)
            d = json.loads(digests[0].read_text(encoding="utf-8"))
            self.assertEqual(d["source"], "pi")
            self.assertEqual(d["project"], "piproj")
            self.assertEqual(d["models"], ["anthropic/claude-sonnet"])
            self.assertEqual(d["compactions"], 1)
            self.assertEqual(d["n_user_prompts"], 1)
            self.assertEqual(d["n_assistant_turns"], 1)
            self.assertEqual(d["n_tool_errors"], 1)
            self.assertEqual(d["tool_counts"].get("bash"), 1)
            self.assertEqual(d["final_assistant_text"], "Refactored.")
            self.assertEqual(d["user_prompts"][0]["text"], "Refactor the parser.")

            prompts = [
                json.loads(line)
                for line in (output / "prompts.jsonl").read_text(encoding="utf-8").splitlines()
                if line
            ]
            self.assertEqual(len(prompts), 1)
            self.assertEqual(prompts[0]["source"], "pi")
            self.assertEqual(prompts[0]["kind"], "prompt")


class DistillFailClosedTest(unittest.TestCase):
    def test_nonexistent_sessions_dir_exits_nonzero(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-missing-") as root:
            root_p = Path(root)
            output = root_p / "output"
            missing = root_p / "no-such-corpus"
            proc = run_distill(
                "--sessions-dir",
                f"claude:{missing}",
                "--out-dir",
                str(output),
            )
            self.assertNotEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
            self.assertNotIn('"files":', proc.stdout)

    def test_broken_project_symlink_exits_nonzero(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-symlink-") as root:
            root_p = Path(root)
            corpus = root_p / "corpus"
            corpus.mkdir()
            # Project entry is a dangling directory symlink (exists in listdir, fails stat)
            target = root_p / "gone-target"
            link = corpus / "broken-proj"
            link.symlink_to(target)
            output = root_p / "output"
            proc = run_distill(
                "--sessions-dir",
                f"claude:{corpus}",
                "--out-dir",
                str(output),
            )
            self.assertNotEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
            self.assertNotIn('"files":', proc.stdout)
            self.assertTrue(
                "broken-proj" in proc.stderr or str(link) in proc.stderr or "ERR" in proc.stderr,
                msg=proc.stderr,
            )

    def test_nested_dangling_symlink_exits_nonzero(self) -> None:
        """Characterization: nested entry stat failure also fail-closes (covers nested branch)."""
        with tempfile.TemporaryDirectory(prefix="agent-session-nested-sym-") as root:
            root_p = Path(root)
            proj = root_p / "corpus" / "goodproj"
            proj.mkdir(parents=True)
            (proj / "nested-broken").symlink_to(root_p / "missing-nested")
            output = root_p / "output"
            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertNotEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
            self.assertNotIn('"files":', proc.stdout)


class DistillJsWhitespaceTest(unittest.TestCase):
    def test_js_trim_feff_yes_u0085_no_claude_and_pi(self) -> None:
        """ECMAScript trim: FEFF is whitespace; U+0085 is not."""
        feff = "\ufeff"
        nel = "\u0085"
        with tempfile.TemporaryDirectory(prefix="agent-session-ws-") as root:
            root_p = Path(root)
            claude = root_p / "claude" / "p"
            pi = root_p / "pi" / "p"
            out_c = root_p / "out_c"
            out_p = root_p / "out_p"
            claude.mkdir(parents=True)
            pi.mkdir(parents=True)
            # FEFF-only "blank" line between records should be skipped (JS blank)
            (claude / "c.jsonl").write_text(
                json.dumps(
                    {
                        "type": "user",
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {
                            "role": "user",
                            "content": f"{feff}hello{feff}",
                        },
                    }
                )
                + "\n"
                + feff
                + "\n"
                + json.dumps(
                    {
                        "type": "assistant",
                        "timestamp": "2026-08-05T10:01:00Z",
                        "message": {
                            "model": "m",
                            "content": [
                                {"type": "text", "text": "kept"},
                                {"type": "text", "text": feff},  # FEFF-only → not final
                            ],
                        },
                    }
                )
                + "\n"
                + json.dumps(
                    {
                        "type": "user",
                        "timestamp": "2026-08-05T10:02:00Z",
                        "message": {
                            "role": "user",
                            "content": f"{nel}nel-keep{nel}",
                        },
                    }
                )
                + "\n"
                + json.dumps(
                    {
                        "type": "assistant",
                        "timestamp": "2026-08-05T10:03:00Z",
                        "message": {
                            "model": "m",
                            "content": [
                                {"type": "text", "text": "ok2"},
                                {"type": "text", "text": feff},  # FEFF-only must not become final
                            ],
                        },
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            (pi / "p.jsonl").write_text(
                json.dumps({"type": "session", "timestamp": "2026-08-05T00:00:00Z"})
                + "\n"
                + json.dumps(
                    {
                        "type": "message",
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": f"{feff}pi-hello{feff}"}
                            ],
                        },
                    }
                )
                + "\n"
                + json.dumps(
                    {
                        "type": "message",
                        "timestamp": "2026-08-05T10:01:00Z",
                        "message": {
                            "role": "assistant",
                            "content": [
                                {"type": "text", "text": "pi-kept"},
                                {"type": "text", "text": feff},
                            ],
                        },
                    }
                )
                + "\n"
                + json.dumps(
                    {
                        "type": "message",
                        "timestamp": "2026-08-05T10:02:00Z",
                        "message": {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": f"{nel}pi-nel{nel}"}
                            ],
                        },
                    }
                )
                + "\n"
                + json.dumps(
                    {
                        "type": "message",
                        "timestamp": "2026-08-05T10:03:00Z",
                        "message": {
                            "role": "assistant",
                            "content": [
                                {"type": "text", "text": "pi-ok2"},
                                {"type": "text", "text": feff},  # FEFF-only must not become final
                            ],
                        },
                    }
                )
                + "\n",
                encoding="utf-8",
            )

            proc_c = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'claude'}",
                "--out-dir",
                str(out_c),
            )
            self.assertEqual(proc_c.returncode, 0, msg=proc_c.stderr)
            d_c = json.loads(next((out_c / "digests").glob("*.json")).read_text())
            texts_c = [p["text"] for p in d_c["user_prompts"] if p["kind"] == "prompt"]
            self.assertEqual(texts_c[0], "hello")
            self.assertEqual(texts_c[1], f"{nel}nel-keep{nel}")
            self.assertEqual(d_c["final_assistant_text"], "ok2")
            self.assertEqual(d_c["n_user_prompts"], 2)

            proc_p = run_distill(
                "--sessions-dir",
                f"pi:{root_p / 'pi'}",
                "--out-dir",
                str(out_p),
            )
            self.assertEqual(proc_p.returncode, 0, msg=proc_p.stderr)
            d_p = json.loads(next((out_p / "digests").glob("*.json")).read_text())
            texts_p = [p["text"] for p in d_p["user_prompts"] if p["kind"] == "prompt"]
            self.assertEqual(texts_p[0], "pi-hello")
            self.assertEqual(texts_p[1], f"{nel}pi-nel{nel}")
            self.assertEqual(d_p["final_assistant_text"], "pi-ok2")


class DistillTaskInputTest(unittest.TestCase):
    def test_task_input_js_truthiness_and_null_fields(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-task-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            content = [
                # truthy primitive input (number) → empty task object
                {"type": "tool_use", "name": "Task", "input": 1},
                # empty object truthy → empty task object
                {"type": "tool_use", "name": "Task", "input": {}},
                # empty array truthy → empty task object
                {"type": "tool_use", "name": "Task", "input": []},
                # falsy inputs skipped
                {"type": "tool_use", "name": "Task", "input": False},
                {"type": "tool_use", "name": "Task", "input": None},
                {"type": "tool_use", "name": "Task", "input": 0},
                {"type": "tool_use", "name": "Task", "input": ""},
                # explicit null fields retained
                {
                    "type": "tool_use",
                    "name": "Task",
                    "input": {"subagent_type": None, "description": None},
                },
                # missing fields omitted (only type present)
                {
                    "type": "tool_use",
                    "name": "Task",
                    "input": {"subagent_type": "Explore"},
                },
                {"type": "text", "text": "done"},
            ]
            _write_jsonl(
                project / "task.jsonl",
                [
                    {
                        "type": "user",
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {"role": "user", "content": "run tasks"},
                    },
                    {
                        "type": "assistant",
                        "timestamp": "2026-08-05T10:01:00Z",
                        "message": {"model": "m", "content": content},
                    },
                ],
            )
            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            dig_path = next((output / "digests").glob("*.json"))
            raw = dig_path.read_text(encoding="utf-8")
            d = json.loads(raw)
            tasks = d["subagent_tasks"]
            # 3 truthy empties + 1 explicit-nulls + 1 type-only = 5
            self.assertEqual(len(tasks), 5)
            self.assertEqual(tasks[0], {})
            self.assertEqual(tasks[1], {})
            self.assertEqual(tasks[2], {})
            self.assertEqual(tasks[3], {"type": None, "desc": None})
            self.assertEqual(tasks[4], {"type": "Explore"})
            # explicit nulls present as JSON null; missing keys not present as null
            self.assertIn('"type": null', raw)
            self.assertIn('"desc": null', raw)
            # last task only has type, no desc key
            self.assertNotIn('"desc"', json.dumps(tasks[4]))


class DistillNestedPrimitiveTest(unittest.TestCase):
    def test_claude_mixed_content_items_ignore_non_objects(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-mixed-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            _write_jsonl(
                project / "mixed.jsonl",
                [
                    {
                        "type": "user",
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {
                            "role": "user",
                            "content": [42, "truthy", {"type": "text", "text": "after item"}],
                        },
                    },
                    {
                        "type": "assistant",
                        "timestamp": "2026-08-05T10:01:00Z",
                        "message": {
                            "model": "m",
                            "content": [{"type": "text", "text": "ok"}],
                        },
                    },
                ],
            )
            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            stats = json.loads((output / "stats.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["digests"], 1)
            self.assertEqual(stats["file_errors"], 0)
            d = json.loads(next((output / "digests").glob("*.json")).read_text())
            self.assertEqual(d["user_prompts"][0]["text"], "after item")

    def test_claude_string_message_then_valid_user(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-strmsg-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            _write_jsonl(
                project / "strmsg.jsonl",
                [
                    {
                        "type": "user",
                        "timestamp": "2026-08-05T09:00:00Z",
                        "message": "truthy",
                    },
                    {
                        "type": "user",
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {"role": "user", "content": "real prompt"},
                    },
                    {
                        "type": "assistant",
                        "timestamp": "2026-08-05T10:01:00Z",
                        "message": {
                            "model": "m",
                            "content": [{"type": "text", "text": "ok"}],
                        },
                    },
                ],
            )
            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            stats = json.loads((output / "stats.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["digests"], 1)
            self.assertEqual(stats["file_errors"], 0)
            d = json.loads(next((output / "digests").glob("*.json")).read_text())
            self.assertEqual(d["user_prompts"][0]["text"], "real prompt")

    def test_pi_mixed_content_items_ignore_non_objects(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-pi-mixed-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            _write_jsonl(
                project / "mixed.jsonl",
                [
                    {
                        "type": "message",
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {
                            "role": "user",
                            "content": [7, {"type": "text", "text": "pi after"}],
                        },
                    },
                    {
                        "type": "message",
                        "timestamp": "2026-08-05T10:01:00Z",
                        "message": {
                            "role": "assistant",
                            "content": [{"type": "text", "text": "ok"}],
                        },
                    },
                ],
            )
            proc = run_distill(
                "--sessions-dir",
                f"pi:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            stats = json.loads((output / "stats.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["digests"], 1)
            self.assertEqual(stats["file_errors"], 0)
            d = json.loads(next((output / "digests").glob("*.json")).read_text())
            self.assertEqual(d["user_prompts"][0]["text"], "pi after")

    def test_claude_assistant_content_primitives_then_text(self) -> None:
        """Characterization: assistant content non-objects ignored; text retained."""
        with tempfile.TemporaryDirectory(prefix="agent-session-asst-prim-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            _write_jsonl(
                project / "a.jsonl",
                [
                    {
                        "type": "user",
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {"role": "user", "content": "hi"},
                    },
                    {
                        "type": "assistant",
                        "timestamp": "2026-08-05T10:01:00Z",
                        "message": {
                            "model": "m",
                            "content": [
                                99,
                                "skip",
                                {"type": "tool_use", "name": "Read", "input": {}},
                                {"type": "text", "text": "assistant final"},
                            ],
                        },
                    },
                ],
            )
            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            stats = json.loads((output / "stats.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["file_errors"], 0)
            d = json.loads(next((output / "digests").glob("*.json")).read_text())
            self.assertEqual(d["final_assistant_text"], "assistant final")
            self.assertEqual(d["tool_counts"].get("Read"), 1)

    def test_pi_assistant_content_primitives_then_text(self) -> None:
        """Characterization: Pi assistant content non-objects ignored; text retained."""
        with tempfile.TemporaryDirectory(prefix="agent-session-pi-asst-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            _write_jsonl(
                project / "a.jsonl",
                [
                    {
                        "type": "message",
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {
                            "role": "user",
                            "content": [{"type": "text", "text": "hi"}],
                        },
                    },
                    {
                        "type": "message",
                        "timestamp": "2026-08-05T10:01:00Z",
                        "message": {
                            "role": "assistant",
                            "content": [
                                False,
                                {"type": "toolCall", "name": "bash"},
                                {"type": "text", "text": "pi final"},
                            ],
                        },
                    },
                ],
            )
            proc = run_distill(
                "--sessions-dir",
                f"pi:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            stats = json.loads((output / "stats.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["file_errors"], 0)
            d = json.loads(next((output / "digests").glob("*.json")).read_text())
            self.assertEqual(d["final_assistant_text"], "pi final")
            self.assertEqual(d["tool_counts"].get("bash"), 1)


class DistillNullLineTest(unittest.TestCase):
    def test_claude_top_level_null_is_file_error(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-null-cl-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            _write_jsonl(
                project / "null.jsonl",
                [
                    None,  # JSON null
                    {
                        "type": "user",
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {"role": "user", "content": "after null"},
                    },
                ],
            )
            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            stats = json.loads((output / "stats.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["digests"], 0)
            self.assertEqual(stats["file_errors"], 1)
            self.assertEqual(stats["malformed_lines"], 0)

    def test_pi_top_level_null_is_file_error(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-null-pi-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            _write_jsonl(
                project / "null.jsonl",
                [
                    None,
                    {
                        "type": "message",
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {
                            "role": "user",
                            "content": [{"type": "text", "text": "after null"}],
                        },
                    },
                ],
            )
            proc = run_distill(
                "--sessions-dir",
                f"pi:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            stats = json.loads((output / "stats.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["digests"], 0)
            self.assertEqual(stats["file_errors"], 1)


class DistillNonObjectLineTest(unittest.TestCase):
    def test_json_array_line_ignored_not_file_error(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-arrline-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            _write_jsonl(
                project / "mix.jsonl",
                [
                    [],  # valid JSON array line — ignored by type checks
                    {
                        "type": "user",
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {"role": "user", "content": "after array"},
                    },
                    {
                        "type": "assistant",
                        "timestamp": "2026-08-05T10:01:00Z",
                        "message": {
                            "model": "m",
                            "content": [{"type": "text", "text": "ok"}],
                        },
                    },
                ],
            )
            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            stats = json.loads((output / "stats.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["digests"], 1)
            self.assertEqual(stats["file_errors"], 0)
            self.assertEqual(stats["malformed_lines"], 0)
            self.assertEqual(stats["parse_errors"], 0)
            d = json.loads(next((output / "digests").glob("*.json")).read_text())
            self.assertEqual(d["user_prompts"][0]["text"], "after array")


class DistillUtf8ReplaceTest(unittest.TestCase):
    def test_invalid_utf8_in_content_decodes_to_fffd(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-utf8-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            # Valid JSON structure with raw 0xff inside a JSON string (UTF-8 decoding → U+FFFD)
            raw = (
                b'{"type":"user","timestamp":"2026-08-05T10:00:00Z",'
                b'"message":{"role":"user","content":"a\xffb"}}\n'
                b'{"type":"assistant","timestamp":"2026-08-05T10:01:00Z",'
                b'"message":{"model":"m","content":[{"type":"text","text":"ok"}]}}\n'
            )
            (project / "badutf.jsonl").write_bytes(raw)
            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            stats = json.loads((output / "stats.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["digests"], 1)
            self.assertEqual(stats["file_errors"], 0)
            d = json.loads(next((output / "digests").glob("*.json")).read_text(encoding="utf-8"))
            self.assertEqual(d["user_prompts"][0]["text"], "a\ufffdb")


class DistillStrictJsonTest(unittest.TestCase):
    def test_nan_line_is_malformed_not_a_digest(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-nan-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            # Valid-looking JSONL with JS-illegal NaN token
            (project / "nan.jsonl").write_text(
                '{"type":"user","timestamp":"2026-08-05T10:00:00Z",'
                '"message":{"role":"user","content":"x"},"score":NaN}\n',
                encoding="utf-8",
            )
            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            stats = json.loads((output / "stats.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["malformed_lines"], 1)
            self.assertEqual(stats["digests"], 0)
            self.assertEqual(list((output / "digests").glob("*.json")), [])


class DistillOptionalTsTest(unittest.TestCase):
    def test_by_project_omits_first_last_without_timestamps(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-nots-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            _write_jsonl(
                project / "nots.jsonl",
                [
                    {
                        "type": "user",
                        "message": {"role": "user", "content": "No clock here."},
                    },
                    {
                        "type": "assistant",
                        "message": {
                            "model": "m",
                            "content": [{"type": "text", "text": "ok"}],
                        },
                    },
                ],
            )
            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            stats = json.loads((output / "stats.json").read_text(encoding="utf-8"))
            bp = stats["by_project"]["claude/p"]
            self.assertNotIn("first", bp)
            self.assertNotIn("last", bp)
            # raw file must not contain null first/last for this project
            raw = (output / "stats.json").read_text(encoding="utf-8")
            self.assertNotRegex(raw, r'"first"\s*:\s*null')
            self.assertNotRegex(raw, r'"last"\s*:\s*null')


class DistillLoneSurrogateTest(unittest.TestCase):
    def test_json_lone_surrogate_escape_produces_digest(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-surr-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            # Legal JSON with lone high-surrogate escape (JS JSON.parse accepts)
            (project / "surr.jsonl").write_text(
                '{"type":"user","timestamp":"2026-08-05T10:00:00Z",'
                '"message":{"role":"user","content":"\\ud800"}}\n'
                '{"type":"assistant","timestamp":"2026-08-05T10:01:00Z",'
                '"message":{"model":"m","content":[{"type":"text","text":"ok"}]}}\n',
                encoding="utf-8",
            )
            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            stats = json.loads((output / "stats.json").read_text(encoding="utf-8"))
            self.assertEqual(stats["digests"], 1)
            self.assertEqual(stats["file_errors"], 0)
            dig_path = next((output / "digests").glob("*.json"))
            raw = dig_path.read_text(encoding="utf-8")
            d = json.loads(raw)
            self.assertEqual(d["user_prompts"][0]["full_len"], 1)
            self.assertEqual(d["user_prompts"][0]["text"], "\ud800")


class DistillUtf16LenTest(unittest.TestCase):
    def test_emoji_prompt_uses_utf16_full_len_and_truncates(self) -> None:
        # 2100 emoji: JS full_len=4200, truncates at MAX_PROMPT=2200 code units
        # exact: prefix max-400=1800 units = 900 emoji; suffix 300 units = 150 emoji;
        # marker uses n-(max-100)=4200-2100=2100
        emoji = "\U0001f600"
        text = emoji * 2100
        expected = (
            emoji * 900
            + "\n…[+2100 chars]…\n"
            + emoji * 150
        )
        with tempfile.TemporaryDirectory(prefix="agent-session-utf16-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            _write_jsonl(
                project / "emoji.jsonl",
                [
                    {
                        "type": "user",
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {"role": "user", "content": text},
                    },
                    {
                        "type": "assistant",
                        "timestamp": "2026-08-05T10:01:00Z",
                        "message": {
                            "model": "m",
                            "content": [{"type": "text", "text": "done"}],
                        },
                    },
                ],
            )
            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            d = json.loads(next((output / "digests").glob("*.json")).read_text())
            self.assertEqual(d["user_prompts"][0]["full_len"], 4200)
            self.assertEqual(d["user_prompts"][0]["text"], expected)

    def test_truncate_prefix_may_split_surrogate_pair(self) -> None:
        # "x" + many emoji so 1800-unit prefix ends on high half of a pair
        emoji = "\U0001f600"  # 2 UTF-16 units
        # need total > 2200 units. Prefix length = 1800 units.
        # start with 1 ASCII (1 unit) then emoji: unit 1800 is high surrogate of an emoji
        text = "x" + emoji * 2000  # 1 + 4000 = 4001 units > 2200
        with tempfile.TemporaryDirectory(prefix="agent-session-split-") as root:
            root_p = Path(root)
            project = root_p / "corpus" / "p"
            output = root_p / "output"
            project.mkdir(parents=True)
            _write_jsonl(
                project / "split.jsonl",
                [
                    {
                        "type": "user",
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {"role": "user", "content": text},
                    },
                    {
                        "type": "assistant",
                        "timestamp": "2026-08-05T10:01:00Z",
                        "message": {
                            "model": "m",
                            "content": [{"type": "text", "text": "ok"}],
                        },
                    },
                ],
            )
            proc = run_distill(
                "--sessions-dir",
                f"claude:{root_p / 'corpus'}",
                "--out-dir",
                str(output),
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            dig_path = next((output / "digests").glob("*.json"))
            raw = dig_path.read_text(encoding="utf-8")
            d = json.loads(raw)
            # prefix ends with lone high surrogate U+D83D (start of 😀)
            trunc = d["user_prompts"][0]["text"]
            # before ellipsis marker
            prefix = trunc.split("\n…[+", 1)[0]
            self.assertEqual(ord(prefix[-1]), 0xD83D)
            # file must re-escape as \\ud83d
            self.assertIn("\\ud83d", raw.lower())


if __name__ == "__main__":
    unittest.main()
