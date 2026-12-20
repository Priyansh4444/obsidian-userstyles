/* audit-spec
surface: Instagram Messages search
style: instagram
url: https://www.instagram.com/direct/inbox/
viewports: 1440x900 1024x768
*/
async function setup() {
  await page.locator('label > input[placeholder="Search" i]').first().waitFor({ state: "visible" });
}

function checks(P) {
  const box = 'label:has(> input[placeholder="Search" i])';
  P.origin(box);
  P.equals("search label fits the inbox header", box, "h", 40);
  P.centered("icon and search input share a center", [box + " > div", box + " > input"], box, "y");
  P.inside("input fits inside the label", box + " > input", box, 0);
}
