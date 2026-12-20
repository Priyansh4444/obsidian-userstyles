/* audit-spec
surface: Instagram Explore search (idle and typing)
style: instagram
url: https://www.instagram.com/explore/
viewports: 1440x900 1024x768 768x700 720x900 400x840
*/
async function setup() {
  const input = 'input[aria-label="Search input"]';
  const overlay = page.locator(input + ' + div[role="button"]').first();
  await overlay.waitFor({ state: "visible" });
  // Instagram replaces the entire field when the placeholder is clicked.
  const idle = await overlay.evaluate(button => {
    const box = button.parentElement;
    const style = getComputedStyle(box);
    const heights = [box, button, button.previousElementSibling].map(e => e.offsetHeight);
    const placeholder = getComputedStyle(button.previousElementSibling, "::placeholder");
    return {
      heights, painted: style.backgroundColor === "rgb(18, 18, 18)" && style.boxShadow !== "none",
      singleLabel: placeholder.opacity === "0" && !!button.innerText.trim()
    };
  });
  await overlay.click();
  const field = page.locator(input + ":focus").first();
  await field.waitFor({ state: "visible" });
  await field.evaluate((el, idle) => {
    const hint = getComputedStyle(el, "::placeholder");
    document.documentElement.dataset.igSearch = JSON.stringify({
      idle, visibleHint: Number(hint.opacity) > 0 && hint.backgroundColor === "rgba(0, 0, 0, 0)"
    });
  }, idle);
  await field.fill("nature");
  await page.locator('[aria-label="Clear the search box"]').first().waitFor({ state: "visible" });
}

function checks(P) {
  const { idle, visibleHint } = JSON.parse(document.documentElement.dataset.igSearch);
  P.check("one placeholder before and after focus", idle.singleLabel && visibleHint, { singleLabel: idle.singleLabel, visibleHint });
  P.check("idle search surface has a fill and rim", idle.painted, idle);
  P.check("idle input and click target fit the slot", idle.heights[0] > 0 && new Set(idle.heights).size === 1, idle);
  const input = 'input[aria-label="Search input"]';
  const box = "div:has(> " + input + ")";
  const clear = '[aria-label="Clear the search box"]';
  P.origin(box);
  const style = getComputedStyle(P.all(box)[0]);
  P.check("active field stays painted", style.backgroundColor === "rgb(18, 18, 18)" &&
    style.boxShadow !== "none", { radius: parseFloat(style.borderRadius) });
  P.inside("input stays in its wrapper", input, box, 0);
  P.centered("icons centered on query", [clear, box + ' svg[aria-label="Search"]'], box, "y");
  P.legible("query readable", input, 140);
  const padding = parseFloat(getComputedStyle(P.all(input)[0]).paddingInlineEnd);
  const button = P.rel(P.all(clear)[0]);
  const gap = padding - button.r - button.w;
  P.check("text clears the button", gap >= 7.5, { padding, gap });
  P.check("field fits the viewport", P.all(box).every(e => {
    const r = e.getBoundingClientRect();
    return r.left >= 0 && r.right <= innerWidth + 0.5;
  }), { width: innerWidth });
}
