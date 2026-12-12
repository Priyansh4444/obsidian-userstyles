/* audit-spec
surface: Calendar event editor fields
style: calendar
url: https://calendar.google.com/calendar/u/0/r/eventedit
viewports: 1440x900
*/
async function setup() {
  await page.locator('input[aria-label="Title"]').first().waitFor({ state: "visible", timeout: 30000 });
  await wait(800);
}

function checks(P) {
  const field = ".Fgl6fe-fmcmS-yrriRe";
  const title = field + ':has(input[aria-label="Title"])';
  const line = field + ":has(input):not(" + title + ")";
  P.origin(title);
  P.equals("title 52px tall", title, "h", 52);
  P.equals("title text inset 16px", 'input[aria-label="Title"]', "x", 16);
  P.equals("single-line fields 44px tall", line, "h", 44);
  P.equals("dropdowns match the fields", ".rHGeGc-TkwUic", "h", 44);
  P.equals("location text on the title's column", 'input[aria-label="Add location"]', "x", 16);
  P.singleLine("dates not clipped", 'input[aria-label$=" date"]', 24);
}
