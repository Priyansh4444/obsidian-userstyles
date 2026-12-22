/* audit-spec
surface: Google AI Mode page (header, collapsed rail, loading glow, centring)
style: google
url: https://www.google.com/search?udm=50&q=what+is+an+oled+display
viewports: 1800x1100 1440x900 1280x800 990x700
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
  // The page's own middle; with source cards on a narrower window the column gives way so the cards fit.
  const mid = sel => { const e = P.all(sel).find(e => e.offsetWidth > 100), r = e && e.getBoundingClientRect(); return r && (r.left + r.right) / 2; };
  const width = document.documentElement.clientWidth, cards = P.all(".WzWwpc .hJYS7c > li").some(e => e.offsetWidth);
  const text = mid(".ilZyRc"), box = mid(".esoFne");
  P.check("answer and box share one centre", Math.abs(text - box) <= 1, { text, box });
  if (!cards || width >= 1540 || width < 1204) P.check("answer sits in the middle of the page", Math.abs(text - width / 2) <= 1, { text, middle: width / 2 });
  const tab = P.all(".DZ13He a, .DZ13He [aria-current]").find(e => /AI Mode/.test(e.textContent) && e.offsetWidth > 20);
  P.check("tabs start on the answer's left edge", Math.abs(tab.getBoundingClientRect().left + 12 - P.all(".ilZyRc")[0].getBoundingClientRect().left) <= 1.5, {});
}
