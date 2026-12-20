// Geometry probe for the Obsidian UI audit. Inlined into the page (or an iframe) by audit/run.py.
// Records numbers only, never page text, so results are safe to commit.
const P = (() => {
  const out = [];
  let o = { x: 0, y: 0, right: 0, bottom: 0 };
  const r2 = (n) => Math.round(n * 100) / 100;
  const shown = (e) => {
    const r = e.getBoundingClientRect();
    const cs = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && cs.visibility !== "hidden" && cs.display !== "none";
  };
  const all = (sels) => [].concat(sels).flatMap((s) => [...document.querySelectorAll(s)]).filter(shown);
  const rel = (e) => {
    const r = e.getBoundingClientRect();
    return {
      x: r2(r.x - o.x), y: r2(r.y - o.y), r: r2(o.right - r.right), b: r2(o.bottom - r.bottom),
      w: r2(r.width), h: r2(r.height), cx: r2(r.x + r.width / 2 - o.x), cy: r2(r.y + r.height / 2 - o.y),
    };
  };
  const lum = (c) => {
    const m = (c.match(/[\d.]+/g) || [0, 0, 0]).map(Number);
    return 0.2126 * m[0] + 0.7152 * m[1] + 0.0722 * m[2];
  };
  const alpha = (c) => {
    const m = c.match(/[\d.]+/g) || [];
    return c.startsWith("rgba") ? Number(m[3]) : c === "transparent" ? 0 : 1;
  };
  const check = (name, pass, detail) => out.push({ name, pass: !!pass, detail });
  const api = {
    /** Measure everything relative to this element's box. */
    origin(sel) {
      const e = all(sel)[0];
      if (!e) throw new Error("origin missing: " + sel);
      const r = e.getBoundingClientRect();
      o = { x: r.x, y: r.y, right: r.right, bottom: r.bottom };
      return api;
    },
    rel,
    all,
    check,
    /** Every match shares one value of `metric` (x, r, cx, cy, y, w, h). */
    align(name, sels, metric = "x", tol = 0.6) {
      const vals = all(sels).map((e) => rel(e)[metric]);
      if (vals.length < 2) return check(name, false, { metric, missing: true, n: vals.length });
      check(name, Math.max(...vals) - Math.min(...vals) <= tol, { metric, values: [...new Set(vals)] });
    },
    /** Every match has `metric` equal to `value`. */
    equals(name, sels, metric, value, tol = 0.6) {
      const vals = all(sels).map((e) => rel(e)[metric]);
      if (!vals.length) return check(name, false, { metric, missing: true });
      check(name, vals.every((v) => Math.abs(v - value) <= tol), { metric, want: value, values: [...new Set(vals)] });
    },
    /** `metric` of every match is a multiple of `step` (default 4px grid). */
    grid(name, sels, metric, step = 4, tol = 0.6) {
      const vals = all(sels).map((e) => rel(e)[metric]);
      if (!vals.length) return check(name, false, { metric, missing: true });
      const off = (v) => Math.min(((v % step) + step) % step, step - (((v % step) + step) % step));
      check(name, vals.every((v) => off(v) <= tol), { metric, step, values: [...new Set(vals)] });
    },
    /** Each child is centred inside child.closest(parentSel). */
    centered(name, childSel, parentSel, axis = "xy", tol = 0.6) {
      const bad = [];
      const kids = all(childSel);
      for (const c of kids) {
        const p = c.parentElement && c.parentElement.closest(parentSel);
        if (!p) { bad.push({ noParent: true }); continue; }
        const a = c.getBoundingClientRect(), b = p.getBoundingClientRect();
        const dx = r2(a.x + a.width / 2 - (b.x + b.width / 2)), dy = r2(a.y + a.height / 2 - (b.y + b.height / 2));
        if ((axis.includes("x") && Math.abs(dx) > tol) || (axis.includes("y") && Math.abs(dy) > tol)) bad.push({ dx, dy });
      }
      check(name, kids.length > 0 && !bad.length, { n: kids.length, off: bad.slice(0, 4) });
    },
    /** Each child sits inside child.closest(parentSel) with at least `inset` px on the given sides (l, t, r, b). */
    inside(name, childSel, parentSel, inset = 0, sides = "ltrb", tol = 0.6) {
      const bad = [];
      const kids = all(childSel);
      for (const c of kids) {
        const p = c.parentElement && c.parentElement.closest(parentSel);
        if (!p) continue;
        const a = c.getBoundingClientRect(), b = p.getBoundingClientRect();
        const d = [a.x - b.x, a.y - b.y, b.right - a.right, b.bottom - a.bottom].map(r2);
        if (d.some((v, i) => sides.includes("ltrb"[i]) && v < inset - tol)) bad.push(d);
      }
      check(name, kids.length > 0 && !bad.length, { n: kids.length, inset, off: bad.slice(0, 4) });
    },
    /** Consecutive matches (in document order) are separated by exactly `want` px along `axis`. */
    gaps(name, sels, want, axis = "y", tol = 0.6) {
      const rs = all(sels).map((e) => e.getBoundingClientRect());
      const g = rs.slice(1).map((r, i) => r2(axis === "y" ? r.y - rs[i].bottom : r.x - rs[i].right));
      check(name, g.length > 0 && g.every((v) => Math.abs(v - want) <= tol), { want, values: [...new Set(g)] });
    },
    /** The first line of text in every matched row starts at the same x (or at `want` when given). */
    textColumn(name, rowSels, want = null, tol = 0.6) {
      const xs = all(rowSels).map((row) => {
        const w = document.createTreeWalker(row, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (n.textContent.trim() ? 1 : 3) });
        const n = w.nextNode();
        if (!n) return null;
        const range = document.createRange();
        range.selectNodeContents(n);
        return r2(range.getBoundingClientRect().x - o.x);
      }).filter((v) => v !== null);
      // A single heading can meet an explicit target. Comparing rows requires two.
      const ok = xs.length >= (want === null ? 2 : 1) && Math.max(...xs) - Math.min(...xs) <= tol &&
        (want === null || xs.every(x => Math.abs(x - want) <= tol));
      check(name, ok, { want, values: [...new Set(xs)] });
    },
    /** Text box is one line tall (height <= maxH). */
    singleLine(name, sels, maxH) {
      const hs = all(sels).map((e) => rel(e).h);
      check(name, hs.length > 0 && hs.every((h) => h <= maxH), { maxH, values: hs });
    },
    /** Foreground (color / svg fill) differs from the nearest painted background by >= minDelta luminance. */
    legible(name, sels, minDelta = 90) {
      const vals = all(sels).map((e) => {
        const cs = getComputedStyle(e);
        const fg = e instanceof SVGElement && cs.fill && cs.fill !== "none" && !cs.fill.startsWith("url") ? cs.fill : cs.color;
        let p = e, bg = "rgb(0, 0, 0)";
        while (p && p.nodeType === 1) {
          const c = getComputedStyle(p).backgroundColor;
          if (alpha(c) > 0.5) { bg = c; break; }
          p = p.parentElement;
        }
        return r2(Math.abs(lum(fg) - lum(bg)));
      });
      check(name, vals.length > 0 && vals.every((v) => v >= minDelta), { minDelta, values: [...new Set(vals)] });
    },
    /** Every visible colour in computed `prop` (e.g. backgroundColor, backgroundImage) is a neutral grey:
     *  r, g, b within `maxSpread` of each other. Fully transparent stops are ignored. `hidden` includes
     *  elements that are in the DOM but not shown (transient states such as loading glows). */
    neutral(name, sels, prop = "backgroundColor", maxSpread = 10, hidden = false) {
      const els = hidden ? [].concat(sels).flatMap((s) => [...document.querySelectorAll(s)]) : all(sels);
      const spreads = els.flatMap((e) => (getComputedStyle(e)[prop].match(/rgba?\([^)]*\)/g) || [])
        .map((c) => c.match(/[\d.]+/g).map(Number))
        .filter((m) => m.length < 4 || m[3] > 0)
        .map((m) => Math.max(m[0], m[1], m[2]) - Math.min(m[0], m[1], m[2])));
      check(name, els.length > 0 && spreads.every((s) => s <= maxSpread), { n: els.length, maxSpread, worst: spreads.length ? Math.max(...spreads) : 0 });
    },
    /** At least `min` visible matches exist (guards against a spec silently measuring nothing). */
    present(name, sels, min = 1) {
      const n = all(sels).length;
      check(name, n >= min, { n, min });
    },
    results: () => out,
  };
  return api;
})();
