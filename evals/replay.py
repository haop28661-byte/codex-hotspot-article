"""Replay single mutations of the shipped Apollo delivery against any checkout."""
import argparse
import inspect
import itertools
import json
from pathlib import Path
import shutil
import sys
import tempfile

parser = argparse.ArgumentParser()
parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
parser.add_argument("--check", action="store_true")
args = parser.parse_args()
sys.path.insert(0, str(args.root.resolve() / "scripts"))
import validate_deliverable as v


def cases(src):
    yield "original", None, None
    kb = src / "知识库.md"
    text = kb.read_text("utf8")
    yield "unknown", kb, text.replace("|[S01]|", "|[S99]|", 1)
    yield "pending", kb, text.replace("区分两个时长", "待补")
    yield "empty-index", kb, "\n".join(x for x in text.splitlines() if not x.startswith("- [S"))
    short = next(src.glob("*900*.md"))
    yield "empty", short, short.read_text("utf8").splitlines()[0]
    yield "oversize", short, short.read_text("utf8") + "字"*901
    yield "fixed-eight", None, None
    final = src / "终稿.md"
    article = final.read_text("utf8")
    yield "leaked-id", final, article + "[S01]"
    photos = sorted(src.glob("*.jpg"))
    for i, photo in enumerate(photos):
        data = photo.read_bytes()
        for n in (1, 2, 3):
            yield f"truncated-{i}-{n}", photo, data[:len(data)*n//4]
        yield f"path-{i}", final, article.replace(photo.name, "missing/"+photo.name)
    for i, (a, b) in enumerate(itertools.combinations(photos, 2)):
        yield f"swap-{i}", final, article.replace(a.name, "TEMP").replace(b.name, a.name).replace("TEMP", b.name)


results = {}
with tempfile.TemporaryDirectory() as tmp:
    src = args.root / "examples/apollo11"
    dest = shutil.copytree(src, Path(tmp)/"staging")
    for name, file, value in cases(src):
        if file:
            data = value if isinstance(value, bytes) else value.encode()
            assert data != file.read_bytes()
            (dest/file.name).write_bytes(data)
        kw = {}
        if name == "fixed-eight" and "expected_images" in inspect.signature(v.validate_folder).parameters:
            kw["expected_images"] = 8
        result = v.validate_folder(dest, "complete", 600, 650, False, **kw)
        results[name] = result.errors
        if file:
            shutil.copyfile(file, dest/file.name)
print(json.dumps(results, ensure_ascii=False, indent=2))
if args.check and [key for key, errors in results.items() if not errors] != ["original"]:
    sys.exit("Unexpected accepted or rejected case")
