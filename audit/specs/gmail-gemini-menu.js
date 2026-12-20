/* audit-spec
surface: Gmail Gemini side panel ☰ menu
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
  if (!(await back.count())) { await page.locator('.MxSLJe [aria-label="More options"]').filter({ visible: true }).first().click(); await wait(2500); }
  await page.mouse.move(100, 500);
}

function checks(P) {
  const row = ".MxSLJe .zH5Xdc li.aqdrmf-Kf-J8";
  P.origin(".MxSLJe");
  P.present("menu rows shown", row, 4);
  // One content column: section headers, dividers and row icons all start 24px in.
  P.equals("section headers x24", ".MxSLJe .zH5Xdc h3.nAlft", "x", 24);
  P.equals("dividers x24", ".MxSLJe .zH5Xdc hr.S8AfMc", "x", 24);
  P.equals("dividers end 24px from right", ".MxSLJe .zH5Xdc hr.S8AfMc", "r", 24);
  P.equals("row icon slots x24", row + " .aqdrmf-Kf-KkROqb", "x", 24);
  P.align("row labels share a column", row + " .aqdrmf-Kf-Gtdoyb", "x");
  P.equals("hover pills 8px from panel edges (left)", row, "x", 8);
  P.equals("hover pills 8px from panel edges (right)", row, "r", 8);
  P.equals("rows 40px tall", row, "h", 40);
  P.centered("row icons vertically centred", row + " .aqdrmf-Kf-KkROqb", "li", "y");
}
