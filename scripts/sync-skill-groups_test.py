#!/usr/bin/env python3
"""Black-box tests for sync-skill-groups.py on temporary repository trees."""

import json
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

    def skill(self, relative):
        folder = self.root / "skills" / relative
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text("# Skill\n")

    def run_sync(self):
        result = subprocess.run(
            [sys.executable, "-I", str(self.root / "scripts" / SCRIPT.name)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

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
        self.skill("zeta/one")
        self.skill("alpha/one")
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

    def test_prints_the_manifests_it_manages(self):
        result = self.run_sync()
        self.assertEqual(result.stdout.split(), [CLAUDE, CODEX, GROK])


if __name__ == "__main__":
    unittest.main()
