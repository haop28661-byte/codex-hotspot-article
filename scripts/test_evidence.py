import json
from pathlib import Path
import tempfile
import unittest

from evidence import check_evidence, check_index
from validate_deliverable import Result

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "examples/apollo11"
EVIDENCE = ROOT / "evals/apollo/evidence.json"
KB = (SAMPLE / "知识库.md").read_text(encoding="utf8")


class EvidenceTests(unittest.TestCase):
    def test_index(self):
        result = Result()
        check_index(KB, True, result)
        self.assertEqual(result.errors, [])
        for mutation in (
            KB.replace("|[S01]|", "|[S99]|", 1),
            KB.replace("区分两个时长", "待补"),
            KB.replace("|[S01]|区分两个时长", "||已核对"),
            KB.replace("## 来源索引", "## 来源索引\n## Other"),
            KB.replace("## 来源索引", "## 来源索引\n- [S01] duplicate"),
        ):
            with self.subTest(mutation=mutation[-130:]):
                result = Result()
                check_index(mutation, True, result)
                self.assertTrue(result.errors)

    def test_incomplete_research_keeps_verified_work(self):
        result = Result(status="partial")
        check_index(KB.replace("区分两个时长", "待补"), True, result)
        self.assertEqual(result.errors, [])

    def test_shipped_ledger_links(self):
        result = Result()
        check_evidence(EVIDENCE, SAMPLE, result)
        self.assertEqual(result.errors, [])
        self.assertTrue(result.warnings)

    def test_reviewed_passages(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for p in SAMPLE.glob("*.md"):
                (folder/p.name).write_bytes(p.read_bytes())
            for path in (folder / "终稿.md", next(folder.glob("*900*.md"))):
                with self.subTest(path=path.name):
                    original = path.read_text(encoding="utf8")
                    path.write_text(original.replace("十五分钟", "五十分钟"), encoding="utf8")
                    result = Result()
                    check_evidence(EVIDENCE, folder, result)
                    self.assertTrue(result.errors)
                    path.write_text(original, encoding="utf8")

    def test_disputed_and_unrelated_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"evidence.json"
            for field in ("conflict", "url", "type"):
                data = json.loads(EVIDENCE.read_text(encoding="utf8"))
                if field == "url":
                    data["sources"]["S01"]["url"] = "https://www.nasa.gov/"
                else:
                    data["claims"][0][field] = "unresolved"
                path.write_text(json.dumps(data), "utf8")
                result = Result()
                check_evidence(path, SAMPLE, result)
                self.assertTrue(result.errors, field)

    def test_incomplete_or_invalid_record(self):
        data = json.loads(EVIDENCE.read_text(encoding="utf8"))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"private.json"
            for changed in (None, {}, {**data, "claims": data["claims"][:1]},
                            {**data, "sources": {}}, {**data, "claims": [None]},
                            {**data, "claims": data["claims"] * 2},
                            {**data, "claims": [{**data["claims"][4], "status": "disputed"}]}):
                with self.subTest(changed=changed):
                    path.write_text(json.dumps(changed), encoding="utf8")
                    result = Result()
                    check_evidence(path, SAMPLE, result)
                    self.assertTrue(result.errors)
