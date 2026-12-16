"""Testes locais do inventário. Não cria worktrees, commits ou remotos."""
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/mapear-worktrees/scripts/inventario.py"
inventory = runpy.run_path(str(SCRIPT))


class InventoryTests(unittest.TestCase):
    def test_paths_and_status_flags(self):
        records = list(inventory["worktrees"](
            "worktree D:/pasta com acentuação\0locked em uso\0\0"
            "worktree D:/segunda\0detached\0prunable sumiu\0\0"
        ))
        self.assertEqual(records[0]["worktree"], "D:/pasta com acentuação")
        self.assertIn("locked", records[0])
        self.assertIn("detached", records[1])
        self.assertIn("prunable", records[1])

    def test_changes_and_rename(self):
        headers, counts = inventory["changes"](
            "# branch.ab +5 -2\0" "1 MM ...\0" "2 R. ...\0? nome antigo\0"
            "? novo\0" "u UU ...\0"
        )
        self.assertEqual(headers["branch.ab"], "+5 -2")
        self.assertEqual(counts, dict(staged=2, unstaged=1, untracked=1, conflicts=1))

    def test_unborn_branch_and_unmodified_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "cópia de teste"
            subprocess.run(["git", "init", "-q", "-b", "base", str(repo)], check=True)
            (repo / "item.txt").write_text("primeiro", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "item.txt"], check=True)
            (repo / "item.txt").write_text("segundo", encoding="utf-8")
            (repo / "local.txt").touch()
            index = repo / ".git/index"
            before = index.read_bytes(), index.stat().st_mtime_ns
            command = [sys.executable, str(SCRIPT), str(repo)]
            data = json.loads(subprocess.check_output(command))
            self.assertEqual(len(data["worktrees"]), 1)
            item = data["worktrees"][0]
            self.assertEqual(item["head"], "(initial)")
            self.assertIsNone(item["upstream"])
            # O mesmo arquivo foi preparado e depois modificado novamente.
            self.assertEqual(item["changes"], dict(staged=1, unstaged=1, untracked=1, conflicts=0))
            self.assertEqual(before, (index.read_bytes(), index.stat().st_mtime_ns))
            invalid = subprocess.run(command + ["--base", "ausente"], capture_output=True)
            self.assertEqual(invalid.returncode, 2)
            self.assertEqual(invalid.stdout, b"")


if __name__ == "__main__":
    unittest.main()
