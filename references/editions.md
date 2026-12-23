# Edition settings

Run this from the active project, substituting the actual skill path and the user's choices.

```sh
python "<skill-root>/scripts/plan.py" --project . --message zh-CN --topic "夜班公交" --languages zh-CN en --chars 2000 3000 --words 800 1200 --platform wechat --style analysis
```

- Map Simplified Chinese, Traditional Chinese, English, Japanese and Korean to `zh-CN zh-TW en ja ko`. Derive `--message` from the request. Use `--ui` for a fixed conversation language. Use `--languages` for one or more article languages. Each option accepts `auto` to restore defaults. Automatic conversation follows the request and automatic articles follow the conversation.
- Save language, platform and style only on request with `--save` in the active project's `.hotspot-article/preferences.json` after review. Omit for one-offs. Never store a topic or approval there. Pass `--skip-confirmation` only for an explicit waiver. The script returns the brief. The conversational Skill enforces the pause.
- Ask only for missing information. For mixed scripts collect a character range and an English word range. For separate ranges within a unit run the planner separately without saving individual overrides. The short version always uses 900 visible characters, including punctuation but excluding whitespace. Keep the 20-character short title limit.
- Share primary-source research only within this request. Keep original quotations and source links in each knowledge base. Adapt examples, headings, imagery, units and idioms to the audience. Check translated claims against originals and repeat all three reviews and the ledger for each edition. Do not reuse a previous task.
- For multiple editions append a locale suffix to the topic before the partial marker, e.g. `夜班公交-en` and `夜班公交-ja`. Use independent temporary workspaces, flat output folders and validation for each. Keep partial workspaces. Report each status separately. On resume use the original language and range. Keep the existing Chinese filenames, manifest and status keys for compatibility. Explain them in the user's language.
- Use these standalone caption prefixes inside single asterisks: 图注：, 圖說：, Caption: , キャプション：, 캡션: . Use natural regional Chinese forms, idiomatic English, consistent Japanese register or consistent Korean speech levels. Check names and translated terms manually.

## Style

| Option | Editorial direction |
|---|---|
| auto | Choose and explain a fit based on the question before approval. |
| analysis | Explain mechanisms and compare competing interpretations. |
| story | Follow a documented person or decision through time. Never invent scenes. |
| commentary | State a position and confront the strongest counterargument. |
| explainer | Define the key concept with a worked example. |
| news | Lead with verified developments, chronology and attribution. Keep opinion separate. |
| social | Open with a specific consequence. Avoid exaggerated promises. |

## Platform

| Option | Presentation |
|---|---|
| x | Short opening, focused sections and a compact shareable argument. |
| wechat | Lead with reader impact, use short subheads and paced inline pictures. |
| xiaohongshu | Lead with the compact version in the report. Use numbered takeaways and a visual sequence. |
| zhihu | Frame a question, answer directly and address objections. |
| medium | Use a descriptive headline and an essay arc with context for unfamiliar readers. |
| markdown | Use portable headings, lists and relative image links. |

Keep both article lengths and the full evidence and rights checks for every platform. These are editorial presets. Never publish automatically.

Use `--images 5` through `--images 10` for a fixed count. When omitted, select 5–10 relevant pictures.
