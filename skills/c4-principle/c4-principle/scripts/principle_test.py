#!/usr/bin/env python3

import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPT = pathlib.Path(__file__).with_name("principle.py")


def write_principle(folder, description, body):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "SKILL.md").write_text(
        "---\n"
        f"name: {folder.name}\n"
        f'description: "{description}"\n'
        "disable-model-invocation: true\n"
        "---\n"
        "\n"
        f"{body}\n"
    )


class PrincipleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.group = self.tmp / "repo" / "skills" / "c4-principle"
        scripts = self.group / "c4-principle" / "scripts"
        scripts.mkdir(parents=True)
        self.script = scripts / "principle.py"
        if SCRIPT.exists():
            shutil.copy(SCRIPT, self.script)
        write_principle(self.group / "c4-principle", "Apply when routing.", "# router")
        self.home = self.tmp / "home"
        self.claude_config = self.home / "claude-config"
        self.codex_home = self.home / "codex-home"
        self.project = self.tmp / "project"
        self.cwd = self.project / "sub"
        for folder in (self.home, self.claude_config, self.codex_home, self.cwd):
            folder.mkdir(parents=True, exist_ok=True)
        self.env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": str(self.home),
            "CLAUDE_CONFIG_DIR": str(self.claude_config),
            "CODEX_HOME": str(self.codex_home),
            "CLAUDE_PROJECT_DIR": str(self.project),
        }

    def run_script(self, *args, env=None, stdin=""):
        result = subprocess.run(
            [sys.executable, "-I", str(self.script), *args],
            cwd=self.cwd,
            env=env or self.env,
            input=stdin,
            capture_output=True,
            text=True,
        )
        return result.returncode, result.stdout + result.stderr

    def run_with_arguments(self, text):
        return self.run_script(stdin=text)

    def sibling(self, short, description="Apply when testing.", body=None):
        folder = self.group / f"c4-principle-{short}"
        write_principle(folder, description, body or f"# {short} body")
        return folder

    def assert_resolves(self, short, folder, body):
        code, out = self.run_script(short)
        self.assertEqual(0, code, out)
        self.assertIn(body, out)
        self.assertIn(str(folder), out.splitlines()[0])
        code, out = self.run_script()
        self.assertEqual(0, code, out)
        self.assertIn(short, out)

    def test_kebab_name_prints_body_without_frontmatter_after_folder_line(self):
        folder = self.sibling("design-deep-modules", body="# Deep modules\n\nSee [x](X.md).")

        code, out = self.run_script("design-deep-modules")

        self.assertEqual(0, code, out)
        first, rest = out.split("\n", 1)
        self.assertIn("c4-principle-design-deep-modules", first)
        self.assertIn(str(folder), first)
        self.assertIn("# Deep modules\n\nSee [x](X.md).", rest)
        self.assertNotIn("description:", out)
        self.assertNotIn("disable-model-invocation", out)

    def test_description_prints_on_the_line_under_the_header(self):
        self.sibling("prove-it-works", description="Apply before declaring done. Verify the real artifact.", body="# Prove It Works")

        code, out = self.run_script("prove-it-works")

        self.assertEqual(0, code, out)
        lines = out.splitlines()
        self.assertIn("c4-principle-prove-it-works", lines[0])
        self.assertEqual("Apply before declaring done. Verify the real artifact.", lines[1])
        self.assertEqual("", lines[2])
        self.assertEqual("# Prove It Works", lines[3])

    def test_each_principle_in_one_call_has_its_own_description_under_its_header(self):
        self.sibling("fix-root-causes", description="Apply when debugging.", body="# Fix Root Causes")
        self.sibling("attack-the-premise", description="Apply when fixes keep failing.", body="# Attack the Premise")

        code, out = self.run_with_arguments("attack-the-premise fix-root-causes")

        self.assertEqual(0, code, out)
        lines = out.splitlines()
        premise = next(i for i, line in enumerate(lines) if "c4-principle-attack-the-premise" in line)
        roots = next(i for i, line in enumerate(lines) if "c4-principle-fix-root-causes" in line)
        self.assertEqual("Apply when fixes keep failing.", lines[premise + 1])
        self.assertEqual("Apply when debugging.", lines[roots + 1])

    def test_principle_without_description_prints_no_description_line(self):
        folder = self.group / "c4-principle-bare"
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text("---\nname: c4-principle-bare\n---\n\n# Bare\n")

        code, out = self.run_script("bare")

        self.assertEqual(0, code, out)
        self.assertEqual(["", "# Bare"], out.splitlines()[1:3])

    def test_quoted_phrase_is_one_name(self):
        self.sibling("design-deep-modules", body="# Deep modules")

        for text in ('"design deep modules"', "'Design Deep Modules'", '"design_deep  modules"\n'):
            code, out = self.run_with_arguments(text)
            self.assertEqual(0, code, (text, out))
            self.assertIn("# Deep modules", out)
            self.assertNotIn("cannot be found", out)

    def test_quoted_phrase_and_kebab_case_are_the_same_name(self):
        self.sibling("prove-it-works", body="# Prove it works")

        code, out = self.run_with_arguments('"prove it works" prove-it-works')

        self.assertEqual(0, code, out)
        self.assertEqual(1, out.count("# Prove it works"), out)

    def test_unquoted_words_are_separate_names(self):
        self.sibling("design-deep-modules", body="# Deep modules")

        code, out = self.run_with_arguments("design deep modules")

        self.assertEqual(1, code, out)
        self.assertNotIn("# Deep modules", out)
        for word in ("design", "deep", "modules"):
            self.assertIn(f"`{word}` cannot be found", out)

    def test_name_with_full_prefix_resolves(self):
        self.sibling("fix-root-causes", body="# Fix Root Causes")

        for text in ("c4-principle-fix-root-causes", '"c4 principle fix root causes"'):
            code, out = self.run_with_arguments(text)
            self.assertEqual(0, code, (text, out))
            self.assertIn("# Fix Root Causes", out)

    def test_several_names_print_in_the_given_order_each_under_its_header(self):
        modules = self.sibling("design-deep-modules", body="# Deep modules")
        roots = self.sibling("fix-root-causes", body="# Fix Root Causes")

        code, out = self.run_with_arguments('fix-root-causes "design deep modules"')

        self.assertEqual(0, code, out)
        lines = out.splitlines()
        roots_header = next(i for i, line in enumerate(lines) if str(roots) in line)
        modules_header = next(i for i, line in enumerate(lines) if str(modules) in line)
        self.assertIn("c4-principle-fix-root-causes", lines[roots_header])
        self.assertIn("c4-principle-design-deep-modules", lines[modules_header])
        self.assertLess(roots_header, lines.index("# Fix Root Causes"))
        self.assertLess(lines.index("# Fix Root Causes"), modules_header)
        self.assertLess(modules_header, lines.index("# Deep modules"))
        self.assertNotIn("Available principles", out)

    def test_duplicates_are_dropped_after_normalizing(self):
        self.sibling("fix-root-causes", body="# Fix Root Causes")
        self.sibling("minimize-comments", body="# Minimize comments")

        code, out = self.run_with_arguments(
            '"fix root causes" minimize-comments fix-root-causes c4-principle-minimize-comments'
        )

        self.assertEqual(0, code, out)
        self.assertEqual(1, out.count("# Fix Root Causes"), out)
        self.assertEqual(1, out.count("# Minimize comments"), out)
        self.assertLess(out.index("# Fix Root Causes"), out.index("# Minimize comments"))

    def test_one_found_and_one_missing_prints_the_found_one_then_reports_and_lists(self):
        self.sibling("fix-root-causes", description="Apply when debugging.", body="# Fix Root Causes")

        code, out = self.run_with_arguments('fix-root-causes "no such thing"')

        self.assertEqual(1, code, out)
        self.assertIn("# Fix Root Causes", out)
        missing = [line for line in out.splitlines() if "cannot be found" in line]
        self.assertEqual(
            ["The content of principle `no such thing` cannot be found; the principle may not exist."],
            missing,
        )
        self.assertLess(out.index("# Fix Root Causes"), out.index("cannot be found"))
        self.assertEqual(1, out.count("Available principles:"), out)
        self.assertLess(out.index("cannot be found"), out.index("Available principles:"))
        self.assertIn("- fix-root-causes: Apply when debugging.", out)

    def test_two_missing_names_report_on_their_own_lines_and_list_once(self):
        self.sibling("fix-root-causes")

        code, out = self.run_with_arguments("nope 'also nope'")

        self.assertEqual(1, code, out)
        missing = [line for line in out.splitlines() if "cannot be found" in line]
        self.assertEqual(2, len(missing), out)
        self.assertIn("`nope`", missing[0])
        self.assertIn("`also nope`", missing[1])
        self.assertEqual(1, out.count("Available principles:"), out)

    def test_each_command_line_argument_is_one_name(self):
        self.sibling("design-deep-modules", body="# Deep modules")
        self.sibling("fix-root-causes", body="# Fix Root Causes")

        code, out = self.run_script("design deep modules", "fix-root-causes", stdin="nope")

        self.assertEqual(0, code, out)
        self.assertIn("# Deep modules", out)
        self.assertIn("# Fix Root Causes", out)
        self.assertNotIn("cannot be found", out)

    def test_unbalanced_quote_closes_at_the_end(self):
        self.sibling("fix-root-causes", body="# Fix Root Causes")
        self.sibling("prove-it-works", body="# Prove it works")

        code, out = self.run_with_arguments('fix-root-causes "prove it works')

        self.assertEqual(0, code, out)
        self.assertIn("# Fix Root Causes", out)
        self.assertIn("# Prove it works", out)
        self.assertNotIn("Traceback", out)

    def test_empty_stdin_lists(self):
        self.sibling("fix-root-causes", description="Apply when debugging.")

        for text in ("", "\n", "  \n\n"):
            code, out = self.run_with_arguments(text)
            self.assertEqual(0, code, (text, out))
            self.assertIn("Available principles:", out)
            self.assertIn("- fix-root-causes: Apply when debugging.", out)

    def test_no_name_lists_principles_with_descriptions(self):
        self.sibling("design-deep-modules", description="Apply when designing modules.")
        self.sibling("fix-root-causes", description="Apply when debugging.")

        code, out = self.run_script()

        self.assertEqual(0, code, out)
        lines = out.splitlines()
        modules = [line for line in lines if "design-deep-modules" in line]
        roots = [line for line in lines if "fix-root-causes" in line]
        self.assertEqual(1, len(modules), out)
        self.assertIn("Apply when designing modules.", modules[0])
        self.assertEqual(1, len(roots), out)
        self.assertIn("Apply when debugging.", roots[0])

    def test_listing_shows_only_present_principles(self):
        self.sibling("fix-root-causes")

        code, out = self.run_script()

        self.assertEqual(0, code, out)
        self.assertIn("fix-root-causes", out)
        self.assertNotIn("design-deep-modules", out)
        self.assertNotIn("Apply when routing", out)

    def test_falls_back_to_project_claude_skills_above_the_working_directory(self):
        folder = self.project / ".claude" / "skills" / "c4-principle-fix-root-causes"
        write_principle(folder, "Apply when debugging.", "# project claude flat")

        self.assert_resolves("fix-root-causes", folder, "# project claude flat")

    def test_falls_back_to_project_agents_skills_grouped(self):
        folder = self.cwd / ".agents" / "skills" / "c4-principle" / "c4-principle-fix-root-causes"
        write_principle(folder, "Apply when debugging.", "# project agents grouped")

        self.assert_resolves("fix-root-causes", folder, "# project agents grouped")

    def test_falls_back_to_claude_config_skills_flat_and_grouped(self):
        flat = self.claude_config / "skills" / "c4-principle-fix-root-causes"
        write_principle(flat, "Apply when debugging.", "# user claude flat")
        grouped = self.claude_config / "skills" / "c4-principle" / "c4-principle-minimize-prose"
        write_principle(grouped, "Apply when writing prose.", "# user claude grouped")

        self.assert_resolves("fix-root-causes", flat, "# user claude flat")
        self.assert_resolves("minimize-prose", grouped, "# user claude grouped")

    def test_claude_config_defaults_to_dot_claude_in_home(self):
        env = dict(self.env)
        del env["CLAUDE_CONFIG_DIR"]
        folder = self.home / ".claude" / "skills" / "c4-principle-fix-root-causes"
        write_principle(folder, "Apply when debugging.", "# default claude")

        code, out = self.run_script("fix-root-causes", env=env)

        self.assertEqual(0, code, out)
        self.assertIn("# default claude", out)

    def test_falls_back_to_user_agents_skills(self):
        folder = self.home / ".agents" / "skills" / "c4-principle" / "c4-principle-fix-root-causes"
        write_principle(folder, "Apply when debugging.", "# user agents grouped")

        self.assert_resolves("fix-root-causes", folder, "# user agents grouped")

    def test_falls_back_to_claude_plugin_cache(self):
        folder = (
            self.claude_config / "plugins" / "cache" / "market" / "c4" / "1.0.0"
            / "skills" / "c4-principle" / "c4-principle-fix-root-causes"
        )
        write_principle(folder, "Apply when debugging.", "# claude plugin cache")

        self.assert_resolves("fix-root-causes", folder, "# claude plugin cache")

    def test_falls_back_to_codex_plugin_cache(self):
        folder = self.codex_home / "plugins" / "cache" / "market" / "c4" / "skills" / "c4-principle-fix-root-causes"
        write_principle(folder, "Apply when debugging.", "# codex plugin cache")

        self.assert_resolves("fix-root-causes", folder, "# codex plugin cache")

    def test_plugin_cache_search_is_bounded_in_depth(self):
        folder = (
            self.claude_config / "plugins" / "cache" / "a" / "b" / "c" / "d" / "e" / "f"
            / "c4-principle-fix-root-causes"
        )
        write_principle(folder, "Apply when debugging.", "# too deep")

        code, out = self.run_script("fix-root-causes")

        self.assertEqual(1, code, out)
        self.assertNotIn("# too deep", out)

    def test_sibling_wins_over_other_places(self):
        self.sibling("fix-root-causes", description="Apply when sibling.", body="# sibling")
        user = self.claude_config / "skills" / "c4-principle-fix-root-causes"
        write_principle(user, "Apply when user.", "# user")

        code, out = self.run_script("fix-root-causes")
        self.assertEqual(0, code, out)
        self.assertIn("# sibling", out)
        self.assertNotIn("# user", out)

        code, out = self.run_script()
        self.assertIn("Apply when sibling.", out)
        self.assertNotIn("Apply when user.", out)

    def test_not_found_says_so_lists_present_ones_and_exits_1(self):
        self.sibling("fix-root-causes", description="Apply when debugging.")

        code, out = self.run_script("nope")

        self.assertEqual(1, code, out)
        self.assertIn("cannot be found", out)
        self.assertIn("may not exist", out)
        self.assertIn("nope", out)
        self.assertIn("fix-root-causes", out)
        self.assertIn("Apply when debugging.", out)
        self.assertNotIn("install", out.lower())

    def test_not_found_with_no_principles_says_none_are_present(self):
        code, out = self.run_script("nope")

        self.assertEqual(1, code, out)
        self.assertIn("cannot be found", out)
        self.assertIn("No principles", out)
        self.assertNotIn("install", out.lower())

    def test_traversal_attempt_is_rejected_without_reading_outside(self):
        outside = self.group / "c4-principle-.." / "x"
        write_principle(outside, "Apply when leaking.", "SECRET")
        write_principle(self.group.parent / "x", "Apply when leaking.", "SECRET")

        for name in ("../x", "..", "x/../../x"):
            code, out = self.run_script(name)
            self.assertEqual(1, code, (name, out))
            self.assertNotIn("SECRET", out)
            self.assertIn("cannot be found", out)


if __name__ == "__main__":
    unittest.main()
