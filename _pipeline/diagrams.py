"""Original animated schematics for Video 01. Each diagram: f(canvas, t_seconds).

Model curves (expansion histories, supernova magnitudes, densities) are computed from the
Friedmann equations. Anything illustrative is labelled as such on screen.
Preview: python diagrams.py OUTDIR
"""
import math
import sys
from functools import lru_cache

import cv2
import numpy as np

from gfx import (AMBER, BLUE, DIM, GREEN, GREY, RED, SERIF, SERIF_I, SANS_B, SANS_L, VIOLET, WHITE, Canvas, ease, starfield)

REG = {}
TAU = 2 * math.pi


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
    c.text(1780, 1032, note, 24, GREY, "r", alpha=ease(t, 0.3, 1))
    return c.img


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
        a = ease(t, 1.0 + i * 1.5, 1.0)
        up = i % 2 == 0
        yy = y - 120 if up else y + 120
        c.line((x, y), (x, yy + (42 if up else -42)), DIM, 2, a)
        c.glow(x, y, 16, col, 0.5 * a)
        c.circle(x, y, 10, col, a)
        c.text(x, yy - (34 if up else -4), head, 31, col, "c", SANS_B, a)
        for j, s in enumerate(sub.split("\n")):
            c.text(x, yy + (6 if up else 46) + j * 34, s, 25, WHITE, "c", alpha=a)


# ---------------- chapter 1-2 ----------------
def wavelength_rgb(w):
    r, g, b = 0.0, 0.0, 0.0
    if w < 440: r, b = (440 - w) / 60, 1
    elif w < 490: g, b = (w - 440) / 50, 1
    elif w < 510: g, b = 1, (510 - w) / 20
    elif w < 580: r, g = (w - 510) / 70, 1
    elif w < 645: r, g = 1, (645 - w) / 65
    else: r = 1
    f = 0.45 + 0.55 * min(1, (w - 375) / 45, (755 - w) / 55)
    return tuple(int(255 * max(0, v) * max(0.35, f)) for v in (r, g, b))


@diagram("The electromagnetic spectrum", "Schematic · band widths not to scale")
def em_spectrum(c, t):
    bands = ["Radio", "Microwave", "Infrared", "Visible", "Ultraviolet", "X-ray", "Gamma ray"]
    x, w = 150, 232
    for i, b in enumerate(bands):
        a = ease(t, 0.8 + i * 0.35, 0.8)
        bx = x + i * w
        col = AMBER if b == "Visible" else BLUE
        c.rect(bx + 4, 430, bx + w - 4, 520, col, a * (0.75 if b == "Visible" else 0.22))
        c.text(bx + w / 2, 475, b, 30, WHITE, "c", SANS_B, a)
    c.arrow((170, 360), (1750, 360), GREY, 3, ease(t, 3, 1))
    c.text(170, 320, "Longer wavelength", 28, GREY, alpha=ease(t, 3, 1))
    c.text(1750, 320, "Shorter wavelength, higher energy", 28, GREY, "r", alpha=ease(t, 3, 1))
    z = ease(t, 5, 2)
    vx = x + 3 * w
    c.line((vx + 4, 522), (520, 700), AMBER, 2, z)
    c.line((vx + w - 4, 522), (1400, 700), AMBER, 2, z)
    for k in range(220):
        nm = 380 + 370 * k / 219
        if k / 219 <= ease(t, 6, 3):
            c.rect(520 + k * 4, 700, 524 + k * 4, 800, wavelength_rgb(nm), 1)
    c.text(520, 845, "about 380 nm", 30, WHITE, "c", alpha=z)
    c.text(1400, 845, "about 750 nm", 30, WHITE, "c", alpha=z)
    c.text(960, 920, "The only part human eyes can see", 34, AMBER, "c", SERIF_I, ease(t, 8.5, 1.5))


@diagram("What the universe is made of", "Standard cosmological model · rounded values (NASA, ESA Planck)")
def composition(c, t):
    parts = [("Dark energy", 68, VIOLET), ("Dark matter", 27, BLUE), ("Ordinary matter", 5, AMBER)]
    start = -90
    p = ease(t, 0.8, 5)
    for name, v, col in parts:
        sweep = 3.6 * v
        done = max(0, min(sweep, p * 360 - (start + 90)))
        if done > 0:
            c.ellipse(640, 600, 300, 300, 0, col, 1, -1, start, start + done)
        start += sweep
    c.circle(640, 600, 185, (6, 10, 20), 1)
    c.text(640, 600, "Energy content", 32, GREY, "c", alpha=ease(t, 1, 1))
    for i, (name, v, col) in enumerate(parts):
        a = ease(t, 2 + i * 1.8, 1)
        y = 450 + i * 150
        c.circle(1110, y, 18, col, a)
        c.text(1160, y - 8, f"about {v}%", 56, col, font=SANS_B, alpha=a)
        c.text(1160, y + 46, name, 32, WHITE, alpha=a)


@diagram("The period–luminosity relation", "Schematic after Henrietta Leavitt’s discovery")
def cepheid_pl(c, t):
    def lc(ph):
        ph %= 1
        return ph / 0.22 if ph < 0.22 else 1 - (ph - 0.22) / 0.78
    a = ease(t, 0.6, 1)
    c.axes(190, 380, 830, 780, "Time", "Brightness", a)
    ph = t / 4.0
    pts = [(200 + i * 2.1, 740 - 300 * lc(ph + i / 100)) for i in range(300)]
    c.path(pts, BLUE, 4, a, ease(t, 1, 3))
    v = lc(ph + 2.99)
    c.glow(510, 925, 26 + 26 * v, (255, 220, 160), 0.35 + 0.65 * v)
    c.circle(510, 925, 12 + 9 * v, (255, 236, 200), a)
    c.text(590, 925, "A pulsing Cepheid star", 28, GREY, alpha=a)
    b = ease(t, 4.5, 1)
    c.axes(1110, 380, 1720, 780, "Pulsation period (longer →)", "True luminosity", b)
    c.path([(1150, 730), (1680, 430)], AMBER, 4, b, ease(t, 5.5, 3))
    rng = np.random.default_rng(4)
    for i in range(16):
        u = (i + 0.5) / 16
        c.circle(1150 + 530 * u, 730 - 300 * u + rng.normal(0, 17), 9, WHITE, ease(t, 5.5 + u * 3, 0.6))
    c.text(1415, 900, "Longer period, greater luminosity", 34, AMBER, "c", SERIF_I, ease(t, 9, 1.5))


@diagram("Redshift: spectral lines move", "Hydrogen lines · shift exaggerated for clarity")
def redshift_lines(c, t):
    z = 0.085 * ease(t, 4, 7)
    def bar(y, shift, label, a):
        for k in range(300):
            c.rect(300 + k * 4.4, y, 305 + k * 4.4, y + 120, wavelength_rgb(380 + 370 * k / 299), a * 0.85)
        for nm in (410.2, 434.0, 486.1, 656.3):
            x = 300 + (nm * (1 + shift) - 380) / 370 * 1320
            c.rect(x - 4, y, x + 4, y + 120, (4, 6, 12), a)
        c.text(300, y - 36, label, 32, WHITE, alpha=a)
    bar(380, 0, "Light from gas at rest in a laboratory", ease(t, 0.6, 1.2))
    bar(660, z, "Light from a receding galaxy", ease(t, 2.2, 1.2))
    a = ease(t, 6, 1.5)
    for nm in (434.0, 656.3):
        x0 = 300 + (nm - 380) / 370 * 1320
        c.arrow((x0, 545), (x0 + (nm * z) / 370 * 1320 + 1, 625), AMBER, 3, a)
    c.arrow((700, 880), (1260, 880), RED, 4, a)
    c.text(980, 935, "toward longer, redder wavelengths", 32, RED, "c", SERIF_I, a)


@diagram("Expanding space", "Analogy · every point sees the others recede; no point is the centre")
def raisin(c, t):
    rng = np.random.default_rng(3)
    pts = np.array([(i * 185 + rng.normal(0, 34), j * 150 + rng.normal(0, 28)) for i in range(-4, 5) for j in range(-2, 3)])
    scale = 0.82 + 0.5 * ease(t, 2, 11)
    obs = 27
    centre = np.array([960, 600])
    rel = pts - pts[obs]
    for k, r in enumerate(rel):
        p = centre + r * scale
        if not (110 < p[0] < 1810 and 300 < p[1] < 940):
            continue
        if k != obs:
            d = np.linalg.norm(r)
            if k % 3 == 0:
                u = r / d
                c.arrow(p + u * 20, p + u * (20 + d * 0.16), AMBER, 3, ease(t, 4, 2) * 0.9, 12)
        col = AMBER if k == obs else BLUE
        c.glow(p[0], p[1], 22, col, 0.35 * ease(t, 0.5, 1))
        c.circle(p[0], p[1], 13 if k == obs else 10, col, ease(t, 0.5, 1))
    c.text(960, 650, "observer", 28, AMBER, "c", alpha=ease(t, 2, 1))
    c.text(960, 990, "Twice as far away, twice as fast to recede", 34, WHITE, "c", SERIF_I, ease(t, 8, 1.5))


@diagram("The Hubble tension", "Published values in km/s per megaparsec · bars show quoted 1σ uncertainty")
def hubble_tension(c, t):
    def X(v): return 520 + (v - 64) / 12 * 1220
    a = ease(t, 0.6, 1)
    c.arrow((500, 880), (1760, 880), GREY, 3, a)
    for v in range(64, 77, 2):
        c.line((X(v), 872), (X(v), 888), GREY, 3, a)
        c.text(X(v), 928, str(v), 28, GREY, "c", alpha=a)
    rows = [("Planck microwave background", 67.4, 0.5, BLUE), ("Planck + ACT + SPT", 67.19, 0.38, BLUE),
            ("Red giant / carbon stars (CCHP)", 68.81, 2.23, VIOLET), ("Cepheids + supernovae (SH0ES, HST+JWST)", 73.17, 0.86, AMBER),
            ("Local Distance Network (2026)", 73.50, 0.81, AMBER)]
    for i, (n, v, e, col) in enumerate(rows):
        b = ease(t, 1.5 + i * 1.5, 1)
        y = 330 + i * 120
        c.text(120, y - 44, n, 30, col, alpha=b)
        c.line((X(v - e), y), (X(v - e) + (X(v + e) - X(v - e)) * b, y), col, 6, b)
        c.circle(X(v), y, 13, WHITE, b)
        c.text(X(v + e) + 22, y, f"{v:.1f}", 30, WHITE, alpha=b)


# ---------------- chapter 3-4 ----------------
@diagram("Orbital speeds in the solar system", "Distances and motion not to scale")
def orbit_speeds(c, t):
    cx, cy = 780, 600
    a = ease(t, 0.5, 1)
    c.glow(cx, cy, 80, (255, 190, 90), 0.9 * a)
    c.circle(cx, cy, 42, (255, 214, 140), a)
    for i, (n, r, per, v, col) in enumerate([("Mercury", 130, 4.0, "about 47 km/s", AMBER), ("Earth", 240, 9.0, "about 30 km/s", BLUE), ("Neptune", 380, 34.0, "about 5.4 km/s", VIOLET)]):
        b = ease(t, 0.8 + i, 1)
        c.ellipse(cx, cy, r * 1.15, r, 0, DIM, b, 2)
        ang = TAU * t / per + i * 2.1
        x, y = cx + r * 1.15 * math.cos(ang), cy + r * math.sin(ang)
        c.circle(x, y, 15, col, b)
        c.text(1360, 430 + i * 150, n, 40, col, font=SANS_B, alpha=b)
        c.text(1360, 480 + i * 150, v, 32, WHITE, alpha=b)
    c.text(1360, 900, "Farther out, slower", 34, WHITE, "l", SERIF_I, ease(t, 6, 1.5))


@diagram("Reading rotation with the Doppler effect")
def doppler(c, t):
    cx, cy = 960, 520
    a = ease(t, 0.6, 1)
    rng = np.random.default_rng(8)
    for i in range(1400):
        arm = i % 2
        r = rng.power(0.8) * 460
        th = r / 120 + arm * math.pi + rng.normal(0, 0.25) + t * 0.12
        x, y = cx + r * math.cos(th), cy + r * math.sin(th) * 0.34
        side = math.cos(th) * ease(t, 2.5, 2)
        col = BLUE if side < -0.15 else RED if side > 0.15 else WHITE
        c.circle(x, y, 2.6, col, a * 0.85)
    c.glow(cx, cy, 55, (255, 225, 180), 0.8 * a)
    b = ease(t, 3.5, 1.5)
    c.text(360, 780, "Approaching side", 36, BLUE, "c", SANS_B, b)
    c.text(360, 830, "light shifted toward blue", 28, WHITE, "c", alpha=b)
    c.text(1560, 780, "Receding side", 36, RED, "c", SANS_B, b)
    c.text(1560, 830, "light shifted toward red", 28, WHITE, "c", alpha=b)
    c.arrow((960, 960), (960, 880), GREY, 3, b)
    c.text(960, 995, "to the observer (below)", 26, GREY, "c", alpha=b)


@diagram("A galaxy rotation curve", "Schematic typical spiral galaxy")
def rotation_curve(c, t):
    a = ease(t, 0.6, 1)
    c.axes(260, 320, 1660, 860, "Distance from the galaxy’s centre", "Orbital speed", a)
    x = np.linspace(0, 1, 200)
    obs = 1 - np.exp(-x / 0.09)
    vis = (x / 0.16) / (1 + (x / 0.16) ** 2) ** 0.75
    vis = vis / vis.max() * 0.93
    X = 262 + x * 1390
    c.dashed(list(zip(X[:max(2, int(200 * ease(t, 1.5, 3.5)))], 858 - 440 * vis[:max(2, int(200 * ease(t, 1.5, 3.5)))])), AMBER, 5, a)
    c.path(list(zip(X, 858 - 440 * obs)), BLUE, 6, ease(t, 6, 0.5), ease(t, 6, 4))
    c.text(1640, 725, "Expected from visible matter", 32, AMBER, "r", alpha=ease(t, 4, 1))
    c.text(1640, 365, "Observed: stays roughly flat", 32, BLUE, "r", alpha=ease(t, 9.5, 1))
    g = ease(t, 11.5, 2)
    for xx in range(1050, 1640, 60):
        i = int((xx - 262) / 1390 * 199)
        c.arrow((xx, 848 - 440 * vis[i]), (xx, 872 - 440 * obs[i]), GREY, 2, g, 10)
    c.text(960, 990, "The gap is what dark matter is proposed to explain", 32, WHITE, "c", SERIF_I, g)


@diagram("A short history of cosmic light", "Timeline · spacing not to scale")
def cmb_timeline(c, t):
    timeline(c, t, [("Big Bang", "hot, dense\nbeginning", RED), ("First minutes", "light nuclei\nform", AMBER),
                    ("About 380,000 years", "atoms form;\nlight travels free", WHITE), ("Under 300 million years", "galaxies already\nobserved", BLUE),
                    ("13.8 billion years", "today", GREEN)])


@diagram("Sound waves in the early universe", "Schematic · one overdensity, before light and matter separate")
def acoustic(c, t):
    cx, cy = 760, 600
    a = ease(t, 0.6, 1)
    R = 40 + 360 * ease(t, 2, 10)
    c.glow(cx, cy, 70, (90, 140, 255), 0.9 * a)
    rng = np.random.default_rng(2)
    for i in range(260):
        th = rng.uniform(0, TAU)
        jr = rng.normal(0, 13)
        c.circle(cx + (R + jr) * math.cos(th), cy + (R + jr) * math.sin(th), 3.6, AMBER, a)
        rr = abs(rng.normal(0, 48))
        c.circle(cx + rr * math.cos(th), cy + rr * math.sin(th), 3.4, BLUE, a)
    c.circle(cx, cy, R, AMBER, 0.35 * a, 2)
    b = ease(t, 3, 1.2)
    c.circle(1330, 470, 14, AMBER, b); c.text(1365, 470, "Ordinary matter and light", 34, AMBER, font=SANS_B, alpha=b)
    c.text(1365, 520, "pressure drives a wave outward", 28, WHITE, alpha=b)
    d = ease(t, 5, 1.2)
    c.circle(1330, 650, 14, BLUE, d); c.text(1365, 650, "Dark matter", 34, BLUE, font=SANS_B, alpha=d)
    c.text(1365, 700, "feels gravity, not the pressure;", 28, WHITE, alpha=d)
    c.text(1365, 742, "it stays and keeps gathering", 28, WHITE, alpha=d)


@diagram("Elements from the first minutes", "Approximate predicted primordial abundances")
def light_elements(c, t):
    items = [("Hydrogen", "about 75% of ordinary matter by mass", 0.75, BLUE), ("Helium-4", "about 25% by mass", 0.25, AMBER),
             ("Deuterium", "a few atoms per 100,000 of hydrogen", 0.012, GREEN), ("Lithium", "a few atoms per 10 billion of hydrogen", 0.004, VIOLET)]
    for i, (n, s, f, col) in enumerate(items):
        a = ease(t, 0.8 + i * 1.6, 1.4)
        y = 330 + i * 165
        c.text(200, y, n, 40, col, font=SANS_B, alpha=a)
        c.text(200, y + 52, s, 28, WHITE, alpha=a)
        c.rect(900, y - 10, 900 + max(6, 820 * f * a), y + 55, col, a)
    c.text(900, 990, "bars: trace elements drawn larger than true scale", 24, GREY, alpha=ease(t, 7, 1))


# ---------------- chapter 5-6 ----------------
@diagram("How a gravitational lens works", "Schematic · bending angles greatly exaggerated")
def lens_geometry(c, t):
    S, L, O = (250, 600), (950, 600), (1700, 600)
    a = ease(t, 0.6, 1)
    c.dashed([S, O], DIM, 2, a)
    c.glow(*S, 40, (120, 170, 255), a); c.circle(*S, 20, BLUE, a)
    b = ease(t, 1.6, 1)
    c.glow(*L, 130, (150, 110, 70), 0.8 * b); c.ellipse(*L, 42, 80, 0, AMBER, b)
    c.circle(*O, 22, GREEN, ease(t, 2.4, 1))
    for sgn in (-1, 1):
        mid = (950, 600 + sgn * 200)
        c.path([S, mid, O], WHITE, 4, 1, ease(t, 3.2, 3.5))
        for k in range(3):
            u = ((t * 0.22 + k / 3) % 1)
            p0, p1, f = (S, mid, u * 2) if u < 0.5 else (mid, O, u * 2 - 1)
            c.circle(p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f, 6, WHITE, ease(t, 7, 1))
        d = ease(t, 8, 2)
        ext = (250, 600 + sgn * 200 * (1700 - 250) / 750)
        ext = (250, 600 + sgn * 387)
        c.dashed([O, mid, ext], AMBER, 3, d)
        c.circle(ext[0], ext[1], 17, AMBER, d, 3)
    c.text(250, 668, "distant source", 30, BLUE, "c", alpha=a)
    c.text(950, 940, "foreground mass", 30, AMBER, "c", alpha=b)
    c.text(1700, 668, "observer", 30, GREEN, "c", alpha=ease(t, 2.4, 1))
    c.text(300, 250, "apparent images", 30, AMBER, alpha=ease(t, 9.5, 1))


@diagram("Weak lensing: a faint shared alignment", "Distortion exaggerated · real effect is about a percent")
def weak_shear(c, t):
    rng = np.random.default_rng(12)
    s = ease(t, 6, 5)
    cx, cy = 960, 600
    m = ease(t, 5, 3)
    c.glow(cx, cy, 190, (60, 90, 190), 0.75 * m)
    for j, y in enumerate(range(270, 900, 90)):
        for i, x in enumerate(range(260, 1700, 120)):
            px, py = x + rng.normal(0, 18), y + rng.normal(0, 14)
            th0 = rng.uniform(0, math.pi)
            e0 = rng.uniform(0.3, 0.65)
            phi = math.atan2(py - cy, px - cx) + math.pi / 2
            g = 0.55 * s * math.exp(-((px - cx) ** 2 + (py - cy) ** 2) / 520 ** 2)
            e1 = e0 * math.cos(2 * th0) + g * math.cos(2 * phi)
            e2 = e0 * math.sin(2 * th0) + g * math.sin(2 * phi)
            e = min(0.8, math.hypot(e1, e2))
            th = 0.5 * math.atan2(e2, e1)
            c.ellipse(px, py, 30 * (1 + e) * 0.85, 30 * (1 - e) * 0.85 + 5, math.degrees(th), (190, 205, 240), 0.85 * ease(t, 0.6, 1.5))
    c.text(960, 995, "Averaging many galaxies reveals the mass in front of them", 32, WHITE, "c", SERIF_I, ease(t, 9, 1.5))


@diagram("Why heavy particles are a candidate", "Schematic thermal “freeze-out”")
def wimp(c, t):
    a = ease(t, 0.6, 1)
    c.axes(260, 320, 1100, 860, "Time (universe cooling →)", "Number per expanding volume", a)
    x = np.linspace(0, 1, 200)
    eq = 0.92 * np.exp(-((x / 0.42) ** 2.6))
    y = np.maximum(eq, 0.2 + 0.72 * np.exp(-((x / 0.34) ** 2.4)))
    c.dashed(list(zip(262 + x * 830, 858 - 500 * eq)), GREY, 3, a)
    c.path(list(zip(262 + x * 830, 858 - 500 * y)), BLUE, 6, a, ease(t, 1.5, 7))
    c.text(900, 710, "left-over amount", 32, BLUE, "c", alpha=ease(t, 7, 1))
    rng = np.random.default_rng(1)
    spread = 0.55 + 0.45 * ease(t, 2, 8)
    n = int(90 - 66 * ease(t, 2, 6))
    pts = rng.uniform(-1, 1, (90, 2))
    for i in range(n):
        p = pts[i] * spread * np.array([290, 270]) + (1480, 580) + 8 * np.array([math.sin(t * 2 + i), math.cos(t * 1.7 + 2 * i)])
        c.glow(p[0], p[1], 12, BLUE, 0.4 * a); c.circle(p[0], p[1], 7, BLUE, a)
    c.text(1480, 935, "particles annihilate until expansion separates them", 27, GREY, "c", alpha=ease(t, 4, 1))


@diagram("Inside a liquid-xenon detector", "Schematic of a dual-phase detector such as LZ or XENONnT")
def xenon_detector(c, t):
    x0, x1, yt, yb = 560, 1120, 300, 900
    a = ease(t, 0.6, 1.2)
    c.rect(x0, 420, x1, yb, (24, 62, 100), a)
    c.rect(x0, yt, x1, 420, (14, 26, 46), a)
    c.rect(x0, yt, x1, yb, GREY, a, 4)
    c.line((x0, 420), (x1, 420), BLUE, 3, a)
    for y in (yt + 28, yb - 28):
        for x in range(x0 + 45, x1 - 20, 68):
            c.circle(x, y, 22, (150, 160, 180), a); c.circle(x, y, 10, (60, 70, 92), a)
    cyc = (t - 3.0) % 9.0 if t > 3 else -1
    hit = (800, 700)
    if cyc >= 0:
        u = min(1, cyc / 1.4)
        c.dashed([(360, 800), (360 + (hit[0] - 360) * u, 800 + (hit[1] - 800) * u)], WHITE, 3, 1 if cyc < 6 else 0.3)
        if cyc > 1.4:
            f1 = math.exp(-(cyc - 1.4) * 1.4)
            c.glow(hit[0], hit[1], 70, (130, 200, 255), min(1, f1 * 1.6))
            drift = ease(cyc, 2.0, 3.0)
            if drift < 1:
                for k in range(12):
                    c.circle(hit[0] - 30 + (k * 17) % 61, hit[1] - (hit[1] - 420) * drift + (k * 11) % 23, 4.5, GREEN, ease(cyc, 1.6, 0.4))
            elif cyc < 8:
                c.glow(hit[0], 385, 120, (170, 255, 210), math.exp(-(cyc - 5.0) * 1.1))
    for i, (head, sub, col, tt) in enumerate([("1. First flash", "a particle strikes a xenon nucleus", BLUE, 4.4),
                                              ("2. Electrons drift upward", "pulled by an electric field", GREEN, 5.6),
                                              ("3. Second flash", "in the gas layer at the top", (170, 255, 210), 8.0)]):
        b = ease(t, tt, 1)
        c.text(1240, 440 + i * 150, head, 36, col, font=SANS_B, alpha=b)
        c.text(1240, 490 + i * 150, sub, 28, WHITE, alpha=b)
    c.text(440, 450, "gas", 28, GREY, "r", alpha=a); c.line((455, 450), (555, 370), DIM, 2, a)
    c.text(440, 600, "liquid xenon", 28, GREY, "r", alpha=a); c.line((455, 600), (555, 600), DIM, 2, a)
    c.text(440, 870, "light sensors", 28, GREY, "r", alpha=a); c.line((455, 870), (580, 872), DIM, 2, a)


@diagram("Why the detectors go underground", "Schematic cross-section")
def underground(c, t):
    a = ease(t, 0.6, 1)
    c.rect(0, 360, 1920, 980, (38, 32, 34), a)
    for i, y in enumerate((470, 600, 720, 860)):
        c.path([(x, y + 16 * math.sin(x / 170 + i * 2)) for x in range(0, 1921, 40)], (96, 80, 74), 3, a)
    c.line((0, 360), (1920, 360), GREEN, 4, a)
    c.rect(780, 800, 1140, 900, (12, 20, 38), a); c.rect(780, 800, 1140, 900, BLUE, a, 3)
    c.text(960, 850, "laboratory", 32, WHITE, "c", alpha=a)
    c.dashed([(1260, 362), (1260, 850)], WHITE, 3, ease(t, 2, 1.5))
    c.text(1290, 610, "about 1.5 km of rock", 34, WHITE, alpha=ease(t, 2.5, 1))
    rng = np.random.default_rng(5)
    for i in range(46):
        x = rng.uniform(120, 1800)
        depth = 360 + rng.exponential(90)
        ph = (t * 0.45 + rng.uniform()) % 1
        y = 220 + ph * 700
        if y < depth:
            c.line((x, y - 34), (x + 6, y), AMBER, 3, ease(t, 1, 1))
    c.text(140, 250, "cosmic ray particles: most are stopped by the rock", 30, AMBER, alpha=ease(t, 3.5, 1))


@diagram("Closing in on WIMPs", "Schematic exclusion plot · no specific experimental values")
def neutrino_fog(c, t):
    a = ease(t, 0.6, 1)
    c.axes(300, 320, 1620, 860, "Particle mass", "Interaction strength", a)
    x = np.linspace(0, 1, 160)
    for i, (off, tt) in enumerate([(0.74, 1.5), (0.54, 4.0), (0.34, 6.5)]):
        y = off + 0.55 * (x - 0.42) ** 2
        y = np.minimum(y, 0.98)
        pts = list(zip(302 + x * 1300, 858 - 520 * y))
        b = ease(t, tt, 1.5)
        c.path(pts, [VIOLET, BLUE, WHITE][i], 5, b, b)
        c.text(1615, pts[-1][1] - 26, ["earlier experiments", "later experiments", "today’s best limits"][i], 28, [VIOLET, BLUE, WHITE][i], "r", alpha=b)
    f = ease(t, 8.5, 2)
    fog = 0.14 + 0.12 * np.exp(-x * 4)
    c.poly([(302, 858)] + list(zip(302 + x * 1300, 858 - 520 * fog)) + [(1602, 858)], AMBER, 0.35 * f)
    c.text(940, 825, "neutrino fog: solar and cosmic neutrinos mimic the signal", 30, AMBER, "c", alpha=f)
    c.text(940, 360, "excluded from above", 30, GREY, "c", alpha=ease(t, 3, 1))


@diagram("Searching at a particle collider", "Schematic collision event")
def collider(c, t):
    cx, cy = 960, 590
    a = ease(t, 0.6, 1)
    for r in (110, 220, 330):
        c.circle(cx, cy, r, DIM, a, 3)
    cyc = (t - 1.5) % 7 if t > 1.5 else -1
    if cyc >= 0:
        if cyc < 1.2:
            u = cyc / 1.2
            for s in (-1, 1):
                x = cx + s * 760 * (1 - u)
                c.glow(x, cy, 22, BLUE, 1); c.circle(x, cy, 9, WHITE, 1)
        else:
            g = ease(cyc, 1.2, 1.2)
            c.glow(cx, cy, 90, (255, 220, 170), math.exp(-(cyc - 1.2)))
            rng = np.random.default_rng(9)
            for i in range(26):
                th = rng.normal(0.35, 0.55)
                L = rng.uniform(150, 340) * g
                bend = rng.uniform(-0.5, 0.5)
                c.path([(cx + L * s * math.cos(th + bend * s), cy + L * s * math.sin(th + bend * s)) for s in np.linspace(0, 1, 14)], AMBER if i % 3 else GREEN, 3, 1)
    b = ease(t, 4, 1.2)
    c.dashed([(cx, cy), (cx - 410, cy - 150)], BLUE, 5, b)
    c.text(520, 380, "missing momentum", 34, BLUE, "c", SANS_B, b)
    c.text(520, 428, "something unseen may have escaped", 28, WHITE, "c", alpha=b)
    c.text(1560, 800, "visible particles", 32, AMBER, "c", alpha=ease(t, 3.5, 1))
    c.text(960, 990, "No dark matter signature has been found", 32, WHITE, "c", SERIF_I, ease(t, 8, 1.5))


@diagram("A signal that follows the seasons", "Schematic of the annual-modulation idea behind the DAMA claim")
def dama_season(c, t):
    a = ease(t, 0.6, 1)
    sx, sy = 520, 600
    c.glow(sx, sy, 60, (255, 190, 90), a); c.circle(sx, sy, 28, (255, 214, 140), a)
    c.ellipse(sx, sy, 270, 130, 0, DIM, a, 2)
    ang = TAU * t / 8
    c.circle(sx + 270 * math.cos(ang), sy + 130 * math.sin(ang), 14, BLUE, a)
    c.arrow((220, 340), (780, 340), AMBER, 4, ease(t, 2, 1))
    c.text(500, 300, "Sun’s motion through the halo", 30, AMBER, "c", alpha=ease(t, 2, 1))
    b = ease(t, 3, 1)
    c.axes(1010, 380, 1730, 780, "Time of year", "Expected collision rate", b)
    c.path([(1012 + i * 3.6, 580 - 110 * math.cos(TAU * (i / 200 * 2 - 0.42))) for i in range(200)], BLUE, 5, b, ease(t, 4, 4))
    c.text(1370, 900, "Other experiments have not reproduced the signal", 30, WHITE, "c", SERIF_I, ease(t, 9, 1.5))


@diagram("Listening for axions", "Schematic of a cavity “haloscope” such as ADMX")
def axion_cavity(c, t):
    a = ease(t, 0.6, 1)
    for x in (540, 1260):
        c.rect(x, 300, x + 120, 900, (58, 70, 104), a)
        for y in range(330, 890, 38):
            c.line((x + 10, y), (x + 110, y + 20), AMBER, 4, a * 0.8)
    c.ellipse(960, 380, 200, 46, 0, GREY, a, 4); c.ellipse(960, 820, 200, 46, 0, GREY, a, 4)
    c.line((760, 380), (760, 820), GREY, 4, a); c.line((1160, 380), (1160, 820), GREY, 4, a)
    for x in (830, 960, 1090):
        c.arrow((x, 760), (x, 450), DIM, 3, a)
    cyc = t % 5
    px = 200 + 760 * min(1, cyc / 2.2)
    if cyc < 2.2:
        c.glow(px, 600, 20, VIOLET, a); c.circle(px, 600, 8, VIOLET, a)
    else:
        u = ease(cyc, 2.2, 2.2)
        pts = [(960 + i * 4.2, 600 + 34 * math.sin(i / 6 - t * 9) * math.exp(-((i - 150 * u) / 55) ** 2)) for i in range(200)]
        c.path(pts, GREEN, 4, 1)
        c.glow(960, 600, 60, GREEN, max(0, 1 - (cyc - 2.2)))
    c.text(330, 540, "axion (hypothetical)", 30, VIOLET, "c", alpha=a)
    c.text(1610, 540, "faint microwave", 30, GREEN, "c", alpha=a)
    c.text(960, 955, "cold cavity inside a powerful superconducting magnet", 30, WHITE, "c", alpha=ease(t, 3, 1))


@diagram("Tuning across possible masses", "Illustrative noise spectrum · no signal shown because none has been confirmed")
def axion_tuning(c, t):
    a = ease(t, 0.6, 1)
    c.axes(260, 340, 1660, 820, "Cavity frequency (corresponds to axion mass) →", "Measured power", a)
    u = ease(t, 2, 14)
    rng = np.random.default_rng(int(t * 4))
    n = 240
    k = max(2, int(n * u))
    noise = np.random.default_rng(6).normal(0, 1, n)
    live = rng.normal(0, 1, n)
    pts = [(262 + i * 5.8, 640 - 24 * noise[i] - 6 * live[i]) for i in range(k)]
    c.path(pts, BLUE, 3, a)
    x = pts[-1][0]
    c.rect(x - 12, 360, x + 12, 815, AMBER, 0.35 * a)
    c.text(x, 330, "tuned here", 28, AMBER, "c", alpha=a)
    c.rect(262, 835, x, 845, GREEN, a)
    c.text(960, 960, "Each narrow step takes patient listening", 32, WHITE, "c", SERIF_I, ease(t, 6, 1.5))


@diagram("The 3.5 keV X-ray line", "Illustrative spectrum · feature size exaggerated")
def xray_line(c, t):
    a = ease(t, 0.6, 1)
    c.axes(260, 330, 1660, 840, "Photon energy (thousands of electron volts)", "X-ray brightness", a)
    def X(e): return 262 + (e - 2.0) / 3.0 * 1390
    for e in (2, 3, 4, 5):
        c.text(X(e), 872, str(e), 26, GREY, "c", alpha=a)
    e = np.linspace(2, 5, 400)
    cont = 0.75 * np.exp(-(e - 2) * 0.55) + 0.1
    lines = sum(h * np.exp(-((e - m) / 0.025) ** 2) for m, h in ((2.0, 0.22), (2.62, 0.16), (3.12, 0.12), (3.9, 0.07)))
    y = cont + lines
    c.path(list(zip(X(e), 838 - 470 * y)), BLUE, 4, a, ease(t, 1.2, 4))
    bump = cont + lines + 0.12 * np.exp(-((e - 3.5) / 0.04) ** 2)
    m = (e > 3.36) & (e < 3.64)
    b = ease(t, 6, 1.5) * (1 - 0.55 * ease(t, 12, 2))
    c.dashed(list(zip(X(e[m]), 838 - 470 * bump[m])), AMBER, 4, b)
    c.text(X(3.5), 520, "reported in 2014", 32, AMBER, "c", alpha=ease(t, 6.5, 1))
    c.line((X(3.5), 550), (X(3.5), 640), AMBER, 2, ease(t, 6.5, 1))
    c.text(X(3.5), 990, "XRISM (2025): no such line found", 36, WHITE, "c", SERIF_I, ease(t, 11.5, 1.5))


@diagram("The range of proposed masses", "Logarithmic scale · approximate ranges · none confirmed")
def candidate_masses(c, t):
    def X(p): return 190 + (p + 24) / 94 * 1540
    a = ease(t, 0.6, 1)
    c.arrow((170, 760), (1760, 760), GREY, 3, a)
    for p, lab in ((-22, "10⁻²² eV"), (-5, "10⁻⁵ eV"), (3, "1 keV"), (12, "1 TeV"), (50, "asteroid"), (66, "Sun")):
        c.line((X(p), 750), (X(p), 770), GREY, 3, a)
        c.text(X(p), 810, lab, 26, GREY, "c", alpha=a)
    items = [("ultralight", -22, -19, VIOLET, 640), ("axions", -6, -3, GREEN, 520), ("sterile neutrinos", 3, 5, AMBER, 400),
             ("WIMPs", 9, 13, BLUE, 640), ("primordial black holes", 50, 68, RED, 520)]
    for i, (n, lo, hi, col, y) in enumerate(items):
        b = ease(t, 1.5 + i * 1.3, 1)
        c.rect(X(lo), y, X(lo) + max(14, X(hi) - X(lo)) * b, y + 34, col, b)
        c.line((X((lo + hi) / 2), y + 34), (X((lo + hi) / 2), 752), col, 2, 0.5 * b)
        c.text(X((lo + hi) / 2), y - 30, n, 32, col, "c", SANS_B, b)
    c.text(960, 920, "far more than fifty powers of ten, from lightest to heaviest", 34, WHITE, "c", SERIF_I, ease(t, 9, 1.5))
    c.text(960, 970, "axis continues across a long gap between particle and object masses", 24, GREY, "c", alpha=ease(t, 9, 1.5))


# ---------------- chapter 7-9 ----------------
@diagram("Standard candles and the inverse-square law", "Schematic")
def inverse_square(c, t):
    sx, sy = 240, 600
    a = ease(t, 0.6, 1)
    c.glow(sx, sy, 55, (255, 220, 150), a); c.circle(sx, sy, 18, (255, 238, 200), a)
    for d in (1, 2, 3):
        b = ease(t, 1 + d * 1.6, 1.2)
        x, h = sx + d * 420, 62 * d
        c.line((sx, sy), (x, sy - h), AMBER, 2, 0.6 * b); c.line((sx, sy), (x, sy + h), AMBER, 2, 0.6 * b)
        for i in range(d):
            for j in range(d):
                y0 = sy - h + j * 2 * h / d
                x0 = x - 30 + i * 60 / d
                c.rect(x0 + 1, y0 + 1, x0 + 60 / d - 1, y0 + 2 * h / d - 1, AMBER, b / d ** 1.3)
        c.text(x, 860, f"distance {d}", 32, WHITE, "c", alpha=b)
        c.text(x, 912, "brightness 1" if d == 1 else f"brightness 1/{d*d}", 34, AMBER, "c", SANS_B, b)


@diagram("Standardising Type Ia supernovae", "Illustrative light curves after the Phillips relation")
def lightcurves(c, t):
    a = ease(t, 0.6, 1)
    c.axes(300, 330, 1620, 840, "Days from peak brightness", "Brightness", a)
    k = ease(t, 8, 4)
    for i, (peak, st, col) in enumerate([(1.0, 1.25, BLUE), (0.8, 1.0, WHITE), (0.6, 0.76, AMBER)]):
        p = peak + (0.8 - peak) * k
        s = st + (1.0 - st) * k
        d = np.linspace(-20, 60, 240)
        tau = d / s
        pos = np.clip(tau, 0, None)
        y = (p + (i - 1) * 0.018 * k) * np.where(tau < 0, np.exp(-(tau / 9) ** 2), np.exp(-(pos / 17) ** 1.5) * 0.9 + 0.1 * np.exp(-pos / 80))
        c.path(list(zip(300 + (d + 20) / 80 * 1320, 838 - 460 * y)), col, 5, a, ease(t, 1.2 + i * 0.8, 4))
    for i, (lab, col) in enumerate([("brighter: slower to fade", BLUE), ("typical", WHITE), ("fainter: quicker to fade", AMBER)]):
        c.text(1600, 400 + i * 52, lab, 30, col, "r", alpha=ease(t, 3 + i, 1) * (1 - k))
    c.text(1600, 420, "after correction, they nearly coincide", 34, GREEN, "r", SERIF_I, ease(t, 11, 1.5))


@diagram("The cosmic distance ladder")
def distance_ladder(c, t):
    rows = [("1. Geometry", "Parallax of nearby stars (Gaia)", BLUE), ("2. Special stars", "Cepheids and red giants in nearby galaxies", GREEN),
            ("3. Calibrators", "Galaxies with both such stars and a Type Ia supernova", AMBER), ("4. Far universe", "Type Ia supernovae billions of light-years away", VIOLET)]
    for i, (h, s, col) in enumerate(rows):
        a = ease(t, 0.8 + i * 1.8, 1.2)
        x, y = 180 + i * 190, 850 - i * 175
        c.rect(x, y - 62, x + 980, y + 62, (20, 30, 52), a); c.rect(x, y - 62, x + 10, y + 62, col, a)
        c.text(x + 40, y - 22, h, 36, col, font=SANS_B, alpha=a)
        c.text(x + 40, y + 28, s, 28, WHITE, alpha=a)
        if i:
            c.arrow((x - 90, y + 120), (x - 18, y + 28), GREY, 4, a)


def _E(z, om, ol):
    return np.sqrt(om * (1 + z) ** 3 + (1 - om - ol) * (1 + z) ** 2 + ol)


@lru_cache(maxsize=16)
def dist_mod(om, ol, zmax=2.0):
    z = np.linspace(1e-4, zmax, 600)
    zz = np.linspace(0, zmax, 4000)
    f = 1 / _E(zz, om, ol)
    chi = np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2 * np.diff(zz))])
    chi = np.interp(z, zz, chi)
    ok = 1 - om - ol
    if ok > 1e-8:
        chi = np.sinh(math.sqrt(ok) * chi) / math.sqrt(ok)
    elif ok < -1e-8:
        chi = np.sin(math.sqrt(-ok) * chi) / math.sqrt(-ok)
    dl = (1 + z) * chi * 299792.458 / 70.0
    return z, 5 * np.log10(dl) + 25


@diagram("Distance and redshift", "Curve: flat model with 30% matter · points are illustrative, not measurements")
def hubble_diagram(c, t):
    a = ease(t, 0.6, 1)
    c.axes(300, 330, 1620, 840, "Redshift →", "Fainter, farther ↑", a)
    z, mu = dist_mod(0.3, 0.7, 1.2)
    def P(zz, m): return (300 + zz / 1.2 * 1320, 838 - (m - 33) / 12.5 * 500)
    rng = np.random.default_rng(15)
    for i in range(80):
        zz = float(rng.uniform(0.02, 1.15))
        m = float(np.interp(zz, z, mu)) + rng.normal(0, 0.17)
        c.circle(*P(zz, m), 6.5, WHITE, ease(t, 1.2 + i * 0.08, 0.6))
    c.path([P(a_, b_) for a_, b_ in zip(z[10:], mu[10:])], AMBER, 4, ease(t, 7, 0.5), ease(t, 7, 3.5))


@lru_cache(maxsize=16)
def expansion(om, ol):
    """a(t) with a=1, da/dt=1 (units of H0) today; integrates a'' = -om/(2a^2) + ol*a both ways."""
    out_t, out_a = [0.0], [1.0]
    for sgn in (-1, 1):
        x, v, tt, h = 1.0, 1.0, 0.0, 0.001 * sgn
        while 0.06 < x < 4.5 and abs(tt) < 2.6:
            v += 0.5 * h * (-0.5 * om / (x * x) + ol * x)
            x += h * v
            v += 0.5 * h * (-0.5 * om / (x * x) + ol * x)
            tt += h
            if sgn < 0:
                out_t.insert(0, tt); out_a.insert(0, x)
            else:
                out_t.append(tt); out_a.append(x)
    return np.array(out_t), np.array(out_a)


@diagram("Possible expansion histories", "Curves from the Friedmann equation, matched to today’s expansion rate")
def expansion_histories(c, t):
    a = ease(t, 0.6, 1)
    c.axes(300, 330, 1620, 840, "Time →", "Size of cosmic distances", a)
    def P(tt, s): return (300 + (tt + 1.2) / 3.4 * 1320, 838 - s / 3.2 * 500)
    for i, (om, ol, col, lab) in enumerate([(3.0, 0.0, RED, "lots of matter: expansion reverses"), (0.3, 0.0, BLUE, "little matter: slows, never stops"),
                                            (0.3, 0.7, AMBER, "with dark energy: speeds up")]):
        tt, s = expansion(om, ol)
        m = (tt >= -1.2) & (tt <= 2.2) & (s <= 3.2)
        c.path([P(x, y) for x, y in zip(tt[m], s[m])], col, 5, ease(t, 1 + i * 2.5, 0.4), ease(t, 1 + i * 2.5, 3))
        c.text(340, 360 + i * 52, lab, 30, col, alpha=ease(t, 2 + i * 2.5, 1))
    c.dashed([P(0, 0), P(0, 3.0)], GREY, 2, a)
    c.text(P(0, 0)[0], 868, "today", 26, WHITE, "c", alpha=a)


def _delta(c, t, turnaround):
    a = ease(t, 0.6, 1)
    zmax = 1.8 if turnaround else 1.0
    c.axes(320, 330, 1620, 840, "Redshift (looking farther back →)", "Supernova appears fainter ↑", a)
    ze, me = dist_mod(0.0, 0.0, zmax)
    def P(z, d): return (320 + z / zmax * 1300, 600 - d * 520)
    c.dashed([P(0, 0), P(zmax, 0)], GREY, 3, a)
    c.text(1180, 636, "dashed: nearly empty universe", 27, GREY, "c", alpha=a)
    curves = [((0.3, 0.7), AMBER, "accelerating model (30% matter, 70% dark energy)"), ((1.0, 0.0), BLUE, "matter only")]
    for i, ((om, ol), col, lab) in enumerate(curves):
        z, m = dist_mod(om, ol, zmax)
        d = m - me
        c.path([P(x, y) for x, y in zip(z, d) if y > -0.45], col, 5, ease(t, 1.5 + i * 2, 0.4), ease(t, 1.5 + i * 2, 3.5))
        c.text(340, 360 + i * 52, lab, 30, col, alpha=ease(t, 2.5 + i * 2, 1))
    if turnaround:
        z = np.linspace(0, zmax, 100)
        c.dashed([P(x, 0.2 * x) for x in z], RED, 4, ease(t, 7, 1.5))
        c.text(340, 464, "steady dimming by dust (illustrative)", 30, RED, alpha=ease(t, 7.5, 1))


@diagram("Fainter than expected", "Model curves relative to an empty universe")
def faint_sn(c, t):
    _delta(c, t, False)
    c.text(960, 990, "The distant supernovae lay above the dashed line", 34, AMBER, "c", SERIF_I, ease(t, 8.5, 1.5))


@diagram("The turnaround test", "Model curves relative to an empty universe")
def turnaround(c, t):
    _delta(c, t, True)
    c.text(960, 990, "Acceleration after an earlier slowdown bends back down", 34, AMBER, "c", SERIF_I, ease(t, 10, 1.5))


@diagram("The road to a discovery", "Timeline")
def accel_timeline(c, t):
    timeline(c, t, [("1988", "Supernova Cosmology\nProject begins", BLUE), ("1994", "High-z Supernova\nSearch Team forms", GREEN),
                    ("1998", "both teams report\nacceleration", AMBER), ("2005", "acoustic ruler seen\nin galaxy surveys", VIOLET),
                    ("2011", "Nobel Prize\nin Physics", WHITE)])


@diagram("Testing the shape of space")
def flatness(c, t):
    for i, (name, sub, k, col) in enumerate([("Closed", "angles add to more than 180°", 0.34, RED), ("Flat", "angles add to exactly 180°", 0.0, GREEN), ("Open", "angles add to less than 180°", -0.30, BLUE)]):
        a = ease(t, 0.8 + i * 1.3, 1)
        cx = 390 + i * 570
        v = np.array([(cx, 370), (cx - 210, 730), (cx + 210, 730)], float)
        cen = v.mean(0)
        for j in range(3):
            p, q = v[j], v[(j + 1) % 3]
            mid = (p + q) / 2
            ctrl = mid + (mid - cen) * k * 2.2
            c.path([(1 - u) ** 2 * p + 2 * (1 - u) * u * ctrl + u ** 2 * q for u in np.linspace(0, 1, 40)], col, 5, a, ease(t, 0.8 + i * 1.3, 2))
        c.text(cx, 830, name, 40, col, "c", SANS_B, a)
        c.text(cx, 882, sub, 27, WHITE, "c", alpha=a)
    b = ease(t, 7, 1.5)
    c.rect(960 - 270, 790, 960 + 270, 910, GREEN, b, 3)
    c.text(960, 975, "Microwave background measurements favour a geometry very close to flat", 32, GREEN, "c", SERIF_I, b)


@diagram("A ruler across cosmic time", "Schematic · acoustic scale seen at different distances")
def sn_bao(c, t):
    ox, oy = 220, 600
    a = ease(t, 0.6, 1)
    c.circle(ox, oy, 18, GREEN, a); c.text(ox, oy + 58, "observer", 28, GREEN, "c", alpha=a)
    for i, d in enumerate((520, 940, 1380)):
        b = ease(t, 1.2 + i * 2, 1.2)
        x = ox + d
        c.line((x, 480), (x, 720), AMBER, 7, b)
        c.line((ox, oy), (x, 480), DIM, 2, b); c.line((ox, oy), (x, 720), DIM, 2, b)
        ang = 2 * math.atan(120 / d)
        c.ellipse(ox, oy, 150 + i * 80, 150 + i * 80, 0, BLUE, b, 3, -math.degrees(ang / 2), math.degrees(ang / 2))
        c.text(x, 770, ["nearer", "farther", "farthest"][i], 30, WHITE, "c", alpha=b)
    c.text(960, 920, "A known length looks smaller the farther away it is", 34, WHITE, "c", SERIF_I, ease(t, 7, 1.5))


@diagram("One framework, many kinds of evidence", "The Lambda-CDM model")
def lcdm_budget(c, t):
    names = [("Microwave", "background", BLUE), ("Galaxy", "clustering", GREEN), ("Light", "elements", AMBER), ("Supernova", "distances", VIOLET)]
    for i, (n1, n2, col) in enumerate(names):
        a = ease(t, 0.8 + i * 1.2, 1)
        x = 300 + i * 440
        c.rect(x - 170, 320, x + 170, 480, (20, 30, 52), a); c.rect(x - 170, 320, x + 170, 326, col, a)
        c.text(x, 375, n1, 36, col, "c", SANS_B, a); c.text(x, 428, n2, 36, col, "c", SANS_B, a)
        c.arrow((x, 495), (960 + (x - 960) * 0.35, 680), col, 4, ease(t, 5.5, 1.5))
    b = ease(t, 7, 1.5)
    c.rect(480, 700, 1440, 890, (26, 40, 70), b)
    c.text(960, 765, "Λ-CDM", 70, WHITE, "c", SERIF, b)
    c.text(960, 842, "ordinary matter + cold dark matter + dark energy", 32, GREY, "c", alpha=b)


@diagram("Einstein’s equation with the cosmological constant", "Field equations of general relativity")
def lambda_eq(c, t):
    a = ease(t, 0.8, 1.5)
    h = ease(t, 4, 1.5)
    y = 560
    c.glow(790, y, 130, (150, 100, 40), 0.7 * h)
    c.text(240, y, "Gμν", 110, WHITE, "l", SERIF_I, a)
    c.text(560, y, "+", 100, WHITE, "c", SERIF, a)
    c.text(790, y, "Λ gμν", 110, AMBER if h > 0.5 else WHITE, "c", SERIF_I, a)
    c.text(1040, y, "=", 100, WHITE, "c", SERIF, a)
    c.text(1440, y, "(8πG/c⁴) Tμν", 96, WHITE, "c", SERIF_I, a)
    c.text(370, 720, "curvature of space-time", 30, BLUE, "c", alpha=ease(t, 2.5, 1))
    c.text(790, 800, "cosmological constant", 40, AMBER, "c", SANS_B, h)
    c.text(1440, 720, "matter and energy", 30, GREEN, "c", alpha=ease(t, 2.5, 1))


@diagram("Matter thins out; a constant does not", "Densities relative to today · 30% matter, 70% constant")
def density_evolution(c, t):
    a = ease(t, 0.6, 1)
    c.axes(320, 330, 1620, 840, "Size of the universe relative to today (logarithmic) →", "Energy density (logarithmic)", a)
    s = np.logspace(-0.9, 0.45, 200)
    def P(sc, d): return (320 + (math.log10(sc) + 0.9) / 1.35 * 1300, 838 - (math.log10(d) + 1.7) / 4.0 * 500)
    c.path([P(x, 0.3 * x ** -3) for x in s if 0.3 * x ** -3 < 180], BLUE, 5, a, ease(t, 1.5, 5))
    c.path([P(x, 0.7) for x in s], AMBER, 5, a, ease(t, 1.5, 5))
    c.text(520, 380, "matter", 36, BLUE, font=SANS_B, alpha=ease(t, 3, 1))
    c.text(520, P(0.2, 0.7)[1] - 34, "cosmological constant", 36, AMBER, font=SANS_B, alpha=ease(t, 3, 1))
    b = ease(t, 8, 1.5)
    x = P(1.0, 0.7)[0]
    c.dashed([(x, 360), (x, 838)], WHITE, 3, b); c.text(x, 330, "today", 28, WHITE, "c", alpha=b)
    eq = (0.3 / 0.7) ** (1 / 3)
    c.circle(*P(eq, 0.7), 12, WHITE, ease(t, 7, 1))
    c.text(P(eq, 0.7)[0] - 14, P(eq, 0.7)[1] + 50, "the two are equal", 28, WHITE, "r", alpha=ease(t, 7, 1))


@diagram("The equation-of-state number, w", "w = pressure ÷ energy density")
def w_values(c, t):
    def X(w): return 960 + (w + 0.67) * 800
    a = ease(t, 0.6, 1)
    c.arrow((220, 600), (1720, 600), GREY, 4, a)
    g = ease(t, 3, 1.5)
    c.rect(230, 560, X(-1 / 3), 640, GREEN, 0.25 * g)
    c.text(X(-0.85), 470, "accelerating expansion", 34, GREEN, "c", SANS_B, g)
    for i, (w, lab, sub, col, tt) in enumerate([(0.0, "w = 0", "ordinary matter", BLUE, 1.2), (-1 / 3, "w = −1/3", "threshold", WHITE, 3.2),
                                                (-1.0, "w = −1", "cosmological constant", AMBER, 5.5)]):
        b = ease(t, tt, 1)
        c.line((X(w), 555), (X(w), 645), col, 6, b)
        c.text(X(w), 710, lab, 40, col, "c", SERIF_I, b)
        c.text(X(w), 765, sub, 28, WHITE, "c", alpha=b)
    p = ease(t, 8, 1.5)
    c.text(300, 710, "w < −1", 40, RED, "c", SERIF_I, p)
    c.text(300, 765, "“phantom” (speculative)", 28, WHITE, "c", alpha=p)


@diagram("The cosmological constant problem", "Often-quoted estimate; the size of the mismatch depends on assumptions")
def vacuum_gap(c, t):
    a = ease(t, 0.8, 1)
    c.rect(500, 830, 700, 850, GREEN, a)
    c.text(600, 905, "observed", 36, GREEN, "c", SANS_B, a)
    g = ease(t, 2.5, 8)
    top = 850 - 600 * g
    for y in range(int(top), 850, 6):
        c.rect(1180, y, 1380, y + 5, RED, 0.35 + 0.65 * (850 - y) / 600)
    c.text(1280, 905, "naive quantum estimate", 36, RED, "c", SANS_B, ease(t, 2, 1))
    c.text(960, 480, f"× 10^{int(round(120 * g))}", 90, WHITE, "c", SERIF, ease(t, 3, 1))
    c.text(960, 560, "logarithmic comparison", 28, GREY, "c", alpha=ease(t, 3, 1))


@diagram("Quintessence: a slowly changing field", "Hypothesis · schematic potential")
def quintessence(c, t):
    def V(u): return 0.16 + 0.78 * math.exp(-3.0 * u)
    def P(u, v): return (330 + u * 1300, 850 - v * 520)
    a = ease(t, 0.6, 1)
    c.axes(320, 330, 1620, 860, "Value of the field →", "Stored energy", a)
    c.path([P(u, V(u)) for u in np.linspace(0.0, 1, 200)], VIOLET, 5, a, ease(t, 1, 3))
    u = 0.08 + 0.75 * ease(t, 3.5, 13)
    x, y = P(u, V(u))
    c.glow(x, y - 20, 34, AMBER, ease(t, 3, 1)); c.circle(x, y - 22, 20, AMBER, ease(t, 3, 1))
    c.text(960, 990, "If the field moves, dark energy changes with time and w differs from −1", 31, WHITE, "c", SERIF_I, ease(t, 8, 1.5))


@diagram("How strong is the hint?", "Preference for changing dark energy · DESI DR2 with other data (2025) and revised supernovae")
def sigma_scale(c, t):
    def X(s): return 260 + s / 6 * 1400
    a = ease(t, 0.6, 1)
    c.arrow((240, 760), (1720, 760), GREY, 4, a)
    for s in range(7):
        c.line((X(s), 750), (X(s), 770), GREY, 3, a); c.text(X(s), 812, f"{s}σ", 30, GREY, "c", alpha=a)
    b = ease(t, 2, 1.5)
    c.rect(X(2.8), 640, X(2.8) + (X(4.2) - X(2.8)) * b, 700, BLUE, 0.8 * b)
    c.text(X(3.5), 590, "range across data combinations: 2.8σ to 4.2σ", 34, BLUE, "c", alpha=b)
    d = ease(t, 6, 2.5)
    xx = X(4.2) + (X(3.2) - X(4.2)) * d
    e = ease(t, 5.5, 1)
    c.circle(xx, 670, 17, AMBER, e)
    c.text(X(2.8), 460, "revised supernova calibration: 4.2σ → 3.2σ", 36, AMBER, "c", SANS_B, e)
    c.arrow((X(4.2), 510), (X(3.2), 510), AMBER, 4, d)
    f = ease(t, 9, 1.2)
    c.dashed([(X(5), 420), (X(5), 750)], GREEN, 5, f)
    c.text(X(5), 380, "usual discovery threshold", 32, GREEN, "c", alpha=f)


@diagram("Possible long-term futures", "Speculative extrapolations · depends on what dark energy is")
def fates(c, t):
    a = ease(t, 0.6, 1)
    c.axes(320, 330, 1620, 840, "Future time →", "Size of cosmic distances", a)
    u = np.linspace(0, 1, 200)
    def P(x, y): return (320 + x * 1300, 838 - y * 500)
    c.path([P(x, 0.06 + 0.17 * x) for x in u * 0.28], WHITE, 6, a)
    sx, sy = 0.28, 0.06 + 0.17 * 0.28
    for i, (f, col, lab) in enumerate([(lambda v: sy + 0.12 * v + 0.55 * v * v, AMBER, "constant: accelerates indefinitely"),
                                       (lambda v: sy + 0.42 * v - 0.08 * v * v, BLUE, "weakening: acceleration could ease"),
                                       (lambda v: sy + 0.1 * v + 0.07 * v / max(0.02, 0.5 - v), RED, "growing “phantom”: Big Rip (no good evidence)")]):
        v = np.linspace(0, 0.72, 200)
        pts = [P(sx + x, f(x)) for x in v if f(x) < 1.0 and (i != 2 or x < 0.49)]
        c.path(pts, col, 5, ease(t, 1.5 + i * 2.5, 0.4), ease(t, 1.5 + i * 2.5, 3))
        c.text(340, 360 + i * 52, lab, 30, col, alpha=ease(t, 2.5 + i * 2.5, 1))
    c.dashed([P(sx, 0), P(sx, 0.55)], GREY, 2, a); c.text(P(sx, 0)[0], 870, "today", 26, WHITE, "c", alpha=a)


# ---------------- chapter 10 ----------------
@lru_cache(maxsize=1)
def _zeld():
    n = 150
    rng = np.random.default_rng(21)
    k = np.fft.fftfreq(n)
    kx, ky = np.meshgrid(k, k)
    k2 = kx ** 2 + ky ** 2
    k2[0, 0] = 1
    amp = k2 ** -0.45 * np.exp(-k2 / (2 * 0.075 ** 2))
    amp[0, 0] = 0
    delta = np.fft.fft2(rng.normal(size=(n, n))) * amp
    sx = np.real(np.fft.ifft2(1j * kx / (TAU * k2) * delta))
    sy = np.real(np.fft.ifft2(1j * ky / (TAU * k2) * delta))
    norm = np.std(np.concatenate([sx.ravel(), sy.ravel()]))
    q = np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).astype(float)
    return n, q, np.stack([sx, sy], -1) / norm


def _web(c, D, alpha):
    n, q, s = _zeld()
    p = (q + s * D * 3.4) % n
    h = np.zeros((380, 380), np.float32)
    big = np.concatenate([p.reshape(-1, 2), ((p + 0.5) % n).reshape(-1, 2)])
    ij = (big / n * 380).astype(int) % 380
    np.add.at(h, (ij[:, 1], ij[:, 0]), 1.0)
    import cv2
    h = cv2.GaussianBlur(h, (0, 0), 0.9)
    v = np.clip(np.log1p(h * 3.2) / 3.0, 0, 1)
    rgb = np.stack([v ** 1.6 * 210, v ** 1.25 * 220, v ** 0.75 * 255], -1)
    img = cv2.resize(rgb.astype(np.float32), (760, 760), interpolation=cv2.INTER_CUBIC)
    x0, y0 = 580, 220
    roi = c.img[y0:y0 + 760, x0:x0 + 760].astype(np.float32)
    c.img[y0:y0 + 760, x0:x0 + 760] = np.clip(roi * (1 - 0.9 * alpha) + img * alpha, 0, 255).astype(np.uint8)


@diagram("Gravity grows the web", "Original 2-D illustration using the Zel’dovich approximation (not a full simulation)")
def seeds(c, t):
    D = 0.06 + 1.0 * ease(t, 2, 14)
    _web(c, D, ease(t, 0.6, 1.5))
    c.text(300, 500, "Nearly uniform", 40, WHITE, "c", SERIF_I, ease(t, 1, 1) * (1 - ease(t, 7, 2)))
    c.text(1630, 640, "Sheets, filaments,", 40, AMBER, "c", SERIF_I, ease(t, 10, 2))
    c.text(1630, 695, "knots and voids", 40, AMBER, "c", SERIF_I, ease(t, 10, 2))


@diagram("Filaments and voids", "Original 2-D illustration using the Zel’dovich approximation (not a full simulation)")
def voids(c, t):
    _web(c, 0.8 + 0.25 * ease(t, 0, 16), ease(t, 0.6, 1.5))
    a = ease(t, 3, 1.5)
    c.text(300, 470, "Voids", 44, BLUE, "c", SANS_B, a); c.text(300, 530, "most of the volume", 30, WHITE, "c", alpha=a)
    b = ease(t, 6, 1.5)
    c.text(1630, 640, "Filaments and walls", 40, AMBER, "c", SANS_B, b); c.text(1630, 700, "most of the galaxies", 30, WHITE, "c", alpha=b)


@diagram("The acoustic bump in galaxy pairs", "Schematic correlation function")
def bao(c, t):
    a = ease(t, 0.6, 1)
    c.axes(320, 330, 1620, 840, "Separation between pairs of galaxies →", "Excess number of pairs", a)
    x = np.linspace(0, 1, 300)
    y = 0.86 * np.exp(-x / 0.14) + 0.06 + 0.17 * np.exp(-((x - 0.66) / 0.055) ** 2)
    c.path(list(zip(320 + x * 1300, 838 - 470 * y)), BLUE, 5, a, ease(t, 1.2, 6))
    b = ease(t, 6, 1.5)
    px = 320 + 0.66 * 1300
    c.dashed([(px, 620), (px, 838)], AMBER, 3, b)
    c.text(px, 560, "slight excess near 500 million light-years", 34, AMBER, "c", SANS_B, b)


# ---------------- added after visual review ----------------
@diagram("Primordial black holes: an idea", "Hypothesis · schematic · none has been confirmed")
def pbh(c, t):
    rng = np.random.default_rng(5)
    dots = rng.uniform(-1, 1, (150, 2))
    dots = dots[(dots ** 2).sum(1) < 1]
    for i, (head, sub) in enumerate([("The very early universe", "slightly uneven density"),
                                     ("Rare, very dense regions", "might collapse under gravity"),
                                     ("Possible survivors", "unseen black holes today")]):
        a = ease(t, 0.8 + i * 3.2, 1.2)
        x, y = 390 + i * 570, 540
        c.circle(x, y, 205, (16, 24, 44), a)
        if i < 2:
            for k, (u, v) in enumerate(dots):
                tw = 0.75 + 0.25 * math.sin(0.7 * t + k)
                pull = ease(t, 5.5, 8) * 0.72 if i == 1 else 0.0
                c.circle(x + u * 190 * (1 - pull), y + v * 190 * (1 - pull), 4, BLUE, a * 0.6 * tw)
        if i == 1:
            b = ease(t, 9, 4)
            c.glow(x, y, 110, AMBER, 0.45 * b * (0.85 + 0.15 * math.sin(1.1 * t)))
            c.circle(x, y, 40 * b, (0, 0, 0), b)
        if i == 2:
            for k in range(7):
                ang = k * TAU / 7 + 0.05 * t
                rad = 70 + 18 * (k % 4) + 12 * (k % 3)
                px, py = x + rad * math.cos(ang), y + rad * math.sin(ang)
                c.glow(px, py, 34, VIOLET, 0.55 * a)
                c.circle(px, py, 11, (0, 0, 0), a)
        c.text(x, 805, head, 34, AMBER if i else BLUE, "c", SANS_B, a)
        c.text(x, 855, sub, 28, WHITE, "c", alpha=a)
        if i:
            c.arrow((x - 345, y), (x - 225, y), GREY, 3, a)
    c.text(960, 940, "Observations limit how common they could be", 34, WHITE, "c", SERIF_I, ease(t, 12, 1.5))


@diagram("Inflation: stretching tiny ripples", "Hypothesis · schematic · not to scale")
def inflation(c, t):
    grow = ease(t, 3.0, 9.0)
    half = 130 + 670 * grow
    u = np.linspace(-1, 1, 500)
    wave = np.sin(7.3 * u + 0.4) + 0.55 * np.sin(15.1 * u + 2.0) + 0.3 * np.sin(27.0 * u + 0.9)
    wave *= 1 + 0.05 * math.sin(0.8 * t)
    a = ease(t, 0.8, 1.2)
    x = 960 + u * half
    c.line((960 - half, 560), (960 + half, 560), DIM, 2, a)
    c.path(list(zip(x, 560 + wave * (34 + 46 * grow))), BLUE, 5, a, ease(t, 1.0, 2.0))
    for sx in (960 - half, 960 + half):
        c.line((sx, 420), (sx, 700), AMBER, 2, a)
    c.text(960, 330, "Tiny quantum fluctuations", 40, WHITE, "c", SERIF_I, ease(t, 1.2, 1) * (1 - ease(t, 6, 2)))
    c.text(960, 330, "Stretched to astronomical size", 40, AMBER, "c", SERIF_I, ease(t, 8, 2))
    b = ease(t, 12, 1.5)
    c.text(960, 820, "Proposed origin of the density variations in the microwave background", 32, WHITE, "c", alpha=b)
    c.text(960, 880, "Fits many observations; not yet confirmed", 32, GREY, "c", alpha=b)


# ---------------- chapter 11-12 ----------------
WFI =[(-2.5, 0.35), (-1.5, 0.12), (-0.5, 0.0), (0.5, 0.0), (1.5, 0.12), (2.5, 0.35)]


def _wfi(c, cx, cy, s, alpha, t):
    for i, (x, y) in enumerate(WFI):
        for j in range(3):
            k = i * 3 + j
            a = alpha * ease(t, 1 + k * 0.13, 0.6)
            px, py = cx + x * s * 1.06, cy + (y + (j - 1) * 1.06) * s
            c.rect(px - s / 2, py - s / 2, px + s / 2, py + s / 2, BLUE, 0.3 * a)
            c.rect(px - s / 2, py - s / 2, px + s / 2, py + s / 2, BLUE, a, 3)


@diagram("One Roman image compared", "Relative sky areas to scale · detector layout simplified")
def roman_fov(c, t):
    pxdeg = 950.0
    _wfi(c, 520, 570, 0.125 * pxdeg, 1, t)
    c.text(520, 900, "Roman Wide Field Instrument", 34, BLUE, "c", SANS_B, ease(t, 3, 1))
    c.text(520, 950, "about 0.28 square degrees per image", 28, WHITE, "c", alpha=ease(t, 3, 1))
    m = ease(t, 8, 1.2)
    r = 0.26 * pxdeg
    c.circle(1230, 570, r, GREY, 0.22 * m)
    c.circle(1230, 570, r, WHITE, m, 2)
    c.text(1230, 900, "Full Moon", 34, WHITE, "c", SANS_B, m)
    c.text(1230, 950, "same angular scale", 28, GREY, "c", alpha=m)
    a = ease(t, 5, 1.2)
    w = 202 / 3600 * pxdeg
    c.rect(1570, 420 - w / 2, 1570 + w, 420 + w / 2, AMBER, a, 4)
    c.text(1545, 490, "Hubble ACS", 32, AMBER, font=SANS_B, alpha=a)
    c.text(1545, 535, "visible-light camera", 26, WHITE, alpha=a)
    b = ease(t, 6.5, 1.2)
    wx, wy = 136 / 3600 * pxdeg, 123 / 3600 * pxdeg
    c.rect(1570, 650 - wy / 2, 1570 + wx, 650 + wy / 2, GREEN, b, 4)
    c.text(1545, 715, "Hubble WFC3", 32, GREEN, font=SANS_B, alpha=b)
    c.text(1545, 760, "infrared channel", 26, WHITE, alpha=b)


@diagram("The Wide Field Instrument", "Detector layout simplified · NASA mission figures")
def roman_wfi(c, t):
    _wfi(c, 620, 580, 150, 1, t)
    c.text(620, 920, "18 detectors, each 4096 × 4096 pixels", 32, WHITE, "c", alpha=ease(t, 3.5, 1))
    for i, (h, s, col) in enumerate([("About 300 million pixels", "one shared focal plane", BLUE),
                                     ("0.48 to 2.3 micrometres", "red visible light to near infrared", AMBER),
                                     ("Filters, grism and prism", "images and low-resolution spectra", GREEN)]):
        a = ease(t, 4.5 + i * 1.8, 1)
        c.rect(1170, 340 + i * 190, 1180, 460 + i * 190, col, a)
        c.text(1210, 375 + i * 190, h, 38, col, font=SANS_B, alpha=a)
        c.text(1210, 430 + i * 190, s, 28, WHITE, alpha=a)


@diagram("Roman’s first months", "NASA announcements as of 28 November 2026")
def roman_timeline(c, t):
    timeline(c, t, [("30 Aug", "launch on\nFalcon Heavy", AMBER), ("1 Sep", "antenna and\nsunshade deployed", WHITE), ("15 Sep", "main camera\nswitched on", BLUE),
                    ("22 Oct", "science\ncommissioning", GREEN), ("13 Nov", "instruments\naligned", GREEN), ("7 Dec", "first images\n(scheduled)", VIOLET),
                    ("Early 2027", "science operations\n(expected)", VIOLET)], x0=130, x1=1790)


@diagram("Bound for L2")
def l2_orbit(c, t):
    a = ease(t, 0.6, 1)
    c.glow(180, 600, 150, (255, 180, 80), a); c.circle(180, 600, 75, (255, 214, 140), a)
    c.circle(960, 600, 34, BLUE, a); c.ellipse(960, 600, 190, 190, 0, DIM, 0.8 * a, 2)
    c.circle(960 + 190 * math.cos(t * 0.35), 600 + 190 * math.sin(t * 0.35), 10, GREY, a)
    c.dashed([(260, 600), (1750, 600)], DIM, 2, a)
    lx = 1520
    b = ease(t, 2.5, 1.2)
    c.line((lx - 12, 588), (lx + 12, 612), WHITE, 3, b); c.line((lx - 12, 612), (lx + 12, 588), WHITE, 3, b)
    c.ellipse(lx, 600, 85, 210, 0, AMBER, 0.7 * b, 3)
    ang = t * 0.55
    x, y = lx + 85 * math.cos(ang), 600 + 210 * math.sin(ang)
    c.glow(x, y, 26, AMBER, b); c.circle(x, y, 13, AMBER, b)
    c.text(180, 740, "Sun", 32, WHITE, "c", alpha=a); c.text(960, 850, "Earth and Moon", 32, WHITE, "c", alpha=a)
    c.text(1520, 880, "Roman’s orbit around L2", 32, AMBER, "c", alpha=b)
    d = ease(t, 5, 1.2)
    c.arrow((1010, 300), (1505, 300), WHITE, 3, d); c.arrow((1505, 300), (1010, 300), WHITE, 3, d)
    c.text(1258, 258, "about 1.5 million km", 36, WHITE, "c", SANS_B, d)


@diagram("Three core community surveys", "Planned figures from NASA · subject to refinement")
def roman_surveys(c, t):
    for i, (h, l, col) in enumerate([
            ("High-Latitude Wide-Area", ["more than 5,000 sq. degrees", "about 12% of the sky", "imaging + spectroscopy", "just under 1.5 years"], BLUE),
            ("High-Latitude Time-Domain", ["main part: about 18 sq. degrees", "revisited every 5 days", "for about 2 years", "exploding stars and more"], AMBER),
            ("Galactic Bulge Time-Domain", ["six fields, 1.7 sq. degrees", "imaged every 12 minutes", "during six seasons", "planets, microlensing"], GREEN)]):
        card(c, 130 + i * 570, 340, 520, 380, h, l, col, ease(t, 0.8 + i * 2.2, 1.2))
    c.text(960, 860, "About a quarter or more of Roman’s time is also reserved for community-proposed observations", 28, GREY, "c", alpha=ease(t, 7.5, 1))


@diagram("How much sky is 12 percent?", "Area comparison only · does not show the survey’s location")
def roman_wide(c, t):
    for k in range(100):
        i, j = k % 20, k // 20
        x, y = 285 + i * 68, 380 + j * 88
        on = 42 <= k % 100 and False
        c.rect(x, y, x + 58, y + 76, DIM, 0.55 * ease(t, 0.6, 1))
    for n, k in enumerate([26, 27, 28, 29, 46, 47, 48, 49, 66, 67, 68, 69]):
        i, j = k % 20, k // 20
        x, y = 285 + i * 68, 380 + j * 88
        c.rect(x, y, x + 58, y + 76, BLUE, ease(t, 2.5 + n * 0.35, 0.8))
    c.text(960, 900, "Wide-Area Survey: more than 5,000 square degrees", 36, BLUE, "c", SANS_B, ease(t, 6, 1))
    c.text(960, 955, "each tile represents one percent of the whole sky", 28, WHITE, "c", alpha=ease(t, 3, 1))


@diagram("Watching for change", "Illustrative · one supernova found by repeated visits")
def roman_timedomain(c, t):
    a = ease(t, 0.6, 1)
    n = 14
    k = int(min(n, max(0, (t - 1.5) / 0.9)))
    rng = np.random.default_rng(31)
    stars = rng.uniform(0, 1, (60, 2))
    c.rect(200, 340, 760, 900, (10, 16, 30), a); c.rect(200, 340, 760, 900, GREY, a, 3)
    for sx, sy in stars:
        c.circle(215 + sx * 530, 355 + sy * 530, 3.5, WHITE, 0.7 * a)
    c.ellipse(500, 590, 90, 34, -25, (150, 130, 110), 0.7 * a)
    lum = [0, 0, 0.12, 0.45, 0.85, 1.0, 0.9, 0.72, 0.56, 0.43, 0.33, 0.26, 0.2, 0.16]
    if k > 0:
        v = lum[k - 1]
        c.glow(548, 566, 30 * v + 1, (210, 230, 255), v); c.circle(548, 566, 11 * v, WHITE, 1)
    c.axes(980, 380, 1720, 820, "Visits, five days apart →", "Brightness", a)
    for i in range(k):
        x = 1010 + i * 52
        c.circle(x, 800 - 380 * lum[i], 10, AMBER, 1)
        if i:
            c.line((x - 52, 800 - 380 * lum[i - 1]), (x, 800 - 380 * lum[i]), AMBER, 3, 0.7)
    c.text(480, 950, "same field of sky, again and again", 30, WHITE, "c", alpha=a)


@diagram("Finding planets by microlensing", "Illustrative light curve")
def roman_bulge(c, t):
    a = ease(t, 0.6, 1)
    c.axes(330, 340, 1620, 830, "Time →", "Brightness of a background star", a)
    x = np.linspace(-2.2, 2.2, 500)
    u = np.sqrt(x ** 2 + 0.38 ** 2)
    A = (u ** 2 + 2) / (u * np.sqrt(u ** 2 + 4))
    y = (A - 1) / (A.max() - 1) * 0.82 + 0.24 * np.exp(-((x - 0.72) / 0.045) ** 2)
    c.path(list(zip(330 + (x + 2.2) / 4.4 * 1290, 800 - 420 * y)), BLUE, 5, a, ease(t, 1.5, 9))
    c.text(720, 400, "a foreground star bends and magnifies the light", 30, BLUE, "c", alpha=ease(t, 5, 1))
    b = ease(t, 9, 1.2)
    px = 330 + (0.72 + 2.2) / 4.4 * 1290
    c.text(px + 60, 430, "brief extra bump:", 32, AMBER, alpha=b)
    c.text(px + 60, 474, "a planet", 32, AMBER, alpha=b)


@diagram("The next generation of searches", "Broad directions · no outcome guaranteed")
def next_detectors(c, t):
    for i, (h, l, col) in enumerate([
            ("Larger xenon detectors", ["far more target mass", "reaching toward", "the neutrino fog", ""], BLUE),
            ("Low-mass searches", ["quantum sensors", "special crystals", "superconducting devices", ""], GREEN),
            ("Axion experiments", ["new resonators", "wider mass ranges", "quantum-limited", "amplifiers"], VIOLET)]):
        card(c, 130 + i * 570, 380, 520, 380, h, l, col, ease(t, 0.8 + i * 2, 1.2))


@diagram("Dark energy: where things stand", "Summary as of November 2026")
def de_status(c, t):
    card(c, 160, 340, 760, 470, "Well supported", ["Expansion is accelerating", "Seen with supernovae", "Consistent with the microwave", "background and galaxy clustering", "A constant fits much of the data"], GREEN, ease(t, 0.8, 1.2))
    card(c, 1000, 340, 760, 470, "Open", ["What causes the acceleration?", "Does it change with time?", "Why is its density so small?", "Does gravity differ on", "the largest scales?"], AMBER, ease(t, 4, 1.2))


@diagram("Open tensions", "Current discrepancies under study · any may prove to be measurement effects")
def tensions(c, t):
    for i, (h, l, col) in enumerate([
            ("Expansion rate", ["local measurements and", "early-universe inference", "disagree", ""], AMBER),
            ("Clumpiness of matter", ["some methods differ;", "recent analyses narrow", "the gap in places", ""], BLUE),
            ("Early galaxies", ["more bright ones than", "many models expected", "", ""], VIOLET)]):
        card(c, 130 + i * 570, 400, 520, 360, h, l, col, ease(t, 0.8 + i * 2, 1.2))


@diagram("What the surveys might find", "Possibilities, not predictions")
def possibilities(c, t):
    items = [("A constant", ["matches Lambda ever", "more precisely"], AMBER), ("A change", ["dark energy has", "varied over time"], BLUE),
             ("New gravity", ["growth and expansion", "do not agree"], VIOLET), ("Hidden errors", ["today’s tensions", "dissolve"], GREEN)]
    for i, (h, l, col) in enumerate(items):
        card(c, 130 + i * 425, 430, 385, 270, h, l, col, ease(t, 0.8 + i * 2.2, 1.2))


if __name__ == "__main__":
    import json
    from pathlib import Path
    from PIL import Image, ImageDraw
    from common import PIPE
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    picks = json.load(open(PIPE / "picks.json", encoding="utf-8"))
    used = [p[2:] for sc in picks.values() for row in sc for p in row if isinstance(p, str)]
    missing = [u for u in used if u not in REG]
    unused = [r for r in REG if r not in used]
    print("diagrams", len(REG), "used", len(used), "missing", missing, "unused", unused)
    names = [u for u in used if u in REG]
    for s in range(0, len(names), 12):
        sheet = Image.new("RGB", (1920, 4 * 360), (255, 255, 255))
        for i, n in enumerate(names[s:s + 12]):
            im = Image.fromarray(frame(n, 15.0)).resize((636, 358))
            ImageDraw.Draw(im).text((8, 4), n, fill=(255, 255, 0))
            sheet.paste(im, ((i % 3) * 642, (i // 3) * 360))
        sheet.save(out / f"diag_{s // 12 + 1}.jpg", quality=88)
    import time
    t0 = time.time()
    for n in names:
        for tt in (0.0, 2.2, 5.0, 8.3):
            frame(n, tt)
    print("avg ms per frame", (time.time() - t0) / (4 * len(names)) * 1000)
