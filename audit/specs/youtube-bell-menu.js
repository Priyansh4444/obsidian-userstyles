/* audit-spec
surface: YouTube notification bell menu (Subscriptions)
style: youtube
url: https://www.youtube.com/feed/subscriptions
viewports: 1440x900
*/
async function setup() {
  const manage = page.locator('a[href="/feed/channels"]').filter({ visible: true }).first();
  await manage.waitFor({ state: "visible", timeout: 30000 });
  await manage.click();
  const bell = page.locator('button[aria-label^="Current setting is"]').first();
  await bell.waitFor({ state: "visible", timeout: 30000 });
  await bell.click({ force: true });
  await wait(1200);
}

function checks(P) {
  const panel = "tp-yt-iron-dropdown ytd-menu-popup-renderer";
  const rows = panel + " ytd-menu-service-item-renderer";
  P.origin(panel);
  P.present("menu open", rows, 3);
  P.equals("rows inset 4px from the panel (8px highlights nest in 12px corners)", rows, "x", 4);
  P.equals("rows end 4px from the panel", rows, "r", 4);
  P.gaps("rows are contiguous", rows, 0);
  P.equals("rows 36px tall", rows, "h", 36);
  P.equals("icons share x16", rows + " yt-icon", "x", 16);
  P.textColumn("labels share x52", rows, 52);
  P.grid("panel height on the 4px grid", panel, "h");
}
