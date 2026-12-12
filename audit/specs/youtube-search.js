/* audit-spec
surface: YouTube search field + suggestions
style: youtube
url: https://www.youtube.com/results?search_query=ludwig
viewports: 1440x900 760x600 660x600
*/
async function setup() {
  const q = page.locator("textarea.ytSearchboxComponentInput").first();
  await q.click();
  await wait(300);
  await q.fill("reacts to ludwig streamer");
  await wait(2200);
  // YouTube loads its icons separately, sometimes well after the text.
  await page.locator(".ytSuggestionComponentSuggestion .ytSuggestionComponentIcon svg").first().waitFor({ state: "visible", timeout: 30000 });
  await page.locator(".ytSearchboxComponentActions button svg").first().waitFor({ state: "visible", timeout: 30000 });
  await page.mouse.move(2, 590);
}

function checks(P) {
  P.origin(".ytSearchboxComponentInputBox");
  P.present("suggestions shown", ".ytSuggestionComponentSuggestion", 3);
  // Suggestion rows reuse the field's columns: magnifier at x16, text at x44.
  P.equals("field icon x16", ".ytSearchboxComponentInputBox svg:not(.ytSearchboxComponentClearButtonWrapper svg)", "x", 16, 1);
  P.equals("suggestion icons x16", ".ytSuggestionComponentSuggestion .ytSuggestionComponentIcon svg", "x", 16);
  P.equals("suggestion text x44", ".ytSuggestionComponentLeftContainer", "x", 44);
  P.equals("query text x44", "textarea.ytSearchboxComponentInput", "x", 44);
  // Query never wraps (a wrapped query was clipped by the fixed 48px field).
  P.singleLine("query single line", "textarea.ytSearchboxComponentInput", 28);
  P.equals("field height 48", ".ytSearchboxComponentInputBox", "h", 48);
  // Panel flush with the whole search control; rows inset 4px inside it.
  P.origin(".ytSearchboxComponentHost");
  P.equals("panel flush left", ".ytSearchboxComponentSuggestionsContainer", "x", 0);
  P.equals("panel flush right", ".ytSearchboxComponentSuggestionsContainer", "r", 0);
  P.inside("rows inset 4px from panel sides", ".ytSuggestionComponentSuggestion", ".ytSearchboxComponentSuggestionsContainer", 4, "lr");
  // Icon-only search button (narrow windows) and Ask YouTube stay visible on the dark field.
  P.legible("action icons legible", ".ytSearchboxComponentActions svg path, .ytSearchboxComponentActions .ytSpecButtonShapeNextIcon", 120);
  P.centered("action icon centred in button", ".ytSearchboxComponentActions button svg", "button", "y");
}
