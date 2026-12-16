"""Inventário Git local. A base e o repositório são informados pelo chamador."""
import argparse
import json
import os
from pathlib import Path
import subprocess


def git(path, *args):
    result = subprocess.run(
        ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", str(path), *args],
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0"},
        capture_output=True, check=True, timeout=45,
    )
    return result.stdout.decode("utf-8", errors="replace").rstrip("\n")


def worktrees(raw):
    for record in raw.split("\0\0"):
        if record:
            yield {line.partition(" ")[0]: line.partition(" ")[2]
                   for line in record.split("\0") if line}


def changes(raw):
    counts = dict(staged=0, unstaged=0, untracked=0, conflicts=0)
    headers = {}
    entries = iter(raw.split("\0"))
    for entry in entries:
        if entry.startswith("# "):
            _, key, value = entry.split(" ", 2)
            headers[key] = value
        elif entry.startswith(("1 ", "2 ")):
            counts["staged"] += entry[2] != "."
            counts["unstaged"] += entry[3] != "."
            if entry.startswith("2 "):
                next(entries)  # Nome anterior de um arquivo renomeado.
        elif entry.startswith("? "):
            counts["untracked"] += 1
        elif entry.startswith("u "):
            counts["conflicts"] += 1
    return headers, counts


def inspect(record, common, base):
    path = Path(record["worktree"])
    item = {"path": str(path), "locked": "locked" in record, "prunable": "prunable" in record}
    if "bare" in record:
        return dict(item, bare=True)
    try:
        root, shared = git(path, "rev-parse", "--path-format=absolute",
                           "--show-toplevel", "--git-common-dir").splitlines()
        if not path.samefile(root) or not common.samefile(shared):
            return dict(item, error="Caminho não corresponde à worktree registrada")
        raw = git(path, "status", "--porcelain=v2", "--branch", "--ahead-behind",
                  "--untracked-files=all", "-z")
        headers, counts = changes(raw)
        head = headers["branch.oid"]
        item.update(head=head, branch=headers["branch.head"], changes=counts,
                    upstream=headers.get("branch.upstream"), ahead_behind=headers.get("branch.ab"))
        if head != "(initial)":
            item["date"] = git(path, "show", "-s", "--format=%cI", head)
            if base:
                delta = git(path, "rev-list", "--left-right", "--count", head + "..." + base)
                item["unique"], item["behind_base"] = map(int, delta.split())
    except (OSError, subprocess.SubprocessError, ValueError, KeyError):
        item["error"] = "Consulta incompleta. Confira o caminho e o acesso local."
    return item


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--base", help="Referência local confirmada, como origin/main")
    args = parser.parse_args()
    try:
        common = Path(git(args.repo, "rev-parse", "--path-format=absolute", "--git-common-dir"))
        raw = git(args.repo, "worktree", "list", "--porcelain", "-z")
        base = git(args.repo, "rev-parse", "--verify", "--end-of-options",
                   args.base + "^{commit}") if args.base else None
    except (OSError, subprocess.SubprocessError):
        parser.error("Confira o repositório, a base local e a instalação do Git.")
    items = [inspect(record, common, base) for record in worktrees(raw)]
    print(json.dumps({"base": args.base, "base_sha": base, "worktrees": items}, indent=2))
    return 1 if any("error" in item for item in items) else 0


if __name__ == "__main__":
    raise SystemExit(main())
