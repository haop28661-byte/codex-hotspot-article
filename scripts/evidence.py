"""Check ledger links and compare reviewed passages to the delivered editions."""
from __future__ import annotations

import json
from pathlib import Path
import re
from urllib.parse import urlsplit


ID = re.compile(r"\[(S\d{2,})\]")


def _section(text, heading):
    match = re.search(rf"^##[ \t]+(?:\d+\.[ \t]*)?(?:{heading})[ \t]*$"
                      r"(.*?)(?=^##[ \t]+|\Z)", text, re.M | re.S)
    return match.group(1) if match else ""


def _index(text):
    for line in _section(text, "Source index|来源索引").splitlines():
        match = ID.search(line)
        if match:
            yield match[1], line


def _ledger(text):
    return [line.strip() for line in _section(text, "终稿事实核对").splitlines()
            if line.strip().startswith("|")]


def check_index(text, require_ledger, result):
    ids = set()
    for source, line in _index(text):
        if source in ids:
            result.error(f"知识库.md: duplicate source [{source}]")
        if not ID.sub("", line).strip(" \t-*|_`"):
            result.error(f"知识库.md: empty source [{source}]")
        ids.add(source)
    if not ids:
        result.error("知识库.md: missing or empty source index")
    for ref in sorted(set(ID.findall(text)) - ids):
        result.error(f"知识库.md: unknown source [{ref}]")
    if not require_ledger:
        return
    rows = _ledger(text)
    if not any(ID.search(line) for line in rows):
        result.error("知识库.md: 终稿事实核对 has no source-linked rows")
    for i, row in enumerate(rows):
        if ID.search(row) or i >= 2:
            cells = re.split(r"(?<!\\)\|", row.strip("|"))
            if not ID.search(row) or len(cells) < 5 or not all(c.strip() for c in cells):
                result.error(f"知识库.md: incomplete ledger row {i+1}")
            if result.status == "complete" and re.search(
                    r"待补|需降级|未核对|待核查|待核实|\bpending\b", cells[-1], re.I):
                result.error(f"知识库.md: unresolved ledger row {i+1}")


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _check_sources(sources, index):
    _require(isinstance(sources, dict) and sources, "missing sources")
    urls = set()
    for key, record in sources.items():
        _require(key in index and isinstance(record, dict), f"invalid source {key}")
        url = record.get("url")
        _require(_text(url) and urlsplit(url).scheme in {"http", "https"}
                 and urlsplit(url).hostname and re.search(
                     r"(?<![\w/])" + re.escape(url) + r"(?=$|[\s|)>,，。])", index[key]),
                 f"{key}: check URL")
        origin = record.get("origin")
        _require(_text(origin), f"{key}: missing original publisher")
        _require(url not in urls, f"{key}: reuse source ID for duplicate URL")
        urls.add(url)


def _check_claims(data, kb, articles, result):
    _require(isinstance(data, dict) and data.get("version") == 1, "expected version 1")
    sources = data.get("sources")
    _check_sources(sources, dict(_index(kb)))
    claims = data.get("claims")
    _require(isinstance(claims, list) and claims, "missing claims")
    rows = _ledger(kb)
    seen = set()
    covered = set()
    unmatched = {row for row in rows if ID.search(row)}
    single_origin = []
    for n, claim in enumerate(claims, 1):
        _require(isinstance(claim, dict), f"invalid claim {n}")
        key = claim.get("id")
        _require(_text(key) and key not in seen, f"missing or duplicate ID at claim {n}")
        seen.add(key)
        _require(claim.get("status") == "verified", f"{key}: unresolved claim")
        _require(claim.get("type") in ("事实", "当事方说法", "媒体判断", "作者推断"), f"{key}: missing claim type")
        if "conflict" in claim:
            _require(_text(claim["conflict"]) and _text(claim.get("resolution")),
                     f"{key}: record conflict and resolution")
        refs = claim.get("support")
        _require(isinstance(refs, dict) and refs and refs.keys() <= sources.keys()
                 and all(_text(loc) for loc in refs.values()), f"{key}: check source locators")
        label = claim.get("ledger")
        _require(_text(label), f"{key}: missing ledger label")
        matched = [row for row in rows if label in row and refs.keys() <= set(ID.findall(row))]
        _require(len(matched) == 1, f"{key}: ambiguous or missing ledger row")
        unmatched.discard(matched[0])
        if len({sources[s]["origin"].strip().casefold() for s in refs}) < 2:
            single_origin.append(key)
        spans = claim.get("spans")
        _require(isinstance(spans, dict) and spans and spans.keys() <= articles.keys(),
                 f"{key}: expected long or compact passages")
        for edition, span in spans.items():
            _require(_text(span) and articles[edition].count(span) == 1,
                     f"{key}: {edition} passage changed or ambiguous, recheck source")
            covered.add(edition)
    _require(covered == articles.keys(), "expected reviewed claims for both editions")
    if unmatched:
        result.warning(f"Review {len(unmatched)} ledger rows without registered claim passages")
    if single_origin:
        result.warning("One recorded source family, review independence: " + ", ".join(single_origin))


def check_evidence(path: Path, folder: Path, result):
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        kb = (folder / "知识库.md").read_text(encoding="utf-8-sig")
        compact = list(folder.glob("*——贴图900字以内版本.md"))
        _require(len(compact) == 1, "expected one compact article")
        articles = {"long": (folder / "终稿.md").read_text(encoding="utf-8-sig"),
                    "compact": compact[0].read_text(encoding="utf-8-sig")}
        _check_claims(data, kb, articles, result)
    except (ValueError, OSError, RecursionError) as error:
        result.error(f"evidence: {error}")
