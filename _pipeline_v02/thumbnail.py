"""1280x720 YouTube thumbnail built on a real Webb gravitational-lensing observation (asset 580)."""
import json

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

from brand import mark, tracked
from common import ASSETS, VIDEO
from gfx import SANS_L, WHITE, Canvas

Image.MAX_IMAGE_PIXELS = None
W, H, S = 1280, 720, 2
rec = json.load(open(ASSETS / "assets.json", encoding="utf-8"))["580"]
im = Image.open(rec["file"]).convert("RGB")
w, h = im.size
cw = int(w * 0.80)
ch = int(cw * 9 / 16)
# put the luminous arc and cluster core in the right-hand two thirds
x0, y0 = 0, int(h * 0.17)
crop = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((int(W * S * 1.0), int(H * S * 1.0)), Image.LANCZOS)
canvas = Image.new("RGB", (W * S, H * S), (3, 7, 18))
canvas.paste(crop, (int(W * S * 0.19), 0))
canvas = ImageEnhance.Contrast(canvas).enhance(1.16)
canvas = ImageEnhance.Color(canvas).enhance(1.12)
a = np.asarray(canvas).astype(np.float32)
x = np.linspace(0, 1, W * S)
y = np.linspace(0, 1, H * S)
shade = np.clip((x - 0.19) / 0.44, 0, 1)
shade = shade * shade * (3 - 2 * shade)
navy = np.array([3, 8, 22], np.float32)
a = a * shade[None, :, None] + navy * (1 - shade[None, :, None])
vig = 1 - 0.38 * np.clip(((x[None, :] - 0.62) ** 2 / 0.42 + (y[:, None] - 0.5) ** 2 / 0.34) - 0.35, 0, 1)
a *= vig[..., None]
img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

big = ImageFont.truetype("georgiab.ttf", 96 * S)
small = ImageFont.truetype("seguisb.ttf", 37 * S)
lines = [("THE DARK", 205), ("UNIVERSE", 318)]
shadow = Image.new("L", img.size, 0)
ds = ImageDraw.Draw(shadow)
for t, yy in lines:
    ds.text((62 * S, yy * S), t, font=big, fill=235, anchor="ls", stroke_width=5 * S)
shadow = shadow.filter(ImageFilter.GaussianBlur(14 * S))
img.paste(Image.new("RGB", img.size, (0, 2, 10)), (0, 0), shadow)
d = ImageDraw.Draw(img)
for t, yy in lines:
    d.text((62 * S, yy * S), t, font=big, fill=(244, 247, 253), anchor="ls")
d.rectangle([66 * S, 356 * S, 196 * S, 362 * S], fill=(242, 184, 102))
d.text((64 * S, 424 * S), "WHAT ARE WE MISSING?", font=small, fill=(244, 190, 112), anchor="ls", stroke_width=2, stroke_fill=(3, 8, 22))
img = img.resize((W, H), Image.LANCZOS)

c = Canvas(np.zeros((1080, 1920, 3), np.uint8))
mark(c, 80, 80, 22)
tracked(c, 118, 81, "RESTORASCIENCE", 24, WHITE, SANS_L, 1.0, 4, "l")
badge = c.img[:160, :430].copy()
badge[badge.max(axis=2) < 14] = 0
badge = badge[:146]
alpha = badge.max(axis=2).astype(np.float32) / 255
base = np.asarray(img).astype(np.float32)
roi = base[574:720, 0:430]
base[574:720, 0:430] = roi * (1 - alpha[..., None]) + np.clip(badge.astype(np.float32) / np.maximum(alpha[..., None], 1e-3), 0, 255) * alpha[..., None]
out = VIDEO / "Thumbnail"
out.mkdir(exist_ok=True)
final = Image.fromarray(base.astype(np.uint8))
final.save(out / "thumbnail.png")
final.save(out / "thumbnail.jpg", quality=93)
(out / "thumbnail_credit.txt").write_text(f"Background image: {rec['title']} — {rec['credit']} — {rec['page']} — CC BY 4.0. Cropped, graded and typeset by RestoraScience.\n", encoding="utf-8")
print("thumbnail written", final.size, (out / "thumbnail.png").stat().st_size, "bytes")
