# Changelog

Every user-visible change, newest first, per style. Measured invariants for each surface live in
[`audit/STATUS.md`](audit/STATUS.md); a change to a style is not done until its audits are re-run and pass
(`python3 audit/run.py`), which CI enforces.

## YouTube Obsidian

### 1.1.29
- The search box, its buttons and the filter chips share the same sheen.
- Darker: every grey surface drops a step closer to black, with no tint.
- Glossier: a brighter, tighter lit top edge on panels, menus, fields and buttons, and black below it. No added blur.

### 1.1.28
- Every press is now sized to the control: icons to 94%, buttons to 97%, rows and cards to 98.5%. Down in 100 ms, back in
  220 ms. Only the innermost control moves, and a click on the very edge still lands.
- Menus grow out of their button in 160 ms; dialogs fade in. Off with reduced motion.
- Hovering a video lifts it in neutral grey. YouTube tinted the card and its text brown or plum from the thumbnail.
- Filter chips fade out under the scroll arrows instead of being cut by a black disc.
- One thin, soft focus ring that follows each control's shape. The description box has an edge, the search hint is easier
  to read, and the header's loading discs are dark.

### 1.1.27
- Buttons shrink to 97% while pressed and ease back on release. Keyboard focus and reduced motion keep them still.

### 1.1.26
- The video ⋮ menu gives Add to queue one rounded highlight on hover and keyboard focus. Home and search results now share 36px rows, 4px insets and aligned icons.

### 1.1.25
- *OLED black* panels pick up less colour from the page behind them: a faint warm or cool hint instead of a visible blue
  or orange cast. The glass picks are unchanged.

### 1.1.24
- Default look is the original **OLED black** again: near-black panels (96%) on every site. The glass looks are opt-in.
- Notifications and the account menu stay dark and readable with every *Glass* pick (thumbnails used to show through the
  text), and their header is part of the panel instead of a grey slab. Audit: `youtube-notifications`.
- Selectors end on a class, id or tag that Chromium can index instead of `:is(…)`. Same look; selector matching in a full
  restyle of a 4,200-element test page went from 10.3 to 6.4 ms.
- *T3 Code liquid glass*: about a third of the previous GPU cost (two colour passes, one blur instead of three, a simpler map).

### 1.1.23
- Inline replies have one continuous rounded frame and brighter reply and pop-out icons.
- *Glass*: **Frosted obsidian** is the default again. A pick you made yourself in Stylus is kept.
- *Glass*: the refracting pick is now **T3 Code liquid glass**, the same lens as the *Liquid Glass Ultra* T3 theme,
  with a darker tint so white text stays readable over bright pages.
- The lens map is made of tiny PNG tiles instead of an SVG that Chromium redrew on every pass of every frame.
- Video ⋮ menu: the *Download* row lines up with the others (it sat 4px to the right).
- Audit: `youtube-video-menu`.

### 1.1.22
- *Glass* option: new pick **Liquid glass, refracting (Chromium)**, a real lens that bends and colour-splits what is
  behind menus and dialogs. The existing picks are unchanged.
- Glass edges: a faint top-left / bottom-right rim line in the clear modes.
- Video ⋮ menu: one layer of glass instead of two stacked ones, so *Clear* is actually clear.
- Live chat search and transcript search fields are 44px with 8px 12px padding; dialog fields are 40px.

### 1.1.21
- New *Glass* option in Stylus (⚙): **Clear liquid glass** (default; see-through menus, dialogs and popovers that
  pick up colour from the page, with a subtle Apple-style specular edge), **Frosted obsidian**, or **Ultra clear
  (experimental)**. One number drives tint, blur, saturation and edge light, so no preprocessor is needed.
- Subtle directional liquid-glass rims everywhere (soft top-left catchlight and bottom-right glint).
- Empty search suggestions container stays hidden so no bottom lip peeks below the search field.
- Confirm dialogs: 12px corners and an 8px confirm button (squarer).
- Notification bell and ⋮ popup menus: rows sit 4px inside the panel so their 8px hover/selected highlights nest
  in the 12px corners (they ran edge to edge); icons stay at x16, labels at x52, 36px rows, 152px panel.
- Confirm dialogs (Unsubscribe and friends): one 24px inset on every side and 24px from message to buttons (the
  buttons sat 8px from the edges); the confirm action is a filled light pill instead of a blue text link.
- Audits: `youtube-bell-menu`, `youtube-confirm-dialog` (opens the Unsubscribe confirm, never presses it).
- `audit/run.py --tab ID` reuses an open tab when the browser blocks new ones.

### 1.1.20
- Narrow windows (below ~800px): the search query stays on one line and scrolls sideways; YouTube's wrapping
  textarea was clipped by the 48px glass field ("reac…").
- The icon-only search button shown in narrow windows is light on the dark field; it had lost its white fill
  and become a dark icon on dark glass.
- Audit: `youtube-search` at 1440, 760 and 660px.

### 1.1.19
- Search suggestions share the field's columns: magnifier at x16, text at x44 (were x20 / x58).

### 1.1.18
- Expanded search suggestions panel ends flush with the search field (was 8px wider).

## Google Search Obsidian

### 1.0.21
- AI Mode is centred: the answer, tabs, prompt and box share the middle of the page, or of the space beside an open
  sidebar. Google kept 372px free on the right for source cards even when there were none. With cards on a narrower
  window, the answer still gives way so they fit, and glides there instead of jumping. Audits: `google-aimode-home`, `google-aimode-page`.
- The main search bar has the same lit glass as the other fields.
- Darker: every grey surface drops a step closer to black, with no tint.
- Glossier: a brighter, tighter lit top edge on panels, menus, fields and buttons, and black below it. No added blur.

### 1.0.20
- Every press is now sized to the control: icons to 94%, buttons to 97%, rows and cards to 98.5%. Down in 100 ms, back in
  220 ms. Only the innermost control moves, and a click on the very edge still lands.
- Menus grow out of their button in 160 ms instead of blinking in. Off with reduced motion.
- Filter chips, site links and *Show more* are filled glass like the search box instead of hollow outlines.
  Audit: `google-results`.
- Share is bare like the icons beside it, focus rings in the tab bar are no longer clipped, and the page scrollbar is dark.

### 1.0.19
- Buttons shrink to 97% while pressed and ease back on release. Keyboard focus and reduced motion keep them still.

### 1.0.18
- *OLED black* panels pick up less colour from the page behind them: a faint warm or cool hint instead of a visible blue
  or orange cast. The glass picks are unchanged.

### 1.0.17
- Search suggestions: the "People also ask" chips are neutral dark instead of slate-blue.
- Default look is the original **OLED black** again: near-black panels (96%) on every site. The glass looks are opt-in.
- Selectors end on a class, id or tag that Chromium can index instead of `:is(…)`. Same look; selector matching in a full
  restyle of a 4,200-element test page went from 8.6 to 3.6 ms.
- *T3 Code liquid glass*: about a third of the previous GPU cost (two colour passes, one blur instead of three, a simpler map).

### 1.0.16
- *Glass*: **Frosted obsidian** is the default again. A pick you made yourself in Stylus is kept.
- *Glass*: the refracting pick is now **T3 Code liquid glass**, the same lens as the *Liquid Glass Ultra* T3 theme,
  with a darker tint so white text stays readable over bright pages.
- The lens map is made of tiny PNG tiles instead of an SVG that Chromium redrew on every pass of every frame.

### 1.0.15
- *Glass* option: new pick **Liquid glass, refracting (Chromium)**, a real lens that bends and colour-splits what is
  behind menus and dialogs. The existing picks are unchanged.
- Glass edges: a faint top-left / bottom-right rim line in the clear modes.
- Dialog text fields are 40px with 8px 12px padding.

### 1.0.14
- New *Glass* option in Stylus (⚙): **Clear liquid glass** (default; see-through menus, dialogs and popovers that
  pick up colour from the page, with a subtle Apple-style specular edge), **Frosted obsidian**, or **Ultra clear
  (experimental)**. One number drives tint, blur, saturation and edge light, so no preprocessor is needed.
- Subtle directional liquid-glass rims across menus and dialogs.
- Homepage collapsed left AI Mode rail (`.Lrx7Fc`) rendered pure `#000` seamlessly with the page canvas.

### 1.0.13
- AI Mode loading glow ("Analyzing query" pill, thinking composer) is a neutral white sheen; Google's blue, red,
  pink/yellow and green conic sweeps are gone.
- Audit: `google-aimode-page` at 1440 and 990px (sidebar collapsed): header #000 with no tinted surface, neutral
  loading glow, rail icons on one column, rail button and tabs on one centre line, 48px tabs. New probe check
  `neutral` (no colour cast).

### 1.0.12
- AI Mode composer: the + glyph is centred in its 32px button (sat 2px low); +, mic and Send are all 32px on one
  centre line, 12px from the composer edges, with an 8px mic-to-Send gap.
- AI Mode caret is neutral (no blue/red/yellow/green colour cycle).
- Audit: `google-aimode-composer` at 1440 and 1024px.

### 1.0.11
- Removed the slate plate that showed as a lip under the AI Mode + button.
- Google Account switcher on the 4px grid (shared with Gmail and Calendar).

## Gmail Obsidian

### 1.1.26
- Darker: every grey surface drops a step closer to black, with no tint.
- Glossier: a brighter, tighter lit top edge on panels, menus, fields and buttons, and black below it. No added blur.

### 1.1.25
- Every press is now sized to the control: icons to 94%, buttons to 97%, rows and cards to 98.5%. Down in 100 ms, back in
  220 ms. Only the innermost control moves, and a click on the very edge still lands.
- Menus grow out of their button in 160 ms instead of blinking in. Off with reduced motion.
- *Unsubscribe* and *Undo* use a light blue that reads on black; "5 new" tab badges and message header icons are lighter too.
- Empty checkboxes and stars in the list are bright enough to find.
- Attachment chips are filled glass, and the emoji button matches Reply and Forward.

### 1.1.24
- Buttons shrink to 97% while pressed and ease back on release. Keyboard focus and reduced motion keep them still.

### 1.1.23
- Compose has readable Recipients and Subject labels, one divider per field, and rounded lower corners.
  The writing hint clears the caret by 4px. Help me write has one outline around its prompt.
- The account name and photo stay in place on hover. The switcher reserves room for late-loading Pro
  actions, fits the expanded account list, and centres the close button in the top bar.

### 1.1.22
- *OLED black* panels pick up less colour from the page behind them: a faint warm or cool hint instead of a visible blue
  or orange cast. The glass picks are unchanged.

### 1.1.21
- Default look is the original **OLED black** again: near-black panels (96%) on every site. The glass looks are opt-in.
- Selectors end on a class, id or tag that Chromium can index instead of `:is(…)`. Same look; selector matching in a full
  restyle of a 4,200-element test page went from 21.0 to 6.4 ms.
- *T3 Code liquid glass*: about a third of the previous GPU cost (two colour passes, one blur instead of three, a simpler map).

### 1.1.20
- *Glass*: **Frosted obsidian** is the default again. A pick you made yourself in Stylus is kept.
- *Glass*: the refracting pick is now **T3 Code liquid glass**, the same lens as the *Liquid Glass Ultra* T3 theme,
  with a darker tint so white text stays readable over bright pages.
- The lens map is made of tiny PNG tiles instead of an SVG that Chromium redrew on every pass of every frame.

### 1.1.19
- *Glass* option: new pick **Liquid glass, refracting (Chromium)**, a real lens that bends and colour-splits what is
  behind menus and dialogs. The existing picks are unchanged.
- Glass edges: a faint top-left / bottom-right rim line in the clear modes.
- Advanced search: fields and dropdowns are 40px (were 30px), all start on one column ("Includes the words" was
  pushed 31px right), and text fields sit level with their labels (they hung 10px low and touched the Size row).
- Dialog and Contacts fields get the same roomier padding.
- Audit: `gmail-filter-fields`; `ogs-account-switcher` no longer flakes on a cold tab.

### 1.1.18
- New *Glass* option in Stylus (⚙): **Clear liquid glass** (default; see-through menus, dialogs and popovers that
  pick up colour from the page, with a subtle Apple-style specular edge), **Frosted obsidian**, or **Ultra clear
  (experimental)**. One number drives tint, blur, saturation and edge light, so no preprocessor is needed.
- Subtle directional liquid-glass rims across popovers, menus, and dialogs.
- AI Overview summary cards keep collapsed rows (`Order Number` / `Order Date`) legible with extended mask fade and
  neutral dark `Show more` / `Show less` pills in all states.

### 1.1.17
- Gemini side panel suggestion chips: 12px padding and icon gap (icon x12, text x44); chip spacing rules scoped to
  the suggestion list so the composer's popup menus are untouched.
- Audit: `gmail-gemini-chips`.

### 1.1.16
- Chat status menu: icons share one 20px column at x16, every label starts at x48, rows 52px (two-line) / 48px,
  dividers at the content inset; the menu fits Gmail's fixed 273px frame.
- Gemini side panel ☰ menu: section headers, "View all", dividers and row icons share one 24px content column;
  dividers neutral grey instead of blue.
- Audits: `gmail-status-flyout`, `gmail-gemini-menu`.

### 1.1.15
- Chat status menu no longer overflows its frame; Do-not-disturb icon keeps its red fill.
- Dark toasts, a distinct Unsubscribe confirm button, Gemini panel chip spacing and ☰ menu rows, no doubled
  focus ring.
- Google Account switcher: one icon column, one text column, 56px account rows, 104px header; light-theme
  Workspace accounts made legible.
- Audit: `ogs-account-switcher`.

## Google Calendar Obsidian

### 1.0.16
- Darker: every grey surface drops a step closer to black, with no tint.
- Glossier: a brighter, tighter lit top edge on panels, menus, fields and buttons, and black below it. No added blur.

### 1.0.15
- Every press is now sized to the control: icons to 94%, buttons to 97%, rows and cards to 98.5%. Down in 100 ms, back in
  220 ms. Only the innermost control moves, and a click on the very edge still lands.
- Icon buttons have one thin focus ring instead of a 3px near-white one.
- An open event no longer darkens the event beside it. The scrollbar is quieter.

### 1.0.14
- Buttons shrink to 97% while pressed and ease back on release. Keyboard focus and reduced motion keep them still.

### 1.0.13
- Use the same account switcher spacing as Gmail, including the stable profile row and compact footer.

### 1.0.12
- *OLED black* panels pick up less colour from the page behind them: a faint warm or cool hint instead of a visible blue
  or orange cast. The glass picks are unchanged.

### 1.0.11
- Default look is the original **OLED black** again: near-black panels (96%) on every site. The glass looks are opt-in.
- Selectors end on a class, id or tag that Chromium can index instead of `:is(…)`. Same look; selector matching in a full
  restyle of a 4,200-element test page went from 0.8 to 0.2 ms.
- *T3 Code liquid glass*: about a third of the previous GPU cost (two colour passes, one blur instead of three, a simpler map).

### 1.0.10
- *Glass*: **Frosted obsidian** is the default again. A pick you made yourself in Stylus is kept.
- *Glass*: the refracting pick is now **T3 Code liquid glass**, the same lens as the *Liquid Glass Ultra* T3 theme,
  with a darker tint so white text stays readable over bright pages.
- The lens map is made of tiny PNG tiles instead of an SVG that Chromium redrew on every pass of every frame.

### 1.0.9
- *Glass* option: new pick **Liquid glass, refracting (Chromium)**, a real lens that bends and colour-splits what is
  behind menus and dialogs. The existing picks are unchanged.
- Glass edges: a faint top-left / bottom-right rim line in the clear modes.
- Event editor: the title text has a 16px inset (it touched the edge), fields are 44px, dates are no longer clipped,
  and dropdowns match the fields next to them (44px, 12px corners; were 40px, 4px).
- Audit: `calendar-editor-fields`.

### 1.0.8
- New *Glass* option in Stylus (⚙): **Clear liquid glass** (default; see-through menus, dialogs and popovers that
  pick up colour from the page, with a subtle Apple-style specular edge), **Frosted obsidian**, or **Ultra clear
  (experimental)**. One number drives tint, blur, saturation and edge light, so no preprocessor is needed.
- Subtle directional liquid-glass rims across menus and dialogs.
- Removed the Material bottom underline bar inside rounded `Add title` fields and removed the outer 4px container
  backing on sidebar `Search for people`.

### 1.0.7
- Google Apps launcher and Account switcher popovers shared with Gmail, on the 4px grid.

## Gemini Obsidian

### 1.3.24
- Darker: every grey surface drops a step closer to black, with no tint.
- Glossier: a brighter, tighter lit top edge on panels, menus, fields and buttons, and black below it. No added blur.

### 1.3.23
- Every press is now sized to the control: icons to 94%, buttons to 97%, rows and cards to 98.5%. Down in 100 ms, back in
  220 ms. Only the innermost control moves, and a click on the very edge still lands.
- Menus grow out of their button in 160 ms instead of blinking in. Off with reduced motion.
- Every sidebar highlight ends at the same edge. Audit: `gemini-sidebar`.
- *Edit* and ⋯ on generated images share one height and one glass; *Share* matches them.
- Pictures no longer show through the message box.

### 1.3.22
- Buttons shrink to 97% while pressed and ease back on release. Keyboard focus and reduced motion keep them still.

### 1.3.21
- Blue messages in Chat and Agent have a fine blue-white edge with an extra highlight along the top.

### 1.3.20
- Your messages use Gemini Agent’s blue in both regular chats and Agent. The fade on long messages matches the bubble.

### 1.3.19
- Align the Agent composer with reply text and keep scrolling messages clear of the logo.
  The enabled Send button matches the round white control in regular chat.
- Give upload menu highlights room at the edges and match the model picker's scroll area to its rounded corners.

### 1.3.18
- *OLED black* panels pick up less colour from the page behind them: a faint warm or cool hint instead of a visible blue
  or orange cast. The glass picks are unchanged.

### 1.3.17
- **Agent page** (`/agent`), which Gemini rebuilt with its own layout, matches the rest of the style: near-black reply
  bubbles and action cards with 14px corners, a neutral bubble for your messages (was blue), the 12px composer, pure
  black fades at the top and bottom (were grey), dark menus, and a black Activity panel with quiet tiles.
- Action cards start in the same column as the bubbles' text (16px in, was 36px); Activity headings share the row
  icons' column (28px in).
- Audit: `gemini-agent`.

### 1.3.16
- Default look is the original **OLED black** again: near-black panels (96%) on every site. The glass looks are opt-in.
- Selectors end on a class, id or tag that Chromium can index instead of `:is(…)`. Same look; selector matching in a full
  restyle of a 4,200-element test page went from 3.9 to 1.4 ms.
- *T3 Code liquid glass*: about a third of the previous GPU cost (two colour passes, one blur instead of three, a simpler map).

### 1.3.15
- *Glass*: **Frosted obsidian** is the default again. A pick you made yourself in Stylus is kept.
- *Glass*: the refracting pick is now **T3 Code liquid glass**, the same lens as the *Liquid Glass Ultra* T3 theme,
  with a darker tint so white text stays readable over bright pages.
- The lens map is made of tiny PNG tiles instead of an SVG that Chromium redrew on every pass of every frame.

### 1.3.14
- *Glass* option: new pick **Liquid glass, refracting (Chromium)**, a real lens that bends and colour-splits what is
  behind menus and dialogs. The existing picks are unchanged.
- Glass edges: a faint top-left / bottom-right rim line in the clear modes.
- Dialog text fields are 40px with 8px 12px padding.

### 1.3.13
- New *Glass* option in Stylus (⚙): **Clear liquid glass** (default; see-through menus, dialogs and popovers that
  pick up colour from the page, with a subtle Apple-style specular edge), **Frosted obsidian**, or **Ultra clear
  (experimental)**. One number drives tint, blur, saturation and edge light, so no preprocessor is needed.
- Subtle directional liquid-glass rims across menus and dialogs.
- Daily Brief `/daily-brief` layout container receives full `44px 104px` vertical breathing room and Library media tiles
  use `#0a0a0a` backing instead of `#353637`.

### 1.3.12
- Glassy OLED composer, Library and Images tiles, prompt toggle.

## ChatGPT Obsidian

### 1.1.17
- The composer has a lit top lip.
- Darker: every grey surface drops a step closer to black, with no tint.
- Glossier: a brighter, tighter lit top edge on panels, menus, fields and buttons, and black below it. No added blur.

### 1.1.16
- Every press is now sized to the control: icons to 94%, buttons to 97%, rows and cards to 98.5%. Down in 100 ms, back in
  220 ms. Only the innermost control moves, and a click on the very edge still lands.
- Menus grow out of their button in 160 ms instead of blinking in. Off with reduced motion.
- The collapsed sidebar is black from top to bottom, and its selected icon is a rounded square with an edge.
- The voice button has the same gap on every side. The locked model pill has one outline instead of two.

### 1.1.15
- Buttons shrink to 97% while pressed and ease back on release. Keyboard focus and reduced motion keep them still.

### 1.1.14
- Email drafts are readable again. The dark fill now sits behind the editor, leaving the outline above the text transparent.

### 1.1.13
- *OLED black* panels pick up less colour from the page behind them: a faint warm or cool hint instead of a visible blue
  or orange cast. The glass picks are unchanged.

### 1.1.12
- Default look is the original **OLED black** again: near-black panels (96%) on every site. The glass looks are opt-in.
- Selectors end on a class, id or tag that Chromium can index instead of `:is(…)`. Same look; selector matching in a full
  restyle of a 4,200-element test page went from 4.7 to 2.2 ms.
- *T3 Code liquid glass*: about a third of the previous GPU cost (two colour passes, one blur instead of three, a simpler map).

### 1.1.11
- *Glass*: **Frosted obsidian** is the default again. A pick you made yourself in Stylus is kept.
- *Glass*: the refracting pick is now **T3 Code liquid glass**, the same lens as the *Liquid Glass Ultra* T3 theme,
  with a darker tint so white text stays readable over bright pages.
- The lens map is made of tiny PNG tiles instead of an SVG that Chromium redrew on every pass of every frame.

### 1.1.10
- *Glass* option: new pick **Liquid glass, refracting (Chromium)**, a real lens that bends and colour-splits what is
  behind menus and dialogs. The existing picks are unchanged.
- Glass edges: a faint top-left / bottom-right rim line in the clear modes.
- Dialog text fields are 40px with 8px 12px padding.

### 1.1.9
- New *Glass* option in Stylus (⚙): **Clear liquid glass** (default; see-through menus, dialogs and popovers that
  pick up colour from the page, with a subtle Apple-style specular edge), **Frosted obsidian**, or **Ultra clear
  (experimental)**. One number drives tint, blur, saturation and edge light, so no preprocessor is needed.
- Subtle directional liquid-glass rims across menus and dialogs.

## Gemini Notebook Obsidian

### 1.1.12
- Darker: every grey surface drops a step closer to black, with no tint.
- Glossier: a brighter, tighter lit top edge on panels, menus, fields and buttons, and black below it. No added blur.

### 1.1.11
- Every press is now sized to the control: icons to 94%, buttons to 97%, rows and cards to 98.5%. Down in 100 ms, back in
  220 ms. Only the innermost control moves, and a click on the very edge still lands.
- Featured covers have one smooth shade, so author and title read on any picture. Audit: `notebook-home`.
- Sources and Studio headers, icons and first cards line up. Audit: `notebook-page`.
- Suggestions dissolve above the ask box instead of being cut flat, and clear up when you reach the end.
- Thin focus ring, neutral scrollbar, easier-to-read ask hint.

### 1.1.10
- Buttons shrink to 97% while pressed and ease back on release. Keyboard focus and reduced motion keep them still.

### 1.1.9
- *OLED black* panels pick up less colour from the page behind them: a faint warm or cool hint instead of a visible blue
  or orange cast. The glass picks are unchanged.

### 1.1.8
- Default look is the original **OLED black** again: near-black panels (96%) on every site. The glass looks are opt-in.
- Selectors end on a class, id or tag that Chromium can index instead of `:is(…)`. Same look; selector matching in a full
  restyle of a 4,200-element test page went from 4.0 to 0.6 ms.
- *T3 Code liquid glass*: about a third of the previous GPU cost (two colour passes, one blur instead of three, a simpler map).

### 1.1.7
- *Glass*: **Frosted obsidian** is the default again. A pick you made yourself in Stylus is kept.
- *Glass*: the refracting pick is now **T3 Code liquid glass**, the same lens as the *Liquid Glass Ultra* T3 theme,
  with a darker tint so white text stays readable over bright pages.
- The lens map is made of tiny PNG tiles instead of an SVG that Chromium redrew on every pass of every frame.

### 1.1.6
- *Glass* option: new pick **Liquid glass, refracting (Chromium)**, a real lens that bends and colour-splits what is
  behind menus and dialogs. The existing picks are unchanged.
- Glass edges: a faint top-left / bottom-right rim line in the clear modes.
- Dialog text fields are 40px with 8px 12px padding.

### 1.1.5
- New *Glass* option in Stylus (⚙): **Clear liquid glass** (default; see-through menus, dialogs and popovers that
  pick up colour from the page, with a subtle Apple-style specular edge), **Frosted obsidian**, or **Ultra clear
  (experimental)**. One number drives tint, blur, saturation and edge light, so no preprocessor is needed.
- Subtle directional liquid-glass rims across dialogs and menus.

Older history: `git log`.

## Instagram Obsidian

### 1.1.18
- Liking feels like Instagram again: the heart follows its own 95% press and pop. Ours stacked a second dip on it (down
  to 89%) and shrank the whole photo on a double tap. Audit: `instagram-post`.
- An opened post is near black. Instagram sets its blue-grey (33, 35, 40) inside each pop-up, which beat our colours.
- Pop-ups have a lit glass edge, and the stray frame around the whole page is gone.
- Both carousel arrows are the same dark glass, and the ones on highlights line up with the circles.
- Profile highlights sit on the page instead of in a menu box that crowded their rings.
- The comment box lines up with the icons above it.
- Darker: every grey surface drops a step closer to black, with no tint.
- Glossier: a brighter, tighter lit top edge on panels, menus, fields and buttons, and black below it. No added blur.

### 1.1.17
- Every press is now sized to the control: icons to 94%, buttons to 97%, rows and cards to 98.5%. Down in 100 ms, back in
  220 ms. Only the innermost control moves, and a click on the very edge still lands.
- The side menu has an edge and a soft shadow when it opens over a page. Black on black, it looked like a tear.
- Note bubbles in Messages stand out from the background.

### 1.1.16
- Buttons shrink to 97% while pressed and ease back on release. Keyboard focus and reduced motion keep them still.

### 1.1.15
- Floating Messages windows use a black conversation background, a neutral header and a fine outline. Blue outgoing messages keep their original color.

### 1.1.14
- Explore shows a single Search label and a continuous dark field at desktop and narrow widths. Typed queries leave room for the clear button.
- Search fields follow Instagram’s native height so they fit the Explore and Messages headers.

### 1.1.13
- *OLED black* panels pick up less colour from the page behind them: a faint warm or cool hint instead of a visible blue
  or orange cast. The glass picks are unchanged.

### 1.1.12
- Default look is the original **OLED black** again: near-black panels (96%) on every site. The glass looks are opt-in.
- Selectors end on a class, id or tag that Chromium can index instead of `:is(…)`. Same look; selector matching in a full
  restyle of a 4,200-element test page went from 8.5 to 3.6 ms.
- *T3 Code liquid glass*: about a third of the previous GPU cost (two colour passes, one blur instead of three, a simpler map).

### 1.1.11
- *Glass*: **Frosted obsidian** is the default again. A pick you made yourself in Stylus is kept.
- *Glass*: the refracting pick is now **T3 Code liquid glass**, the same lens as the *Liquid Glass Ultra* T3 theme,
  with a darker tint so white text stays readable over bright pages.
- The lens map is made of tiny PNG tiles instead of an SVG that Chromium redrew on every pass of every frame.

### 1.1.10
- *Glass* option: now available here too, including **Liquid glass, refracting (Chromium)**, a real lens that bends and colour-splits what is
  behind menus and dialogs. The existing picks are unchanged.
- Glass edges: a faint top-left / bottom-right rim line in the clear modes.
- Search and comment fields are 44px with 8px 16px padding.
