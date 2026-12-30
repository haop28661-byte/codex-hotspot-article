"""Private edition review and explainable editorial warnings."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

PASSES = ("reader", "story", "voice", "countercheck")


def _articles(folder):
    compact = list(folder.glob("*——贴图900字以内版本.md"))
    if len(compact) != 1:
        raise ValueError("expected one compact article")
    paths = {"draft": folder/"初稿.md", "long": folder/"终稿.md", "compact": compact[0]}
    return {edition: path.read_text(encoding="utf-8-sig") for edition, path in paths.items()}


def fingerprints(articles):
    return {edition: hashlib.sha256(text.encode()).hexdigest() for edition, text in articles.items()}


def _require_fields(record, fields, label):
    if not isinstance(record, dict):
        raise ValueError(f"{label} must be an object")
    for key in fields:
        if not isinstance(record.get(key), str) or not record[key].strip():
            raise ValueError(f"{label}.{key} needs text")


def _review(record, articles):
    _require_fields(record, (), "review")
    if record.get("fingerprints") != fingerprints(articles):
        raise ValueError("article changed or fingerprints missing; recheck the affected passages")
    _require_fields(record.get("passes"), PASSES, "passes")
    angles = record.get("angles")
    if not isinstance(angles, dict) or len(angles) < 2:
        raise ValueError("compare at least two story angles")
    _require_fields(angles, angles, "angles")
    if len({question.strip().casefold() for question in angles.values()}) != len(angles):
        raise ValueError("duplicate story angle")
    for edition in ("long", "compact"):
        selection = record.get(edition)
        _require_fields(selection, ("choice", "why"), edition)
        if selection["choice"] not in angles:
            raise ValueError(f"{edition}: selected angle missing")
    issues = record.get("issues")
    if not isinstance(issues, list):
        raise ValueError("issues must be an array")
    seen = set()
    for index, issue in enumerate(issues):
        fields = ("id", "pass", "problem", "before", "after", "recheck")
        _require_fields(issue, fields, f"issues[{index}]")
        key = issue["id"]
        if key in seen or issue["pass"] not in PASSES:
            raise ValueError(f"{key}: duplicate id or unknown pass")
        seen.add(key)
        if issue.get("status") != "verified":
            raise ValueError(f"{key}: unresolved review issue")
        edition = issue.get("edition")
        if edition not in ("long", "compact"):
            raise ValueError(f"{key}: unknown edition")
        old, new = issue["before"], issue["after"]
        if edition == "long" and old not in articles["draft"]:
            raise ValueError(f"{key}: original quote missing in draft")
        if new not in articles[edition] or old in articles[edition]:
            raise ValueError(f"{key}: unresolved text or missing replacement")


_TEMPLATE = re.compile(
    r"意[义義]深[远遠]|值得每[个個]人深思|[时時]代正在[给給]出答案|"
    r"in today['’]s (?:fast-paced|rapidly changing) world|it goes without saying|"
    r"言うまでもなく|計り知れない意義|두말할 나위 없이|의미가 깊다",
    re.IGNORECASE,
)


def _prose(text):
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if line.startswith(("#", "![")) or re.match(
            r"^\*(图注|圖注|圖說|Caption|キャプション|写真説明|캡션|사진 설명)[：:]", line, re.I
        ):
            continue
        if line:
            yield number, line


def _diagnose(articles, result):
    def body(text):
        return "".join("".join(line.split()) for _, line in _prose(text))

    if body(articles["draft"]) == body(articles["long"]):
        result.warning("unchanged prose: verify substantive revision beyond titles and images")
    for edition in ("long", "compact"):
        seen = {}
        starts = []
        for number, line in _prose(articles[edition]):
            label = f"{edition}:{number}"
            match = _TEMPLATE.search(line)
            if match:
                result.warning(f"{label}: check template phrase {match.group()!r} for specific information")
            key = " ".join(line.casefold().split())
            if key in seen:
                result.warning(f"{label}: repeated line from {seen[key]}")
            seen[key] = number
            starts.append(key[:8])
            if len(key) >= 8 and len(starts) >= 3 and starts[-3:] == [key[:8]] * 3:
                result.warning(f"{label}: check rhythm of three consecutive openings")


def check_editorial(folder: Path, review_path: Path | None, result):
    try:
        articles = _articles(folder)
        _diagnose(articles, result)
        if review_path is not None:
            _review(json.loads(review_path.read_text(encoding="utf-8-sig")), articles)
    except (OSError, ValueError, RecursionError) as exc:
        result.error(f"editorial review: {exc}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Print review fingerprints after editorial recheck.")
    parser.add_argument("folder", type=Path)
    try:
        print(json.dumps(fingerprints(_articles(parser.parse_args().folder)), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
