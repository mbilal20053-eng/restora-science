"""Contact sheet of six frames from each listed video asset.  Usage: python preview_clips.py OUT.jpg ID [ID...]"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

from common import ASSETS, ff

assets = json.load(open(ASSETS / "assets.json", encoding="utf-8"))
cells = []
with tempfile.TemporaryDirectory() as tmp:
    for n in sys.argv[2:]:
        r = assets.get(n)
        if not r:
            print(n, "missing")
            continue
        p = Path(tmp) / f"v{n}.jpg"
        subprocess.run([ff(), "-y", "-v", "error", "-i", r["file"], "-vf",
                        f"fps=6/{r['duration']},scale=320:180:force_original_aspect_ratio=decrease,pad=320:180,tile=6x1", "-frames:v", "1", str(p)], check=True)
        im = Image.open(p).convert("RGB")
        ImageDraw.Draw(im).text((4, 4), f"{n} {r['duration']:.0f}s {r['title'][:80]}", fill=(255, 235, 0))
        cells.append(im)
sheet = Image.new("RGB", (1920, len(cells) * 184), (255, 255, 255))
for i, c in enumerate(cells):
    sheet.paste(c, (0, i * 184))
sheet.save(sys.argv[1])
print(len(cells), "clips")
