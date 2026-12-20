/* audit-spec
surface: Gemini Agent page (replies, composer, activity panel)
style: gemini
url: https://gemini.google.com/agent
viewports: 1440x900
*/
async function setup() {
  await page.locator('[data-testid="vega-response-bubble"]').first().waitFor({ state: "visible", timeout: 30000 });
  await page.evaluate(() => {
    if (!document.querySelector('[data-testid="vega-activity-panel"]')) document.querySelector('[data-testid="vega-thinking-header"]').click();
  });
  await page.locator('[data-testid="vega-activity-panel"] button').first().waitFor({ state: "visible", timeout: 30000 });
  await wait(800);
}

function checks(P) {
  const max = (sel, pseudo) => Math.max(...[...document.querySelectorAll(sel)].map((e) => Math.max(...getComputedStyle(e, pseudo).backgroundColor.match(/[\d.]+/g).slice(0, 3).map(Number))));
  const dark = (name, sel, limit) => P.check(name, document.querySelector(sel) && max(sel) <= limit, { brightest: document.querySelector(sel) ? max(sel) : null, limit });
  P.present("replies shown", '[data-testid="vega-response-bubble"]', 1);
  dark("replies near-black", '[data-testid="vega-response-bubble"]', 12);
  dark("your messages neutral dark, not blue", '[data-testid="user-prompt-bubble"]', 28);
  // Gemini only draws this fade while the thread is scrolled under it.
  const fade = '[data-testid="chat-top-edge-fade"]';
  P.check("top fade pure black when drawn", !document.querySelector(fade) || max(fade) === 0, { drawn: !!document.querySelector(fade) });
  dark("composer near-black", '[data-testid="vega-composer"] form > div', 10);
  const row = '[data-testid="vega-bubble-action-row"]';
  P.origin('[data-testid="vega-composer"]');
  P.equals("messages and composer share left edge", row, "x", 0);
  P.equals("messages and composer share right edge", row, "r", 0);
  P.origin('[data-testid="vega-activity-panel"]');
  P.textColumn("activity headings start at x28", '[data-testid="vega-activity-panel"] h3', 28);
  P.equals("activity row icons at x28", '[data-testid="vega-activity-panel"] li button > span:first-child', "x", 28);
}
