#!/usr/bin/env python3
"""Group digest files into batches of ~TARGET bytes, grouped by project, ordered by time.

Usage: python3 make-batches.py [--dir <dir>]
"""
from __future__ import annotations

import json
import math
import os
import re
import sys
from typing import Any

USAGE = """Usage: python3 make-batches.py [--dir <dir>]

  --dir  Directory holding digests/ produced by distill.py; batches/, batches.json and an
         empty evidence/ directory are written back into it (default: ./distilled)"""

DIR = "./distilled"
TARGET = 280 * 1024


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
    """Math.round for nonnegative numbers (half-up)."""
    return int(n + 0.5)


def parse_json_strict(s: str) -> Any:
    def _reject(c: str) -> None:
        raise ValueError(f"non-finite JSON constant: {c}")

    return json.loads(s, parse_constant=_reject)


_SURROGATE_RE = re.compile(r"[\ud800-\udfff]")
_MISSING = object()  # absent property (JS undefined), distinct from JSON null


def js_template_str(v: Any) -> str:
    """JS ${value} string coercion for template literals (not String() on null alone)."""
    if v is _MISSING:
        return "undefined"
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float):
        if math.isinf(v):
            return "Infinity" if v > 0 else "-Infinity"
        if math.isnan(v):
            return "NaN"
        # finite floats: JS prefers integer form when whole
        if v == int(v) and abs(v) < 1e21:
            return str(int(v))
        return str(v)
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        return v
    if isinstance(v, list):
        # Array.prototype.toString → join(","): null/undefined elements → ""
        parts: list[str] = []
        for x in v:
            if x is None or x is _MISSING:
                parts.append("")
            else:
                parts.append(js_template_str(x))
        return ",".join(parts)
    if isinstance(v, dict):
        return "[object Object]"
    return str(v)


def _sanitize_json_floats(obj: Any) -> Any:
    if isinstance(obj, float):
        if math.isinf(obj) or math.isnan(obj):
            return None
        return obj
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


def main() -> None:
    parse_args(sys.argv[1:])
    dig = os.path.join(DIR, "digests")
    os.makedirs(os.path.join(DIR, "batches"), exist_ok=True)
    os.makedirs(os.path.join(DIR, "evidence"), exist_ok=True)

    entries: list[dict[str, Any]] = []
    try:
        names = os.listdir(dig)
    except OSError as e:
        print(f"ERR digests dir {dig}: {e}", file=sys.stderr)
        sys.exit(1)
    for f in names:
        p = os.path.join(dig, f)
        try:
            st = os.stat(p)
        except OSError as e:
            print(f"ERR digests entry {p}: {e}", file=sys.stderr)
            sys.exit(1)
        size = st.st_size
        project = "?"
        first = ""
        try:
            with open(p, encoding="utf-8", errors="replace") as fh:
                d = parse_json_strict(fh.read())
            # JS: null.source throws → catch → "?"; non-null non-objects yield undefined props
            if d is None:
                raise TypeError("Cannot read properties of null")
            if isinstance(d, dict):
                src = d["source"] if "source" in d else _MISSING
                proj = d["project"] if "project" in d else _MISSING
                ft = d["first_ts"] if "first_ts" in d else _MISSING
                first = "" if ft is _MISSING or ft is None else js_template_str(ft)
            else:
                src = _MISSING
                proj = _MISSING
                first = ""
            project = f"{js_template_str(src)}/{js_template_str(proj)}"
        except (OSError, json.JSONDecodeError, ValueError, TypeError):
            # read/parse failures keep project="?" (and top-level null throws into here)
            project = "?"
            first = ""
        entries.append({"file": f, "size": size, "project": project, "first": first})

    entries.sort(key=lambda a: (a["project"], a["first"]))

    batches: list[dict[str, Any]] = []
    cur: list[str] = []
    cur_bytes = 0
    cur_proj = ""

    def flush() -> None:
        nonlocal cur, cur_bytes
        if not cur:
            return
        bid = f"batch-{str(len(batches) + 1).zfill(3)}"
        batches.append(
            {
                "id": bid,
                "project_hint": cur_proj,
                "files": list(cur),
                "bytes": cur_bytes,
            }
        )
        cur = []
        cur_bytes = 0

    for e in entries:
        if cur and (
            cur_bytes + e["size"] > TARGET
            or (cur_proj != e["project"] and cur_bytes > TARGET / 2)
        ):
            flush()
        if not cur:
            cur_proj = e["project"]
        elif cur_proj != e["project"]:
            cur_proj = "mixed"
        cur.append(e["file"])
        cur_bytes += e["size"]
    flush()

    for b in batches:
        out = {
            "id": b["id"],
            "project_hint": b["project_hint"],
            "digest_dir": os.path.join(DIR, "digests"),
            "files": b["files"],
        }
        path = os.path.join(DIR, "batches", f"{b['id']}.json")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(dump_json_js(out, indent=1))

    index = [
        {
            "id": b["id"],
            "project_hint": b["project_hint"],
            "n": len(b["files"]),
            "kb": js_round(b["bytes"] / 1024),
        }
        for b in batches
    ]
    with open(os.path.join(DIR, "batches.json"), "w", encoding="utf-8") as fh:
        fh.write(dump_json_js(index, indent=1))

    print(
        dump_json_js(
            {"batches": len(batches), "digests": len(entries)},
            compact=True,
        )
    )


if __name__ == "__main__":
    main()
