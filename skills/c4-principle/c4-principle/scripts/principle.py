#!/usr/bin/env python3
"""Print code principles, or list the principles present.

Usage: principle.py [name ...]
       principle.py <<'ARGS'
       <argument string>
       ARGS

Each command-line argument is one name. With none, reads all of stdin (when it
is not a terminal) and splits it like a POSIX shell: a quoted phrase is one
name, an unquoted word is one name, and an unclosed quote closes at the end.
A name may be a phrase or kebab case, with or without the `c4-principle-`
prefix; names keep their order and later duplicates are dropped.

For each name found, prints a header line naming the principle and its folder,
then its frontmatter description on the next line, then the body of its
SKILL.md without frontmatter. Then, for each name not
found, one line saying so, followed once by the list of principles present;
exits 1 when any name is missing, else 0. With no name, lists the principles
present, one per line with its description.

Places searched, first found wins per name: the router's own sibling folders;
`.claude/skills` and `.agents/skills` in each folder from the working directory
up to the project root; `$CLAUDE_CONFIG_DIR/skills` and `~/.agents/skills`; and
the Claude Code and Codex plugin caches, at most 6 folders deep. Each skills
root may hold the principle flat or inside one group folder.
"""

import json
import os
import re
import shlex
import subprocess
import sys


PREFIX = "c4-principle-"
NAME_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
CACHE_DEPTH = 6
SKIPPED = {".git", "node_modules", "__pycache__"}


def normalize(given):
    name = re.sub(r"[\s_]+", "-", given.strip().lower())
    if name.startswith(PREFIX):
        name = name[len(PREFIX):]
    return name if NAME_PATTERN.fullmatch(name) else None


def project_root(cwd):
    root = os.environ.get("CLAUDE_PROJECT_DIR")
    if root:
        return os.path.realpath(root)
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=cwd, capture_output=True, text=True, check=False,
        )
    except OSError:
        return cwd
    top = result.stdout.strip()
    return os.path.realpath(top) if result.returncode == 0 and top else cwd


def project_folders(cwd, root):
    folders = [cwd]
    current = cwd
    inside = cwd == root or cwd.startswith(root.rstrip(os.sep) + os.sep)
    while inside and current != root:
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
        folders.append(current)
    if root not in folders:
        folders.append(root)
    return folders


def skill_roots():
    group = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    cwd = os.path.realpath(os.getcwd())
    home = os.path.expanduser("~")
    claude_config = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(home, ".claude")
    roots = [group]
    for folder in project_folders(cwd, project_root(cwd)):
        roots.append(os.path.join(folder, ".claude", "skills"))
        roots.append(os.path.join(folder, ".agents", "skills"))
    roots.append(os.path.join(claude_config, "skills"))
    roots.append(os.path.join(home, ".agents", "skills"))
    return roots


def plugin_caches():
    home = os.path.expanduser("~")
    claude_config = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(home, ".claude")
    codex_home = os.environ.get("CODEX_HOME") or os.path.join(home, ".codex")
    return [
        os.path.join(claude_config, "plugins", "cache"),
        os.path.join(codex_home, "plugins", "cache"),
    ]


def is_principle(folder):
    name = os.path.basename(folder)
    return (
        name.startswith(PREFIX)
        and NAME_PATTERN.fullmatch(name[len(PREFIX):]) is not None
        and os.path.isfile(os.path.join(folder, "SKILL.md"))
    )


def subfolders(folder):
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return []
    return [os.path.join(folder, name) for name in names if os.path.isdir(os.path.join(folder, name))]


def principles_in_root(root):
    children = subfolders(root)
    for child in children:
        if is_principle(child):
            yield child
    for child in children:
        if not is_principle(child):
            for grandchild in subfolders(child):
                if is_principle(grandchild):
                    yield grandchild


def principles_in_cache(cache):
    for top, folders, _files in os.walk(cache):
        depth = 0 if top == cache else os.path.relpath(top, cache).count(os.sep) + 1
        folders.sort()
        for name in list(folders):
            if name in SKIPPED:
                folders.remove(name)
            elif is_principle(os.path.join(top, name)):
                folders.remove(name)
                yield os.path.join(top, name)
        if depth >= CACHE_DEPTH - 1:
            folders.clear()


def candidates():
    for root in skill_roots():
        yield from principles_in_root(root)
    for cache in plugin_caches():
        yield from principles_in_cache(cache)


def short_name(folder):
    return os.path.basename(folder)[len(PREFIX):]


def all_principles():
    found = {}
    for folder in candidates():
        found.setdefault(short_name(folder), folder)
    return found


def find(name):
    return next((folder for folder in candidates() if short_name(folder) == name), None)


def split_frontmatter(text):
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[4:end], text[end + 5:]
    return "", text


def read_skill(folder):
    with open(os.path.join(folder, "SKILL.md"), encoding="utf-8") as handle:
        return split_frontmatter(handle.read())


def description(folder):
    return description_in(read_skill(folder)[0])


def description_in(frontmatter):
    for line in frontmatter.splitlines():
        if line.startswith("description:"):
            value = line[len("description:"):].strip()
            if value.startswith('"'):
                try:
                    return json.loads(value)
                except ValueError:
                    return value.strip('"')
            if value.startswith("'") and value.endswith("'"):
                return value[1:-1].replace("''", "'")
            return value
    return ""


def print_list(found):
    if not found:
        print("No principles found.")
        return
    print("Available principles:")
    for name in sorted(found):
        print(f"- {name}: {description(found[name])}")


def split_arguments(text):
    for closing in ("", '"', "'"):
        try:
            return shlex.split(text + closing)
        except ValueError:
            continue
    return text.split()


def read_names(argv):
    if argv:
        given = argv
    elif sys.stdin is None or sys.stdin.isatty():
        given = []
    else:
        given = split_arguments(sys.stdin.read())
    names, seen = [], set()
    for text in given:
        if not text.strip():
            continue
        name = normalize(text)
        key = name or text
        if key not in seen:
            seen.add(key)
            names.append((text, name))
    return names


def print_principle(name, folder):
    frontmatter, body = read_skill(folder)
    body = body.lstrip("\n")
    print(f"=== {PREFIX}{name} (relative links resolve against {folder}) ===")
    when = description_in(frontmatter)
    if when:
        print(when)
    print()
    print(body, end="" if body.endswith("\n") else "\n")


def main(argv):
    names = read_names(argv)
    if not names:
        print_list(all_principles())
        return 0
    missing, printed = [], False
    for given, name in names:
        folder = find(name) if name else None
        if folder is None:
            missing.append(given)
            continue
        if printed:
            print()
        print_principle(name, folder)
        printed = True
    if not missing:
        return 0
    if printed:
        print()
    for given in missing:
        print(f"The content of principle `{given}` cannot be found; the principle may not exist.")
    print()
    print_list(all_principles())
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
