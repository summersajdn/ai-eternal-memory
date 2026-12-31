import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import memory_kit


class CheckVaultTest(unittest.TestCase):
    def make_vault(self, tmp):
        vault = Path(tmp) / "vault"
        vault.mkdir()
        for name in memory_kit.REQUIRED_FILES:
            (vault / name).write_text("# 标题\n内容\n", encoding="utf-8")
        return vault

    def test_complete_vault_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            problems, warnings = memory_kit.check_vault(self.make_vault(tmp))
            self.assertEqual(problems, [])
            self.assertEqual(warnings, [])

    def test_missing_file_is_problem(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = self.make_vault(tmp)
            (vault / "记忆.md").unlink()
            problems, _ = memory_kit.check_vault(vault)
            self.assertTrue(any("记忆.md" in p for p in problems))

    def test_secret_is_problem_and_not_echoed(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = self.make_vault(tmp)
            secret = "sk-" + "a" * 24
            (vault / "记忆.md").write_text(f"钥匙 {secret}\n", encoding="utf-8")
            problems, _ = memory_kit.check_vault(vault)
            self.assertTrue(problems)
            self.assertNotIn(secret, " ".join(problems))

    def test_broken_wiki_link_is_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = self.make_vault(tmp)
            (vault / "记忆.md").write_text("见 [[不存在的笔记]]\n", encoding="utf-8")
            problems, warnings = memory_kit.check_vault(vault)
            self.assertEqual(problems, [])
            self.assertTrue(any("不存在的笔记" in w for w in warnings))

    def test_todo_is_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = self.make_vault(tmp)
            (vault / "人格.md").write_text("名字：【待填写】\n", encoding="utf-8")
            _, warnings = memory_kit.check_vault(vault)
            self.assertTrue(any("待填写" in w for w in warnings))


class SetupTest(unittest.TestCase):
    def test_setup_creates_and_fills_names_without_overwriting(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            problems, _ = memory_kit.setup_vault(vault, ai_name="小满", owner="阿青")
            self.assertEqual(problems, [])
            self.assertIn("小满", (vault / "人格.md").read_text(encoding="utf-8"))
            self.assertIn("阿青", (vault / "记忆.md").read_text(encoding="utf-8"))
            (vault / "记忆.md").write_text("我的真实记忆\n", encoding="utf-8")
            memory_kit.setup_vault(vault, ai_name="小满", owner="阿青")
            self.assertEqual(
                (vault / "记忆.md").read_text(encoding="utf-8"), "我的真实记忆\n"
            )


if __name__ == "__main__":
    unittest.main()
