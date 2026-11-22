"""Public-CLI tests for cluster.py — subprocess only."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MINING = Path(__file__).resolve().parent
SCRIPT = MINING / "cluster.py"
PY = sys.executable


def run_cluster(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PY, "-B", str(SCRIPT), *args],
        capture_output=True,
        text=True,
    )


def write_prompts(path: Path, rows: list[dict]) -> None:
    path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows),
        encoding="utf-8",
    )


class ClusterTest(unittest.TestCase):
    def test_exact_families_and_short_prompts(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-cluster-") as root:
            root_p = Path(root)
            long_text = "please review the pull request carefully and check tests " * 2
            write_prompts(
                root_p / "prompts.jsonl",
                [
                    {
                        "source": "claude",
                        "project": "a",
                        "ts": "2026-03-01T00:00:00Z",
                        "session": "s1",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": long_text,
                    },
                    {
                        "source": "claude",
                        "project": "b",
                        "ts": "2026-03-02T00:00:00Z",
                        "session": "s2",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": long_text,
                    },
                    {
                        "source": "claude",
                        "project": "a",
                        "ts": "2026-03-03T00:00:00Z",
                        "session": "s3",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": long_text,
                    },
                    # short prompts: exact match, count via repeat
                    {
                        "source": "claude",
                        "project": "a",
                        "session": "s1",
                        "kind": "prompt",
                        "repeat": 3,
                        "text": "ok continue",
                    },
                    {
                        "source": "claude",
                        "project": "a",
                        "session": "s2",
                        "kind": "prompt",
                        "repeat": 2,
                        "text": "ok continue",
                    },
                    {
                        "source": "claude",
                        "project": "a",
                        "session": "s4",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": "ship it",
                    },
                ],
            )

            proc = run_cluster("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)

            clusters = json.loads((root_p / "clusters.json").read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(clusters), 1)
            top = clusters[0]
            self.assertEqual(top["occurrences"], 3)
            self.assertEqual(top["distinct_sessions"], 3)
            self.assertIn("normalized", top)
            self.assertTrue(len(top["examples"]) >= 1)

            shorts = json.loads(
                (root_p / "short-prompts.json").read_text(encoding="utf-8")
            )
            # "ok continue" has count 5 → included; "ship it" has 1 → excluded
            texts = {s["text"]: s for s in shorts}
            self.assertIn("ok continue", texts)
            self.assertEqual(texts["ok continue"]["count"], 5)
            self.assertEqual(texts["ok continue"]["sessions"], 2)
            self.assertNotIn("ship it", texts)

            summary = json.loads(proc.stdout.strip())
            self.assertEqual(summary["prompts"], 6)
            self.assertEqual(summary["short"], 1)

    def test_normalization_collapses_paths_and_uuids(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-cluster-norm-") as root:
            root_p = Path(root)
            t1 = (
                "open /home/user/proj/file.ts and check uuid "
                "12345678-1234-1234-1234-123456789abc then hash abcdef0"
            )
            t2 = (
                "open /var/other/repo/main.ts and check uuid "
                "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee then hash deadbeef"
            )
            # pad to >= 20 after normalize
            write_prompts(
                root_p / "prompts.jsonl",
                [
                    {
                        "source": "claude",
                        "project": "p",
                        "session": f"s{i}",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": t,
                        "ts": f"2026-04-0{i}T00:00:00Z",
                    }
                    for i, t in enumerate([t1, t2, t1], start=1)
                ],
            )
            proc = run_cluster("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            clusters = json.loads((root_p / "clusters.json").read_text(encoding="utf-8"))
            # After normalize, t1 and t2 may merge via jaccard or exact if identical norm
            self.assertGreaterEqual(len(clusters), 1)
            # all three should land in one family or near-dup cluster
            total_occ = sum(c["occurrences"] for c in clusters)
            self.assertGreaterEqual(total_occ, 3)
            norm = clusters[0]["normalized"]
            self.assertIn("<path>", norm)
            self.assertIn("<uuid>", norm)


class ClusterOrderAndAsciiTest(unittest.TestCase):
    def test_projects_preserve_first_seen_order(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-order-") as root:
            root_p = Path(root)
            # Same long prompt across three projects in fixed arrival order
            text = "please review the pull request carefully and check the tests suite now"
            write_prompts(
                root_p / "prompts.jsonl",
                [
                    {
                        "source": "claude",
                        "project": "zebra",
                        "session": "s1",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": text,
                        "ts": "2026-01-01T00:00:00Z",
                    },
                    {
                        "source": "claude",
                        "project": "alpha",
                        "session": "s2",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": text,
                        "ts": "2026-01-02T00:00:00Z",
                    },
                    {
                        "source": "claude",
                        "project": "middle",
                        "session": "s3",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": text,
                        "ts": "2026-01-03T00:00:00Z",
                    },
                ],
            )
            env = os.environ.copy()
            env["PYTHONHASHSEED"] = "0"
            proc = subprocess.run(
                [PY, "-B", str(SCRIPT), "--dir", str(root_p)],
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            clusters = json.loads((root_p / "clusters.json").read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(clusters), 1)
            self.assertEqual(
                clusters[0]["projects"],
                ["claude/zebra", "claude/alpha", "claude/middle"],
            )

    def test_near_duplicate_merge_keeps_both_families_projects(self) -> None:
        # Two near-duplicate long prompts (same first-4 token bucket, jaccard high)
        # Distinct projects must all appear after merge.
        t1 = "please review the pull request carefully and verify the test suite now"
        t2 = "please review the pull request carefully and verify the test suites now"
        with tempfile.TemporaryDirectory(prefix="agent-session-merge-proj-") as root:
            root_p = Path(root)
            write_prompts(
                root_p / "prompts.jsonl",
                [
                    {
                        "source": "claude",
                        "project": "proj_a",
                        "session": "s1",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": t1,
                        "ts": "2026-01-01T00:00:00Z",
                    },
                    {
                        "source": "claude",
                        "project": "proj_b",
                        "session": "s2",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": t1,
                        "ts": "2026-01-02T00:00:00Z",
                    },
                    {
                        "source": "claude",
                        "project": "proj_c",
                        "session": "s3",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": t2,
                        "ts": "2026-01-03T00:00:00Z",
                    },
                    {
                        "source": "claude",
                        "project": "proj_d",
                        "session": "s4",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": t2,
                        "ts": "2026-01-04T00:00:00Z",
                    },
                ],
            )
            env = os.environ.copy()
            env["PYTHONHASHSEED"] = "0"
            proc = subprocess.run(
                [PY, "-B", str(SCRIPT), "--dir", str(root_p)],
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            clusters = json.loads((root_p / "clusters.json").read_text(encoding="utf-8"))
            self.assertEqual(len(clusters), 1)
            self.assertEqual(clusters[0]["occurrences"], 4)
            self.assertEqual(clusters[0]["distinct_sessions"], 4)
            # Expect merge of the two near-dup families → all four projects first-seen order
            self.assertEqual(
                clusters[0]["projects"],
                [
                    "claude/proj_a",
                    "claude/proj_b",
                    "claude/proj_c",
                    "claude/proj_d",
                ],
            )

    def test_ascii_digit_and_hash_normalization(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-ascii-") as root:
            root_p = Path(root)
            # Arabic-Indic digits should stay; ASCII digits -> <n>; hash next to CJK -> <hash>
            text = (
                "count ١٢٣ and ascii 42 then hash deadbeef\u4e2d\u6587 more words for length"
            )
            write_prompts(
                root_p / "prompts.jsonl",
                [
                    {
                        "source": "claude",
                        "project": "p",
                        "session": f"s{i}",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": text,
                        "ts": f"2026-06-0{i}T00:00:00Z",
                    }
                    for i in (1, 2, 3)
                ],
            )
            proc = run_cluster("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            clusters = json.loads((root_p / "clusters.json").read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(clusters), 1)
            norm = clusters[0]["normalized"]
            self.assertIn("١٢٣", norm)
            self.assertIn("<n>", norm)
            self.assertNotIn("42", norm)
            self.assertIn("<hash>", norm)
            self.assertNotIn("deadbeef", norm)


class ClusterJsWhitespaceTest(unittest.TestCase):
    def test_js_whitespace_feff_and_u0085(self) -> None:
        feff = "\ufeff"
        nel = "\u0085"
        with tempfile.TemporaryDirectory(prefix="agent-session-cl-ws-") as root:
            root_p = Path(root)
            # Long enough for clusters; FEFF → space; NEL kept (distinct wording so no near-merge)
            text_feff = f"alpha{feff}beta gamma delta epsilon zeta eta"
            text_nel = f"unique{nel}nelphrase omega sigma tau rho phi chi psi"
            # URL followed by FEFF then more text — URL \\S+ stops at FEFF
            text_url = f"see https://example.com/path{feff}after-url more words here"
            # short prompt: FEFF trims; NEL does not
            short_feff = f"{feff}ok short{feff}"
            short_nel = f"{nel}ok short{nel}"
            rows = []
            for i, text in enumerate([text_feff, text_feff, text_feff], start=1):
                rows.append(
                    {
                        "source": "claude",
                        "project": "p",
                        "session": f"sf{i}",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": text,
                        "ts": f"2026-08-0{i}T00:00:00Z",
                    }
                )
            for i, text in enumerate([text_nel, text_nel, text_nel], start=1):
                rows.append(
                    {
                        "source": "claude",
                        "project": "p",
                        "session": f"sn{i}",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": text,
                        "ts": f"2026-08-1{i}T00:00:00Z",
                    }
                )
            for i in range(3):
                rows.append(
                    {
                        "source": "claude",
                        "project": "p",
                        "session": f"su{i}",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": text_url,
                        "ts": f"2026-09-0{i+1}T00:00:00Z",
                    }
                )
            rows.append(
                {
                    "source": "claude",
                    "project": "p",
                    "session": "ss1",
                    "kind": "prompt",
                    "repeat": 5,
                    "text": short_feff,
                }
            )
            rows.append(
                {
                    "source": "claude",
                    "project": "p",
                    "session": "ss2",
                    "kind": "prompt",
                    "repeat": 5,
                    "text": short_nel,
                }
            )
            write_prompts(root_p / "prompts.jsonl", rows)
            proc = run_cluster("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            clusters = json.loads(
                (root_p / "clusters.json").read_text(encoding="utf-8")
            )
            norms = [c["normalized"] for c in clusters]
            # FEFF family → spaces; no BOM in normalized
            feff_norm = next(n for n in norms if "alpha beta" in n)
            self.assertNotIn(feff, feff_norm)
            self.assertIn("alpha beta", feff_norm)
            # NEL preserved in normalized text (not collapsed as whitespace)
            nel_norm = next(n for n in norms if nel in n)
            self.assertIn(f"unique{nel}nelphrase", nel_norm)
            # URL stopped at FEFF → after-url retained
            url_norm = next(n for n in norms if "after-url" in n)
            self.assertIn("<url>", url_norm)
            self.assertIn("after-url", url_norm)

            shorts = json.loads(
                (root_p / "short-prompts.json").read_text(encoding="utf-8")
            )
            short_texts = {s["text"] for s in shorts}
            self.assertIn("ok short", short_texts)
            self.assertIn(f"{nel}ok short{nel}", short_texts)
            self.assertNotIn(short_feff, short_texts)


class ClusterInfinityTest(unittest.TestCase):
    def test_overflow_repeat_serializes_occurrences_as_null(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-cl-inf-") as root:
            root_p = Path(root)
            text = "please review the pull request carefully for overflow count cases"
            # Legal JSON number that becomes Infinity in both runtimes
            (root_p / "prompts.jsonl").write_text(
                '{"source":"claude","project":"p","session":"s1","kind":"prompt",'
                f'"repeat":1e400,"text":{json.dumps(text)}}}\n',
                encoding="utf-8",
            )
            proc = run_cluster("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            raw = (root_p / "clusters.json").read_text(encoding="utf-8")
            self.assertNotIn("Infinity", raw)
            clusters = json.loads(raw)  # stdlib strict enough for this file
            self.assertEqual(len(clusters), 1)
            self.assertIsNone(clusters[0]["occurrences"])


class ClusterStrictJsonTest(unittest.TestCase):
    def test_nan_prompt_line_exits_nonzero(self) -> None:
        """Regression: NaN on prompts line exits nonzero (already GREEN production)."""
        with tempfile.TemporaryDirectory(prefix="agent-session-cl-nan-") as root:
            root_p = Path(root)
            (root_p / "prompts.jsonl").write_text(
                '{"source":"claude","project":"p","session":"s1","kind":"prompt",'
                '"repeat":1,"text":"hi","score":NaN}\n',
                encoding="utf-8",
            )
            proc = run_cluster("--dir", str(root_p))
            self.assertNotEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)


class ClusterUtf8ReplaceTest(unittest.TestCase):
    def test_invalid_utf8_in_prompt_text_decodes_to_fffd(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-cl-utf8-") as root:
            root_p = Path(root)
            expected = "hello\ufffd world enough length here xx"
            # prompts.jsonl with invalid byte inside text string
            line = (
                b'{"source":"claude","project":"p","session":"s1","kind":"prompt",'
                b'"repeat":5,"text":"hello\xff world enough length here xx"}\n'
            )
            (root_p / "prompts.jsonl").write_bytes(line)
            proc = run_cluster("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            shorts = json.loads(
                (root_p / "short-prompts.json").read_text(encoding="utf-8")
            )
            clusters = json.loads((root_p / "clusters.json").read_text(encoding="utf-8"))
            self.assertEqual(len(clusters), 1)
            self.assertEqual(len(shorts), 1)
            self.assertEqual(shorts[0]["text"], expected)
            self.assertEqual(shorts[0]["count"], 5)
            self.assertEqual(shorts[0]["sessions"], 1)
            self.assertEqual(clusters[0]["occurrences"], 5)
            self.assertEqual(clusters[0]["distinct_sessions"], 1)
            self.assertIn(expected, clusters[0]["normalized"])
            self.assertEqual(clusters[0]["examples"][0]["text"], expected)


class ClusterSurrogateSliceTest(unittest.TestCase):
    def test_normalized_slice_may_end_on_lone_high_surrogate(self) -> None:
        # After lowercasing, first 300 UTF-16 units of "x" + emoji*… end mid-pair
        emoji = "\U0001f600"
        text = "x" + emoji * 200  # plenty past 300 units after normalize
        with tempfile.TemporaryDirectory(prefix="agent-session-cl-surr-") as root:
            root_p = Path(root)
            write_prompts(
                root_p / "prompts.jsonl",
                [
                    {
                        "source": "claude",
                        "project": "p",
                        "session": f"s{i}",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": text,
                        "ts": f"2026-07-0{i}T00:00:00Z",
                    }
                    for i in (1, 2, 3)
                ],
            )
            proc = run_cluster("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            raw = (root_p / "clusters.json").read_text(encoding="utf-8")
            clusters = json.loads(raw)
            self.assertGreaterEqual(len(clusters), 1)
            norm = clusters[0]["normalized"]
            self.assertEqual(ord(norm[-1]), 0xD83D)
            self.assertIn("\\ud83d", raw.lower())


class ClusterUtf16ShortTest(unittest.TestCase):
    def test_emoji_short_prompt_threshold_is_utf16(self) -> None:
        # 20 emoji * 5 sessions: code points=20 (<40) but UTF-16 units=40 (>=40) → exclude
        emoji = "\U0001f600"
        text = emoji * 20
        with tempfile.TemporaryDirectory(prefix="agent-session-short-utf16-") as root:
            root_p = Path(root)
            write_prompts(
                root_p / "prompts.jsonl",
                [
                    {
                        "source": "claude",
                        "project": "p",
                        "session": f"s{i}",
                        "kind": "prompt",
                        "repeat": 1,
                        "text": text,
                    }
                    for i in range(5)
                ],
            )
            proc = run_cluster("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            shorts = json.loads(
                (root_p / "short-prompts.json").read_text(encoding="utf-8")
            )
            self.assertEqual(shorts, [])


if __name__ == "__main__":
    unittest.main()
