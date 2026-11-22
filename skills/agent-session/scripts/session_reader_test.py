import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import quote


SCRIPT = Path(__file__).with_name("session_reader.py")


class SessionReaderCliTest(unittest.TestCase):
    def run_reader(self, home: Path, *args: str) -> dict:
        env = os.environ.copy()
        env["HOME"] = str(home)
        env["CLAUDE_CONFIG_DIR"] = str(home / ".claude")
        env["CODEX_HOME"] = str(home / ".codex")
        env["GROK_HOME"] = str(home / ".grok")
        env["PI_CODING_AGENT_DIR"] = str(home / ".pi" / "agent")
        env["XDG_CONFIG_HOME"] = str(home / ".config")
        env["XDG_DATA_HOME"] = str(home / ".local" / "share")
        env.pop("OPENCODE_DB", None)
        env.pop("PI_CODING_AGENT_SESSION_DIR", None)
        result = subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            check=False,
            capture_output=True,
            env=env,
            text=True,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        return json.loads(result.stdout)

    def test_grok_show_returns_latest_completed_reply(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            session = (
                home
                / ".grok"
                / "sessions"
                / quote(cwd, safe="")
                / "storage-session"
            )
            session.mkdir(parents=True)
            (session / "summary.json").write_text(
                json.dumps(
                    {
                        "generated_title": "Audit session",
                        "session_summary": "Review agent output",
                        "updated_at": "2026-08-05T10:00:00Z",
                        "info": {"cwd": cwd, "id": "grok-session"},
                    }
                )
            )
            records = [
                {
                    "timestamp": 1,
                    "params": {
                        "update": {
                            "sessionUpdate": "user_message_chunk",
                            "content": {"type": "text", "text": "Audit this change."},
                            "_meta": {"promptIndex": 0},
                        }
                    },
                },
                {
                    "timestamp": 2,
                    "params": {
                        "_meta": {"promptId": "prompt-1"},
                        "update": {
                            "sessionUpdate": "agent_message_chunk",
                            "content": {"type": "text", "text": "One "},
                        }
                    },
                },
                {
                    "timestamp": 3,
                    "params": {
                        "_meta": {"promptId": "prompt-1"},
                        "update": {
                            "sessionUpdate": "agent_message_chunk",
                            "content": {"type": "text", "text": "finding."},
                        }
                    },
                },
                {
                    "timestamp": 4,
                    "params": {
                        "update": {
                            "sessionUpdate": "turn_completed",
                            "prompt_id": "prompt-1",
                            "stop_reason": "end_turn",
                        }
                    },
                },
            ]
            (session / "updates.jsonl").write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "grok",
                "show",
                "grok-session",
                "--cwd",
                cwd,
                "--view",
                "session",
                "--json",
            )

            self.assertEqual("grok", result["source"])
            self.assertEqual("grok-session", result["session_id"])
            self.assertEqual("id", result["selected_by"])
            self.assertEqual("completed", result["completeness"])
            self.assertEqual("Audit this change.", result["request"])
            self.assertEqual("One finding.", result["reply"])
            self.assertEqual([], result["warnings"])
            self.assertEqual(
                [("user", "Audit this change."), ("assistant", "One finding.")],
                [(turn["role"], turn["text"]) for turn in result["turns"]],
            )
            self.assertEqual("completed", result["turns"][-1]["completeness"])

            matched = self.run_reader(
                home,
                "grok",
                "show",
                "Audit session",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )
            self.assertEqual("match", matched["selected_by"])
            self.assertEqual("grok-session", matched["session_id"])

    def test_grok_latest_does_not_fall_back_from_cancelled_session(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            project = home / ".grok" / "sessions" / quote(cwd, safe="")

            old_session = project / "old-session"
            old_session.mkdir(parents=True)
            (old_session / "summary.json").write_text(
                json.dumps(
                    {
                        "id": "old-session",
                        "updated_at": "2026-08-05T09:00:00Z",
                        "info": {"cwd": cwd},
                    }
                )
            )
            (old_session / "updates.jsonl").write_text(
                json.dumps(
                    {
                        "timestamp": 1,
                        "params": {
                            "update": {
                                "sessionUpdate": "turn_completed",
                                "prompt_id": "old-prompt",
                                "stop_reason": "end_turn",
                            }
                        },
                    }
                )
                + "\n"
            )

            latest_session = project / "latest-session"
            latest_session.mkdir()
            (latest_session / "summary.json").write_text(
                json.dumps(
                    {
                        "id": "latest-session",
                        "updated_at": "2026-08-05T10:00:00Z",
                        "info": {"cwd": cwd},
                    }
                )
            )
            records = [
                {
                    "timestamp": 2,
                    "params": {
                        "update": {
                            "sessionUpdate": "user_message_chunk",
                            "content": {"type": "text", "text": "Latest request."},
                            "_meta": {"promptId": "latest-prompt"},
                        }
                    },
                },
                {
                    "timestamp": 3,
                    "params": {
                        "update": {
                            "sessionUpdate": "agent_message_chunk",
                            "content": {"type": "text", "text": "Partial answer."},
                            "_meta": {"promptId": "latest-prompt"},
                        }
                    },
                },
                {
                    "timestamp": 4,
                    "params": {
                        "update": {
                            "sessionUpdate": "turn_completed",
                            "prompt_id": "latest-prompt",
                            "stop_reason": "cancelled",
                        }
                    },
                },
            ]
            (latest_session / "updates.jsonl").write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "grok",
                "show",
                "latest",
                "--cwd",
                cwd,
                "--view",
                "session",
                "--json",
            )

            self.assertEqual("latest-session", result["session_id"])
            self.assertEqual("partial", result["completeness"])
            self.assertEqual("Latest request.", result["request"])
            self.assertEqual("Partial answer.", result["reply"])
            self.assertEqual(["turn_cancelled"], result["warnings"])

    def test_grok_list_orders_sessions_by_updated_time(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            project = home / ".grok" / "sessions" / quote(cwd, safe="")
            for session_id, updated_at in (
                ("older", "2026-08-05T09:00:00Z"),
                ("newer", "2026-08-05T10:00:00Z"),
                ("invalid-time", "zzzz"),
            ):
                session = project / session_id
                session.mkdir(parents=True)
                (session / "summary.json").write_text(
                    json.dumps(
                        {
                            "id": session_id,
                            "updated_at": updated_at,
                            "info": {"cwd": cwd},
                        }
                    )
                )

            result = self.run_reader(
                home,
                "grok",
                "list",
                "--cwd",
                cwd,
                "--json",
            )

            self.assertEqual("grok", result["source"])
            self.assertEqual(cwd, result["cwd"])
            self.assertEqual(
                ["newer", "older", "invalid-time"],
                [session["session_id"] for session in result["sessions"]],
            )

    def test_grok_non_finite_updated_time_does_not_hide_valid_session(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            project = home / ".grok" / "sessions" / quote(cwd, safe="")
            for session_id, updated_at in (
                ("valid-session", "2026-08-05T10:00:00Z"),
                ("bad-session", 1e309),
            ):
                session = project / session_id
                session.mkdir(parents=True)
                (session / "summary.json").write_text(
                    json.dumps(
                        {
                            "id": session_id,
                            "updated_at": updated_at,
                            "info": {"cwd": cwd},
                        }
                    )
                )

            env = os.environ.copy()
            env["HOME"] = str(home)
            env["GROK_HOME"] = str(home / ".grok")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "grok",
                    "list",
                    "--cwd",
                    cwd,
                    "--json",
                ],
                check=False,
                capture_output=True,
                env=env,
                text=True,
            )

            self.assertEqual(0, result.returncode, result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(
                ["valid-session"],
                [session["session_id"] for session in payload["sessions"]],
            )
            self.assertEqual([], payload["warnings"])

    def test_grok_explicit_path_works_without_native_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            session = home / "exports" / "grok-export"
            session.mkdir(parents=True)
            (session / "summary.json").write_text(
                json.dumps({"info": {"id": "grok-export", "cwd": cwd}})
            )
            records = [
                {
                    "params": {
                        "_meta": {"promptId": "prompt-1"},
                        "update": {
                            "sessionUpdate": "agent_message_chunk",
                            "content": {"type": "text", "text": "Exported reply."},
                        },
                    }
                },
                {
                    "params": {
                        "update": {
                            "sessionUpdate": "turn_completed",
                            "prompt_id": "prompt-1",
                            "stop_reason": "end_turn",
                        }
                    }
                },
            ]
            transcript = session / "updates.jsonl"
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "grok",
                "show",
                str(transcript),
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("path", result["selected_by"])
            self.assertEqual("Exported reply.", result["reply"])

    def test_grok_malformed_live_tail_returns_partial_candidate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            session = (
                home
                / ".grok"
                / "sessions"
                / quote(cwd, safe="")
                / "grok-live"
            )
            session.mkdir(parents=True)
            (session / "summary.json").write_text(
                json.dumps(
                    {
                        "id": "grok-live",
                        "updated_at": "2026-08-05T10:00:00Z",
                        "info": {"cwd": cwd},
                    }
                )
            )
            records = [
                {
                    "params": {
                        "update": {
                            "sessionUpdate": "user_message_chunk",
                            "content": {"type": "text", "text": "Live request."},
                            "_meta": {"promptId": "live-prompt"},
                        }
                    }
                },
                {
                    "params": {
                        "update": {
                            "sessionUpdate": "agent_message_chunk",
                            "content": {"type": "text", "text": "Live candidate."},
                            "_meta": {"promptId": "live-prompt"},
                        }
                    }
                },
            ]
            (session / "updates.jsonl").write_text(
                "".join(json.dumps(record) + "\n" for record in records) + '{"broken"'
            )

            result = self.run_reader(
                home,
                "grok",
                "show",
                "grok-live",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("partial", result["completeness"])
            self.assertEqual("Live request.", result["request"])
            self.assertEqual("Live candidate.", result["reply"])
            self.assertEqual(["malformed_tail", "turn_incomplete"], result["warnings"])

    def test_grok_newer_active_round_is_not_replaced_by_old_completion(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            session = (
                home / ".grok" / "sessions" / quote(cwd, safe="") / "grok-active"
            )
            session.mkdir(parents=True)
            (session / "summary.json").write_text(
                json.dumps(
                    {
                        "id": "grok-active",
                        "updated_at": "2026-08-05T10:00:00Z",
                        "info": {"cwd": cwd},
                    }
                )
            )
            records = [
                {
                    "params": {
                        "update": {
                            "sessionUpdate": "user_message_chunk",
                            "content": {"type": "text", "text": "Old request."},
                            "_meta": {"promptIndex": 0},
                        }
                    }
                },
                {
                    "params": {
                        "_meta": {"promptId": "prompt-old"},
                        "update": {
                            "sessionUpdate": "agent_message_chunk",
                            "content": {"type": "text", "text": "Old answer."},
                        },
                    }
                },
                {
                    "params": {
                        "update": {
                            "sessionUpdate": "turn_completed",
                            "prompt_id": "prompt-old",
                            "stop_reason": "end_turn",
                        }
                    }
                },
                {
                    "params": {
                        "update": {
                            "sessionUpdate": "user_message_chunk",
                            "content": {"type": "text", "text": "New request."},
                            "_meta": {"promptIndex": 1},
                        }
                    }
                },
                {
                    "params": {
                        "_meta": {"promptId": "prompt-active"},
                        "update": {
                            "sessionUpdate": "agent_message_chunk",
                            "content": {"type": "text", "text": "Working draft."},
                        },
                    }
                },
            ]
            (session / "updates.jsonl").write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "grok",
                "show",
                "grok-active",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("partial", result["completeness"])
            self.assertEqual("New request.", result["request"])
            self.assertEqual("Working draft.", result["reply"])
            self.assertEqual(["turn_incomplete"], result["warnings"])

            records.append(
                {
                    "params": {
                        "_meta": {"promptId": "prompt-latest"},
                        "update": {
                            "sessionUpdate": "user_message_chunk",
                            "content": {
                                "type": "text",
                                "text": "Newest request only.",
                            },
                        },
                    }
                }
            )
            (session / "updates.jsonl").write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )
            trailing_user = self.run_reader(
                home,
                "grok",
                "show",
                "grok-active",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )
            self.assertEqual("unknown", trailing_user["completeness"])
            self.assertEqual("Newest request only.", trailing_user["request"])
            self.assertEqual("", trailing_user["reply"])
            self.assertEqual(["turn_incomplete"], trailing_user["warnings"])

    def test_grok_deduplicates_promptless_and_prompt_tagged_user_chunks(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            session = (
                home / ".grok" / "sessions" / quote(cwd, safe="") / "grok-paired"
            )
            session.mkdir(parents=True)
            (session / "summary.json").write_text(
                json.dumps(
                    {
                        "id": "grok-paired",
                        "updated_at": "2026-08-05T10:00:00Z",
                        "info": {"cwd": cwd},
                    }
                )
            )
            records = [
                {
                    "params": {
                        "update": {
                            "sessionUpdate": "user_message_chunk",
                            "content": {"type": "text", "text": "Paired request."},
                            "_meta": {"promptIndex": 0},
                        }
                    }
                },
                {
                    "params": {
                        "_meta": {"promptId": "prompt-paired"},
                        "update": {
                            "sessionUpdate": "user_message_chunk",
                            "content": {"type": "text", "text": "Paired request."},
                        },
                    }
                },
                {
                    "params": {
                        "_meta": {"promptId": "prompt-paired"},
                        "update": {
                            "sessionUpdate": "agent_message_chunk",
                            "content": {"type": "text", "text": "Paired answer."},
                        },
                    }
                },
                {
                    "params": {
                        "update": {
                            "sessionUpdate": "turn_completed",
                            "prompt_id": "prompt-paired",
                            "stop_reason": "end_turn",
                        }
                    }
                },
            ]
            transcript = session / "updates.jsonl"
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            completed = self.run_reader(
                home,
                "grok",
                "show",
                "grok-paired",
                "--cwd",
                cwd,
                "--view",
                "session",
                "--json",
            )

            self.assertEqual("completed", completed["completeness"])
            self.assertEqual("Paired request.", completed["request"])
            self.assertEqual("Paired answer.", completed["reply"])
            self.assertEqual(
                [("user", "Paired request."), ("assistant", "Paired answer.")],
                [(turn["role"], turn["text"]) for turn in completed["turns"]],
            )

            records.extend(
                [
                    {
                        "params": {
                            "update": {
                                "sessionUpdate": "user_message_chunk",
                                "content": {
                                    "type": "text",
                                    "text": "Trailing request.",
                                },
                                "_meta": {"promptIndex": 1},
                            }
                        }
                    },
                    {
                        "params": {
                            "_meta": {"promptId": "prompt-trailing"},
                            "update": {
                                "sessionUpdate": "user_message_chunk",
                                "content": {
                                    "type": "text",
                                    "text": "Trailing request.",
                                },
                            },
                        }
                    },
                ]
            )
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            trailing = self.run_reader(
                home,
                "grok",
                "show",
                "grok-paired",
                "--cwd",
                cwd,
                "--view",
                "session",
                "--json",
            )

            self.assertEqual("unknown", trailing["completeness"])
            self.assertEqual("Trailing request.", trailing["request"])
            self.assertEqual("", trailing["reply"])
            self.assertEqual(["turn_incomplete"], trailing["warnings"])
            self.assertEqual(
                1,
                sum(
                    turn["role"] == "user"
                    and turn["text"] == "Trailing request."
                    for turn in trailing["turns"]
                ),
            )

    def test_claude_show_uses_end_turn_and_skips_tool_results(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home
                / ".claude"
                / "projects"
                / "-work-project"
                / "claude-session.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {
                    "type": "user",
                    "uuid": "command-wrapper",
                    "parentUuid": None,
                    "cwd": cwd,
                    "message": {
                        "role": "user",
                        "content": "<command-name>/review</command-name>",
                    },
                },
                {
                    "type": "user",
                    "uuid": "user-1",
                    "parentUuid": "command-wrapper",
                    "cwd": cwd,
                    "timestamp": "2026-08-05T10:00:00Z",
                    "message": {"role": "user", "content": "Explain this."},
                },
                {
                    "type": "system",
                    "uuid": "system-1",
                    "parentUuid": "user-1",
                    "cwd": cwd,
                    "timestamp": "2026-08-05T10:00:00.500Z",
                },
                {
                    "type": "assistant",
                    "uuid": "assistant-tool",
                    "parentUuid": "system-1",
                    "cwd": cwd,
                    "timestamp": "2026-08-05T10:00:01Z",
                    "message": {
                        "id": "message-tool",
                        "role": "assistant",
                        "content": [{"type": "tool_use", "name": "Read"}],
                        "stop_reason": "tool_use",
                    },
                },
                {
                    "type": "user",
                    "uuid": "tool-result",
                    "parentUuid": "assistant-tool",
                    "cwd": cwd,
                    "timestamp": "2026-08-05T10:00:02Z",
                    "message": {
                        "role": "user",
                        "content": [{"type": "tool_result", "content": "data"}],
                    },
                },
                {
                    "type": "user",
                    "uuid": "compact-summary",
                    "parentUuid": "tool-result",
                    "cwd": cwd,
                    "isCompactSummary": True,
                    "message": {
                        "role": "user",
                        "content": "Generated compact instructions.",
                    },
                },
                {
                    "type": "attachment",
                    "uuid": "attachment-1",
                    "parentUuid": "compact-summary",
                    "cwd": cwd,
                    "timestamp": "2026-08-05T10:00:02.500Z",
                },
                {
                    "type": "assistant",
                    "uuid": "assistant-final",
                    "parentUuid": "attachment-1",
                    "cwd": cwd,
                    "timestamp": "2026-08-05T10:00:03Z",
                    "message": {
                        "id": "message-final",
                        "role": "assistant",
                        "content": [{"type": "text", "text": "Claude answer."}],
                        "stop_reason": "end_turn",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "claude",
                "show",
                "claude-session",
                "--cwd",
                cwd,
                "--view",
                "session",
                "--json",
            )

            self.assertEqual("claude", result["source"])
            self.assertEqual("claude-session", result["session_id"])
            self.assertEqual("id", result["selected_by"])
            self.assertEqual("completed", result["completeness"])
            self.assertEqual("Explain this.", result["request"])
            self.assertEqual("Claude answer.", result["reply"])
            self.assertEqual([], result["warnings"])
            self.assertEqual(
                [("user", "Explain this."), ("assistant", "Claude answer.")],
                [(turn["role"], turn["text"]) for turn in result["turns"]],
            )

            matched = self.run_reader(
                home,
                "claude",
                "show",
                "Explain this",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )
            self.assertEqual("match", matched["selected_by"])
            self.assertEqual("claude-session", matched["session_id"])

    def test_claude_user_only_round_is_returned_as_incomplete(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home
                / ".claude"
                / "projects"
                / "-work-project"
                / "claude-user-only.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            transcript.write_text(
                json.dumps(
                    {
                        "type": "user",
                        "uuid": "user-only",
                        "parentUuid": None,
                        "cwd": cwd,
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {
                            "role": "user",
                            "content": "Claude request only.",
                        },
                    }
                )
                + "\n"
            )

            result = self.run_reader(
                home,
                "claude",
                "show",
                "claude-user-only",
                "--cwd",
                cwd,
                "--view",
                "session",
                "--json",
            )

            self.assertEqual("unknown", result["completeness"])
            self.assertEqual("Claude request only.", result["request"])
            self.assertEqual("", result["reply"])
            self.assertEqual(["turn_incomplete:missing"], result["warnings"])
            self.assertEqual(
                [("user", "Claude request only.")],
                [(turn["role"], turn["text"]) for turn in result["turns"]],
            )

    def test_claude_list_returns_current_cwd_sessions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home / ".claude" / "projects" / "-work-project" / "claude-list.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            transcript.write_text(
                json.dumps(
                    {
                        "type": "user",
                        "uuid": "user-1",
                        "parentUuid": None,
                        "cwd": cwd,
                        "timestamp": "2026-08-05T10:00:00Z",
                        "message": {"role": "user", "content": "Request."},
                    }
                )
                + "\n"
            )
            result = self.run_reader(
                home, "claude", "list", "--cwd", cwd, "--json"
            )

            self.assertEqual("claude", result["source"])
            self.assertEqual(["claude-list"], [s["session_id"] for s in result["sessions"]])
            self.assertEqual([], result["warnings"])

    def test_claude_stored_symlink_cwd_matches_resolved_cli_cwd(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            real_cwd = home / "real-project"
            real_cwd.mkdir()
            cwd_alias = home / "project-alias"
            cwd_alias.symlink_to(real_cwd, target_is_directory=True)
            transcript = (
                home
                / ".claude"
                / "projects"
                / "-project-alias"
                / "claude-symlink-cwd.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            transcript.write_text(
                json.dumps(
                    {
                        "type": "user",
                        "uuid": "user-1",
                        "parentUuid": None,
                        "cwd": str(cwd_alias),
                        "message": {"role": "user", "content": "Alias request."},
                    }
                )
                + "\n"
            )

            result = self.run_reader(
                home,
                "claude",
                "list",
                "--cwd",
                str(cwd_alias),
                "--json",
            )

            self.assertEqual(
                ["claude-symlink-cwd"],
                [session["session_id"] for session in result["sessions"]],
            )

    def test_deeply_nested_json_does_not_block_valid_session_discovery(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            project = home / ".claude" / "projects" / "-work-project"
            project.mkdir(parents=True)
            (project / "bad.jsonl").write_text(
                '{"nested":' + "[" * 10000 + "0" + "]" * 10000 + "}\n"
            )
            (project / "valid.jsonl").write_text(
                json.dumps(
                    {
                        "type": "user",
                        "uuid": "valid-user",
                        "parentUuid": None,
                        "cwd": cwd,
                        "message": {"role": "user", "content": "Request."},
                    }
                )
                + "\n"
            )

            result = self.run_reader(
                home, "claude", "list", "--cwd", cwd, "--json"
            )

            self.assertEqual(
                ["valid"], [session["session_id"] for session in result["sessions"]]
            )

    def test_claude_explicit_path_works_without_native_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = home / "exports" / "claude-export.jsonl"
            transcript.parent.mkdir()
            records = [
                {
                    "type": "user",
                    "uuid": "user-1",
                    "parentUuid": None,
                    "cwd": cwd,
                    "message": {"role": "user", "content": "Exported request."},
                },
                {
                    "type": "assistant",
                    "uuid": "assistant-1",
                    "parentUuid": "user-1",
                    "cwd": cwd,
                    "message": {
                        "id": "message-1",
                        "role": "assistant",
                        "content": [{"type": "text", "text": "Exported reply."}],
                        "stop_reason": "end_turn",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "claude",
                "show",
                str(transcript),
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("path", result["selected_by"])
            self.assertEqual("Exported reply.", result["reply"])

    def test_claude_incomplete_tool_round_is_unknown(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home / ".claude" / "projects" / "-work-project" / "claude-active.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {
                    "type": "user",
                    "uuid": "user-1",
                    "parentUuid": None,
                    "cwd": cwd,
                    "message": {"role": "user", "content": "Keep working."},
                },
                {
                    "type": "assistant",
                    "uuid": "assistant-1",
                    "parentUuid": "user-1",
                    "cwd": cwd,
                    "message": {
                        "id": "message-1",
                        "role": "assistant",
                        "content": [{"type": "text", "text": "Still checking."}],
                        "stop_reason": "tool_use",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "claude",
                "show",
                "claude-active",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("unknown", result["completeness"])
            self.assertEqual("Keep working.", result["request"])
            self.assertEqual("Still checking.", result["reply"])
            self.assertEqual(["turn_incomplete:tool_use"], result["warnings"])

    def test_malformed_nested_record_returns_json_error_without_traceback(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home / ".claude" / "projects" / "-work-project" / "malformed.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            transcript.write_text(
                json.dumps(
                    {
                        "type": "assistant",
                        "uuid": "assistant-1",
                        "parentUuid": None,
                        "cwd": cwd,
                        "message": [],
                    }
                )
                + "\n"
            )
            env = os.environ.copy()
            env["HOME"] = str(home)
            env["CLAUDE_CONFIG_DIR"] = str(home / ".claude")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "claude",
                    "show",
                    "malformed",
                    "--cwd",
                    cwd,
                    "--json",
                ],
                check=False,
                capture_output=True,
                env=env,
                text=True,
            )

            self.assertEqual(1, result.returncode)
            self.assertNotIn("Traceback", result.stderr)
            self.assertIn("error", json.loads(result.stderr))

    def test_auto_discovery_does_not_follow_symlink_outside_store(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            outside = home / "outside.jsonl"
            outside.write_text(
                json.dumps(
                    {
                        "type": "assistant",
                        "uuid": "assistant-1",
                        "parentUuid": None,
                        "cwd": cwd,
                        "message": {
                            "id": "message-1",
                            "role": "assistant",
                            "content": [{"type": "text", "text": "Private text."}],
                            "stop_reason": "end_turn",
                        },
                    }
                )
                + "\n"
            )
            project = home / ".claude" / "projects" / "-work-project"
            project.mkdir(parents=True)
            (project / "linked.jsonl").symlink_to(outside)
            env = os.environ.copy()
            env["HOME"] = str(home)
            env["CLAUDE_CONFIG_DIR"] = str(home / ".claude")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "claude",
                    "list",
                    "--cwd",
                    cwd,
                    "--json",
                ],
                check=False,
                capture_output=True,
                env=env,
                text=True,
            )

            self.assertEqual(1, result.returncode)
            self.assertNotIn("Private text.", result.stdout + result.stderr)
            self.assertIn("no claude session found", result.stderr)

    def test_claude_newer_truncated_round_is_not_replaced_by_old_completion(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home / ".claude" / "projects" / "-work-project" / "claude-latest.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {
                    "type": "user",
                    "uuid": "user-old",
                    "parentUuid": None,
                    "cwd": cwd,
                    "message": {"role": "user", "content": "Old request."},
                },
                {
                    "type": "assistant",
                    "uuid": "assistant-old",
                    "parentUuid": "user-old",
                    "cwd": cwd,
                    "message": {
                        "id": "message-old",
                        "role": "assistant",
                        "content": [{"type": "text", "text": "Old answer."}],
                        "stop_reason": "end_turn",
                    },
                },
                {
                    "type": "user",
                    "uuid": "user-new",
                    "parentUuid": "assistant-old",
                    "cwd": cwd,
                    "message": {"role": "user", "content": "New request."},
                },
                {
                    "type": "assistant",
                    "uuid": "assistant-new",
                    "parentUuid": "user-new",
                    "cwd": cwd,
                    "message": {
                        "id": "message-new",
                        "role": "assistant",
                        "content": [{"type": "text", "text": "New truncated reply."}],
                        "stop_reason": "max_tokens",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "claude",
                "show",
                "claude-latest",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("partial", result["completeness"])
            self.assertEqual("New request.", result["request"])
            self.assertEqual("New truncated reply.", result["reply"])
            self.assertEqual(["turn_incomplete:max_tokens"], result["warnings"])

    def test_codex_show_uses_task_complete_reply(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home
                / ".codex"
                / "sessions"
                / "2026"
                / "08"
                / "05"
                / "rollout-2026-08-05T10-00-00-codex-session.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {
                    "timestamp": "2026-08-05T10:00:00Z",
                    "type": "session_meta",
                    "payload": {
                        "id": "codex-session",
                        "cwd": cwd,
                        "source": "cli",
                    },
                },
                {
                    "timestamp": "2026-08-05T10:00:01Z",
                    "type": "event_msg",
                    "payload": {"type": "task_started", "turn_id": "turn-1"},
                },
                {
                    "timestamp": "2026-08-05T10:00:02Z",
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "user",
                        "content": [
                            {
                                "type": "input_text",
                                "text": "<environment_context>generated</environment_context>",
                            }
                        ],
                        "internal_chat_message_metadata_passthrough": {
                            "turn_id": "turn-1"
                        },
                    },
                },
                {
                    "timestamp": "2026-08-05T10:00:02.100Z",
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "user",
                        "content": [{"type": "input_text", "text": "Review this."}],
                        "internal_chat_message_metadata_passthrough": {
                            "turn_id": "turn-1"
                        },
                    },
                },
                {
                    "timestamp": "2026-08-05T10:00:02.200Z",
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "user",
                        "content": [
                            {
                                "type": "input_text",
                                "text": "<skill name=\"review\">stored instructions</skill>",
                            }
                        ],
                        "internal_chat_message_metadata_passthrough": {
                            "turn_id": "turn-1"
                        },
                    },
                },
                {
                    "timestamp": "2026-08-05T10:00:03Z",
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "assistant",
                        "phase": "final_answer",
                        "content": [
                            {"type": "output_text", "text": "Codex answer."}
                        ],
                        "internal_chat_message_metadata_passthrough": {
                            "turn_id": "turn-1"
                        },
                    },
                },
                {
                    "timestamp": "2026-08-05T10:00:04Z",
                    "type": "event_msg",
                    "payload": {
                        "type": "task_complete",
                        "turn_id": "turn-1",
                        "last_agent_message": "Codex answer.",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "codex",
                "show",
                "codex-session",
                "--cwd",
                cwd,
                "--view",
                "session",
                "--json",
            )

            self.assertEqual("codex", result["source"])
            self.assertEqual("codex-session", result["session_id"])
            self.assertEqual("id", result["selected_by"])
            self.assertEqual("completed", result["completeness"])
            self.assertEqual("Review this.", result["request"])
            self.assertEqual("Codex answer.", result["reply"])
            self.assertEqual([], result["warnings"])
            self.assertEqual(
                [("user", "Review this."), ("assistant", "Codex answer.")],
                [(turn["role"], turn["text"]) for turn in result["turns"]],
            )

            matched = self.run_reader(
                home,
                "codex",
                "show",
                "Review this",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )
            self.assertEqual("match", matched["selected_by"])
            self.assertEqual("codex-session", matched["session_id"])

    def test_codex_internal_wrappers_do_not_pollute_title_request_or_turns(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home
                / ".codex"
                / "sessions"
                / "2026"
                / "08"
                / "05"
                / "rollout-codex-wrappers.jsonl"
            )
            transcript.parent.mkdir(parents=True)

            def user_message(text: str) -> dict:
                return {
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "user",
                        "content": [{"type": "input_text", "text": text}],
                        "internal_chat_message_metadata_passthrough": {
                            "turn_id": "turn-wrappers"
                        },
                    },
                }

            records = [
                {
                    "type": "session_meta",
                    "payload": {
                        "id": "codex-wrappers",
                        "cwd": cwd,
                        "source": "cli",
                    },
                },
                {
                    "type": "event_msg",
                    "payload": {
                        "type": "task_started",
                        "turn_id": "turn-wrappers",
                    },
                },
                user_message(
                    '<codex_internal_context source="generated">hidden</codex_internal_context>'
                ),
                user_message("Keep only this request."),
                user_message("<turn_aborted>generated retry marker</turn_aborted>"),
                {
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "assistant",
                        "phase": "final_answer",
                        "content": [
                            {"type": "output_text", "text": "Clean answer."}
                        ],
                        "internal_chat_message_metadata_passthrough": {
                            "turn_id": "turn-wrappers"
                        },
                    },
                },
                {
                    "type": "event_msg",
                    "payload": {
                        "type": "task_complete",
                        "turn_id": "turn-wrappers",
                        "last_agent_message": "Clean answer.",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "codex",
                "show",
                "Keep only this request.",
                "--cwd",
                cwd,
                "--view",
                "session",
                "--json",
            )

            self.assertEqual("match", result["selected_by"])
            self.assertEqual("Keep only this request.", result["request"])
            self.assertEqual("Clean answer.", result["reply"])
            self.assertEqual(
                [("user", "Keep only this request."), ("assistant", "Clean answer.")],
                [(turn["role"], turn["text"]) for turn in result["turns"]],
            )

    def test_codex_newer_active_round_is_not_replaced_by_old_completion(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home
                / ".codex"
                / "sessions"
                / "2026"
                / "08"
                / "05"
                / "rollout-codex-active.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {
                    "type": "session_meta",
                    "payload": {"id": "codex-active", "cwd": cwd, "source": "cli"},
                },
                {
                    "type": "event_msg",
                    "payload": {"type": "task_started", "turn_id": "turn-old"},
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "assistant",
                        "content": [{"type": "output_text", "text": "Old answer."}],
                        "internal_chat_message_metadata_passthrough": {
                            "turn_id": "turn-old"
                        },
                    },
                },
                {
                    "type": "event_msg",
                    "payload": {
                        "type": "task_complete",
                        "turn_id": "turn-old",
                        "last_agent_message": "Old answer.",
                    },
                },
                {
                    "type": "event_msg",
                    "payload": {"type": "task_started", "turn_id": "turn-active"},
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "user",
                        "content": [{"type": "input_text", "text": "New request."}],
                        "internal_chat_message_metadata_passthrough": {
                            "turn_id": "turn-active"
                        },
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "assistant",
                        "content": [{"type": "output_text", "text": "Working draft."}],
                        "internal_chat_message_metadata_passthrough": {
                            "turn_id": "turn-active"
                        },
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "codex",
                "show",
                "codex-active",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("unknown", result["completeness"])
            self.assertEqual("New request.", result["request"])
            self.assertEqual("Working draft.", result["reply"])
            self.assertEqual(["turn_incomplete"], result["warnings"])

    def test_codex_list_returns_current_cwd_sessions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home
                / ".codex"
                / "sessions"
                / "2026"
                / "08"
                / "05"
                / "rollout-codex-list.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            transcript.write_text(
                json.dumps(
                    {
                        "type": "session_meta",
                        "payload": {"id": "codex-list", "cwd": cwd, "source": "cli"},
                    }
                )
                + "\n"
            )
            child = transcript.with_name("rollout-codex-child.jsonl")
            child.write_text(
                json.dumps(
                    {
                        "type": "session_meta",
                        "payload": {
                            "id": "codex-child",
                            "cwd": cwd,
                            "source": {"subagent": {"thread_spawn": {}}},
                            "parent_thread_id": "codex-list",
                        },
                    }
                )
                + "\n"
            )

            result = self.run_reader(
                home, "codex", "list", "--cwd", cwd, "--json"
            )

            self.assertEqual("codex", result["source"])
            self.assertEqual(["codex-list"], [s["session_id"] for s in result["sessions"]])
            self.assertEqual([], result["warnings"])

    def test_codex_explicit_path_works_without_native_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = home / "exports" / "codex-export.jsonl"
            transcript.parent.mkdir()
            records = [
                {
                    "type": "session_meta",
                    "payload": {"id": "codex-export", "cwd": cwd, "source": "cli"},
                },
                {
                    "type": "event_msg",
                    "payload": {"type": "task_started", "turn_id": "turn-1"},
                },
                {
                    "type": "event_msg",
                    "payload": {
                        "type": "task_complete",
                        "turn_id": "turn-1",
                        "last_agent_message": "Exported reply.",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "codex",
                "show",
                str(transcript),
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("path", result["selected_by"])
            self.assertEqual("Exported reply.", result["reply"])

    def test_codex_compressed_path_is_reported_as_unsupported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            transcript = home / "exports" / "codex.jsonl.zst"
            transcript.parent.mkdir()
            transcript.write_bytes(b"\x28\xb5\x2f\xfd")
            env = os.environ.copy()
            env["HOME"] = str(home)
            env["CODEX_HOME"] = str(home / ".codex")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "codex",
                    "show",
                    str(transcript),
                    "--cwd",
                    "/work/project",
                    "--json",
                ],
                check=False,
                capture_output=True,
                env=env,
                text=True,
            )

            self.assertEqual(1, result.returncode)
            self.assertIn("compressed codex sessions are unsupported", result.stderr)

    def test_codex_newer_compressed_session_does_not_silently_use_older_jsonl(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            sessions = home / ".codex" / "sessions" / "2026" / "08" / "05"
            sessions.mkdir(parents=True)
            transcript = sessions / "rollout-old-codex-session.jsonl"
            records = [
                {
                    "type": "session_meta",
                    "payload": {"id": "old-codex-session", "cwd": cwd, "source": "cli"},
                },
                {
                    "type": "event_msg",
                    "payload": {
                        "type": "task_complete",
                        "turn_id": "turn-1",
                        "last_agent_message": "Known reply.",
                    },
                },
            ]
            transcript.write_text("".join(json.dumps(record) + "\n" for record in records))
            compressed = sessions / "rollout-new-codex-session.jsonl.zst"
            compressed.write_bytes(b"\x28\xb5\x2f\xfd")
            os.utime(transcript, ns=(1_000_000_000, 1_000_000_000))
            os.utime(compressed, ns=(2_000_000_000, 2_000_000_000))

            inventory = self.run_reader(home, "codex", "list", "--cwd", cwd, "--json")
            self.assertEqual(
                ["old-codex-session"], [item["session_id"] for item in inventory["sessions"]]
            )
            self.assertEqual(["unsupported_compressed_sessions:1"], inventory["warnings"])
            selected = self.run_reader(
                home, "codex", "show", "old-codex-session", "--cwd", cwd, "--json"
            )
            self.assertEqual("id", selected["selected_by"])
            self.assertEqual("Known reply.", selected["reply"])

            env = os.environ.copy()
            env["HOME"] = str(home)
            env["CODEX_HOME"] = str(home / ".codex")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "codex",
                    "show",
                    "latest",
                    "--cwd",
                    cwd,
                    "--json",
                ],
                check=False,
                capture_output=True,
                env=env,
                text=True,
            )

            self.assertEqual(1, result.returncode, result.stdout)
            self.assertNotIn("Traceback", result.stderr)
            self.assertIn(
                "compressed codex sessions are unsupported",
                json.loads(result.stderr)["error"],
            )

    def test_codex_failed_task_returns_partial_candidate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home
                / ".codex"
                / "sessions"
                / "2026"
                / "08"
                / "05"
                / "rollout-codex-failed.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {
                    "type": "session_meta",
                    "payload": {"id": "codex-failed", "cwd": cwd, "source": "cli"},
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "user",
                        "content": [{"type": "input_text", "text": "Try this."}],
                        "internal_chat_message_metadata_passthrough": {
                            "turn_id": "turn-failed"
                        },
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "assistant",
                        "content": [{"type": "output_text", "text": "Partial Codex."}],
                        "internal_chat_message_metadata_passthrough": {
                            "turn_id": "turn-failed"
                        },
                    },
                },
                {
                    "timestamp": "2026-08-05T10:00:04Z",
                    "type": "event_msg",
                    "payload": {
                        "type": "task_complete",
                        "turn_id": "turn-failed",
                        "last_agent_message": None,
                        "error": "model error",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "codex",
                "show",
                "codex-failed",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("partial", result["completeness"])
            self.assertEqual("Try this.", result["request"])
            self.assertEqual("Partial Codex.", result["reply"])
            self.assertEqual(["task_failed"], result["warnings"])

    def test_codex_empty_success_marker_is_not_completed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home
                / ".codex"
                / "sessions"
                / "2026"
                / "08"
                / "05"
                / "rollout-codex-empty.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {
                    "type": "session_meta",
                    "payload": {"id": "codex-empty", "cwd": cwd, "source": "cli"},
                },
                {
                    "type": "event_msg",
                    "payload": {"type": "task_started", "turn_id": "turn-empty"},
                },
                {
                    "type": "event_msg",
                    "payload": {
                        "type": "task_complete",
                        "turn_id": "turn-empty",
                        "last_agent_message": "",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "codex",
                "show",
                "codex-empty",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("partial", result["completeness"])
            self.assertEqual("", result["reply"])
            self.assertEqual(["reply_missing"], result["warnings"])

    def test_codex_legacy_messages_follow_task_started_boundary(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home
                / ".codex"
                / "sessions"
                / "2026"
                / "08"
                / "05"
                / "rollout-codex-legacy.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {
                    "type": "session_meta",
                    "payload": {"id": "codex-legacy", "cwd": cwd, "source": "cli"},
                },
                {
                    "type": "event_msg",
                    "payload": {"type": "task_started", "turn_id": "legacy-turn"},
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "user",
                        "content": [{"type": "input_text", "text": "Legacy request."}],
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "assistant",
                        "content": [{"type": "output_text", "text": "Legacy answer."}],
                    },
                },
                {
                    "type": "event_msg",
                    "payload": {
                        "type": "task_complete",
                        "turn_id": "legacy-turn",
                        "last_agent_message": "Legacy answer.",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "codex",
                "show",
                "codex-legacy",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("completed", result["completeness"])
            self.assertEqual("Legacy request.", result["request"])
            self.assertEqual("Legacy answer.", result["reply"])

    def test_pi_show_follows_active_branch_to_stop(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home
                / ".pi"
                / "agent"
                / "sessions"
                / "--work-project--"
                / "2026-08-05T10-00-00_pi-session.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {
                    "type": "session",
                    "version": 3,
                    "id": "pi-session",
                    "timestamp": "2026-08-05T10:00:00Z",
                    "cwd": cwd,
                },
                {
                    "type": "message",
                    "id": "user-1",
                    "parentId": None,
                    "timestamp": "2026-08-05T10:00:01Z",
                    "message": {
                        "role": "user",
                        "content": [{"type": "text", "text": "Check this."}],
                    },
                },
                {
                    "type": "compaction",
                    "id": "compaction-1",
                    "parentId": "user-1",
                    "timestamp": "2026-08-05T10:00:01.500Z",
                    "summary": "Compacted context.",
                },
                {
                    "type": "message",
                    "id": "assistant-tool",
                    "parentId": "compaction-1",
                    "timestamp": "2026-08-05T10:00:02Z",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "toolCall", "name": "read"}],
                        "stopReason": "toolUse",
                    },
                },
                {
                    "type": "message",
                    "id": "tool-result",
                    "parentId": "assistant-tool",
                    "timestamp": "2026-08-05T10:00:03Z",
                    "message": {"role": "toolResult", "content": "data"},
                },
                {
                    "type": "message",
                    "id": "assistant-final",
                    "parentId": "tool-result",
                    "timestamp": "2026-08-05T10:00:04Z",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "text", "text": "Pi answer."}],
                        "stopReason": "stop",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "pi",
                "show",
                "pi-session",
                "--cwd",
                cwd,
                "--view",
                "session",
                "--json",
            )

            self.assertEqual("pi", result["source"])
            self.assertEqual("pi-session", result["session_id"])
            self.assertEqual("id", result["selected_by"])
            self.assertEqual("completed", result["completeness"])
            self.assertEqual("Check this.", result["request"])
            self.assertEqual("Pi answer.", result["reply"])
            self.assertEqual([], result["warnings"])
            self.assertEqual(
                [("user", "Check this."), ("assistant", "Pi answer.")],
                [(turn["role"], turn["text"]) for turn in result["turns"]],
            )

            matched = self.run_reader(
                home,
                "pi",
                "show",
                "Check this",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )
            self.assertEqual("match", matched["selected_by"])
            self.assertEqual("pi-session", matched["session_id"])

    def test_pi_user_only_round_is_returned_as_incomplete(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home
                / ".pi"
                / "agent"
                / "sessions"
                / "--work-project--"
                / "2026-08-05T10-00-00_pi-user-only.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {
                    "type": "session",
                    "version": 3,
                    "id": "pi-user-only",
                    "timestamp": "2026-08-05T10:00:00Z",
                    "cwd": cwd,
                },
                {
                    "type": "message",
                    "id": "user-only",
                    "parentId": None,
                    "timestamp": "2026-08-05T10:00:01Z",
                    "message": {
                        "role": "user",
                        "content": [{"type": "text", "text": "Pi request only."}],
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "pi",
                "show",
                "pi-user-only",
                "--cwd",
                cwd,
                "--view",
                "session",
                "--json",
            )

            self.assertEqual("unknown", result["completeness"])
            self.assertEqual("Pi request only.", result["request"])
            self.assertEqual("", result["reply"])
            self.assertEqual(["turn_incomplete:missing"], result["warnings"])
            self.assertEqual(
                [("user", "Pi request only.")],
                [(turn["role"], turn["text"]) for turn in result["turns"]],
            )

    def test_pi_list_returns_current_cwd_sessions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home
                / ".pi"
                / "agent"
                / "sessions"
                / "--work-project--"
                / "2026-08-05T10-00-00_pi-list.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            transcript.write_text(
                json.dumps(
                    {
                        "type": "session",
                        "version": 3,
                        "id": "pi-list",
                        "timestamp": "2026-08-05T10:00:00Z",
                        "cwd": cwd,
                    }
                )
                + "\n"
            )

            result = self.run_reader(home, "pi", "list", "--cwd", cwd, "--json")

            self.assertEqual("pi", result["source"])
            self.assertEqual(["pi-list"], [s["session_id"] for s in result["sessions"]])
            self.assertEqual([], result["warnings"])

    def test_pi_explicit_path_works_without_native_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = home / "exports" / "pi-export.jsonl"
            transcript.parent.mkdir()
            records = [
                {"type": "session", "id": "pi-export", "cwd": cwd},
                {
                    "type": "message",
                    "id": "user-1",
                    "parentId": None,
                    "message": {"role": "user", "content": "Exported request."},
                },
                {
                    "type": "message",
                    "id": "assistant-1",
                    "parentId": "user-1",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "text", "text": "Exported reply."}],
                        "stopReason": "stop",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "pi",
                "show",
                str(transcript),
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("path", result["selected_by"])
            self.assertEqual("Exported reply.", result["reply"])

    def test_pi_length_stop_returns_partial_candidate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home
                / ".pi"
                / "agent"
                / "sessions"
                / "--work-project--"
                / "2026-08-05T10-00-00_pi-length.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {"type": "session", "id": "pi-length", "cwd": cwd},
                {
                    "type": "message",
                    "id": "user-old",
                    "parentId": None,
                    "message": {"role": "user", "content": "Earlier request."},
                },
                {
                    "type": "message",
                    "id": "assistant-old",
                    "parentId": "user-old",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "text", "text": "Earlier complete reply."}],
                        "stopReason": "stop",
                    },
                },
                {
                    "type": "message",
                    "id": "user-1",
                    "parentId": "assistant-old",
                    "message": {"role": "user", "content": "Finish this."},
                },
                {
                    "type": "message",
                    "id": "assistant-1",
                    "parentId": "user-1",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "text", "text": "Truncated Pi."}],
                        "stopReason": "length",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "pi",
                "show",
                "pi-length",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("partial", result["completeness"])
            self.assertEqual("Finish this.", result["request"])
            self.assertEqual("Truncated Pi.", result["reply"])
            self.assertEqual(["turn_incomplete:length"], result["warnings"])

    def test_pi_newer_active_round_is_not_replaced_by_old_completion(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = (
                home
                / ".pi"
                / "agent"
                / "sessions"
                / "--work-project--"
                / "2026-08-05T10-00-00_pi-active.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {"type": "session", "id": "pi-active", "cwd": cwd},
                {
                    "type": "message",
                    "id": "user-old",
                    "parentId": None,
                    "message": {"role": "user", "content": "Old request."},
                },
                {
                    "type": "message",
                    "id": "assistant-old",
                    "parentId": "user-old",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "text", "text": "Old answer."}],
                        "stopReason": "stop",
                    },
                },
                {
                    "type": "message",
                    "id": "user-new",
                    "parentId": "assistant-old",
                    "message": {"role": "user", "content": "New request."},
                },
                {
                    "type": "message",
                    "id": "assistant-active",
                    "parentId": "user-new",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "text", "text": "Working draft."}],
                        "stopReason": "toolUse",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "pi",
                "show",
                "pi-active",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("unknown", result["completeness"])
            self.assertEqual("New request.", result["request"])
            self.assertEqual("Working draft.", result["reply"])
            self.assertEqual(["turn_incomplete:toolUse"], result["warnings"])

    def test_opencode_show_reads_completed_stop_from_sqlite(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            database_path = home / ".local" / "share" / "opencode" / "opencode.db"
            database_path.parent.mkdir(parents=True)
            with sqlite3.connect(database_path) as database:
                database.executescript(
                    """
                    CREATE TABLE session (
                        id TEXT PRIMARY KEY,
                        title TEXT,
                        directory TEXT NOT NULL,
                        parent_id TEXT,
                        time_created INTEGER NOT NULL,
                        time_updated INTEGER NOT NULL,
                        time_archived INTEGER
                    );
                    CREATE TABLE message (
                        id TEXT PRIMARY KEY,
                        session_id TEXT NOT NULL,
                        time_created INTEGER NOT NULL,
                        time_updated INTEGER NOT NULL,
                        data TEXT NOT NULL
                    );
                    CREATE TABLE part (
                        id TEXT PRIMARY KEY,
                        message_id TEXT NOT NULL,
                        session_id TEXT NOT NULL,
                        time_created INTEGER NOT NULL,
                        time_updated INTEGER NOT NULL,
                        data TEXT NOT NULL
                    );
                    """
                )
                database.execute(
                    "INSERT INTO session VALUES (?, ?, ?, NULL, ?, ?, NULL)",
                    ("opencode-session", "OpenCode topic", cwd, 1, 4),
                )
                database.execute(
                    "INSERT INTO message VALUES (?, ?, ?, ?, ?)",
                    (
                        "user-1",
                        "opencode-session",
                        1,
                        1,
                        json.dumps(
                            {
                                "id": "user-1",
                                "sessionID": "opencode-session",
                                "role": "user",
                                "time": {"created": 1},
                            }
                        ),
                    ),
                )
                database.execute(
                    "INSERT INTO message VALUES (?, ?, ?, ?, ?)",
                    (
                        "assistant-1",
                        "opencode-session",
                        2,
                        4,
                        json.dumps(
                            {
                                "id": "assistant-1",
                                "sessionID": "opencode-session",
                                "role": "assistant",
                                "parentID": "user-1",
                                "finish": "stop",
                                "time": {"created": 2, "completed": 4},
                            }
                        ),
                    ),
                )
                database.execute(
                    "INSERT INTO part VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        "part-user",
                        "user-1",
                        "opencode-session",
                        1,
                        1,
                        json.dumps(
                            {
                                "type": "text",
                                "text": "Explain OpenCode.",
                            }
                        ),
                    ),
                )
                database.execute(
                    "INSERT INTO part VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        "part-assistant",
                        "assistant-1",
                        "opencode-session",
                        3,
                        3,
                        json.dumps({"type": "text", "text": "OpenCode answer."}),
                    ),
                )

            result = self.run_reader(
                home,
                "opencode",
                "show",
                "opencode-session",
                "--cwd",
                cwd,
                "--view",
                "session",
                "--json",
            )

            self.assertEqual("opencode", result["source"])
            self.assertEqual("opencode-session", result["session_id"])
            self.assertEqual("id", result["selected_by"])
            self.assertEqual("completed", result["completeness"])
            self.assertEqual("Explain OpenCode.", result["request"])
            self.assertEqual("OpenCode answer.", result["reply"])
            self.assertEqual([], result["warnings"])
            self.assertEqual(
                [
                    ("user", "Explain OpenCode."),
                    ("assistant", "OpenCode answer."),
                ],
                [(turn["role"], turn["text"]) for turn in result["turns"]],
            )

            matched = self.run_reader(
                home,
                "opencode",
                "show",
                "OpenCode topic",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )
            self.assertEqual("match", matched["selected_by"])
            self.assertEqual("opencode-session", matched["session_id"])

            exported_database = home / "exports" / "opencode.db"
            exported_database.parent.mkdir()
            shutil.copy2(database_path, exported_database)
            database_path.unlink()
            selected_by_path = self.run_reader(
                home,
                "opencode",
                "show",
                str(exported_database),
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )
            self.assertEqual("path", selected_by_path["selected_by"])
            self.assertEqual("opencode-session", selected_by_path["session_id"])

    def test_opencode_list_returns_current_cwd_sessions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            database_path = home / ".local" / "share" / "opencode" / "opencode.db"
            database_path.parent.mkdir(parents=True)
            with sqlite3.connect(database_path) as database:
                database.execute(
                    """
                    CREATE TABLE session (
                        id TEXT PRIMARY KEY,
                        directory TEXT NOT NULL,
                        parent_id TEXT,
                        time_created INTEGER NOT NULL,
                        time_updated INTEGER NOT NULL,
                        time_archived INTEGER
                    )
                    """
                )
                database.execute(
                    "INSERT INTO session VALUES (?, ?, NULL, ?, ?, NULL)",
                    ("opencode-list", cwd, 1, 4),
                )

            result = self.run_reader(
                home, "opencode", "list", "--cwd", cwd, "--json"
            )

            self.assertEqual("opencode", result["source"])
            self.assertEqual(
                ["opencode-list"], [s["session_id"] for s in result["sessions"]]
            )
            self.assertEqual([], result["warnings"])

    def test_opencode_stored_symlink_cwd_matches_resolved_cli_cwd(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            real_cwd = home / "real-project"
            real_cwd.mkdir()
            cwd_alias = home / "project-alias"
            cwd_alias.symlink_to(real_cwd, target_is_directory=True)
            loop_a = home / "loop-a"
            loop_b = home / "loop-b"
            loop_a.symlink_to(loop_b)
            loop_b.symlink_to(loop_a)
            database_path = home / ".local" / "share" / "opencode" / "opencode.db"
            database_path.parent.mkdir(parents=True)
            with sqlite3.connect(database_path) as database:
                database.execute(
                    """
                    CREATE TABLE session (
                        id TEXT PRIMARY KEY, directory TEXT NOT NULL, parent_id TEXT,
                        time_created INTEGER, time_updated INTEGER, time_archived INTEGER
                    )
                    """
                )
                database.execute(
                    "INSERT INTO session VALUES (?, ?, NULL, 1, 2, NULL)",
                    ("opencode-alias", str(cwd_alias)),
                )
                database.execute(
                    "INSERT INTO session VALUES (?, ?, NULL, 1, 3, NULL)",
                    ("unrelated-loop", str(loop_a)),
                )

            result = self.run_reader(
                home,
                "opencode",
                "list",
                "--cwd",
                str(cwd_alias),
                "--json",
            )

            self.assertEqual(
                ["opencode-alias"],
                [session["session_id"] for session in result["sessions"]],
            )

    def test_opencode_length_finish_returns_partial_candidate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            database_path = home / ".local" / "share" / "opencode" / "opencode.db"
            database_path.parent.mkdir(parents=True)
            with sqlite3.connect(database_path) as database:
                database.executescript(
                    """
                    CREATE TABLE session (
                        id TEXT PRIMARY KEY, directory TEXT NOT NULL, parent_id TEXT,
                        time_created INTEGER NOT NULL, time_updated INTEGER NOT NULL,
                        time_archived INTEGER
                    );
                    CREATE TABLE message (
                        id TEXT PRIMARY KEY, session_id TEXT NOT NULL,
                        time_created INTEGER NOT NULL, time_updated INTEGER NOT NULL,
                        data TEXT NOT NULL
                    );
                    CREATE TABLE part (
                        id TEXT PRIMARY KEY, message_id TEXT NOT NULL,
                        session_id TEXT NOT NULL, time_created INTEGER NOT NULL,
                        time_updated INTEGER NOT NULL, data TEXT NOT NULL
                    );
                    """
                )
                database.execute(
                    "INSERT INTO session VALUES (?, ?, NULL, 1, 4, NULL)",
                    ("opencode-length", cwd),
                )
                database.execute(
                    "INSERT INTO message VALUES (?, ?, 1, 1, ?)",
                    (
                        "user-1",
                        "opencode-length",
                        json.dumps(
                            {
                                "id": "user-1",
                                "role": "user",
                                "time": {"created": 1},
                            }
                        ),
                    ),
                )
                database.execute(
                    "INSERT INTO message VALUES (?, ?, 2, 4, ?)",
                    (
                        "assistant-1",
                        "opencode-length",
                        json.dumps(
                            {
                                "id": "assistant-1",
                                "role": "assistant",
                                "parentID": "user-1",
                                "finish": "length",
                                "time": {"created": 2, "completed": 4},
                            }
                        ),
                    ),
                )
                database.execute(
                    "INSERT INTO part VALUES (?, ?, ?, 1, 1, ?)",
                    (
                        "part-user",
                        "user-1",
                        "opencode-length",
                        json.dumps({"type": "text", "text": "Continue."}),
                    ),
                )
                database.execute(
                    "INSERT INTO part VALUES (?, ?, ?, 3, 3, ?)",
                    (
                        "part-assistant",
                        "assistant-1",
                        "opencode-length",
                        json.dumps({"type": "text", "text": "Truncated OpenCode."}),
                    ),
                )

            result = self.run_reader(
                home,
                "opencode",
                "show",
                "opencode-length",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("partial", result["completeness"])
            self.assertEqual("Continue.", result["request"])
            self.assertEqual("Truncated OpenCode.", result["reply"])
            self.assertEqual(["turn_incomplete:length"], result["warnings"])

    def test_opencode_newer_active_round_is_not_replaced_by_old_completion(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            database_path = home / ".local" / "share" / "opencode" / "opencode.db"
            database_path.parent.mkdir(parents=True)
            with sqlite3.connect(database_path) as database:
                database.executescript(
                    """
                    CREATE TABLE session (
                        id TEXT PRIMARY KEY, directory TEXT NOT NULL, parent_id TEXT,
                        time_created INTEGER NOT NULL, time_updated INTEGER NOT NULL,
                        time_archived INTEGER
                    );
                    CREATE TABLE message (
                        id TEXT PRIMARY KEY, session_id TEXT NOT NULL,
                        time_created INTEGER NOT NULL, time_updated INTEGER NOT NULL,
                        data TEXT NOT NULL
                    );
                    CREATE TABLE part (
                        id TEXT PRIMARY KEY, message_id TEXT NOT NULL,
                        session_id TEXT NOT NULL, time_created INTEGER NOT NULL,
                        time_updated INTEGER NOT NULL, data TEXT NOT NULL
                    );
                    """
                )
                database.execute(
                    "INSERT INTO session VALUES (?, ?, NULL, 1, 8, NULL)",
                    ("opencode-active", cwd),
                )
                messages = [
                    ("user-old", 1, {"id": "user-old", "role": "user"}),
                    (
                        "assistant-old",
                        2,
                        {
                            "id": "assistant-old",
                            "role": "assistant",
                            "parentID": "user-old",
                            "finish": "stop",
                            "time": {"created": 2, "completed": 3},
                        },
                    ),
                    ("user-new", 4, {"id": "user-new", "role": "user"}),
                    (
                        "assistant-active",
                        5,
                        {
                            "id": "assistant-active",
                            "role": "assistant",
                            "parentID": "user-new",
                            "time": {"created": 5},
                        },
                    ),
                ]
                for message_id, created, data in messages:
                    database.execute(
                        "INSERT INTO message VALUES (?, ?, ?, ?, ?)",
                        (
                            message_id,
                            "opencode-active",
                            created,
                            created,
                            json.dumps(data),
                        ),
                    )
                parts = [
                    ("part-user-old", "user-old", 1, "Old request."),
                    ("part-assistant-old", "assistant-old", 2, "Old answer."),
                    ("part-user-new", "user-new", 4, "New request."),
                    ("part-assistant-active", "assistant-active", 5, "Working draft."),
                ]
                for part_id, message_id, created, value in parts:
                    database.execute(
                        "INSERT INTO part VALUES (?, ?, ?, ?, ?, ?)",
                        (
                            part_id,
                            message_id,
                            "opencode-active",
                            created,
                            created,
                            json.dumps({"type": "text", "text": value}),
                        ),
                    )

            result = self.run_reader(
                home,
                "opencode",
                "show",
                "opencode-active",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("unknown", result["completeness"])
            self.assertEqual("New request.", result["request"])
            self.assertEqual("Working draft.", result["reply"])
            self.assertEqual(["turn_incomplete:missing"], result["warnings"])

            with sqlite3.connect(database_path) as database:
                database.execute(
                    "INSERT INTO message VALUES (?, ?, ?, ?, ?)",
                    (
                        "user-latest",
                        "opencode-active",
                        6,
                        6,
                        json.dumps({"id": "user-latest", "role": "user"}),
                    ),
                )
                database.execute(
                    "INSERT INTO part VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        "part-user-latest",
                        "user-latest",
                        "opencode-active",
                        6,
                        6,
                        json.dumps({"type": "text", "text": "Newest request."}),
                    ),
                )

            trailing_user = self.run_reader(
                home,
                "opencode",
                "show",
                "opencode-active",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )
            self.assertEqual("unknown", trailing_user["completeness"])
            self.assertEqual("Newest request.", trailing_user["request"])
            self.assertEqual("", trailing_user["reply"])
            self.assertEqual(
                ["turn_incomplete:missing"], trailing_user["warnings"]
            )

    def test_opencode_compaction_and_synthetic_users_do_not_replace_real_round(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            database_path = home / ".local" / "share" / "opencode" / "opencode.db"
            database_path.parent.mkdir(parents=True)
            with sqlite3.connect(database_path) as database:
                database.executescript(
                    """
                    CREATE TABLE session (
                        id TEXT PRIMARY KEY, directory TEXT NOT NULL, parent_id TEXT,
                        time_created INTEGER NOT NULL, time_updated INTEGER NOT NULL,
                        time_archived INTEGER
                    );
                    CREATE TABLE message (
                        id TEXT PRIMARY KEY, session_id TEXT NOT NULL,
                        time_created INTEGER NOT NULL, time_updated INTEGER NOT NULL,
                        data TEXT NOT NULL
                    );
                    CREATE TABLE part (
                        id TEXT PRIMARY KEY, message_id TEXT NOT NULL,
                        session_id TEXT NOT NULL, time_created INTEGER NOT NULL,
                        time_updated INTEGER NOT NULL, data TEXT NOT NULL
                    );
                    """
                )
                database.execute(
                    "INSERT INTO session VALUES (?, ?, NULL, 1, 6, NULL)",
                    ("opencode-generated-tail", cwd),
                )
                messages = [
                    (
                        "user-real",
                        1,
                        {"id": "user-real", "role": "user", "time": {"created": 1}},
                    ),
                    (
                        "assistant-real",
                        2,
                        {
                            "id": "assistant-real",
                            "role": "assistant",
                            "parentID": "user-real",
                            "finish": "stop",
                            "time": {"created": 2, "completed": 3},
                        },
                    ),
                    (
                        "user-compaction",
                        4,
                        {
                            "id": "user-compaction",
                            "role": "user",
                            "summary": True,
                            "time": {"created": 4},
                        },
                    ),
                    (
                        "assistant-summary",
                        5,
                        {
                            "id": "assistant-summary",
                            "role": "assistant",
                            "parentID": "user-compaction",
                            "summary": True,
                            "finish": "stop",
                            "time": {"created": 5, "completed": 6},
                        },
                    ),
                ]
                for message_id, created, data in messages:
                    database.execute(
                        "INSERT INTO message VALUES (?, ?, ?, ?, ?)",
                        (
                            message_id,
                            "opencode-generated-tail",
                            created,
                            created,
                            json.dumps(data),
                        ),
                    )
                parts = [
                    ("part-user-real", "user-real", 1, "Real request.", False),
                    (
                        "part-assistant-real",
                        "assistant-real",
                        2,
                        "Real answer.",
                        False,
                    ),
                    (
                        "part-user-compaction",
                        "user-compaction",
                        4,
                        "Generated compaction request.",
                        True,
                    ),
                    (
                        "part-assistant-summary",
                        "assistant-summary",
                        5,
                        "Generated summary.",
                        True,
                    ),
                ]
                for part_id, message_id, created, value, synthetic in parts:
                    database.execute(
                        "INSERT INTO part VALUES (?, ?, ?, ?, ?, ?)",
                        (
                            part_id,
                            message_id,
                            "opencode-generated-tail",
                            created,
                            created,
                            json.dumps(
                                {
                                    "type": "text",
                                    "text": value,
                                    "synthetic": synthetic,
                                }
                            ),
                        ),
                    )

            after_compaction = self.run_reader(
                home,
                "opencode",
                "show",
                "opencode-generated-tail",
                "--cwd",
                cwd,
                "--view",
                "session",
                "--json",
            )

            self.assertEqual("completed", after_compaction["completeness"])
            self.assertEqual("Real request.", after_compaction["request"])
            self.assertEqual("Real answer.", after_compaction["reply"])
            self.assertEqual([], after_compaction["warnings"])
            self.assertEqual(
                [("user", "Real request."), ("assistant", "Real answer.")],
                [
                    (turn["role"], turn["text"])
                    for turn in after_compaction["turns"]
                ],
            )

            with sqlite3.connect(database_path) as database:
                database.execute(
                    "INSERT INTO message VALUES (?, ?, ?, ?, ?)",
                    (
                        "user-synthetic",
                        "opencode-generated-tail",
                        7,
                        7,
                        json.dumps(
                            {
                                "id": "user-synthetic",
                                "role": "user",
                                "time": {"created": 7},
                            }
                        ),
                    ),
                )
                database.execute(
                    "INSERT INTO part VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        "part-user-synthetic",
                        "user-synthetic",
                        "opencode-generated-tail",
                        7,
                        7,
                        json.dumps(
                            {
                                "type": "text",
                                "text": "Generated synthetic request.",
                                "synthetic": True,
                            }
                        ),
                    ),
                )

            after_synthetic = self.run_reader(
                home,
                "opencode",
                "show",
                "opencode-generated-tail",
                "--cwd",
                cwd,
                "--view",
                "session",
                "--json",
            )

            self.assertEqual("completed", after_synthetic["completeness"])
            self.assertEqual("Real request.", after_synthetic["request"])
            self.assertEqual("Real answer.", after_synthetic["reply"])
            self.assertEqual([], after_synthetic["warnings"])
            self.assertEqual(
                [("user", "Real request."), ("assistant", "Real answer.")],
                [(turn["role"], turn["text"]) for turn in after_synthetic["turns"]],
            )

    def test_terminal_stop_with_whitespace_only_reply_is_partial(self) -> None:
        cwd = "/work/project"

        with self.subTest(source="claude"), tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            transcript = (
                home / ".claude" / "projects" / "-work-project" / "whitespace.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {
                    "type": "user",
                    "uuid": "user-1",
                    "parentUuid": None,
                    "cwd": cwd,
                    "message": {"role": "user", "content": "Claude request."},
                },
                {
                    "type": "assistant",
                    "uuid": "assistant-1",
                    "parentUuid": "user-1",
                    "cwd": cwd,
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "text", "text": " \n\t"}],
                        "stop_reason": "end_turn",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "claude",
                "show",
                "whitespace",
                "--cwd",
                cwd,
                "--json",
            )
            self.assertEqual("partial", result["completeness"])
            self.assertEqual(["reply_missing"], result["warnings"])

        with self.subTest(source="pi"), tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            transcript = (
                home
                / ".pi"
                / "agent"
                / "sessions"
                / "--work-project--"
                / "2026-08-05T10-00-00_pi-whitespace.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {"type": "session", "id": "pi-whitespace", "cwd": cwd},
                {
                    "type": "message",
                    "id": "user-1",
                    "parentId": None,
                    "message": {"role": "user", "content": "Pi request."},
                },
                {
                    "type": "message",
                    "id": "assistant-1",
                    "parentId": "user-1",
                    "message": {
                        "role": "assistant",
                        "content": [{"type": "text", "text": " \n\t"}],
                        "stopReason": "stop",
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "pi",
                "show",
                "pi-whitespace",
                "--cwd",
                cwd,
                "--json",
            )
            self.assertEqual("partial", result["completeness"])
            self.assertEqual(["reply_missing"], result["warnings"])

        with self.subTest(source="grok"), tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            session = (
                home
                / ".grok"
                / "sessions"
                / quote(cwd, safe="")
                / "grok-whitespace"
            )
            session.mkdir(parents=True)
            (session / "summary.json").write_text(
                json.dumps(
                    {
                        "id": "grok-whitespace",
                        "updated_at": "2026-08-05T10:00:00Z",
                        "info": {"cwd": cwd},
                    }
                )
            )
            records = [
                {
                    "timestamp": 1,
                    "params": {
                        "_meta": {"promptId": "prompt-1"},
                        "update": {
                            "sessionUpdate": "user_message_chunk",
                            "content": {"type": "text", "text": "Grok request."},
                        },
                    },
                },
                {
                    "timestamp": 2,
                    "params": {
                        "_meta": {"promptId": "prompt-1"},
                        "update": {
                            "sessionUpdate": "agent_message_chunk",
                            "content": {"type": "text", "text": " \n\t"},
                        },
                    },
                },
                {
                    "timestamp": 3,
                    "params": {
                        "update": {
                            "sessionUpdate": "turn_completed",
                            "prompt_id": "prompt-1",
                            "stop_reason": "end_turn",
                        }
                    },
                },
            ]
            (session / "updates.jsonl").write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "grok",
                "show",
                "grok-whitespace",
                "--cwd",
                cwd,
                "--json",
            )
            self.assertEqual("partial", result["completeness"])
            self.assertEqual(["reply_missing"], result["warnings"])

        with self.subTest(source="opencode"), tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            database_path = home / ".local" / "share" / "opencode" / "opencode.db"
            database_path.parent.mkdir(parents=True)
            with sqlite3.connect(database_path) as database:
                database.executescript(
                    """
                    CREATE TABLE session (
                        id TEXT PRIMARY KEY, directory TEXT NOT NULL, parent_id TEXT,
                        time_created INTEGER NOT NULL, time_updated INTEGER NOT NULL,
                        time_archived INTEGER
                    );
                    CREATE TABLE message (
                        id TEXT PRIMARY KEY, session_id TEXT NOT NULL,
                        time_created INTEGER NOT NULL, time_updated INTEGER NOT NULL,
                        data TEXT NOT NULL
                    );
                    CREATE TABLE part (
                        id TEXT PRIMARY KEY, message_id TEXT NOT NULL,
                        session_id TEXT NOT NULL, time_created INTEGER NOT NULL,
                        time_updated INTEGER NOT NULL, data TEXT NOT NULL
                    );
                    """
                )
                database.execute(
                    "INSERT INTO session VALUES (?, ?, NULL, 1, 4, NULL)",
                    ("opencode-whitespace", cwd),
                )
                database.execute(
                    "INSERT INTO message VALUES (?, ?, 1, 1, ?)",
                    (
                        "user-1",
                        "opencode-whitespace",
                        json.dumps(
                            {"id": "user-1", "role": "user", "time": {"created": 1}}
                        ),
                    ),
                )
                database.execute(
                    "INSERT INTO message VALUES (?, ?, 2, 4, ?)",
                    (
                        "assistant-1",
                        "opencode-whitespace",
                        json.dumps(
                            {
                                "id": "assistant-1",
                                "role": "assistant",
                                "parentID": "user-1",
                                "finish": "stop",
                                "time": {"created": 2, "completed": 4},
                            }
                        ),
                    ),
                )
                database.execute(
                    "INSERT INTO part VALUES (?, ?, ?, 1, 1, ?)",
                    (
                        "part-user",
                        "user-1",
                        "opencode-whitespace",
                        json.dumps({"type": "text", "text": "OpenCode request."}),
                    ),
                )
                database.execute(
                    "INSERT INTO part VALUES (?, ?, ?, 3, 3, ?)",
                    (
                        "part-assistant",
                        "assistant-1",
                        "opencode-whitespace",
                        json.dumps({"type": "text", "text": " \n\t"}),
                    ),
                )

            result = self.run_reader(
                home,
                "opencode",
                "show",
                "opencode-whitespace",
                "--cwd",
                cwd,
                "--json",
            )
            self.assertEqual("partial", result["completeness"])
            self.assertEqual(["reply_missing"], result["warnings"])

    def test_cursor_cli_store_db_is_discovered_and_reads_role_tagged_json(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            session_id = "019fd0c0-e14a-73e2-a40d-e3df16c2f109"
            session_dir = (
                home
                / ".cursor"
                / "chats"
                / hashlib.md5(cwd.encode()).hexdigest()
                / session_id
            )
            session_dir.mkdir(parents=True)
            with sqlite3.connect(session_dir / "store.db") as database:
                database.execute("CREATE TABLE meta (key TEXT, value TEXT)")
                database.execute("CREATE TABLE blobs (id TEXT, data TEXT)")
                database.execute(
                    "INSERT INTO meta VALUES (?, ?)",
                    (
                        "metadata",
                        json.dumps(
                            {
                                "cwd": cwd,
                                "title": "Cursor CLI session",
                                "updatedAtMs": 10,
                            }
                        ),
                    ),
                )
                database.executemany(
                    "INSERT INTO blobs VALUES (?, ?)",
                    [
                        (
                            "z-user",
                            json.dumps(
                                {
                                    "role": "user",
                                    "content": [
                                        {"type": "text", "text": "CLI request."}
                                    ],
                                }
                            ),
                        ),
                        (
                            "a-assistant",
                            json.dumps(
                                {
                                    "role": "assistant",
                                    "content": [
                                        {"type": "text", "text": "CLI candidate."}
                                    ],
                                }
                            ),
                        ),
                    ],
                )

            result = self.run_reader(
                home,
                "cursor",
                "show",
                "latest",
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual(session_id, result["session_id"])
            self.assertEqual("CLI request.", result["request"])
            self.assertEqual("CLI candidate.", result["reply"])
            self.assertEqual("unknown", result["completeness"])
            self.assertIn("database_order_inferred", result["warnings"])

    def test_cursor_cli_hash_is_cwd_fallback_when_store_metadata_omits_cwd(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            session_id = "019fd0c0-e14a-73e2-a40d-e3df16c2f110"
            session_dir = (
                home
                / ".cursor"
                / "chats"
                / hashlib.md5(cwd.encode()).hexdigest()
                / session_id
            )
            session_dir.mkdir(parents=True)
            with sqlite3.connect(session_dir / "store.db") as database:
                database.execute("CREATE TABLE meta (key TEXT, value TEXT)")
                database.execute(
                    "INSERT INTO meta VALUES (?, ?)",
                    (
                        "metadata",
                        json.dumps({"title": "No cwd metadata", "updatedAtMs": 10}),
                    ),
                )

            result = self.run_reader(
                home, "cursor", "list", "--cwd", cwd, "--json"
            )

            self.assertEqual(
                [session_id],
                [session["session_id"] for session in result["sessions"]],
            )

    def test_cursor_show_returns_candidate_without_claiming_completion(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            session_id = "cursor-session"
            workspace = home / ".cursor" / "chats"
            import hashlib

            metadata_dir = workspace / hashlib.md5(cwd.encode()).hexdigest() / session_id
            metadata_dir.mkdir(parents=True)
            (metadata_dir / "meta.json").write_text(
                json.dumps(
                    {
                        "sessionId": session_id,
                        "cwd": cwd,
                        "title": "Cursor session",
                        "updatedAtMs": 4,
                    }
                )
            )
            transcript = (
                home
                / ".cursor"
                / "projects"
                / "fixture"
                / "agent-transcripts"
                / session_id
                / f"{session_id}.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {
                    "type": "message",
                    "id": "user-1",
                    "timestamp": 1,
                    "message": {
                        "role": "user",
                        "content": [{"type": "text", "text": "Check Cursor."}],
                    },
                },
                {
                    "type": "message",
                    "id": "assistant-1",
                    "parentId": "user-1",
                    "timestamp": 2,
                    "message": {
                        "role": "assistant",
                        "content": [
                            {"type": "tool_use", "name": "read"},
                            {"type": "text", "text": "Cursor candidate."},
                        ],
                    },
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "cursor",
                "show",
                session_id,
                "--cwd",
                cwd,
                "--view",
                "session",
                "--json",
            )

            self.assertEqual("cursor", result["source"])
            self.assertEqual(session_id, result["session_id"])
            self.assertEqual("id", result["selected_by"])
            self.assertEqual("unknown", result["completeness"])
            self.assertEqual("Check Cursor.", result["request"])
            self.assertEqual("Cursor candidate.", result["reply"])
            self.assertEqual(["completion_boundary_unavailable"], result["warnings"])
            self.assertEqual(
                [("user", "Check Cursor."), ("assistant", "Cursor candidate.")],
                [(turn["role"], turn["text"]) for turn in result["turns"]],
            )

            selected_by_path = self.run_reader(
                home,
                "cursor",
                "show",
                str(transcript),
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )
            self.assertEqual("path", selected_by_path["selected_by"])
            self.assertEqual(session_id, selected_by_path["session_id"])

    def test_cursor_trailing_user_is_not_replaced_by_old_assistant(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            session_id = "cursor-active"
            metadata_dir = (
                home
                / ".cursor"
                / "chats"
                / hashlib.md5(cwd.encode()).hexdigest()
                / session_id
            )
            metadata_dir.mkdir(parents=True)
            (metadata_dir / "meta.json").write_text(
                json.dumps(
                    {
                        "sessionId": session_id,
                        "cwd": cwd,
                        "updatedAtMs": 5,
                    }
                )
            )
            transcript = (
                home
                / ".cursor"
                / "projects"
                / "fixture"
                / "agent-transcripts"
                / session_id
                / f"{session_id}.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            records = [
                {"message": {"role": "user", "content": "Old request."}},
                {"message": {"role": "assistant", "content": "Old answer."}},
                {"message": {"role": "user", "content": "New request."}},
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "cursor",
                "show",
                session_id,
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("unknown", result["completeness"])
            self.assertEqual("New request.", result["request"])
            self.assertEqual("", result["reply"])
            self.assertEqual(
                ["turn_incomplete", "completion_boundary_unavailable"],
                result["warnings"],
            )

    def test_cursor_explicit_path_works_without_native_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = home / "exports" / "cursor-export.jsonl"
            transcript.parent.mkdir()
            records = [
                {"message": {"role": "user", "content": "Exported request."}},
                {"message": {"role": "assistant", "content": "Exported reply."}},
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "cursor",
                "show",
                str(transcript),
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual("path", result["selected_by"])
            self.assertEqual("cursor-export", result["session_id"])
            self.assertEqual("Exported reply.", result["reply"])
            self.assertEqual("unknown", result["completeness"])

    def test_cursor_transcript_filters_wrappers_and_unwraps_user_query(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            transcript = home / "exports" / "cursor-wrappers.jsonl"
            transcript.parent.mkdir()
            records = [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "<environment_context>private context</environment_context>",
                        }
                    ],
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "<user_instructions>generated rules</user_instructions>",
                        }
                    ],
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "<user_query>\nAudit this result.\n</user_query>",
                        }
                    ],
                },
                {
                    "role": "assistant",
                    "content": [
                        {"type": "text", "text": "Cursor audit candidate."}
                    ],
                },
            ]
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records)
            )

            result = self.run_reader(
                home,
                "cursor",
                "show",
                str(transcript),
                "--cwd",
                cwd,
                "--view",
                "session",
                "--json",
            )

            self.assertEqual("Audit this result.", result["request"])
            self.assertEqual("Cursor audit candidate.", result["reply"])
            self.assertEqual(
                [
                    ("user", "Audit this result."),
                    ("assistant", "Cursor audit candidate."),
                ],
                [(turn["role"], turn["text"]) for turn in result["turns"]],
            )

    def test_cursor_metadata_cannot_inject_a_transcript_glob(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            metadata_dir = (
                home
                / ".cursor"
                / "chats"
                / hashlib.md5(cwd.encode()).hexdigest()
                / "malicious"
            )
            metadata_dir.mkdir(parents=True)
            (metadata_dir / "meta.json").write_text(
                json.dumps({"sessionId": "*", "cwd": cwd, "updatedAtMs": 5})
            )
            transcript = (
                home
                / ".cursor"
                / "projects"
                / "fixture"
                / "agent-transcripts"
                / "real-session"
                / "real-session.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            transcript.write_text(
                json.dumps(
                    {"message": {"role": "assistant", "content": "Private text."}}
                )
                + "\n"
            )
            env = os.environ.copy()
            env["HOME"] = str(home)
            env["XDG_CONFIG_HOME"] = str(home / ".config")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "cursor",
                    "show",
                    "latest",
                    "--cwd",
                    cwd,
                    "--json",
                ],
                check=False,
                capture_output=True,
                env=env,
                text=True,
            )

            self.assertEqual(1, result.returncode)
            self.assertNotIn("Private text.", result.stdout + result.stderr)
            self.assertIn("no cursor session found", result.stderr)

    def test_cursor_metadata_cannot_redirect_outside_the_store(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            outside = home / "outside.jsonl"
            outside.write_text(
                json.dumps(
                    {"message": {"role": "assistant", "content": "Private text."}}
                )
                + "\n"
            )
            metadata_dir = (
                home
                / ".cursor"
                / "chats"
                / hashlib.md5(cwd.encode()).hexdigest()
                / "safe-session"
            )
            metadata_dir.mkdir(parents=True)
            (metadata_dir / "meta.json").write_text(
                json.dumps(
                    {
                        "sessionId": "safe-session",
                        "cwd": cwd,
                        "updatedAtMs": 5,
                        "transcriptPath": str(outside),
                    }
                )
            )
            env = os.environ.copy()
            env["HOME"] = str(home)
            env["XDG_CONFIG_HOME"] = str(home / ".config")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "cursor",
                    "show",
                    "latest",
                    "--cwd",
                    cwd,
                    "--json",
                ],
                check=False,
                capture_output=True,
                env=env,
                text=True,
            )

            self.assertEqual(1, result.returncode)
            self.assertNotIn("Private text.", result.stdout + result.stderr)
            self.assertIn("no cursor transcript found", result.stderr)

    def test_cursor_list_returns_current_cwd_sessions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            import hashlib

            home = Path(directory)
            cwd = "/work/project"
            metadata_dir = (
                home
                / ".cursor"
                / "chats"
                / hashlib.md5(cwd.encode()).hexdigest()
                / "cursor-list"
            )
            metadata_dir.mkdir(parents=True)
            (metadata_dir / "meta.json").write_text(
                json.dumps(
                    {
                        "sessionId": "cursor-list",
                        "cwd": cwd,
                        "updatedAtMs": 4,
                    }
                )
            )

            result = self.run_reader(
                home, "cursor", "list", "--cwd", cwd, "--json"
            )

            self.assertEqual("cursor", result["source"])
            self.assertEqual(["cursor-list"], [s["session_id"] for s in result["sessions"]])
            self.assertEqual([], result["warnings"])

    def test_cursor_desktop_sessions_with_the_same_timestamp_are_discoverable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            session_id = "cursor-desktop"
            database_path = (
                home
                / ".config"
                / "Cursor"
                / "User"
                / "globalStorage"
                / "state.vscdb"
            )
            database_path.parent.mkdir(parents=True)
            with sqlite3.connect(database_path) as database:
                database.execute(
                    """
                    CREATE TABLE composerHeaders (
                        composerId TEXT PRIMARY KEY,
                        lastUpdatedAt INTEGER,
                        isArchived INTEGER,
                        isSubagent INTEGER,
                        value TEXT
                    )
                    """
                )
                database.executemany(
                    "INSERT INTO composerHeaders VALUES (?, ?, 0, 0, ?)",
                    [
                        (item, 10, json.dumps({"cwd": cwd, "name": "Desktop candidate"}))
                        for item in ("cursor-another", session_id)
                    ],
                )
            transcript = (
                home
                / ".cursor"
                / "projects"
                / "fixture"
                / "agent-transcripts"
                / session_id
                / f"{session_id}.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            transcript.write_text(
                json.dumps(
                    {
                        "type": "message",
                        "message": {
                            "role": "user",
                            "content": [{"type": "text", "text": "Desktop request."}],
                        },
                    }
                )
                + "\n"
                + json.dumps(
                    {
                        "type": "message",
                        "message": {
                            "role": "assistant",
                            "content": [
                                {"type": "text", "text": "Desktop candidate."}
                            ],
                        },
                    }
                )
                + "\n"
            )

            inventory = self.run_reader(home, "cursor", "list", "--cwd", cwd, "--json")
            self.assertEqual(
                [session_id, "cursor-another"], [item["session_id"] for item in inventory["sessions"]]
            )
            latest = self.run_reader(home, "cursor", "show", "latest", "--cwd", cwd, "--json")
            self.assertEqual(session_id, latest["session_id"])

            result = self.run_reader(
                home,
                "cursor",
                "show",
                session_id,
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual(session_id, result["session_id"])
            self.assertEqual("Desktop request.", result["request"])
            self.assertEqual("Desktop candidate.", result["reply"])
            self.assertEqual("unknown", result["completeness"])

    def test_cursor_desktop_reads_nested_workspace_and_cursor_disk_kv(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            session_id = "cursor-desktop-native"
            database_path = (
                home
                / ".config"
                / "Cursor"
                / "User"
                / "globalStorage"
                / "state.vscdb"
            )
            database_path.parent.mkdir(parents=True)
            with sqlite3.connect(database_path) as database:
                database.execute(
                    """
                    CREATE TABLE composerHeaders (
                        composerId TEXT PRIMARY KEY,
                        lastUpdatedAt INTEGER,
                        isArchived INTEGER,
                        isSubagent INTEGER,
                        value TEXT
                    )
                    """
                )
                database.execute(
                    "CREATE TABLE cursorDiskKV (key TEXT PRIMARY KEY, value TEXT)"
                )
                database.execute(
                    "INSERT INTO composerHeaders VALUES (?, ?, 0, 0, ?)",
                    (
                        session_id,
                        20,
                        json.dumps(
                            {
                                "name": "Desktop native session",
                                "workspaceIdentifier": {
                                    "uri": {"fsPath": cwd}
                                },
                            }
                        ),
                    ),
                )
                database.executemany(
                    "INSERT INTO cursorDiskKV VALUES (?, ?)",
                    [
                        (
                            f"composerData:{session_id}",
                            json.dumps({"composerId": session_id}),
                        ),
                        (
                            f"bubbleId:{session_id}:z-user",
                            json.dumps(
                                {
                                    "role": "user",
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": "Desktop DB request.",
                                        }
                                    ],
                                }
                            ),
                        ),
                        (
                            f"bubbleId:{session_id}:a-assistant",
                            json.dumps(
                                {
                                    "role": "assistant",
                                    "content": [
                                        {
                                            "type": "text",
                                            "text": "Desktop DB candidate.",
                                        }
                                    ],
                                }
                            ),
                        ),
                    ],
                )

            result = self.run_reader(
                home,
                "cursor",
                "show",
                session_id,
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual(session_id, result["session_id"])
            self.assertEqual("Desktop DB request.", result["request"])
            self.assertEqual("Desktop DB candidate.", result["reply"])
            self.assertEqual("unknown", result["completeness"])
            self.assertIn("database_order_inferred", result["warnings"])

    def test_cursor_legacy_desktop_index_is_discovered(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"
            session_id = "cursor-legacy"
            database_path = (
                home
                / ".config"
                / "Cursor"
                / "User"
                / "globalStorage"
                / "state.vscdb"
            )
            database_path.parent.mkdir(parents=True)
            with sqlite3.connect(database_path) as database:
                database.execute(
                    "CREATE TABLE ItemTable (key TEXT PRIMARY KEY, value TEXT)"
                )
                database.execute(
                    "INSERT INTO ItemTable VALUES (?, ?)",
                    (
                        "composer.composerHeaders",
                        json.dumps(
                            {
                                "allComposers": [
                                    {
                                        "composerId": session_id,
                                        "name": "Legacy candidate",
                                        "lastUpdatedAt": 11,
                                        "workspaceIdentifier": cwd,
                                        "isArchived": False,
                                        "isSubagent": False,
                                    }
                                ]
                            }
                        ),
                    ),
                )
            transcript = (
                home
                / ".cursor"
                / "projects"
                / "fixture"
                / "agent-transcripts"
                / session_id
                / f"{session_id}.jsonl"
            )
            transcript.parent.mkdir(parents=True)
            transcript.write_text(
                json.dumps(
                    {
                        "message": {
                            "role": "user",
                            "content": [{"type": "text", "text": "Legacy request."}],
                        }
                    }
                )
                + "\n"
                + json.dumps(
                    {
                        "message": {
                            "role": "assistant",
                            "content": [
                                {"type": "text", "text": "Legacy candidate."}
                            ],
                        }
                    }
                )
                + "\n"
            )

            result = self.run_reader(
                home,
                "cursor",
                "show",
                session_id,
                "--cwd",
                cwd,
                "--view",
                "reply",
                "--json",
            )

            self.assertEqual(session_id, result["session_id"])
            self.assertEqual("Legacy request.", result["request"])
            self.assertEqual("Legacy candidate.", result["reply"])

    def test_completion_markers_require_a_non_whitespace_reply(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            cwd = "/work/project"

            claude = (
                home / ".claude" / "projects" / "-work-project" / "claude-blank.jsonl"
            )
            claude.parent.mkdir(parents=True)
            claude.write_text(
                "".join(
                    json.dumps(record) + "\n"
                    for record in (
                        {
                            "type": "user",
                            "uuid": "claude-user",
                            "parentUuid": None,
                            "cwd": cwd,
                            "message": {"role": "user", "content": "Request."},
                        },
                        {
                            "type": "assistant",
                            "uuid": "claude-assistant",
                            "parentUuid": "claude-user",
                            "message": {
                                "id": "claude-message",
                                "role": "assistant",
                                "stop_reason": "end_turn",
                                "content": [{"type": "text", "text": " \n"}],
                            },
                        },
                    )
                )
            )

            pi = (
                home
                / ".pi"
                / "agent"
                / "sessions"
                / "--work-project--"
                / "pi-blank.jsonl"
            )
            pi.parent.mkdir(parents=True)
            pi.write_text(
                "".join(
                    json.dumps(record) + "\n"
                    for record in (
                        {"type": "session", "id": "pi-blank", "cwd": cwd},
                        {
                            "type": "message",
                            "id": "pi-user",
                            "parentId": None,
                            "message": {
                                "role": "user",
                                "content": [{"type": "text", "text": "Request."}],
                            },
                        },
                        {
                            "type": "message",
                            "id": "pi-assistant",
                            "parentId": "pi-user",
                            "message": {
                                "role": "assistant",
                                "stopReason": "stop",
                                "content": [{"type": "text", "text": " \n"}],
                            },
                        },
                    )
                )
            )

            grok = (
                home
                / ".grok"
                / "sessions"
                / quote(cwd, safe="")
                / "grok-blank"
            )
            grok.mkdir(parents=True)
            (grok / "summary.json").write_text(
                json.dumps({"id": "grok-blank", "info": {"cwd": cwd}})
            )
            (grok / "updates.jsonl").write_text(
                "".join(
                    json.dumps(record) + "\n"
                    for record in (
                        {
                            "params": {
                                "update": {
                                    "sessionUpdate": "user_message_chunk",
                                    "content": {"type": "text", "text": "Request."},
                                }
                            }
                        },
                        {
                            "params": {
                                "_meta": {"promptId": "grok-prompt"},
                                "update": {
                                    "sessionUpdate": "agent_message_chunk",
                                    "content": {"type": "text", "text": " \n"},
                                },
                            }
                        },
                        {
                            "params": {
                                "update": {
                                    "sessionUpdate": "turn_completed",
                                    "prompt_id": "grok-prompt",
                                    "stop_reason": "end_turn",
                                }
                            }
                        },
                    )
                )
            )

            opencode = home / ".local" / "share" / "opencode" / "opencode.db"
            opencode.parent.mkdir(parents=True)
            with sqlite3.connect(opencode) as database:
                database.executescript(
                    """
                    CREATE TABLE session (
                        id TEXT PRIMARY KEY, directory TEXT NOT NULL, parent_id TEXT,
                        time_created INTEGER, time_updated INTEGER, time_archived INTEGER
                    );
                    CREATE TABLE message (
                        id TEXT PRIMARY KEY, session_id TEXT, time_created INTEGER,
                        time_updated INTEGER, data TEXT
                    );
                    CREATE TABLE part (
                        id TEXT PRIMARY KEY, message_id TEXT, session_id TEXT,
                        time_created INTEGER, time_updated INTEGER, data TEXT
                    );
                    """
                )
                database.execute(
                    "INSERT INTO session VALUES (?, ?, NULL, 1, 3, NULL)",
                    ("opencode-blank", cwd),
                )
                database.executemany(
                    "INSERT INTO message VALUES (?, ?, ?, ?, ?)",
                    [
                        (
                            "open-user",
                            "opencode-blank",
                            1,
                            1,
                            json.dumps({"id": "open-user", "role": "user"}),
                        ),
                        (
                            "open-assistant",
                            "opencode-blank",
                            2,
                            3,
                            json.dumps(
                                {
                                    "id": "open-assistant",
                                    "role": "assistant",
                                    "parentID": "open-user",
                                    "finish": "stop",
                                    "time": {"completed": 3},
                                }
                            ),
                        ),
                    ],
                )
                database.executemany(
                    "INSERT INTO part VALUES (?, ?, ?, ?, ?, ?)",
                    [
                        (
                            "open-user-part",
                            "open-user",
                            "opencode-blank",
                            1,
                            1,
                            json.dumps({"type": "text", "text": "Request."}),
                        ),
                        (
                            "open-assistant-part",
                            "open-assistant",
                            "opencode-blank",
                            2,
                            3,
                            json.dumps({"type": "text", "text": " \n"}),
                        ),
                    ],
                )

            for source, selector in (
                ("claude", "claude-blank"),
                ("pi", "pi-blank"),
                ("grok", "grok-blank"),
                ("opencode", "opencode-blank"),
            ):
                with self.subTest(source=source):
                    result = self.run_reader(
                        home,
                        source,
                        "show",
                        selector,
                        "--cwd",
                        cwd,
                        "--view",
                        "session",
                        "--json",
                    )
                    self.assertEqual("partial", result["completeness"])
                    self.assertEqual(["reply_missing"], result["warnings"])
                    self.assertEqual(
                        "partial",
                        [
                            turn["completeness"]
                            for turn in result["turns"]
                            if turn["role"] == "assistant"
                        ][-1],
                    )


if __name__ == "__main__":
    unittest.main()
