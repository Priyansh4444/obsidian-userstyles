/* audit-spec
surface: Google AI Mode page (header, collapsed rail, loading glow)
style: google
url: https://www.google.com/search?udm=50&q=what+is+an+oled+display
viewports: 1440x900 990x700
*/
async function setup() {
  await wait(6000);
  const close = page.locator('button[aria-label="Close sidebar"]');
  if (await close.isVisible().catch(() => false)) { await close.click(); await wait(900); }
  await page.evaluate(() => window.scrollTo(0, 0));
  await wait(600);
}

function checks(P) {
  const open = 'button[aria-label="Open sidebar"], button[aria-label="Close sidebar"]';
  const newThread = 'button[aria-label="New thread"]';
  const tabs = ".DZ13He a.XVMlrc, .DZ13He a.C6AK7c";
  P.origin("body");
  const hdr = P.all(".DZ13He")[0];
  P.check("header is #000", hdr && getComputedStyle(hdr).backgroundColor === "rgb(0, 0, 0)", {});
  P.neutral("no tinted surface in the header", [".DZ13He", ".DZ13He *"]);
  P.neutral("loading glow is neutral (no blue/red/yellow/green sweep)", [".woYZkf .wrqyud", ".Cdaq3d .wrqyud", ".HECelc"], "backgroundImage", 10, true);
  P.align("rail icons share one column", [open, newThread], "cx");
  P.align("rail button and tabs share one centre line", [open, tabs], "cy");
  P.equals("tabs 48px tall", tabs, "h", 48);
}
