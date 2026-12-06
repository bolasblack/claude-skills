#!/usr/bin/env python3
"""Black-box tests for sync-skill-groups.py on temporary repository trees."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


sys.dont_write_bytecode = True
SCRIPT = Path(__file__).with_name("sync-skill-groups.py")
CLAUDE = "plugins/c4/.claude-plugin/plugin.json"
CODEX = ".codex-plugin/plugin.json"
GROK = ".grok-plugin/plugin.json"
MANIFESTS = {
    CLAUDE: {"name": "c4", "license": "MIT", "agents": ["./agents/a/AGENT.md"]},
    CODEX: {"name": "c4", "license": "MIT", "skills": ["./skills/", "./.codex-plugin/skills/"]},
    GROK: {"name": "c4", "license": "MIT", "agents": ["./agents/a"]},
}
# Drop inherited GIT_* variables so a temporary repository never resolves to another one.
GIT_ENV = {
    **{key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}


class SyncSkillGroupsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "scripts").mkdir()
        shutil.copy(SCRIPT, self.root / "scripts")
        for path, data in MANIFESTS.items():
            manifest = self.root / path
            manifest.parent.mkdir(parents=True)
            manifest.write_text(json.dumps(data, indent=2) + "\n")
        self.skill("flat")

    def skill(self, relative, root="skills"):
        folder = self.root / root / relative
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text("# Skill\n")

    def git(self, *args, cwd=None):
        result = subprocess.run(
            ["git", "-c", "commit.gpgsign=false", *args],
            cwd=cwd or self.root,
            env=GIT_ENV,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def init_repo(self):
        self.git("init", "-q")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "init")

    def run_sync(self, env=None, expect=0):
        result = subprocess.run(
            [sys.executable, "-I", str(self.root / "scripts" / SCRIPT.name)],
            env=env or GIT_ENV,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, expect, result.stderr)
        return result

    def assert_duplicate(self, *paths):
        before = self.texts()
        result = self.run_sync(expect=1)
        for path in paths:
            self.assertIn(path, result.stderr.split())
        self.assertEqual(self.texts(), before)

    def skills_of(self, path):
        return json.loads((self.root / path).read_text()).get("skills")

    def texts(self):
        return {path: (self.root / path).read_text() for path in MANIFESTS}

    def test_adds_a_new_group_to_every_manifest(self):
        self.skill("grp/one")
        self.run_sync()
        self.assertEqual(self.skills_of(CLAUDE), ["./skills/", "./skills/grp/"])
        self.assertEqual(
            self.skills_of(CODEX), ["./skills/", "./.codex-plugin/skills/", "./skills/grp/"]
        )
        self.assertEqual(self.skills_of(GROK), ["./skills/", "./skills/grp/"])

    def test_lists_groups_in_sorted_order(self):
        self.skill("zeta/zeta")
        self.skill("alpha/alpha")
        self.run_sync()
        self.assertEqual(
            self.skills_of(CLAUDE), ["./skills/", "./skills/alpha/", "./skills/zeta/"]
        )

    def test_removes_a_vanished_group_and_restores_the_original_files(self):
        before = self.texts()
        self.skill("grp/one")
        self.run_sync()
        shutil.rmtree(self.root / "skills" / "grp")
        self.run_sync()
        self.assertEqual(self.texts(), before)

    def test_ignores_a_folder_that_has_its_own_skill_md(self):
        self.skill("flat/fixtures/inner")
        self.run_sync()
        self.assertIsNone(self.skills_of(CLAUDE))

    def test_ignores_folders_without_skills(self):
        (self.root / "skills" / "empty").mkdir()
        (self.root / "skills" / "notes" / "draft").mkdir(parents=True)
        self.run_sync()
        self.assertIsNone(self.skills_of(CLAUDE))
        self.assertIsNone(self.skills_of(GROK))
        self.assertEqual(self.skills_of(CODEX), MANIFESTS[CODEX]["skills"])

    def test_leaves_manifests_untouched_when_already_in_sync(self):
        before = self.texts()
        self.run_sync()
        self.assertEqual(self.texts(), before)
        self.skill("grp/one")
        self.run_sync()
        synced = self.texts()
        self.run_sync()
        self.assertEqual(self.texts(), synced)

    def test_preserves_other_keys_order_and_formatting(self):
        self.skill("grp/one")
        self.run_sync()
        self.assertEqual(
            (self.root / CLAUDE).read_text(),
            "{\n"
            '  "name": "c4",\n'
            '  "license": "MIT",\n'
            '  "agents": [\n'
            '    "./agents/a/AGENT.md"\n'
            "  ],\n"
            '  "skills": [\n'
            '    "./skills/",\n'
            '    "./skills/grp/"\n'
            "  ]\n"
            "}\n",
        )

    def test_in_git_lists_a_staged_group_and_not_one_only_on_disk(self):
        self.init_repo()
        self.skill("staged/one")
        self.git("add", "skills/staged")
        self.skill("unstaged/one")
        self.run_sync()
        self.assertEqual(self.skills_of(CLAUDE), ["./skills/", "./skills/staged/"])

    def test_in_git_lists_a_staged_group_deleted_on_disk(self):
        self.init_repo()
        self.skill("grp/one")
        self.git("add", "skills/grp")
        shutil.rmtree(self.root / "skills" / "grp")
        self.run_sync()
        self.assertEqual(self.skills_of(CLAUDE), ["./skills/", "./skills/grp/"])

    def test_reads_the_working_tree_when_git_is_missing(self):
        self.init_repo()
        self.skill("grp/one")
        self.run_sync(env={**GIT_ENV, "PATH": ""})
        self.assertEqual(self.skills_of(CLAUDE), ["./skills/", "./skills/grp/"])

    def test_fails_naming_both_paths_when_two_skills_share_a_name(self):
        self.skill("grp/flat")
        self.assert_duplicate("skills/flat", "skills/grp/flat")

    def test_a_group_may_share_its_name_with_one_of_its_skills(self):
        self.skill("same/same")
        self.run_sync()

    def test_fails_when_a_private_skill_shares_a_public_name(self):
        self.skill("zz/flat", root="private/skills")
        self.assert_duplicate("skills/flat", "private/skills/zz/flat")

    def test_ignores_sunset_skills_and_codex_shims(self):
        self.skill("flat", root="_sunset/skills")
        self.skill("flat", root=".codex-plugin/skills")
        self.run_sync()

    def test_in_git_checks_only_the_staged_skills(self):
        self.init_repo()
        self.skill("grp/flat")
        self.run_sync()
        self.git("add", "skills/grp")
        self.assert_duplicate("skills/flat", "skills/grp/flat")

    def test_reads_a_private_repository_from_its_own_index(self):
        (self.root / ".gitignore").write_text("private/\n")
        self.init_repo()
        self.skill("zz/flat", root="private/skills")
        private = self.root / "private"
        self.git("init", "-q", cwd=private)
        self.run_sync()
        self.git("add", "skills", cwd=private)
        self.assert_duplicate("skills/flat", "private/skills/zz/flat")

    def test_prints_the_manifests_it_manages(self):
        result = self.run_sync()
        self.assertEqual(result.stdout.split(), [CLAUDE, CODEX, GROK])


if __name__ == "__main__":
    unittest.main()
