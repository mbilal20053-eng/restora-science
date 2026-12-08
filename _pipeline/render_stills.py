"""Render selected stills through the real renderer into one contact sheet.  Usage: render_stills.py OUT.jpg CH:SEC ..."""
import sys
import tempfile
from pathlib import Path

from PIL import Image

import render

with tempfile.TemporaryDirectory() as tmp:
    cells = []
    for spec in sys.argv[2:]:
        ch, sec = spec.split(":")
        p = Path(tmp) / f"{ch}_{sec}.png"
        render.still(int(ch), float(sec), p)
        cells.append(Image.open(p).resize((640, 360), Image.LANCZOS))
cols = 3
sheet = Image.new("RGB", (cols * 644, ((len(cells) + cols - 1) // cols) * 364), (255, 255, 255))
for i, c in enumerate(cells):
    sheet.paste(c, ((i % cols) * 644, (i // cols) * 364))
sheet.save(sys.argv[1], quality=90)
print(len(cells), "stills")
