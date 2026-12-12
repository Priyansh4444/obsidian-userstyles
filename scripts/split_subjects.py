#!/usr/bin/env python3
"""Rewrite `x :is(.a, .b)` as `x .a, x .b` in styles/*.user.css, or verify it with --check.

Chromium indexes rules by the class, id, attribute or tag of the element they end on. A rule ending on `:is(.a, .b)` has
no such key, so it is tested against every element on the page at every style recalculation. The split form matches the
same elements. :is() weighs as much as its heaviest entry, so lighter entries get `:not(._)` (one class), `:not(#_)` (one
id) or `:not(_)` (one tag) until they weigh the same: nothing carries those names, so they always match. Entries that
can't be evened out stay in an :is() together with the heaviest one.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

STYLES = Path(__file__).resolve().parent.parent / "styles"
LIMIT = 100      # characters per line before a list is put on one line per selector


def split_top(s: str, seps: str) -> list[str]:
    """Split on separator characters outside (), [] and quotes."""
    out, depth, quote, cur = [], 0, "", ""
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            cur += s[i:i + 2]; i += 2; continue
        if quote:
            quote = "" if c == quote else quote
        elif c in "\"'":
            quote = c
        elif c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
        elif depth == 0 and c in seps:
            out.append(cur); cur = ""; i += 1; continue
        cur += c; i += 1
    return out + [cur]


def specificity(sel: str) -> tuple[int, int, int]:
    a = b = c = 0
    s = re.sub(r"\\.", "x", sel.strip())
    while s:
        if m := re.match(r":(is|not|has|where)\(", s):
            depth, j = 1, m.end()
            while depth:
                depth += {"(": 1, ")": -1}.get(s[j], 0); j += 1
            if m[1] != "where":
                x = max(specificity(p) for p in split_top(s[m.end():j - 1], ","))
                a, b, c = a + x[0], b + x[1], c + x[2]
            s = s[j:]
        elif m := re.match(r"::[\w-]+(\([^)]*\))?", s):
            c += 1; s = s[m.end():]
        elif m := re.match(r"#[\w-]+", s):
            a += 1; s = s[m.end():]
        elif m := re.match(r"\.[\w-]+|\[(?:\"[^\"]*\"|'[^']*'|[^\]])*\]|:[\w-]+(\([^)]*\))?", s):
            b += 1; s = s[m.end():]
        elif m := re.match(r"[a-zA-Z][\w-]*", s):
            c += 1; s = s[m.end():]
        else:
            s = s[1:]
    return a, b, c


def split_selector(sel: str) -> list[str]:
    """Split the last compound's leading :is(); other selectors come back unchanged."""
    parts = split_top(sel, " >+~")
    last = parts[-1]
    if not last.startswith(":is(") or len(sel) == len(last):
        return [sel]
    depth, j = 1, 4
    while depth:
        depth += {"(": 1, ")": -1}.get(last[j], 0); j += 1
    args, tail = [a.strip() for a in split_top(last[4:j - 1], ",")], last[j:]
    args = [a for a in args if "::" not in a]           # :is() ignores pseudo-elements: such entries match nothing
    if len(args) < 2 or (tail and re.match(r"[\w-]", tail)):
        return [sel]
    top = max(args, key=specificity)
    head, out, rest = sel[:len(sel) - len(last)], [], []
    for a in args:
        gap = [t - x for t, x in zip(specificity(top), specificity(a))]
        # `x :is(.p .q)` also matches a .p outside x, so entries with combinators can't be split.
        if min(gap) < 0 or len(split_top(a, " >+~")) > 1 or not re.match(r"[a-zA-Z.#\[]", a):
            rest.append(a)
        else:
            out.append(head + a + ":not(#_)" * gap[0] + ":not(._)" * gap[1] + ":not(_)" * gap[2] + tail)
    if not out:
        return [sel]
    if rest and max(map(specificity, rest)) < specificity(top):
        rest.append(top)
    return out + ([f"{head}:is({', '.join(rest)}){tail}" if len(rest) > 1 or len(split_top(rest[0], ' >+~')) > 1 else head + rest[0] + tail] if rest else [])

def apply(css: str) -> str:
    def prelude(m: re.Match) -> str:
        lead, text, brace = m[1], m[2], m[3]
        if text.lstrip().startswith("@") or "/*" in text or ":is(" not in text:
            return m[0]
        old = [re.sub(r"\s+", " ", s.strip()) for s in split_top(text, ",")]
        old = [re.sub(r"\( ", "(", re.sub(r" \)", ")", s)) for s in old]
        new = [n for s in old for n in split_selector(s)]
        if new == old:
            return m[0]
        new = list(dict.fromkeys(new))
        indent = re.match(r"[ \t]*", text)[0]
        one = indent + ", ".join(new)
        return lead + (one if len(one) <= LIMIT else indent + (",\n" + indent).join(new)) + brace

    # A selector starts on its own line after a block, a declaration or a comment, and runs to the next `{`.
    return re.sub(r"((?:[{};]|\*/)[ \t]*\n(?:[ \t]*\n|[ \t]*/\*(?:[^*]|\*(?!/))*\*/[ \t]*\n)*)([^{};]+?)(\s*\{)", prelude, css)


def main() -> int:
    stale = []
    for path in sorted(STYLES.glob("*.user.css")):
        css = path.read_text()
        new = apply(css)
        while (again := apply(new)) != new:
            new = again
        if new != css:
            stale.append(path.name)
            if "--check" not in sys.argv:
                path.write_text(new)
    if "--check" in sys.argv and stale:
        print("FAIL: run scripts/split_subjects.py for", ", ".join(stale), file=sys.stderr)
        return 1
    print("selectors already split" if not stale else f"updated {len(stale)} styles")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
