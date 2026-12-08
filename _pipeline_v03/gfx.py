"""Small anti-aliased drawing toolkit (RGB uint8, 1920x1080) for RestoraScience graphics."""
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from common import H, W

BG = (6, 10, 20)
WHITE = (230, 236, 245)
GREY = (135, 147, 168)
DIM = (62, 74, 98)
BLUE = (116, 170, 255)
AMBER = (242, 184, 102)
RED = (232, 112, 102)
GREEN = (126, 205, 164)
VIOLET = (178, 148, 240)
SERIF, SERIF_I = "georgia.ttf", "georgiai.ttf"
SANS, SANS_B, SANS_L = "segoeui.ttf", "seguisb.ttf", "segoeuil.ttf"


def ease(t, start=0.0, length=1.0):
    """Smooth 0..1 ramp beginning at `start` seconds."""
    x = min(1.0, max(0.0, (t - start) / max(length, 1e-6)))
    return x * x * (3 - 2 * x)


def mix(color, a, base=BG):
    a = min(1.0, max(0.0, a))
    return tuple(int(round(b + (c - b) * a)) for c, b in zip(color, base))


def starfield(seed=7, n=900, strength=1.0):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.empty((H, W, 3), np.float32)
    glow = np.exp(-(((x - W * 0.72) / 900) ** 2 + ((y - H * 0.2) / 600) ** 2))
    for i, c in enumerate(BG):
        img[..., i] = c + glow * (4, 7, 14)[i]
    img += rng.uniform(-0.6, 0.6, (H, W, 1)).astype(np.float32)  # dither against banding
    img = np.clip(img, 0, 255).astype(np.uint8)
    for _ in range(n):
        p = (int(rng.integers(0, W * 16)), int(rng.integers(0, H * 16)))
        v = float(rng.power(0.35))
        v = (1 - v) * 0.75 * strength + 0.05
        cv2.circle(img, p, int(rng.uniform(8, 22)), mix((200, 215, 245), v), -1, cv2.LINE_AA, 4)
    return img


@lru_cache(maxsize=4096)
def _sprite(text, size, font):
    f = ImageFont.truetype(font, size)
    box = f.getbbox(text)
    asc, desc = f.getmetrics()
    w, h = max(1, box[2] + 4), asc + desc + 4
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text((2, 2), text, font=f, fill=255)
    return np.asarray(m, np.float32) / 255.0, int(round(f.getlength(text))), asc


class Canvas:
    def __init__(self, base):
        self.img = base.copy()

    def text(self, x, y, s, size=34, color=WHITE, anchor="l", font=SANS, alpha=1.0):
        if alpha <= 0.01 or not s:
            return 0
        m, w, asc = _sprite(s, size, font)
        x = int(x - (w / 2 if anchor == "c" else w if anchor == "r" else 0)) - 2
        y = int(y - asc / 2 - size * 0.12) - 2
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + m.shape[1]), min(H, y + m.shape[0])
        if x1 <= x0 or y1 <= y0:
            return w
        a = m[y0 - y:y1 - y, x0 - x:x1 - x, None] * min(1.0, alpha)
        roi = self.img[y0:y1, x0:x1].astype(np.float32)
        self.img[y0:y1, x0:x1] = (roi * (1 - a) + np.array(color, np.float32) * a + 0.5).astype(np.uint8)
        return w

    def line(self, p, q, color=WHITE, width=3, alpha=1.0):
        if alpha > 0.01:
            cv2.line(self.img, (int(p[0] * 16), int(p[1] * 16)), (int(q[0] * 16), int(q[1] * 16)), mix(color, alpha), max(1, int(width)), cv2.LINE_AA, 4)

    def dashed(self, pts, color=WHITE, width=3, alpha=1.0, dash=14, gap=10):
        acc = 0.0
        for a, b in zip(pts[:-1], pts[1:]):
            a, b = np.array(a, float), np.array(b, float)
            d = np.linalg.norm(b - a)
            s = 0.0
            while s < d:
                phase = acc % (dash + gap)
                on = phase < dash
                step = min(d - s, (dash - phase) if on else (dash + gap - phase))
                step = max(step, 0.5)
                if on:
                    self.line(a + (b - a) * s / d, a + (b - a) * min(d, s + step) / d, color, width, alpha)
                s += step
                acc += step

    def path(self, pts, color=WHITE, width=3, alpha=1.0, frac=1.0, closed=False):
        if alpha <= 0.01 or len(pts) < 2 or frac <= 0:
            return
        pts = np.asarray(pts, float)
        if frac < 1:
            seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
            cum = np.concatenate([[0], np.cumsum(seg)])
            L = cum[-1] * frac
            k = int(np.searchsorted(cum, L)) - 1
            k = max(0, min(k, len(pts) - 2))
            end = pts[k] + (pts[k + 1] - pts[k]) * ((L - cum[k]) / max(seg[k], 1e-6))
            pts = np.vstack([pts[:k + 1], end])
        cv2.polylines(self.img, [(pts * 16).astype(np.int32)], closed, mix(color, alpha), max(1, int(width)), cv2.LINE_AA, 4)

    def poly(self, pts, color, alpha=1.0):
        if alpha > 0.01:
            cv2.fillPoly(self.img, [(np.asarray(pts, float) * 16).astype(np.int32)], mix(color, alpha), cv2.LINE_AA, 4)

    def rect(self, x0, y0, x1, y1, color, alpha=1.0, width=-1):
        if alpha > 0.01 and x1 > x0 and y1 > y0:
            cv2.rectangle(self.img, (int(x0), int(y0)), (int(x1), int(y1)), mix(color, alpha), width, cv2.LINE_AA)

    def circle(self, x, y, r, color=WHITE, alpha=1.0, width=-1):
        if alpha > 0.01 and r > 0:
            cv2.circle(self.img, (int(x * 16), int(y * 16)), int(r * 16), mix(color, alpha), width, cv2.LINE_AA, 4)

    def ellipse(self, x, y, rx, ry, angle=0, color=WHITE, alpha=1.0, width=-1, a0=0, a1=360):
        if alpha > 0.01:
            cv2.ellipse(self.img, (int(x * 16), int(y * 16)), (int(rx * 16), int(ry * 16)), angle, a0, a1, mix(color, alpha), width, cv2.LINE_AA, 4)

    def glow(self, x, y, r, color, alpha=1.0):
        """Additive soft light."""
        if alpha <= 0.01 or r < 2:
            return
        R = int(r * 2.2)
        x0, y0 = max(0, int(x) - R), max(0, int(y) - R)
        x1, y1 = min(W, int(x) + R), min(H, int(y) + R)
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.ogrid[y0:y1, x0:x1]
        g = np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (r * r))).astype(np.float32)[..., None] * alpha
        roi = self.img[y0:y1, x0:x1].astype(np.float32)
        self.img[y0:y1, x0:x1] = np.clip(roi + g * np.array(color, np.float32), 0, 255).astype(np.uint8)

    def arrow(self, p, q, color=WHITE, width=3, alpha=1.0, head=14):
        self.line(p, q, color, width, alpha)
        p, q = np.array(p, float), np.array(q, float)
        d = q - p
        n = np.linalg.norm(d)
        if n < 4:
            return
        d /= n
        s = np.array([-d[1], d[0]])
        self.poly([q + d * 3, q - d * head + s * head * 0.6, q - d * head - s * head * 0.6], color, alpha)

    def axes(self, x0, y0, x1, y1, xlabel, ylabel, alpha=1.0):
        self.arrow((x0, y1), (x1 + 20, y1), GREY, 3, alpha)
        self.arrow((x0, y1), (x0, y0 - 20), GREY, 3, alpha)
        self.text((x0 + x1) / 2, y1 + 52, xlabel, 30, GREY, "c", alpha=alpha)
        self.text(x0 - 8, y0 - 52, ylabel, 30, GREY, "l", alpha=alpha)
