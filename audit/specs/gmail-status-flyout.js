/* audit-spec
surface: Gmail Chat status menu (Workspace account)
style: gmail
url: https://mail.google.com/mail/u/1/#inbox
frame: iframe#talk_flyout
frame_url: https://chat.google.com/u/1/frame?shell=1
viewports: 1440x900
*/
async function setup() {
  await wait(4000);
  await page.mouse.move(700, 700);
  // On a cold tab Gmail can swallow the first click, so click until the flyout has a size.
  const shown = () => page.evaluate(() => (document.querySelector("iframe#talk_flyout")?.getBoundingClientRect().height || 0) > 100);
  const status = page.locator('[aria-label="Status: Active"]').filter({ visible: true }).first();
  await status.waitFor({ state: "visible", timeout: 30000 });
  for (let i = 0; i < 5 && !(await shown()); i++) { await status.click(); await wait(4000); }
}

function checks(P) {
  const row = "ul.aqdrmf-rymPhb.pa1Qpd > li.aqdrmf-rymPhb-ibnC6b";
  const slot = row + " .aqdrmf-rymPhb-KkROqb:not(:empty)";
  P.origin("ul.aqdrmf-rymPhb.pa1Qpd");
  P.present("menu rows shown", row, 4);
  P.equals("icon slots x16", slot, "x", 16);
  P.centered("icons centred in their slot", slot + " svg, " + slot + " .jZIBsf", ".aqdrmf-rymPhb-KkROqb", "x");
  P.centered("icon slots vertically centred in rows", slot, "li", "y");
  P.equals("labels after an icon at x48", row + " .aqdrmf-rymPhb-KkROqb:not(:empty) + .aqdrmf-rymPhb-Gtdoyb", "x", 48);
  P.grid("row heights on 4px grid", row, "h");
  P.equals("dividers x16", "ul.aqdrmf-rymPhb.pa1Qpd > li.aqdrmf-clz4Ic", "x", 16);
  const ul = document.querySelector("ul.aqdrmf-rymPhb.pa1Qpd");
  P.check("menu fits its frame", ul.getBoundingClientRect().bottom <= innerHeight + 0.6, { bottom: Math.round(ul.getBoundingClientRect().bottom * 100) / 100, frame: innerHeight });
}
