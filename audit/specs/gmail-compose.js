/* audit-spec
surface: Gmail Compose (Workspace, empty message)
style: gmail
url: https://mail.google.com/mail/u/1/#inbox?compose=new
viewports: 1440x900 1024x768
*/
async function setup() {
  // Dismissing another extension's popup with Escape can also close Compose. Open it again.
  const editor = page.locator(".nH.Hd .Am.Al.editable");
  for (let i = 0; i < 3 && !(await editor.count()); i++) {
    await page.evaluate(() => { location.hash = "#inbox"; });
    await wait(800);
    await page.evaluate(() => { location.hash = "#inbox?compose=new"; });
    await wait(3000);
  }
  // Focus the empty editor so Gmail collapses To/Cc into the Recipients label.
  await editor.evaluate(e => e.focus());
  await page.locator(".nH.Hd .hl .oL").waitFor({ state: "visible" });
}

function checks(P) {
  const box = ".nH.Hd", subject = box + " input.aoT", body = box + " .Am.Al.editable";
  const recipients = box + " .hl .oL", hint = box + " .k1rxSb";
  P.origin(box);
  P.equals("fields and Send start 16px in", [recipients, subject, body, box + " .btA"], "x", 16);
  P.legible("message text legible", body, 180);
  if (P.all(hint).length) {
    P.equals("writing hint clears the caret by 4px", hint, "x", 20);
    P.legible("writing hint legible", hint, 130);
  }
  for (const [name, selector, pseudo] of [["Recipients", recipients], ["Subject", subject, "::placeholder"]]) {
    const style = getComputedStyle(P.all(selector)[0], pseudo);
    const [r, g, b, alpha = 1] = style.color.match(/[\d.]+/g).map(Number);
    const brightness = Math.round(Math.min(r, g, b) * alpha * style.opacity);
    P.check(name + " placeholder legible", brightness >= 140, { brightness });
  }
  const corners = [box, box + " .aaZ"].map(s => parseFloat(getComputedStyle(P.all(s)[0]).borderBottomLeftRadius));
  P.check("floating window and content share rounded corners", corners[0] >= 12 && corners[0] === corners[1], { corners });
}
