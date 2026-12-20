/* audit-spec
surface: Instagram floating Messages panel
style: instagram
url: https://www.instagram.com/
viewports: 1440x900
*/
async function setup() {
  // Inspect the shared chat palette from the inbox, without opening a conversation.
  const root = '[data-pagelet^="IGDChatTabsRootContent"]';
  await page.locator(root + ' div[role="button"]:has(svg[aria-label="Messages"])').last().click();
  await page.locator(root + ' svg[aria-label="Expand"]').first().waitFor({ state: "visible" });
}

function checks(P) {
  const panel = '[data-pagelet^="IGDChatTabsRootContent"] .x7r02ix:has(svg[aria-label="Expand"])';
  P.present("floating inbox open", panel);
  P.neutral("header has no blue cast", panel, "backgroundColor", 0);
  const css = getComputedStyle(P.all(panel)[0]);
  const color = token => css.getPropertyValue(token).split(",").map(Number);
  const thread = color("--ig-primary-background");
  const border = color("--ig-separator");
  P.check("chat canvas black", thread.length === 3 && thread.every(n => n === 0), { thread });
  P.check("separator neutral", border.length === 3 && new Set(border).size === 1, { border });
  P.check("window rim visible", css.outlineStyle === "solid", { width: parseFloat(css.outlineWidth) });
}
