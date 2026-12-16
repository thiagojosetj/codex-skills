"""Identidade local de uma entrega, inclusive o índice e alterações sem commit."""
import hashlib
import os
from pathlib import Path
import subprocess


def git(root, *args):
    return subprocess.check_output(
        ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", str(root), *args],
        stderr=subprocess.DEVNULL, timeout=60, env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
    )


def versao(root: Path) -> dict:
    if git(root, "rev-parse", "--show-prefix").strip():
        raise ValueError("Informe a raiz da worktree, não uma subpasta.")
    if git(root, "ls-files", "-u"):
        raise ValueError("Resolva os conflitos do índice antes de validar a entrega.")
    head = git(root, "rev-parse", "--verify", "HEAD").decode().strip()
    branch = git(root, "branch", "--show-current").decode("utf-8").strip()
    index = git(root, "ls-files", "-s", "-z")
    raw = git(root, "status", "--porcelain=v1", "--no-renames", "-z", "-uall")
    digest = hashlib.sha256(head.encode() + b"\0" + index + b"\0" + raw)
    for entry in raw.split(b"\0"):
        if not entry:
            continue
        path = root / os.fsdecode(entry[3:])
        if path.is_symlink():
            digest.update(b"L" + os.fsencode(os.readlink(path)) + b"\0")
        elif path.is_file():
            with path.open("rb") as stream:
                digest.update(b"F" + hashlib.file_digest(stream, "sha256").digest())
        elif path.exists():
            raise ValueError("Há submódulo ou diretório modificado. Valide essa cópia separadamente.")
        else:
            digest.update(b"D")
    assinatura = digest.hexdigest()
    return {"head": head, "branch": branch, "local": bool(raw), "hash": assinatura,
            "id": "local:" + assinatura if raw else head}
