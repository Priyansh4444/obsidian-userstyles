/* audit-spec
surface: Google Account switcher popover (Gmail)
style: gmail
url: https://mail.google.com/mail/u/0/#inbox
frame: iframe[src="about:blank"] >> visible=true
frame_url: https://ogs.google.com/u/0/widget/account?origin=https%3A%2F%2Fmail.google.com
viewports: 1440x900
*/
async function setup() {
  await wait(2000);
  // On a cold tab Gmail can swallow the first click, so click until the popover has a size.
  const open = () => page.evaluate(() => [...document.querySelectorAll('iframe[src="about:blank"]')].some((e) => e.getBoundingClientRect().height > 200));
  const avatar = page.locator('[aria-label^="Google Account:"]').first();
  await avatar.waitFor({ state: "visible", timeout: 30000 });
  for (let i = 0; i < 5 && !(await open()); i++) { await avatar.click(); await wait(4000); }
  await page.mouse.move(150, 600);
}

function checks(P) {
  const rows = ".Lvwayc .fHnZse a.Agku8b";
  const cards = ".Lvwayc .bwIQH:not(.XCZuF):not(.isCFFd):not(.fHnZse) .PGoMbe";
  P.origin(".Lvwayc");
  P.present("account rows shown", rows, 2);
  P.present("cards shown", cards, 2);
  P.textColumn("account rows and cards share one text column", [rows, cards]);
  P.equals("account rows 56px", rows, "h", 56);
  P.gaps("account rows stacked edge to edge", rows, 0);
  P.grid("account rows on 4px grid", rows, "y");
  P.equals("header block 104px", ".Lvwayc .XCZuF .HEN9Lb", "h", 104);
}
