import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "sync-global-rules.py"
BEGIN = "<!-- BEGIN gpt-configuration: https://github.com/yushengsheng/gpt-configuration -->"
END = "<!-- END gpt-configuration -->"


class SyncGlobalRulesTests(unittest.TestCase):
    def setUp(self):
        artifacts = Path(os.environ.get("CODEX_TEST_DIR", ROOT / "测试文件夹/sync-global-rules-tests"))
        artifacts.mkdir(parents=True, exist_ok=True)
        self.fixture = tempfile.TemporaryDirectory(prefix="rules-", dir=artifacts)
        self.addCleanup(self.fixture.cleanup)
        self.root = Path(self.fixture.name)
        self.home = self.root / "codex-home"
        self.home.mkdir()
        self.target = self.home / "AGENTS.md"
        self.template = self.root / "template.md"
        self.template.write_text("# Shared rules\n\nNew shared policy.\n", encoding="utf-8")
        self.original = (
            "本机前置约定\r\n" + BEGIN + "\r\nOld policy.\r\n" + END +
            "\r\n\r\n本机清理约定：保留用户资料。\r\n"
        ).encode("utf-8")
        self.target.write_bytes(b"\xef\xbb\xbf" + self.original)

    def run_sync(self, *args):
        env = os.environ.copy()
        env.update({"PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1",
                    "TEMP": str(self.root), "TMP": str(self.root)})
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--codex-home", str(self.home),
             "--template", str(self.template), *args],
            cwd=self.root, env=env, capture_output=True, text=True, encoding="utf-8", timeout=15,
        )

    def test_apply_preserves_local_rules_encoding_and_backup(self):
        original = self.target.read_bytes()
        self.assertEqual(self.run_sync("--apply").returncode, 0)
        updated = self.target.read_bytes()
        self.assertTrue(updated.startswith(b"\xef\xbb\xbf"))
        self.assertTrue(updated.endswith("本机清理约定：保留用户资料。\r\n".encode("utf-8")))
        self.assertTrue(updated.startswith(b"\xef\xbb\xbf" + "本机前置约定\r\n".encode("utf-8")))
        self.assertIn(b"New shared policy.", updated)
        self.assertNotIn(b"Old policy.", updated)
        self.assertNotIn(b"\n", updated.replace(b"\r\n", b""))
        backups = list((self.home / "backups/global-rules").glob("*.md"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), original)

    def test_check_does_not_write_and_repeated_apply_is_idempotent(self):
        original = self.target.read_bytes()
        self.assertEqual(self.run_sync().returncode, 1)
        self.assertEqual(self.target.read_bytes(), original)
        self.assertFalse((self.home / "backups").exists())
        self.assertEqual(self.run_sync("--apply").returncode, 0)
        updated = self.target.read_bytes()
        self.assertEqual(self.run_sync().returncode, 0)
        self.assertEqual(self.run_sync("--apply").returncode, 0)
        self.assertEqual(self.target.read_bytes(), updated)
        self.assertEqual(len(list((self.home / "backups/global-rules").glob("*.md"))), 1)

    def test_unmanaged_duplicate_or_reversed_markers_are_not_overwritten(self):
        for content in ("User rules only.", BEGIN + END + BEGIN + END, END + BEGIN):
            with self.subTest(content=content):
                self.target.write_text(content, encoding="utf-8")
                original = self.target.read_bytes()
                self.assertEqual(self.run_sync("--apply").returncode, 2)
                self.assertEqual(self.target.read_bytes(), original)
                self.assertFalse((self.home / "backups").exists())

    def test_active_override_is_not_ignored(self):
        override = self.home / "AGENTS.override.md"
        override.write_text("Effective override.\n", encoding="utf-8")
        original = self.target.read_bytes()
        self.assertEqual(self.run_sync("--apply").returncode, 2)
        self.assertEqual(self.target.read_bytes(), original)
        self.assertEqual(override.read_text(encoding="utf-8"), "Effective override.\n")

    def test_empty_home_can_be_initialized(self):
        self.target.write_bytes(b"")
        self.assertEqual(self.run_sync("--apply").returncode, 0)
        self.assertIn(b"New shared policy.", self.target.read_bytes())


if __name__ == "__main__":
    unittest.main()
