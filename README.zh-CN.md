# Hotspot Article for Codex

[English](README.md) · **简体中文** · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

**一个热点，写成长文和短版。查得到出处，也看得见每张图的授权记录。**

![Hotspot Article](docs/social.png)

查原始来源 → 初稿 → 三轮审稿 → 独立短版 → 核验配图

只发下面这一行，就能按提示选平台、语言和风格。

```text
$hotspot-article
```

## 安装后，复制这段发给 Codex

```text
$hotspot-article
夜班公交对下班晚的人有多重要？用中文交流，写简体中文和英文两版。中文 2000–3000 字，英文 800–1200 词。微信公众号，深度分析。先给方案。
```

交流和文章语言独立选择。可以说「记住本项目偏好」或「仅本次」。默认先确认方案，明确说「跳过确认」可直接开始。

英文长文按词，中日韩按可见字符。短版统一不超过 900 个可见字符。缺图时保留已有成果，发布前请核对版权。

## 安装

Python 3.10+ · Git · Codex · [Pillow](requirements.txt) · [uv](https://docs.astral.sh/uv/)

**Windows PowerShell**

```powershell
git clone https://github.com/haop28661-byte/codex-hotspot-article.git "$HOME/.codex/skills/hotspot-article"
```

**macOS / Linux**

```sh
git clone https://github.com/haop28661-byte/codex-hotspot-article.git ~/.codex/skills/hotspot-article
```

## 智能匹配 · 深度分析 · 故事叙述 · 犀利评论 · 通俗科普 · 新闻报道 · 自媒体

X · 微信公众号 · 小红书 · 知乎 · Medium · Markdown

`知识库.md` → `初稿.md` → `终稿.md` + 5–10 🖼️ + `插图网址.txt`

### [阿波罗11号登月后，为什么先收一份月土](examples/apollo11/终稿.md)

[![NASA · AS11-40-5948](examples/apollo11/插图-05-AS11-40-5948.jpg)](examples/apollo11/终稿.md)

NASA · AS11-40-5948 · [Sources](examples/apollo11/知识库.md) · [Short read](examples/apollo11/月震仪听见了谁——贴图900字以内版本.md)

[Example · 实测文章](docs/example.md) · [中文手册](MANUAL.zh-CN.md) · [Settings](references/editions.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)

[![Tests](https://github.com/haop28661-byte/codex-hotspot-article/actions/workflows/tests.yml/badge.svg)](https://github.com/haop28661-byte/codex-hotspot-article/actions/workflows/tests.yml)
