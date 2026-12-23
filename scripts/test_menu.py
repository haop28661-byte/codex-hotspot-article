import unittest
from pathlib import Path


class MenuTests(unittest.TestCase):
    def test_empty_invocation_has_menu_contract(self):
        text = Path(__file__).resolve().parents[1] / "SKILL.md"
        body = text.read_text(encoding="utf-8")
        for item in ("文章语言", "发布平台", "写作风格", "跳过确认", "记住本项目偏好"):
            self.assertIn(item, body)


    def test_saved_menu(self):
        from plan import parser, resolve
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as root:
            def run(*options):
                return resolve(parser().parse_args(["--project", root, "--topic", "Moon",
                    "--message", "zh-CN", "--chars", "500", "900", *options]))
            self.assertEqual(run("--platform", "wechat", "--style", "story",
                                 "--images", "5", "--save")["illustrations"], [5, 5])
            self.assertEqual(run()["platform"], "wechat")
            self.assertEqual(run()["style"], "story")
            self.assertEqual(run()["illustrations"], [5, 10])

if __name__ == "__main__":
    unittest.main()
