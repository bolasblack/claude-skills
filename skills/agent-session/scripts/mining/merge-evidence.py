#!/usr/bin/env python3
"""Merge evidence for every batch in batches.json into a rollup.

Usage: python3 merge-evidence.py [--dir <dir>]
"""
from __future__ import annotations

import json
import math
import os
import re
import sys
from decimal import Decimal
from typing import Any, Callable

USAGE = """Usage: python3 merge-evidence.py [--dir <dir>]

  --dir  Directory holding batches.json and evidence/ (one JSON per batch).
         Per-section files and ROLLUP.md are written to merged/.
         (default: ./distilled)"""

DIR = "./distilled"

SECTIONS = (
    "task_categories",
    "repeated_tasks",
    "rewritten_prompts",
    "workflows",
    "antipatterns",
    "babysitting",
    "model_notes",
    "memorable_quotes",
)


def parse_args(argv: list[str]) -> None:
    global DIR
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--dir":
            i += 1
            DIR = argv[i] if i < len(argv) else DIR
        elif a in ("--help", "-h"):
            print(USAGE)
            sys.exit(0)
        else:
            print(f"Unknown argument: {a}\n\n{USAGE}", file=sys.stderr)
            sys.exit(1)
        i += 1


def js_round(n: float) -> int:
    return int(n + 0.5)


def parse_json_strict(s: str) -> Any:
    def _reject(c: str) -> None:
        raise ValueError(f"non-finite JSON constant: {c}")

    return json.loads(s, parse_constant=_reject, parse_int=Decimal, parse_float=Decimal)


def js_number_values(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, dict):
        return {key: js_number_values(item) for key, item in value.items()}
    if isinstance(value, list):
        return [js_number_values(item) for item in value]
    return value


def js_len(s: str) -> int:
    return len(s.encode("utf-16-le", errors="surrogatepass")) // 2


def js_slice(s: str, start: int, end: int | None = None) -> str:
    u16 = s.encode("utf-16-le", errors="surrogatepass")
    start_b = max(0, start) * 2
    end_b = len(u16) if end is None else max(0, end) * 2
    return u16[start_b:end_b].decode("utf-16-le", errors="surrogatepass")


_SURROGATE_RE = re.compile(r"[\ud800-\udfff]")


def _js_normalize_number(v: float) -> Any:
    """NaN/Infinity → None; finite integral |x|<1e21 → JS shortest decimal int."""
    if math.isinf(v) or math.isnan(v):
        return None
    if v == 0:
        return 0  # collapse -0.0
    if abs(v) < 1e21 and v == math.trunc(v):
        # Decimal(repr(v)) matches JS shortest round-trip decimal (not binary int(v))
        return int(Decimal(repr(v)))
    return v


def _sanitize_json_floats(obj: Any) -> Any:
    if isinstance(obj, float):
        return _js_normalize_number(obj)
    if isinstance(obj, dict):
        return {k: _sanitize_json_floats(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitize_json_floats(v) for v in obj]
    return obj


def dump_json_js(obj: Any, *, indent: int | None = None, compact: bool = False) -> str:
    obj = _sanitize_json_floats(obj)
    if compact:
        s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    elif indent is not None:
        s = json.dumps(obj, ensure_ascii=False, indent=indent, allow_nan=False)
    else:
        s = json.dumps(obj, ensure_ascii=False, allow_nan=False)
    return _SURROGATE_RE.sub(lambda m: f"\\u{ord(m.group(0)):04x}", s)


def js_scalar_text(v: Any) -> str:
    """JS ToString for numbers used in human ROLLUP text (Infinity, not inf)."""
    if isinstance(v, float):
        if math.isinf(v):
            return "Infinity" if v > 0 else "-Infinity"
        if math.isnan(v):
            return "NaN"
        v = _js_normalize_number(v)
    return str(v)


def utf8_replace_surrogates(s: str) -> str:
    """Node UTF-8 write: lone surrogates become U+FFFD."""
    return _SURROGATE_RE.sub("\ufffd", s)


def load_batch_counts(path: str) -> dict[str, int]:
    with open(path, encoding="utf-8") as stream:
        index = json.load(stream)
    if not isinstance(index, list):
        raise ValueError(f"{path}: expected a list of batches")
    counts: dict[str, int] = {}
    for batch in index:
        if not isinstance(batch, dict):
            raise ValueError(f"{path}: expected a batch object")
        batch_id, count = batch.get("id"), batch.get("n")
        if (
            not isinstance(batch_id, str)
            or not batch_id
            or type(count) is not int
            or count < 1
        ):
            raise ValueError(f"{path}: invalid batch ID or session count: {batch!r}")
        if batch_id in counts:
            raise ValueError(f"{path}: duplicate batch {batch_id}")
        counts[batch_id] = count
    return counts


def main() -> None:
    parse_args(sys.argv[1:])
    ev = os.path.join(DIR, "evidence")
    out = os.path.join(DIR, "merged")
    all_items: dict[str, list[Any]] = {s: [] for s in SECTIONS}

    try:
        pending = load_batch_counts(os.path.join(DIR, "batches.json"))
        batches = len(pending)
        sessions = sum(pending.values())
        for name in sorted(os.listdir(ev)):
            if not name.endswith(".json"):
                continue
            with open(os.path.join(ev, name), encoding="utf-8", errors="replace") as stream:
                evidence = parse_json_strict(stream.read())
            batch_id = evidence.get("batch_id") if isinstance(evidence, dict) else None
            if not isinstance(batch_id, str) or batch_id not in pending:
                raise ValueError(f"{name}: missing, duplicate or unexpected batch ID {batch_id!r}")
            expected = pending.pop(batch_id)
            count = evidence.get("sessions_read")
            if not isinstance(count, Decimal) or count != expected:
                raise ValueError(f"{name}: {batch_id} expected {expected} sessions, got {count!r}")
            for section in SECTIONS:
                for item in evidence.get(section) or []:
                    row = js_number_values(dict(item))
                    row["_batch"] = batch_id
                    all_items[section].append(row)
        if pending:
            raise ValueError(f"missing evidence for {', '.join(sorted(pending))}")
    except (ArithmeticError, OSError, TypeError, ValueError) as error:
        print(f"ERR {error}", file=sys.stderr)
        sys.exit(1)

    os.makedirs(out, exist_ok=True)
    for s in SECTIONS:
        path = os.path.join(out, f"{s}.json")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(dump_json_js(all_items[s], indent=1))

    L: list[str] = [
        f"# Evidence rollup — {batches} batches, {sessions} sessions read\n"
    ]

    cat: dict[str, dict[str, Any]] = {}
    for c in all_items["task_categories"]:
        k = re.sub(r"[^a-z0-9]+", "-", (c.get("category") or "").lower())
        k = re.sub(r"^-|-$", "", k)
        e = cat.get(k) or {"n": 0, "ex": []}
        e["n"] += c.get("session_count") or 0
        if len(e["ex"]) < 2 and c.get("example"):
            e["ex"].append(js_slice(c["example"], 0, 140))
        cat[k] = e

    L.append("## Task categories (session counts, may overlap)\n")
    for k, v in sorted(cat.items(), key=lambda kv: -kv[1]["n"]):
        L.append(
            f"- **{k}**: {js_scalar_text(v['n'])}\n  - " + "\n  - ".join(v["ex"])
        )

    def section(
        title: str,
        items: list[Any],
        fmt: Callable[[Any], str],
        sort_key: Callable[[Any], float] | None = None,
    ) -> None:
        L.append(f"\n## {title} ({len(items)} entries)\n")
        sorted_items = (
            sorted(items, key=lambda x: sort_key(x), reverse=True) if sort_key else items
        )
        for it in sorted_items:
            L.append(fmt(it))

    def nl(s: str | None) -> str:
        return (s or "").replace("\n", " ⏎ ")

    section(
        "Repeated tasks",
        all_items["repeated_tasks"],
        lambda x: (
            f"- [{js_scalar_text(x.get('occurrences'))}x | {x.get('_batch')}] "
            f"**{x.get('pattern')}**\n"
            f"  - "
            + "\n  - ".join(
                js_slice(nl(e), 0, 180) for e in (x.get("verbatim_examples") or [])
            )
        ),
        lambda x: x.get("occurrences") or 0,
    )

    section(
        "Rewritten prompt families",
        all_items["rewritten_prompts"],
        lambda x: (
            f"- [{js_scalar_text(x.get('occurrences'))}x | {x.get('_batch')}] "
            f"**{x.get('family')}** — "
            f"{js_slice(x.get('why_manually_retyped') or '', 0, 160)}\n"
            f"  - "
            + "\n  - ".join(
                js_slice(nl(e), 0, 220) for e in (x.get("verbatim_examples") or [])
            )
        ),
        lambda x: x.get("occurrences") or 0,
    )

    section(
        "Workflows",
        all_items["workflows"],
        lambda x: (
            f"- [{'SKILL' if x.get('skill_candidate') else '-'} | {x.get('_batch')}] "
            f"**{x.get('name')}** ({js_slice(x.get('frequency_evidence') or '', 0, 100)})\n"
            f"  steps: {js_slice(' → '.join(x.get('steps') or []), 0, 300)}\n"
            f"  tooling: {js_slice(', '.join(x.get('tooling') or []), 0, 150)}"
        ),
    )

    section(
        "Antipatterns",
        all_items["antipatterns"],
        lambda x: (
            f"- [{x.get('_batch')}] **{js_slice(x.get('behavior') or '', 0, 120)}**\n"
            f"  harm: {js_slice(x.get('harm') or '', 0, 140)}\n"
            f"  quote: {js_slice(nl(x.get('evidence_quote')), 0, 200)}"
        ),
    )

    section(
        "Babysitting",
        all_items["babysitting"],
        lambda x: (
            f"- [{js_scalar_text(x.get('count'))}x | {x.get('_batch')}] "
            f"{js_slice(x.get('what_user_had_to_do') or '', 0, 120)} — "
            f"“{js_slice(nl(x.get('quote')), 0, 120)}”"
        ),
        lambda x: x.get("count") or 0,
    )

    section(
        "Model notes",
        all_items["model_notes"],
        lambda x: (
            f"- [{x.get('_batch')}] **{x.get('model')}**: "
            f"{js_slice(x.get('observation') or '', 0, 220)}"
            + (
                f" — “{js_slice(nl(x.get('quote')), 0, 120)}”"
                if x.get("quote")
                else ""
            )
        ),
    )

    section(
        "Memorable quotes",
        all_items["memorable_quotes"],
        lambda x: (
            f"- [{x.get('_batch')}] “{js_slice(nl(x.get('quote')), 0, 200)}”"
            + (
                f" ({js_slice(x.get('translation_en') or '', 0, 120)})"
                if x.get("translation_en")
                else ""
            )
            + f" — {js_slice(x.get('context') or '', 0, 100)}"
        ),
    )

    rollup_body = utf8_replace_surrogates("\n".join(L))
    with open(os.path.join(out, "ROLLUP.md"), "w", encoding="utf-8") as fh:
        fh.write(rollup_body)

    print(
        dump_json_js(
            {
                "batches": batches,
                "sessions": sessions,
                "rollup_kb": js_round(js_len(rollup_body) / 1024),
                "counts": {s: len(all_items[s]) for s in SECTIONS},
            },
            compact=True,
        )
    )


if __name__ == "__main__":
    main()
