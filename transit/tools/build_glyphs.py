"""Outline Archivo (SIL OFL 1.1) once into glyphs.json, so SVGs need no font at view time.

usage: python build_glyphs.py path/to/Archivo[wdth,wght].ttf
"""
import json, pathlib, sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen

CUTS = {"display": (125, 300), "heading": (118, 420), "label": (110, 500), "body": (100, 400)}
CHARS = "".join(chr(c) for c in range(32, 127)) + "×·→₂’“”–"
out = {}
for name, (wdth, wght) in CUTS.items():
    f = instantiateVariableFont(TTFont(sys.argv[1]), {"wdth": wdth, "wght": wght})
    gs, cmap = f.getGlyphSet(), f.getBestCmap()
    cut = {}
    for ch in CHARS:
        g = cmap.get(ord(ch))
        if not g:
            continue
        pen = SVGPathPen(gs, ntos=lambda v: str(round(v)))
        gs[g].draw(pen)
        cut[ch] = [round(gs[g].width), pen.getCommands()]
    out[name] = cut
pathlib.Path(__file__).with_name("glyphs.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
