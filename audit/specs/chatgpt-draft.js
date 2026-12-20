/* audit-spec
surface: ChatGPT email draft layers (fixture)
style: chatgpt
url: https://chatgpt.com/
viewports: 1440x900
*/
async function setup() {
  // Replay the draft's two full-size decorative layers without sending a prompt.
  await page.evaluate(() => {
    const block = document.createElement("div");
    block.className = "group/writing-block-surface";
    block.setAttribute("data-oai-writing-block-surface", "");
    block.style.cssText = "position:fixed; inset:20px auto auto 20px; isolation:isolate; color:var(--color-text-primary)";
    const layer = (z) => {
      const el = document.createElement("div");
      el.className = "pointer-events-none";
      el.style.cssText = "position:absolute; inset:0; z-index:" + z;
      return el;
    };
    const backdrop = layer(-1);
    backdrop.style.backgroundColor = "var(--wb-surface-primary)";
    const draft = layer(1);
    draft.className = "";
    draft.style.position = "relative";
    draft.textContent = "Draft";
    block.append(backdrop, draft, layer(2));
    document.body.append(block);
  });
}

function checks(P) {
  const surface = "[data-oai-writing-block-surface]";
  const backgrounds = P.all(surface + " > .pointer-events-none").map(e => getComputedStyle(e));
  const behind = backgrounds.filter(s => Number(s.zIndex) < 0);
  const above = backgrounds.filter(s => Number(s.zIndex) > 1);
  P.check("draft background stays near black", behind.length && behind.every(s =>
    s.backgroundColor === "rgb(8, 8, 8)"), { layers: behind.length });
  P.check("draft outline leaves text visible", above.length && above.every(s =>
    s.backgroundColor === "rgba(0, 0, 0, 0)" && s.backgroundImage === "none"), { layers: above.length });
}
