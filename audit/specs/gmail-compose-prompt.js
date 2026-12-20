/* audit-spec
surface: Gmail Help me write (Workspace, empty prompt)
style: gmail
url: https://mail.google.com/mail/u/1/#inbox?compose=new
viewports: 1440x900
*/
async function setup() {
  await page.locator(".nH.Hd .Am.Al.editable").evaluate(editor => editor.focus());
  await page.locator(".nH.Hd .hl .oL").waitFor({ state: "visible" });
  const prompt = page.locator(".nH.Hd .QlRAxe .TIYGAd");
  if (!(await prompt.isVisible())) await page.locator('.nH.Hd .btC [aria-label^="Help me write"]').click();
  await prompt.waitFor({ state: "visible", timeout: 30000 });
}

function checks(P) {
  const shell = ".nH.Hd .QlRAxe", field = shell + " .YfAtle", input = field + " .TIYGAd";
  P.origin(shell);
  P.equals("empty prompt and wrapper 48px tall", [shell, field], "h", 48);
  P.equals("field fills wrapper", field, "x", 0);
  const editor = P.all(input)[0];
  const inset = P.rel(editor).x + parseFloat(getComputedStyle(editor).paddingLeft);
  P.check("prompt text inset 48px", Math.abs(inset - 48) < 0.6, { inset: Math.round(inset) });
  P.centered("text and wand centred vertically", [input, field + " .IOs7rf"], ".YfAtle", "y");
  P.legible("prompt text legible", input, 180);
  const rings = [shell, field].map(s => getComputedStyle(P.all(s)[0]).boxShadow !== "none");
  P.check("only the input has a rim", !rings[0] && rings[1], { rings });
}
