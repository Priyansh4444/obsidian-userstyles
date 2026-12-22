/* audit-spec
surface: Google results (filter chips, Show more)
style: google
url: https://www.google.com/search?q=drinking+glasses
viewports: 1440x900
*/
async function setup() {
  await page.locator(".leOxCd.RVRQEc").filter({ visible: true }).first().waitFor();
  await wait(1500);
}

function checks(P) {
  const chips = ".leOxCd.RVRQEc";
  P.origin("body");
  P.present("filter chips", chips, 4);
  P.align("chips share one centre line", [chips], "cy");
  P.neutral("chips are neutral glass", [chips]);
  const s = getComputedStyle(P.all(chips)[0]);
  P.check("chips are filled 8px glass", s.backgroundColor === "rgb(13, 13, 13)" && s.borderRadius === "8px" && s.boxShadow.includes("inset"), {});
  const inner = P.all(".RNNXgb *").filter(e => e.offsetWidth > 100 && getComputedStyle(e).backgroundImage !== "none");
  P.check("search field paints one sheen", getComputedStyle(P.all(".RNNXgb")[0]).backgroundImage !== "none" && !inner.length, { again: inner.map(e => e.className) });
}
