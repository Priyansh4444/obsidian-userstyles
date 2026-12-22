/* audit-spec
surface: Gemini Notebook home (featured covers)
style: gemini-notebook
url: https://notebook.google.com/
viewports: 1440x900
*/
async function setup() {
  await page.locator("mat-card.cover-image-card").filter({ visible: true }).first().waitFor();
  await wait(1500);
}

function checks(P) {
  const cards = "mat-card.cover-image-card";
  P.origin("body");
  P.present("featured cards", cards, 3);
  const shade = getComputedStyle(P.all(cards + " .luminous-card-cover-overlay")[0]).backgroundImage;
  const alphas = [...shade.matchAll(/rgba\(0, 0, 0, ([\d.]+)\)/g)].map(m => +m[1]);
  P.check("cover shade starts at 50% or more and only deepens", alphas.length === 3 && alphas[0] >= 0.5 &&
    alphas.every((a, i) => !i || a >= alphas[i - 1]), { alphas });
  P.check("focus ring is thin", getComputedStyle(document.body).getPropertyValue("--mat-focus-indicator-border-width").trim() === "1.5px", {});
}
