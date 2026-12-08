"""Contact sheets of every picked archive asset with the caption, label and credit the film will show (review aid)."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from common import ASSETS, PIPE, ff
from edl import credit_line, label_kind, tidy_title
Image.MAX_IMAGE_PIXELS = None
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
picks = json.load(open(PIPE / "picks.json", encoding="utf-8")); assets = json.load(open(ASSETS / "assets.json", encoding="utf-8"))
ov = json.load(open(PIPE / "overrides.json", encoding="utf-8")) if (PIPE / "overrides.json").exists() else {}
f1, f2 = ImageFont.truetype("seguisb.ttf", 15), ImageFont.truetype("segoeui.ttf", 12)
cells = []
for ch, rows in picks.items():
    for si, row in enumerate(rows):
        for p in row:
            if not isinstance(p, int): continue
            r = assets[str(p)]; o = ov.get(str(p), {})
            if r["kind"] == "video":
                t = min(3.0, r["duration"] / 3)
                raw = subprocess.run([ff(), "-v", "error", "-ss", str(t), "-i", r["file"], "-frames:v", "1", "-vf", "scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                im = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(180, 320, 3)) if len(raw) == 320 * 180 * 3 else Image.new("RGB", (320, 180), (90, 0, 0))
            else:
                im = Image.open(r["file"]); im.draft("RGB", (640, 640)); im = im.convert("RGB"); im.thumbnail((320, 180))
            cell = Image.new("RGB", (330, 262), (25, 25, 30)); cell.paste(im, ((330 - im.width) // 2, 2))
            d = ImageDraw.Draw(cell)
            lab = label_kind(r, o)
            d.text((4, 186), f"{ch}.{si+1} #{p} {'VIDEO ' if r['kind']=='video' else ''}{lab.upper()}", font=f1, fill=(255, 220, 0) if lab else (150, 220, 150))
            d.text((4, 206), (o.get("caption") or tidy_title(r["title"]))[:52], font=f2, fill=(240, 240, 240))
            d.text((4, 224), credit_line(r, o)[:56], font=f2, fill=(170, 170, 180))
            d.text((4, 240), (r.get("description") or "")[:56], font=f2, fill=(120, 120, 130))
            cells.append(cell)
for k in range(0, len(cells), 30):
    sh = Image.new("RGB", (6 * 332, 5 * 264), (255, 255, 255))
    for i, c in enumerate(cells[k:k + 30]): sh.paste(c, ((i % 6) * 332, (i // 6) * 264))
    sh.save(out / f"rev_{k // 30 + 1:02d}.jpg", quality=86)
print(len(cells), "assets,", (len(cells) + 29) // 30, "sheets")
