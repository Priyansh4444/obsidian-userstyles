#!/usr/bin/env python3
"""Build the T3 Code glass themes: t3code/dist/<id>.json from theme.css + scripts/glass_lens.py + base.json."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "scripts"))
import glass_lens as lens

HERE = pathlib.Path(__file__).parent
THEMES = {
    "liquid-glass": dict(
        name="Liquid Glass", composer_opacity=45, menu_tint=.42,
        composer=dict(B=32, shift=18, disp=.11, pre=.85, post=.6),
        menu=dict(B=28, shift=15, disp=.13, pre=2.2, post=.6)),
    "liquid-glass-ultra": dict(
        name="Liquid Glass Ultra", composer_opacity=32, menu_tint=.3,
        composer=dict(B=36, shift=21, disp=.15, pre=.8, post=.6),
        menu=dict(B=32, shift=18, disp=.16, pre=1.5, post=.6)),
}

def build(id):
    t = THEMES[id]
    css = (HERE / "theme.css").read_text()
    for k, v in {"name": t["name"], "menu_tint": t["menu_tint"], "composer_opacity": t["composer_opacity"],
                 "lens_composer": lens.css(**t["composer"]), "lens_menu": lens.css(**t["menu"])}.items():
        css = css.replace("{{%s}}" % k, str(v))
    assert "{{" not in css
    return {"name": t["name"], **json.loads((HERE / "base.json").read_text()), "css": css}

if __name__ == "__main__":
    (HERE / "dist").mkdir(exist_ok=True)
    for id in THEMES:
        (HERE / "dist" / f"{id}.json").write_text(json.dumps(build(id), indent=2) + "\n")
        print(id, len(build(id)["css"]))
