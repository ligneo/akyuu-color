#!/usr/bin/env python3
"""Generate the Akyuu editor and 3D view color schemes for OpenSCAD.

Usage: python3 tools/export-openscad.py PALETTE_JSON [OUTPUT_DIR]

PALETTE_JSON is the Akyuu desktop palette (dark, terminal, ansi, editor and
syntax groups). OUTPUT_DIR defaults to the repository's openscad/ directory.
"""
import json
import sys
from pathlib import Path

if len(sys.argv) not in (2, 3):
    sys.exit(__doc__)
palette = json.loads(Path(sys.argv[1]).read_text())
out_dir = Path(sys.argv[2]) if len(sys.argv) == 3 else Path(__file__).resolve().parent.parent / "openscad"

d, t, a, e = palette["dark"], palette["terminal"], palette["ansi"], palette["editor"]

editor = {
    "name": "Akyuu",
    "index": 2000,
    "paper": d["background"],
    "text": t["foreground"],
    "caret": {"width": 2, "foreground": t["cursor"], "line-background": e["cursorLine"]},
    "colors": {
        "keyword1": a[5],
        "keyword2": a[4],
        "keyword3": a[6],
        "comment": e["comment"],
        "commentline": e["comment"],
        "commentdoc": e["comment"],
        "commentdockeyword": a[3],
        "number": a[11],
        "string": a[2],
        "operator": palette["syntax"]["operator"],
        "whitespace-foreground": e["nonText"],
        "selection-foreground": t["selectionForeground"],
        "selection-background": t["selectionBackground"],
        "margin-background": d["surface"],
        "margin-foreground": e["lineNr"],
        "matched-brace-background": e["visual"],
        "matched-brace-foreground": d["onBackground"],
        "unmatched-brace-background": d["errorContainer"],
        "unmatched-brace-foreground": d["onErrorContainer"],
        "error-marker": d["error"],
        "error-indicator": "#80" + d["error"][1:],
        "error-indicator-outline": "#00" + d["error"][1:],
        "edge": e["border"],
    },
}

render = {
    "name": "Akyuu",
    "index": 2000,
    "show-in-gui": True,
    "colors": {
        "background": d["background"],
        "axes-color": d["outline"],
        "opencsg-face-front": d["primary"],
        "opencsg-face-back": d["tertiary"],
        "cgal-face-front": d["primary"],
        "cgal-face-back": d["tertiary"],
        "cgal-face-2d": d["secondary"],
        "cgal-edge-front": d["onSurfaceVariant"],
        "cgal-edge-back": d["onSurfaceVariant"],
        "cgal-edge-2d": d["error"],
        "crosshair": d["tertiary"],
    },
}

for kind, data in (("editor", editor), ("render", render)):
    path = out_dir / kind / "akyuu.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=4) + "\n")
    print("wrote", path)
