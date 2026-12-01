"""Static regression & integrity test suite for Obsidian UserCSS stylesheets."""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLES_DIR = ROOT / "styles"
sys.path.insert(0, str(ROOT / "scripts"))

from style_parser import parse_moz_document_sections, parse_userstyle_metadata  # noqa: E402
from validate_styles import validate_all  # noqa: E402


def read_style(filename: str) -> str:
    return (STYLES_DIR / filename).read_text(encoding="utf-8")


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


class StaticUiRegressionTests(unittest.TestCase):
    """Lock down specific visual regressions diagnosed & verified during development."""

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

    def test_gemini_lightbox_canvas_plus_menu_calendar_and_daily_brief(self) -> None:
        css = read_style("gemini-oled.user.css")
        # Fullscreen image/video lightbox panel must not be dimmed/blurred out by dialog backdrop-filter.
        self.assertIn(":not(.image-expansion-dialog-panel)", css)
        # Composer fade scrim must only target rich-textarea composers, not full-width-immersive Canvas previews.
        self.assertIn("input-container.input-gradient:has(rich-textarea):not(.full-width-immersive", css)
        # Upload (+) menu must stay opaque without nested-container corner crescent artifacts.
        self.assertRegex(
            css,
            r":is\(gem-menu,\s*\.mat-mdc-menu-panel,\s*\.mat-mdc-select-panel,\s*mat-bottom-sheet-container\)\s*\{[^}]*background-color:\s*#0b0b0b\s*!important;",
        )
        self.assertIn(".container:has(> gem-menu)", css)
        # Google Calendar inline header must clear pill border/background while preserving outer container sheen.
        self.assertRegex(
            css,
            r"action-card\.calendar-card\s+\.header\.link\s*\{[^}]*background:\s*transparent\s*!important;[^}]*box-shadow:\s*none\s*!important;",
        )
        # Daily Brief island canvas and footer must stay seamless #000.
        self.assertIn("declared-route-island-page div:has(h1)", css)
        self.assertIn("declared-route-island-page footer", css)

    def test_youtube_sortby_dropdown_and_shorts_obsidian(self) -> None:
        css = read_style("youtube-oled.user.css")
        self.assertRegex(
            css,
            r"tp-yt-paper-listbox\.yt-dropdown-menu\.yt-dropdown-menu\s*\{[^}]*background-color:\s*#0b0b0b\s*!important;",
        )
        self.assertRegex(
            css,
            r":is\(#shorts-cinematic-container,\s*ytd-reel-video-renderer #cinematic-container,\s*ytd-shorts #cinematics\)\s*\{[^}]*display:\s*none\s*!important;",
        )

    def test_instagram_dialog_textarea_focus_has_no_oval_ring(self) -> None:
        css = read_style("instagram-oled.user.css")
        self.assertIn('[role="dialog"] :is(button, a, [role="button"], [tabindex]):not(input, textarea):focus-visible', css)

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

        # Workspace UCI/domain badge should stay sharp & un-inverted on dark chip.
        self.assertRegex(css, r"header#gb\s+\.gb_rb\s*\{[^}]*filter:\s*none\s*!important;")
        # Rail hover pseudo-element artifact suppressed.
        self.assertIn(".Xa .V6.CL::after", css)
        # Toolbar Select focus, Settings Options blue link, Unsub modal, #talk_flyout & embedded Chat (oMuP2d).
        for marker in (".G-atb .T-I.T-Pm:focus-visible", ".r4 .alH", ".uW2Fw-bHo", "ul.aqdrmf-rymPhb.pa1Qpd", "body.oMuP2d"):
            self.assertIn(marker, css)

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
        # AI Mode composer opaque surface & bottom scrim + + button + SERP fade + dark tooltip + ogs iframe.
        self.assertRegex(css, r"\.G8GJkb\s*\{[^}]*background-color:\s*#0b0b0b\s*!important;")
        self.assertIn("button.uMMzHc:not(.vpw7Fc)", css)
        self.assertIn(":is(.iIXkZe, .LrrQLb)", css)
        self.assertIn("mark.b6AQX", css)
        self.assertIn(".LGKDTe.BQmez", css)
        self.assertIn('iframe[src*="ogs.google.com"]', css)


if __name__ == "__main__":
    unittest.main()
