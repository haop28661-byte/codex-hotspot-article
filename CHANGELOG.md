# Changes

## [v1.2.0](https://github.com/haop28661-byte/codex-hotspot-article/releases/tag/v1.2.0) · 2026-12-30

- Compare story angles, track editorial decisions and flag repeated openings or stock phrases in five languages.
- Link reviewed passages in both articles to source records. Reject unknown source IDs, empty indexes and unresolved final ledger entries.
- Check the requested image count, decode every frame with Pillow, verify local links in reading order and flag visually similar images for review.
- Reject empty article bodies and exclude single emphasis markers from visible character counts.
- Keep plan, evidence, editorial and visual records outside the delivery. Use `--audit-dir` for new complete runs. Existing folders can still use basic validation.
- Add [replay, stress and blind comparison tools](docs/verification.md), optional stage timing and a complete Apollo 11 audit example.

**Upgrade** • Install [Pillow](requirements.txt) for image checks or run the documented uv command. Text-only partial validation still works with the Python standard library.

## v1.1.0 · 2026-12-24

- Open the guided conversation with `$hotspot-article`. Save platform and style preferences on request. See the illustrated Apollo 11 example.

- Plan before research with an explicit skip option and project language preferences.
- Share research within one assignment and review each of five possible editions independently.
- Support seven editorial styles and six platform layouts.
- Count English long articles in words. Exclude localized captions from all counts.
- Retain the short article limit of 900 visible characters and existing delivery filenames.
