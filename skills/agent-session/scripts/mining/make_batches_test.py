"""Public-CLI tests for make-batches.py — subprocess only."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MINING = Path(__file__).resolve().parent
SCRIPT = MINING / "make-batches.py"
PY = sys.executable


def run_mb(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PY, "-B", str(SCRIPT), *args],
        capture_output=True,
        text=True,
    )


class MakeBatchesTest(unittest.TestCase):
    def test_batches_by_project_and_size(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-batches-") as root:
            root_p = Path(root)
            dig = root_p / "digests"
            dig.mkdir()
            # Small digests in two projects; order by project then first_ts
            for name, source, project, first, pad in [
                ("a.json", "claude", "alpha", "2026-01-01T00:00:00Z", 100),
                ("b.json", "claude", "alpha", "2026-01-02T00:00:00Z", 100),
                ("c.json", "claude", "beta", "2026-01-01T00:00:00Z", 100),
            ]:
                body = {
                    "source": source,
                    "project": project,
                    "first_ts": first,
                    "session_id": name,
                    "pad": "x" * pad,
                }
                (dig / name).write_text(json.dumps(body, indent=1), encoding="utf-8")

            proc = run_mb("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)

            self.assertTrue((root_p / "evidence").is_dir())
            batches_index = json.loads((root_p / "batches.json").read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(batches_index), 1)
            self.assertEqual(batches_index[0]["id"], "batch-001")

            batch_files = sorted((root_p / "batches").glob("batch-*.json"))
            self.assertGreaterEqual(len(batch_files), 1)
            b0 = json.loads(batch_files[0].read_text(encoding="utf-8"))
            self.assertEqual(b0["id"], "batch-001")
            self.assertIn("digest_dir", b0)
            self.assertTrue(b0["digest_dir"].endswith("digests") or "digests" in b0["digest_dir"])
            # alpha before beta
            all_files = []
            for bf in batch_files:
                all_files.extend(json.loads(bf.read_text(encoding="utf-8"))["files"])
            self.assertEqual(all_files, ["a.json", "b.json", "c.json"])

            summary = json.loads(proc.stdout.strip())
            self.assertEqual(summary["digests"], 3)
            self.assertEqual(summary["batches"], len(batches_index))

    def test_flush_on_target_size(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-batches-big-") as root:
            root_p = Path(root)
            dig = root_p / "digests"
            dig.mkdir()
            # TARGET is 280 KiB; create two digests > 140 KiB each so second flushes
            # when project changes with curBytes > TARGET/2, or force size flush
            big = "z" * (200 * 1024)
            for name, first in [
                ("one.json", "2026-01-01T00:00:00Z"),
                ("two.json", "2026-01-02T00:00:00Z"),
            ]:
                body = {
                    "source": "claude",
                    "project": "p",
                    "first_ts": first,
                    "pad": big,
                }
                (dig / name).write_text(json.dumps(body), encoding="utf-8")

            proc = run_mb("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            summary = json.loads(proc.stdout.strip())
            # each file ~200KB; second exceeds TARGET when added → 2 batches
            self.assertEqual(summary["batches"], 2)
            self.assertEqual(summary["digests"], 2)


class MakeBatchesFailClosedTest(unittest.TestCase):
    def test_missing_digests_dir_exits_nonzero(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-no-dig-") as root:
            root_p = Path(root)
            # DIR exists but digests/ does not
            proc = run_mb("--dir", str(root_p))
            self.assertNotEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
            self.assertNotIn('"batches":', proc.stdout)

    def test_dangling_symlink_in_digests_exits_nonzero(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-mb-sym-") as root:
            root_p = Path(root)
            dig = root_p / "digests"
            dig.mkdir()
            (dig / "broken.json").symlink_to(root_p / "missing.json")
            proc = run_mb("--dir", str(root_p))
            self.assertNotEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
            self.assertNotIn('"batches":', proc.stdout)


class MakeBatchesStrictJsonTest(unittest.TestCase):
    def test_nan_in_digest_falls_back_to_question_project(self) -> None:
        """Regression: NaN is parse failure → project '?' (already GREEN production)."""
        with tempfile.TemporaryDirectory(prefix="agent-session-mb-nan-") as root:
            root_p = Path(root)
            dig = root_p / "digests"
            dig.mkdir()
            (dig / "nan.json").write_text(
                '{"source":"claude","project":"p","score":NaN}\n',
                encoding="utf-8",
            )
            proc = run_mb("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            summary = json.loads(proc.stdout.strip())
            self.assertEqual(summary["digests"], 1)
            b0 = json.loads(
                next((root_p / "batches").glob("batch-*.json")).read_text(encoding="utf-8")
            )
            self.assertEqual(b0["project_hint"], "?")
            self.assertEqual(b0["files"], ["nan.json"])


class MakeBatchesNonObjectTest(unittest.TestCase):
    def test_json_array_digest_uses_undefined_project_hint(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-mb-arr-") as root:
            root_p = Path(root)
            dig = root_p / "digests"
            dig.mkdir()
            (dig / "array.json").write_text("[]\n", encoding="utf-8")
            proc = run_mb("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            summary = json.loads(proc.stdout.strip())
            self.assertEqual(summary["digests"], 1)
            self.assertEqual(summary["batches"], 1)
            b0 = json.loads(
                next((root_p / "batches").glob("batch-*.json")).read_text(encoding="utf-8")
            )
            self.assertEqual(b0["files"], ["array.json"])
            self.assertEqual(b0["project_hint"], "undefined/undefined")

    def test_json_null_digest_falls_back_to_question(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-mb-null-") as root:
            root_p = Path(root)
            dig = root_p / "digests"
            dig.mkdir()
            (dig / "null.json").write_text("null\n", encoding="utf-8")
            proc = run_mb("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            b0 = json.loads(
                next((root_p / "batches").glob("batch-*.json")).read_text(encoding="utf-8")
            )
            self.assertEqual(b0["files"], ["null.json"])
            self.assertEqual(b0["project_hint"], "?")

    def test_explicit_null_source_project_is_null_slash_null(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-mb-nullsrc-") as root:
            root_p = Path(root)
            dig = root_p / "digests"
            dig.mkdir()
            (dig / "n.json").write_text(
                '{"source":null,"project":null}\n', encoding="utf-8"
            )
            proc = run_mb("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            b0 = json.loads(
                next((root_p / "batches").glob("batch-*.json")).read_text(encoding="utf-8")
            )
            self.assertEqual(b0["project_hint"], "null/null")

    def test_boolean_source_project_lowercase(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-mb-bool-") as root:
            root_p = Path(root)
            dig = root_p / "digests"
            dig.mkdir()
            (dig / "b.json").write_text(
                '{"source":false,"project":true}\n', encoding="utf-8"
            )
            proc = run_mb("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            b0 = json.loads(
                next((root_p / "batches").glob("batch-*.json")).read_text(encoding="utf-8")
            )
            self.assertEqual(b0["project_hint"], "false/true")

    def test_array_source_project_js_toString_null_elements(self) -> None:
        # JS Array.prototype.toString/join: null/undefined → empty string between commas
        # source [null] → ""; project [null,true,{x:1},[1,null]] → ",true,[object Object],1,"
        with tempfile.TemporaryDirectory(prefix="agent-session-mb-arrstr-") as root:
            root_p = Path(root)
            dig = root_p / "digests"
            dig.mkdir()
            (dig / "a.json").write_text(
                json.dumps(
                    {
                        "source": [None],
                        "project": [None, True, {"x": 1}, [1, None]],
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            proc = run_mb("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            b0 = json.loads(
                next((root_p / "batches").glob("batch-*.json")).read_text(encoding="utf-8")
            )
            self.assertEqual(b0["project_hint"], "/,true,[object Object],1,")


class MakeBatchesUtf8ReplaceTest(unittest.TestCase):
    def test_invalid_utf8_in_source_decodes_to_fffd_in_project_hint(self) -> None:
        with tempfile.TemporaryDirectory(prefix="agent-session-mb-utf8-") as root:
            root_p = Path(root)
            dig = root_p / "digests"
            dig.mkdir()
            # source field contains raw 0xff inside JSON string
            raw = (
                b'{\n "source": "clau\xffde",\n "project": "alpha",\n'
                b' "first_ts": "2026-01-01T00:00:00Z"\n}\n'
            )
            (dig / "a.json").write_bytes(raw)
            proc = run_mb("--dir", str(root_p))
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            b0 = json.loads(
                next((root_p / "batches").glob("batch-*.json")).read_text(encoding="utf-8")
            )
            self.assertEqual(b0["project_hint"], "clau\ufffdde/alpha")


if __name__ == "__main__":
    unittest.main()
