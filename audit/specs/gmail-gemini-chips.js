/* audit-spec
surface: Gmail Gemini side panel suggestion chips
style: gmail
url: https://mail.google.com/mail/u/0/#inbox
viewports: 1440x900
*/
async function setup() {
  await wait(3000);
  // Use an already-read message and open its subject, avoiding row actions.
  const row = page.locator("tr.zA.yO:not(:has(.boq)) .y6").filter({ visible: true }).first();
  await row.click();
  await wait(3500);
  const open = await page.evaluate(() => { const p = document.querySelector(".MxSLJe"); return !!p && p.getBoundingClientRect().width > 0; });
  if (!open) { await page.locator('[aria-label="Ask Gemini"]').filter({ visible: true }).first().click(); await wait(7000); }
  const back = page.locator('.MxSLJe [aria-label="Back"]').filter({ visible: true });
  if (await back.count()) { await back.first().click(); await wait(2000); }
  await page.mouse.move(100, 500);
}

function checks(P) {
  const chip = '.MxSLJe ul.aqdrmf-Kf[role="listbox"]:not(.GvMjsb) > li.aqdrmf-Kf-J8';
  P.origin(".MxSLJe");
  P.present("chips shown", chip, 2);
  P.equals("chips 16px from panel left", chip, "x", 16);
  P.equals("chips 16px from panel right", chip, "r", 16);
  P.equals("chips 40px tall", chip, "h", 40);
  P.gaps("chips 8px apart", chip, 8);
  P.align("chip icons share a column", chip + " .aqdrmf-Kf-KkROqb", "x");
  P.align("chip labels share a column", chip + " .aqdrmf-Kf-Gtdoyb", "x");
  P.inside("icon 12px inside chip", chip + " .aqdrmf-Kf-KkROqb", "li", 12, "l");
  P.centered("icon vertically centred", chip + " .aqdrmf-Kf-KkROqb", "li", "y");
}
