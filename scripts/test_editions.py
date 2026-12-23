import tempfile
import unittest
from pathlib import Path

from plan import parser, resolve
from validate_deliverable import visible_body_count


class EditionTests(unittest.TestCase):
    def test_english_counts_words(self):
        self.assertEqual(visible_body_count("# Title\nHello world", "en"), 2)

    def test_caption_prefixes_are_ignored(self):
        text = "# Title\nHello world\n\n*Caption: example*"
        self.assertEqual(visible_body_count(text, "en"), 2)

    def test_plan_supports_multiple_editions(self):
        args = parser().parse_args([
            "--project", ".", "--message", "zh-CN", "--topic", "公交",
            "--languages", "zh-CN", "en", "--chars", "200", "300",
            "--words", "80", "120", "--platform", "wechat",
        ])
        result = resolve(args)
        self.assertEqual([x["language"] for x in result["editions"]], ["zh-CN", "en"])
        self.assertTrue(result["confirmation_required"])


    def test_all_captions(self):
        for prefix in ("图注", "圖說", "Caption", "キャプション", "캡션"):
            text = f"# Heading\nHello world\n*{prefix}: example*"
            self.assertEqual(visible_body_count(text), 10)
            self.assertEqual(visible_body_count(text, "en"), 2)

    def test_persistence_and_skip_scope(self):
        with tempfile.TemporaryDirectory() as root:
            def plan(project, *extra):
                return resolve(parser().parse_args([
                    "--project", str(Path(root) / project), "--topic", "test",
                    "--message", "ko", "--chars", "200", "500", *extra]))
            first = plan("a", "--ui", "zh-TW", "--languages", "ja", "--save",
                         "--skip-confirmation")
            self.assertFalse(first["confirmation_required"])
            self.assertTrue(plan("a")["confirmation_required"])
            self.assertEqual(plan("a")["editions"][0]["language"], "ja")
            self.assertEqual(plan("b")["ui"], "ko")
            with self.assertRaises(ValueError):
                plan("a", "--languages", "en")

    def test_english_delivery(self):
        from test_validate_deliverable import write_complete_fixture
        from validate_deliverable import validate_folder, COMPACT_SUFFIX
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root) / "en"
            write_complete_fixture(folder)
            for name in ("初稿.md", "终稿.md"):
                p = folder / name
                images = [line for line in p.read_text(encoding="utf-8").splitlines()
                          if line.startswith("![")]
                p.write_text("# Hello\nHello world\n" + "\n".join(images), encoding="utf-8")
            def errors():
                return validate_folder(folder, "complete", 2, 3, False, "en").errors
            self.assertEqual(errors(), [])
            compact = next(folder.glob("*" + COMPACT_SUFFIX))
            with compact.open("a", encoding="utf-8") as file:
                file.write("\n*Caption: test*\n")
            self.assertTrue(any("captions" in error for error in errors()))

if __name__ == "__main__":
    unittest.main()
