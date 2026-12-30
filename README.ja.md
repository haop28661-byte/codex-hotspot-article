# Hotspot Article for Codex

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · **日本語** · [한국어](README.ko.md)

**一つの話題から、出典付きの長文、短縮版、掲載用画像まで。**

![Hotspot Article](docs/social.png)

調査 → 初稿 → 3回の推敲 → 短縮版 → 画像確認

下の一行だけ送ると、媒体・言語・文体を選べます。

```text
$hotspot-article
```

## インストール後に Codex に送る例

```text
$hotspot-article
深夜バスが夜勤の人に与える影響を日本語で2000～3000字の解説記事にしてください。先に企画を見せてください。
```

会話と記事の言語は別々に指定できます。「このプロジェクトで記憶」または「今回だけ」と伝えます。通常は企画を確認します。「確認を省略」で開始できます。

英語は単語数、日中韓は表示文字数で指定します。短縮版は900文字以内です。画像不足時は部分納品です。公開前に利用権を確認してください。

## インストール

Python 3.10+ · Git · Codex · [Pillow](requirements.txt) · [uv](https://docs.astral.sh/uv/)

**Windows PowerShell**

```powershell
git clone https://github.com/haop28661-byte/codex-hotspot-article.git "$HOME/.codex/skills/hotspot-article"
```

**macOS / Linux**

```sh
git clone https://github.com/haop28661-byte/codex-hotspot-article.git ~/.codex/skills/hotspot-article
```

## 自動 · 分析 · 物語 · 論評 · 解説 · 報道 · SNS

X · 微信公众号 · 小红书 · 知乎 · Medium · Markdown

`知识库.md` → `初稿.md` → `终稿.md` + 5–10 🖼️ + `插图网址.txt`

### [アポロ11号の月面活動を読む（中国語）](examples/apollo11/终稿.md)

[![NASA · AS11-40-5948](examples/apollo11/插图-05-AS11-40-5948.jpg)](examples/apollo11/终稿.md)

NASA · AS11-40-5948 · [Sources](examples/apollo11/知识库.md) · [Short read](examples/apollo11/月震仪听见了谁——贴图900字以内版本.md)

[Example · 实测文章](docs/example.md) · [中文手册](MANUAL.zh-CN.md) · [Settings](references/editions.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)

[![Tests](https://github.com/haop28661-byte/codex-hotspot-article/actions/workflows/tests.yml/badge.svg)](https://github.com/haop28661-byte/codex-hotspot-article/actions/workflows/tests.yml)
