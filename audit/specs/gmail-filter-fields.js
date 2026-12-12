/* audit-spec
surface: Gmail advanced-search form fields
style: gmail
url: https://mail.google.com/mail/u/0/#inbox
viewports: 1440x900
*/
async function setup() {
  // The button has no size until the search field is focused, so click it through the DOM; retry on cold tabs.
  const shown = () => page.evaluate(() => [...document.querySelectorAll("div.SK.ZF-zT")].some((e) => e.getBoundingClientRect().height > 100));
  for (let i = 0; i < 15 && !(await shown()); i++) {
    await page.evaluate(() => document.querySelector('[aria-label="Advanced search options"]')?.click());
    await wait(2000);
  }
}

function checks(P) {
  const form = "div.SK.ZF-zT";
  const row = form + " .w-Nw:not(.bs0):not(.bs2)";
  const text = row + " > .w-Pv > input.nr";
  P.origin(form);
  P.present("text fields shown", text, 5);
  P.equals("text fields 40px tall", text, "h", 40);
  P.equals("dropdowns 40px tall", form + " .T-axO", "h", 40);
  P.equals("size and date fields 40px tall", form + " :is(.aQh, .bs5) input.nr", "h", 40);
  P.gaps("rows 8px apart", row, 8);
  P.align("every field starts on one column", text + ", " + form + " :is(.aQi, .aab, .aQc) > .T-axO", "x");
  P.align("label column", row + " > .ZG label", "x");
  P.centered("text fields centred in their rows", text, row, "y");
}
