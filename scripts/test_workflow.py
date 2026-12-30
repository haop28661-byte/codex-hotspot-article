"""Exercise delivery, interrupted work, resumption and stale private records."""
import contextlib
import io
import itertools
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import plan
from run_metrics import mark
import validate_deliverable as v
from image_checks import check_visual
from test_validate_deliverable import write_status_file

ROOT = Path(__file__).resolve().parents[1]
APOLLO = ROOT/"examples/apollo11"
AUDIT = ROOT/"evals/apollo"


class WorkflowTests(unittest.TestCase):
    def test_optional_timeline(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"timeline.jsonl"
            mark(path, "start", {}, 10)
            mark(path, "research", {"pages": 3}, 12)
            mark(path, "research", {"pages": 1}, 13)
            metrics = mark(path, "partial", {}, 15)
            self.assertEqual(metrics["reported_counts"], {"pages": 4})
            self.assertEqual(metrics["seconds"], {"research": 3, "partial": 2})
            with self.assertRaises(ValueError):
                mark(path, "complete", {}, 17)

    def test_settings_matrix(self):
        with tempfile.TemporaryDirectory() as temp:
            cli = plan.parser()
            path = Path(temp)/"plan.json"
            for lang, platform, style, count in itertools.product(
                plan.LANGS, plan.PLATFORMS, plan.STYLES, (None, 5, 6, 7, 8, 9, 10)
            ):
                options = ["--project", temp, "--message", lang, "--topic", "Moon",
                           "--platform", platform, "--style", style, "--words", "100", "200",
                           "--chars", "600", "650"]
                if count:
                    options.extend(["--images", str(count)])
                data = plan.resolve(cli.parse_args(options))
                self.assertTrue(data["confirmation_required"])
                self.assertEqual((data["platform"], data["style"]), (platform, style))
                path.write_text(json.dumps(data), "utf8")
                limits = (100, 200) if lang == "en" else (600, 650)
                self.assertEqual(v.plan_limits(path, lang), (*limits, count))

    def test_visual_record(self):
        manifest = (APOLLO/"插图网址.txt").read_text("utf8")
        path = AUDIT/"visual.json"
        data = json.loads(path.read_text("utf8"))
        hashes = {name: row["sha256"] for name, row in data["images"].items()}
        result = v.Result()
        check_visual(path, manifest, hashes, result)
        self.assertFalse(result.errors)
        check_visual(path, manifest + "changed", hashes, result)
        self.assertTrue(result.errors)
        hashes[next(iter(hashes))] = "changed"
        result = v.Result()
        check_visual(path, manifest, hashes, result)
        self.assertTrue(result.errors)

    def test_resume(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            root = Path(temp)
            partial = root/"月球_部分完成_20261001-1200"
            partial.mkdir()
            for doc in APOLLO.glob("*.md"):
                shutil.copyfile(doc, partial/doc.name)
            article = partial/"终稿.md"
            text = "\n".join(x for x in article.read_text("utf8").splitlines()
                             if not x.startswith(("![", "*图注")))
            article.write_text(text, "utf8")
            write_status_file(partial)
            self.assertEqual(v.main([str(partial), "--plan", str(AUDIT/"plan.json")]), 0)
            snapshot = {p.name: p.read_bytes() for p in partial.iterdir()}
            staging = root/"staging"
            staging.mkdir()
            for doc in partial.glob("*.md"):
                if doc.name != v.STATUS_FILE:
                    shutil.copyfile(doc, staging/doc.name)
            for item in APOLLO.iterdir():
                if item.name.startswith("插图") or item.name == "终稿.md":
                    shutil.copyfile(item, staging/item.name)
            self.assertEqual(text, "\n".join(
                x for x in (staging/"终稿.md").read_text("utf8").splitlines()
                if not x.startswith(("![", "*图注"))))
            flags = ["--audit-dir", str(AUDIT), "--status", "complete"]
            self.assertEqual(v.main([str(staging), *flags]), 0)
            delivery = staging.rename(root/"月球")
            self.assertEqual(v.main([str(delivery), *flags]), 0)
            self.assertEqual(snapshot, {p.name: p.read_bytes() for p in partial.iterdir()})
