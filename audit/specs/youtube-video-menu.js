/* audit-spec
surface: YouTube video ⋮ menu (search results)
style: youtube
url: https://www.youtube.com/results?search_query=coral+reef+4k
viewports: 1440x900
*/
async function setup() {
  const more = page.locator('ytd-video-renderer ytd-menu-renderer button').filter({ visible: true }).nth(1);
  await more.waitFor({ state: "visible", timeout: 30000 });
  await more.click({ force: true });
  await wait(1500);
}

function checks(P) {
  const panel = "tp-yt-iron-dropdown ytd-menu-popup-renderer";
  const items = panel + " tp-yt-paper-item";
  P.origin(panel);
  P.present("menu open", items, 4);
  P.equals("rows 36px tall", items, "h", 36);
  P.equals("icons share x16 (Download included)", items + " > yt-icon", "x", 16);
  P.equals("labels share x52 (Download included)", items + " > .text-wrapper", "x", 52);
}
