# Changelog

Every user-visible change, newest first, per style. Measured invariants for each surface live in
[`audit/STATUS.md`](audit/STATUS.md); a change to a style is not done until its audits are re-run and pass
(`python3 audit/run.py`), which CI enforces.

## YouTube Obsidian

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

### 1.1.9
- New *Glass* option in Stylus (⚙): **Clear liquid glass** (default; see-through menus, dialogs and popovers that
  pick up colour from the page, with a subtle Apple-style specular edge), **Frosted obsidian**, or **Ultra clear
  (experimental)**. One number drives tint, blur, saturation and edge light, so no preprocessor is needed.
- Subtle directional liquid-glass rims across menus and dialogs.

## Gemini Notebook Obsidian

### 1.1.5
- New *Glass* option in Stylus (⚙): **Clear liquid glass** (default; see-through menus, dialogs and popovers that
  pick up colour from the page, with a subtle Apple-style specular edge), **Frosted obsidian**, or **Ultra clear
  (experimental)**. One number drives tint, blur, saturation and edge light, so no preprocessor is needed.
- Subtle directional liquid-glass rims across dialogs and menus.

Older history: `git log`.
