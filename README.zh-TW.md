# Hotspot Article for Codex

[English](README.md) · [简体中文](README.zh-CN.md) · **繁體中文** · [日本語](README.ja.md) · [한국어](README.ko.md)

**一個話題，寫出有來源的長文、精簡版與配圖清單。**

![Hotspot Article](docs/social.png)

查證 → 初稿 → 三輪審稿 → 短版 → 核對圖片

只傳下方這一行，即可依提示選擇平台、語言與風格。

```text
$hotspot-article
```

## 安裝後傳給 Codex

```text
$hotspot-article
夜班公車如何影響晚下班的人？用繁體中文寫 2000–3000 字，採故事敘述，先讓我確認方案。
```

對話和文章語言可分開選擇。可說「記住本專案偏好」或「僅限本次」。預設先確認，說「跳過確認」可直接開始。

英文長文按單字計算，中日韓按可見字元。短版上限為 900 個可見字元。缺圖時保留部分成果，發布前請確認授權。

## v1.2.0 更新內容

動筆前先比較兩個切入角度。長文與短文依同一組來源查核，已查核的句子改動後要重新核對出處。編輯也會標出重複的段落開頭和空泛的套話，供逐句判斷。

指定 8 張圖，驗收時就會核對是否有 8 張。Pillow 會完整解碼圖片，程式會檢查本機圖片的引用順序。發布前仍需確認畫面主體與使用授權。審閱紀錄存放在交付資料夾之外。

## 安裝

Python 3.10+ · Git · Codex · [Pillow](requirements.txt) · [uv](https://docs.astral.sh/uv/)

**Windows PowerShell**

```powershell
git clone https://github.com/haop28661-byte/codex-hotspot-article.git "$HOME/.codex/skills/hotspot-article"
```

**macOS / Linux**

```sh
git clone https://github.com/haop28661-byte/codex-hotspot-article.git ~/.codex/skills/hotspot-article
```

已用 Git 安裝時，可在儲存庫根目錄執行 `git pull --ff-only` 更新。用下列指令驗收阿波羅 11 號範例。

```sh
uv run --python 3.12 --with-requirements requirements.txt python scripts/validate_deliverable.py examples/apollo11 --status complete --audit-dir evals/apollo
```

[v1.2.0](https://github.com/haop28661-byte/codex-hotspot-article/releases/tag/v1.2.0) · [驗收指南（簡體中文）](docs/verification.md)

## 自動 · 分析 · 故事 · 評論 · 科普 · 新聞 · 社群

X · 微信公众号 · 小红书 · 知乎 · Medium · Markdown

`知识库.md` → `初稿.md` → `终稿.md` + 獨立短文 + 5–10 🖼️ + `插图网址.txt`

### [阿波羅11號登月後，為什麼先收一份月土](examples/apollo11/终稿.md)

[![NASA · AS11-40-5948](examples/apollo11/插图-05-AS11-40-5948.jpg)](examples/apollo11/终稿.md)

NASA · AS11-40-5948 · [Sources](examples/apollo11/知识库.md) · [Short read](examples/apollo11/月震仪听见了谁——贴图900字以内版本.md)

[Example · 实测文章](docs/example.md) · [中文手册](MANUAL.zh-CN.md) · [Settings](references/editions.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)

[![Tests](https://github.com/haop28661-byte/codex-hotspot-article/actions/workflows/tests.yml/badge.svg)](https://github.com/haop28661-byte/codex-hotspot-article/actions/workflows/tests.yml)
