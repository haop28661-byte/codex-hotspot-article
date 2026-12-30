"""Verify local embeds, full image streams, and possible visual duplicates."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import warnings
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from validate_deliverable import Result

IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
MAX_FRAME_PIXELS = 90_000_000
MAX_TOTAL_PIXELS = 200_000_000
MAX_FRAMES = 1000
FORMATS = ("JPEG", "PNG", "GIF", "BMP", "WEBP")


def _decode(path: Path) -> tuple[tuple[str, int, int], int]:
    from PIL import Image, ImageOps, ImageSequence

    if path.is_symlink() or not path.is_file():
        raise ValueError("expected a regular local file")
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        with Image.open(path, formats=FORMATS) as image:
            if image.format not in FORMATS:
                raise ValueError(f"unsupported container {image.format}")
            image.verify()
        # verify() checks container integrity, but leaves the file unusable for load().
        with Image.open(path, formats=FORMATS) as image:
            metadata = (image.format, image.width, image.height)
            total = 0
            fingerprint = None
            for index, frame in enumerate(ImageSequence.Iterator(image)):
                pixels = frame.width * frame.height
                total += pixels
                if index >= MAX_FRAMES or pixels > MAX_FRAME_PIXELS or total > MAX_TOTAL_PIXELS:
                    raise ValueError("image exceeds safe frame or pixel budget")
                frame.load()
                if index == 0:
                    thumb = ImageOps.exif_transpose(frame.resize((9, 9), reducing_gap=3.0)).convert("L")
                    luminance = thumb.resize((9, 8)).tobytes()
                    fingerprint = 0
                    for i, value in enumerate(luminance):
                        if i % 9:
                            fingerprint = fingerprint * 2 + (value > luminance[i - 1])
            if fingerprint is None:
                raise ValueError("empty image sequence")
            return metadata, fingerprint


def check_images(
    image_paths: list[Path],
    entries: list[dict[str, str]],
    final_text: str | None,
    result: Result,
) -> dict[str, tuple[str, int, int]]:
    ordered = sorted(path.name for path in image_paths)
    for index, entry in enumerate(entries, 1):
        if entry.get("序号") != f"{index:02d}":
            result.error(f"manifest entry {index}: expected [插图 {index:02d}]")
    if [entry.get("本地文件名") for entry in entries] != ordered:
        result.error("manifest filenames must follow the numbered image order")
    if final_text is not None:
        targets = [name.removeprefix("./") for name in IMAGE_RE.findall(final_text)]
        if targets != ordered:
            result.error(f"embed each local image once in manifest order using its filename: {targets}")

    if not image_paths:
        return {}
    try:
        from PIL import Image
    except ImportError:
        result.error("Pillow unavailable. Install Pillow to verify images or deliver text only as partial.")
        return {}

    decoded = {}
    fingerprints: dict[str, int] = {}
    for path in image_paths:
        try:
            decoded[path.name], fingerprint = _decode(path)
        except (OSError, ValueError, SyntaxError, OverflowError, EOFError, struct.error,
                IndexError, TypeError, RuntimeError,
                Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
            result.error(f"{path.name}: cannot fully decode image ({exc})")
            continue
        for name, other in fingerprints.items():
            if (fingerprint ^ other).bit_count() <= 5:
                result.warning(f"{path.name} visually resembles {name}. Compare the originals.")
        fingerprints[path.name] = fingerprint
    return decoded


def image_digest(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def visual_template(manifest, digests):
    return {
        "manifest": hashlib.sha256(manifest.encode()).hexdigest(),
        "images": {name: {"sha256": digest, "observation": "", "match": ""}
                   for name, digest in sorted(digests.items())},
    }


def check_visual(path, manifest, digests, result):
    expected = visual_template(manifest, digests)
    try:
        record = json.loads(path.read_text("utf-8-sig"))
        if not isinstance(record, dict) or record.get("manifest") != expected["manifest"]:
            raise ValueError("manifest changed, recheck placement, source and rights")
        entries = record.get("images")
        if not isinstance(entries, dict) or entries.keys() != digests.keys():
            raise ValueError("image list changed")
        for name, digest in digests.items():
            row = entries[name]
            if not isinstance(row, dict) or row.get("sha256") != digest:
                raise ValueError(f"{name}: image changed since inspection")
            for field in ("observation", "match"):
                if not isinstance(row.get(field), str) or not row[field].strip():
                    raise ValueError(f"{name}: missing visual {field}")
    except (ValueError, OSError, RecursionError) as exc:
        result.error(f"visual review: {exc}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Prepare a blank visual inspection record")
    parser.add_argument("folder", type=Path)
    folder = parser.parse_args().folder
    try:
        manifest = (folder/"插图网址.txt").read_text("utf-8-sig")
        digests = {p.name: image_digest(p) for p in folder.glob("插图-*")
                   if p.is_file() and not p.is_symlink()}
        print(json.dumps(visual_template(manifest, digests), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
