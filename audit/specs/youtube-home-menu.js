/* audit-spec
surface: YouTube Home ⋮ menu (Add to queue)
style: youtube
url: https://www.youtube.com/
viewports: 1440x900 720x900
*/
async function setup() {
  await page.locator('yt-lockup-view-model button[aria-label="More actions"]').filter({ visible: true }).first().click();
  const item = page.locator('tp-yt-iron-dropdown yt-list-item-view-model').filter({ hasText: "Add to queue" }).first();
  await item.hover();
  await wait(350);
}

function checks(P) {
  const panel = "tp-yt-iron-dropdown yt-sheet-view-model";
  const rows = panel + ' yt-list-view-model[role="menu"] > yt-list-item-view-model';
  P.origin(panel);
  P.present("menu open", rows, 4);
  P.equals("row heights", rows, "h", 36);
  P.equals("icon column", rows + " .ytListItemViewModelLeading", "x", 16);
  P.equals("label column", rows + " .ytListItemViewModelTitle", "x", 52);
  P.equals("first row inset", rows + ":first-child", "y", 4);
  P.equals("last row inset", rows + ":last-child", "b", 4);
  const layout = getComputedStyle(P.all(panel + " yt-contextual-sheet-layout")[0]);
  P.check("inner panel transparent", layout.backgroundColor === "rgba(0, 0, 0, 0)" && layout.backdropFilter === "none", {});
  const row = P.all(rows + ":hover")[0];
  const inner = row?.querySelector(".ytListItemViewModelLayoutWrapper");
  P.check("one highlight on Add to queue", inner && row.innerText.includes("Add to queue") &&
    getComputedStyle(row).boxShadow !== "none" && getComputedStyle(inner).backgroundColor === "rgba(0, 0, 0, 0)", {});
}
