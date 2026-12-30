import json
from pathlib import Path
import tempfile
import unittest

from plan import parser, resolve
from test_validate_deliverable import write_complete_fixture
from validate_deliverable import COMPACT_SUFFIX, validate_folder, visible_body_count


class ContractTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)/"staging"
        write_complete_fixture(self.folder)

    def test_formatting(self):
        for md in ("月土", "*月土*", "_月土_", "***月土***", "**月土**"):
            self.assertEqual(visible_body_count("# Title\n" + md), 2)
        self.assertEqual(visible_body_count("x_y_z"), 5)
        self.assertEqual(visible_body_count("2 * 3 * 4"), 5)

    def test_missing_decoder(self):
        from unittest.mock import patch
        with patch.dict("sys.modules", {"PIL": None}):
            result = validate_folder(self.folder, "complete", None, None, False)
        self.assertTrue(any("Pillow unavailable" in e for e in result.errors))

    def test_malformed_source_url(self):
        path = self.folder/"插图网址.txt"
        path.write_text(path.read_text("utf8").replace("example.com", "[broken"), "utf8")
        result = validate_folder(self.folder, "complete", None, None, False)
        self.assertTrue(any("http(s)" in error for error in result.errors))

    def test_body_required(self):
        for path in (self.folder/"初稿.md", self.folder/"终稿.md", next(self.folder.glob("*"+COMPACT_SUFFIX))):
            old = path.read_text("utf8")
            path.write_text(old.splitlines()[0] + "\n<!-- missing -->", "utf8")
            result = validate_folder(self.folder, "complete", None, None, False)
            self.assertTrue(any("empty body" in e for e in result.errors))
            path.write_text(old, "utf8")

    def test_plan(self):
        for n in (5, 8):
            plan = resolve(parser().parse_args(["--topic", "Moon", "--message", "zh-CN",
                "--project", str(self.folder.parent), "--chars", "1", "100", "--images", str(n)]))
            file = self.folder.parent/"plan.json"
            file.write_text(json.dumps(plan), "utf8")
            result = validate_folder(self.folder, "complete", None, None, False, plan_path=file)
            self.assertEqual(bool(result.errors), n != 5, result.errors)
            mismatch = validate_folder(self.folder, "complete", None, None, False, "ja", plan_path=file)
            self.assertTrue(any("plan" in e for e in mismatch.errors))
        for data in ("{", "[]", "{}", '{"editions":[null]}'):
            file.write_text(data, "utf8")
            self.assertTrue(validate_folder(self.folder, "complete", None, None, False, plan_path=file).errors)
