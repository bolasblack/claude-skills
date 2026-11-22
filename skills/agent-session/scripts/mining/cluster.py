#!/usr/bin/env python3
"""Cluster near-duplicate user prompts from prompts.jsonl.

Usage: python3 cluster.py [--dir <dir>]
Outputs: clusters.json (repeated prompt families), short-prompts.json (exact-dup short prompts)
"""
from __future__ import annotations

import json
import math
import os
import re
import sys
from typing import Any

USAGE = """Usage: python3 cluster.py [--dir <dir>]

  --dir  Directory holding prompts.jsonl produced by distill.py; clusters.json and
         short-prompts.json are written back into it (default: ./distilled)"""

DIR = "./distilled"

# Exact ECMAScript WhiteSpace + LineTerminator (JS /\s/)
_JS_WS_CHARS = (
    "\t\n\v\f\r "
    "\u00a0\u1680"
    "\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a"
    "\u2028\u2029\u202f\u205f\u3000\ufeff"
)
_JS_WS_CLASS = (
    r"\t\n\v\f\r "
    r"\u00a0\u1680"
    r"\u2000-\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
)

# ASCII-aware word class matching JS \w in typical (non-unicode) regex mode for these patterns
_RE_CODE = re.compile(r"```[\s\S]*?```")
_RE_URL = re.compile(rf"https?://[^{_JS_WS_CLASS}]+")
_RE_UUID = re.compile(
    r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
)
_RE_PATH = re.compile(r"(?:/[\w.@\-]+){2,}", re.ASCII)
_RE_HASH = re.compile(r"\b[0-9a-f]{7,40}\b", re.ASCII)
_RE_DIGITS = re.compile(r"\d+", re.ASCII)
_RE_WS = re.compile(rf"[{_JS_WS_CLASS}]+")
_RE_LATIN = re.compile(r"[a-z<>][\w<>\-.]*", re.ASCII)
_RE_CJK = re.compile(r"[\u4e00-\u9fff\u3040-\u30ff]+")


def js_trim(s: str) -> str:
    """JS String.prototype.trim() using the ECMAScript whitespace set."""
    return s.strip(_JS_WS_CHARS)


def parse_json_strict(s: str) -> Any:
    def _reject(c: str) -> None:
        raise ValueError(f"non-finite JSON constant: {c}")

    return json.loads(s, parse_constant=_reject)


def js_len(s: str) -> int:
    return len(s.encode("utf-16-le", errors="surrogatepass")) // 2


def js_slice(s: str, start: int, end: int | None = None) -> str:
    u16 = s.encode("utf-16-le", errors="surrogatepass")
    start_b = max(0, start) * 2
    end_b = len(u16) if end is None else max(0, end) * 2
    return u16[start_b:end_b].decode("utf-16-le", errors="surrogatepass")


_SURROGATE_RE = re.compile(r"[\ud800-\udfff]")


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


def normalize(t: str) -> str:
    t = t.lower()
    t = _RE_CODE.sub(" <code> ", t)
    t = _RE_URL.sub(" <url> ", t)
    t = _RE_UUID.sub(" <uuid> ", t)
    t = _RE_PATH.sub(" <path> ", t)
    t = _RE_HASH.sub(" <hash> ", t)
    t = _RE_DIGITS.sub(" <n> ", t)
    t = _RE_WS.sub(" ", t)
    return js_trim(t)


def tokens(t: str) -> list[str]:
    out: list[str] = []
    out.extend(_RE_LATIN.findall(t))
    for run in _RE_CJK.findall(t):
        if len(run) == 1:
            out.append(run)
        for i in range(len(run) - 1):
            out.append(run[i : i + 2])
    return out


def jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 0.0
    inter = len(a & b)
    return inter / (len(a) + len(b) - inter)


def main() -> None:
    parse_args(sys.argv[1:])
    path = os.path.join(DIR, "prompts.jsonl")
    with open(path, encoding="utf-8", errors="replace") as fh:
        raw = fh.read()
    prompts: list[dict[str, Any]] = [
        parse_json_strict(l) for l in raw.split("\n") if l
    ]

    # pass 1: exact normalized duplicates
    # projects/sessions/months: dict keys preserve first-seen order (JS Set)
    families: dict[str, dict[str, Any]] = {}
    for p in prompts:
        norm = normalize(p.get("text") or "")
        if not norm:
            continue
        f = families.get(norm)
        if not f:
            f = {
                "key": js_slice(norm, 0, 80),
                "norm": norm,
                "count": 0,
                "sessions": {},
                "projects": {},
                "months": {},
                "examples": [],
                "tokset": set(tokens(norm)),
            }
            families[norm] = f
        f["count"] += p.get("repeat") or 1
        f["sessions"][p["session"]] = True
        f["projects"][f"{p.get('source')}/{p.get('project')}"] = True
        if p.get("ts"):
            f["months"][p["ts"][:7]] = True
        if len(f["examples"]) < 3:
            f["examples"].append(p)

    # pass 2: merge near-duplicates
    fam_list = [f for f in families.values() if js_len(f["norm"]) >= 20]
    buckets: dict[str, list[dict[str, Any]]] = {}
    for f in fam_list:
        sig = "|".join(tokens(f["norm"])[:4])
        buckets.setdefault(sig, []).append(f)

    merged: list[dict[str, Any]] = []
    for arr in buckets.values():
        used = [False] * len(arr)
        for i in range(len(arr)):
            if used[i]:
                continue
            base = arr[i]
            for j in range(i + 1, len(arr)):
                if used[j]:
                    continue
                if jaccard(base["tokset"], arr[j]["tokset"]) >= 0.7:
                    base["count"] += arr[j]["count"]
                    for s in arr[j]["sessions"]:
                        base["sessions"][s] = True
                    for s in arr[j]["projects"]:
                        base["projects"][s] = True
                    for m in arr[j]["months"]:
                        base["months"][m] = True
                    if len(base["examples"]) < 5:
                        base["examples"].extend(arr[j]["examples"][:2])
                    used[j] = True
            merged.append(base)

    repeated = [
        f
        for f in merged
        if f["count"] >= 3 or len(f["sessions"]) >= 2
    ]
    repeated.sort(
        key=lambda f: (-len(f["sessions"]), -f["count"])
    )
    repeated = repeated[:400]
    out_clusters = [
        {
            "occurrences": f["count"],
            "distinct_sessions": len(f["sessions"]),
            "projects": list(f["projects"].keys()),
            "months": sorted(f["months"].keys()),
            "normalized": js_slice(f["norm"], 0, 300),
            "examples": [
                {
                    "project": e.get("project"),
                    "ts": e.get("ts"),
                    "text": js_slice(e.get("text") or "", 0, 600),
                }
                for e in f["examples"]
            ],
        }
        for f in repeated
    ]
    # Omit ts from examples if missing (undefined in TS → omitted)
    for c in out_clusters:
        for e in c["examples"]:
            if e.get("ts") is None:
                del e["ts"]

    with open(os.path.join(DIR, "clusters.json"), "w", encoding="utf-8") as fh:
        fh.write(dump_json_js(out_clusters, indent=1))

    short_counts: dict[str, dict[str, Any]] = {}
    for p in prompts:
        t = js_trim(p.get("text") or "")
        if js_len(t) >= 40 or not t:
            continue
        e = short_counts.get(t) or {"count": 0, "sessions": {}}
        e["count"] += p.get("repeat") or 1
        e["sessions"][p["session"]] = True
        short_counts[t] = e

    short_top = [
        (t, v)
        for t, v in short_counts.items()
        if v["count"] >= 5
    ]
    short_top.sort(key=lambda kv: -kv[1]["count"])
    short_top = short_top[:150]
    out_short = [
        {"text": t, "count": v["count"], "sessions": len(v["sessions"])}
        for t, v in short_top
    ]
    with open(os.path.join(DIR, "short-prompts.json"), "w", encoding="utf-8") as fh:
        fh.write(dump_json_js(out_short, indent=1))

    print(
        dump_json_js(
            {
                "prompts": len(prompts),
                "families": len(families),
                "merged": len(merged),
                "repeated": len(out_clusters),
                "short": len(out_short),
            },
            compact=True,
        )
    )


if __name__ == "__main__":
    main()
