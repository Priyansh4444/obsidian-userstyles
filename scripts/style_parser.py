"""Shared string- and comment-aware UserCSS and @-moz-document parser helpers."""

from __future__ import annotations

import re
from dataclasses import dataclass

EXPECTED_NAMESPACE = "github.com/Priyansh4444/oled-userstyles"
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
HEADER_RE = re.compile(r"/\*\s*==UserStyle==\s*\n(.*?)\n\s*==/UserStyle==\s*\*/", re.DOTALL)


@dataclass(frozen=True)
class MozSection:
    """Represents a single @-moz-document section parsed from a UserCSS file."""

    clause: str
    body: str
    targets: dict[str, list[str]]


def parse_userstyle_metadata(css_text: str) -> dict[str, str]:
    """Extract required UserStyle header fields from a .user.css file."""
    match = HEADER_RE.search(css_text)
    if not match:
        raise ValueError("Missing /* ==UserStyle== ... ==/UserStyle== */ metadata header")

    meta: dict[str, str] = {}
    for raw_line in match.group(1).splitlines():
        line = raw_line.strip()
        if not line.startswith("@"):
            continue
        parts = line.split(None, 1)
        key = parts[0][1:]
        meta[key] = parts[1].strip() if len(parts) > 1 else ""

    for required in ("name", "namespace", "version", "description"):
        if not meta.get(required):
            raise ValueError(f"Missing required metadata key @{required}")

    if meta["namespace"] != EXPECTED_NAMESPACE:
        raise ValueError(f"Unexpected @namespace {meta['namespace']!r} (expected {EXPECTED_NAMESPACE!r})")
    if not SEMVER_RE.match(meta["version"]):
        raise ValueError(f"Invalid @version {meta['version']!r}; expected X.Y.Z semver")

    return {
        "name": meta["name"],
        "namespace": meta["namespace"],
        "version": meta["version"],
        "description": meta["description"],
    }


def _consume_target_call_arg(clause: str, start: int) -> tuple[str, int]:
    """Read a quoted string inside domain("...") / regexp("...") preserving escapes."""
    i = start
    while i < len(clause) and clause[i].isspace():
        i += 1
    if i >= len(clause) or clause[i] not in ('"', "'"):
        raise ValueError(f"Expected quoted argument in @-moz-document clause near: {clause[start:start + 40]!r}")

    quote = clause[i]
    i += 1
    chars: list[str] = []
    while i < len(clause):
        ch = clause[i]
        if ch == "\\" and i + 1 < len(clause):
            chars.append(clause[i + 1])
            i += 2
            continue
        if ch == quote:
            i += 1
            while i < len(clause) and clause[i].isspace():
                i += 1
            if i >= len(clause) or clause[i] != ")":
                raise ValueError(f"Expected closing ')' in @-moz-document clause near: {clause[start:start + 40]!r}")
            return "".join(chars), i + 1
        chars.append(ch)
        i += 1

    raise ValueError(f"Unterminated string literal in @-moz-document clause: {clause!r}")


def parse_moz_targets(clause: str) -> dict[str, list[str]]:
    """Parse Stylus section matchers (domains, regexps, urlPrefixes, urls) from @-moz-document header."""
    prefix = "@-moz-document"
    if not clause.startswith(prefix):
        raise ValueError(f"Invalid @-moz-document clause: {clause!r}")

    key_map = {
        "domain": "domains",
        "regexp": "regexps",
        "url-prefix": "urlPrefixes",
        "url": "urls",
    }
    targets: dict[str, list[str]] = {}
    i = len(prefix)
    while i < len(clause):
        if clause[i].isspace() or clause[i] == ",":
            i += 1
            continue
        matched = False
        for fn, target_key in key_map.items():
            token = f"{fn}("
            if clause.startswith(token, i):
                val, i = _consume_target_call_arg(clause, i + len(token))
                if target_key == "regexps":
                    try:
                        re.compile(val)
                    except re.error as exc:
                        raise ValueError(f"Invalid regex in @-moz-document regexp({val!r}): {exc}") from exc
                targets.setdefault(target_key, []).append(val)
                matched = True
                break
        if not matched:
            raise ValueError(f"Unknown token in @-moz-document clause at index {i}: {clause[i:i + 40]!r}")

    if not targets:
        raise ValueError(f"Empty @-moz-document target list: {clause!r}")
    return targets


def check_css_syntax(css_text: str) -> list[str]:
    """Verify balanced CSS comments, strings, braces, and catch empty rules outside regexps."""
    errors: list[str] = []
    i = 0
    depth = 0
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
            i += 1
            continue
        if in_str:
            if ch == "\\":
                i += 2
                continue
            if ch == in_str:
                in_str = None
            i += 1
            continue

        if ch == "/" and nxt == "*":
            in_cmt = True
            i += 2
            continue
        if ch in ('"', "'"):
            in_str = ch
            i += 1
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                errors.append(f"Unexpected closing brace '}}' at offset {i}")
                break
        i += 1

    if in_cmt:
        errors.append("Unterminated CSS block comment /* ... */")
    if in_str:
        errors.append(f"Unterminated CSS string literal {in_str}")
    if depth != 0:
        errors.append(f"Unbalanced braces: final brace depth is {depth}")
    return errors


def parse_moz_document_sections(css_text: str) -> list[MozSection]:
    """Parse all top-level @-moz-document sections in order without misparsing braces in regexps/comments."""
    syntax_errors = check_css_syntax(css_text)
    if syntax_errors:
        raise ValueError("; ".join(syntax_errors))

    sections: list[MozSection] = []
    pos = 0
    n = len(css_text)

    def skip_trivia(idx: int) -> int:
        while idx < n:
            if css_text[idx].isspace():
                idx += 1
            elif css_text[idx : idx + 2] == "/*":
                end = css_text.find("*/", idx + 2)
                if end == -1:
                    raise ValueError("Unterminated block comment")
                idx = end + 2
            else:
                break
        return idx

    while True:
        pos = skip_trivia(pos)
        if pos >= n:
            break
        if not css_text.startswith("@-moz-document", pos):
            snippet = css_text[pos : pos + 60].strip()
            raise ValueError(f"Unexpected top-level CSS outside @-moz-document near: {snippet!r}")

        i = pos
        in_str: str | None = None
        in_cmt = False
        body_start = -1
        while i < n:
            ch = css_text[i]
            nxt = css_text[i + 1] if i + 1 < n else ""
            if in_cmt:
                if ch == "*" and nxt == "/":
                    in_cmt = False
                    i += 2
                    continue
            elif in_str:
                if ch == "\\":
                    i += 2
                    continue
                if ch == in_str:
                    in_str = None
            else:
                if ch == "/" and nxt == "*":
                    in_cmt = True
                    i += 2
                    continue
                if ch in ('"', "'"):
                    in_str = ch
                elif ch == "{":
                    body_start = i + 1
                    break
            i += 1

        if body_start == -1:
            raise ValueError("Missing opening '{' for @-moz-document block")

        clause = css_text[pos : body_start - 1].strip()
        targets = parse_moz_targets(clause)

        depth = 1
        i = body_start
        in_str = None
        in_cmt = False
        while i < n and depth > 0:
            ch = css_text[i]
            nxt = css_text[i + 1] if i + 1 < n else ""
            if in_cmt:
                if ch == "*" and nxt == "/":
                    in_cmt = False
                    i += 2
                    continue
            elif in_str:
                if ch == "\\":
                    i += 2
                    continue
                if ch == in_str:
                    in_str = None
            else:
                if ch == "/" and nxt == "*":
                    in_cmt = True
                    i += 2
                    continue
                if ch in ('"', "'"):
                    in_str = ch
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        raw_body = css_text[body_start:i]
                        # Normalize 2-space indent inside UserCSS block to Stylus section format.
                        dedented_lines = [line[2:] if line.startswith("  ") else line for line in raw_body.splitlines()]
                        body = "\n".join(dedented_lines).strip("\n")
                        if not body.strip():
                            raise ValueError(f"Empty @-moz-document block body for clause: {clause!r}")
                        sections.append(MozSection(clause=clause, body=body, targets=targets))
                        pos = i + 1
                        break
            i += 1

    if not sections:
        raise ValueError("No @-moz-document sections found")
    return sections
