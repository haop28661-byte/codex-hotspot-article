# Hotspot Article for Codex

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · **한국어**

**주제 하나로 출처가 있는 긴 글과 요약본, 이미지 목록을 만드세요.**

![Hotspot Article](docs/social.png)

조사 → 초안 → 세 차례 검토 → 짧은 글 → 이미지 확인

아래 한 줄을 보내면 플랫폼과 언어, 문체를 선택할 수 있습니다.

```text
$hotspot-article
```

## 설치 후 Codex에 보낼 예시

```text
$hotspot-article
심야 버스가 야간 근무자에게 미치는 영향을 한국어 2000~3000자로 분석해 주세요. 먼저 기획안을 보여 주세요.
```

대화와 글의 언어를 따로 지정하세요. “프로젝트에 저장” 또는 “이번만”을 선택할 수 있습니다. 기본적으로 승인을 기다리며 “확인 생략”으로 바로 시작합니다.

영어는 단어 수, 한중일은 표시 글자 수로 셉니다. 짧은 글은 900자 이내입니다. 이미지 부족 시 일부만 전달합니다. 게시 전 사용 권한을 확인하세요.

## 설치

Python 3.10+ · Git · Codex · [Pillow](requirements.txt) · [uv](https://docs.astral.sh/uv/)

**Windows PowerShell**

```powershell
git clone https://github.com/haop28661-byte/codex-hotspot-article.git "$HOME/.codex/skills/hotspot-article"
```

**macOS / Linux**

```sh
git clone https://github.com/haop28661-byte/codex-hotspot-article.git ~/.codex/skills/hotspot-article
```

## 자동 · 분석 · 이야기 · 논평 · 해설 · 뉴스 · 소셜

X · 微信公众号 · 小红书 · 知乎 · Medium · Markdown

`知识库.md` → `初稿.md` → `终稿.md` + 5–10 🖼️ + `插图网址.txt`

### [아폴로 11호 달 탐사 기사 읽기（중국어）](examples/apollo11/终稿.md)

[![NASA · AS11-40-5948](examples/apollo11/插图-05-AS11-40-5948.jpg)](examples/apollo11/终稿.md)

NASA · AS11-40-5948 · [Sources](examples/apollo11/知识库.md) · [Short read](examples/apollo11/月震仪听见了谁——贴图900字以内版本.md)

[Example · 实测文章](docs/example.md) · [中文手册](MANUAL.zh-CN.md) · [Settings](references/editions.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)

[![Tests](https://github.com/haop28661-byte/codex-hotspot-article/actions/workflows/tests.yml/badge.svg)](https://github.com/haop28661-byte/codex-hotspot-article/actions/workflows/tests.yml)
