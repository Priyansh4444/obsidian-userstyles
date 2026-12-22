/* audit-spec
surface: Instagram opened post (dialog colours, like button, double-tap areas)
style: instagram
url: https://www.instagram.com/instagram/
viewports: 1440x900
*/
async function setup() {
  // Open a post from a public profile. Nothing is liked: the checks read styles only.
  const post = page.locator('main a[href*="/p/"], main a[href*="/reel/"]').first();
  await post.waitFor({ state: "visible" });
  await post.click();
  await page.locator('[role="dialog"] article section svg[aria-label="Like"], [role="dialog"] article section svg[aria-label="Unlike"]').first().waitFor({ state: "visible" });
  await wait(1500);
}

function checks(P) {
  const dialog = '[role="dialog"] article[role="presentation"]';
  const panel = dialog + ' [role="presentation"]';
  P.present("comments panel open", panel);
  P.neutral("no blue-grey surface in the post", [panel, panel + " *"], "backgroundColor", 0);
  const fill = getComputedStyle(P.all(panel)[0]).backgroundColor.match(/[\d.]+/g).map(Number);
  P.check("comments panel is near black", Math.max(...fill.slice(0, 3)) <= 8, { fill });
  const wrapper = P.all('[style*="--fds-black:"]').map(e => getComputedStyle(e).getPropertyValue("--ig-elevated-background"));
  P.check("pop-up wrappers use our colours", wrapper.length && wrapper.every(v => new Set(v.split(",").map(Number)).size === 1), { wrapper });
  P.check("no frame around the whole page", getComputedStyle(P.all(dialog)[0]).outlineStyle === "none", {});
  const heart = P.all(panel + ' section svg:is([aria-label="Like"], [aria-label="Unlike"])')[0].closest('[role="button"]');
  P.check("the like button keeps Instagram's own easing", getComputedStyle(heart).transitionProperty === "transform",
    { transition: getComputedStyle(heart).transitionProperty });
  const taps = P.all(dialog + ' [role="button"]').filter(e => e.offsetWidth > 200 && e.offsetHeight > 40);
  P.check("the photo and comments don't shrink on a double tap", taps.length && taps.every(e =>
    !getComputedStyle(e).transitionProperty.includes("scale")), { taps: taps.length });
  const icon = heart.querySelector("svg").getBoundingClientRect(), box = P.all(panel + " section form")[0]?.getBoundingClientRect();
  if (box) P.check("comment box starts under the icons", Math.abs(icon.left - box.left) <= 1.5, { icon: icon.left, box: box.left });
}
