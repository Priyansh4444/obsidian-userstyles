/* audit-spec
surface: Google AI Mode composer (+, mic, Send)
style: google
url: https://www.google.com/search?udm=50&q=what+is+oled
viewports: 1440x900 1024x768
*/
async function setup() {
  await wait(4000);
  const t = page.locator("textarea.ITIRGe").first();
  await t.click();
  await page.keyboard.type("test");
  await wait(2500);
  await page.mouse.move(2, 2);
}

function checks(P) {
  const plus = 'button.uMMzHc[aria-label*="Add files"]', mic = 'button[aria-label="Microphone"]', send = 'button[aria-label="Send"]';
  P.origin(".AgWCw");
  P.present("send shown while typing", send);
  P.align("+, mic, Send share one centre line", [plus, mic, send], "cy");
  P.equals("controls 32px tall", [plus, mic, send], "h", 32);
  P.centered("+ glyph centred", plus + " svg", "button");
  if (P.all(mic).length) {
    P.centered("mic glyph centred", mic + " svg", "button");
    P.gaps("mic to Send 8px", [mic, send], 8, "x");
  }
  P.centered("Send glyph centred", send + " svg", "button");
  P.equals("+ box 12px from left edge", plus, "x", 12);
  P.equals("Send 12px from right edge", send, "r", 12);
}
