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
  await page.locator('[aria-label^="Google Account:"]').first().click();
  await wait(4000);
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
