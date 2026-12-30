"""Prepare anonymous text pairs. Keep key.json separate from the reader folders."""
import argparse
import json
import random
import re
from collections import Counter
from pathlib import Path

CRITERIA = ("clarity", "voice", "story", "accuracy")


def prose(path):
    return "\n\n".join(line for line in path.read_text("utf-8-sig").splitlines()
                       if line.strip() and not re.match(
                           r"^(!\[|\*(?:Caption|图注|圖注|圖說|キャプション|写真説明|캡션|사진 설명)[：:])",
                           line.strip(), re.I))


def prepare(root, old, new, count):
    left, right = prose(old), prose(new)
    if not left or not right or left == right or count < 1:
        raise ValueError("supply distinct non-empty versions and at least one reader")
    root.mkdir()
    keys = {}
    for n in range(count):
        folder = root/f"reader-{n+1}"
        folder.mkdir()
        key = random.SystemRandom().choice("AB")
        keys[folder.name] = key
        for label in "AB":
            (folder/f"{label}.md").write_text(right if label == key else left, "utf8")
        (folder/"vote.json").write_text(json.dumps(dict.fromkeys(CRITERIA, ""), indent=2), "utf8")
    (root/"key.json").write_text(json.dumps(keys), "utf8")


def score(root):
    keys = json.loads((root/"key.json").read_text("utf8"))
    totals = {name: Counter() for name in CRITERIA}
    for reader, key in keys.items():
        answers = json.loads((root/reader/"vote.json").read_text("utf-8-sig"))
        for name in CRITERIA:
            vote = answers[name]
            if vote not in ("A", "B", "tie"):
                raise ValueError(f"{reader}: {name} needs A, B or tie")
            totals[name]["tie" if vote == "tie" else "new" if vote == key else "old"] += 1
    print(json.dumps(totals, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--pair", type=Path, nargs=2)
    parser.add_argument("--readers", type=int, default=3)
    args = parser.parse_args()
    if args.pair:
        prepare(args.root, *args.pair, args.readers)
    else:
        score(args.root)
