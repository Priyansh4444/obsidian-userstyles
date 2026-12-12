"""Smooth liquid glass lens for backdrop-filter, one self-contained SVG filter.

The displacement map has red = horizontal shift, green = vertical shift, 128 = none. Two parts add up: a steep bezel
on each edge, always B real px wide, and a gentle dome across the middle.

Chromium keeps nothing between uses inside a filter: whatever feeds a displacement pass is computed again for every
pass, every frame, and images are re-sent each time. So the graph is as small as the look allows:
  - the map is one feMerge of five tiny PNGs (an SVG map costs about 25 ms of CPU per pass for eight menus);
  - the softening blur is a CSS blur() in front, which runs once and not once per pass;
  - two colour passes, not three: red bends least, blue most, and green is half of each.
Each bezel is an overlay whose alpha is the bend. The left and top ones stretch along their edge; the right and bottom
ones need alignment, so they are short tiles at natural size (`meet` in a box as deep as the tile keeps the scale at 1)
that feTile repeats. Measure changes with scripts/bench_glass.py: it reads GPU busy time, not frame intervals.
"""
import base64, struct, urllib.parse, zlib
Q = lambda s: urllib.parse.quote(s, safe="/:=' ,;()*!@$&+-._~")
TILE = 12     # tile length in px: a whole number of device pixels at 1x, 1.25x, 1.333x, 1.5x and 2x
OVER = 3      # the right and bottom bezels hang this far past the edge, or the last partial device pixel stays unbent

def bezel(x, p=2.2):
    """Bezel profile, 1 at the rim easing to 0 with zero slope on the flat. The steepest part is p/B per px, so
    shift * edge * p < B keeps the mapping one-to-one: the rim stretches what is behind it and never folds it back."""
    return (1 - x) ** p

def png(w, h, px):
    """RGBA PNG data URI; px(x, y) -> (r, g, b, a) in 0..1."""
    row = lambda y: b"\0" + bytes(round(255 * max(0, min(1, c))) for x in range(w) for c in px(x, y))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(map(row, range(h))), 9)) + chunk(b"IEND", b""))
    return "data:image/png;base64," + base64.b64encode(data).decode()

def displacement_map(B, edge, dome):
    """edge/dome: shares (0..1 of the half range) used by the bezel and by the dome at the rim."""
    k = [edge * bezel((i + .5) / B) for i in range(B)]
    far = lambda i: k[max(0, B - 1 - i)]
    ramp = lambda i: .5 + dome / 2 * (1 - 2 * (i + .5) / 16)
    img = lambda w, h, px, attrs: f"<feImage href='{png(w, h, px)}' {attrs}/>"
    return (img(16, 16, lambda x, y: (ramp(x), ramp(y), 0, 1), "preserveAspectRatio='none' result='m'")
            + img(B, 1, lambda x, y: (1, .5, 0, k[x]), f"width='{B}' preserveAspectRatio='none' result='l'")
            + img(1, B, lambda x, y: (.5, 1, 0, k[y]), f"height='{B}' preserveAspectRatio='none' result='t'")
            + img(B + OVER, TILE, lambda x, y: (0, .5, 0, far(x)), f"x='{OVER}' height='{TILE}' preserveAspectRatio='xMaxYMin meet'") + "<feTile result='r'/>"
            + img(TILE, B + OVER, lambda x, y: (.5, 0, 0, far(y)), f"y='{OVER}' width='{TILE}' preserveAspectRatio='xMinYMax meet'") + "<feTile result='b'/>"
            + "<feMerge result='m'>" + "".join(f"<feMergeNode in='{i}'/>" for i in "mlrtb") + "</feMerge>")

def filt(B, shift, disp, edge=.8, dome=.2, sat=1.35, bright=1.03, debug=False):
    s = ("<svg xmlns='http://www.w3.org/2000/svg'><filter id='l' x='0' y='0' width='1' height='1' color-interpolation-filters='sRGB'>"
         + displacement_map(B, edge, dome))
    if debug: return s + "</filter></svg>"
    for name, f, r, b in (("r", 1 - disp, 1, 0), ("b", 1 + disp, 0, 1)):
        s += (f"<feDisplacementMap in='SourceGraphic' in2='m' scale='{2*shift*f:.1f}' xChannelSelector='R' yChannelSelector='G'/>"
              f"<feColorMatrix values='{r} 0 0 0 0 0 .5 0 0 0 0 0 {b} 0 0 0 0 0 1 0' result='{name}'/>")
    s += "<feComposite in='r' in2='b' operator='arithmetic' k2='1' k3='1'/>"
    luma = (.213, .715, .072)          # saturate and brightness in one matrix
    grade = " ".join(" ".join(f"{bright * (l * (1 - sat) + sat * (i == j)):.3f}" for j, l in enumerate(luma)) + " 0 0" for i in range(3))
    return s + f"<feColorMatrix values='{grade} 0 0 0 1 0'/></filter></svg>"

# The lenses the T3 Code themes use. The websites' refracting option is the Ultra menu lens, so both match exactly.
COMPOSER = dict(B=32, shift=18, disp=.11, pre=.85, post=.6, bright=1.02)
MENU = dict(B=28, shift=15, disp=.13, pre=2.2, post=.6)
ULTRA_COMPOSER = dict(B=36, shift=21, disp=.15, pre=.8, post=.6, bright=1.02)
ULTRA_MENU = dict(B=32, shift=18, disp=.16, pre=1.5, post=.6)

def css(pre, post, **k):
    """A backdrop-filter value. pre = softening blur in px; post = a hairline blur that hides the displacement's
    nearest-pixel steps. Both are CSS functions because the same blur inside the SVG filter costs more."""
    return f'blur({pre}px) url("data:image/svg+xml,' + Q(filt(**k)) + f'#l") blur({post}px)'
