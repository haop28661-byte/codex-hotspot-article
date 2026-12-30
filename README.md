# Hotspot Article for Codex

**English** · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

**One topic. A sourced feature, a short read and 5–10 checked illustrations.**

![Hotspot Article](docs/social.png)

Research → Draft → Three reviews → Short edition → Image checks

Send just the line below to choose your platform, language and style.

```text
$hotspot-article
```

## Paste into Codex after installation

```text
$hotspot-article
How do night buses affect shift workers? Write an English feature of 800–1200 words for Medium. Show me the plan first.
```

Choose the conversation and writing languages separately. Say “remember for this project” or “this time only”. Research waits for approval unless you say “skip confirmation”.

English uses words. Other editions use visible characters. The short version stays within 900 visible characters. Missing pictures lead to partial delivery. Check rights before publishing.

## What changes in v1.2.0

Compare two story angles before drafting. Check both articles against the same sources. If a reviewed passage changes, reopen its source. The editor also flags repeated openings and stock phrases for a second read.

Ask for eight images and the checker expects eight. Pillow decodes each image and the checker verifies the order of local links. Review the subject and reuse terms before publishing. Private review records stay outside the delivery folder.

## Installation

Python 3.10+ · Git · Codex · [Pillow](requirements.txt) · [uv](https://docs.astral.sh/uv/)

**Windows PowerShell**

```powershell
git clone https://github.com/haop28661-byte/codex-hotspot-article.git "$HOME/.codex/skills/hotspot-article"
```

**macOS / Linux**

```sh
git clone https://github.com/haop28661-byte/codex-hotspot-article.git ~/.codex/skills/hotspot-article
```

Run the Apollo 11 check from the repository root. An existing Git installation can update with `git pull --ff-only`.

```sh
uv run --python 3.12 --with-requirements requirements.txt python scripts/validate_deliverable.py examples/apollo11 --status complete --audit-dir evals/apollo
```

[v1.2.0](https://github.com/haop28661-byte/codex-hotspot-article/releases/tag/v1.2.0) · [Verification guide in Chinese](docs/verification.md)

## Auto · Analysis · Story · Commentary · Explainer · News · Social

X · 微信公众号 · 小红书 · 知乎 · Medium · Markdown

`知识库.md` → `初稿.md` → `终稿.md` + Short article + 5–10 🖼️ + `插图网址.txt`

### [Apollo 11 · Read the illustrated Chinese article](examples/apollo11/终稿.md)

[![NASA · AS11-40-5948](examples/apollo11/插图-05-AS11-40-5948.jpg)](examples/apollo11/终稿.md)

NASA · AS11-40-5948 · [Sources](examples/apollo11/知识库.md) · [Short read](examples/apollo11/月震仪听见了谁——贴图900字以内版本.md)

[Example · 实测文章](docs/example.md) · [中文手册](MANUAL.zh-CN.md) · [Settings](references/editions.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)

[![Tests](https://github.com/haop28661-byte/codex-hotspot-article/actions/workflows/tests.yml/badge.svg)](https://github.com/haop28661-byte/codex-hotspot-article/actions/workflows/tests.yml)
