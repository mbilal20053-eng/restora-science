"""RestoraScience visual identity: original logo mark, opening sequence, chapter cards, end card.

The mark is an original drawing: a broken ring of light (an "Einstein ring") around a single point.
Usage: python brand.py   -> writes reusable PNG logos into Assets/Logo
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from common import ASSETS
from gfx import AMBER, GREY, SANS, SANS_L, SERIF, SERIF_I, WHITE, Canvas, ease

NUMBER = ["", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE", "TEN", "ELEVEN", "TWELVE", "THIRTEEN", "FOURTEEN", "FIFTEEN", "SIXTEEN", "SEVENTEEN", "EIGHTEEN", "NINETEEN", "TWENTY", "TWENTY-ONE", "TWENTY-TWO", "TWENTY-THREE", "TWENTY-FOUR"]


def mark(c, x, y, r, alpha=1.0, sweep=1.0):
    c.glow(x, y, r * 1.5, (60, 90, 150), 0.35 * alpha)
    for a0, span, col, w in ((200, 150, AMBER, 0.085), (20, 150, WHITE, 0.055)):
        c.ellipse(x, y, r, r, 0, col, alpha, max(2, int(r * w)), a0, a0 + span * sweep)
    c.circle(x, y, r * 0.16, WHITE, alpha)
    c.glow(x, y, r * 0.35, (200, 215, 255), 0.5 * alpha)


def tracked(c, x, y, text, size, color, font, alpha, tracking, anchor="c"):
    f = ImageFont.truetype(font, size)
    widths = [f.getlength(ch) + tracking for ch in text]
    total = sum(widths) - tracking
    px = x - total / 2 if anchor == "c" else x
    for ch, w in zip(text, widths):
        c.text(px, y, ch, size, color, "l", font, alpha)
        px += w
    return total


def intro_overlay(frame_img, t, dur, credit=""):
    """Opening over live deep-space footage: logo first, then the programme title."""
    c = Canvas((frame_img.astype(np.float32) * (0.80 - 0.34 * ease(t, 2.0, 2.0))).astype(np.uint8))
    a = ease(t, 2.0, 1.8) * (1 - ease(t, 10.0, 1.6))
    if a > 0:
        mark(c, 960, 430, 92, a, ease(t, 2.0, 3.5))
        tracked(c, 960, 615, "RESTORASCIENCE", 54, WHITE, SANS_L, a, 17)
    b = ease(t, 11.6, 1.8) * (1 - ease(t, dur - 1.4, 1.2))
    if b > 0:
        tracked(c, 960, 440, "THE HISTORY OF THE UNIVERSE", 76, WHITE, SERIF, b, 10)
        c.line((960 - 60 * b, 540), (960 + 60 * b, 540), AMBER, 3, b)
        c.text(960, 620, "While You Sleep", 56, WHITE, "c", SERIF_I, b)
    c.text(44, 1040, credit, 19, (190, 198, 214), "l", SANS, ease(t, 3.0, 1.0) * (1 - ease(t, dur - 1.2, 1.0)))
    return c.img


def card_frame(background, t, dur, chapter, title):
    c = Canvas((background.astype(np.float32) * 0.30).astype(np.uint8))
    a = ease(t, 0.5, 1.2) * (1 - ease(t, dur - 1.0, 0.9))
    tracked(c, 960, 440, f"CHAPTER {NUMBER[chapter]}", 30, AMBER, SANS, a, 12)
    c.line((960 - 90 * a, 495), (960 + 90 * a, 495), AMBER, 2, a)
    size = 76 if len(title) < 36 else 64
    c.text(960, 580, title, size, WHITE, "c", SERIF, a)
    return c.img


def outro_frame(background, stars, t, dur):
    u = ease(t, 0, 4)
    mixed = background.astype(np.float32) * (0.55 * (1 - u)) + stars.astype(np.float32) * u
    c = Canvas(mixed.astype(np.uint8))
    a = ease(t, 2.5, 2.0) * (1 - ease(t, dur - 2.5, 2.2))
    mark(c, 960, 430, 70, a, 1.0)
    tracked(c, 960, 580, "RESTORASCIENCE", 42, WHITE, SANS_L, a, 14)
    c.text(960, 680, "Image credits appear on screen  ·  Sources are listed in the description", 28, GREY, "c", SANS, a)
    return c.img


def export_logos():
    out = ASSETS / "Logo"
    out.mkdir(exist_ok=True)
    for name, w, h in (("restorascience_logo_horizontal", 1600, 360), ("restorascience_mark", 800, 800)):
        layers = []
        for bg in (0, 255):      # render on black and white to recover transparency
            c = Canvas(np.full((1080, 1920, 3), 0, np.uint8))
            if name.endswith("horizontal"):
                mark(c, 330, 180, 105)
                tracked(c, 500, 180, "RESTORASCIENCE", 76, WHITE, SANS_L, 1.0, 12, "l")
            else:
                mark(c, 400, 400, 250)
            layers.append(c.img[:h, :w])
            break
        rgb = layers[0].astype(np.float32)
        alpha = np.clip(rgb.max(axis=2), 0, 255)
        col = np.where(alpha[..., None] > 0, np.clip(rgb * 255 / np.maximum(alpha[..., None], 1), 0, 255), 0)
        Image.fromarray(np.dstack([col, alpha]).astype(np.uint8), "RGBA").save(out / f"{name}.png")
        base = Image.new("RGB", (w, h), (6, 10, 20))
        base.paste(Image.fromarray(col.astype(np.uint8)), (0, 0), Image.fromarray(alpha.astype(np.uint8)))
        base.save(out / f"{name}_on_dark.png")
    (out / "README.md").write_text(
        "# RestoraScience identity\n\nOriginal artwork drawn by `_pipeline/brand.py` (no third-party material).\n\n"
        "- Mark: broken ring of light around a point.\n- Colours: night `#060A14`, text `#E6ECF5`, accent amber `#F2B866`.\n"
        "- Type: Georgia (titles), Segoe UI Light (wordmark). Both ship with Windows and are not redistributed here.\n"
        "- Opening: `intro_overlay()`; chapter cards: `card_frame()`; end card: `outro_frame()`.\n", encoding="utf-8")
    print("logos written to", out)


if __name__ == "__main__":
    export_logos()
