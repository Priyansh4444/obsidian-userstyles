#!/usr/bin/env python3
"""Generate or verify stylus-oled-import.json directly from styles/*.user.css."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from style_parser import parse_moz_document_sections, parse_userstyle_metadata  # noqa: E402

GIST_RAW_BASE = "https://gist.githubusercontent.com/Priyansh4444/cd85642c0d14264783df43511fa5d000/raw"
STYLE_ORDER = [
    "chatgpt-oled.user.css",
    "gemini-notebook-oled.user.css",
    "gemini-oled.user.css",
    "youtube-oled.user.css",
    "instagram-oled.user.css",
    "gmail-oled.user.css",
    "calendar-oled.user.css",
    "google-oled.user.css",
]


def build_bundle() -> list[dict]:
    """Construct the Stylus JSON import array from all .user.css files in styles/."""
    styles_dir = ROOT / "styles"
    discovered = {p.name for p in styles_dir.glob("*.user.css")}
    expected = set(STYLE_ORDER)
    if discovered != expected:
        missing = sorted(expected - discovered)
        extra = sorted(discovered - expected)
        raise RuntimeError(f"Style set mismatch in {styles_dir}: missing={missing}, extra={extra}")

    entries: list[dict] = []
    for filename in STYLE_ORDER:
        source_text = (styles_dir / filename).read_text(encoding="utf-8")
        meta = parse_userstyle_metadata(source_text)
        moz_sections = parse_moz_document_sections(source_text)

        bundle_sections: list[dict] = []
        for sec in moz_sections:
            item: dict[str, object] = {"code": sec.body}
            item.update(sec.targets)
            bundle_sections.append(item)

        entries.append(
            {
                "enabled": True,
                "name": meta["name"],
                "sections": bundle_sections,
                "sourceCode": source_text,
                "updateUrl": f"{GIST_RAW_BASE}/{filename}",
                "usercssData": meta,
            }
        )
    return entries


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify stylus-oled-import.json matches the generated bundle without modifying it.",
    )
    args = parser.parse_args()

    rendered = json.dumps(build_bundle(), indent=2, ensure_ascii=False) + "\n"
    bundle_path = ROOT / "stylus-oled-import.json"

    if args.check:
        if not bundle_path.exists():
            print(f"FAIL: missing {bundle_path}", file=sys.stderr)
            return 1
        current = bundle_path.read_text(encoding="utf-8")
        if current != rendered:
            print("FAIL: stylus-oled-import.json is out of date; run scripts/build_bundle.py", file=sys.stderr)
            return 1
        print(f"OK: {bundle_path.name} matches {len(STYLE_ORDER)} styles.")
        return 0

    bundle_path.write_text(rendered, encoding="utf-8")
    print(f"Wrote {bundle_path} with {len(STYLE_ORDER)} styles.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
