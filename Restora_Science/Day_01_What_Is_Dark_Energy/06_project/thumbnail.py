"""16:9 thumbnail and 9:16 Shorts cover: one large galaxy (Hubble, NGC 1300) and two words."""
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
import numpy as np

from config import FONT_DIR, RAW, THUMB

Image.MAX_IMAGE_PIXELS = None
SOURCE = RAW / "ngc1300.jpg"
INK, ACCENT = (244, 246, 250), (255, 196, 112)


def galaxy(size, centre, height, angle):
    """Place the galaxy with its core at `centre`; `height` is the on-canvas height of the source frame."""
    src = Image.open(SOURCE).convert("RGB")
    k = height / src.height
    src = src.resize((round(src.width * k), round(src.height * k)), Image.LANCZOS)
    a = np.asarray(src, np.float32) / 255
    floor = np.percentile(a[:40].reshape(-1, 3), 40, axis=0)
    a = np.clip((a - floor * 0.9) / (1 - floor * 0.9), 0, 1)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    edge = np.minimum.reduce([xx, a.shape[1] - 1 - xx, yy, a.shape[0] - 1 - yy])
    m = np.clip(edge / (0.16 * a.shape[0]), 0, 1)
    m = m * m * (3 - 2 * m)
    layer = Image.fromarray((a * m[..., None] * 255).astype(np.uint8))
    layer = ImageEnhance.Color(ImageEnhance.Contrast(layer).enhance(1.08)).enhance(1.15)
    layer = ImageEnhance.Brightness(layer).enhance(0.98).rotate(angle, Image.BICUBIC, expand=True)
    canvas = Image.new("RGB", size, (2, 3, 6))
    pos = (round(centre[0] - layer.width / 2), round(centre[1] - layer.height / 2))
    full = Image.new("RGB", size, (0, 0, 0))
    full.paste(layer, pos)
    c, f = np.asarray(canvas, np.float32), np.asarray(full, np.float32)
    return Image.fromarray(np.clip(255 - (255 - c) * (255 - f) / 255, 0, 255).astype(np.uint8))


def words(img, lines, font_size, x, y, anchor, spacing):
    font = ImageFont.truetype(str(FONT_DIR / "Montserrat-Bold.ttf"), font_size)
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(shadow)
    for i, (t, _) in enumerate(lines):
        d.text((x, y + i * spacing), t, font=font, anchor=anchor, fill=(0, 0, 0, 235), stroke_width=10, stroke_fill=(0, 0, 0, 235))
    img = Image.alpha_composite(img.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img)
    boxes = []
    for i, (t, colour) in enumerate(lines):
        d.text((x, y + i * spacing), t, font=font, anchor=anchor, fill=colour, stroke_width=2, stroke_fill=(4, 6, 12))
        boxes.append(d.textbbox((x, y + i * spacing), t, font=font, anchor=anchor))
    return img.convert("RGB"), boxes


def shade(img, mask):
    a = np.asarray(img, np.float32)
    return Image.fromarray((a * mask[..., None]).astype(np.uint8))


def main():
    THUMB.mkdir(exist_ok=True)
    # 16:9, galaxy pushed right, text on the dark left
    img = galaxy((1280, 720), (865, 370), 880, -12)
    xx = np.linspace(0, 1, 1280)[None, :].repeat(720, 0)
    img = shade(img, 0.18 + 0.82 * np.clip((xx - 0.20) / 0.36, 0, 1) ** 1.2)
    img, boxes = words(img, [("DARK", INK), ("ENERGY", ACCENT)], 142, 70, 340, "ls", 160)
    img.save(THUMB / "thumbnail_1280x720.png", optimize=True)
    print("thumbnail", img.size, (THUMB / "thumbnail_1280x720.png").stat().st_size, boxes)

    # 9:16 cover, galaxy upright in the upper middle
    cov = galaxy((1080, 1920), (540, 730), 1080, 90 - 14)
    yy = np.linspace(0, 1, 1920)[:, None].repeat(1080, 1)
    cov = shade(cov.filter(ImageFilter.GaussianBlur(0.45)), 1 - 0.80 * np.clip((yy - 0.57) / 0.12, 0, 1))
    cov, boxes = words(cov, [("DARK", INK), ("ENERGY", ACCENT)], 176, 540, 1360, "ms", 200)
    cov = Image.fromarray(np.asarray(cov) & 0xFE)                 # keeps the cover PNG under 2 MB
    cov.save(THUMB / "shorts_cover_9x16.png", optimize=True)
    print("cover", cov.size, (THUMB / "shorts_cover_9x16.png").stat().st_size, boxes)


if __name__ == "__main__":
    main()
