#!/usr/bin/env python3
"""Static validation checks for Obsidian UserCSS styles, Stylus bundle parity, and PII safety."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_bundle import build_bundle  # noqa: E402
from style_parser import parse_moz_document_sections, parse_userstyle_metadata  # noqa: E402

EMPTY_RULE_RE = re.compile(r"(?:^|[;{}])\s*[^{}@;]+\{\s*\}", re.MULTILINE)
ATTR_SUBSTRING_RE = re.compile(r"\*=")
DESCENDANT_SELECTION_RE = re.compile(r"(?:^|[\s,{])::selection")
UNANCHORED_HAS_RE = re.compile(r"(?:^|[\s,{]):has\(")
ACTIVE_BACKDROP_RE = re.compile(r"(?<![a-z(-])backdrop-filter\s*:(?!\s*none\b)")
MAX_BACKDROP_FILTERS_PER_STYLE = 4
FORBIDDEN_TEXT_PATTERNS = [
    (re.compile(r"/home/[a-zA-Z0-9._-]+"), "local home directory path"),
    (re.compile(r"[A-Za-z0-9._%+-]+@uci\.edu", re.IGNORECASE), "personal university email"),
]
TEXT_SCAN_DIRS = ("styles", "docs", "scripts", "tests", ".github")
TEXT_SCAN_FILES = ("README.md", "LICENSE", "stylus-oled-import.json")


def strip_comments_and_strings(css_text: str) -> str:
    """Return CSS skeleton with comment and quoted string contents blanked out for structural checks."""
    out: list[str] = []
    i = 0
    in_str: str | None = None
    in_cmt = False
    n = len(css_text)
    while i < n:
        ch = css_text[i]
        nxt = css_text[i + 1] if i + 1 < n else ""
        if in_cmt:
            if ch == "*" and nxt == "/":
                in_cmt = False
                i += 2
                continue
            out.append("\n" if ch == "\n" else " ")
            i += 1
            continue
        if in_str:
            if ch == "\\":
                i += 2
                continue
            if ch == in_str:
                in_str = None
                out.append(ch)
            else:
                out.append(" ")
            i += 1
            continue
        if ch == "/" and nxt == "*":
            in_cmt = True
            i += 2
            continue
        if ch in ('"', "'"):
            in_str = ch
            out.append(ch)
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def iter_selector_lists(skeleton: str) -> list[str]:
    """Extract top-level and nested at-rule CSS selector headers from a comment/string-stripped skeleton."""
    selectors: list[str] = []
    buf: list[str] = []
    block_stack: list[str] = []
    for ch in skeleton:
        decl_depth = block_stack.count("decl")
        if ch == "{":
            header = "".join(buf).strip()
            buf.clear()
            if decl_depth == 0:
                if header.startswith("@"):
                    block_stack.append("at")
                else:
                    if header:
                        selectors.append(header)
                    block_stack.append("decl")
            else:
                block_stack.append("decl")
        elif ch == "}":
            buf.clear()
            if block_stack:
                block_stack.pop()
        elif ch == ";" and decl_depth == 0:
            buf.clear()
        elif decl_depth == 0:
            buf.append(ch)
    return selectors


def validate_all(*, check_bundle: bool = True) -> list[str]:
    """Validate all stylesheets, metadata uniqueness, selector perf guards, bundle parity, and PII safety."""
    errors: list[str] = []
    styles = sorted((ROOT / "styles").glob("*.user.css"))
    if not styles:
        return ["No *.user.css files found under styles/"]

    seen_names: dict[str, Path] = {}
    for style_path in styles:
        text = style_path.read_text(encoding="utf-8")
        try:
            meta = parse_userstyle_metadata(text)
            if meta["name"] in seen_names:
                errors.append(
                    f"{style_path.name}: duplicate @name {meta['name']!r} (already in {seen_names[meta['name']].name})"
                )
            seen_names[meta["name"]] = style_path

            sections = parse_moz_document_sections(text)
            active_bf_count = 0
            for idx, sec in enumerate(sections):
                skeleton = strip_comments_and_strings(sec.body)
                if EMPTY_RULE_RE.search(skeleton):
                    errors.append(f"{style_path.name} section[{idx}]: contains an empty CSS rule block '{{}}'")
                active_bf_count += len(ACTIVE_BACKDROP_RE.findall(skeleton))
                for sel in iter_selector_lists(skeleton):
                    sel_clean = ATTR_SUBSTRING_RE.sub("ATTR_SUB=", sel)
                    if "*" in sel_clean:
                        errors.append(
                            f"{style_path.name} section[{idx}]: universal '*' selector degrades recalc: {sel.strip()[:90]!r}"
                        )
                    if DESCENDANT_SELECTION_RE.search(sel):
                        errors.append(
                            f"{style_path.name} section[{idx}]: bare/descendant '::selection' acts as '*::selection': {sel.strip()[:90]!r}"
                        )
                    if UNANCHORED_HAS_RE.search(sel):
                        errors.append(
                            f"{style_path.name} section[{idx}]: unanchored ':has(...)' scans subtrees: {sel.strip()[:90]!r}"
                        )
            if active_bf_count > MAX_BACKDROP_FILTERS_PER_STYLE:
                errors.append(
                    f"{style_path.name}: {active_bf_count} active backdrop-filter declarations exceed cap {MAX_BACKDROP_FILTERS_PER_STYLE}"
                )
        except ValueError as exc:
            errors.append(f"{style_path.name}: {exc}")

    if check_bundle:
        import json

        bundle_path = ROOT / "stylus-oled-import.json"
        if not bundle_path.exists():
            errors.append("Missing stylus-oled-import.json bundle")
        else:
            expected = json.dumps(build_bundle(), indent=2, ensure_ascii=False) + "\n"
            actual = bundle_path.read_text(encoding="utf-8")
            if actual != expected:
                errors.append("stylus-oled-import.json is out of sync with styles/*.user.css")

    scan_paths: list[Path] = []
    for d in TEXT_SCAN_DIRS:
        p = ROOT / d
        if p.is_dir():
            scan_paths.extend(f for f in p.rglob("*") if f.is_file() and f.suffix != ".pyc" and "__pycache__" not in f.parts)
    for f in TEXT_SCAN_FILES:
        p = ROOT / f
        if p.is_file():
            scan_paths.append(p)

    for file_path in scan_paths:
        # Allow validate_styles.py itself to define its own pattern descriptions without matching '/home/'.
        if file_path.resolve() == Path(__file__).resolve():
            continue
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        for pat, desc in FORBIDDEN_TEXT_PATTERNS:
            m = pat.search(content)
            if m:
                errors.append(f"{file_path.relative_to(ROOT)}: contains {desc}: {m.group(0)!r}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-bundle", action="store_true", help="Skip bundle parity verification.")
    args = parser.parse_args()

    errors = validate_all(check_bundle=not args.skip_bundle)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"OK: validated {len(list((ROOT / 'styles').glob('*.user.css')))} styles with 0 issues.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
