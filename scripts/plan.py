"""Resolve project defaults and produce a reviewable article plan. No network access."""
import argparse
import json
import sys
from pathlib import Path
import tempfile

LANGS = ("zh-CN", "zh-TW", "en", "ja", "ko")
STYLES = ("auto", "analysis", "story", "commentary", "explainer", "news", "social")
PLATFORMS = ("x", "wechat", "xiaohongshu", "zhihu", "medium", "markdown")


def resolve(args):
    path = args.project.resolve() / ".hotspot-article" / "preferences.json"
    saved = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if not isinstance(saved, dict):
        raise ValueError("preferences must be an object")
    platform = args.platform or saved.get("platform", "x")
    style = args.style or saved.get("style", "auto")
    if platform not in PLATFORMS or style not in STYLES:
        raise ValueError("invalid saved platform or style")
    ui = args.ui or saved.get("ui", "auto")
    languages = args.languages or saved.get("languages", ["auto"])
    if ui not in (*LANGS, "auto") or not isinstance(languages, list) or not languages:
        raise ValueError("invalid project preferences")
    if languages != ["auto"] and any(lang not in LANGS for lang in languages):
        raise ValueError("choose auto alone or one or more supported languages")
    if len(set(languages)) != len(languages):
        raise ValueError("duplicate language")
    conversation = args.message if ui == "auto" else ui
    targets = [conversation] if languages == ["auto"] else languages
    editions = []
    if not args.topic.strip():
        raise ValueError("missing topic")
    for lang in targets:
        bounds = args.words if lang == "en" else args.chars
        unit = "words" if lang == "en" else "chars"
        if not bounds or not 0 < bounds[0] < bounds[1]:
            raise ValueError(f"{lang} requires --{unit} MIN MAX with 0 < MIN < MAX")
        editions.append(dict(language=lang, unit=unit, minimum=bounds[0], maximum=bounds[1]))
    if args.save:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            pending = Path(tmp.name)
        try:
            pending.write_text(json.dumps(dict(ui=ui, languages=languages, style=style, platform=platform), indent=2) + "\n",
                               encoding="utf-8")
            pending.replace(path)
        finally:
            pending.unlink(missing_ok=True)
    return dict(topic=args.topic, ui=conversation, editions=editions, style=style,
                platform=platform, confirmation_required=not args.skip_confirmation,
                compact_max_chars=900, illustrations=[args.images, args.images] if args.images else [5, 10])


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", type=Path, required=True)
    p.add_argument("--topic", required=True)
    p.add_argument("--message", choices=LANGS, required=True)
    p.add_argument("--ui", choices=(*LANGS, "auto"))
    p.add_argument("--languages", nargs="+", choices=(*LANGS, "auto"))
    p.add_argument("--words", nargs=2, type=int)
    p.add_argument("--chars", nargs=2, type=int)
    p.add_argument("--style", choices=STYLES)
    p.add_argument("--platform", choices=PLATFORMS)
    p.add_argument("--images", type=int, choices=range(5, 11))
    p.add_argument("--save", action="store_true")
    p.add_argument("--skip-confirmation", action="store_true")
    return p


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cli = parser()
    try:
        print(json.dumps(resolve(cli.parse_args()), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        cli.error(str(error))
