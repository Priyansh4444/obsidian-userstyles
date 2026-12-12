"""Smooth liquid glass lens for backdrop-filter, one self-contained SVG filter.

The displacement map has red = horizontal shift, green = vertical shift, 128 = none. Two parts add up: a steep bezel
on each edge, always B real px wide, and a gentle dome across the middle.

The map is built from tiny PNGs, not from an SVG, because Chromium re-sends and redraws everything inside a filter for
every displacement pass on every frame. An SVG map costs a full picture playback each time; a PNG costs its pixels, so
they are kept to a few hundred. Each bezel is a short tile drawn at its natural size (`meet` in a box as deep as the
tile keeps the scale at 1, and the alignment pins it to its edge) and feTile repeats it along that edge, so the rim
never stretches with the element. PNGs also skip Chromium's gradient dither, which displacement amplifies into grain.
"""
import base64, struct, urllib.parse, zlib
Q = lambda s: urllib.parse.quote(s, safe="/:=' ,;()*!@$&+-._~")
TILE = 12     # bezel tile length in px: a whole number of device pixels at 1x, 1.25x, 1.333x, 1.5x and 2x
OVER = 3      # the right and bottom bezels hang this far past the edge, or the last partial device pixel stays unbent

def bezel(x, p=2.2):
    """Bezel profile, 1 at the rim easing to 0 with zero slope on the flat. The steepest part is p/B per px, so
    shift * edge * p < B keeps the mapping one-to-one: the rim stretches what is behind it and never folds it back."""
    return (1 - x) ** p

def png(w, h, px):
    """Opaque RGB PNG data URI; px(x, y) -> (r, g, b) in 0..1."""
    row = lambda y: b"\0" + bytes(round(255 * max(0, min(1, c))) for x in range(w) for c in px(x, y))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(map(row, range(h))), 9)) + chunk(b"IEND", b""))
    return "data:image/png;base64," + base64.b64encode(data).decode()

def displacement_map(B, edge, dome):
    """edge/dome: shares (0..1 of the half range) used by the bezel and by the dome at the rim. `screen` pulls a
    channel toward 1 and `multiply` toward 0, by the strip's value; outside a strip nothing changes."""
    k = [edge * bezel((i + .5) / B) for i in range(B)]
    ramp = lambda i: .5 + dome / 2 * (1 - 2 * (i + .5) / 16)
    s = f"<feImage href='{png(16, 16, lambda x, y: (ramp(x), ramp(y), 0))}' preserveAspectRatio='none' result='m'/>"
    far = lambda i: 1 - k[max(0, B - 1 - i)]
    for w, h, align, shift, mode, px in (
        (B, TILE, "xMinYMin", "", "screen", lambda x, y: (k[x], 0, 0)),
        (B + OVER, TILE, "xMaxYMin", f"dx='{OVER}'", "multiply", lambda x, y: (far(x), 1, 1)),
        (TILE, B, "xMinYMin", "", "screen", lambda x, y: (0, k[y], 0)),
        (TILE, B + OVER, "xMinYMax", f"dy='{OVER}'", "multiply", lambda x, y: (1, far(y), 1)),
    ):
        side = f"height='{TILE}'" if h == TILE else f"width='{TILE}'"
        s += f"<feImage href='{png(w, h, px)}' {side} preserveAspectRatio='{align} meet'/><feTile/>"
        if shift: s += f"<feOffset {shift}/>"
        s += f"<feBlend in2='m' mode='{mode}' result='m'/>"
    return s

def filt(B=30, shift=17, edge=.8, dome=.2, disp=.16, pre=.6, post=.4, sat=1.35, bright=1.03, mapblur=2, debug=False):
    S = 2 * shift
    ch = {"r": "1 0 0 0 0 0 0 0 0 0 0 0 0 0 0", "g": "0 0 0 0 0 0 1 0 0 0 0 0 0 0 0", "b": "0 0 0 0 0 0 0 0 0 0 0 0 1 0 0"}
    s = ("<svg xmlns='http://www.w3.org/2000/svg'><filter id='l' x='0' y='0' width='1' height='1' color-interpolation-filters='sRGB'>"
         + displacement_map(B, edge, dome))
    if mapblur: s += f"<feGaussianBlur stdDeviation='{mapblur}' result='m'/>"
    if debug: return s + "</filter></svg>"
    s += f"<feGaussianBlur in='SourceGraphic' stdDeviation='{pre}' result='s'/>"
    for k, f in (("r", 1 - disp), ("g", 1), ("b", 1 + disp)):
        s += (f"<feDisplacementMap in='s' in2='m' scale='{S*f:.1f}' xChannelSelector='R' yChannelSelector='G'/>"
              f"<feColorMatrix values='{ch[k]} 0 0 0 1 0' result='{k}'/>")
    s += "<feBlend in='r' in2='g' mode='screen'/><feBlend in2='b' mode='screen'/>"
    if post: s += f"<feGaussianBlur stdDeviation='{post}'/>"
    luma = (.213, .715, .072)          # saturate and brightness in one matrix
    grade = " ".join(" ".join(f"{bright * (l * (1 - sat) + sat * (i == j)):.3f}" for j, l in enumerate(luma)) + " 0 0" for i in range(3))
    return s + f"<feColorMatrix values='{grade} 0 0 0 1 0'/></filter></svg>"

# The lenses the T3 Code themes use. The websites' refracting option is the Ultra menu lens, so both match exactly.
COMPOSER = dict(B=32, shift=18, disp=.11, pre=.85, post=.6, bright=1.02)
MENU = dict(B=28, shift=15, disp=.13, pre=2.2, post=.6)
ULTRA_COMPOSER = dict(B=36, shift=21, disp=.15, pre=.8, post=.6, bright=1.02)
ULTRA_MENU = dict(B=32, shift=18, disp=.16, pre=1.5, post=.6)

def css(**k): return 'url("data:image/svg+xml,' + Q(filt(**k)) + '#l")'
