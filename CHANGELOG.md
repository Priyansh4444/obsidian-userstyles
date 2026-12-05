# Changelog

Every user-visible change, newest first, per style. Measured invariants for each surface live in
[`audit/STATUS.md`](audit/STATUS.md); a change to a style is not done until its audits are re-run and pass
(`python3 audit/run.py`), which CI enforces.

## YouTube Obsidian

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

### 1.0.7
- Google Apps launcher and Account switcher popovers shared with Gmail, on the 4px grid.

## Gemini Obsidian

### 1.3.12
- Glassy OLED composer, Library and Images tiles, prompt toggle.

Older history: `git log`.
