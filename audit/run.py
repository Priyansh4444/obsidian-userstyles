#!/usr/bin/env python3
"""Run UI alignment audits against the live sites in your own browser (via the `browse` CLI).

    python3 audit/run.py                      # every spec
    python3 audit/run.py youtube-search       # one or more specs by name
    python3 audit/run.py --status             # only rebuild audit/STATUS.md
    python3 audit/run.py --tab 123 spec       # reuse an open tab (navigated to the spec URL) instead of new tabs

For each spec and each viewport it opens a fresh tab, injects this repo's CSS for that site (Stylus copies
are disabled on the page so the repo version is what gets measured), runs the spec's setup, then runs the
spec's checks with audit/probe.js. Results hold numbers only (no page text) and are written to
audit/results/<spec>.json; audit/STATUS.md is regenerated. Exit status is 1 if any check fails.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUDIT = ROOT / "audit"
SPECS = AUDIT / "specs"
RESULTS = AUDIT / "results"
sys.path.insert(0, str(ROOT / "scripts"))
from style_parser import parse_moz_document_sections  # noqa: E402

HEADER_RE = re.compile(r"/\*\s*audit-spec\s*(.*?)\*/", re.S)


def parse_spec(path: Path) -> dict:
    src = path.read_text()
    m = HEADER_RE.search(src)
    if not m:
        raise SystemExit(f"{path.name}: missing /* audit-spec ... */ header")
    meta = {}
    for line in m.group(1).strip().splitlines():
        key, _, value = line.strip().partition(":")
        meta[key.strip()] = value.strip()
    for key in ("style", "url", "viewports", "surface"):
        if key not in meta:
            raise SystemExit(f"{path.name}: header needs '{key}:'")
    body = src[m.end():]
    if "async function setup" not in body or "function checks(P)" not in body:
        raise SystemExit(f"{path.name}: needs `async function setup()` and `function checks(P)`")
    meta["name"] = path.stem
    meta["body"] = body
    meta["viewports"] = meta["viewports"].split()
    return meta


def style_path(style: str) -> Path:
    return ROOT / "styles" / f"{style}-oled.user.css"


def style_version(style: str) -> str:
    m = re.search(r"@version\s+(\S+)", style_path(style).read_text())
    return m.group(1) if m else "?"


def matches(targets: dict, url: str) -> bool:
    for kind, values in targets.items():
        for v in values:
            if kind == "domains" and re.match(r"https?://([^/]*\.)?" + re.escape(v) + r"(/|$)", url):
                return True
            if kind == "urlPrefixes" and url.startswith(v):
                return True
            if kind == "urls" and url == v:
                return True
            if kind == "regexps" and re.fullmatch(v, url):
                return True
    return False


def css_for(style: str, url: str) -> str:
    secs = parse_moz_document_sections(style_path(style).read_text())
    return "\n".join(s.body for s in secs if matches(s.targets, url))


def build_script(spec: dict, navigate: bool = False, viewport: dict | None = None) -> str:
    probe = (AUDIT / "probe.js").read_text()
    page_css = css_for(spec["style"], spec["url"])
    frame = spec.get("frame")
    frame_css = css_for(spec["style"], spec["frame_url"]) if frame else ""
    if frame and not frame_css:
        raise SystemExit(f"{spec['name']}: frame_url matches no section of {spec['style']}")
    inject = """(css) => {
      document.querySelectorAll('style.stylus').forEach(e => { if (e.sheet) e.sheet.disabled = true; e.media = 'not all'; });
      let s = document.getElementById('obsidian-audit');
      if (!s) { s = document.createElement('style'); s.id = 'obsidian-audit'; (document.head || document.documentElement).append(s); }
      s.textContent = css;
    }"""
    setup_src, _, checks_rest = spec["body"].partition("function checks(P)")
    measure = "() => { %s\nfunction checks(P)%s\n checks(P); return P.results(); }" % (probe, checks_rest)
    target = (
        "page.frameLocator(%s).locator('body')" % json.dumps(frame) if frame else "page.locator('html')"
    )
    return """
const wait = (ms) => page.waitForTimeout(ms);
const PAGE_CSS = %s, FRAME_CSS = %s;
const injectPage = () => page.evaluate(%s, PAGE_CSS);
const injectFrame = async () => { for (let i = 0; i < 25; i++) { try { await page.frameLocator(%s).locator('body').evaluate((_el, css) => (%s)(css), FRAME_CSS); return; } catch (e) { await wait(1000); } } throw new Error('frame never became reachable'); };
%s
%s
// Popup dismissal can reset emulation. Browser zoom also scales the requested size.
const VIEWPORT = %s;
const readSize = () => page.evaluate(() => ({ width: innerWidth, height: innerHeight, dpr: devicePixelRatio }));
// At a fractional zoom some sizes only exist one pixel off (zoom 0.8 on a 1.33x display: 1281, never 1280).
const matchesSize = s => Math.abs(s.width - VIEWPORT.width) <= 1 && Math.abs(s.height - VIEWPORT.height) <= 1;
const wrongSize = s => [{ name: "CSS viewport", pass: false, detail: s }];
async function ensureViewport() {
  if (!VIEWPORT) return;
  for (let i = 0; ; i++) {
    try {
      // Calibrate browser zoom at a known scale, then restore native pixel density.
      // Forcing 2x during measurement shrinks cross-origin frames on a 1.33x display.
      await browse.emulate({ viewport: VIEWPORT });
      await wait(200);
      const size = await readSize();
      const zoom = size.dpr / VIEWPORT.deviceScaleFactor;
      await browse.emulate({ viewport: {
        ...VIEWPORT, deviceScaleFactor: 0,
        width: Math.round(VIEWPORT.width * zoom), height: Math.round(VIEWPORT.height * zoom)
      } });
      await wait(200);
      const actual = await readSize();
      if (matchesSize(actual)) return;
      if (i >= 2) return wrongSize(actual);
    } catch (e) {
      if (i >= 20) throw e;
      await page.keyboard.press("Escape").catch(() => {});
      await wait(500);
    }
  }
}
const initialError = await ensureViewport();
if (initialError) return initialError;
await injectPage();
await setup();
if (FRAME_CSS) await injectFrame();
await wait(600);
// A tab in the background can hold a menu on the first frame of its entrance. Measure it once it has arrived.
await page.evaluate(() => document.getAnimations().forEach(a => /^obsidian-(pop|fade)$/.test(a.animationName) && a.finish()));
// Opening a panel can detach emulation. Restore the size without replaying clicks.
if (VIEWPORT && !matchesSize(await readSize())) {
  const finalError = await ensureViewport();
  if (finalError) return finalError;
}
return await %s.evaluate(%s);
""" % (
        json.dumps(page_css), json.dumps(frame_css), inject, json.dumps(frame or ""), inject,
        setup_src, "await page.goto(%s); await wait(5000);" % json.dumps(spec["url"]) if navigate else "", json.dumps(viewport), target, measure,
    )


def browse(*args: str, timeout: int = 120) -> str:
    r = subprocess.run(["timeout", str(timeout), "browse", *args], capture_output=True, text=True)
    return r.stdout + r.stderr


def set_viewport(tab: str, w: int, h: int) -> None:
    """Another extension's popup can cover a fresh page, and the browser refuses to resize the tab until it is gone.
    Measuring at the wrong width would be meaningless, so dismiss it and retry until the size is accepted."""
    want = json.dumps({"viewport": {"width": w, "height": h, "deviceScaleFactor": 2, "mobile": False}})
    for _ in range(20):
        if '"applied"' in browse("emulate", "--tab", tab, "--json", want):
            return
        browse("press", "--tab", tab, "--json", json.dumps({"key": "Escape"}))
        time.sleep(0.5)
    raise SystemExit(f"tab {tab}: the browser never accepted a {w}x{h} viewport")


INTERRUPTED = "nother extension's"


def interrupted(checks: list[dict]) -> bool:
    """A password manager or passkey popup took the tab over, so nothing was measured."""
    return any(c["name"] == "run" and INTERRUPTED in str(c.get("detail")) for c in checks)


def run_spec(spec: dict, reuse_tab: str | None = None) -> dict:
    out = measure_spec(spec, reuse_tab)
    for _ in range(6):
        again = [vp for vp, checks in out["viewports"].items() if interrupted(checks)]
        if not again:
            break
        out["viewports"].update(measure_spec({**spec, "viewports": again}, reuse_tab)["viewports"])
    out["pass"] = all(c["pass"] for cs in out["viewports"].values() for c in cs) and bool(out["viewports"])
    return out


def measure_spec(spec: dict, reuse_tab: str | None = None) -> dict:
    script = AUDIT / ".run.js"
    out = {
        "spec": spec["name"], "surface": spec["surface"], "style": spec["style"],
        "version": style_version(spec["style"]), "ran": dt.date.today().isoformat(), "viewports": {},
    }
    for vp in spec["viewports"]:
        w, h = vp.split("x")
        size = {"width": int(w), "height": int(h), "deviceScaleFactor": 2, "mobile": False}
        script.write_text(build_script(spec, navigate=bool(reuse_tab), viewport=size))
        m = None
        for _ in range(0 if reuse_tab else 4):
            opened = browse("tabs", "--json", json.dumps({"action": "new", "url": spec["url"], "keepVisible": True}))
            m = re.search(r'"tab":\s*(\d+)', opened)
            if m:
                break
        if not m and not reuse_tab:
            out["viewports"][vp] = [{"name": "open tab", "pass": False, "detail": {"error": opened[-200:]}}]
            continue
        tab = reuse_tab or m.group(1)
        try:
            # Let page-load popups settle before emulating. Otherwise dismissal can
            # detach the tab mid-script, resetting its size and pausing animations.
            if not reuse_tab:
                time.sleep(5)
            set_viewport(tab, int(w), int(h))
            raw = browse("execute", "--tab", tab, "--file", str(script), "--json", '{"timeoutMs": 170000}', timeout=180)
            # The result array is the first JSON value; browse may append notes such as "Page: moved … [truncated]".
            try:
                checks, _ = json.JSONDecoder().raw_decode(raw[raw.index("[{"):])
            except (ValueError, json.JSONDecodeError):
                checks = [{"name": "run", "pass": False, "detail": {"error": " ".join(raw.strip().splitlines()[-4:])[:300] if raw.strip() else "no output"}}]
            out["viewports"][vp] = checks
        finally:
            if not reuse_tab:
                browse("tabs", "--json", json.dumps({"action": "close", "tab": tab}))
    script.unlink(missing_ok=True)
    out["pass"] = all(c["pass"] for cs in out["viewports"].values() for c in cs) and bool(out["viewports"])
    return out


def write_status() -> None:
    rows, audited = [], set()
    for f in sorted(RESULTS.glob("*.json")):
        r = json.loads(f.read_text())
        audited.add(r["style"])
        cur = style_version(r["style"])
        n = sum(len(c) for c in r["viewports"].values())
        ok = sum(1 for cs in r["viewports"].values() for c in cs if c["pass"])
        state = "✅ pass" if r["pass"] and r["version"] == cur else ("⚠️ re-run (style changed)" if r["pass"] else "❌ fail")
        rows.append(f"| {r['surface']} | `{r['spec']}` | {r['style']} | {r['version']} | {cur} | {' '.join(r['viewports'])} | {ok}/{n} | {state} | {r['ran']} |")
    styles = sorted(p.name.replace("-oled.user.css", "") for p in (ROOT / "styles").glob("*-oled.user.css"))
    missing = [s for s in styles if s not in audited]
    text = [
        "# UI audit status",
        "",
        "Generated by `python3 audit/run.py`. Each row is a surface measured in a real browser at several widths; checks",
        "are geometry invariants (shared columns, shared centre lines, 4px grid, centring, single-line text, legibility).",
        "CI fails if a recorded audit fails or is older than the style's current `@version`.",
        "",
        "| Surface | Spec | Style | Audited at | Current | Viewports | Checks | Status | Ran |",
        "| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |",
        *rows,
        "",
        "## Not yet covered",
        "",
        *([f"- {s}" for s in missing] or ["- (every style has at least one spec)"]),
        "",
    ]
    (AUDIT / "STATUS.md").write_text("\n".join(text))


def main(argv: list[str]) -> int:
    RESULTS.mkdir(parents=True, exist_ok=True)
    if "--status" in argv:
        write_status()
        return 0
    reuse_tab = argv[argv.index("--tab") + 1] if "--tab" in argv else None
    names = [a for a in argv if not a.startswith("-") and a != reuse_tab]
    specs = [parse_spec(p) for p in sorted(SPECS.glob("*.js")) if not names or p.stem in names]
    failed = 0
    for spec in specs:
        res = run_spec(spec, reuse_tab)
        (RESULTS / f"{spec['name']}.json").write_text(json.dumps(res, indent=1) + "\n")
        print(f"{'PASS' if res['pass'] else 'FAIL'}  {spec['name']}  ({spec['style']} {res['version']})")
        for vp, checks in res["viewports"].items():
            for c in checks:
                if not c["pass"]:
                    print(f"   {vp}  ✗ {c['name']}  {json.dumps(c.get('detail'))}")
        failed += not res["pass"]
    write_status()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
