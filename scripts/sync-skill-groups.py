#!/usr/bin/env python3
"""Write the skill group folders into the skills list of each c4 plugin manifest.

A group folder is a folder directly under skills/ that has no SKILL.md of its
own and holds at least one skill folder. Claude Code loads a nested skill only
when the manifest lists its group, as "./skills/<group>/". Every other entry of
the list is kept; a list that would hold only "./skills/", the default, is
removed. Prints the path of each manifest it manages.

Every install is flat, so it first checks that no two skills share a folder
name across skills/ and private/skills/, and fails naming both paths when two do.

In a git work tree the skills are read from the index, so the manifests match
what the commit holds; outside one, or without git, from the working tree.
private/ is its own repository, so it is read from its own index.
"""

import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
MANIFESTS = [
    "plugins/c4/.claude-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    ".grok-plugin/plugin.json",
]


def is_group_entry(entry):
    parts = entry.strip("/").split("/")
    return len(parts) == 3 and parts[:2] == [".", "skills"]


def indexed_paths(root, env=None):
    """Paths under root/skills in the index, or None unless root is the top of a git work tree."""
    try:
        top = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, env=env, check=False,
        )
        if top.returncode != 0 or Path(top.stdout.strip()).resolve() != root.resolve():
            return None
        listed = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z", "--", "skills"],
            capture_output=True, text=True, env=env, check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return listed.stdout.split("\0")


def skill_dirs(root, env=None):
    """The skill folders under root/skills, relative to root: flat ones, and those one level down in a group folder."""
    paths = indexed_paths(root, env)
    if paths is None:
        paths = [
            found.relative_to(root).as_posix()
            for pattern in ("skills/*/SKILL.md", "skills/*/*/SKILL.md")
            for found in root.glob(pattern)
            if found.is_file()
        ]
    folders = {path.rsplit("/", 1)[0] for path in paths if path.endswith("/SKILL.md")}
    flat = {folder for folder in folders if folder.count("/") == 1}
    grouped = {
        folder for folder in folders
        if folder.count("/") == 2 and folder.rsplit("/", 1)[0] not in flat
    }
    return sorted(flat | grouped)


def group_entries(dirs):
    return sorted({f"./skills/{folder.split('/')[1]}/" for folder in dirs if folder.count("/") == 2})


def sync(path, groups):
    manifest = ROOT / path
    text = manifest.read_text()
    data = json.loads(text)
    kept = [entry for entry in data.get("skills", []) if not is_group_entry(entry)]
    skills = (kept or ["./skills/"]) + groups
    if skills == ["./skills/"]:
        data.pop("skills", None)
    else:
        data["skills"] = skills
    synced = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if synced != text:
        manifest.write_text(synced)


def duplicate_names(dirs):
    by_name = {}
    for folder in dirs:
        by_name.setdefault(folder.rsplit("/", 1)[1], []).append(folder)
    return {name: paths for name, paths in sorted(by_name.items()) if len(paths) > 1}


def main():
    public = skill_dirs(ROOT)
    private = []
    if (ROOT / "private").is_dir():
        own_env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        private = [f"private/{folder}" for folder in skill_dirs(ROOT / "private", own_env)]
    duplicates = duplicate_names(public + private)
    if duplicates:
        print("Skill names must be unique, because every install is flat:", file=sys.stderr)
        for name, paths in duplicates.items():
            print(f"  {name}: {' '.join(paths)}", file=sys.stderr)
        sys.exit(1)
    groups = group_entries(public)
    for path in MANIFESTS:
        sync(path, groups)
        print(path)


if __name__ == "__main__":
    main()
