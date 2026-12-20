/* audit-spec
surface: Gemini model picker corners
style: gemini
url: https://gemini.google.com/app
viewports: 1440x900
*/
async function setup() {
  await page.locator('input-area-v2 [data-test-id="bard-mode-menu-button"]').first().click();
  await page.locator('gem-menu[data-test-id="gem-mode-menu"]').first().waitFor({ state: "visible" });
}

function checks(P) {
  const menu = 'gem-menu[data-test-id="gem-mode-menu"]';
  P.present("model choices shown", menu + " gem-menu-item", 2);
  const panel = P.all(menu)[0];
  const rim = parseFloat(getComputedStyle(panel).borderTopLeftRadius);
  const clip = parseFloat(getComputedStyle(panel.parentElement).borderTopLeftRadius);
  P.check("scroll container follows the menu rim", rim === 14 && clip === rim, { rim, clip });
}
