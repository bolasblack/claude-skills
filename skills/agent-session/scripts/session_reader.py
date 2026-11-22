#!/usr/bin/env python3
"""Read coding-agent sessions as inert JSON data."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "source",
        choices=("claude", "codex", "cursor", "grok", "opencode", "pi"),
    )
    parser.add_argument("command", choices=("list", "show"))
    parser.add_argument("selector", nargs="?", default="latest")
    parser.add_argument("--cwd", required=True)
    parser.add_argument("--view", choices=("reply", "session"), default="reply")
    parser.add_argument("--json", action="store_true")
    return parser.parse_args()


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text())
    except RecursionError as error:
        raise ValueError(f"JSON nesting is too deep: {path}") from error
    if not isinstance(value, dict):
        raise ValueError(f"expected a JSON object: {path}")
    return value


def read_jsonl(path: Path) -> tuple[list[dict[str, Any]], list[str]]:
    records: list[dict[str, Any]] = []
    issues: list[tuple[int, str]] = []
    last_nonempty = 0
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            last_nonempty = line_number
            try:
                value = json.loads(line)
            except (json.JSONDecodeError, RecursionError):
                issues.append((line_number, "malformed"))
                continue
            if isinstance(value, dict):
                records.append(value)
            else:
                issues.append((line_number, "non_object"))
    warnings = [
        "malformed_tail"
        if kind == "malformed" and line_number == last_nonempty
        else f"{kind}_record:{line_number}"
        for line_number, kind in issues
    ]
    return records, warnings


def first_jsonl_record(path: Path, predicate: Any) -> dict[str, Any] | None:
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except (json.JSONDecodeError, RecursionError):
                continue
            if isinstance(value, dict) and predicate(value):
                return value
    return None


def safe_discovered_file(path: Path, root: Path) -> bool:
    try:
        return (
            path.is_file()
            and not path.is_symlink()
            and path.resolve().is_relative_to(root.resolve())
        )
    except OSError:
        return False


def safe_path_component(value: Any) -> bool:
    return (
        isinstance(value, str)
        and value not in {"", ".", ".."}
        and Path(value).name == value
        and not any(character in value for character in "*?[]")
    )


def cwd_matches(stored: Any, requested: str) -> bool:
    if not isinstance(stored, str):
        return False
    try:
        return Path(stored).expanduser().resolve() == Path(requested).resolve()
    except (OSError, RuntimeError):
        return os.path.normpath(stored) == os.path.normpath(requested)


def grok_updated_ns(value: Any, fallback: int) -> int:
    if value is None or value == "":
        return fallback
    if isinstance(value, (int, float)):
        return int(value)
    if not isinstance(value, str):
        return -1
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return -1
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return int(parsed.timestamp() * 1_000_000_000)


def grok_sessions(cwd: str) -> list[tuple[int, int, str, Path, dict[str, Any]]]:
    root = Path(os.environ.get("GROK_HOME", "~/.grok")).expanduser() / "sessions"
    candidates: list[tuple[int, int, str, Path, dict[str, Any]]] = []
    for summary_path in root.glob("*/*/summary.json"):
        if not safe_discovered_file(summary_path, root):
            continue
        try:
            summary = load_json(summary_path)
        except (OSError, ValueError, json.JSONDecodeError):
            continue
        info = summary.get("info")
        if not isinstance(info, dict) or not cwd_matches(info.get("cwd"), cwd):
            continue
        modified = summary_path.stat().st_mtime_ns
        try:
            updated = grok_updated_ns(
                summary.get("updated_at") or summary.get("last_active_at"), modified
            )
        except (OSError, OverflowError):
            continue
        candidates.append(
            (updated, modified, str(summary_path), summary_path, summary)
        )
    if not candidates:
        raise ValueError(f"no grok session found for cwd: {cwd}")
    return sorted(candidates, reverse=True)


def grok_session_id(summary: dict[str, Any], session: Path) -> str:
    info = summary.get("info")
    nested_id = info.get("id") if isinstance(info, dict) else None
    return str(summary.get("id") or nested_id or session.name)


def grok_title(summary: dict[str, Any]) -> str:
    info = summary.get("info")
    return " ".join(
        str(value)
        for value in (
            summary.get("generated_title"),
            summary.get("session_summary"),
            summary.get("title"),
            info.get("title") if isinstance(info, dict) else None,
        )
        if value
    )


def select_grok_session(
    cwd: str, selector: str
) -> tuple[Path, dict[str, Any], str]:
    selected_path = Path(selector).expanduser()
    if selector != "latest" and selected_path.exists():
        session = selected_path if selected_path.is_dir() else selected_path.parent
        summary = load_json(session / "summary.json")
        info = summary.get("info")
        if not isinstance(info, dict) or not cwd_matches(info.get("cwd"), cwd):
            raise ValueError(f"grok session cwd does not match: {selector}")
        return session, summary, "path"
    candidates = grok_sessions(cwd)
    if selector == "latest":
        _, _, _, summary_path, summary = candidates[0]
        return summary_path.parent, summary, "latest"
    exact = [
        (summary_path.parent, summary)
        for _, _, _, summary_path, summary in candidates
        if grok_session_id(summary, summary_path.parent) == selector
    ]
    if exact:
        session, summary = exact[0]
        return session, summary, "id"
    matches = [
        (summary_path.parent, summary)
        for _, _, _, summary_path, summary in candidates
        if selector.casefold() in grok_title(summary).casefold()
    ]
    if len(matches) != 1:
        raise ValueError(f"grok selector matched {len(matches)} sessions: {selector}")
    session, summary = matches[0]
    return session, summary, "match"


def list_grok_sessions(cwd: str) -> dict[str, Any]:
    sessions = [
        {
            "session_id": grok_session_id(summary, summary_path.parent),
            "path": str(summary_path.parent / "updates.jsonl"),
            "updated_at": summary.get("updated_at")
            or summary.get("last_active_at")
            or updated,
        }
        for updated, _, _, summary_path, summary in grok_sessions(cwd)
    ]
    return {"source": "grok", "cwd": cwd, "sessions": sessions, "warnings": []}


def claude_sessions(cwd: str) -> list[tuple[int, str, Path]]:
    root = Path(os.environ.get("CLAUDE_CONFIG_DIR", "~/.claude")).expanduser()
    candidates: list[tuple[int, str, Path]] = []
    for transcript in (root / "projects").glob("*/*.jsonl"):
        if not safe_discovered_file(transcript, root / "projects"):
            continue
        try:
            metadata = first_jsonl_record(
                transcript, lambda record: isinstance(record.get("cwd"), str)
            )
        except (OSError, ValueError):
            continue
        if metadata is not None and cwd_matches(metadata.get("cwd"), cwd):
            candidates.append((transcript.stat().st_mtime_ns, str(transcript), transcript))
    if not candidates:
        raise ValueError(f"no claude session found for cwd: {cwd}")
    return sorted(candidates, reverse=True)


def claude_title(transcript: Path) -> str | None:
    record = first_jsonl_record(
        transcript,
        lambda candidate: candidate.get("type") == "user"
        and bool(claude_user_text(candidate)),
    )
    if record is None:
        return None
    return claude_user_text(record) or None


def select_claude_session(cwd: str, selector: str) -> tuple[Path, str]:
    selected_path = Path(selector).expanduser()
    if selector != "latest" and selected_path.is_file():
        records, _ = read_jsonl(selected_path)
        belongs_to_cwd = any(cwd_matches(record.get("cwd"), cwd) for record in records)
        if not belongs_to_cwd:
            raise ValueError(f"claude session cwd does not match: {selector}")
        return selected_path, "path"
    candidates = claude_sessions(cwd)
    if selector == "latest":
        return candidates[0][-1], "latest"
    exact = [transcript for _, _, transcript in candidates if transcript.stem == selector]
    if exact:
        return exact[0], "id"
    matches: list[Path] = []
    for _, _, transcript in candidates:
        records, _ = read_jsonl(transcript)
        summaries = [
            str(record.get("summary"))
            for record in records
            if record.get("type") == "summary"
            and record.get("summary")
        ]
        if selector.casefold() in " ".join(
            [transcript.stem, claude_title(transcript) or "", *summaries]
        ).casefold():
            matches.append(transcript)
    if len(matches) != 1:
        raise ValueError(f"claude selector matched {len(matches)} sessions: {selector}")
    return matches[0], "match"


def list_claude_sessions(cwd: str) -> dict[str, Any]:
    sessions = [
        {
            "session_id": transcript.stem,
            "path": str(transcript),
            "updated_at": updated,
        }
        for updated, _, transcript in claude_sessions(cwd)
    ]
    return {"source": "claude", "cwd": cwd, "sessions": sessions, "warnings": []}


def text_blocks(content: Any, block_type: str) -> str:
    if isinstance(content, str):
        return content if block_type in {"text", "input_text", "output_text"} else ""
    if not isinstance(content, list):
        return ""
    return "".join(
        block.get("text", "")
        for block in content
        if isinstance(block, dict)
        and block.get("type") == block_type
        and isinstance(block.get("text"), str)
    )


GENERATED_USER_PREFIXES = (
    "<apps_instructions",
    "<collaboration_mode",
    "<codex_internal_context",
    "<command-args",
    "<command-message",
    "<command-name",
    "<environment_context",
    "<ide_opened_file",
    "<local-command-stdout",
    "<permissions instructions",
    "<plugins_instructions",
    "<recommended_plugins",
    "<skill",
    "<skills_instructions",
    "<subagent_notification",
    "<system-reminder",
    "<task-notification",
    "<turn_aborted",
    "<user_instructions",
)


def clean_user_text(text: str, *, unwrap_user_query: bool = False) -> str:
    value = text.strip()
    if unwrap_user_query and value.startswith("<user_query>"):
        end = value.rfind("</user_query>")
        if end >= 0:
            return value[len("<user_query>") : end].strip()
    if value.startswith(GENERATED_USER_PREFIXES):
        return ""
    if value.startswith("[Request interrupted by user"):
        end = value.find("]")
        return value[end + 1 :].strip() if end >= 0 else ""
    return text


def codex_user_text(payload: dict[str, Any]) -> str:
    return clean_user_text(text_blocks(payload.get("content"), "input_text"))


def claude_user_text(record: dict[str, Any]) -> str:
    if any(
        record.get(flag)
        for flag in (
            "isMeta",
            "isCompactSummary",
            "interruptedMessageId",
            "isVirtual",
        )
    ):
        return ""
    message = record.get("message")
    if not isinstance(message, dict):
        return ""
    return clean_user_text(text_blocks(message.get("content"), "text"))


def claude_reply(
    transcript: Path, cwd: str, selected_by: str = "latest"
) -> dict[str, Any]:
    records, parse_warnings = read_jsonl(transcript)
    nodes = {
        record["uuid"]: record
        for record in records
        if isinstance(record.get("uuid"), str)
        and not record.get("isSidechain")
    }
    if not any(record.get("type") in {"user", "assistant"} for record in nodes.values()):
        raise ValueError(f"no claude messages found in: {transcript}")
    leaf = next(
        record for record in reversed(records) if record.get("uuid") in nodes
    )
    chain: list[dict[str, Any]] = []
    current: dict[str, Any] | None = leaf
    seen: set[str] = set()
    while current is not None and current.get("uuid") not in seen:
        chain.append(current)
        seen.add(current["uuid"])
        current = nodes.get(current.get("parentUuid"))
    chain.reverse()

    selected_index = next(
        (
            index
            for index in range(len(chain) - 1, -1, -1)
            if chain[index].get("type") == "assistant"
        ),
        None,
    )
    if selected_index is None:
        selected_index = -1
        selected: dict[str, Any] = {}
    else:
        selected = chain[selected_index]
    message_id = selected.get("message", {}).get("id")
    reply = "".join(
        text_blocks(record.get("message", {}).get("content"), "text")
        for record in chain[: selected_index + 1]
        if record.get("type") == "assistant"
        and record.get("message", {}).get("id") == message_id
    )
    stop_reason = str(selected.get("message", {}).get("stop_reason") or "missing")
    if stop_reason == "end_turn" and reply.strip():
        completeness, warnings = "completed", []
    elif stop_reason in {"max_tokens", "model_context_window_exceeded"}:
        completeness, warnings = "partial", [f"turn_incomplete:{stop_reason}"]
    elif stop_reason == "end_turn":
        completeness, warnings = "partial", ["reply_missing"]
    else:
        completeness, warnings = "unknown", [f"turn_incomplete:{stop_reason}"]
    request = ""
    for record in reversed(chain[:selected_index]):
        if record.get("type") != "user":
            continue
        request = claude_user_text(record)
        if request:
            break
    for record in chain[selected_index + 1 :]:
        if record.get("type") != "user":
            continue
        newer_request = claude_user_text(record)
        if newer_request:
            request = newer_request
            reply = ""
            completeness = "unknown"
            warnings = ["turn_incomplete:missing"]
    if selected_index == -1 and not request:
        raise ValueError(f"no claude reply candidate found in: {transcript}")
    warnings = [*parse_warnings, *warnings]
    if parse_warnings and completeness == "completed":
        completeness = "partial"
    turns: list[dict[str, Any]] = []
    for record in chain:
        message = record.get("message", {})
        if record.get("type") == "user":
            text = claude_user_text(record)
            if text:
                turns.append({"role": "user", "text": text})
        elif record.get("type") == "assistant":
            text = text_blocks(message.get("content"), "text")
            if not text:
                continue
            stop = str(message.get("stop_reason") or "missing")
            state = (
                "completed" if stop == "end_turn" and text.strip()
                else "partial"
                if stop in {"end_turn", "max_tokens"}
                else "unknown"
            )
            if (
                turns
                and turns[-1].get("role") == "assistant"
                and turns[-1].get("message_id") == message.get("id")
            ):
                turns[-1]["text"] += text
                turns[-1]["completeness"] = (
                    "completed"
                    if stop == "end_turn" and turns[-1]["text"].strip()
                    else state
                )
            else:
                turns.append(
                    {
                        "role": "assistant",
                        "text": text,
                        "message_id": message.get("id"),
                        "completeness": state,
                    }
                )
    for turn in turns:
        turn.pop("message_id", None)
    return {
        "source": "claude",
        "session_id": transcript.stem,
        "path": str(transcript),
        "cwd": cwd,
        "selected_by": selected_by,
        "completed_at": selected.get("timestamp") if completeness == "completed" else None,
        "completeness": completeness,
        "request": request,
        "reply": reply,
        "turns": turns,
        "warnings": warnings,
    }


def codex_sessions(
    cwd: str,
) -> tuple[list[tuple[int, str, Path, dict[str, Any]]], list[Path]]:
    root = Path(os.environ.get("CODEX_HOME", "~/.codex")).expanduser()
    candidates: list[tuple[int, str, Path, dict[str, Any]]] = []
    for transcript in (root / "sessions").glob("**/*.jsonl"):
        if not safe_discovered_file(transcript, root / "sessions"):
            continue
        try:
            record = first_jsonl_record(
                transcript, lambda candidate: candidate.get("type") == "session_meta"
            )
            metadata = record.get("payload") if record is not None else None
        except (OSError, ValueError):
            continue
        source = metadata.get("source") if isinstance(metadata, dict) else None
        is_subagent = bool(
            isinstance(metadata, dict)
            and (
                metadata.get("parent_thread_id")
                or (isinstance(source, dict) and source.get("subagent") is not None)
            )
        )
        if (
            isinstance(metadata, dict)
            and cwd_matches(metadata.get("cwd"), cwd)
            and not is_subagent
        ):
            candidates.append(
                (transcript.stat().st_mtime_ns, str(transcript), transcript, metadata)
            )
    compressed = [
        path
        for path in (root / "sessions").glob("**/*.jsonl.zst")
        if safe_discovered_file(path, root / "sessions")
    ]
    if not candidates and not compressed:
        raise ValueError(f"no codex session found for cwd: {cwd}")
    return sorted(candidates, reverse=True), compressed


def codex_title(transcript: Path) -> str | None:
    record = first_jsonl_record(
        transcript,
        lambda candidate: candidate.get("type") == "response_item"
        and isinstance(candidate.get("payload"), dict)
        and candidate["payload"].get("type") == "message"
        and candidate["payload"].get("role") == "user"
        and bool(codex_user_text(candidate["payload"])),
    )
    if record is not None:
        title = codex_user_text(record["payload"]).strip()
        if title:
            return title
    return None


def select_codex_session(
    cwd: str, selector: str
) -> tuple[Path, dict[str, Any], str]:
    selected_path = Path(selector).expanduser()
    if selector != "latest" and selected_path.is_file():
        if selected_path.name.endswith(".jsonl.zst"):
            raise ValueError("compressed codex sessions are unsupported (.jsonl.zst)")
        records, _ = read_jsonl(selected_path)
        metadata = next(
            (
                record.get("payload", {})
                for record in records
                if record.get("type") == "session_meta"
            ),
            None,
        )
        if not isinstance(metadata, dict) or not cwd_matches(metadata.get("cwd"), cwd):
            raise ValueError(f"codex session cwd does not match: {selector}")
        return selected_path, metadata, "path"
    candidates, compressed = codex_sessions(cwd)
    if not candidates:
        raise ValueError("compressed codex sessions are unsupported (.jsonl.zst)")
    if selector == "latest":
        updated, _, transcript, metadata = candidates[0]
        if any(path.stat().st_mtime_ns >= updated for path in compressed):
            raise ValueError(
                "cannot determine latest: compressed codex sessions are unsupported (.jsonl.zst)"
            )
        return transcript, metadata, "latest"
    exact = [
        (transcript, metadata)
        for _, _, transcript, metadata in candidates
        if str(metadata.get("id") or transcript.stem) == selector
    ]
    if exact:
        transcript, metadata = exact[0]
        return transcript, metadata, "id"
    matches = [
        (transcript, metadata)
        for _, _, transcript, metadata in candidates
        if selector.casefold()
        in " ".join(
            [
                str(metadata.get("id") or ""),
                transcript.name,
                codex_title(transcript) or "",
            ]
        ).casefold()
    ]
    if len(matches) != 1:
        raise ValueError(f"codex selector matched {len(matches)} sessions: {selector}")
    transcript, metadata = matches[0]
    return transcript, metadata, "match"


def list_codex_sessions(cwd: str) -> dict[str, Any]:
    candidates, compressed = codex_sessions(cwd)
    sessions = [
        {
            "session_id": str(metadata.get("id") or transcript.stem),
            "path": str(transcript),
            "updated_at": updated,
        }
        for updated, _, transcript, metadata in candidates
    ]
    warnings = [f"unsupported_compressed_sessions:{len(compressed)}"] if compressed else []
    return {"source": "codex", "cwd": cwd, "sessions": sessions, "warnings": warnings}


def codex_reply(
    transcript: Path,
    metadata: dict[str, Any],
    cwd: str,
    selected_by: str = "latest",
) -> dict[str, Any]:
    records, parse_warnings = read_jsonl(transcript)
    requests: dict[str, str] = {}
    replies: dict[str, str] = {}
    terminal: list[tuple[Any, str, str, str, list[str]]] = []
    turns: list[dict[str, Any]] = []
    current_turn_id: str | None = None
    for record in records:
        payload = record.get("payload")
        if not isinstance(payload, dict):
            continue
        if (
            record.get("type") == "event_msg"
            and payload.get("type") == "task_started"
            and isinstance(payload.get("turn_id"), str)
        ):
            current_turn_id = payload["turn_id"]
        if record.get("type") == "response_item" and payload.get("type") == "message":
            passthrough = payload.get("internal_chat_message_metadata_passthrough")
            turn_id = (
                passthrough.get("turn_id")
                if isinstance(passthrough, dict)
                else None
            ) or current_turn_id
            if payload.get("role") == "user" and isinstance(turn_id, str):
                text = codex_user_text(payload)
                if text:
                    requests[turn_id] = text
                    turns.append({"role": "user", "text": text, "turn_id": turn_id})
            elif payload.get("role") == "assistant" and isinstance(turn_id, str):
                text = text_blocks(payload.get("content"), "output_text")
                if text:
                    replies[turn_id] = text
                    turns.append(
                        {
                            "role": "assistant",
                            "text": text,
                            "turn_id": turn_id,
                            "phase": payload.get("phase"),
                            "completeness": "unknown",
                        }
                    )
        if record.get("type") != "event_msg":
            continue
        event_type = payload.get("type")
        turn_id = payload.get("turn_id")
        if not isinstance(turn_id, str):
            continue
        if event_type == "task_complete":
            final = payload.get("last_agent_message")
            reply = final if isinstance(final, str) else replies.get(turn_id, "")
            if payload.get("error"):
                state, warnings = "partial", ["task_failed"]
            elif isinstance(final, str) and final.strip():
                state, warnings = "completed", []
            else:
                state, warnings = "partial", ["reply_missing"]
            terminal.append(
                (
                    payload.get("completed_at") or record.get("timestamp"),
                    turn_id,
                    reply,
                    state,
                    warnings,
                )
            )
        elif event_type == "turn_aborted":
            terminal.append(
                (
                    record.get("timestamp"),
                    turn_id,
                    replies.get(turn_id, ""),
                    "partial",
                    ["turn_aborted"],
                )
            )
    if current_turn_id is not None and (
        not terminal or terminal[-1][1] != current_turn_id
    ):
        completed_at = None
        turn_id = current_turn_id
        reply = replies.get(turn_id, "")
        completeness = "unknown"
        warnings = ["turn_incomplete"]
    elif terminal:
        completed_at, turn_id, reply, completeness, warnings = terminal[-1]
    else:
        raise ValueError(f"no codex reply candidate found in: {transcript}")
    warnings = [*parse_warnings, *warnings]
    if parse_warnings and completeness == "completed":
        completeness = "partial"
    for turn in reversed(turns):
        if turn.get("role") == "assistant" and turn.get("turn_id") == turn_id:
            turn["completeness"] = completeness
            break
    return {
        "source": "codex",
        "session_id": str(metadata.get("id") or transcript.stem),
        "path": str(transcript),
        "cwd": cwd,
        "selected_by": selected_by,
        "completed_at": completed_at,
        "completeness": completeness,
        "request": requests.get(turn_id, ""),
        "reply": reply,
        "turns": turns,
        "warnings": warnings,
    }


def pi_sessions(cwd: str) -> list[tuple[int, str, Path, dict[str, Any]]]:
    configured = os.environ.get("PI_CODING_AGENT_SESSION_DIR")
    root = (
        Path(configured).expanduser()
        if configured
        else Path(os.environ.get("PI_CODING_AGENT_DIR", "~/.pi/agent")).expanduser()
        / "sessions"
    )
    candidates: list[tuple[int, str, Path, dict[str, Any]]] = []
    for transcript in root.glob("**/*.jsonl"):
        if not safe_discovered_file(transcript, root):
            continue
        try:
            header = first_jsonl_record(transcript, lambda record: True)
        except (OSError, ValueError):
            continue
        if (
            isinstance(header, dict)
            and header.get("type") == "session"
            and cwd_matches(header.get("cwd"), cwd)
        ):
            candidates.append(
                (transcript.stat().st_mtime_ns, str(transcript), transcript, header)
            )
    if not candidates:
        raise ValueError(f"no pi session found for cwd: {cwd}")
    return sorted(candidates, reverse=True)


def pi_title(transcript: Path) -> str | None:
    record = first_jsonl_record(
        transcript,
        lambda candidate: candidate.get("type") == "message"
        and isinstance(candidate.get("message"), dict)
        and candidate["message"].get("role") == "user",
    )
    if record is not None:
        title = text_blocks(record["message"].get("content"), "text").strip()
        if title:
            return title
    return None


def select_pi_session(
    cwd: str, selector: str
) -> tuple[Path, dict[str, Any], str]:
    selected_path = Path(selector).expanduser()
    if selector != "latest" and selected_path.is_file():
        records, _ = read_jsonl(selected_path)
        header = next(
            (
                record
                for record in records
            ),
            None,
        )
        if not isinstance(header, dict) or not cwd_matches(header.get("cwd"), cwd):
            raise ValueError(f"pi session cwd does not match: {selector}")
        return selected_path, header, "path"
    candidates = pi_sessions(cwd)
    if selector == "latest":
        _, _, transcript, header = candidates[0]
        return transcript, header, "latest"
    exact = [
        (transcript, header)
        for _, _, transcript, header in candidates
        if str(header.get("id") or transcript.stem) == selector
    ]
    if exact:
        transcript, header = exact[0]
        return transcript, header, "id"
    matches = [
        (transcript, header)
        for _, _, transcript, header in candidates
        if selector.casefold()
        in " ".join(
            [
                str(header.get("id") or ""),
                transcript.name,
                pi_title(transcript) or "",
            ]
        ).casefold()
    ]
    if len(matches) != 1:
        raise ValueError(f"pi selector matched {len(matches)} sessions: {selector}")
    transcript, header = matches[0]
    return transcript, header, "match"


def list_pi_sessions(cwd: str) -> dict[str, Any]:
    sessions = [
        {
            "session_id": str(header.get("id") or transcript.stem),
            "path": str(transcript),
            "updated_at": updated,
        }
        for updated, _, transcript, header in pi_sessions(cwd)
    ]
    return {"source": "pi", "cwd": cwd, "sessions": sessions, "warnings": []}


def pi_reply(
    transcript: Path,
    header: dict[str, Any],
    cwd: str,
    selected_by: str = "latest",
) -> dict[str, Any]:
    records, parse_warnings = read_jsonl(transcript)
    nodes = {
        record["id"]: record
        for record in records
        if isinstance(record.get("id"), str)
    }
    if not any(record.get("type") == "message" for record in nodes.values()):
        raise ValueError(f"no pi messages found in: {transcript}")
    leaf = next(record for record in reversed(records) if record.get("id") in nodes)
    chain: list[dict[str, Any]] = []
    current: dict[str, Any] | None = leaf
    seen: set[str] = set()
    while current is not None and current.get("id") not in seen:
        chain.append(current)
        seen.add(current["id"])
        current = nodes.get(current.get("parentId"))
    chain.reverse()
    selected_index = next(
        (
            index
            for index in range(len(chain) - 1, -1, -1)
            if chain[index].get("message", {}).get("role") == "assistant"
        ),
        None,
    )
    if selected_index is None:
        selected_index = -1
        selected: dict[str, Any] = {}
    else:
        selected = chain[selected_index]
    stop_reason = str(selected.get("message", {}).get("stopReason") or "missing")
    reply = text_blocks(selected.get("message", {}).get("content"), "text")
    if stop_reason == "stop" and reply.strip():
        completeness, warnings = "completed", []
    elif stop_reason in {"length", "error", "aborted"}:
        completeness, warnings = "partial", [f"turn_incomplete:{stop_reason}"]
    elif stop_reason == "stop":
        completeness, warnings = "partial", ["reply_missing"]
    else:
        completeness, warnings = "unknown", [f"turn_incomplete:{stop_reason}"]
    request = ""
    for record in reversed(chain[:selected_index]):
        if record.get("message", {}).get("role") != "user":
            continue
        request = text_blocks(record.get("message", {}).get("content"), "text")
        if request:
            break
    for record in chain[selected_index + 1 :]:
        if record.get("message", {}).get("role") != "user":
            continue
        newer_request = text_blocks(record.get("message", {}).get("content"), "text")
        if newer_request:
            request = newer_request
            reply = ""
            completeness = "unknown"
            warnings = ["turn_incomplete:missing"]
    if selected_index == -1 and not request:
        raise ValueError(f"no pi reply candidate found in: {transcript}")
    warnings = [*parse_warnings, *warnings]
    if parse_warnings and completeness == "completed":
        completeness = "partial"
    turns: list[dict[str, Any]] = []
    for record in chain:
        message = record.get("message", {})
        role = message.get("role")
        if role not in {"user", "assistant"}:
            continue
        text = text_blocks(message.get("content"), "text")
        if not text:
            continue
        turn: dict[str, Any] = {"role": role, "text": text}
        if role == "assistant":
            reason = str(message.get("stopReason") or "missing")
            turn["completeness"] = (
                "completed" if reason == "stop" and text.strip()
                else "partial"
                if reason in {"stop", "length", "error", "aborted"}
                else "unknown"
            )
        turns.append(turn)
    return {
        "source": "pi",
        "session_id": str(header.get("id") or transcript.stem),
        "path": str(transcript),
        "cwd": cwd,
        "selected_by": selected_by,
        "completed_at": selected.get("timestamp") if completeness == "completed" else None,
        "completeness": completeness,
        "request": request,
        "reply": reply,
        "turns": turns,
        "warnings": warnings,
    }


def opencode_database_path() -> Path:
    data_home = Path(
        os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local" / "share"))
    ).expanduser()
    configured = os.environ.get("OPENCODE_DB")
    if configured:
        path = Path(configured).expanduser()
        return path if path.is_absolute() else data_home / "opencode" / path
    return data_home / "opencode" / "opencode.db"


def list_opencode_sessions(cwd: str) -> dict[str, Any]:
    database_path = opencode_database_path().resolve()
    with sqlite3.connect(database_path.as_uri() + "?mode=ro", uri=True) as database:
        database.row_factory = sqlite3.Row
        database.execute("PRAGMA query_only = ON")
        rows = database.execute(
            """
            SELECT id, directory, time_updated
            FROM session
            WHERE parent_id IS NULL AND time_archived IS NULL
            ORDER BY time_updated DESC, id DESC
            """
        ).fetchall()
        rows = [row for row in rows if cwd_matches(row["directory"], cwd)]
    if not rows:
        raise ValueError(f"no opencode session found for cwd: {cwd}")
    sessions = [
        {
            "session_id": row["id"],
            "path": str(database_path),
            "updated_at": row["time_updated"],
        }
        for row in rows
    ]
    return {"source": "opencode", "cwd": cwd, "sessions": sessions, "warnings": []}


def opencode_reply(cwd: str, selector: str = "latest") -> dict[str, Any]:
    selected_path = Path(selector).expanduser()
    explicit_database = selector != "latest" and selected_path.is_file()
    database_path = (
        selected_path.resolve() if explicit_database else opencode_database_path().resolve()
    )
    if explicit_database:
        selected_by = "path"
    elif selector == "latest":
        selected_by = "latest"
    else:
        selected_by = "id"
    with sqlite3.connect(database_path.as_uri() + "?mode=ro", uri=True) as database:
        database.row_factory = sqlite3.Row
        database.execute("PRAGMA query_only = ON")
        database.execute("BEGIN")
        if selected_by in {"latest", "path"}:
            sessions = database.execute(
                """
                SELECT id, directory, time_updated
                FROM session
                WHERE parent_id IS NULL AND time_archived IS NULL
                ORDER BY time_updated DESC, id DESC
                """
            ).fetchall()
            session = next(
                (row for row in sessions if cwd_matches(row["directory"], cwd)),
                None,
            )
        else:
            session = database.execute(
                """
                SELECT id, directory, time_updated
                FROM session
                WHERE id = ? AND parent_id IS NULL AND time_archived IS NULL
                """,
                (selector,),
            ).fetchone()
            if session is not None and not cwd_matches(session["directory"], cwd):
                session = None
            if session is None:
                columns = {
                    row[1] for row in database.execute("PRAGMA table_info(session)")
                }
                if "title" in columns:
                    matches = database.execute(
                        """
                        SELECT id, directory, time_updated
                        FROM session
                        WHERE parent_id IS NULL AND time_archived IS NULL
                          AND instr(lower(title), lower(?)) > 0
                        ORDER BY time_updated DESC, id DESC
                        """,
                        (selector,),
                    ).fetchall()
                    matches = [
                        row
                        for row in matches
                        if cwd_matches(row["directory"], cwd)
                    ]
                    if len(matches) == 1:
                        session = matches[0]
                        selected_by = "match"
                    elif len(matches) > 1:
                        raise ValueError(
                            f"opencode selector matched {len(matches)} sessions: {selector}"
                        )
        if session is None:
            raise ValueError(f"no opencode session found for cwd: {cwd}")
        message_rows = database.execute(
            """
            SELECT id, time_created, data
            FROM message
            WHERE session_id = ?
            ORDER BY time_created, id
            """,
            (session["id"],),
        ).fetchall()
        messages = {row["id"]: json.loads(row["data"]) for row in message_rows}
        part_rows = database.execute(
            """
            SELECT id, message_id, data
            FROM part
            WHERE session_id = ?
            ORDER BY time_created, id
            """,
            (session["id"],),
        ).fetchall()
        parts: dict[str, list[dict[str, Any]]] = {}
        for row in part_rows:
            parts.setdefault(row["message_id"], []).append(json.loads(row["data"]))

        def part_text(message_id: Any, *, allow_synthetic: bool) -> str:
            return "".join(
                part.get("text", "")
                for part in parts.get(str(message_id), [])
                if part.get("type") == "text"
                and not part.get("ignored")
                and (allow_synthetic or not part.get("synthetic"))
                and isinstance(part.get("text"), str)
            )

        conversation_candidates = [
            message
            for message in messages.values()
            if (
                message.get("role") == "assistant" and not message.get("summary")
            )
            or (
                message.get("role") == "user"
                and not message.get("summary")
                and bool(part_text(message.get("id"), allow_synthetic=False))
            )
        ]
        if not conversation_candidates:
            raise ValueError(
                f"no opencode reply candidate found in: {database_path}"
            )
        latest_message = conversation_candidates[-1]
        trailing_user = latest_message.get("role") == "user"
        assistant = {} if trailing_user else latest_message
        user = (
            latest_message
            if trailing_user
            else messages.get(assistant.get("parentID"), {})
        )

    reply = part_text(assistant.get("id"), allow_synthetic=True)
    finish = str(assistant.get("finish") or "missing")
    completed_at = assistant.get("time", {}).get("completed")
    if trailing_user:
        completeness, warnings = "unknown", ["turn_incomplete:missing"]
    elif assistant.get("error"):
        completeness, warnings = "partial", ["task_failed"]
    elif completed_at is None:
        completeness, warnings = "unknown", [f"turn_incomplete:{finish}"]
    elif finish == "stop" and reply.strip():
        completeness, warnings = "completed", []
    elif finish == "stop":
        completeness, warnings = "partial", ["reply_missing"]
    elif finish == "length":
        completeness, warnings = "partial", ["turn_incomplete:length"]
    else:
        completeness, warnings = "unknown", [f"turn_incomplete:{finish}"]

    turns: list[dict[str, Any]] = []
    for message_id, message in messages.items():
        role = message.get("role")
        if role not in {"user", "assistant"} or message.get("summary"):
            continue
        text = part_text(message_id, allow_synthetic=role == "assistant")
        if not text:
            continue
        turn: dict[str, Any] = {"role": role, "text": text}
        if role == "assistant":
            reason = str(message.get("finish") or "missing")
            turn["completeness"] = (
                "completed"
                if reason == "stop"
                and message.get("time", {}).get("completed") is not None
                and not message.get("error")
                and text.strip()
                else "partial"
                if reason == "length"
                or message.get("error")
                or (
                    reason == "stop"
                    and message.get("time", {}).get("completed") is not None
                )
                else "unknown"
            )
        turns.append(turn)

    return {
        "source": "opencode",
        "session_id": session["id"],
        "path": str(database_path),
        "cwd": cwd,
        "selected_by": selected_by,
        "completed_at": completed_at,
        "completeness": completeness,
        "request": part_text(user.get("id"), allow_synthetic=False),
        "reply": reply,
        "turns": turns,
        "warnings": warnings,
    }


def decode_jsonish(raw: Any) -> Any:
    if isinstance(raw, memoryview):
        raw = raw.tobytes()
    if isinstance(raw, bytes):
        try:
            raw = raw.decode("utf-8")
        except UnicodeDecodeError:
            return None
    if not isinstance(raw, str):
        return raw if isinstance(raw, (dict, list)) else None
    value = raw.strip()
    if value and len(value) % 2 == 0 and all(
        character in "0123456789abcdefABCDEF" for character in value
    ):
        try:
            return json.loads(bytes.fromhex(value).decode("utf-8"))
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError, RecursionError):
            pass
    try:
        return json.loads(value)
    except (json.JSONDecodeError, RecursionError):
        return None


def cursor_workspace_path(value: Any) -> str | None:
    if isinstance(value, str):
        return value
    if not isinstance(value, dict):
        return None
    uri = value.get("uri")
    if isinstance(uri, dict):
        nested = uri.get("fsPath") or uri.get("path")
        if isinstance(nested, str):
            return nested
    direct = value.get("fsPath") or value.get("path")
    return direct if isinstance(direct, str) else None


def merge_cursor_metadata(target: dict[str, Any], value: Any) -> None:
    if not isinstance(value, dict):
        return
    for target_key, source_keys in (
        ("sessionId", ("sessionId", "composerId")),
        ("title", ("title", "name")),
        ("cwd", ("cwd", "workspacePath")),
    ):
        if target.get(target_key):
            continue
        for source_key in source_keys:
            candidate = value.get(source_key)
            if isinstance(candidate, str) and candidate:
                target[target_key] = candidate
                break
    if not target.get("cwd"):
        workspace = cursor_workspace_path(value.get("workspaceIdentifier"))
        if workspace:
            target["cwd"] = workspace
    if not target.get("updatedAtMs"):
        target["updatedAtMs"] = (
            value.get("updatedAtMs")
            or value.get("lastUpdatedAt")
            or value.get("updated_at_ms")
            or 0
        )


def sqlite_columns(database: sqlite3.Connection, table: str) -> set[str]:
    return {str(row[1]) for row in database.execute(f'PRAGMA table_info("{table}")')}


def cursor_cli_metadata(session_dir: Path) -> dict[str, Any]:
    metadata: dict[str, Any] = {
        "sessionId": None,
        "cwd": None,
        "title": None,
        "updatedAtMs": 0,
        "source": "cursor-cli",
    }
    metadata_path = session_dir / "meta.json"
    if metadata_path.is_file() and not metadata_path.is_symlink():
        try:
            merge_cursor_metadata(metadata, load_json(metadata_path))
        except (OSError, ValueError, json.JSONDecodeError):
            pass
    store_path = session_dir / "store.db"
    if store_path.is_file() and not store_path.is_symlink():
        try:
            with sqlite3.connect(
                store_path.resolve().as_uri() + "?mode=ro", uri=True
            ) as database:
                database.execute("PRAGMA query_only = ON")
                if {"key", "value"}.issubset(sqlite_columns(database, "meta")):
                    for key, raw in database.execute(
                        "SELECT key, value FROM meta ORDER BY key"
                    ):
                        value = decode_jsonish(raw)
                        merge_cursor_metadata(metadata, value)
                        if key in {"title", "name", "cwd", "updatedAtMs"}:
                            merge_cursor_metadata(metadata, {str(key): value})
        except sqlite3.Error:
            pass
    if not metadata.get("updatedAtMs"):
        existing = [
            path.stat().st_mtime_ns // 1_000_000
            for path in (metadata_path, store_path)
            if path.is_file()
        ]
        metadata["updatedAtMs"] = max(existing, default=0)
    metadata["sessionId"] = metadata.get("sessionId") or session_dir.name
    return metadata


def cursor_user_text(text: str) -> str:
    matches = re.findall(
        r"<user_query>\s*(.*?)\s*</user_query>", text, flags=re.DOTALL
    )
    if matches:
        return "\n".join(match.strip() for match in matches if match.strip())
    value = text.lstrip()
    if value.startswith(
        (
            "<environment_context",
            "<user_instructions",
            "<system_reminder",
            "<manually_attached_skills",
            "<timestamp",
        )
    ):
        return ""
    return text


def cursor_content_texts(content: Any) -> list[str]:
    if isinstance(content, str):
        return [content]
    if not isinstance(content, list):
        return []
    return [
        block["text"]
        for block in content
        if isinstance(block, dict)
        and block.get("type") in {"text", "input_text", "output_text"}
        and isinstance(block.get("text"), str)
    ]


def cursor_value_turns(value: Any, depth: int = 0) -> list[tuple[str, str]]:
    if not isinstance(value, dict) or depth > 8:
        return []
    role = value.get("role")
    if isinstance(role, str) and role.lower() in {"user", "assistant"}:
        normalized_role = role.lower()
        message = value.get("message")
        content = (
            message.get("content")
            if isinstance(message, dict) and "content" in message
            else value.get("content")
        )
        texts = cursor_content_texts(content)
        if normalized_role == "user":
            texts = [cursor_user_text(text) for text in texts]
        text = "\n".join(part for part in texts if part.strip())
        return [(normalized_role, text)] if text else []
    message = value.get("message")
    if isinstance(message, dict):
        turns = cursor_value_turns(message, depth + 1)
        if turns:
            return turns
    for key in ("messages", "turns", "conversation", "bubbles"):
        nested = value.get(key)
        if isinstance(nested, list):
            return [
                turn
                for item in nested
                for turn in cursor_value_turns(item, depth + 1)
            ]
    return []


def cursor_cli_rows(database: sqlite3.Connection) -> list[tuple[Any, Any]]:
    columns = sqlite_columns(database, "blobs")
    key_column = next((name for name in ("id", "key", "hash") if name in columns), None)
    value_column = next(
        (name for name in ("data", "value", "blob") if name in columns), None
    )
    if key_column is None or value_column is None:
        return []
    try:
        return list(
            database.execute(
                f'SELECT "{key_column}", "{value_column}" FROM blobs ORDER BY rowid'
            )
        )
    except sqlite3.Error:
        return list(
            database.execute(
                f'SELECT "{key_column}", "{value_column}" FROM blobs '
                f'ORDER BY "{key_column}"'
            )
        )


def cursor_desktop_rows(
    database: sqlite3.Connection, session_id: str
) -> list[tuple[Any, Any]]:
    if not {"key", "value"}.issubset(sqlite_columns(database, "cursorDiskKV")):
        return []
    parameters = (f"composerData:{session_id}", f"bubbleId:{session_id}:%")
    try:
        return list(
            database.execute(
                "SELECT key, value FROM cursorDiskKV "
                "WHERE key = ? OR key LIKE ? ORDER BY rowid",
                parameters,
            )
        )
    except sqlite3.Error:
        return list(
            database.execute(
                "SELECT key, value FROM cursorDiskKV "
                "WHERE key = ? OR key LIKE ? ORDER BY key",
                parameters,
            )
        )


def cursor_database_turns(
    rows: list[tuple[Any, Any]],
) -> tuple[list[tuple[str, str]], list[str]]:
    turns: list[tuple[str, str]] = []
    unavailable = 0
    for _, raw in rows:
        value = decode_jsonish(raw)
        if value is None:
            unavailable += 1
            continue
        turns.extend(cursor_value_turns(value))
    warnings = [f"unsupported_cursor_records:{unavailable}"] if unavailable else []
    return turns, warnings


def cursor_sessions(cwd: str) -> list[tuple[int, str, Path, dict[str, Any]]]:
    cursor_root = Path.home() / ".cursor"
    workspace_hash = hashlib.md5(cwd.encode()).hexdigest()
    candidates: list[tuple[int, str, Path, dict[str, Any]]] = []
    workspace = cursor_root / "chats" / workspace_hash
    if workspace.is_dir() and not workspace.is_symlink():
        for session_dir in sorted(workspace.iterdir(), key=lambda path: path.name):
            if (
                not session_dir.is_dir()
                or session_dir.is_symlink()
                or not safe_path_component(session_dir.name)
            ):
                continue
            metadata_path = session_dir / "meta.json"
            store_path = session_dir / "store.db"
            safe_metadata = safe_discovered_file(metadata_path, cursor_root / "chats")
            safe_store = safe_discovered_file(store_path, cursor_root / "chats")
            if not safe_metadata and not safe_store:
                continue
            metadata = cursor_cli_metadata(session_dir)
            stored_cwd = metadata.get("cwd")
            if stored_cwd and not cwd_matches(stored_cwd, cwd):
                continue
            metadata["cwd"] = stored_cwd or cwd
            session_id = metadata.get("sessionId") or session_dir.name
            if not safe_path_component(session_id):
                continue
            try:
                updated = int(metadata.get("updatedAtMs") or 0)
            except (TypeError, ValueError, OverflowError):
                continue
            selected_path = store_path if safe_store else metadata_path
            candidates.append(
                (updated, str(selected_path), selected_path, metadata)
            )
    config_home = Path(
        os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))
    ).expanduser()
    databases = {
        config_home / "Cursor" / "User" / "globalStorage" / "state.vscdb",
        Path.home()
        / "Library"
        / "Application Support"
        / "Cursor"
        / "User"
        / "globalStorage"
        / "state.vscdb",
    }
    known_ids = {
        str(metadata.get("sessionId") or metadata_path.parent.name)
        for _, _, metadata_path, metadata in candidates
    }
    for database_path in sorted(
        path for path in databases if path.is_file() and not path.is_symlink()
    ):
        with sqlite3.connect(database_path.resolve().as_uri() + "?mode=ro", uri=True) as database:
            database.row_factory = sqlite3.Row
            database.execute("PRAGMA query_only = ON")
            tables = {
                row[0]
                for row in database.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                )
            }
            desktop_rows: list[tuple[dict[str, Any], dict[str, Any]]] = []
            if "composerHeaders" in tables:
                for row in database.execute("SELECT * FROM composerHeaders"):
                    record = dict(row)
                    raw_value = record.get("value")
                    value = decode_jsonish(raw_value)
                    if not isinstance(value, dict):
                        continue
                    desktop_rows.append((record, value))
            if "ItemTable" in tables:
                row = database.execute(
                    "SELECT value FROM ItemTable WHERE key = ?",
                    ("composer.composerHeaders",),
                ).fetchone()
                if row is not None:
                    try:
                        index = decode_jsonish(row[0])
                    except TypeError:
                        index = {}
                    if not isinstance(index, dict):
                        index = {}
                    for value in index.get("allComposers", []):
                        if isinstance(value, dict):
                            desktop_rows.append((value, value))
            for record, value in desktop_rows:
                if record.get("isArchived") or record.get("isSubagent"):
                    continue
                session_id = str(
                    record.get("composerId") or value.get("composerId") or ""
                )
                if not session_id or session_id in known_ids:
                    continue
                if not safe_path_component(session_id):
                    continue
                session_cwd = value.get("cwd") or value.get("workspacePath")
                if not session_cwd:
                    session_cwd = cursor_workspace_path(
                        value.get("workspaceIdentifier")
                    )
                if not cwd_matches(session_cwd, cwd):
                    continue
                updated = (
                    record.get("lastUpdatedAt")
                    or value.get("lastUpdatedAt")
                    or value.get("updatedAtMs")
                    or 0
                )
                metadata = {
                    "sessionId": session_id,
                    "cwd": cwd,
                    "title": value.get("name") or value.get("title"),
                    "updatedAtMs": updated,
                    "source": "cursor-desktop",
                }
                try:
                    updated_int = int(updated)
                except (TypeError, ValueError, OverflowError):
                    continue
                candidates.append(
                    (updated_int, str(database_path), database_path, metadata)
                )
                known_ids.add(session_id)
    if not candidates:
        raise ValueError(f"no cursor session found for cwd: {cwd}")
    return sorted(
        candidates,
        key=lambda candidate: (candidate[0], candidate[1], candidate[3]["sessionId"]),
        reverse=True,
    )


def list_cursor_sessions(cwd: str) -> dict[str, Any]:
    sessions = [
        {
            "session_id": str(metadata.get("sessionId") or metadata_path.parent.name),
            "path": str(metadata_path),
            "updated_at": updated,
        }
        for updated, _, metadata_path, metadata in cursor_sessions(cwd)
    ]
    return {"source": "cursor", "cwd": cwd, "sessions": sessions, "warnings": []}


def select_cursor_session(
    cwd: str, selector: str
) -> tuple[Path, dict[str, Any], str]:
    selected_path = Path(selector).expanduser()
    if (
        selector != "latest"
        and selected_path.is_file()
        and selected_path.name == "meta.json"
    ):
        metadata = cursor_cli_metadata(selected_path.parent)
        if not cwd_matches(metadata.get("cwd"), cwd):
            raise ValueError(f"cursor session cwd does not match: {selector}")
        session_id = metadata.get("sessionId") or selected_path.parent.name
        if not safe_path_component(session_id):
            raise ValueError(f"unsafe cursor session id: {session_id}")
        return selected_path, metadata, "path"
    if (
        selector != "latest"
        and selected_path.is_file()
        and selected_path.name == "store.db"
    ):
        metadata = cursor_cli_metadata(selected_path.parent)
        if not cwd_matches(metadata.get("cwd"), cwd):
            raise ValueError(f"cursor session cwd does not match: {selector}")
        session_id = metadata.get("sessionId") or selected_path.parent.name
        if not safe_path_component(session_id):
            raise ValueError(f"unsafe cursor session id: {session_id}")
        return selected_path, metadata, "path"
    if (
        selector != "latest"
        and selected_path.is_file()
        and selected_path.suffix == ".jsonl"
    ):
        return (
            selected_path,
            {
                "sessionId": selected_path.stem,
                "cwd": cwd,
            },
            "path",
        )
    candidates = cursor_sessions(cwd)
    if selector == "latest":
        _, _, metadata_path, metadata = candidates[0]
        return metadata_path, metadata, "latest"
    exact = [
        (metadata_path, metadata)
        for _, _, metadata_path, metadata in candidates
        if str(metadata.get("sessionId") or metadata_path.parent.name) == selector
    ]
    if exact:
        metadata_path, metadata = exact[0]
        return metadata_path, metadata, "id"
    matches = [
        (metadata_path, metadata)
        for _, _, metadata_path, metadata in candidates
        if selector.casefold()
        in " ".join(
            [
                str(metadata.get("sessionId") or metadata_path.parent.name),
                str(metadata.get("title") or ""),
            ]
        ).casefold()
    ]
    if len(matches) != 1:
        raise ValueError(f"cursor selector matched {len(matches)} sessions: {selector}")
    metadata_path, metadata = matches[0]
    return metadata_path, metadata, "match"


def cursor_reply(cwd: str, selector: str = "latest") -> dict[str, Any]:
    cursor_root = Path.home() / ".cursor"
    metadata_path, metadata, selected_by = select_cursor_session(cwd, selector)
    session_id = str(metadata.get("sessionId") or metadata_path.parent.name)
    transcript: Path | None
    if selected_by == "path" and metadata_path.suffix == ".jsonl":
        transcript = metadata_path
    else:
        project_root = cursor_root / "projects"
        transcripts = sorted(
            path
            for path in project_root.glob(
                f"**/agent-transcripts/{session_id}/{session_id}.jsonl"
            )
            if safe_discovered_file(path, project_root)
        )
        transcript = transcripts[0] if transcripts else None
    turns: list[tuple[str, str]] = []
    parse_warnings: list[str] = []
    if transcript is not None:
        records, parse_warnings = read_jsonl(transcript)
        for record in records:
            turns.extend(cursor_value_turns(record))
        selected_path = transcript
    elif metadata_path.name == "state.vscdb" or metadata.get("source") == "cursor-desktop":
        selected_path = metadata_path
        with sqlite3.connect(
            metadata_path.resolve().as_uri() + "?mode=ro", uri=True
        ) as database:
            database.execute("PRAGMA query_only = ON")
            turns, parse_warnings = cursor_database_turns(
                cursor_desktop_rows(database, session_id)
            )
            parse_warnings.append("database_order_inferred")
    else:
        store_path = (
            metadata_path
            if metadata_path.name == "store.db"
            else metadata_path.parent / "store.db"
        )
        if not store_path.is_file() or store_path.is_symlink():
            raise ValueError(f"no cursor transcript found for session: {session_id}")
        selected_path = store_path
        with sqlite3.connect(
            store_path.resolve().as_uri() + "?mode=ro", uri=True
        ) as database:
            database.execute("PRAGMA query_only = ON")
            turns, parse_warnings = cursor_database_turns(cursor_cli_rows(database))
            parse_warnings.append("database_order_inferred")
    assistant_index = next(
        (index for index in range(len(turns) - 1, -1, -1) if turns[index][0] == "assistant"),
        None,
    )
    if assistant_index is None and not turns:
        raise ValueError(f"no cursor assistant candidate found in: {transcript}")
    if turns[-1][0] == "user":
        request = turns[-1][1]
        reply = ""
        extra_warnings = ["turn_incomplete"]
    elif assistant_index is None:
        raise ValueError(f"no cursor assistant candidate found in: {transcript}")
    else:
        request = next(
            (
                text
                for role, text in reversed(turns[:assistant_index])
                if role == "user"
            ),
            "",
        )
        reply = turns[assistant_index][1]
        extra_warnings = []
    return {
        "source": "cursor",
        "session_id": session_id,
        "path": str(selected_path),
        "cwd": cwd,
        "selected_by": selected_by,
        "completed_at": None,
        "completeness": "unknown",
        "request": request,
        "reply": reply,
        "turns": [
            {
                "role": role,
                "text": text,
                **({"completeness": "unknown"} if role == "assistant" else {}),
            }
            for role, text in turns
        ],
        "warnings": [
            *parse_warnings,
            *extra_warnings,
            "completion_boundary_unavailable",
        ],
    }


def grok_reply(
    session: Path, summary: dict[str, Any], cwd: str, selected_by: str = "latest"
) -> dict[str, Any]:
    prompts: dict[str, dict[str, list[str]]] = {}
    prompt_last_index: dict[str, int] = {}
    pending_user: list[str] = []
    pending_user_index = -1
    terminal_by_prompt: dict[str, tuple[Any, str]] = {}
    transcript = session / "updates.jsonl"
    if selected_by != "path":
        root = Path(os.environ.get("GROK_HOME", "~/.grok")).expanduser() / "sessions"
        if not safe_discovered_file(transcript, root):
            raise ValueError(f"unsafe grok transcript path: {transcript}")
    records, parse_warnings = read_jsonl(transcript)
    for index, record in enumerate(records):
        params = record.get("params")
        if not isinstance(params, dict):
            continue
        update = params.get("update")
        if not isinstance(update, dict):
            continue
        kind = update.get("sessionUpdate")
        params_meta = params.get("_meta")
        update_meta = update.get("_meta")
        prompt_id = (
            params_meta.get("promptId")
            if isinstance(params_meta, dict)
            else None
        ) or (
            update_meta.get("promptId")
            if isinstance(update_meta, dict)
            else None
        ) or update.get("prompt_id")
        content = update.get("content", {})
        text = content.get("text") if isinstance(content, dict) else None
        if kind == "user_message_chunk" and isinstance(text, str):
            if isinstance(prompt_id, str):
                prompt = prompts.setdefault(
                    prompt_id, {"user": [], "assistant": []}
                )
                if pending_user:
                    pending_text = "".join(pending_user)
                    if pending_text != text:
                        prompt["user"].extend(pending_user)
                    pending_user.clear()
                    pending_user_index = -1
                prompt["user"].append(text)
                prompt_last_index[prompt_id] = index
            else:
                pending_user.append(text)
                pending_user_index = index
            continue
        if not isinstance(prompt_id, str):
            continue
        prompt = prompts.setdefault(prompt_id, {"user": [], "assistant": []})
        if pending_user:
            prompt["user"].extend(pending_user)
            pending_user.clear()
            pending_user_index = -1
        prompt_last_index[prompt_id] = index
        if kind == "agent_message_chunk" and isinstance(text, str):
            prompt["assistant"].append(text)
        elif kind == "turn_completed":
            terminal_by_prompt[prompt_id] = (
                record.get("timestamp"),
                str(update.get("stop_reason")),
            )
    if pending_user:
        prompt_id = f"active:{pending_user_index}"
        prompts[prompt_id] = {"user": pending_user, "assistant": []}
        prompt_last_index[prompt_id] = pending_user_index
    if not prompt_last_index:
        return {
            "source": "grok",
            "session_id": grok_session_id(summary, session),
            "path": str(session / "updates.jsonl"),
            "cwd": cwd,
            "selected_by": selected_by,
            "completed_at": None,
            "completeness": "unknown",
            "request": "",
            "reply": "",
            "turns": [],
            "warnings": [*parse_warnings, "turn_incomplete"],
        }
    prompt_id = max(prompt_last_index, key=prompt_last_index.get)
    completed_at, stop_reason = terminal_by_prompt.get(
        prompt_id, (None, "missing")
    )
    prompt = prompts[prompt_id]
    reply = "".join(prompt["assistant"])
    if stop_reason == "end_turn" and reply.strip():
        completeness, warnings = "completed", []
    elif stop_reason == "cancelled" and reply.strip():
        completeness, warnings = "partial", ["turn_cancelled"]
    elif stop_reason == "missing" and reply.strip():
        completeness, warnings = "partial", ["turn_incomplete"]
    elif stop_reason == "end_turn":
        completeness, warnings = "partial", ["reply_missing"]
    elif stop_reason == "missing":
        completeness, warnings = "unknown", ["turn_incomplete"]
    else:
        completeness, warnings = "unknown", [f"unknown_stop_reason:{stop_reason}"]
    warnings = [*parse_warnings, *warnings]
    if parse_warnings and completeness == "completed":
        completeness = "partial"
    turns: list[dict[str, Any]] = []
    for candidate_prompt, content in prompts.items():
        user_text = "".join(content["user"])
        assistant_text = "".join(content["assistant"])
        if user_text:
            turns.append(
                {"role": "user", "text": user_text, "prompt_id": candidate_prompt}
            )
        if assistant_text:
            terminal = terminal_by_prompt.get(candidate_prompt)
            reason = terminal[1] if terminal else None
            if reason == "end_turn" and assistant_text.strip():
                state = "completed"
            elif reason in {"end_turn", "cancelled"}:
                state = "partial"
            else:
                state = "unknown"
            turns.append(
                {
                    "role": "assistant",
                    "text": assistant_text,
                    "prompt_id": candidate_prompt,
                    "completeness": state,
                }
            )
    return {
        "source": "grok",
        "session_id": grok_session_id(summary, session),
        "path": str(session / "updates.jsonl"),
        "cwd": cwd,
        "selected_by": selected_by,
        "completed_at": completed_at,
        "completeness": completeness,
        "request": "".join(prompt["user"]),
        "reply": reply,
        "turns": turns,
        "warnings": warnings,
    }


def main() -> int:
    args = parse_args()
    try:
        cwd = str(Path(args.cwd).resolve())
        if args.command == "list":
            if args.source == "claude":
                result = list_claude_sessions(cwd)
            elif args.source == "codex":
                result = list_codex_sessions(cwd)
            elif args.source == "cursor":
                result = list_cursor_sessions(cwd)
            elif args.source == "grok":
                result = list_grok_sessions(cwd)
            elif args.source == "opencode":
                result = list_opencode_sessions(cwd)
            elif args.source == "pi":
                result = list_pi_sessions(cwd)
            else:
                raise ValueError(f"list is not implemented for source: {args.source}")
        elif args.source == "claude":
            transcript, selected_by = select_claude_session(cwd, args.selector)
            result = claude_reply(transcript, cwd, selected_by)
        elif args.source == "codex":
            transcript, metadata, selected_by = select_codex_session(cwd, args.selector)
            result = codex_reply(transcript, metadata, cwd, selected_by)
        elif args.source == "cursor":
            result = cursor_reply(cwd, args.selector)
        elif args.source == "pi":
            transcript, header, selected_by = select_pi_session(cwd, args.selector)
            result = pi_reply(transcript, header, cwd, selected_by)
        elif args.source == "opencode":
            result = opencode_reply(cwd, args.selector)
        else:
            session, summary, selected_by = select_grok_session(cwd, args.selector)
            result = grok_reply(session, summary, cwd, selected_by)
    except (
        AttributeError,
        KeyError,
        OSError,
        OverflowError,
        RecursionError,
        RuntimeError,
        TypeError,
        ValueError,
        json.JSONDecodeError,
        sqlite3.Error,
    ) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 1
    if args.command == "show" and args.view == "reply":
        result.pop("turns", None)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
