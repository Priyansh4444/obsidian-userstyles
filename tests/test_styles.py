"""Static regression & integrity test suite for Obsidian UserCSS stylesheets."""

from __future__ import annotations

import base64
import json
import re
import struct
import subprocess
import sys
import unittest
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLES_DIR = ROOT / "styles"
sys.path.insert(0, str(ROOT / "scripts"))

from style_parser import parse_moz_document_sections, parse_userstyle_metadata  # noqa: E402
from validate_styles import (  # noqa: E402
    ACTIVE_BACKDROP_RE,
    ATTR_SUBSTRING_RE,
    DESCENDANT_SELECTION_RE,
    MAX_BACKDROP_FILTERS_PER_STYLE,
    UNANCHORED_HAS_RE,
    iter_selector_lists,
    strip_comments_and_strings,
    validate_all,
)


def read_style(filename: str) -> str:
    return (STYLES_DIR / filename).read_text(encoding="utf-8")


def decls(css: str, *selectors: str) -> str:
    """Declarations of every rule whose selector list ends entries on all of these (however the list is written)."""
    out = []
    for prelude, body in re.findall(r"([^{};]+)\{([^{}]*)\}", css):
        if all(re.search(re.escape(sel) + r"(?::not\([#.]?_\))*\s*(?:,|$)", prelude.rstrip()) for sel in selectors):
            out.append(body)
    return "\n".join(out)


class StyleParserUnitTests(unittest.TestCase):
    def test_handles_quantifier_braces_in_moz_regexp(self) -> None:
        sample = (
            "/* ==UserStyle==\n@name Test\n@namespace github.com/Priyansh4444/oled-userstyles\n"
            "@version 1.0.0\n@description Test style\n==/UserStyle== */\n"
            '@-moz-document regexp("https://www\\\\.google\\\\.[a-z]{2}/search.*") {\n'
            "  body { background: #000; }\n"
            "}\n"
        )
        secs = parse_moz_document_sections(sample)
        self.assertEqual(len(secs), 1)
        self.assertEqual(secs[0].targets["regexps"], [r"https://www\.google\.[a-z]{2}/search.*"])
        self.assertIn("background: #000;", secs[0].body)

    def test_rejects_unbalanced_brace_and_unclosed_comment(self) -> None:
        bad_brace = '@-moz-document domain("example.com") { body { color: #fff; }'
        with self.assertRaises(ValueError):
            parse_moz_document_sections(bad_brace)

        bad_cmt = '@-moz-document domain("example.com") { /* oops }'
        with self.assertRaises(ValueError):
            parse_moz_document_sections(bad_cmt)


class StyleSuiteValidationTests(unittest.TestCase):
    def test_all_styles_and_bundle_validate_cleanly(self) -> None:
        errors = validate_all(check_bundle=True)
        self.assertEqual(errors, [])

    def test_stylus_bundle_contains_all_eight_styles_matching_versions(self) -> None:
        bundle = json.loads((ROOT / "stylus-oled-import.json").read_text(encoding="utf-8"))
        self.assertEqual(len(bundle), 8)
        by_name = {item["name"]: item for item in bundle}
        for path in sorted(STYLES_DIR.glob("*.user.css")):
            meta = parse_userstyle_metadata(path.read_text(encoding="utf-8"))
            self.assertIn(meta["name"], by_name)
            self.assertEqual(by_name[meta["name"]]["usercssData"]["version"], meta["version"])
            self.assertTrue(by_name[meta["name"]]["sections"])

    def test_glass_option_drives_every_floating_surface(self) -> None:
        """The Stylus "Glass" option (clear / frosted / ultra clear) is one number; every section derives from it."""
        for path in sorted(STYLES_DIR.glob("*.user.css")):
            css = path.read_text(encoding="utf-8")
            if "var(--obs-float-tint)" not in css and "var(--obs-list-tint)" not in css:
                continue
            with self.subTest(style=path.name):
                self.assertRegex(css, r'@var\s+select obsidian-glass "Glass" \{"OLED black, original\*": "0", "T3 Code liquid glass, refracting \(Chromium\)": "2", "Clear glass": "1", "Ultra clear \(experimental\)": "1\.35"\}')
                sections = parse_moz_document_sections(css)
                for sec in sections:
                    if "--obs-" in sec.body.replace("--obs-g:", ""):
                        self.assertIn("--obs-g: var(--obsidian-glass, 0);", sec.body)
                # No floating surface keeps a hard-coded frosted tint or blur once it uses the option.
                self.assertNotIn("rgb(6 6 6 / 0.5)", css)
                self.assertNotIn("blur(6px) saturate(1.9)", css)


class StaticUiRegressionTests(unittest.TestCase):
    """Lock down specific visual regressions diagnosed & verified during development."""

    def test_motion_blocks_match_their_generator(self) -> None:
        result = subprocess.run(
            [sys.executable, str(STYLES_DIR.parent / "scripts" / "apply_motion.py"), "--check"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_motion_is_shared_by_every_document(self) -> None:
        for path in sorted(STYLES_DIR.glob("*.user.css")):
            for section in parse_moz_document_sections(path.read_text()):
                with self.subTest(style=path.name, targets=section.targets):
                    block = section.body.split("/* motion:start", 1)[1].split("/* motion:end */", 1)[0]
                    self.assertIn("prefers-reduced-motion: no-preference", block)
                    self.assertIn(":active:not(:focus-visible", block)
                    self.assertIn(":disabled", block)
                    self.assertIn('[aria-disabled="true"]', block)
                    # Three depths, so an icon and a full-width row move by about the same distance.
                    self.assertEqual(set(re.findall(r"--obs-press: ([\d.]+)", block)) - {"0.94", "0.97", "0.985"}, set())
                    # The site keeps `transform` for its own layout.
                    self.assertNotRegex(block, r"[\s;{]transform:")

    def test_shared_google_workspace_popovers_are_order_independent(self) -> None:
        gmail = parse_moz_document_sections(read_style("gmail-oled.user.css"))[1]
        calendar = parse_moz_document_sections(read_style("calendar-oled.user.css"))[1]
        self.assertEqual(gmail.targets, calendar.targets)
        self.assertEqual(gmail.body, calendar.body)

    def test_chatgpt_code_block_border_and_padding(self) -> None:
        css = read_style("chatgpt-oled.user.css")
        self.assertIn('[data-code-block="true"]', css)
        # Real perimeter border instead of inset box-shadow painted over by opaque header.
        self.assertRegex(
            css,
            r'\[data-code-block="true"\]\s*\{[^}]*border:\s*1px solid rgb\(255 255 255 / 0\.09\)\s*!important;'
            r"[^}]*box-shadow:\s*none\s*!important;[^}]*overflow:\s*hidden\s*!important;",
        )
        # Compact header & symmetric code body padding without .min-h-24 extra bottom blank space.
        self.assertRegex(css, r'\[data-code-block="true"\]\s+\.min-h-24\s*\{[^}]*min-height:\s*0\s*!important;')
        self.assertIn('[data-code-block="true"] .cm-content', css)
        # CodeMirror code blocks must keep Iosevka Fixed while UI & prose use Google Sans.
        self.assertRegex(css, r":is\([^)]*\.cm-content[^)]*\)\s*\{[^}]*Iosevka Fixed")
        self.assertRegex(css, r":root\s*\{[^}]*font-family:\s*\"Google Sans\"")
        self.assertRegex(css, r"html,\s*body,\s*button,\s*input,\s*select,\s*textarea,\s*\.font-sans\s*\{[^}]*Google Sans")

    def test_gemini_chat_shares_agent_blue_with_long_message_fade(self) -> None:
        css = read_style("gemini-oled.user.css")
        bubble = ".user-query-bubble-with-background"
        shared = decls(css, bubble, '[data-testid="user-prompt-bubble"]')
        self.assertIn("background-color: var(--obs-prompt-blue)", shared)
        self.assertIn("var(--obs-prompt-blue)", decls(css, bubble + " .luminous-expand-fade"))

    def test_gemini_lightbox_canvas_plus_menu_calendar_and_daily_brief(self) -> None:
        css = read_style("gemini-oled.user.css")
        # Fullscreen image/video lightbox panel must not be dimmed/blurred out by dialog backdrop-filter.
        self.assertIn(":not(.image-expansion-dialog-panel)", css)
        # Composer fade scrim must only target rich-textarea composers, not full-width-immersive Canvas previews.
        self.assertIn("input-container.input-gradient:has(rich-textarea):not(.full-width-immersive", css)
        # Upload (+) menu must stay opaque without nested-container corner crescent artifacts.
        menu = decls(css, "gem-menu", ".mat-mdc-menu-panel", ".mat-mdc-select-panel", "mat-bottom-sheet-container")
        self.assertIn("background-color: var(--obs-float-tint) !important;", menu)
        self.assertIn("backdrop-filter: var(--obs-float-filter)", menu)
        self.assertIn(".container:has(> gem-menu)", css)
        # Collapsed rail must not clip 32px active icons; Images blue ambient glow hidden; prompt toggle pill compact 32x24.
        self.assertIn("bard-sidenav:not(.collapsed) gem-nav-list-item", css)
        self.assertRegex(css, r"discovery-images-page\.show-lm-background::before\s*\{[^}]*background-image:\s*none")
        self.assertRegex(css, r"discovery-images-page image-card \.image-card > img\s*\{[^}]*transform:\s*none\s*!important;[^}]*transition-property:\s*none")
        self.assertRegex(
            css,
            r"\.luminous-toggle-container\s+\.luminous-toggle-pill\s*\{[^}]*width:\s*32px\s*!important;[^}]*height:\s*24px\s*!important;",
        )
        self.assertRegex(
            css,
            r"input-companion-chip\s+button\s*\{[^}]*height:\s*32px\s*!important;",
        )
        # Google Calendar inline header must clear pill border/background while preserving outer container sheen.
        self.assertRegex(
            css,
            r"action-card\.calendar-card\s+\.header\.link\s*\{[^}]*background:\s*transparent\s*!important;[^}]*box-shadow:\s*none\s*!important;",
        )
        # Daily Brief / Library island canvas, header slab, and padding must stay seamless #000 with breathing room.
        self.assertIn("declared-route-island-page header", css)
        self.assertIn("declared-route-island-page div:has(h1)", css)
        self.assertIn("declared-route-island-page footer", css)
        self.assertIn("> div > div > div > div:has(> div > div > div > h1)", css)
        self.assertRegex(css, r"padding-block:\s*44px 104px\s*!important;")

    def test_youtube_sortby_dropdown_and_shorts_obsidian(self) -> None:
        css = read_style("youtube-oled.user.css")
        # Bell / ⋮ popup menus: 4px panel inset, rows give it back so icons stay at x16.
        self.assertRegex(css, r"ytd-menu-popup-renderer tp-yt-paper-listbox\.ytd-menu-popup-renderer\s*\{\s*padding:\s*4px\s*!important;")
        self.assertRegex(css, r"tp-yt-paper-item\s*\{\s*padding-inline:\s*12px\s*!important;")
        # Confirm dialogs: 24px insets and a light confirm pill (the button is #confirm-button, an id).
        self.assertRegex(css, r"\.buttons\.yt-confirm-dialog-renderer\s*\{\s*padding:\s*0 24px 24px\s*!important;")
        self.assertRegex(css, r"yt-button-renderer#confirm-button button\s*\{[^}]*background-color:\s*#f1f1f1\s*!important;")
        self.assertRegex(
            css,
            r"tp-yt-paper-listbox\.yt-dropdown-menu\.yt-dropdown-menu\s*\{[^}]*background-color:\s*#060606\s*!important;",
        )
        self.assertIn("display: none !important;", decls(css, "#shorts-cinematic-container"))
        self.assertRegex(css, r"ytd-reel-video-renderer #cinematic-container, ytd-shorts #cinematics\)\s*\{[^}]*display:\s*none\s*!important;")
        # Empty suggestions container must stay hidden so no 8px empty lip peeks below the search field.
        self.assertIn(".ytSearchboxComponentSuggestionsContainer:not(:has(.ytSuggestionComponentSuggestion))", css)
        # Focused unified search bar, thumbnail corner clipping, 3-dot sheet padding, and queue panel obsidian tokens.
        self.assertIn(".ytSearchboxComponentInputWrapperIsFocused", css)
        for sel in (".ytThumbnailViewModelCinematic", "ytd-playlist-custom-thumbnail-renderer[watch-feed-thumbnail]"):
            self.assertRegex(decls(css, sel), r"border-radius:\s*12px\s*!important;[^}]*overflow:\s*hidden\s*!important;")
        self.assertIn("yt-list-view-model", css)
        self.assertIn("--yt-active-playlist-panel-background-color: #0b0b0b !important;", css)
        self.assertRegex(
            css,
            r"\.ytSearchboxComponentHostIsFocused\.ytSearchboxComponentHostUnified\s*\{[^}]*margin-top:\s*4px\s*!important;",
        )
        self.assertNotRegex(
            css,
            r"\.ytSearchboxComponentHostIsFocused\.ytSearchboxComponentHostUnified\s*\{[^}]*\b(?:max-)?height\s*:",
        )
        # Suggestion rows share the field's icon (x16) and text (x44) columns.
        self.assertRegex(css, r"\.ytSuggestionComponentSuggestion\s*\{[^}]*padding-left:\s*12px")
        self.assertRegex(css, r"\.ytSuggestionComponentIcon\s*\{[^}]*margin-right:\s*4px")
        # Narrow windows: query stays one line (no clipped wrap) and the icon-only search button stays light.
        self.assertRegex(css, r"textarea\.ytSearchboxComponentInput\s*\{[^}]*white-space:\s*pre\s*!important")
        self.assertIn("color: #eaeaea", decls(css, ".ytSearchboxComponentActions .ytSpecButtonShapeNextHost", ".ytSearchboxComponentActions .yt-spec-button-shape-next"))
        self.assertRegex(
            css,
            r"\.ytSearchboxComponentActions\s*\{[^}]*padding:\s*4px\s*!important;",
        )
        self.assertRegex(
            css,
            r"html\[dark\] #voice-search-button\s*\{[^}]*background-color:\s*transparent\s*!important;\s*border-radius:\s*12px\s*!important;",
        )

    def test_instagram_dialog_textarea_focus_has_no_oval_ring(self) -> None:
        css = read_style("instagram-oled.user.css")
        self.assertIn("outline", decls(css, '[role="dialog"] [tabindex]:not(input, textarea):focus-visible'))

    def test_readme_and_docs_reference_existing_styles_and_assets(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        install = (ROOT / "docs" / "INSTALL.md").read_text(encoding="utf-8")
        for path in sorted(STYLES_DIR.glob("*.user.css")):
            meta = parse_userstyle_metadata(path.read_text(encoding="utf-8"))
            rel = f"styles/{path.name}"
            self.assertIn(rel, readme)
            self.assertIn(rel, install)
            self.assertIn(meta["version"], readme)
        for thumb in re.findall(r"assets/thumbnails/[a-z0-9-]+\.jpg", readme):
            self.assertTrue((ROOT / thumb).is_file(), f"Missing thumbnail {thumb}")

    def test_gmail_chat_frames_workspace_badge_and_controls(self) -> None:
        css = read_style("gmail-oled.user.css")
        secs = parse_moz_document_sections(css)
        self.assertEqual(len(secs), 3)
        chat_re = re.compile(secs[2].targets["regexps"][0])
        self.assertRegex("https://chat.google.com/u/0/frame?shell=6", chat_re)
        self.assertRegex("https://chat.google.com/u/1/frame?shell=6&pt=15", chat_re)

        # Status flyout on the 4px grid: one 20px icon slot (labels x48), 48px one-line rows, dividers at the content inset.
        chat = secs[2].body
        self.assertRegex(chat, r"\.aqdrmf-rymPhb-KkROqb\s*\{[^}]*width:\s*20px\s*!important;[^}]*margin-inline:\s*0 12px")
        self.assertRegex(chat, r"li\.aqdrmf-rymPhb-ibnC6b:not\(:has\(\.aqdrmf-rymPhb-L8ivfd-fmcmS\)\)\s*\{[^}]*height:\s*48px")
        self.assertIn("path:not([fill])", chat)
        # Gemini side panel menu: headers/dividers share the rows' 24px content column.
        self.assertRegex(css, r"\.zH5Xdc hr\.S8AfMc\s*\{[^}]*margin-inline:\s*24px")
        # Suggestion chips (listbox only, never the composer's popup menus): 8px gaps, 12px padding and icon gap.
        self.assertNotIn("ul.aqdrmf-Kf:not(.GvMjsb)", css)
        self.assertRegex(css, r'ul\.aqdrmf-Kf\[role="listbox"\]:not\(\.GvMjsb\) > li\.aqdrmf-Kf-J8\s*\{[^}]*padding-inline:\s*12px')

        # Workspace UCI/domain badge should stay sharp & un-inverted on dark chip.
        self.assertRegex(css, r"header#gb(?::not\(\.gb_K\))?\s+\.gb_rb\s*\{[^}]*filter:\s*none\s*!important;")
        # Rail hover pseudo-element artifact suppressed.
        self.assertIn(".Xa .V6.CL::after", css)
        # Toolbar Select focus, Settings Options blue link, Unsub modal, #talk_flyout & embedded Chat (oMuP2d).
        for marker in (".G-atb .T-I.T-Pm:focus-visible", ".r4 .alH", ".uW2Fw-bHo", "ul.aqdrmf-rymPhb.pa1Qpd", "body.oMuP2d"):
            self.assertIn(marker, css)
        # Inbox list chip (.ar.as .at) and unified thread header pill (.ahR::after) must not split borders.
        self.assertRegex(
            css,
            r"body\.aAU \.ar\.as \.at:is\([^\)]*\)[^{]*\{[^}]*border-radius:\s*6px\s*!important;",
        )
        self.assertRegex(
            css,
            r"body\.aAU \.ahR:has\([^\n]+\)::after\s*\{[^}]*border-radius:\s*6px;",
        )
        # Support menu (?) and Chat #talk_flyout follow 4px grid without item highlight bleed.
        self.assertRegex(
            css,
            r'body\.aAU div\.t9\[role="menu"\]\s*\{[^}]*border-radius:\s*12px\s*!important;\s*padding:\s*4px\s*!important;',
        )
        self.assertNotIn(".aqdrmf-rymPhb-ibnC6b-OWXEXe-hXIJHe", css)
        self.assertIn("html:has(> body.oMuP2d):not(:has(ul.aqdrmf-rymPhb.pa1Qpd))", css)
        self.assertIn("body.aAU iframe#talk_flyout", css)
        # Google Apps & Account launchers (ogs.google.com) use unified 12px host + panel on 4px grid.
        for marker in (
            'iframe[src*="ogs.google.com"]:is([src*="/widget/app"], [src*="/widget/account"])',
            "body.EIlDfe:has(.EHzcec) .qWuU9c",
            "body.EIlDfe:has(.Lvwayc) .UFjXSc",
            ".Lvwayc .sZ3gbf .N2ncR",
            ".EHzcec .LVal7b:not(:has(li))",
            "grid-template-columns: repeat(3, minmax(0, 1fr))",
        ):
            self.assertIn(marker, css)

    def test_notebooklm_callout_and_scroll_fab(self) -> None:
        css = read_style("gemini-notebook-oled.user.css")
        # Studio notice banner must clear the native purple-blue linear-gradient.
        self.assertRegex(
            css,
            r"\.artifact-callout\s*\{[^}]*background-color:\s*#0b0b0b\s*!important;[^}]*background-image:\s*var\(--oled-sheen\)\s*!important;",
        )
        self.assertIn("button.jump-to-bottom-button", css)

    def test_google_search_theme_gating_domains_and_aimode_polish(self) -> None:
        css = read_style("google-oled.user.css")
        secs = parse_moz_document_sections(css)
        self.assertEqual(len(secs), 2)

        search_re = re.compile(secs[0].targets["regexps"][0])
        for ok_url in (
            "https://www.google.com/",
            "https://www.google.com/?zx=123",
            "https://www.google.com/search?q=dimm",
            "https://www.google.com/search?q=dimm&udm=50",
            "https://www.google.co.uk/webhp",
            "https://www.google.co.in/search?q=test",
        ):
            self.assertRegex(ok_url, search_re)
        for skip_url in ("https://mail.google.com/mail/u/0/", "https://www.google.com/maps"):
            self.assertNotRegex(skip_url, search_re)

        # Never force dark theme globally when data-dt != "1".
        self.assertIn('html:has(> body[data-dt="1"])', css)
        # Both homepage and autocomplete dropdown Google Search / I'm Feeling Lucky buttons must be dark glass.
        self.assertRegex(css, r"\.eemHY,\s*\.T14B5e\)\s+input:is\(\.gNO89b")
        # AI Mode composer glassy OLED surface & compact + ghost icon + comparison table card + citation stacks + ogs alignment.
        self.assertRegex(css, r"\.G8GJkb\s*\{[^}]*background-color:\s*rgb\(7 7 7 / 0\.88\)\s*!important;")
        self.assertIn("button.uMMzHc:not(.vpw7Fc, .u7hiGb)", css)
        self.assertIn('button.uMMzHc[aria-label*="Add files"]', css)
        # + glyph wrapper (.wilSz, 36px) and .A918Hf (34.5px) pinned to 32px so +, mic and Send share one centre line.
        self.assertRegex(css, r"\.A918Hf > div\s*\{[^}]*height:\s*32px\s*!important;")
        self.assertRegex(css, r"button\.uMMzHc\.vpw7Fc\[aria-label=\"Microphone\"\]\s*\{[^}]*width:\s*32px\s*!important;[^}]*height:\s*32px")
        self.assertIn(".tcA7pd > div:not(.Z3UdVc):has(button.u7hiGb)", css)
        self.assertRegex(css, r"\.CEpIFc\[animating-caret\]::after\s*\{[^}]*animation:\s*blinkCaret")
        # Loading glow: every conic sweep is the same white sheen (no blue/red/yellow/green).
        self.assertRegex(css, r":is\(\.woYZkf, \.Cdaq3d\) \.wrqyud:nth-child\(n\),\s*body\[data-dt=\"1\"\] \.HECelc:nth-child\(n\)\s*\{[^}]*conic-gradient\([^}]*rgb\(255 255 255 / 0\.5\)")
        self.assertIn(".SoTdyb:has(> table.nOQsj)", css)
        self.assertIn("background: transparent !important;", decls(css, *(f'{c}:not([role="menuitem"])' for c in (".bKxaof", ".eGAasd", ".cEme7d", ".t1Pcf", ".wVj4w"))))
        # The history menu's Share row reuses .eGAasd; it must not be squeezed into a 32px icon box.
        self.assertNotRegex(css, r":is\(\.bKxaof,\s*\.eGAasd,\s*\.cEme7d,\s*\.t1Pcf,\s*\.wVj4w\)\s*\{")
        self.assertIn("body[data-dt=\"1\"] .KmyaV", css)
        self.assertTrue(decls(css, ".AgWCw", ".bXx1Ed"))
        self.assertTrue(decls(css, ".iIXkZe", ".LrrQLb"))
        self.assertIn("mark.b6AQX", css)
        self.assertIn(".LGKDTe.BQmez", css)
        self.assertIn('iframe[src*="ogs.google.com"]:is([src*="/widget/app"], [src*="/widget/account"])', css)
        self.assertIn("body.EIlDfe:has(.EHzcec) .qWuU9c", css)
        self.assertIn("body.EIlDfe:has(.Lvwayc) .UFjXSc", css)
        self.assertIn(".EHzcec .LVal7b:not(:has(li))", css)
        self.assertRegex(css, r"\.EHzcec\s+\.kejiBe\s*\{[^}]*margin:\s*0\s*!important;")
        self.assertRegex(
            css,
            r'html:has\(> body\[data-dt="1"\]\) body\[data-dt="1"\] \.N4Jf1d\s*\{[^}]*border-radius:\s*8px\s*!important;[^}]*transition:\s*none\s*!important;',
        )
        self.assertIn('body[data-dt="1"] .U0Yrcf', css)
        self.assertIn(".Lrx7Fc", css)
        self.assertIn('body[data-dt="1"] textarea:is(.e3RQ5d, .ITIRGe):focus-visible', css)
        self.assertRegex(
            css,
            r'body\[data-dt="1"\] \.u987h\.cp7uzb\s*\{[^}]*rgb\(255 255 255 / 0\.055\)',
        )

    def test_instagram_popups_beat_inline_tokens_and_leave_likes_alone(self):
        ig = (STYLES_DIR / "instagram-oled.user.css").read_text()
        # Instagram writes its blue-grey tokens in the pop-up wrapper's style attribute; only !important beats those.
        block = re.search(r'\[style\*="--fds-black:"\]:not\(\.__fb-light-mode\) \{([^}]*)\}', ig).group(1)
        tokens = [line for line in block.split(";") if "--" in line]
        self.assertGreater(len(tokens), 40)
        self.assertTrue(all("!important" in line for line in tokens))
        # The heart, the photo and the comments keep Instagram's own motion.
        motion = ig[ig.index("motion:start"):ig.index("motion:end")]
        for still in (".x1jplu5e", "._aagu", ".xggy1nq.x11njtxf.x1qjc9v5"):
            self.assertIn(still, motion)

    def test_obsidian_unified_inputs_and_dark_highlights(self) -> None:
        ig = read_style("instagram-oled.user.css")
        self.assertIn('input[aria-label="Search input"]', ig)
        self.assertIn('input[placeholder*="comment" i]', ig)
        self.assertIn('[role="textbox"][contenteditable="true"]', ig)
        self.assertIn("--comment-background: #101010 !important;", ig)

        cal = read_style("calendar-oled.user.css")
        self.assertIn("body.DO879e.CcsDpe .Fgl6fe-fmcmS-yrriRe", cal)
        self.assertIn(".J09ahd.TanRXd:has(.Fgl6fe-fmcmS-yrriRe)", cal)
        self.assertIn(".Fgl6fe-fmcmS-BdhkG-ksKsZd", cal)
        self.assertIn('iframe[src*="ogs.google.com"]:is([src*="/widget/app"], [src*="/widget/account"])', cal)
        chips = re.search(r"\.GTG3wb[^{}]*\[data-eventchip\]:not\(\.vEJ0bc\)[^{}]*\{[^}]*background-color:\s*#0e0e0e\s*!important;", cal)
        self.assertIsNotNone(chips)

        gmail = read_style("gmail-oled.user.css")
        self.assertIn("form#aso_search_form_anchor#aso_search_form_anchor", gmail)
        self.assertRegex(
            gmail,
            r'form#aso_search_form_anchor input\[name="q"\]\s*\{[^}]*color:\s*#f0f0f0\s*!important;',
        )
        self.assertNotIn("border-radius: 12px 12px 0 0", gmail)
        self.assertNotIn("border-left-color: #fff", gmail)
        self.assertTrue(decls(gmail, "body.aAU .gssb_c .asor", "body.aAU .gssb_c .gsoi"))
        self.assertIn("body.aAU .gssb_c .gssb_i > td.gssb_a", gmail)
        self.assertIn("body.aAU .gssb_c .gsas_c > table", gmail)
        self.assertTrue(decls(gmail, ".QlRAxe", ".YfAtle", ".kMEVYd"))
        self.assertIn("body.aAU .aDG", gmail)
        self.assertIn(".JLWipf.MxbzUd.Wruybe", gmail)
        self.assertIn(".St7Oof", gmail)

        nb = read_style("gemini-notebook-oled.user.css")
        self.assertIn("body.dark-theme .chat-panel-bottom-fade", nb)
        self.assertRegex(
            nb,
            r"body\.dark-theme \.input-group\s*\{[^}]*border-radius:\s*12px\s*!important;[^}]*background-color:\s*#0d0d0d\s*!important;",
        )

        gem = read_style("gemini-oled.user.css")
        self.assertRegex(
            gem,
            r"body\.dark-theme input-area-v2\s*\{[^}]*border-radius:\s*12px\s*!important;[^}]*background-color:\s*#070707\s*!important;",
        )

        gpt = read_style("chatgpt-oled.user.css")
        self.assertRegex(
            gpt,
            r":root:is\(\.dark,\s*\[data-theme=\"dark\"\]\) \[data-composer-body\]\s*\{[^}]*border-radius:\s*12px\s*!important;",
        )


class StaticPerformanceTests(unittest.TestCase):
    """Guard against selector and compositor bottlenecks across all stylesheets."""

    def test_no_universal_star_descendant_selection_or_unanchored_has(self) -> None:
        for path in sorted(STYLES_DIR.glob("*.user.css")):
            text = path.read_text(encoding="utf-8")
            secs = parse_moz_document_sections(text)
            bf_count = 0
            for sec in secs:
                skel = strip_comments_and_strings(sec.body)
                bf_count += len(ACTIVE_BACKDROP_RE.findall(skel))
                for sel in iter_selector_lists(skel):
                    sel_clean = ATTR_SUBSTRING_RE.sub("ATTR_SUB=", sel)
                    self.assertNotIn("*", sel_clean, f"{path.name}: universal '*' in {sel!r}")
                    self.assertIsNone(DESCENDANT_SELECTION_RE.search(sel), f"{path.name}: universal ::selection in {sel!r}")
                    self.assertIsNone(UNANCHORED_HAS_RE.search(sel), f"{path.name}: unanchored :has() in {sel!r}")
            self.assertLessEqual(bf_count, MAX_BACKDROP_FILTERS_PER_STYLE, f"{path.name}: too many backdrop-filters ({bf_count})")

    def test_no_unbounded_substring_scans_on_large_youtube_dom(self) -> None:
        yt = strip_comments_and_strings(read_style("youtube-oled.user.css"))
        self.assertIsNone(ATTR_SUBSTRING_RE.search(yt), "youtube-oled.user.css must avoid attribute substring '*=' scans")

    def test_generated_glass_lens_is_current(self) -> None:
        import apply_lens

        for path in sorted((ROOT / "styles").glob("*.user.css")):
            self.assertEqual(apply_lens.apply(path.read_text()), path.read_text(), f"{path.name}: run scripts/apply_lens.py")

    def test_selectors_end_on_something_chromium_can_index(self) -> None:
        import split_subjects

        self.assertEqual(split_subjects.specificity("td.Ap:not(#x, .y):hover::before"), (1, 2, 2))
        self.assertEqual(split_subjects.split_selector("x :is(.a, b.c)"), ["x .a:not(_)", "x b.c"])
        for path in sorted(STYLES_DIR.glob("*.user.css")):
            css = path.read_text()
            self.assertEqual(split_subjects.apply(css), css, f"{path.name}: run scripts/split_subjects.py")

    def test_lens_map_stays_cheap(self) -> None:
        """Chromium re-sends and redraws a filter's images on every frame: no SVG maps, no large PNGs."""
        import glass_lens

        css = urllib.parse.unquote(glass_lens.css(**glass_lens.ULTRA_MENU))
        self.assertNotIn("href='data:image/svg+xml", css)
        for data in re.findall(r"base64,([A-Za-z0-9+/=]+)", css):
            w, h = struct.unpack(">II", base64.b64decode(data)[16:24])
            self.assertLessEqual(w * h, 1024)

    def test_tooltips_and_stationary_composers_skip_backdrop_blur(self) -> None:
        for path in sorted(STYLES_DIR.glob("*.user.css")):
            text = path.read_text(encoding="utf-8")
            for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", strip_comments_and_strings(text)):
                sel, decls = m.group(1), m.group(2)
                if any(tok in sel for tok in ("tooltip", "input-area-v2", ".input-group", "scroll-to-bottom-button")):
                    self.assertIsNone(ACTIVE_BACKDROP_RE.search(decls), f"{path.name}: avoid backdrop-filter on {sel.strip()!r}")


if __name__ == "__main__":
    unittest.main()
