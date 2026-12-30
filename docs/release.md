# v1.2.0 · Evidence, editorial review and image checks

Hotspot Article now checks reviewed passages in both editions against saved evidence records. Editing a checked passage or replacing an inspected image triggers a new review.

- Compare story angles and flag repeated openings or stock phrases in five languages.
- Verify the requested image count, decode every frame with Pillow and check local image links in reading order.
- Keep evidence, review notes and visual checks outside the delivery folder. Use `--audit-dir` for new complete runs. Earlier folders still support basic validation.

## Upgrade

Run `git pull --ff-only` in a clean Git installation on main. For a manual installation, back up local changes before replacing the skill folder with this release. Image validation requires Pillow. Text-only partial validation works without it.

Run this command from the repository root to check the included example.

```sh
uv run --python 3.12 --with-requirements requirements.txt python scripts/validate_deliverable.py examples/apollo11 --status complete --audit-dir evals/apollo
```

Review the single-source and ledger coverage warnings. A passing check still requires editorial judgment about factual support, image identity and reuse rights.

[中文使用手册](https://github.com/haop28661-byte/codex-hotspot-article/blob/v1.2.0/MANUAL.zh-CN.md) · [Changelog](https://github.com/haop28661-byte/codex-hotspot-article/blob/v1.2.0/CHANGELOG.md)
