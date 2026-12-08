"""List downloaded assets (labels, credits, captions) and make contact sheets of the actual files."""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from common import ASSETS, PIPE, ff
from edl import credit_line, label_kind, tidy_title

Image.MAX_IMAGE_PIXELS = None
assets = json.load(open(ASSETS / "assets.json", encoding="utf-8"))
ov = json.load(open(PIPE / "overrides.json", encoding="utf-8")) if (PIPE / "overrides.json").exists() else {}
picks = json.load(open(PIPE / "picks.json", encoding="utf-8"))
order = [(int(ch), si, p) for ch in map(str, range(1, 13)) for si, row in enumerate(picks[ch]) for p in row if isinstance(p, int)]
mode = sys.argv[1]
if mode == "list":
    for ch, si, n in order:
        r = assets.get(str(n))
        if not r:
            print(f"{n}|{ch}.{si + 1}|MISSING")
            continue
        o = ov.get(str(n), {})
        c = credit_line(r, o)
        print(f"{n}|{ch}.{si + 1}|{r['kind'][0]}|{label_kind(r, o)[:5]}|{o.get('caption') or tidy_title(r['title'])}|{c[:70]}|{r.get('w')}x{r.get('h')}" + (f"|{r['duration']:.0f}s" if r['kind'] == 'video' else ""))
else:
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    kind = "video" if mode == "videos" else "image"
    items = [(ch, si, n) for ch, si, n in order if str(n) in assets and assets[str(n)]["kind"] == kind]
    font = ImageFont.truetype("segoeuib.ttf", 14)
    cells = []
    for ch, si, n in items:
        r = assets[str(n)]
        if kind == "image":
            im = Image.open(r["file"])
            im.draft("RGB", (640, 480))
            im = im.convert("RGB")
            im.thumbnail((312, 176))
            cell = Image.new("RGB", (320, 196), (40, 0, 40))
            cell.paste(im, ((320 - im.width) // 2, 0))
        else:
            cell = Image.new("RGB", (1284, 196), (40, 0, 40))
            for k, frac in enumerate((0.02, 0.35, 0.65, 0.96)):
                tmp = out / "f.jpg"
                tmp.unlink(missing_ok=True)
                subprocess.run([ff(), "-y", "-v", "error", "-ss", f"{r['duration'] * frac:.2f}", "-i", r["file"], "-frames:v", "1", "-vf", "scale=320:180:force_original_aspect_ratio=decrease", str(tmp)])
                if tmp.exists():
                    cell.paste(Image.open(tmp), (k * 321, 0))
        ImageDraw.Draw(cell).text((4, 178), f"{n}  ch{ch}.{si + 1}  {r['title'][:34] if kind == 'image' else r['title'][:100]}", fill=(255, 235, 0), font=font)
        cells.append(cell)
    cols, rows = (5, 7) if kind == "image" else (1, 6)
    cw, chh = cells[0].size
    for s in range(0, len(cells), cols * rows):
        sheet = Image.new("RGB", (cols * (cw + 4), rows * (chh + 4)), (255, 255, 255))
        for i, cell in enumerate(cells[s:s + cols * rows]):
            sheet.paste(cell, ((i % cols) * (cw + 4), (i // cols) * (chh + 4)))
        sheet.save(out / f"{kind}_{s // (cols * rows) + 1:02d}.jpg", quality=85)
    (out / "f.jpg").unlink(missing_ok=True)
    print(len(cells), "cells")
