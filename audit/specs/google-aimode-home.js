/* audit-spec
surface: Google AI Mode start page (centring)
style: google
url: https://www.google.com/search?udm=50
viewports: 1800x1100 1440x900 1280x800 990x700
*/
async function setup() {
  await wait(4000);
  const close = page.locator('button[aria-label="Close sidebar"]');
  if (await close.isVisible().catch(() => false)) { await close.click(); await wait(900); }
  await wait(600);
}

function checks(P) {
  const box = P.all(".esoFne").find(e => e.offsetWidth > 100).getBoundingClientRect();
  const width = document.documentElement.clientWidth;
  P.check("box sits in the middle of the page", Math.abs((box.left + box.right - width) / 2) <= 1, { left: box.left, right: width - box.right });
}
