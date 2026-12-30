#!/usr/bin/env python3
"""Validate deterministic hotspot-article delivery requirements."""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable
from urllib.parse import urlparse

if __package__:
    from .editorial import check_editorial
    from .evidence import check_index, check_evidence
    from .image_checks import IMAGE_RE, check_images, check_visual, image_digest
else:
    from editorial import check_editorial
    from evidence import check_index, check_evidence
    from image_checks import IMAGE_RE, check_images, check_visual, image_digest


COMPACT_SUFFIX = "——贴图900字以内版本.md"
STATUS_FILE = "交付说明.md"
STATUS_FIELDS = (
    "主题",
    "字数范围",
    "状态",
    "已完成",
    "未完成",
    "临时工作区",
    "下一步",
    "版权待确认",
)
BASE_DOCS = {"知识库.md", "初稿.md", "终稿.md", "插图网址.txt"}
CAPTION_RE = re.compile(
    r"^[ \t]*\*(?:图注|圖注|圖說|Caption|キャプション|写真説明|캡션|사진 설명)[：:].*\*[ \t]*$",
    re.IGNORECASE | re.MULTILINE,
)
WORD_RE = re.compile(r"[^\W_]+(?:['’\-][^\W_]+)*", re.UNICODE)
H1_RE = re.compile(r"^#(?!#)\s+(.+?)\s*$")
SOURCE_ID_RE = re.compile(r"\[S\d{2,}\]")
IMAGE_NAME_RE = re.compile(
    r"^插图-(\d{2})-[^<>:\"/\\|?*\x00-\x1f]+\.(jpg|jpeg|png|webp|gif|bmp)$",
    re.IGNORECASE,
)
MANIFEST_HEADER_RE = re.compile(r"^\[插图 (\d{2})\]$")
MANIFEST_FIELDS = {
    "本地文件名",
    "插入位置",
    "建议图注",
    "图片尺寸",
    "直接图片 URL",
    "来源页面",
    "作者或机构",
    "授权与署名",
    "授权状态",
    "确认状态",
}
INVALID_FILENAME_CHARS = set('<>:"/\\|?*')
EDITOR_ARTIFACT_RE = re.compile(
    r"^\s*(?:TODO|待补|审稿意见|编辑备注|insert here|placeholder)\s*[:：]",
    re.IGNORECASE,
)


@dataclass
class Result:
    status: str = "complete"
    folder: Path | None = None
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    details: list[str] = field(default_factory=list)

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warning(self, message: str) -> None:
        self.warnings.append(message)

    def detail(self, message: str) -> None:
        self.details.append(message)


def read_utf8(path: Path, result: Result) -> str | None:
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        result.error(f"{path.name}: not readable as UTF-8 ({exc})")
    except OSError as exc:
        result.error(f"{path.name}: cannot read ({exc})")
    return None


def extract_title(text: str, article_name: str, result: Result) -> str | None:
    first_nonempty = next((line.strip() for line in text.splitlines() if line.strip()), "")
    match = H1_RE.fullmatch(first_nonempty)
    if not match:
        result.error(f"{article_name}: first non-empty line must be an H1 title")
        return None
    title = unicodedata.normalize("NFC", match.group(1).strip())
    if not title:
        result.error(f"{article_name}: title is empty")
        return None
    return title


def title_errors(
    title: str,
    label: str,
    max_chars: int | None,
    require_windows_safe: bool,
) -> list[str]:
    errors: list[str] = []
    if max_chars is not None and len(title) > max_chars:
        errors.append(f"{label}: title has {len(title)} code points; maximum is {max_chars}")
    if require_windows_safe:
        for char in title:
            code = ord(char)
            category = unicodedata.category(char)
            if char in INVALID_FILENAME_CHARS:
                errors.append(f"{label}: title contains Windows-invalid character {char!r}")
            elif category.startswith("C"):
                errors.append(
                    f"{label}: title contains a control, zero-width, or format character"
                )
            elif 0xFE00 <= code <= 0xFE0F or 0xE0100 <= code <= 0xE01EF:
                errors.append(f"{label}: title contains a variation selector")
        if title.rstrip() != title:
            errors.append(f"{label}: title has trailing whitespace")
        if title.endswith("."):
            errors.append(f"{label}: title cannot end with a dot")
    return sorted(set(errors))


def visible_body_count(text: str, language: str = "zh-CN") -> int:
    """Count English words or non-whitespace visible characters."""
    title_seen = False
    visible_parts: list[str] = []
    for line in re.sub(r"<!--.*?-->", "", text, flags=re.S).splitlines():
        if not title_seen and H1_RE.fullmatch(line.strip()):
            title_seen = True
            continue
        if CAPTION_RE.match(line):
            continue
        line = IMAGE_RE.sub("", line)
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            continue
        stripped = re.sub(r"^#{1,6}\s*", "", stripped)
        stripped = re.sub(r"^>\s?", "", stripped)
        stripped = re.sub(r"^(?:[-+*]|\d+[.)])\s+", "", stripped)
        stripped = re.sub(r"!?\[([^\]]+)\]\([^)]*\)", r"\1", stripped)
        stripped = stripped.replace("**", "").replace("__", "").replace("`", "")
        stripped = re.sub(r"(?<!\\)\*(?!\s)([^*\n]*?\S)\*", r"\1", stripped)
        stripped = re.sub(r"(?<![\w\\])_(?!\s)([^_\n]*?\S)_(?!\w)", r"\1", stripped)
        visible_parts.append(stripped)
    if language == "en":
        return len(WORD_RE.findall(" ".join(visible_parts)))
    return sum(1 for char in "".join(visible_parts) if not char.isspace())


def expected_extension(format_name: str) -> set[str]:
    return {
        "JPEG": {".jpg", ".jpeg"},
        "PNG": {".png"},
        "WEBP": {".webp"},
        "GIF": {".gif"},
        "BMP": {".bmp"},
    }[format_name]


def parse_manifest(text: str, result: Result) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        header = MANIFEST_HEADER_RE.fullmatch(line)
        if header:
            current = {"序号": header.group(1)}
            entries.append(current)
            continue
        if current is None:
            result.error(f"插图网址.txt:{line_number}: content appears before [插图 NN]")
            continue
        if "：" in line:
            key, value = line.split("：", 1)
        elif ":" in line:
            key, value = line.split(":", 1)
        else:
            result.error(f"插图网址.txt:{line_number}: expected a key-value line")
            continue
        key = key.strip()
        value = value.strip()
        if key in current:
            result.error(f"插图网址.txt:{line_number}: duplicate field {key}")
        current[key] = value
    return entries


def validate_images(
    folder: Path,
    image_paths: list[Path],
    final_text: str | None,
    result: Result,
    visual_path: Path | None = None,
) -> None:
    if not image_paths:
        return
    if len(image_paths) > 10:
        result.error("at most ten images per edition")
        return
    numbers: list[int] = []
    for path in image_paths:
        match = IMAGE_NAME_RE.fullmatch(path.name)
        if match:
            numbers.append(int(match.group(1)))
    numbers.sort()
    if numbers != list(range(1, len(image_paths) + 1)):
        result.error(f"image sequence must be contiguous from 01; found {numbers}")

    manifest_path = folder / "插图网址.txt"
    if not manifest_path.exists():
        result.error("插图网址.txt is required when images are delivered")
        return
    manifest_text = read_utf8(manifest_path, result)
    if manifest_text is None:
        return
    entries = parse_manifest(manifest_text, result)
    decoded = check_images(image_paths, entries, final_text, result)
    hashes: dict[str, str] = {}
    measured: dict[str, tuple[int, int]] = {}
    for path in image_paths:
        if path.name not in decoded:
            continue
        format_name, width, height = decoded[path.name]
        if path.suffix.lower() not in expected_extension(format_name):
            result.error(
                f"{path.name}: extension {path.suffix!r} does not match {format_name}"
            )
        if max(width, height) < 1200:
            result.warning(
                f"{path.name}: long edge is {max(width, height)}; manifest must document the exception"
            )
        try:
            digest = image_digest(path)
        except OSError as exc:
            result.error(f"{path.name}: failed to read image: {exc}")
            continue
        if digest in hashes:
            result.error(f"{path.name}: duplicates image content from {hashes[digest]}")
        else:
            hashes[digest] = path.name
        measured[path.name] = (width, height)
        result.detail(f"image {path.name}: {format_name} {width}x{height}")

    if visual_path:
        check_visual(visual_path, manifest_text, {name: h for h, name in hashes.items()}, result)
    if len(entries) != len(image_paths):
        result.error(
            f"manifest has {len(entries)} entries but folder has {len(image_paths)} images"
        )

    by_filename: dict[str, dict[str, str]] = {}
    for entry in entries:
        sequence = entry.get("序号", "??")
        missing = MANIFEST_FIELDS - entry.keys()
        extra = set(entry) - MANIFEST_FIELDS - {"序号", "分辨率说明"}
        if missing:
            result.error(f"manifest image {sequence}: missing fields {sorted(missing)}")
        if extra:
            result.error(f"manifest image {sequence}: unexpected fields {sorted(extra)}")
        filename = entry.get("本地文件名", "")
        if filename in by_filename:
            result.error(f"manifest image {sequence}: duplicate local filename {filename}")
        by_filename[filename] = entry
        if entry.get("确认状态") != "已下载并验证":
            result.error(f"manifest image {sequence}: 确认状态 must be 已下载并验证")
        if not entry.get("授权状态", "").startswith(("已确认可复用", "需人工确认")):
            result.error(
                f"manifest image {sequence}: 授权状态 must be 已确认可复用 or 需人工确认"
            )
        for field_name in ("直接图片 URL", "来源页面"):
            try:
                parsed = urlparse(entry.get(field_name, ""))
                valid = parsed.scheme in {"http", "https"} and parsed.hostname
            except ValueError:
                valid = False
            if not valid:
                result.error(f"manifest image {sequence}: {field_name} must be an http(s) URL")
        if not all(entry.get(name, "").strip() for name in MANIFEST_FIELDS):
            continue
        dimensions_match = re.fullmatch(r"(\d{1,10})\s*[×xX]\s*(\d{1,10})", entry["图片尺寸"])
        if not dimensions_match:
            result.error(f"manifest image {sequence}: invalid 图片尺寸 format")
            continue
        recorded = (int(dimensions_match.group(1)), int(dimensions_match.group(2)))
        if filename in measured and recorded != measured[filename]:
            result.error(
                f"manifest image {sequence}: dimensions {recorded} do not match measured {measured[filename]}"
            )
        if filename in measured and max(measured[filename]) < 1200 and not entry.get(
            "分辨率说明"
        ):
            result.error(
                f"manifest image {sequence}: add 分辨率说明 for image below 1200-pixel long edge"
            )

    local_names = {path.name for path in image_paths}
    if set(by_filename) != local_names:
        result.error(
            "manifest filenames do not match local images; "
            f"missing entries={sorted(local_names - set(by_filename))}, "
            f"missing files={sorted(set(by_filename) - local_names)}"
        )


def validate_knowledge_base(path: Path, require_ledger: bool, result: Result) -> None:
    text = read_utf8(path, result)
    if text is None:
        return
    check_index(text, require_ledger, result)


def check_publishable_text(text: str, label: str, result: Result) -> None:
    if SOURCE_ID_RE.search(text):
        result.error(f"{label}: source IDs are forbidden in publishable prose")
    for line_number, line in enumerate(text.splitlines(), start=1):
        if EDITOR_ARTIFACT_RE.match(line) or "[TODO:" in line:
            result.error(f"{label}:{line_number}: editorial artifact or placeholder remains")


def classify_status(folder: Path, requested: str) -> str:
    if requested != "auto":
        return requested
    return "partial" if "_部分完成_" in folder.name else "complete"


def plan_limits(path: Path, language: str):
    plan = json.loads(path.read_text("utf-8-sig"))
    matches = [item for item in plan["editions"] if item["language"] == language]
    if len(matches) != 1:
        raise ValueError("expected one matching edition")
    edition = matches[0]
    low, high = edition["minimum"], edition["maximum"]
    first, last = plan["illustrations"]
    if not all(type(n) is int for n in (low, high, first, last)):
        raise ValueError("invalid numeric limits")
    if not 0 < low < high or not 5 <= first <= last <= 10:
        raise ValueError("limits out of range")
    if edition["unit"] != ("words" if language == "en" else "chars"):
        raise ValueError("wrong counting unit")
    if first != last and [first, last] != [5, 10]:
        raise ValueError("invalid image range")
    return low, high, first if first == last else None


def validate_folder(
    folder: Path,
    status: str,
    minimum: int | None,
    maximum: int | None,
    staging: bool,
    language: str = "zh-CN",
    *,
    expected_images: int | None = None,
    plan_path: Path | None = None,
    evidence_path: Path | None = None,
    review_path: Path | None = None,
    visual_path: Path | None = None,
) -> Result:
    result = Result(status=status, folder=folder)
    if not folder.is_dir():
        result.error(f"folder does not exist: {folder}")
        return result

    if plan_path:
        try:
            limits = plan_limits(plan_path, language)
        except (OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
            result.error(f"invalid plan: {exc}")
            return result
        supplied = (minimum, maximum, expected_images)
        if any(a is not None and b is not None and a != b for a, b in zip(supplied, limits)):
            result.error("command limits conflict with plan")
            return result
        minimum, maximum, fixed = limits
        if fixed is not None:
            expected_images = fixed

    try:
        all_entries = list(folder.iterdir())
    except OSError as exc:
        result.error(f"cannot list delivery: {exc}")
        return result
    if any(path.is_symlink() or not (path.is_file() or path.is_dir()) for path in all_entries):
        result.error("delivery entries must be regular local files")
        return result
    subdirectories = [path.name for path in all_entries if path.is_dir()]
    if subdirectories:
        result.error(f"delivery folder must not contain subdirectories: {subdirectories}")
    files = [path for path in all_entries if path.is_file()]
    image_paths = [path for path in files if path.name.startswith("插图-")]

    if expected_images is not None and (
        len(image_paths) > expected_images or status == "complete" and len(image_paths) != expected_images
    ):
        result.error(f"expected {expected_images} images, found {len(image_paths)}")

    if status == "complete" and "_部分完成_" in folder.name:
        result.error("complete delivery folder name must not contain _部分完成_")
    if status == "partial" and not staging and "_部分完成_" not in folder.name:
        result.error("partial delivery folder name must contain _部分完成_")
    if status == "partial" and not any(path.name == STATUS_FILE for path in files):
        result.error(f"partial delivery requires {STATUS_FILE}")

    for path in image_paths:
        if not IMAGE_NAME_RE.fullmatch(path.name):
            result.error(f"invalid image filename: {path.name}")

    compact_paths = [path for path in files if path.name.endswith(COMPACT_SUFFIX)]
    if len(compact_paths) > 1:
        result.error(f"multiple compact article files found: {[p.name for p in compact_paths]}")

    allowed_docs = set(BASE_DOCS)
    if status == "partial":
        allowed_docs.add(STATUS_FILE)
    allowed_names = allowed_docs | {path.name for path in image_paths} | {
        path.name for path in compact_paths
    }
    unexpected = [path.name for path in files if path.name not in allowed_names]
    if unexpected:
        result.error(f"unexpected files in delivery folder: {unexpected}")

    if status == "complete":
        missing = BASE_DOCS - {path.name for path in files}
        if missing:
            result.error(f"complete delivery is missing documents: {sorted(missing)}")
        if len(compact_paths) != 1:
            result.error("complete delivery requires exactly one compact article")
        if not 5 <= len(image_paths) <= 10:
            result.error(f"complete delivery requires 5-10 images; found {len(image_paths)}")
        if not (folder / "插图网址.txt").exists():
            result.error("complete delivery requires 插图网址.txt")
    elif status == "partial":
        useful_names = {path.name for path in files} - {STATUS_FILE}
        if not useful_names:
            result.error("partial delivery contains no useful output besides its status file")
        if image_paths and not (folder / "插图网址.txt").exists():
            result.error("partial delivery with images requires 插图网址.txt")
        if (folder / "插图网址.txt").exists() and not image_paths:
            result.error("插图网址.txt must not be delivered without local images")

    article_texts: dict[str, str] = {}
    for doc_name in ("初稿.md", "终稿.md"):
        path = folder / doc_name
        if not path.exists():
            continue
        text = read_utf8(path, result)
        if text is None:
            continue
        article_texts[doc_name] = text
        title = extract_title(text, doc_name, result)
        if title:
            for problem in title_errors(title, doc_name, None, False):
                result.error(problem)
            result.detail(f"{doc_name} title: {title!r}")
        unit = "words" if language == "en" else "characters"
        count = visible_body_count(text, language)
        if not count:
            result.error(f"{doc_name}: empty body")
        result.detail(f"{doc_name} visible body {unit}: {count}")
        if minimum is not None and count < minimum:
            result.error(f"{doc_name}: body has {count} {unit}; minimum is {minimum}")
        if maximum is not None and count > maximum:
            result.error(f"{doc_name}: body has {count} {unit}; maximum is {maximum}")
        check_publishable_text(text, doc_name, result)

    if compact_paths:
        compact_path = compact_paths[0]
        compact_text = read_utf8(compact_path, result)
        if compact_text is not None:
            compact_title = extract_title(compact_text, compact_path.name, result)
            if compact_title:
                for problem in title_errors(compact_title, compact_path.name, 20, True):
                    result.error(problem)
                expected_name = compact_title + COMPACT_SUFFIX
                if compact_path.name != expected_name:
                    result.error(
                        f"compact filename must equal title plus suffix; expected {expected_name!r}"
                    )
                result.detail(f"compact title: {compact_title!r} ({len(compact_title)} code points)")
            compact_count = visible_body_count(compact_text)
            result.detail(f"compact visible body characters: {compact_count}")
            if not compact_count:
                result.error("compact article: empty body")
            if compact_count > 900:
                result.error(f"compact body has {compact_count} characters; maximum is 900")
            if IMAGE_RE.search(compact_text) or CAPTION_RE.search(compact_text):
                result.error("compact article must not contain images or image captions")
            check_publishable_text(compact_text, compact_path.name, result)

    if (folder / "知识库.md").exists():
        validate_knowledge_base(
            folder / "知识库.md",
            require_ledger=(
                "终稿.md" in article_texts or bool(compact_paths) or status == "complete"
            ),
            result=result,
        )

    if status == "complete" or review_path:
        check_editorial(folder, review_path, result)
    if evidence_path:
        check_evidence(evidence_path, folder, result)
    final_text = article_texts.get("终稿.md")
    if status == "partial" and not image_paths and final_text and IMAGE_RE.search(final_text):
        result.warning("partial text has unresolved image links, remove them before publication")
    if image_paths or (folder / "插图网址.txt").exists():
        validate_images(folder, image_paths, final_text, result, visual_path)

    if status == "partial":
        status_path = folder / STATUS_FILE
        if status_path.exists():
            status_text = read_utf8(status_path, result)
            if status_text is not None:
                for field_name in STATUS_FIELDS:
                    pattern = rf"^{re.escape(field_name)}[：:]\s*\S"
                    if not re.search(pattern, status_text, re.MULTILINE):
                        result.error(
                            f"{STATUS_FILE}: missing non-empty field {field_name}"
                        )
                if not re.search(
                    r"^状态[：:]\s*部分完成\s*$",
                    status_text,
                    re.MULTILINE,
                ):
                    result.error(f"{STATUS_FILE}: must contain 状态：部分完成")
                if not re.search(
                    r"^字数范围[：:]\s*[1-9]\d*\s*[-–—至]\s*[1-9]\d*",
                    status_text,
                    re.MULTILINE,
                ):
                    result.error(f"{STATUS_FILE}: 字数范围 must contain two positive bounds")
    return result


def parse_args(argv: Iterable[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=("zh-CN", "zh-TW", "en", "ja", "ko"), default="zh-CN")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--status", choices=("auto", "complete", "partial"), default="auto")
    parser.add_argument(
        "--staging",
        action="store_true",
        help="skip the final partial-folder name check during pre-package validation",
    )
    parser.add_argument("--audit-dir", type=Path, help="complete run with plan, evidence, review and visual JSON")
    parser.add_argument("--review", type=Path, help="private editorial review record")
    parser.add_argument("--evidence", type=Path, help="private claim record for both editions")
    parser.add_argument("--plan", type=Path, help="saved JSON output from plan.py")
    parser.add_argument("--images", type=int, choices=range(5, 11))
    parser.add_argument("--min", type=int, dest="minimum")
    parser.add_argument("--max", type=int, dest="maximum")
    return parser.parse_args(list(argv))


def main(argv: Iterable[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if args.minimum is not None and args.minimum <= 0:
        print("ERROR: --min must be positive", file=sys.stderr)
        return 2
    if args.maximum is not None and args.maximum <= 0:
        print("ERROR: --max must be positive", file=sys.stderr)
        return 2
    if (
        args.minimum is not None
        and args.maximum is not None
        and args.minimum >= args.maximum
    ):
        print("ERROR: --min must be smaller than --max", file=sys.stderr)
        return 2

    folder = args.folder.resolve()
    status = classify_status(folder, args.status)
    visual = None
    if args.audit_dir:
        if status != "complete" or args.plan or args.evidence or args.review:
            print("ERROR: --audit-dir requires complete status and no individual record paths", file=sys.stderr)
            return 2
        args.plan = args.audit_dir / "plan.json"
        args.evidence = args.audit_dir / "evidence.json"
        args.review = args.audit_dir / "review.json"
        visual = args.audit_dir / "visual.json"
    result = validate_folder(
        folder, status, args.minimum, args.maximum, args.staging, args.language,
        expected_images=args.images, plan_path=args.plan, evidence_path=args.evidence,
        review_path=args.review, visual_path=visual,
    )
    for message in result.details:
        print(f"INFO: {message}")
    for message in result.warnings:
        print(f"WARNING: {message}")
    for message in result.errors:
        print(f"ERROR: {message}", file=sys.stderr)
    if result.errors:
        print(
            f"FAIL {status}: {folder} ({len(result.errors)} error(s))",
            file=sys.stderr,
        )
        return 1
    print(f"PASS {status}: {folder}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
