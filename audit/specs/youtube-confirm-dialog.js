/* audit-spec
surface: YouTube confirm dialog (Unsubscribe; only Cancel is ever pressed)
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
  await page.locator("tp-yt-iron-dropdown tp-yt-paper-item").filter({ hasText: "Unsubscribe" }).first().click({ force: true });
  await wait(1500);
}

function checks(P) {
  const dlg = "yt-confirm-dialog-renderer";
  const msg = dlg + " #scroller", btns = dlg + " :is(#cancel-button, #confirm-button) button";
  const confirm = dlg + " #confirm-button button";
  P.origin(dlg);
  P.present("dialog open", msg);
  P.equals("message 24px from the left", msg + " .scrollable", "x", 0);
  P.equals("message 24px from the top", msg, "y", 24);
  P.equals("confirm ends 24px from the right", confirm, "r", 24);
  P.equals("buttons 24px from the bottom", btns, "b", 24);
  P.align("buttons share one centre line", btns, "cy");
  P.gaps("message to buttons 24px", [msg, confirm], 24);
  P.grid("dialog height on the 4px grid", dlg, "h");
  P.neutral("confirm has no colour cast (no blue link)", confirm, "color");
  P.legible("confirm label legible on its pill", confirm, 150);
  P.legible("message legible", msg, 150);
}
