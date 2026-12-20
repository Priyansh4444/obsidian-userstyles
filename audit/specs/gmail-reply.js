/* audit-spec
surface: Gmail inline reply (Workspace, empty editor)
style: gmail
url: https://mail.google.com/mail/u/1/#inbox
viewports: 1440x900
*/
async function setup() {
  // Only open an already-read conversation without a draft. Never type or send.
  await page.locator("tr.zA.yO:not(:has(.boq)) .y6").filter({ visible: true }).first().click();
  const reply = page.locator(".ams.bkH").filter({ visible: true }).first();
  await reply.waitFor({ state: "visible" });
  if (await page.locator(".ip .Am.Al.editable").count()) throw new Error("Reply editor already open");
  await reply.click();
  await page.locator(".ip .HM .I5 .Am.Al.editable").first().waitFor({ state: "visible" });
  await page.mouse.move(100, 200);
}

function checks(P) {
  const box = ".ip .HM .I5:has(.Am.Al.editable)";
  P.origin(box);
  P.equals("message and Send share the left inset", [box + " .Am.Al.editable", box + " .btA"], "x", 16);
  P.legible("reply text legible", box + " .Am.Al.editable", 180);
  const style = sel => getComputedStyle(P.all(box + sel)[0]);
  const radii = [style("").borderTopLeftRadius, style(" .IG").borderTopLeftRadius,
    style(" .aDg").borderBottomLeftRadius, style(" .aDh").borderBottomLeftRadius].map(parseFloat);
  P.check("recipient row and toolbar follow the outer corners", radii.every(r => r === 14), { radii });
  const rings = ["", " .iN", " .btC .a8X"].map(sel => style(sel).boxShadow !== "none");
  P.check("one rim around the whole reply", rings[0] && !rings[1] && !rings[2], { rings });
  const icons = [style(" .HQ .mL"), style(" .Iy .Sz")].map(s => s.filter !== "none");
  P.check("dark reply sprites lightened", icons.every(Boolean), { icons });
}
