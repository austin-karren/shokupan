# Builds shokupan-agents.ttf: monochrome agent-harness marks as font glyphs, so
# the workspace picker draws them like any Nerd Font icon and the bar recolours
# them with the theme. Sources are Herdr's own icon set (~/.config/herdr-app/icons;
# agent marks from LobeHub, MIT, and the agents' own marks).
#
#   uv run --with fonttools --with skia-pathops python build-shokupan-agents.py
#
# Codepoints start at U+E400, a private-use run no Nerd Font icon or installed font
# uses. Not plane 16: Qt draws a box for those instead of falling back. Keep
# MARKS append-only: a codepoint is saved in ~/.local/state/workspace-hud/*.icon.
import os, re
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.areaPen import AreaPen
from fontTools.svgLib.path import parse_path
from pathops import Path, FillType

SRC = os.path.expanduser("~/.config/herdr-app/icons")
# name -> (svg, which <path> elements to keep; None = all). Codex's first path is
# its coloured tile, so only the glyph on it is kept.
# MAX_SIDE overrides, in ems, for marks that read small at the baseline cap. The
# bar's widest icons (comments, gamepad) reach 1.155em, so that is the ceiling.
MAX_SIDE_OVERRIDE = {
    "grok": 1.15,
}
MARKS = [
    ("claude_code", "claude.svg", None),
    ("pi", "pi.svg", None),
    ("codex", "codex.svg", [1]),
    ("grok", "grok.svg", None),
    ("opencode", "opencode.svg", None),
    ("gemini", "gemini.svg", None),
    ("cursor", "cursor.svg", None),
    ("copilot", "copilot.svg", None),
    ("amp", "amp.svg", None),
    ("goose", "goose.svg", None),
    ("ollama", "ollama.svg", None),
    ("omp", "omp.svg", None),
    ("kimi", "kimi.svg", None),
    ("mastracode", "mastracode.svg", None),
    ("muse", "muse.svg", None),
]
BASE = 0xE400
EM = 1000
# Sizing is derived, not hand-tuned. A mark is scaled until its ink area matches
# the bar's own Nerd Font icons, so a thin mark (Grok, Gemini) is not dwarfed by
# a solid one (Codex), but never past the tallest of those icons. Measured on
# 2026-11-30 from the shipped JetBrainsMono Nerd Font at 400px: the globe, Slack,
# gear, music, bolt, book, comments and gamepad glyphs have sqrt(ink area) 211-328
# (median ~265) and a longest side of at most 370.
TARGET_SQRT_AREA = 0.62  # of the em; 250px at 400px, a little under the median
MAX_SIDE = 1.05          # baseline, of the em; 420px at 400px. The bar's wide icons reach 462px (comments, gamepad), so a thin mark may run past the 370px square ones

def paths(svg, keep):
    out = []
    for i, m in enumerate(re.finditer(r"<path\b[^>]*>", open(os.path.join(SRC, svg)).read())):
        if keep is not None and i not in keep:
            continue
        tag = m.group(0)
        out.append((re.search(r'\sd="([^"]+)"', tag).group(1),
                    "evenodd" in tag.split("fill-rule=")[-1][:12] if "fill-rule=" in tag else False))
    return out

glyphs, cmap, metrics = {".notdef": TTGlyphPen(None).glyph()}, {}, {".notdef": (EM, 0)}
for n, (name, svg, keep) in enumerate(MARKS):
    # Resolve each subpath's fill rule into plain non-zero outlines, which is all
    # a font has, then fit the result to the em box.
    merged = Path()
    for d, evenodd in paths(svg, keep):
        p = Path()
        parse_path(d, p.getPen())
        p.fillType = FillType.EVEN_ODD if evenodd else FillType.WINDING
        p.simplify(fix_winding=True)
        merged.addPath(p) if hasattr(merged, "addPath") else [merged.getPen() and p.draw(merged.getPen())]
    bp = BoundsPen(None); merged.draw(bp)
    x0, y0, x1, y1 = bp.bounds
    ap = AreaPen(None); merged.draw(ap)
    area = abs(ap.value)
    cap = MAX_SIDE_OVERRIDE.get(name, MAX_SIDE)
    s = min(EM * TARGET_SQRT_AREA / area ** 0.5, EM * cap / max(x1 - x0, y1 - y0))
    # SVG y points down; centre the mark on the em box, vertically on the icon band.
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    pen = TTGlyphPen(None)
    merged.draw(Cu2QuPen(TransformPen(pen, (s, 0, 0, -s, EM / 2 - s * cx, 360 + s * cy)), max_err=1.0, reverse_direction=True))
    glyphs[name] = pen.glyph(); cmap[BASE + n] = name; metrics[name] = (EM, 0)
    print(f"U+{BASE + n:X} {name:12} scale {s:.2f}")

fb = FontBuilder(EM, isTTF=True)
fb.setupGlyphOrder(list(glyphs)); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs)
fb.setupHorizontalMetrics(metrics); fb.setupHorizontalHeader(ascent=880, descent=-120)
fb.setupNameTable({"familyName": "Shokupan Agents", "styleName": "Regular"})
fb.setupOS2(sTypoAscender=880, sTypoDescender=-120, usWinAscent=880, usWinDescent=120)
fb.setupPost()
fb.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "shokupan-agents.ttf"))
