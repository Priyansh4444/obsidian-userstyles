/* audit-spec
surface: Gemini upload and tools menu
style: gemini
url: https://gemini.google.com/app
viewports: 1440x900
*/
async function setup() {
  await page.locator('input-area-v2 button[aria-label="Upload and tools"]').first().click();
  await page.locator(".cdk-overlay-pane > gem-menu[menunavcontainer] gem-menu-item").first().waitFor({ state: "visible" });
  // Visibility precedes the end of the menu opening animation.
  await page.locator(".cdk-overlay-pane > gem-menu[menunavcontainer]").first().evaluate(async menu => {
    await Promise.allSettled(menu.getAnimations().map(animation => animation.finished));
  });
}

function checks(P) {
  const menu = ".cdk-overlay-pane > gem-menu[menunavcontainer]";
  const rows = menu + " > gem-menu-item";
  P.origin(menu);
  P.present("upload options shown", rows, 3);
  P.inside("focus rings clear all four edges", rows, menu, 8);
  P.align("labels share a column", rows + " .label", "x");
}
