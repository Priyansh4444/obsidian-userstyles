#!/usr/bin/env node
// Press real controls in a headless Chromium and measure the motion block of every style.
//   node scripts/check_motion.mjs [path/to/chromium]
// Background tabs pause animation, so the live audits (audit/run.py) can't see the curve. This can.
import { spawn } from "node:child_process";
import { globSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { homedir, tmpdir } from "node:os";
import path from "node:path";

const root = path.join(import.meta.dirname, "..");
const chrome = process.argv[2] ?? process.env.CHROMIUM ??
  globSync(homedir() + "/.cache/ms-playwright/chromium_headless_shell-*/*/*headless*shell*").filter((f) => !f.endsWith(".sh")).sort().at(-1);
if (!chrome) throw new Error("pass a Chromium path");

const profile = mkdtempSync(path.join(tmpdir(), "obsidian-motion-"));
const proc = spawn(chrome, ["--headless", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "--window-size=1000,700", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
process.on("exit", () => proc.kill()); // also when a check throws
const port = await new Promise((ok, no) => {
  let log = "";
  proc.stderr.on("data", (d) => { log += d; const m = log.match(/127\.0\.0\.1:(\d+)/); if (m) ok(m[1]); });
  proc.on("exit", () => no(new Error("Chromium did not start\n" + log)));
});
const target = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === "page");
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((ok) => (ws.onopen = ok));
let id = 0;
const waiting = new Map();
ws.onmessage = ({ data }) => { const m = JSON.parse(data); if (m.id) { waiting.get(m.id)(m); waiting.delete(m.id); } };
const send = (method, params = {}) => new Promise((ok, no) => {
  waiting.set(++id, (m) => (m.error ? no(new Error(`${method}: ${m.error.message}`)) : ok(m.result)));
  ws.send(JSON.stringify({ id, method, params }));
});
const run = async (expression) => {
  const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
  return r.result.value;
};
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
const mouse = (type, x, y) => send("Input.dispatchMouseEvent", { type, x, y, button: "left", buttons: type === "mouseReleased" ? 0 : 1, clickCount: 1 });

const page = (css) => `<!doctype html><style>
  body { margin: 40px; background: #000; color: #eee; font: 14px sans-serif }
  button { border: 0; border-radius: 10px }
  #plain { width: 120px; height: 36px } #off { width: 120px; height: 36px }
  #row { width: 400px; height: 48px; margin: 20px 0; background: #111; cursor: pointer } #row:hover { background: #222 }
  #outer { width: 400px; height: 60px; margin: 20px 0; background: #111 } #inner { width: 32px; height: 32px }
</style><style>${css}</style>
<button id=plain>Plain</button> <button id=off disabled>Off</button>
<div id=row role=menuitem>Row</div>
<div id=menu style="width:300px;max-height:120px;overflow:auto;margin:20px 0"><div id=item role=menuitem style="height:60px">A</div><div role=menuitem style="height:60px">B</div></div>
<span id=inline role=button>Inline</span>
<div id=outer role=button><button id=inner>i</button></div>`;

// Instagram's own classes and rules: the heart grows on hover and dips to 95% on press, and the photo is a "button" so
// a double tap can like it. Our press must not add to the first or shrink the second.
const instagram = `<!doctype html><style>body { margin: 40px } .x1epzrsm { transition: transform 0.15s ease-out }
  .x14snt5h:hover { transform: scale(1.05) } .x1jplu5e:active { transform: scale(0.95) }</style>
<div id=like role=button class="x1epzrsm x14snt5h x1jplu5e" style="width:100px;height:100px"><div><span><svg width=24 height=24></svg></span></div></div>
<div id=photo role=button class="xggy1nq x11njtxf x1qjc9v5" style="width:400px;height:300px"></div>`;
const sizes = `(ID) => new Promise((ok) => { const e = document.getElementById(ID), out = [], t0 = performance.now();
  const step = (now) => { out.push([Math.round(now - t0), +(e.getBoundingClientRect().width / e.offsetWidth).toFixed(4)]); now - t0 < 320 ? requestAnimationFrame(step) : ok(out); };
  requestAnimationFrame(step); })`;

const sample = `new Promise((ok) => { const e = document.getElementById(ID), out = [], t0 = performance.now();
  const step = (now) => { const s = getComputedStyle(e).scale; out.push([Math.round(now - t0), s === "none" ? 1 : Number(s)]); now - t0 < 320 ? requestAnimationFrame(step) : ok(out); };
  requestAnimationFrame(step); })`;
const box = (sel) => run(`(() => { const r = document.getElementById("${sel}").getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; })()`);
const scaleOf = (sel) => run(`getComputedStyle(document.getElementById("${sel}")).scale`);
const curve = (sel) => run(sample.replace("ID", JSON.stringify(sel)));

let failed = 0;
for (const file of globSync(path.join(root, "styles/*.user.css")).sort()) {
  const blocks = readFileSync(file, "utf8").match(/  \/\* motion:start[\s\S]*?motion:end \*\/\n/g) ?? [];
  const results = [];
  const check = (name, pass, detail = "") => results.push({ name, pass: !!pass, detail });
  check("has a motion block", blocks.length);
  for (const css of blocks) {
    await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-reduced-motion", value: "no-preference" }] });
    const { frameTree } = await send("Page.getFrameTree");
    await send("Page.setDocumentContent", { frameId: frameTree.frame.id, html: page(css) });
    await run(`window.clicks = 0; document.getElementById("plain").onclick = () => window.clicks++; 1`);
    await wait(50);

    const b = await box("plain");
    const [cx, cy] = [b.x + b.w / 2, b.y + b.h / 2];
    const down = curve("plain");
    await mouse("mousePressed", cx, cy);
    const pressed = await down;
    // Count from the last still frame: the browser may take a moment to deliver the press.
    const start = pressed.filter(([, s]) => s === 1).at(-1)?.[0] ?? 0;
    check("reaches 97% within 120ms", pressed.some(([t, s]) => t - start <= 125 && Math.abs(s - 0.97) < 0.0005), pressed.slice(0, 9).join(" "));
    check("moves through in-between frames", pressed.filter(([, s]) => s > 0.9705 && s < 0.9999).length >= 2);
    const up = curve("plain");
    await mouse("mouseReleased", cx, cy);
    const released = await up;
    check("eases back to full size", released.at(-1)[1] === 1 && released.filter(([, s]) => s > 0.9705 && s < 0.9999).length >= 4, released.slice(0, 14).join(" "));
    check("click registers", (await run("window.clicks")) === 1);

    // The outermost pixel is outside the shrunken box while held.
    await mouse("mousePressed", b.x + 0.6, cy);
    await wait(200);
    await mouse("mouseReleased", b.x + 0.6, cy);
    check("click on the very edge registers", (await run("window.clicks")) === 2);

    const o = await box("inner");
    await mouse("mousePressed", o.x + o.w / 2, o.y + o.h / 2);
    await wait(200);
    check("only the innermost control moves", (await scaleOf("outer")) === "none" && (await scaleOf("inner")) !== "none");
    await mouse("mouseReleased", o.x + o.w / 2, o.y + o.h / 2);

    const r = await box("row");
    await mouse("mouseMoved", r.x + 200, r.y + 20);
    check("row highlight is instant", (await run(`getComputedStyle(document.getElementById("row")).backgroundColor`)) === "rgb(34, 34, 34)");
    await mouse("mousePressed", r.x + 200, r.y + 20);
    await wait(200);
    check("rows dip to 98.5%", (await scaleOf("row")) === "0.985", await scaleOf("row"));
    await mouse("mouseReleased", r.x + 200, r.y + 20);

    const m = await box("item");
    await run(`window.small = 1e9; { const e = document.getElementById("menu"), t0 = performance.now();
      const step = () => { window.small = Math.min(window.small, e.clientHeight, e.clientWidth); if (performance.now() - t0 < 250) requestAnimationFrame(step); }; step(); } 1`);
    await mouse("mousePressed", m.x + 100, m.y + 20);
    await wait(280);
    check("pressing a menu row never makes the menu scroll", (await run("window.small")) === 120, await run("window.small"));
    await mouse("mouseReleased", m.x + 100, m.y + 20);

    const n = await box("inline");
    await run(`window.inlineClicks = 0; document.getElementById("inline").onclick = () => window.inlineClicks++; 1`);
    await mouse("mousePressed", n.x + n.w / 2, n.y + n.h / 2);
    await wait(150);
    await mouse("mouseMoved", n.x + 400, n.y + 60);
    await mouse("mouseReleased", n.x + 400, n.y + 60);
    check("dragging off an inline control cancels it", (await run("window.inlineClicks")) === 0);

    const d = await box("off");
    await mouse("mousePressed", d.x + 20, d.y + 10);
    await wait(150);
    check("disabled controls stay still", (await scaleOf("off")) === "none");
    await mouse("mouseReleased", d.x + 20, d.y + 10);

    await run(`document.getElementById("plain").focus(); 1`);
    await send("Input.dispatchKeyEvent", { type: "keyDown", key: " ", code: "Space", windowsVirtualKeyCode: 32, text: " " });
    await wait(150);
    check("keyboard presses stay still", (await scaleOf("plain")) === "none");
    await send("Input.dispatchKeyEvent", { type: "keyUp", key: " ", code: "Space", windowsVirtualKeyCode: 32 });

    await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-reduced-motion", value: "reduce" }] });
    await mouse("mousePressed", cx, cy);
    await wait(150);
    check("reduced motion stays still", (await scaleOf("plain")) === "none");
    await mouse("mouseReleased", cx, cy);
  }
  if (file.includes("instagram")) {
    await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-reduced-motion", value: "no-preference" }] });
    const { frameTree } = await send("Page.getFrameTree");
    await send("Page.setDocumentContent", { frameId: frameTree.frame.id, html: `${instagram}<style>${blocks.join("")}</style>` });
    for (const [name, want, fits] of [
      ["like", "the heart dips to Instagram's 95%, eased, and no further", (c) => Math.min(...c.map(([, v]) => v)) === 0.95 && c.filter(([, v]) => v > 0.951 && v < 1.049).length >= 3],
      ["photo", "the photo stays still under a double tap", (c) => c.every(([, v]) => v === 1)],
    ]) {
      const b = await box(name);
      await mouse("mouseMoved", b.x + b.w / 2, b.y + b.h / 2);
      await wait(250);
      const down = run(`(${sizes})("${name}")`);
      await mouse("mousePressed", b.x + b.w / 2, b.y + b.h / 2);
      const pressed = await down;
      if (process.env.CURVES) console.log(name, JSON.stringify(pressed));
      check(want, fits(pressed), pressed.slice(0, 14).join(" "));
      await mouse("mouseReleased", b.x + b.w / 2, b.y + b.h / 2);
    }
  }
  const bad = results.filter((c) => !c.pass);
  failed += bad.length;
  console.log(`${bad.length ? "FAIL" : "PASS"}  ${path.basename(file)}  ${results.length - bad.length}/${results.length}`);
  for (const c of bad) console.log(`   ✗ ${c.name}  ${c.detail}`);
}
ws.close();
proc.kill();
await wait(200);
rmSync(profile, { recursive: true, force: true });
process.exit(failed ? 1 : 0);
