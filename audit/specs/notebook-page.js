/* audit-spec
surface: Gemini Notebook page (panel headers, suggestion fade; a public featured notebook)
style: gemini-notebook
url: https://notebook.google.com/notebook/6a7bc7f9-1185-4372-9975-08091cc80cd2
viewports: 1440x900
*/
async function setup() {
  await page.locator(".chat-panel-content .follow-up-chip").first().waitFor();
  await wait(1500);
}

function checks(P) {
  P.origin("body");
  P.align("Sources and Studio titles share one line", [".source-panel .panel-header-content", ".studio-panel .panel-header-content"], "cy");
  const top = s => P.all(s)[0].getBoundingClientRect().top;
  const content = top(".studio-panel studio-panel") + parseFloat(getComputedStyle(P.all(".studio-panel studio-panel")[0]).paddingTop);
  P.check("Studio content starts level with the first source", Math.abs(content - top(".source-panel .featured-source-container")) <= 1, {});
  const fade = P.all(".chat-panel-bottom-fade")[0], box = P.all(".chat-panel-content")[0];
  P.check("shade covers the last 64px of the chat", Math.abs(fade.getBoundingClientRect().bottom - box.getBoundingClientRect().bottom) <= 1 &&
    Math.round(fade.getBoundingClientRect().height) === 64, {});
  P.check("shade follows the scroll position", getComputedStyle(fade).animationTimeline === "--obsidian-chat", {});
}
