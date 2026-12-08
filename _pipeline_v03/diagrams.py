"""Original animated schematics for Video 02 (The Moon). Each diagram: f(canvas, t_seconds).

The small Moon discs are drawn from NASA's LRO colour map (CGI Moon Kit, NASA SVS 4720).
Anything illustrative or not to scale says so on screen.
Preview: python diagrams.py OUTDIR [name ...]
"""
import math
import sys
from functools import lru_cache

import cv2
import numpy as np

from common import ASSETS
from gfx import (AMBER, BLUE, DIM, GREEN, GREY, RED, SERIF, SERIF_I, SANS_B, VIOLET, WHITE, Canvas, ease, starfield)

REG = {}
TAU = 2 * math.pi
EARTH = (70, 130, 220)
SUN = (255, 214, 140)


def diagram(title, note="Schematic · not to scale"):
    def wrap(fn):
        REG[fn.__name__] = (title, note, fn)
        return fn
    return wrap


@lru_cache(maxsize=1)
def _field():
    return np.pad(starfield(11, 500, 0.7), ((0, 120), (0, 240), (0, 0)), mode="reflect")


def base(t=0.0):
    """Very slow drift of the star background so held diagrams never freeze."""
    M = np.float32([[1, 0, -((2.4 * t) % 236)], [0, 1, -((1.0 * t) % 116)]])
    return cv2.warpAffine(_field(), M, (1920, 1080), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def frame(name, t):
    title, note, fn = REG[name]
    c = Canvas(base(t))
    a = ease(t, 0.1, 0.9)
    c.line((140, 112), (140 + 70 * a, 112), AMBER, 4, a)
    c.text(140, 150, title, 50, WHITE, "l", SERIF, a)
    fn(c, t)
    c.text(1780, 1032, note, 26, GREY, "r", alpha=ease(t, 0.3, 1))
    return c.img


# ---------------- helpers ----------------
@lru_cache(maxsize=1)
def _moon_tex():
    im = cv2.imread(str(ASSETS / "Data" / "lroc_color_2k.jpg"))[..., ::-1].astype(np.float32) / 255
    return np.where(im <= 0.04045, im / 12.92, ((im + 0.055) / 1.055) ** 2.4).astype(np.float32)


@lru_cache(maxsize=64)
def _moon_sprite(r, sun_deg, lon0):
    """Orthographic Moon disc of radius r px; sun_deg is the direction of sunlight in the image plane
    (0 = from the right, 90 = from the top), None for full illumination. Returns RGBA float32."""
    n = 2 * r + 4
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xx - n / 2 + 0.5) / r, -(yy - n / 2 + 0.5) / r
    rr = x * x + y * y
    z = np.sqrt(np.clip(1 - rr, 0, 1))
    alpha = np.clip((1 - np.sqrt(rr)) * r + 0.5, 0, 1)
    lat = np.arcsin(np.clip(y, -1, 1))
    lon = np.arctan2(x, z) + math.radians(lon0)
    tex = _moon_tex()
    mx = ((lon / TAU + 0.5) % 1 * tex.shape[1]).astype(np.float32)
    my = ((0.5 - lat / math.pi) * tex.shape[0]).astype(np.float32)
    col = cv2.remap(tex, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    if sun_deg is None:
        shade = 0.55 + 0.45 * z
    else:
        sx, sy = math.cos(math.radians(sun_deg)), math.sin(math.radians(sun_deg))
        mu = np.clip(x * sx + y * sy, 0, 1)
        shade = np.clip(mu * 6, 0, 1) * (0.5 + 0.5 * mu) + 0.03
    lin = np.clip(col * shade[..., None] * 1.25, 0, 1)
    rgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(np.clip(lin, 0.0031308, None), 1 / 2.4) - 0.055)
    return np.dstack([rgb * 255, alpha]).astype(np.float32)


def moon(c, x, y, r, alpha=1.0, sun=None, lon0=0.0):
    if alpha <= 0.01 or r < 2:
        return
    spr = _moon_sprite(int(r), None if sun is None else int(round(sun)) % 360, int(round(lon0)) % 360)
    n = spr.shape[0]
    x0, y0 = int(x - n / 2), int(y - n / 2)
    a0, b0 = max(0, x0), max(0, y0)
    a1, b1 = min(c.img.shape[1], x0 + n), min(c.img.shape[0], y0 + n)
    if a1 <= a0 or b1 <= b0:
        return
    s = spr[b0 - y0:b1 - y0, a0 - x0:a1 - x0]
    a = s[..., 3:] * alpha
    roi = c.img[b0:b1, a0:a1].astype(np.float32)
    c.img[b0:b1, a0:a1] = (roi * (1 - a) + s[..., :3] * a + 0.5).astype(np.uint8)


def earth(c, x, y, r, alpha=1.0):
    """Plain, softly shaded Earth disc (schematic)."""
    c.glow(x, y, r * 1.35, (40, 80, 160), 0.35 * alpha)
    c.circle(x, y, r, (34, 78, 150), alpha)
    c.circle(x - r * 0.18, y - r * 0.18, r * 0.78, (58, 112, 190), 0.6 * alpha)
    c.circle(x - r * 0.3, y - r * 0.3, r * 0.45, (90, 145, 215), 0.35 * alpha)
    c.ellipse(x, y, r * 0.95, r * 0.95, 0, (225, 235, 250), 0.25 * alpha, max(1, int(r * 0.06)), 200, 320)


def sun(c, x, y, r, alpha=1.0):
    c.glow(x, y, r * 2.2, SUN, 0.7 * alpha)
    c.circle(x, y, r, (255, 236, 190), alpha)


def card(c, x, y, w, h, head, lines, color, a):
    c.rect(x, y, x + w, y + h, (20, 30, 52), a)
    c.rect(x, y, x + w, y + 5, color, a)
    c.text(x + 28, y + 58, head, 34, color, font=SANS_B, alpha=a)
    for i, s in enumerate(lines):
        c.text(x + 28, y + 118 + i * 46, s, 28, WHITE, alpha=a)


def timeline(c, t, items, y=560, x0=200, x1=1720):
    c.line((x0, y), (x0 + (x1 - x0) * ease(t, 0.5, 3), y), DIM, 4)
    n = len(items)
    for i, (head, sub, col) in enumerate(items):
        x = x0 + 40 + (x1 - x0 - 80) * i / (n - 1)
        a = ease(t, 1.0 + i * 1.4, 1.0)
        up = i % 2 == 0
        yy = y - 130 if up else y + 130
        c.line((x, y), (x, yy + (42 if up else -42)), DIM, 2, a)
        c.glow(x, y, 16, col, 0.5 * a)
        c.circle(x, y, 10, col, a)
        c.text(x, yy - (34 if up else -4), head, 31, col, "c", SANS_B, a)
        for j, s in enumerate(sub.split("\n")):
            c.text(x, yy + (6 if up else 46) + j * 34, s, 26, WHITE, "c", alpha=a)


# ---------------- chapter 1 ----------------
@diagram("Earth and Moon to scale", "Sizes and distance to the same scale · average distance")
def earth_moon_scale(c, t):
    y, ex, mx = 560, 210, 1710
    er = 25                                     # Earth diameter 50 px -> distance ~30 Earth widths
    a = ease(t, 0.6, 1)
    earth(c, ex, y, er, a)
    moon(c, mx, y, 7, ease(t, 1.2, 1))
    d = ease(t, 2, 4)
    c.line((ex + 34, y), (ex + 34 + (mx - ex - 48) * d, y), DIM, 2)
    for k in range(1, 31):
        xk = ex + k * 50
        if (xk - ex) / (mx - ex) <= d:
            c.line((xk, y - 8), (xk, y + 8), DIM, 2)
    c.text(ex, y + 70, "Earth", 32, BLUE, "c", alpha=a)
    c.text(mx, y + 70, "Moon", 32, WHITE, "c", alpha=ease(t, 1.2, 1))
    c.text(960, y - 90, "about 384,400 km", 40, AMBER, "c", SANS_B, ease(t, 6, 1))
    c.text(960, y - 40, "about thirty Earths would fit in the gap", 30, WHITE, "c", alpha=ease(t, 7, 1))
    c.text(960, 820, "Light covers the distance in about 1.3 seconds", 32, GREY, "c", SERIF_I, ease(t, 9, 1.5))


@diagram("Closest and farthest", "Orbit shape exaggerated · disc sizes to scale")
def perigee_apogee(c, t):
    a = ease(t, 0.5, 1)
    cx, cy = 960, 480
    c.ellipse(cx, cy, 560, 220, 0, DIM, a, 2)
    earth(c, cx - 200, cy, 34, a)
    ang = TAU * (t / 18.0)
    moon(c, cx + 560 * math.cos(ang), cy + 220 * math.sin(ang), 14, a)
    c.text(cx - 200 - 560 + 200 - 40, cy + 10, "closest", 30, AMBER, "r", alpha=ease(t, 2, 1))
    c.text(cx + 600, cy + 10, "farthest", 30, BLUE, "l", alpha=ease(t, 2, 1))
    b = ease(t, 4, 1.5)
    moon(c, 700, 860, 56, b)
    moon(c, 1220, 860, 50, b)
    c.text(700, 960, "about 363,000 km", 30, AMBER, "c", alpha=b)
    c.text(1220, 960, "about 405,000 km", 30, BLUE, "c", alpha=b)
    c.text(960, 865, "more than a tenth wider", 32, WHITE, "c", SANS_B, ease(t, 6, 1))


@diagram("Why we always see the same face", "Schematic · one rotation for every orbit")
def tidal_lock(c, t):
    cx, cy, R = 960, 590, 300
    a = ease(t, 0.5, 1)
    earth(c, cx, cy, 70, a)
    c.ellipse(cx, cy, R, R, 0, DIM, a, 2)
    ang = TAU * t / 16
    mx, my = cx + R * math.cos(ang), cy + R * math.sin(ang)
    face = math.degrees(math.atan2(cy - my, cx - mx))
    moon(c, mx, my, 34, a, sun=None)
    fx, fy = mx + 30 * math.cos(math.radians(face)), my + 30 * math.sin(math.radians(face))
    c.line((mx, my), (fx, fy), AMBER, 4, a)
    c.circle(fx, fy, 6, AMBER, a)
    c.text(cx, cy + 370, "The marked side always faces Earth: the Moon turns once per orbit", 32, WHITE, "c", alpha=ease(t, 3, 1))
    c.text(1620, 300, "the near side", 30, AMBER, "c", alpha=ease(t, 2, 1))


@diagram("Peaks catching the sunrise", "Profile view · heights greatly exaggerated")
def terminator_peaks(c, t):
    a = ease(t, 0.5, 1)
    ys = 760
    xs = np.linspace(140, 1780, 300)
    prof = ys - 40 * np.sin(xs / 90) - 30 * np.sin(xs / 37 + 1)
    for px, h in ((1120, 260), (1380, 330), (1560, 220)):
        prof -= h * np.exp(-((xs - px) / 45) ** 2)
    lit_x = 900
    c.poly([(xs[0], 1000)] + list(zip(xs, prof)) + [(xs[-1], 1000)], (36, 38, 46), a)
    day = [(x, y) for x, y in zip(xs, prof) if x <= lit_x]
    c.path(day, (210, 205, 190), 5, a)
    sun_y = ys - 140 + 240 * (1 - ease(t, 1, 8))
    for k in range(9):
        yy = sun_y - 90 + k * 22
        c.line((140, yy), (1780, yy - 120), (255, 214, 140), 1, 0.25 * ease(t, 1.5, 1))
    for px, h in ((1120, 260), (1380, 330), (1560, 220)):
        top = ys - h - 40
        lit = ease(t, 3 + (px - 1100) / 300, 1.5)
        c.glow(px, top + 30, 60, SUN, 0.6 * lit)
        c.circle(px, top + 28, 8, SUN, lit)
    c.text(520, 940, "day", 34, AMBER, "c", alpha=a)
    c.text(1400, 940, "night", 34, GREY, "c", alpha=a)
    c.text(lit_x, 400, "terminator", 30, WHITE, "c", alpha=ease(t, 2, 1))
    c.line((lit_x, 430), (lit_x, 690), WHITE, 2, ease(t, 2, 1))
    c.text(1360, 300, "Mountain tops lit beyond the terminator, as Galileo described", 30, WHITE, "c", SERIF_I, ease(t, 6, 1.5))


# ---------------- chapter 2 ----------------
@diagram("The giant impact idea", "Leading hypothesis · schematic · not to scale")
def giant_impact(c, t):
    p1, p2, p3 = ease(t, 0.5, 3), ease(t, 4, 3), ease(t, 8, 4)
    ex, ey = 960, 590
    c.glow(ex, ey, 220, (200, 90, 40), 0.35 * (1 - p3 * 0.6))
    c.circle(ex, ey, 150, (150, 80, 50), 1)
    c.circle(ex, ey, 150, (230, 120, 60), 0.6 * p2 * (1 - p3), 6)
    tx = 1650 - 520 * p1
    if p2 < 0.95:
        c.circle(tx, ey - 150 + 40 * p1, 80 * (1 - p2), (180, 150, 120), 1)
    rng = np.random.default_rng(3)
    for k in range(220):
        ang = rng.uniform(0, TAU)
        rad = 230 + rng.normal(0, 30) + 120 * p3 * rng.random()
        sp = 0.6 + 0.4 * rng.random()
        x = ex + math.cos(ang + t * 0.15 * sp) * rad
        y = ey + math.sin(ang + t * 0.15 * sp) * rad * 0.35
        c.circle(x, y, 3 + 3 * rng.random(), (220, 170, 120), p2 * (1 - 0.8 * p3))
    if p3 > 0:
        mxx = ex + 420 * math.cos(t * 0.2)
        myy = ey + 120 * math.sin(t * 0.2)
        c.circle(mxx, myy, 46 * p3, (190, 180, 165), p3)
    c.text(1500, 300, "a Mars-sized body", 30, WHITE, "c", alpha=p1 * (1 - p2))
    c.text(960, 900, "debris disc forms", 32, AMBER, "c", alpha=p2 * (1 - p3))
    c.text(960, 900, "the Moon gathers from the disc", 32, WHITE, "c", alpha=p3)


@diagram("A chemical fingerprint", "Illustrative · positions show the idea, not measured values")
def isotopes(c, t):
    x0, x1, y0, y1 = 360, 1560, 330, 830
    c.axes(x0, y0, x1, y1, "one oxygen isotope ratio", "another ratio", ease(t, 0.4, 1))
    c.line((x0 + 60, y1 - 60), (x1 - 60, y0 + 60), DIM, 2, ease(t, 1, 1))
    pts = [("Earth", 0.48, 0.5, BLUE), ("Moon", 0.5, 0.52, WHITE), ("Mars", 0.7, 0.62, RED), ("some meteorites", 0.25, 0.18, AMBER), ("other meteorites", 0.82, 0.86, VIOLET)]
    for i, (n, u, v, col) in enumerate(pts):
        a = ease(t, 2 + i * 1.2, 1)
        x, y = x0 + (x1 - x0) * u, y1 - (y1 - y0) * v
        c.glow(x, y, 26, col, 0.5 * a)
        c.circle(x, y, 13, col, a)
        c.text(x + (24 if n != "Earth" else -24), y - 30, n, 30, col, "l" if n != "Earth" else "r", alpha=a)
    c.text(960, 960, "Earth and Moon match almost exactly; other bodies differ", 32, WHITE, "c", SERIF_I, ease(t, 8, 1.5))


@diagram("A magma ocean", "Schematic cross-section · thicknesses not to scale")
def magma_ocean(c, t):
    cx, cy, R = 960, 1260, 860
    k = ease(t, 1, 12)
    c.circle(cx, cy, R, (120, 70, 55), 1)
    c.circle(cx, cy, R - 230, (90, 70, 60), 1)
    c.circle(cx, cy, R, (240, 120, 60), 0.5 * (1 - k), 230 * 2)
    crust = 6 + 60 * k
    c.circle(cx, cy, R, (220, 214, 200), 1, int(crust))
    rng = np.random.default_rng(5)
    for i in range(160):
        ang = rng.uniform(-1.1, 1.1) - math.pi / 2
        heavy = i % 2 == 0
        ph = (t * 0.06 + rng.random()) % 1
        rad = R - 60 - (150 * ph if heavy else 150 * (1 - ph))
        col = (60, 110, 70) if heavy else (235, 230, 215)
        c.circle(cx + math.cos(ang) * rad, cy + math.sin(ang) * rad, 5, col, 0.8 * (1 - k * 0.5))
    c.text(300, 300, "light crystals float up", 30, (235, 230, 215), alpha=ease(t, 2, 1))
    c.text(300, 350, "and build the pale crust", 30, (235, 230, 215), alpha=ease(t, 2, 1))
    c.text(1620, 300, "dense crystals sink", 30, (120, 190, 130), "r", alpha=ease(t, 3, 1))
    c.text(960, 520, "molten outer layer", 32, AMBER, "c", alpha=ease(t, 1, 1) * (1 - k))


@diagram("Inside the Moon", "Approximate · from seismic, gravity and rotation data")
def moon_interior(c, t):
    cx, cy, R = 760, 590, 400
    layers = [(1.0, (180, 175, 165), "crust", "tens of kilometres thick"), (0.97, (130, 95, 70), "mantle", ""),
              (0.28, (200, 120, 70), "partly molten layer", ""), (0.19, (230, 160, 70), "fluid outer core", "about 330 km radius"),
              (0.138, (250, 210, 120), "solid inner core", "about 240 km radius")]
    for i, (f, col, name, sub) in enumerate(layers):
        a = ease(t, 0.5 + i * 1.2, 1)
        c.circle(cx, cy, R * f, col, a)
        y = 300 + i * 120
        c.line((cx + R * f * 0.7, cy - R * f * 0.7 if i == 0 else cy - R * f * 0.5), (1260, y), DIM, 2, a)
        c.text(1280, y - 4, name, 32, col, font=SANS_B, alpha=a)
        if sub:
            c.text(1280, y + 36, sub, 26, GREY, alpha=a)


@diagram("A Moon that was once much closer", "Schematic · distances not to scale")
def moon_closer(c, t):
    ex, ey = 520, 590
    earth(c, ex, ey, 80, ease(t, 0.3, 1))
    p = ease(t, 1.5, 12)
    d = 230 + 900 * p
    r = 70 - 40 * p
    moon(c, ex + d, ey, r, 1)
    c.dashed([(ex + 100, ey + 160), (ex + d, ey + 160)], DIM, 2, 1)
    c.text(ex + 230, ey - 170, "long ago: much closer, larger in the sky", 30, AMBER, "c", alpha=1 - ease(t, 4, 1))
    c.text(1300, ey - 170, "today: about 384,400 km", 32, WHITE, "c", alpha=ease(t, 10, 1))
    c.text(960, 930, "Still moving away, about 3.8 centimetres each year", 32, GREY, "c", SERIF_I, ease(t, 11, 1.5))


# ---------------- chapter 3 ----------------
@diagram("Mascons: hidden mass under the seas", "Schematic cross-section · effect greatly exaggerated")
def mascon(c, t):
    a = ease(t, 0.5, 1)
    xs = np.linspace(160, 1760, 200)
    surf = 700 - 60 * np.exp(-((xs - 960) / 420) ** 2)
    c.poly([(160, 1000)] + list(zip(xs, surf)) + [(1760, 1000)], (110, 100, 90), a)
    c.ellipse(960, 660, 380, 60, 0, (60, 60, 70), ease(t, 1.5, 1))
    c.ellipse(960, 860, 300, 90, 0, (150, 80, 60), ease(t, 2.5, 1))
    c.text(960, 665, "dense lava fill", 28, WHITE, "c", alpha=ease(t, 1.5, 1))
    c.text(960, 865, "uplifted dense mantle", 28, WHITE, "c", alpha=ease(t, 2.5, 1))
    pth = [(x, 380 + 40 * math.exp(-((x - 960) / 260) ** 2) * ease(t, 4, 2)) for x in np.linspace(200, 1720, 80)]
    c.path(pth, BLUE, 3, ease(t, 3.5, 1))
    u = (t * 0.07) % 1
    sx = 200 + 1520 * u
    c.circle(sx, 380 + 40 * math.exp(-((sx - 960) / 260) ** 2) * ease(t, 4, 2), 10, WHITE, ease(t, 3.5, 1))
    c.text(960, 300, "an orbiting spacecraft is tugged downward", 30, BLUE, "c", alpha=ease(t, 5, 1))


# ---------------- chapter 4 ----------------
@diagram("How an impact crater forms", "Schematic sequence · not to scale")
def impact_steps(c, t):
    names = ["contact", "shock and excavation", "ejecta curtain", "final crater"]
    for i, n in enumerate(names):
        a = ease(t, 0.6 + i * 2.2, 1)
        x = 300 + i * 440
        y = 640
        c.line((x - 180, y), (x + 180, y), (150, 140, 125), 4, a)
        if i == 0:
            c.circle(x - 60, y - 120, 22, (200, 180, 150), a)
            c.arrow((x - 160, y - 220), (x - 80, y - 140), WHITE, 3, a)
        if i == 1:
            c.ellipse(x, y, 110, 70, 0, (240, 160, 80), a, 4, 0, 180)
            c.ellipse(x, y, 160, 110, 0, (240, 160, 80), 0.5 * a, 2, 0, 180)
        if i == 2:
            c.ellipse(x, y, 120, 70, 0, (40, 36, 34), a, -1, 0, 180)
            for s in (-1, 1):
                c.line((x + s * 120, y), (x + s * 190, y - 170), (200, 180, 150), 6, a)
        if i == 3:
            c.ellipse(x, y, 140, 60, 0, (40, 36, 34), a, -1, 0, 180)
            c.ellipse(x, y, 140, 60, 0, (190, 180, 165), a, 3, 0, 180)
            c.line((x - 175, y - 16), (x - 140, y), (190, 180, 165), 4, a)
            c.line((x + 175, y - 16), (x + 140, y), (190, 180, 165), 4, a)
        c.text(x, y + 140, n, 30, WHITE, "c", SANS_B, a)
        c.text(x, y + 180, f"{i + 1}", 28, AMBER, "c", alpha=a)
    c.text(960, 330, "The energy is released almost instantly, like an explosion", 32, GREY, "c", SERIF_I, ease(t, 9, 1.5))


@diagram("Craters as clocks", "Schematic · calibrated with Apollo and Luna sample ages")
def crater_count(c, t):
    rng = np.random.default_rng(7)
    for j, (x0, n, lab, col) in enumerate(((260, 18, "younger surface", BLUE), (1060, 150, "older surface", AMBER))):
        a = ease(t, 0.5 + j * 2, 1)
        c.rect(x0, 290, x0 + 600, 890, (60, 60, 66), a)
        for k in range(n):
            r = 4 + 40 * rng.random() ** 3
            x, y = x0 + 20 + 560 * rng.random(), 310 + 560 * rng.random()
            if ease(t, 1 + j * 2 + k * 0.02, 0.3) > 0:
                c.circle(x, y, r, (30, 30, 34), a)
                c.circle(x, y, r, (150, 150, 155), a, 2)
        c.text(x0 + 300, 960, lab, 32, col, "c", SANS_B, a)
    c.text(960, 240, "More craters per area means longer exposure", 32, WHITE, "c", SERIF_I, ease(t, 6, 1))


@diagram("A new crater, seen twice", "Schematic · after the March 2013 flash and LRO's later images")
def impact_flash(c, t):
    a = ease(t, 0.5, 1)
    c.rect(220, 330, 820, 850, (58, 58, 62), a)
    c.rect(1100, 330, 1700, 850, (58, 58, 62), a)
    rng = np.random.default_rng(2)
    for k in range(40):
        x, y, r = rng.random() * 560 + 240, rng.random() * 480 + 350, 3 + 14 * rng.random() ** 3
        for dx in (0, 880):
            c.circle(x + dx, y, r, (35, 35, 38), a)
    fl = ease(t, 2, 0.3) * (1 - ease(t, 2.6, 1.2))
    c.glow(520, 590, 90, (255, 250, 220), fl)
    n = ease(t, 5, 1.2)
    c.circle(1400, 590, 22, (30, 30, 33), n)
    c.circle(1400, 590, 22, (220, 220, 220), n, 3)
    c.glow(1400, 590, 60, (190, 190, 190), 0.35 * n)
    c.text(520, 920, "a flash seen from Earth", 30, WHITE, "c", alpha=a)
    c.text(1400, 920, "later: a fresh crater about 18 m wide", 30, AMBER, "c", alpha=n)
    c.arrow((860, 590), (1060, 590), GREY, 3, ease(t, 4, 1))


# ---------------- chapter 5 ----------------
@diagram("Pits, skylights and lava tubes", "Schematic cross-section · not to scale")
def lava_tube(c, t):
    a = ease(t, 0.5, 1)
    c.rect(140, 470, 1780, 1000, (90, 82, 74), a)
    c.rect(140, 460, 1780, 474, (150, 140, 125), a)
    tube = ease(t, 1.5, 2)
    c.ellipse(1060, 760, 620 * tube, 110, 0, (20, 18, 20), a)
    c.rect(800, 460, 960, 760, (20, 18, 20), ease(t, 3, 1))
    c.poly([(800, 760), (960, 760), (940, 700), (820, 700)], (120, 110, 100), ease(t, 3, 1))
    c.text(880, 410, "pit, or skylight", 30, AMBER, "c", SANS_B, ease(t, 3.5, 1))
    c.text(1350, 760, "possible empty lava tube", 30, WHITE, "c", alpha=ease(t, 5, 1))
    c.text(960, 300, "Roof collapse can open a doorway into a buried tube", 32, GREY, "c", SERIF_I, ease(t, 7, 1.5))


# ---------------- chapter 8 ----------------
@diagram("Near side and far side crust", "Schematic · crust thickness exaggerated")
def crust_section(c, t):
    cx, cy, R = 960, 590, 330
    a = ease(t, 0.5, 1)
    c.circle(cx, cy, R, (180, 176, 166), a)
    th = ease(t, 1.5, 2)
    c.circle(cx - 55 * th, cy, R - 30 - 35 * th, (130, 95, 70), a)
    earth(c, 220, cy, 60, ease(t, 1, 1))
    c.text(220, cy + 110, "Earth", 30, BLUE, "c", alpha=ease(t, 1, 1))
    c.text(cx - R - 40, cy - 250, "near side: thinner crust", 30, AMBER, "r", alpha=ease(t, 3, 1))
    c.text(cx + R + 40, cy - 250, "far side: thicker crust", 30, WHITE, "l", alpha=ease(t, 3.5, 1))
    c.text(960, 980, "Magma reached the surface more easily on the near side", 30, GREY, "c", SERIF_I, ease(t, 5, 1.5))


# ---------------- chapter 9 ----------------
@diagram("LCROSS: a test for buried ice", "Schematic · October 2009 · not to scale")
def lcross(c, t):
    a = ease(t, 0.5, 1)
    xs = np.linspace(160, 1760, 160)
    gr = 700 + 180 * np.exp(-((xs - 960) / 300) ** 4) - 30 * np.exp(-((np.abs(xs - 960) - 330) / 40) ** 2)
    c.poly([(160, 1000)] + list(zip(xs, gr)) + [(1760, 1000)], (70, 68, 72), a)
    c.poly([(x, y) for x, y in zip(xs, gr) if 700 <= x <= 1220] + [(1220, 1000), (700, 1000)], (22, 22, 27), a)
    c.text(960, 980, "permanently shadowed crater floor", 28, GREY, "c", alpha=a)
    u = ease(t, 1, 3)
    c.circle(960 + 500 * (1 - u), 200 + 500 * u, 10, WHITE, a * (1 - ease(t, 4, 0.2)))
    pl = ease(t, 4, 3)
    for k in range(60):
        ang = math.radians(60 + 60 * (k / 59))
        r = 320 * pl * (0.6 + 0.4 * ((k * 37) % 11) / 11)
        x, y = 960 + math.cos(ang) * r * (1 if k % 2 else -1), 700 - math.sin(ang) * r
        c.circle(x, y, 4, (220, 210, 190), 0.8 * pl * (1 - ease(t, 9, 2)))
    c.text(1300, 360, "rocket stage strikes", 28, WHITE, alpha=ease(t, 1, 1) * (1 - ease(t, 5, 1)))
    s = ease(t, 6, 3)
    c.circle(1200 - 240 * s, 200 + 300 * s, 9, BLUE, ease(t, 5.5, 1))
    c.text(1240, 300, "LCROSS flies through the plume, measuring it", 28, BLUE, alpha=ease(t, 6, 1))
    c.text(960, 230, "Water was detected in the debris", 32, AMBER, "c", SANS_B, ease(t, 10, 1))


@diagram("Where could the polar water come from?", "Several sources are possible · schematic")
def water_sources(c, t):
    xs = np.linspace(160, 1760, 160)
    gr = 700 + 180 * np.exp(-((xs - 960) / 330) ** 4) - 30 * np.exp(-((np.abs(xs - 960) - 360) / 40) ** 2)
    c.poly([(160, 1000)] + list(zip(xs, gr)) + [(1760, 1000)], (70, 68, 72), 1)
    c.poly([(x, y) for x, y in zip(xs, gr) if 680 <= x <= 1240] + [(1240, 1000), (680, 1000)], (22, 22, 27), 1)
    c.ellipse(960, 860, 300, 30, 0, (190, 220, 255), ease(t, 9, 1.5))
    items = [((300, 260), "comets and asteroids", AMBER), ((960, 230), "hydrogen in the solar wind", SUN), ((1620, 260), "gases from inside the Moon", RED)]
    for i, (p, lab, col) in enumerate(items):
        a = ease(t, 1 + i * 2, 1)
        c.text(p[0], p[1], lab, 30, col, "c", SANS_B, a)
        end = (960 + (p[0] - 960) * 0.25, 820) if i != 2 else (1250, 800)
        if i == 2:
            c.arrow((1500, 1000), end, col, 3, a)
        else:
            c.arrow((p[0], p[1] + 40), end, col, 3, a)
    c.text(960, 960, "cold trap", 30, (190, 220, 255), "c", alpha=ease(t, 9, 1.5))


# ---------------- chapter 10 ----------------
@diagram("One lunar day", "About 29.5 Earth days from sunrise to sunrise")
def lunar_day(c, t):
    x0, x1, y = 200, 1720, 640
    p = ease(t, 0.8, 2)
    c.rect(x0, y - 30, x0 + (x1 - x0) / 2 * p, y + 30, (230, 190, 110), 0.85)
    c.rect((x0 + x1) / 2, y - 30, (x0 + x1) / 2 + (x1 - x0) / 2 * ease(t, 3, 2), y + 30, (40, 50, 80), 0.95)
    c.text((x0 * 3 + x1) / 4, y + 90, "about two weeks of daylight", 30, AMBER, "c", alpha=ease(t, 2, 1))
    c.text((x0 + x1 * 3) / 4, y + 90, "about two weeks of night", 30, BLUE, "c", alpha=ease(t, 4, 1))
    u = (t / 24) % 1
    ang = math.pi * min(1, u * 2)
    if u < 0.5:
        sun(c, 960 - 600 * math.cos(ang), 520 - 260 * math.sin(ang), 22, ease(t, 1, 1))
    c.rect(x0, y + 160, x0 + (x1 - x0) / 29.5, y + 190, BLUE, ease(t, 6, 1))
    c.text(x0 + 60, y + 176, "one Earth day, to the same scale", 26, WHITE, alpha=ease(t, 6, 1))


@diagram("Surface temperature through a lunar day", "Near the equator · approximate values from LRO Diviner")
def temperature(c, t):
    x0, x1, y0, y1 = 300, 1600, 280, 860
    c.axes(x0, y0, x1, y1, "lunar day  (about 29.5 Earth days)", "temperature", ease(t, 0.4, 1))
    def ty(v):
        return y1 - (v + 180) / 320 * (y1 - y0)
    for v in (-150, -100, -50, 0, 50, 100):
        c.text(x0 - 14, ty(v), f"{v} °C", 24, GREY, "r", alpha=ease(t, 0.8, 1))
        c.line((x0, ty(v)), (x1, ty(v)), (30, 40, 58), 1, ease(t, 0.8, 1))
    xs = np.linspace(0, 1, 200)
    day = xs < 0.5
    temp = np.where(day, -130 + 250 * np.sin(np.clip(xs / 0.5, 0, 1) * math.pi) ** 0.5, -130 + 40 * np.exp(-(xs - 0.5) * 18))
    pts = [(x0 + (x1 - x0) * x, ty(v)) for x, v in zip(xs, temp)]
    c.path(pts, AMBER, 4, 1, ease(t, 1.5, 6))
    c.text(x0 + (x1 - x0) * 0.25, ty(140), "about 120 °C at noon", 30, AMBER, "c", SANS_B, ease(t, 4, 1))
    c.text(x0 + (x1 - x0) * 0.75, ty(-100), "about −130 °C at night", 30, BLUE, "c", SANS_B, ease(t, 7, 1))


@diagram("Radiation at the surface", "Relative daily dose · after Chang'e 4 measurements (2019) · Earth not to scale")
def radiation(c, t):
    bars = [("Earth's surface", 0.02, GREEN), ("inside the Space Station", 1.0, BLUE), ("the lunar surface", 2.6, AMBER)]
    for i, (lab, v, col) in enumerate(bars):
        a = ease(t, 0.8 + i * 1.5, 1.2)
        y = 380 + i * 170
        c.text(560, y + 22, lab, 32, WHITE, "r", alpha=ease(t, 0.5 + i * 1.5, 1))
        c.rect(600, y - 10, 600 + 420 * v * a, y + 50, col, 0.9)
    c.text(960, 900, "About two to three times the dose inside the station", 32, GREY, "c", SERIF_I, ease(t, 6, 1.5))


# ---------------- chapter 11 ----------------
@diagram("Two tidal bulges", "Bulges greatly exaggerated")
def tides(c, t):
    ex, ey = 760, 590
    s = ease(t, 1, 3)
    c.ellipse(ex, ey, 190 + 70 * s, 190 - 15 * s, 0, (40, 90, 170), 1)
    earth(c, ex, ey, 170, 1)
    moon(c, 1640, ey, 40, ease(t, 0.5, 1))
    ang = t * 0.25
    c.line((ex, ey), (ex + 170 * math.cos(ang), ey + 170 * math.sin(ang)), WHITE, 3, ease(t, 4, 1))
    c.text(ex + 300, ey - 230, "bulge toward the Moon", 30, BLUE, "c", alpha=ease(t, 2, 1))
    c.text(ex - 300, ey - 230, "and away from it", 30, BLUE, "c", alpha=ease(t, 3, 1))
    c.text(960, 930, "As Earth turns, most coasts pass through two high tides a day", 32, GREY, "c", SERIF_I, ease(t, 5, 1.5))


@diagram("Spring tides and neap tides", "Schematic · bulges exaggerated · not to scale")
def spring_neap(c, t):
    for i, (x, lab, aligned) in enumerate(((520, "spring tides: Sun and Moon in line", True), (1400, "neap tides: at right angles", False))):
        a = ease(t, 0.6 + i * 3, 1)
        y = 560
        big = 1.0 if aligned else 0.45
        c.ellipse(x, y, 120 + 70 * big, 120 - 10 * big, 0, (40, 90, 170), a)
        earth(c, x, y, 110, a)
        moon(c, x + 300, y, 26, a) if aligned else moon(c, x, y - 300, 26, a)
        c.text(x, y + 300, lab, 30, WHITE, "c", alpha=a)
    sun(c, 90, 560, 40, ease(t, 0.3, 1))
    c.text(90, 650, "Sun", 28, SUN, "c", alpha=ease(t, 0.3, 1))


@diagram("A slowly lengthening day", "Approximate · from tidal sediment records and laser ranging")
def recession(c, t):
    x0, x1, y0, y1 = 300, 1620, 300, 820
    c.axes(x0, y0, x1, y1, "millions of years ago", "length of day", ease(t, 0.4, 1))
    pts = [(620, 21.9), (400, 22.6), (0, 24.0)]
    def px(my):
        return x1 - my / 700 * (x1 - x0)
    def py(h):
        return y1 - (h - 21) / 3.5 * (y1 - y0)
    for my in (600, 400, 200, 0):
        c.text(px(my), y1 + 26, str(my), 24, GREY, "c", alpha=ease(t, 0.8, 1))
    for h in (22, 23, 24):
        c.text(x0 - 14, py(h), f"{h} h", 24, GREY, "r", alpha=ease(t, 0.8, 1))
    c.path([(px(m), py(h)) for m, h in pts], AMBER, 4, 1, ease(t, 1.5, 4))
    c.circle(px(620), py(21.9), 9, AMBER, ease(t, 1.5, 1))
    c.text(px(620) + 20, py(21.9) - 40, "about 22 hours", 30, AMBER, alpha=ease(t, 2, 1))
    c.text(960, 960, "Meanwhile the Moon recedes about 3.8 cm a year", 32, GREY, "c", SERIF_I, ease(t, 6, 1.5))


@diagram("A coincidence of sizes", "Not to scale")
def eclipse_geometry(c, t):
    a = ease(t, 0.5, 1)
    sun(c, 300, 560, 220, a)
    moon(c, 1240, 560, 26, ease(t, 1.5, 1), sun=180)
    c.circle(1700, 560, 12, BLUE, ease(t, 2, 1))
    c.text(1700, 610, "you", 28, BLUE, "c", alpha=ease(t, 2, 1))
    k = ease(t, 3, 2)
    c.line((300, 340), (1700, 560), (255, 214, 140), 2, 0.6 * k)
    c.line((300, 780), (1700, 560), (255, 214, 140), 2, 0.6 * k)
    c.text(960, 250, "The Sun is about 400 times wider than the Moon,", 32, WHITE, "c", alpha=ease(t, 4, 1))
    c.text(960, 300, "and about 400 times farther away", 32, WHITE, "c", alpha=ease(t, 5, 1))
    c.text(960, 930, "So both look almost the same size in our sky", 32, AMBER, "c", SERIF_I, ease(t, 7, 1.5))


@diagram("The path of earthshine", "Schematic · not to scale")
def earthshine_path(c, t):
    sun(c, 180, 560, 70, ease(t, 0.3, 1))
    earth(c, 1050, 700, 110, ease(t, 0.6, 1))
    moon(c, 1600, 330, 60, ease(t, 0.9, 1), sun=200)
    for i, (p, q, col) in enumerate((((260, 560), (940, 690), SUN), ((1140, 640), (1540, 360), BLUE), ((1560, 400), (1110, 770), (150, 170, 210)))):
        c.arrow(p, q, col, 4, ease(t, 1.5 + i * 2, 1.5))
    c.text(600, 540, "sunlight", 30, SUN, "c", alpha=ease(t, 1.5, 1))
    c.text(1400, 450, "reflected by Earth", 30, BLUE, "c", alpha=ease(t, 3.5, 1))
    c.text(1340, 700, "returned to our eyes", 30, (170, 190, 230), "c", alpha=ease(t, 5.5, 1))


@diagram("Earth's tilt and the Moon", "Schematic · how much the Moon steadies the tilt is debated")
def obliquity(c, t):
    ex, ey = 960, 600
    tilt = math.radians(23.4 + 1.2 * math.sin(t * 0.4))
    earth(c, ex, ey, 160, ease(t, 0.3, 1))
    dx, dy = math.sin(tilt) * 300, math.cos(tilt) * 300
    c.line((ex - dx, ey + dy), (ex + dx, ey - dy), WHITE, 4, ease(t, 1, 1))
    c.dashed([(ex, ey + 300), (ex, ey - 300)], DIM, 2, ease(t, 1.5, 1))
    c.text(ex + 120, ey - 330, "about 23.4°", 32, AMBER, alpha=ease(t, 2, 1))
    moon(c, 1600, 420, 36, ease(t, 3, 1))
    c.text(1600, 500, "the Moon's pull", 28, WHITE, "c", alpha=ease(t, 3, 1))
    c.text(960, 980, "The tilt sets the seasons; the Moon helps keep it from wandering far", 30, GREY, "c", SERIF_I, ease(t, 5, 1.5))


# ---------------- chapter 12 ----------------
@diagram("Recent landings on the Moon", "Selected missions · 2019 to 2025")
def landings_timeline(c, t):
    timeline(c, t, [("2019", "Chang'e 4\nfirst far side landing", AMBER), ("2020", "Chang'e 5\nsample return", AMBER),
                    ("2023", "Chandrayaan-3\nhigh southern latitude", GREEN), ("Jan 2024", "SLIM\nprecise landing", BLUE),
                    ("Feb 2024", "Odysseus\nnear the south pole", VIOLET), ("Jun 2024", "Chang'e 6\nfar side samples", AMBER),
                    ("Mar 2025", "Blue Ghost\nSea of Crises", VIOLET)])


@diagram("Finding a lost lander", "Schematic · not the actual LRO images")
def before_after(c, t):
    rng = np.random.default_rng(9)
    pts = [(rng.random() * 520, rng.random() * 460, 3 + 12 * rng.random() ** 3) for _ in range(50)]
    for j, (x0, lab) in enumerate(((240, "before"), (1160, "after"))):
        a = ease(t, 0.5 + j * 1.5, 1)
        c.rect(x0, 300, x0 + 540, 780, (62, 62, 66), a)
        for x, y, r in pts:
            c.circle(x0 + 10 + x, 310 + y, r, (38, 38, 42), a)
        c.text(x0 + 270, 840, lab, 32, WHITE, "c", SANS_B, a)
    d = ease(t, 4, 1.5)
    c.ellipse(1440, 540, 70, 46, 20, (150, 150, 150), 0.55 * d)
    c.circle(1440, 540, 9, (235, 235, 235), d)
    c.circle(1440, 540, 110, AMBER, d, 3)
    c.text(960, 960, "Comparing freely released images revealed a small new patch of debris", 30, GREY, "c", SERIF_I, ease(t, 6, 1.5))


if __name__ == "__main__":
    out = sys.argv[1]
    names = sys.argv[2:] or list(REG)
    for n in names:
        for tt in (2.0, 12.0):
            cv2.imwrite(f"{out}/{n}_{int(tt):02d}.jpg", frame(n, tt)[..., ::-1])
    print(len(names), "diagrams")
