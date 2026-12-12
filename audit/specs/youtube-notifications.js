/* audit-spec
surface: YouTube notifications panel (refracting glass pick)
style: youtube
url: https://www.youtube.com/
viewports: 1440x900
*/
async function setup() {
  // The pick that shows the most of the page: if this one is readable, the others are.
  await page.evaluate(() => document.documentElement.style.setProperty("--obsidian-glass", "2"));
  const bell = page.locator("ytd-notification-topbar-button-renderer button, ytd-notification-topbar-button-shape-renderer button").first();
  await bell.waitFor({ state: "visible", timeout: 30000 });
  await bell.click();
  await page.locator("ytd-notification-renderer").first().waitFor({ state: "visible", timeout: 30000 });
  await wait(800);
}

function checks(P) {
  const panel = "tp-yt-iron-dropdown ytd-multi-page-menu-renderer";
  P.origin(panel);
  P.present("notifications shown", panel + " ytd-notification-renderer", 2);
  P.align("titles share one column", panel + " ytd-notification-renderer .text", "x");
  P.align("section titles share one column", panel + " #section-title h2", "x");
  const alpha = (sel) => Number((getComputedStyle(document.querySelector(sel)).backgroundColor.match(/[\d.]+/g) || [])[3] ?? 1);
  P.check("panel dark enough to read over any thumbnail", alpha(panel) >= 0.8, { alpha: alpha(panel) });
  P.check("header is not a separate slab", alpha(panel + " ytd-simple-menu-header-renderer") === 0, { alpha: alpha(panel + " ytd-simple-menu-header-renderer") });
}
