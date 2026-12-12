"""Smooth liquid glass lens for backdrop-filter, one self-contained SVG filter.

The displacement map is an SVG laid out in real pixels (a fixed bezel on each edge, whatever the element size) and
drawn with gradients at full 8-bit range, so nothing is amplified and nothing steps. Red = horizontal shift,
green = vertical shift, 128 = none. Two parts add up: a steep squircle bezel and a gentle dome across the middle.
"""
import math, urllib.parse
Q = lambda s: urllib.parse.quote(s, safe="/:=' ,;()*!@$&+-._~")

def bezel(x, p=2.2):
    """Bezel profile, 1 at the rim easing to 0 with zero slope on the flat. The steepest part is p/B per px, so
    shift * edge * p < B keeps the mapping one-to-one: the rim stretches what is behind it and never folds it back."""
    return (1 - x) ** p

def stops(f, ch, n=14):
    out = []
    for i in range(n + 1):
        u = i / n
        v = round(max(0, min(255, f(u))))
        rgb = [0, 0, 0]; rgb[ch] = v
        out.append("<stop offset='%.3f' stop-color='#%02x%02x%02x'/>" % (u, *rgb))
    return "".join(out)

def mapsvg(B, edge, dome):
    """edge/dome: shares (0..1 of the half range) used by the bezel and by the dome at the rim. The dome's slope is a
    stretched 0->100% gradient; bezel strips are overlays whose alpha fades to 0, toward the extreme value."""
    def strip(i, x1, y1, x2, y2, col):
        st = "".join("<stop offset='%.3f' stop-color='%s' stop-opacity='%.3f'/>" % (k / 16, col, edge * smooth(k / 16)) for k in range(17))
        return f"<linearGradient id='{i}' x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}'>{st}</linearGradient>"
    def smooth(x):                     # bezel profile eased to zero slope at the flat end
        return bezel(x)
    d = 127 * dome
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='100%' height='100%'><defs>"
        f"<linearGradient id='x'>{stops(lambda u: 128 + d * (1 - 2*u), 0, 2)}</linearGradient>"
        f"<linearGradient id='y' x2='0' y2='1'>{stops(lambda u: 128 + d * (1 - 2*u), 1, 2)}</linearGradient>"
        + strip("l", 0, 0, 1, 0, "#f00") + strip("r", 1, 0, 0, 0, "#000") + strip("t", 0, 0, 0, 1, "#0f0") + strip("b", 0, 1, 0, 0, "#000")
        + "</defs>"
        f"<g><rect width='100%' height='100%' fill='url(#x)'/><rect width='{B}' height='100%' fill='url(#l)'/>"
        f"<svg x='100%' overflow='visible'><rect x='-{B}' width='{B}' height='4000' fill='url(#r)'/></svg></g>"
        f"<g style='mix-blend-mode:screen'><rect width='100%' height='100%' fill='url(#y)'/><rect width='100%' height='{B}' fill='url(#t)'/>"
        f"<svg y='100%' overflow='visible'><rect y='-{B}' width='4000' height='{B}' fill='url(#b)'/></svg></g></svg>")

def filt(B=30, shift=17, edge=.8, dome=.2, disp=.16, pre=.6, post=.4, sat=1.35, mapblur=2, debug=False):
    img = "data:image/svg+xml," + Q(mapsvg(B, edge, dome)).replace("'", "%27")
    S = 2 * shift
    ch = {"r": "1 0 0 0 0 0 0 0 0 0 0 0 0 0 0", "g": "0 0 0 0 0 0 1 0 0 0 0 0 0 0 0", "b": "0 0 0 0 0 0 0 0 0 0 0 0 1 0 0"}
    s = ("<svg xmlns='http://www.w3.org/2000/svg'><filter id='l' x='0' y='0' width='1' height='1' color-interpolation-filters='sRGB'>"
         f"<feImage href='{img}' preserveAspectRatio='none'/><feGaussianBlur stdDeviation='{mapblur}' result='m'/>")
    if debug: return s + "</filter></svg>"
    s += f"<feGaussianBlur in='SourceGraphic' stdDeviation='{pre}' result='s'/>"
    for k, f in (("r", 1 - disp), ("g", 1), ("b", 1 + disp)):
        s += (f"<feDisplacementMap in='s' in2='m' scale='{S*f:.1f}' xChannelSelector='R' yChannelSelector='G'/>"
              f"<feColorMatrix values='{ch[k]} 0 0 0 1 0' result='{k}'/>")
    s += ("<feBlend in='r' in2='g' mode='screen'/><feBlend in2='b' mode='screen'/>"
          f"<feGaussianBlur stdDeviation='{post}'/><feColorMatrix type='saturate' values='{sat}'/></filter></svg>")
    return s

def css(**k): return 'url("data:image/svg+xml,' + Q(filt(**k)) + '#l")'
