#!/usr/bin/env python3
"""Black-box tests for the pre-commit hook in a temporary git repository."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


sys.dont_write_bytecode = True
HOOK = Path(__file__).with_name("pre-commit")
SYNC = Path(__file__).resolve().parent.parent / "scripts" / "sync-skill-groups.py"
CLAUDE = "plugins/c4/.claude-plugin/plugin.json"
MANIFESTS = {
    CLAUDE: {"name": "c4"},
    ".codex-plugin/plugin.json": {"name": "c4", "skills": ["./skills/", "./.codex-plugin/skills/"]},
    ".grok-plugin/plugin.json": {"name": "c4"},
}
# Drop inherited GIT_* variables so the temporary repository never resolves to another one.
GIT_ENV = {
    **{key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}


class PreCommitHookTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "scripts").mkdir()
        (self.root / ".githooks").mkdir()
        shutil.copy(SYNC, self.root / "scripts")
        shutil.copy(HOOK, self.root / ".githooks")
        for path, data in MANIFESTS.items():
            manifest = self.root / path
            manifest.parent.mkdir(parents=True)
            manifest.write_text(json.dumps(data, indent=2) + "\n")
        self.skill("flat")
        self.git("init", "-q")
        self.git("add", ".")
        result = self.git("commit", "-q", "-m", "init")
        self.assertEqual(result.returncode, 0, result.stderr)

    def skill(self, relative):
        folder = self.root / "skills" / relative
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text("# Skill\n")

    def git(self, *args):
        return subprocess.run(
            ["git", "-c", "core.hooksPath=.githooks", "-c", "commit.gpgsign=false", *args],
            cwd=self.root,
            env=GIT_ENV,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_passes_when_manifests_are_in_sync(self):
        self.skill("another")
        self.git("add", "skills")
        result = self.git("commit", "-m", "add a flat skill")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_fails_without_staging_when_a_new_group_is_missing_from_the_manifests(self):
        self.skill("grp/one")
        self.git("add", "skills")
        result = self.git("commit", "-m", "add a group")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(CLAUDE, result.stderr)
        self.assertIn("stage", result.stderr)
        self.assertIn("./skills/grp/", (self.root / CLAUDE).read_text())
        staged = self.git("show", f":{CLAUDE}").stdout
        self.assertNotIn("./skills/grp/", staged)

    def test_passes_once_the_synced_manifests_are_staged(self):
        self.skill("grp/one")
        self.git("add", "skills")
        self.git("commit", "-m", "add a group")
        self.git("add", *MANIFESTS)
        result = self.git("commit", "-m", "add a group")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_passes_when_a_new_group_is_only_on_disk(self):
        self.skill("grp/one")
        self.skill("another")
        self.git("add", "skills/another")
        result = self.git("commit", "-m", "add a flat skill")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("./skills/grp/", (self.root / CLAUDE).read_text())

    def test_keeps_a_staged_group_whose_files_were_deleted_on_disk(self):
        self.skill("grp/one")
        self.git("add", "skills")
        self.git("commit", "-m", "add a group")
        self.git("add", *MANIFESTS)
        shutil.rmtree(self.root / "skills" / "grp")
        result = self.git("commit", "-m", "add a group")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("./skills/grp/", self.git("show", f"HEAD:{CLAUDE}").stdout)

    def test_fails_naming_both_paths_when_two_skills_share_a_name(self):
        self.skill("zz/flat")
        self.git("add", "skills")
        result = self.git("commit", "-m", "add a duplicate")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("skills/flat", result.stderr.split())
        self.assertIn("skills/zz/flat", result.stderr.split())

    def test_fails_when_a_synced_manifest_change_is_left_unstaged(self):
        self.skill("grp/one")
        self.git("add", "skills")
        subprocess.run([sys.executable, "-I", str(self.root / "scripts" / SYNC.name)],
                       capture_output=True, check=True)
        result = self.git("commit", "-m", "add a group")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(CLAUDE, result.stderr)


if __name__ == "__main__":
    unittest.main()
