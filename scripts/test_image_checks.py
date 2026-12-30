"""Check image acceptance through the same contract used by the delivery validator."""

import tempfile
import unittest
from pathlib import Path

from PIL import Image

from image_checks import check_images
from validate_deliverable import Result


class ImageChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.first = self.root / "插图-01-地球.png"
        self.second = self.root / "插图-02-月亮.png"
        sample = Image.linear_gradient("L").rotate(90)
        sample.save(self.first)
        sample.resize((100, 100)).save(self.second)

    def check(self, paths, text=None):
        entries = [{"序号": f"{n:02d}", "本地文件名": p.name} for n, p in enumerate(paths, 1)]
        result = Result()
        check_images(paths, entries, text, result)
        return result

    def test_near_duplicate_advisory_allows_partial_without_article(self):
        result = self.check([self.first, self.second])
        self.assertFalse(result.errors)
        self.assertTrue(result.warnings)

    def test_dimensions_describe_only_decoded_files(self):
        result = Result()
        self.second.write_bytes(b"bad")
        entries = [{"序号": "01", "本地文件名": self.first.name},
                   {"序号": "02", "本地文件名": self.second.name}]
        decoded = check_images([self.first, self.second], entries, None, result)
        self.assertTrue(result.errors)
        self.assertEqual(decoded, {self.first.name: ("PNG", 256, 256)})

    def test_local_targets(self):
        embed = f"![Earth](./{self.first.name})"
        self.assertFalse(self.check([self.first], embed).errors)
        for prefix in ("missing/", "../", "https://example.org/", "C:/"):
            with self.subTest(prefix=prefix):
                self.assertTrue(self.check([self.first], embed.replace("./", prefix)).errors)
        self.assertTrue(self.check([self.first], embed * 2).errors)

    def test_reordered_images(self):
        first = f"![Earth]({self.first.name})"
        second = f"![Moon]({self.second.name})"
        self.assertFalse(self.check([self.first, self.second], first + second).errors)
        self.assertTrue(self.check([self.first, self.second], second + first).errors)

    def test_corrupt_second_frame(self):
        target = self.root / "插图-01-动画.gif"
        a = Image.linear_gradient("L")
        a.save(target, save_all=True, append_images=[a.rotate(90)])
        self.assertFalse(self.check([target]).errors)
        data = target.read_bytes()
        target.write_bytes(data[:len(data)*4//5])
        self.assertTrue(self.check([target]).errors)

    def test_decodes_all_advertised_formats(self):
        for ext in ("jpg", "webp", "bmp", "png", "gif"):
            with self.subTest(ext=ext):
                path = self.first.with_suffix("." + ext)
                Image.linear_gradient("L").save(path)
                self.assertFalse(self.check([path]).errors)
                data = path.read_bytes()
                path.write_bytes(data[:len(data)//2])
                self.assertTrue(self.check([path]).errors)
