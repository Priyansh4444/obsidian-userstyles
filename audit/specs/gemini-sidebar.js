/* audit-spec
surface: Gemini sidebar rows
style: gemini
url: https://gemini.google.com/app
viewports: 1440x900
*/
async function setup() {
  await page.locator("bard-sidenav gem-nav-list-item").filter({ visible: true }).first().waitFor();
  await wait(1500);
}

function checks(P) {
  const rows = "bard-sidenav:not(.collapsed) gem-nav-list-item > .gem-nav-list-item";
  P.origin("body");
  P.present("expanded sidebar rows", rows, 6);
  P.align("highlights share one left edge", [rows], "x");
  P.align("highlights share one right edge", [rows], "r");
  P.equals("row height", rows, "h", 32);
}
