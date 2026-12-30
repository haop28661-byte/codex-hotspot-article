import json
from pathlib import Path
import shutil
import tempfile
import unittest

from editorial import check_editorial
from validate_deliverable import Result

ROOT = Path(__file__).resolve().parents[1]


class EditorialTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        for file in (ROOT/"examples/apollo11").glob("*.md"):
            shutil.copyfile(file, self.folder/file.name)
        self.review = json.loads((ROOT/"evals/apollo/review.json").read_text(encoding="utf8"))
        self.short = next(self.folder.glob("*900*.md"))

    def check(self, record=None):
        path = None
        if record is not None:
            path = self.folder/"review.json"
            path.write_text(json.dumps(record), encoding="utf8")
        result = Result()
        check_editorial(self.folder, path, result)
        return result

    def test_apollo_and_legacy(self):
        for record in (self.review, None):
            result = self.check(record)
            self.assertEqual(result.errors + result.warnings, [])

    def test_unresolved_or_unanchored(self):
        issue = self.review["issues"][0]
        for field in ("status", "before", "after", "pass"):
            old = issue[field]
            issue[field] = "unverified"
            self.assertTrue(self.check(self.review).errors, field)
            issue[field] = old

    def test_stale_review(self):
        text = self.short.read_text(encoding="utf8")
        self.short.write_text(text.replace("十五分钟", "五十分钟"), encoding="utf8")
        self.assertTrue(self.check(self.review).errors)

    def test_missing_pass(self):
        del self.review["passes"]["countercheck"]
        self.assertTrue(self.check(self.review).errors)

    def test_angle_comparison(self):
        self.review["long"]["choice"] = "other"
        self.assertTrue(self.check(self.review).errors)
        self.review["long"]["choice"] = "sample"
        self.review["angles"]["steps"] = self.review["angles"]["sample"]
        self.assertTrue(self.check(self.review).errors)
        del self.review["angles"]["steps"]
        self.assertTrue(self.check(self.review).errors)

    def test_advisory_unchanged(self):
        import re
        final = (self.folder/"终稿.md").read_text(encoding="utf8")
        plain = re.sub(r"(?m)^(?:!\[|\*图注：|# ).*$", "", final)
        (self.folder/"初稿.md").write_text("# 暂定标题\n" + plain, encoding="utf8")
        result = self.check()
        self.assertEqual(result.errors, [])
        self.assertIn("unchanged", " ".join(result.warnings))

    def test_advisory_voice(self):
        text = self.short.read_text(encoding="utf8")
        for phrase in ("总而言之，意义深远。", "總而言之，意義深遠。",
                       "In today's fast-paced world", "言うまでもなく", "두말할 나위 없이"):
            self.short.write_text(text + "\n" + phrase, encoding="utf8")
            result = self.check()
            self.assertIn("template", " ".join(result.warnings), phrase)
            self.assertEqual(result.errors, [])

    def test_repetition(self):
        self.short.write_text("# 标题\n" + "\n\n".join(
            ["值得考虑的问题在于" + s for s in ("样本的数量。", "任务的时间。", "任务的时间。")]),
            encoding="utf8")
        result = self.check()
        self.assertIn("repeated", " ".join(result.warnings))
        self.assertIn("rhythm", " ".join(result.warnings))
        self.assertEqual(result.errors, [])
