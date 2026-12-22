#!/usr/bin/env python3
"""Write the shared motion block (press feedback and menu entrances) into every styles/*.user.css, or --check it.

CSS can't see how big a control is, so each document says which of its controls are small icons and which are wide
rows. One depth for all of them would be half a pixel on a 32px icon and a lurch on a 650px row.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path


STYLES = Path(__file__).resolve().parent.parent / "styles"

CONTROLS = [
    "button", 'input:is([type="button"], [type="submit"], [type="reset"], [type="image"])', '[role="button"]',
    '[role="tab"]', '[role="switch"]',
]
ROWS = ['[role="menuitem"]', '[role="menuitemradio"]', '[role="menuitemcheckbox"]', '[role="option"]']
# Tabs draw their underline with ::after, and it would jump.
OWN_AFTER = ['[role="tab"]']
STILL = [":disabled", "[disabled]", '[aria-disabled="true"]', "[contenteditable]", '[role="textbox"]']

# Per style: one dict per @-moz-document, in file order.
#   button / row / icon: selectors for that depth (they are also added to the pressable list)
#   still:               controls that must not move, e.g. invisible strips that cover a whole rail
#   keep:                (selector, transitions) the site already runs on a control and must not lose
#   own_after:           controls that already use their ::after
#   pop / fade:          menus that would otherwise appear with no transition. Fade where the site measures the box.
OGS = {"icon": [".gb_C"]}
SITES: dict[str, list[dict]] = {
    "calendar": [
        {
            "icon": [".pYTkkf-Bz112c-LgbsSe", ".wX4xVc-Bz112c-LgbsSe", ".DWWcKd-OomVLb-LgbsSe", ".gb_od", ".gb_C",
                     ".nUt0vb.sOjuj", ".nUt0vb.sVASAd", ".nUt0vb.dg8yV"],
            "row": [".nUt0vb.uQ1ixe", ".nUt0vb.H7Plud", ".GTG3wb"],
        },
        OGS,
    ],
    "chatgpt": [{
        "icon": ["button.size-token-button-composer", "button.HrETCzYy", r"nav.group\/sidebar-rail :is(a, button).sidebar-item",
                 'button.no-drag:is([data-testid="composer-plus-btn"], [aria-label="Add files and more"], [aria-label="Dictate"])'],
        "button": ["a.no-drag.cursor-interaction"],
        "row": [":is(a, button).sidebar-item"],
        "still": ['[data-initial-home-action="app-shell-sidebar:expand"]'],
        "own_after": [".no-drag", ".size-token-button-composer"],
        "pop": [("[data-radix-menu-content]",
                 "var(--radix-dropdown-menu-content-transform-origin, var(--radix-popper-transform-origin, center))"),
                ('[data-radix-popover-content][role="dialog"]',
                 "var(--radix-popover-content-transform-origin, var(--radix-popper-transform-origin, center))")],
    }],
    "gemini-notebook": [{
        "icon": [".mat-mdc-icon-button", ".nb-segmented-button-action", ".gb_C"],
        "row": [".project-button-card"],
    }],
    "gemini": [{
        "icon": [".mat-mdc-icon-button", "button.back-to-bottom-fab"],
        "button": [".side-nav-sparkle-button"],
        "row": [".mat-mdc-list-item", ".card-button", ".expandable-section-header"],
        "keep": [(".back-to-bottom-fab", "transform 200ms cubic-bezier(0.2, 0, 0, 1)")],
        "pop": [(".cdk-overlay-pane gem-menu:not(.mat-mdc-menu-panel gem-menu)", "center")],
    }],
    "gmail": [
        {
            "icon": [".aXw", ".pYTkkf-JX-I", ".VYBDae-JX-I", ".wX4xVc-JX-I", ".aT5-aOt-I", ".gb_C", ".gb_Oe", ".gb_od",
                     ".gb_gf", ".gb_cf", ".gb_df", ".FH", ".aAu", ".T-I-ax7", ".T-I-awG", ".pG", ".OB"],
            "button": [".T-I", ".J-Z-I"],
            "row": [".TO", ".CL", ".aAy", ".J-N"],
            "keep": [(".T-I-KE", "min-width 150ms cubic-bezier(0.4, 0, 0.2, 1)"),
                     (".TO", "margin 150ms cubic-bezier(0.4, 0, 0.2, 1), width 150ms cubic-bezier(0.4, 0, 0.2, 1)")],
            "pop": [(".J-M", "top center"), (".ZF-zT", "top center")],
        },
        OGS,
        {},
    ],
    "google": [
        {
            "icon": [".iXiiDe", ".gb_C", ".apFnFf", ".UTNPFf", ".F0b8D", ".FTsWP", ".uMMzHc", ".ONx74b", ".DEJred",
                     ".etxtjc", ".fzj3ad", ".vOY7J", ".f6oksb", ".WVNiId", ".Ouuoge", ".iTPLzd",
                     ".vDOt8c:not(.oy7Apc)", ":is(.bKxaof, .eGAasd, .cEme7d, .t1Pcf, .wVj4w, .G6mAve):not([role=\"menuitem\"])"],
            "button": [".leOxCd", ".X7DFsf", ".mXwfNd", "a.gb_A", "#pnnext"],
            "row": ['[role="button"].Jzkafd', ".dnXCYb"],
            "still": [".SbLVJc"],
            "pop": [('g-menu[role="menu"]', "top center")],
        },
        OGS,
    ],
    "instagram": [{
        "icon": ['[role="button"]:has(> svg, > div:only-child > svg:only-child, > div:only-child > div:only-child > svg, '
                 '> div:only-child > span:only-child > svg)',
                 'a[role="link"]:is([href="/"], [href="/reels/"], [href="/direct/inbox/"], [href="/explore/"], [href="#"]) > div',
                 "button._afxw"],
        "row": ['[role="button"]:has([title])'],
        # Instagram eases these itself (hover 105%, press 93-98%, then the heart pops); a second dip fights the like.
        # The last two are the photo and the comments, which are "buttons" only so a double tap can like them.
        "still": [".x1jplu5e", ".x51sbo7", ".xgwqcfx", ".xk4oym4", ".xpzwpp9", ".xvruv2t", ".x19kf12q", ".xd3so5o",
                  ".x11s1u7o", "._aagu", ".xggy1nq.x11njtxf.x1qjc9v5"],
    }],
    "youtube": [{
        "icon": ["button.yt-icon-button", "button.ytd-topbar-menu-button-renderer", ".ytSpecButtonShapeNextIconButton",
                 ".ytSpecButtonShapeNextIconOnlyDefault", ".ytSpecAvatarShapeButton", ".ytp-button:not(.ytp-chapter-title)",
                 ".ytmMuteButtonButton", ".ytmClosedCaptioningButtonButton"],
        "button": ["ytd-mini-guide-entry-renderer > a", "a.ytSpecButtonShapeNextHost"],
        "row": ["ytd-guide-entry-renderer > a", "yt-list-item-view-model", "ytd-menu-service-item-renderer"],
        "pop": [("tp-yt-iron-dropdown ytd-menu-popup-renderer,\n    tp-yt-iron-dropdown ytd-multi-page-menu-renderer,\n    "
                 "tp-yt-iron-dropdown yt-sheet-view-model",
                 "top center")],
        "fade": ["tp-yt-paper-dialog"],
        "own_after": [".ytp-button"],
        "keep": [(".ytp-expand-right-bottom-section-button", "transform 300ms ease"),
                 (".ytp-suggested-action-badge", "transform 200ms ease, width 200ms ease")],
    }],
}

DEPTH = {"icon": 0.94, "button": 0.97, "row": 0.985}


BASE = "scale 220ms cubic-bezier(0.23, 1, 0.32, 1)"
# --obs-keep is one extra transition for a control that needs it; the fallback names nothing and does nothing.
KEEP = "var(--obs-keep, --obs-none 0s) !important"


def lines(selectors: list[str], indent: str) -> str:
    return (",\n" + indent).join(selectors)


def block(site: dict) -> str:
    rows = ROWS + site.get("row", [])
    pressable = CONTROLS + rows + site.get("button", []) + site.get("icon", [])
    inner = pressable + ["input", "textarea", "[contenteditable]", '[role="textbox"]']
    still = f":not({', '.join(STILL + site.get('still', []))})"
    after = f":not({', '.join(OWN_AFTER + site.get('own_after', []))})"
    # Every rule is :where() plus the same :not(), so specificity ties and the later depth wins.
    out = [f"""  /* motion:start (generated by scripts/apply_motion.py) Controls dip while pressed and ease back on release. Small
     icons dip further than wide rows, so every press reads the same. `scale` leaves `transform` to the site. */
  @media (prefers-reduced-motion: no-preference) {{
    :where(
      {lines(pressable, "      ")}
    ){still} {{
      --obs-press: {DEPTH["button"]};
      --obs-keep: initial;
      transition: {BASE},
        background-color 150ms ease, border-color 150ms ease, color 150ms ease, box-shadow 150ms ease,
        opacity 150ms ease, border-radius 350ms cubic-bezier(0.27, 1.06, 0.18, 1), {KEEP};

      /* Only the innermost pressed control moves, and only for the pointer. */
      &:active:not(:focus-visible, :has(:is({", ".join(inner)}):active)) {{
        scale: var(--obs-press) !important;
        transition-duration: 100ms !important;

        /* Give back the edge that shrank away, so a click there still lands (unless the control clips its
           own overflow). It grows as the control shrinks, so it never makes a menu scroll. Site styles win. */
        @layer obsidian-hit-area {{
          position: relative;

          &{after}::after {{
            content: "";
            position: absolute;
            inset: 0;
            z-index: -1;
            scale: calc(1 / var(--obs-press));
            transition: scale 100ms cubic-bezier(0.23, 1, 0.32, 1);

            @starting-style {{
              scale: 1;
            }}
          }}
        }}
      }}
    }}

    /* Rows and cards: their highlight follows the pointer without a fade. */
    :where({", ".join(rows)}){still} {{
      --obs-press: {DEPTH["row"]};
      transition: {BASE}, opacity 150ms ease, {KEEP};
    }}
"""]
    if site.get("icon"):
        out.append(f"""
    :where(
      {lines(site["icon"], "      ")}
    ){still} {{
      --obs-press: {DEPTH["icon"]};
    }}
""")
    for selector, transitions in site.get("keep", []):
        out.append(f"""
    {selector} {{
      --obs-keep: {transitions};
    }}
""")
    for selector, origin in site.get("pop", []):
        out.append(f"""
    {selector} {{
      transform-origin: {origin};
      animation: obsidian-pop 160ms cubic-bezier(0.23, 1, 0.32, 1);
    }}
""")
    if site.get("fade"):
        out.append(f"""
    /* This site measures the open dialog to centre it, so it only fades. */
    {lines(site["fade"], "    ")} {{
      animation: obsidian-fade 160ms ease-out;
    }}
""")
    if site.get("pop"):
        out.append("""
    @keyframes obsidian-pop {
      from { opacity: 0; scale: 0.96; }
    }
""")
    if site.get("fade"):
        out.append("""
    @keyframes obsidian-fade {
      from { opacity: 0; }
    }
""")
    out.append("  }\n  /* motion:end */\n\n")
    return "".join(out)


OLD = re.compile(r"  /\* motion:start.*?/\* motion:end \*/\n\n", re.S)
HEAD = re.compile(r"(^@-moz-document .*\{\n)", re.M)


def apply(css: str, sites: list[dict]) -> str:
    css = OLD.sub("", css)
    parts = HEAD.split(css)
    heads = len(parts) // 2
    if heads != len(sites):
        raise SystemExit(f"{heads} documents but {len(sites)} motion entries")
    out = [parts[0]]
    for i, site in enumerate(sites):
        out += [parts[2 * i + 1], block(site), parts[2 * i + 2]]
    return "".join(out)


def main() -> int:
    stale = []
    for name, sites in SITES.items():
        path = STYLES / f"{name}-oled.user.css"
        css = path.read_text()
        new = apply(css, sites)
        if new != css:
            stale.append(path.name)
            if "--check" not in sys.argv:
                path.write_text(new)
    if "--check" in sys.argv and stale:
        print("FAIL: run scripts/apply_motion.py for", ", ".join(stale), file=sys.stderr)
        return 1
    print("motion:", "up to date" if not stale else "wrote " + ", ".join(stale))
    return 0


if __name__ == "__main__":
    sys.exit(main())
