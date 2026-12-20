/* audit-spec
surface: Google Account switcher popover (Gmail)
style: gmail
url: https://mail.google.com/mail/u/0/#inbox
frame: iframe[src="about:blank"] >> visible=true
frame_url: https://ogs.google.com/u/0/widget/account?origin=https%3A%2F%2Fmail.google.com
viewports: 1440x900 1024x600
*/
async function setup() {
  await wait(2000);
  // On a cold tab Gmail can swallow the first click, so click until the popover has a size.
  const open = () => page.evaluate(() => [...document.querySelectorAll('iframe[src="about:blank"]')].some((e) => e.getBoundingClientRect().height > 200));
  const avatar = page.locator('[aria-label^="Google Account:"]').first();
  await avatar.waitFor({ state: "visible", timeout: 30000 });
  for (let i = 0; i < 5 && !(await open()); i++) { await avatar.click(); await wait(4000); }
  await page.mouse.move(150, 400);
  const frame = page.frameLocator('iframe[src="about:blank"] >> visible=true');
  await injectFrame();
  const toggle = frame.locator(".HEN9Lb .agfK1d[aria-expanded]");
  if (await toggle.getAttribute("aria-expanded") === "false") await toggle.evaluate(button => button.click());
  await frame.locator(".fHnZse a.Agku8b").first().waitFor({ state: "visible" });
  await page.mouse.move(150, 400);
  await wait(600);

  // Google changes both padding and negative margins on hover. A still frame misses this.
  const positions = () => frame.locator("body").evaluate(() =>
    [".Cop04b", "img.r6sAFc", ".MIO7jc", ".DyC1Je"].flatMap(sel => {
      const r = document.querySelector(".HEN9Lb " + sel).getBoundingClientRect();
      return [r.x, r.y];
    }));
  const start = await positions();
  let shift = 0;
  for (const sel of [".Cop04b", "img.r6sAFc"]) {
    await frame.locator(".HEN9Lb " + sel).hover({ force: true });
    await wait(200);
    const now = await positions();
    shift = Math.max(shift, ...now.map((n, i) => Math.abs(n - start[i])));
  }
  await frame.locator("body").evaluate((body, px) => body.dataset.hoverShift = px, shift);
  await page.mouse.move(150, 400);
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
  const shift = Number(document.body.dataset.hoverShift);
  P.check("identity stays put on hover", shift < 0.6, { shift });
  P.grid("header fits the account controls on the grid", ".Lvwayc .XCZuF .HEN9Lb", "h");
  P.inside("expanded rows fit the group", rows, ".isCFFd", 0, "tb");
  P.equals("close button centred on the top bar", ".UFjXSc .Pzuhxc", "cy", 24);
}
