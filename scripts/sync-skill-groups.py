#!/usr/bin/env python3
"""Write the skill group folders into the skills list of each c4 plugin manifest.

A group folder is a folder directly under skills/ that has no SKILL.md of its
own and holds at least one skill folder. Claude Code loads a nested skill only
when the manifest lists its group, as "./skills/<group>/". Every other entry of
the list is kept; a list that would hold only "./skills/", the default, is
removed. Prints the path of each manifest it manages.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFESTS = [
    "plugins/c4/.claude-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    ".grok-plugin/plugin.json",
]


def is_group_entry(entry):
    parts = entry.strip("/").split("/")
    return len(parts) == 3 and parts[:2] == [".", "skills"]


def group_entries():
    return [
        f"./skills/{folder.name}/"
        for folder in sorted((ROOT / "skills").iterdir())
        if folder.is_dir()
        and not (folder / "SKILL.md").exists()
        and any((child / "SKILL.md").is_file() for child in folder.iterdir())
    ]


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


def main():
    groups = group_entries()
    for path in MANIFESTS:
        sync(path, groups)
        print(path)


if __name__ == "__main__":
    main()
