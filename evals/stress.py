"""Deterministic sensitivity checks, not a representative article quality estimate."""
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
from validate_deliverable import Result
from evidence import check_evidence
from image_checks import check_images
from editorial import check_editorial


def run(folder):
    sample = ROOT/"examples/apollo11"
    evidence = ROOT/"evals/apollo/evidence.json"
    for article in sample.glob("*.md"):
        shutil.copyfile(article, folder/article.name)
    clean = Result()
    check_evidence(evidence, folder, clean)
    check_editorial(folder, ROOT/"evals/apollo/review.json", clean)
    assert not clean.errors, clean.errors

    for edition in (folder/"终稿.md", next(folder.glob("*900*.md"))):
        text = edition.read_text("utf8")
        assert text.count("十五分钟") == 1
        hits = 0
        for n in range(1, 502):
            if n == 15:
                continue
            edition.write_text(text.replace("十五分钟", f"{n}分钟"), "utf8")
            result = Result()
            check_evidence(evidence, folder, result)
            hits += any("C05:" in message for message in result.errors)
        edition.write_text(text, "utf8")
        print(json.dumps(dict(article=edition.name, changed_spans=500, detected=hits)), flush=True)
        assert hits == 500

    for photo in sorted(sample.glob("*.jpg")):
        data = photo.read_bytes()
        target = folder/"插图-01-test.jpg"
        entries = [{"序号": "01", "本地文件名": target.name}]
        target.write_bytes(data)
        clean = Result()
        assert target.name in check_images([target], entries, None, clean) and not clean.errors
        hits = 0
        for n in range(1, 201):
            target.write_bytes(data[:len(data)*n//201])
            result = Result()
            check_images([target], entries, None, result)
            hits += any("cannot fully decode" in message for message in result.errors)
        print(json.dumps(dict(photo=photo.name, truncations=200, detected=hits)), flush=True)
        assert hits == 200


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        run(Path(tmp))
