"""Render the 3D Moon shots (moon3d.py) to video clips in Assets/Renders and register them as assets.

Usage: python globes.py [name ...]     (default: all missing clips)   --preview NAME  (three stills)
Each clip is a camera move over NASA LRO data; place markers are drawn on top.
"""
import json
import math
import subprocess
import sys

import cv2
import numpy as np

import moon3d as m
from common import ASSETS, FPS, H, W, ff
from gfx import AMBER, SANS_B, WHITE, Canvas

OUT = ASSETS / "Renders"
SCALE = 0.75                      # internal render size, upscaled to 1920x1080
SECONDS = 22.0                    # longer than any slot a clip is given in the edit
NOTE = "Visualisation of NASA LRO data"
CREDIT = "Visualisation: RestoraScience · Data: NASA LRO (LROC, LOLA) via NASA SVS CGI Moon Kit"

P = {  # place: (lat, lon)
    "Sea of Tranquillity": (8.5, 31.4), "Sea of Serenity": (28.0, 17.5), "Sea of Rains": (32.8, -15.6),
    "Ocean of Storms": (18.4, -57.4), "Sea of Crises": (17.0, 59.1), "Sea of Clouds": (-21.3, -16.6),
    "Copernicus": (9.6, -20.1), "Tycho": (-43.3, -11.4), "Clavius": (-58.4, -14.4), "Orientale": (-19.4, -92.8),
    "Montes Apenninus": (19.0, -3.0), "Hadley Rille": (25.0, 3.0), "Aristarchus": (23.7, -47.4),
    "Schröter's Valley": (26.2, -50.8), "Marius Hills": (13.3, -55.4), "Reiner Gamma": (7.5, -59.0),
    "Apollo 11": (0.67, 23.47), "Apollo 12": (-3.01, -23.42), "Apollo 14": (-3.65, -17.47),
    "Apollo 15": (26.13, 3.63), "Apollo 16": (-8.97, 15.50), "Apollo 17": (20.19, 30.77),
    "South Pole–Aitken basin": (-53.0, -169.0), "Chang'e 4": (-45.44, 177.6), "Chang'e 6": (-41.6, -153.98),
    "Hertzsprung": (2.0, -128.7), "Korolev": (-4.4, -157.4), "Tsiolkovskiy": (-20.4, 129.1), "Moscoviense": (27.3, 147.9),
    "Shackleton": (-89.67, 129.78), "Chandrayaan-3": (-69.37, 32.32), "Odysseus (IM-1)": (-80.13, 1.44),
    "Peary": (88.6, 33.0), "Mons Rümker": (40.8, -58.1), "Blue Ghost": (18.56, 61.81), "Chang'e 5": (43.06, -51.92), "Rupes Recta": (-22.1, -7.8),
}


def sun_at(lat, lon, elev, from_east=True):
    """Sun direction giving solar elevation `elev` degrees at (lat, lon) on the equatorial plane approx."""
    return m.sph(0, lon + (90 - elev) * (1 if from_east else -1))


def orbit(lat0, lon0, lat1, lon1, d0, d1):
    def f(u):
        e = m.ease(u)
        la, lo = m.slerp_ll((lat0, lon0), (lat1, lon1), e)
        d = math.exp(math.log(d0) + (math.log(d1) - math.log(d0)) * e)
        return m.sph(la, lo) * d, np.zeros(3)
    return f


def fly(start, end, d0, d1, tilt=0.0, look0=0.0, look1=1.0):
    """Camera glides from above `start` to above `end` (lat, lon), distance d0 -> d1 (in lunar radii from centre).
    tilt: degrees by which the camera trails behind (south of) the target for an oblique view."""
    def f(u):
        e = m.ease(u)
        la, lo = m.slerp_ll(start, end, e)
        d = math.exp(math.log(d0) + (math.log(d1) - math.log(d0)) * e)
        cam = m.sph(la - tilt * e, lo) * d
        look = look0 + (look1 - look0) * e
        return cam, m.sph(la, lo) * look
    return f


SHOTS = {
    # name: dict(title, cam(u), sun(u), fov, markers, mode, exposure, label_from)
    "g_rise": dict(title="The near side of the Moon", cam=orbit(-3, -6, 3, 6, 4.4, 4.1), sun=lambda u: m.sph(0, -112 + 50 * u), fov=30),
    "g_phases": dict(title="Phases: sunlight sweeping across the near side", cam=orbit(0, 0, 0, 0, 4.3, 4.3), sun=lambda u: m.sph(1.5, -160 + 250 * u), fov=30),
    "g_libration": dict(title="Libration: the Moon appears to rock", cam=lambda u: (m.sph(6.7 * math.sin(2 * math.pi * u), 7.9 * math.sin(2 * math.pi * u + 1.3)) * 4.3, np.zeros(3)), sun=lambda u: m.sph(0, -25), fov=30),
    "g_maria": dict(title="The dark seas of the near side", cam=fly((10, 30), (25, -40), 2.6, 2.3, tilt=8), sun=lambda u: m.sph(0, -20), fov=34,
                    markers=["Sea of Tranquillity", "Sea of Serenity", "Sea of Rains", "Ocean of Storms", "Copernicus"]),
    "g_crisium": dict(title="The Sea of Crises", cam=fly((10, 40), (17, 59), 2.2, 1.75, tilt=10), sun=lambda u: m.sph(0, 140 - 20 * u), fov=34, markers=["Sea of Crises", "Blue Ghost"]),
    "g_copernicus": dict(title="Copernicus crater", cam=fly((2, -8), (8.5, -20.1), 1.9, 1.32, tilt=7, look1=1.0), sun=lambda u: m.sph(0, -20.1 - 76 + 6 * u), fov=30, markers=["Copernicus"]),
    "g_tycho": dict(title="Tycho and its rays", cam=fly((-25, -5), (-43.3, -11.4), 2.3, 1.55, tilt=6), sun=lambda u: m.sph(-20, -30), fov=32, markers=["Tycho", "Clavius"]),
    "g_clavius": dict(title="Clavius crater", cam=fly((-35, -5), (-56, -14.4), 2.0, 1.45, tilt=6), sun=lambda u: m.sph(-10, -14.4 - 78 + 6 * u), fov=30, markers=["Clavius", "Tycho"]),
    "g_rumker": dict(title="Mons Rümker, a volcanic plateau", cam=fly((30, -45), (41, -56), 1.8, 1.4, tilt=7), sun=lambda u: m.sph(0, -58 - 76 + 5 * u), fov=30, markers=["Mons Rümker", "Chang'e 5"]),
    "g_orientale": dict(title="The Orientale basin", cam=fly((-5, -60), (-19.4, -92.8), 2.6, 1.9), sun=lambda u: m.sph(0, -92.8 + 70 + 4 * u), fov=34, markers=["Orientale"]),
    "g_apennines": dict(title="The Apennine mountains and Hadley Rille", cam=fly((12, -6), (23, 1), 1.55, 1.28, tilt=8), sun=lambda u: m.sph(0, -3 - 80 + 5 * u), fov=30, markers=["Montes Apenninus", "Hadley Rille", "Apollo 15"]),
    "g_aristarchus": dict(title="The Aristarchus Plateau", cam=fly((15, -30), (24, -48), 1.8, 1.35, tilt=8), sun=lambda u: m.sph(0, -48 - 70 + 5 * u), fov=30, markers=["Aristarchus", "Schröter's Valley", "Marius Hills", "Reiner Gamma"]),
    "g_apollo": dict(title="The six Apollo landing sites", cam=orbit(5, 20, 5, -5, 3.3, 3.0), sun=lambda u: m.sph(0, -35), fov=34,
                     markers=["Apollo 11", "Apollo 12", "Apollo 14", "Apollo 15", "Apollo 16", "Apollo 17"], stagger=True),
    "g_tranquility": dict(title="Approaching Tranquility Base", cam=fly((-6, 12), (0.67, 23.47), 1.9, 1.25, tilt=6), sun=lambda u: m.sph(0, 23.5 - 75 + 5 * u), fov=30, markers=["Apollo 11"]),
    "g_taurus": dict(title="Approaching Taurus-Littrow", cam=fly((10, 18), (20.19, 30.77), 1.8, 1.25, tilt=7), sun=lambda u: m.sph(0, 30.8 - 72 + 5 * u), fov=30, markers=["Apollo 17"]),
    "g_farside": dict(title="Turning toward the far side", cam=orbit(0, 20, -5, 175, 4.2, 4.2), sun=lambda u: m.sph(0, 90 + 60 * u), fov=30),
    "g_spa": dict(title="Elevation of the far side (LOLA)", cam=orbit(-25, 165, -35, -170, 4.2, 4.0), sun=lambda u: m.sph(-20, 150), fov=30, mode="elevation",
                  markers=["South Pole–Aitken basin"], note="Elevation map from NASA LRO laser altimeter data · blue is low, red and white high"),
    "g_change": dict(title="Far side landing sites", cam=fly((-20, -175), (-43, -170), 2.4, 1.75), sun=lambda u: m.sph(-10, -165 + 20 * u), fov=34, markers=["Chang'e 4", "Chang'e 6", "Korolev"]),
    "g_hertz": dict(title="The far side highlands", cam=fly((10, 150), (0, -130), 2.0, 2.0, tilt=5), sun=lambda u: m.sph(0, 175), fov=34, markers=["Moscoviense", "Tsiolkovskiy", "Hertzsprung", "Korolev"], stagger=True),
    "g_south": dict(title="The south pole under a low Sun", cam=lambda u: (m.sph(-62, 30 + 20 * u) * 1.9, m.sph(-85, 30) * 0.95), sun=lambda u: m.sph(-1.5, 15 + 40 * u), fov=34,
                    markers=["Shackleton", "Chandrayaan-3", "Odysseus (IM-1)"]),
    "g_north": dict(title="The north polar region", cam=lambda u: (m.sph(62, 10 + 20 * u) * 1.9, m.sph(85, 10) * 0.95), sun=lambda u: m.sph(1.5, 120 + 120 * u), fov=34, markers=["Peary"]),
    "g_day": dict(title="A lunar day: the terminator sweeping west", cam=orbit(10, 0, 10, -10, 2.2, 2.2), sun=lambda u: m.sph(0, 85 - 120 * u), fov=34),
    "g_night": dict(title="The night side in earthlight", cam=orbit(5, 10, 5, -5, 3.0, 2.9), sun=lambda u: m.sph(0, 175), fov=32, exposure=0.8, earthshine=0.09),
    "g_artemis": dict(title="The south polar region, where Artemis aims", cam=fly((-50, 10), (-82, 0), 2.4, 1.7, tilt=5), sun=lambda u: m.sph(-1.5, 100 + 20 * u), fov=34, markers=["Shackleton", "Odysseus (IM-1)"]),
    "g_intro": dict(title="The Moon", cam=lambda u: (m.sph(2, -8 + 10 * u) * (11.0 - 6.6 * m.ease(u)), np.zeros(3)), sun=lambda u: m.sph(1.5, -120 + 45 * u), fov=30, seconds=34.0),
    "g_full": dict(title="The full Moon", cam=orbit(2, -4, -2, 4, 4.1, 5.2), sun=lambda u: m.sph(0, -6), fov=30),
}


def frame(spec, u, small=True):
    cam, tgt = spec["cam"](u)
    sun = spec["sun"](u)
    if small:
        m.W, m.H = int(W * SCALE), int(H * SCALE)
    view = cam - (tgt if np.linalg.norm(tgt) > 0.5 else cam / np.linalg.norm(cam))
    cos_a = float(view @ sun / (np.linalg.norm(view) * np.linalg.norm(sun)))
    alpha = math.degrees(math.acos(max(-1, min(1, cos_a))))
    auto = 0.8 * min(1.0, 0.52 + 0.48 * alpha / 90)          # dimmer when the Sun is behind the camera
    img = m.render(cam, tgt, sun, fov=spec.get("fov", 30), mode=spec.get("mode", "albedo"),
                   exposure=spec.get("exposure", auto), earthshine=spec.get("earthshine", 0.006))
    w0, h0 = m.W, m.H
    m.W, m.H = W, H
    if small:
        img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
    names = spec.get("markers", [])
    if names:
        c = Canvas(img)
        pts = m.project(cam, tgt, spec.get("fov", 30), [m.sph(*P[n]) for n in names])
        for i, (n, (x, y, vis)) in enumerate(zip(names, pts)):
            t0 = 0.12 + (0.09 * i if spec.get("stagger") else 0.02 * i)
            a = m.ease((u - t0) / 0.06)
            if not vis or not (60 < x < W - 60 and 60 < y < H - 110) or a <= 0:
                continue
            c.glow(x, y, 16, AMBER, 0.45 * a)
            c.circle(x, y, 6, AMBER, a)
            c.circle(x, y, 6, (20, 20, 20), 0.6 * a, 1)
            right = x < W - 330
            c.text(x + (18 if right else -18), y - 2, n, 30, (0, 0, 0), "l" if right else "r", SANS_B, 0.55 * a)
            c.text(x + (16 if right else -16), y - 4, n, 30, WHITE, "l" if right else "r", SANS_B, a)
        img = c.img
    return img


def render_clip(name):
    spec = SHOTS[name]
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.mp4"
    n = int(spec.get("seconds", SECONDS) * FPS)
    cmd = [ff(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", str(path.with_suffix(".part.mp4"))]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        enc.stdin.write(frame(spec, i / (n - 1)).tobytes())
        if i % 150 == 0:
            print(name, i, "/", n, flush=True)
    enc.stdin.close()
    if enc.wait():
        raise SystemExit(f"encode failed {name}")
    path.with_suffix(".part.mp4").replace(path)
    print("done", name, flush=True)


def register():
    """Add the clips to assets.json as video assets numbered 9101+."""
    db_path = ASSETS / "assets.json"
    db = json.load(open(db_path, encoding="utf-8")) if db_path.exists() else {}
    db = {k: v for k, v in db.items() if not v.get("render")}          # re-number renders from scratch
    for i, name in enumerate(SHOTS):
        p = OUT / f"{name}.mp4"
        if not p.exists():
            continue
        n = 9101 + i
        db[str(n)] = {"n": n, "kind": "video", "file": str(p), "title": SHOTS[name]["title"], "description": SHOTS[name].get("note", NOTE),
                      "source": "NASA SVS CGI Moon Kit (rendered by RestoraScience)", "credit": CREDIT,
                      "page": "https://svs.gsfc.nasa.gov/4720/", "download_url": "https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/",
                      "licence_key": "NASA", "duration": SECONDS, "w": W, "h": H, "accessed": "2026-12-01", "render": name}
    json.dump(db, open(db_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    if "--preview" in sys.argv:
        name = sys.argv[sys.argv.index("--preview") + 1]
        out = sys.argv[sys.argv.index("--preview") + 2]
        strip = np.concatenate([cv2.resize(frame(SHOTS[name], u), (640, 360), interpolation=cv2.INTER_AREA) for u in (0.0, 0.5, 1.0)], 1)
        cv2.imwrite(out, strip[..., ::-1])
    else:
        todo = [a for a in sys.argv[1:]] or [k for k in SHOTS if not (OUT / f"{k}.mp4").exists()]
        for k in todo:
            render_clip(k)
        register()
