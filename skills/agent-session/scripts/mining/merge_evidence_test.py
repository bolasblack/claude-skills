"""Public-CLI tests for merge-evidence.py — subprocess only."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MINING = Path(__file__).resolve().parent
SCRIPT = MINING / "merge-evidence.py"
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


def run_merge(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PY, "-B", str(SCRIPT), *args],
        capture_output=True,
        text=True,
    )


def empty_evidence(batch_id: str, sessions_read: int = 1) -> dict:
    d = {"batch_id": batch_id, "sessions_read": sessions_read}
    for s in SECTIONS:
        d[s] = []
    return d


def write_batch_index(directory: Path, *counts: int) -> None:
    batches = [
        {"id": f"batch-{number:03d}", "n": count}
        for number, count in enumerate(counts, start=1)
    ]
    (directory / "batches.json").write_text(json.dumps(batches), encoding="utf-8")


class MergeEvidenceTest(unittest.TestCase):
    def test_merges_sections_and_rollup(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-merge-") as root:
            root_p = Path(root)
            ev = root_p / "evidence"
            ev.mkdir()
            write_batch_index(root_p, 2, 1)

            b1 = empty_evidence("batch-001", 2)
            b1["task_categories"] = [
                {
                    "category": "Bug Fix",
                    "session_count": 3,
                    "example": "fixed flaky test in ci",
                }
            ]
            b1["repeated_tasks"] = [
                {
                    "pattern": "rerun tests",
                    "occurrences": 5,
                    "projects": ["p"],
                    "verbatim_examples": ["run tests again\nplease"],
                }
            ]
            b1["workflows"] = [
                {
                    "name": "ship",
                    "trigger": "ready",
                    "steps": ["test", "pr"],
                    "tooling": ["gh"],
                    "frequency_evidence": "often",
                    "skill_candidate": True,
                    "rationale": "yes",
                }
            ]
            b1["babysitting"] = [
                {
                    "what_user_had_to_do": "nudge",
                    "quote": "please continue",
                    "count": 2,
                }
            ]
            b1["memorable_quotes"] = [
                {
                    "quote": "do it right",
                    "translation_en": "do it right",
                    "context": "quality",
                    "digest_file": "x.json",
                }
            ]

            b2 = empty_evidence("batch-002", 1)
            b2["task_categories"] = [
                {
                    "category": "bug-fix",
                    "session_count": 1,
                    "example": "another bug",
                }
            ]
            b2["antipatterns"] = [
                {
                    "behavior": "blind retry",
                    "evidence_quote": "try again",
                    "harm": "waste",
                    "seen_in": ["a.json"],
                }
            ]
            b2["model_notes"] = [
                {
                    "model": "opus",
                    "observation": "better",
                    "quote": "switch to opus",
                }
            ]
            b2["rewritten_prompts"] = [
                {
                    "family": "review",
                    "why_manually_retyped": "habit",
                    "verbatim_examples": ["review this"],
                    "occurrences": 4,
                }
            ]

            # Write out of order to ensure filename sort
            (ev / "batch-002.json").write_text(
                json.dumps(b2, ensure_ascii=False), encoding="utf-8"
            )
            (ev / "batch-001.json").write_text(
                json.dumps(b1, ensure_ascii=False), encoding="utf-8"
            )

            proc = run_merge("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)

            merged = root_p / "merged"
            for s in SECTIONS:
                self.assertTrue((merged / f"{s}.json").is_file(), s)

            cats = json.loads((merged / "task_categories.json").read_text(encoding="utf-8"))
            self.assertEqual(len(cats), 2)
            self.assertEqual(cats[0]["_batch"], "batch-001")
            self.assertEqual(cats[1]["_batch"], "batch-002")

            rollup = (merged / "ROLLUP.md").read_text(encoding="utf-8")
            self.assertIn("# Evidence rollup — 2 batches, 3 sessions read", rollup)
            self.assertIn("## Task categories", rollup)
            self.assertIn("**bug-fix**: 4", rollup)  # 3+1 aggregated
            self.assertIn("## Repeated tasks", rollup)
            self.assertIn("rerun tests", rollup)
            self.assertIn(" ⏎ ", rollup)  # newline replacement in examples
            self.assertIn("## Workflows", rollup)
            self.assertIn("[SKILL", rollup)
            self.assertIn("## Antipatterns", rollup)
            self.assertIn("## Babysitting", rollup)
            self.assertIn("## Model notes", rollup)
            self.assertIn("## Memorable quotes", rollup)

            summary = json.loads(proc.stdout.strip())
            self.assertEqual(summary["batches"], 2)
            self.assertEqual(summary["sessions"], 3)
            self.assertEqual(summary["counts"]["task_categories"], 2)
            self.assertEqual(summary["counts"]["antipatterns"], 1)


class MergeEvidenceFailClosedTest(unittest.TestCase):
    def test_incomplete_or_inconsistent_batch_evidence_produces_no_rollup(self) -> None:
        cases = [
            ("missing batch", (), "missing evidence for batch-002"),
            ("copied batch", ("batch-001", 1), "batch-001"),
            ("wrong count", ("batch-002", 1), "batch-002"),
            ("unexpected batch", ("batch-003", 2), "batch-003"),
        ]
        for label, second_batch, detail in cases:
            with self.subTest(label), tempfile.TemporaryDirectory() as root:
                directory = Path(root)
                write_batch_index(directory, 1, 2)
                evidence = directory / "evidence"
                evidence.mkdir()
                (evidence / "batch-001.json").write_text(json.dumps(empty_evidence("batch-001")))
                if second_batch:
                    (evidence / "batch-002.json").write_text(json.dumps(empty_evidence(*second_batch)))

                result = run_merge("--dir", root)

                self.assertEqual(1, result.returncode, result.stdout)
                self.assertIn(detail, result.stderr)
                self.assertFalse((directory / "merged" / "ROLLUP.md").exists())

    def test_fractional_session_count_cannot_round_to_the_manifest_count(self) -> None:
        with tempfile.TemporaryDirectory() as root:
            directory = Path(root)
            write_batch_index(directory, 1)
            evidence = directory / "evidence"
            evidence.mkdir()
            (evidence / "batch-001.json").write_text(
                '{"batch_id":"batch-001","sessions_read":1.00000000000000001}',
                encoding="utf-8",
            )

            result = run_merge("--dir", root)

            self.assertEqual(1, result.returncode, result.stdout)
            self.assertIn("expected 1 sessions", result.stderr)
            self.assertFalse((directory / "merged" / "ROLLUP.md").exists())

    def test_missing_evidence_dir_exits_nonzero(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-no-ev-") as root:
            root_p = Path(root)
            write_batch_index(root_p, 1)
            proc = run_merge("--dir", str(root_p))
            self.assertNotEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
            self.assertNotIn('"batches":', proc.stdout)


class MergeEvidenceNumberParityTest(unittest.TestCase):
    def test_js_shortest_round_trip_decimal_for_large_integers(self) -> None:
        """JS Number shortest decimal: 1000000000000000128 → 1000000000000000100."""
        token = "1000000000000000128"
        expected = 1000000000000000100
        with tempfile.TemporaryDirectory(prefix="agent-session-merge-dec-") as root:
            root_p = Path(root)
            ev = root_p / "evidence"
            ev.mkdir()
            write_batch_index(root_p, 1)
            (ev / "batch-001.json").write_text(
                f'{{"batch_id":"batch-001","sessions_read":1,'
                f'"task_categories":[{{"category":"a","session_count":{token},'
                f'"example":"e"}}],'
                f'"repeated_tasks":[{{"pattern":"rp","occurrences":{token},'
                f'"projects":["p"],"verbatim_examples":["v"]}}],'
                f'"rewritten_prompts":[{{"family":"f","why_manually_retyped":"w",'
                f'"verbatim_examples":["v"],"occurrences":{token}}}],'
                f'"workflows":[],"antipatterns":[],'
                f'"babysitting":[{{"what_user_had_to_do":"n","quote":"q",'
                f'"count":{token}}}],'
                f'"model_notes":[],"memorable_quotes":[]}}\n',
                encoding="utf-8",
            )
            proc = run_merge("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            cats = json.loads(
                (root_p / "merged" / "task_categories.json").read_text(encoding="utf-8")
            )
            self.assertEqual(cats[0]["session_count"], expected)
            rep = json.loads(
                (root_p / "merged" / "repeated_tasks.json").read_text(encoding="utf-8")
            )
            self.assertEqual(rep[0]["occurrences"], expected)
            rew = json.loads(
                (root_p / "merged" / "rewritten_prompts.json").read_text(encoding="utf-8")
            )
            self.assertEqual(rew[0]["occurrences"], expected)
            baby = json.loads(
                (root_p / "merged" / "babysitting.json").read_text(encoding="utf-8")
            )
            self.assertEqual(baby[0]["count"], expected)

            for name in (
                "task_categories",
                "repeated_tasks",
                "rewritten_prompts",
                "babysitting",
            ):
                raw = (root_p / "merged" / f"{name}.json").read_text(encoding="utf-8")
                self.assertNotIn(token, raw, name)
                self.assertIn(str(expected), raw, name)

            rollup = (root_p / "merged" / "ROLLUP.md").read_text(encoding="utf-8")
            self.assertIn(f"**a**: {expected}", rollup)
            self.assertIn(f"[{expected}x | batch-001]", rollup)
            self.assertNotIn(token, rollup)

    def test_js_number_integral_float_and_unsafe_integer(self) -> None:
        """TS JSON.parse/Number: 1.0 → 1; 9007199254740993 → 9007199254740992."""
        with tempfile.TemporaryDirectory(prefix="agent-session-merge-num-") as root:
            root_p = Path(root)
            ev = root_p / "evidence"
            ev.mkdir()
            write_batch_index(root_p, 1, 1)
            # batch-001: lexical integral float 1.0; batch-002: unsafe bare integer
            (ev / "batch-001.json").write_text(
                '{"batch_id":"batch-001","sessions_read":1.0,'
                '"task_categories":[{"category":"a","session_count":1.0,"example":"e"}],'
                '"repeated_tasks":[{"pattern":"rp","occurrences":1.0,'
                '"projects":["p"],"verbatim_examples":["v"]}],'
                '"rewritten_prompts":[{"family":"f","why_manually_retyped":"w",'
                '"verbatim_examples":["v"],"occurrences":1.0}],'
                '"workflows":[],"antipatterns":[],'
                '"babysitting":[{"what_user_had_to_do":"n","quote":"q","count":1.0}],'
                '"model_notes":[],"memorable_quotes":[]}\n',
                encoding="utf-8",
            )
            (ev / "batch-002.json").write_text(
                '{"batch_id":"batch-002","sessions_read":1,'
                '"task_categories":[{"category":"b","session_count":9007199254740993,'
                '"example":"e"}],'
                '"repeated_tasks":[{"pattern":"rp2","occurrences":9007199254740993,'
                '"projects":["p"],"verbatim_examples":["v"]}],'
                '"rewritten_prompts":[{"family":"f2","why_manually_retyped":"w",'
                '"verbatim_examples":["v"],"occurrences":9007199254740993}],'
                '"workflows":[],"antipatterns":[],'
                '"babysitting":[{"what_user_had_to_do":"n2","quote":"q",'
                '"count":9007199254740993}],'
                '"model_notes":[],"memorable_quotes":[]}\n',
                encoding="utf-8",
            )
            proc = run_merge("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)

            cats = json.loads(
                (root_p / "merged" / "task_categories.json").read_text(encoding="utf-8")
            )
            by_cat = {c["category"]: c for c in cats}
            self.assertEqual(by_cat["a"]["session_count"], 1)
            self.assertEqual(by_cat["b"]["session_count"], 9007199254740992)
            self.assertIsInstance(by_cat["a"]["session_count"], int)
            self.assertIsInstance(by_cat["b"]["session_count"], int)

            rep = json.loads(
                (root_p / "merged" / "repeated_tasks.json").read_text(encoding="utf-8")
            )
            self.assertEqual(
                {r["pattern"]: r["occurrences"] for r in rep},
                {"rp": 1, "rp2": 9007199254740992},
            )
            rew = json.loads(
                (root_p / "merged" / "rewritten_prompts.json").read_text(encoding="utf-8")
            )
            self.assertEqual(
                {r["family"]: r["occurrences"] for r in rew},
                {"f": 1, "f2": 9007199254740992},
            )
            baby = json.loads(
                (root_p / "merged" / "babysitting.json").read_text(encoding="utf-8")
            )
            self.assertEqual(
                sorted(b["count"] for b in baby),
                [1, 9007199254740992],
            )

            # raw files must not keep Python float spelling
            for name in (
                "task_categories",
                "repeated_tasks",
                "rewritten_prompts",
                "babysitting",
            ):
                raw = (root_p / "merged" / f"{name}.json").read_text(encoding="utf-8")
                self.assertNotIn("1.0", raw, name)
                self.assertNotIn("9007199254740993", raw, name)

            rollup = (root_p / "merged" / "ROLLUP.md").read_text(encoding="utf-8")
            self.assertIn("**a**: 1", rollup)
            self.assertIn(f"**b**: {9007199254740992}", rollup)
            self.assertIn("[1x | batch-001]", rollup)
            self.assertIn(f"[{9007199254740992}x | batch-002]", rollup)
            self.assertNotIn("1.0", rollup)
            self.assertNotIn("9007199254740993", rollup)


class MergeEvidenceInfinityTest(unittest.TestCase):
    def test_overflow_section_counts_write_null_json_and_infinity_rollup(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-merge-inf-") as root:
            root_p = Path(root)
            ev = root_p / "evidence"
            ev.mkdir()
            write_batch_index(root_p, 1)
            raw = (
                '{"batch_id":"batch-001","sessions_read":1,'
                '"task_categories":[{"category":"bug-fix","session_count":1e400,'
                '"example":"x"}],'
                '"repeated_tasks":[{"pattern":"p","occurrences":1e400,'
                '"projects":["a"],"verbatim_examples":["e"]}],'
                '"rewritten_prompts":[{"family":"f","why_manually_retyped":"w",'
                '"verbatim_examples":["e"],"occurrences":1e400}],'
                '"workflows":[],"antipatterns":[],'
                '"babysitting":[{"what_user_had_to_do":"nudge","quote":"q",'
                '"count":1e400}],'
                '"model_notes":[],"memorable_quotes":[]}\n'
            )
            (ev / "batch-001.json").write_text(raw, encoding="utf-8")
            proc = run_merge("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            # merged section JSON must not contain bare Infinity
            for name in (
                "task_categories",
                "repeated_tasks",
                "rewritten_prompts",
                "babysitting",
            ):
                sec_raw = (root_p / "merged" / f"{name}.json").read_text(encoding="utf-8")
                self.assertNotIn("Infinity", sec_raw, name)
                sec = json.loads(sec_raw)
                self.assertEqual(len(sec), 1, name)
            cats = json.loads(
                (root_p / "merged" / "task_categories.json").read_text(encoding="utf-8")
            )
            self.assertIsNone(cats[0]["session_count"])
            rollup = (root_p / "merged" / "ROLLUP.md").read_text(encoding="utf-8")
            self.assertIn("**bug-fix**: Infinity", rollup)
            self.assertIn("[Infinityx |", rollup)  # occurrences families
            self.assertIn("Infinityx | batch-001] nudge", rollup.replace("\n", " "))
            self.assertNotIn("inf", rollup.lower().replace("infinity", ""))


class MergeEvidenceStrictJsonTest(unittest.TestCase):
    def test_nan_evidence_exits_nonzero(self) -> None:
        """Regression: NaN in evidence file exits nonzero (already GREEN production)."""
        with tempfile.TemporaryDirectory(prefix="agent-session-merge-nan-") as root:
            root_p = Path(root)
            ev = root_p / "evidence"
            ev.mkdir()
            write_batch_index(root_p, 1)
            (ev / "batch-001.json").write_text(
                '{"batch_id":"batch-001","sessions_read":1,"score":NaN,'
                '"task_categories":[],"repeated_tasks":[],"rewritten_prompts":[],'
                '"workflows":[],"antipatterns":[],"babysitting":[],'
                '"model_notes":[],"memorable_quotes":[]}\n',
                encoding="utf-8",
            )
            proc = run_merge("--dir", str(root_p))
            self.assertNotEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)


class MergeEvidenceNonObjectTest(unittest.TestCase):
    def test_evidence_without_a_batch_record_is_rejected(self) -> None:
        for value in ([], None, "nope"):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as root:
                directory = Path(root)
                write_batch_index(directory, 1)
                evidence = directory / "evidence"
                evidence.mkdir()
                (evidence / "batch-001.json").write_text(json.dumps(value), encoding="utf-8")

                result = run_merge("--dir", root)

                self.assertEqual(1, result.returncode, result.stdout)
                self.assertIn("batch-001.json", result.stderr)
                self.assertFalse((directory / "merged" / "ROLLUP.md").exists())


class MergeEvidenceUtf8ReplaceTest(unittest.TestCase):
    def test_invalid_utf8_in_evidence_decodes_to_fffd(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-merge-utf8-") as root:
            root_p = Path(root)
            ev = root_p / "evidence"
            ev.mkdir()
            write_batch_index(root_p, 1)
            # Minimal evidence with invalid byte in category example string
            raw = (
                b'{"batch_id":"batch-001","sessions_read":1,'
                b'"task_categories":[{"category":"bug","session_count":1,'
                b'"example":"fix\xffit"}],'
                b'"repeated_tasks":[],"rewritten_prompts":[],"workflows":[],'
                b'"antipatterns":[],"babysitting":[],"model_notes":[],'
                b'"memorable_quotes":[]}\n'
            )
            (ev / "batch-001.json").write_bytes(raw)
            proc = run_merge("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            rollup = (root_p / "merged" / "ROLLUP.md").read_text(encoding="utf-8")
            self.assertIn("\ufffd", rollup)
            cats = json.loads(
                (root_p / "merged" / "task_categories.json").read_text(encoding="utf-8")
            )
            self.assertEqual(cats[0]["example"], "fix\ufffdit")


class MergeEvidenceSurrogateSliceTest(unittest.TestCase):
    def test_quote_slice_split_pair_writes_fffd_in_rollup(self) -> None:
        emoji = "\U0001f600"
        # "x" + emoji* so slice(0,200) ends on high surrogate
        quote = "x" + emoji * 150
        with tempfile.TemporaryDirectory(prefix="agent-session-merge-surr-") as root:
            root_p = Path(root)
            ev = root_p / "evidence"
            ev.mkdir()
            write_batch_index(root_p, 1)
            body = empty_evidence("batch-001", 1)
            body["antipatterns"] = [
                {
                    "behavior": "split",
                    "evidence_quote": quote,
                    "harm": "noise",
                    "seen_in": ["a.json"],
                }
            ]
            (ev / "batch-001.json").write_text(
                json.dumps(body, ensure_ascii=False), encoding="utf-8"
            )
            proc = run_merge("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            rollup = (root_p / "merged" / "ROLLUP.md").read_text(encoding="utf-8")
            # Node UTF-8 write replaces lone surrogates with U+FFFD
            self.assertIn("\ufffd", rollup)
            for line in rollup.splitlines():
                if line.strip().startswith("quote:"):
                    after = line.split("quote:", 1)[1].strip()
                    self.assertEqual(after[-1], "\ufffd")
                    break
            else:
                self.fail("no quote line in ROLLUP")


class MergeEvidenceUtf16Test(unittest.TestCase):
    def test_evidence_quote_slice_uses_utf16_units(self) -> None:
        # 250 emoji → JS .slice(0, 200) keeps 100 emoji (200 code units)
        emoji = "\U0001f600"
        quote = emoji * 250
        with tempfile.TemporaryDirectory(prefix="agent-session-merge-utf16-") as root:
            root_p = Path(root)
            ev = root_p / "evidence"
            ev.mkdir()
            write_batch_index(root_p, 1)
            body = empty_evidence("batch-001", 1)
            body["antipatterns"] = [
                {
                    "behavior": "long quote",
                    "evidence_quote": quote,
                    "harm": "noise",
                    "seen_in": ["a.json"],
                }
            ]
            (ev / "batch-001.json").write_text(
                json.dumps(body, ensure_ascii=False), encoding="utf-8"
            )
            proc = run_merge("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            rollup = (root_p / "merged" / "ROLLUP.md").read_text(encoding="utf-8")
            # quote line should contain only 100 emoji after "quote: "
            m = None
            for line in rollup.splitlines():
                if line.strip().startswith("quote:"):
                    m = line
                    break
            self.assertIsNotNone(m)
            assert m is not None
            after = m.split("quote:", 1)[1].strip()
            # UTF-16 length of retained quote portion should be 200
            self.assertEqual(len(after.encode("utf-16-le")) // 2, 200)
            self.assertEqual(after, emoji * 100)


if __name__ == "__main__":
    unittest.main()
