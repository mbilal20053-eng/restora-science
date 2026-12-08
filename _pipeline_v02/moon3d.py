"""Original 3D renders of the Moon built from NASA data (CGI Moon Kit, NASA SVS 4720).

Colour: LROC WAC colour mosaic (2025 map). Relief: LOLA elevation (16 pixels per degree), used for
surface normals only (no displacement). Reflectance: Lommel-Seeliger mixed with a little Lambert,
which gives the flat-looking full Moon and soft relief near the terminator. No cast shadows.
Every globe shot is labelled on screen as a visualisation of NASA data.
"""
import math
from functools import lru_cache

import cv2
import numpy as np

from common import ASSETS, H, W

DATA = ASSETS / "Data"
CACHE = DATA / "cache"
R_KM = 1737.4
RELIEF = 1.6          # slope exaggeration used for shading only (stated in the on-screen note)


@lru_cache(maxsize=1)
def maps():
    """Linear-light albedo at two resolutions plus east/north slope maps; cached as .npy."""
    CACHE.mkdir(exist_ok=True)
    f8, f4, fs = CACHE / "albedo_8k.npy", CACHE / "albedo_4k.npy", CACHE / "slopes_4k.npy"
    if not (f8.exists() and f4.exists() and fs.exists()):
        col = cv2.imread(str(DATA / "lroc_color_16bit_srgb_8k.tif"), cv2.IMREAD_UNCHANGED)   # BGR uint16
        lin = np.empty(col.shape, np.uint16)
        for r0 in range(0, col.shape[0], 256):                      # in strips, to keep memory low
            x = col[r0:r0 + 256, :, ::-1].astype(np.float32) / 65535.0
            x = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
            lin[r0:r0 + 256] = np.clip(x * 65535 + 0.5, 0, 65535).astype(np.uint16)
        del col
        np.save(f8, lin)
        np.save(f4, cv2.resize(lin, (4096, 2048), interpolation=cv2.INTER_AREA))
        del lin
        dem = cv2.imread(str(DATA / "ldem_16.tif"), cv2.IMREAD_UNCHANGED).astype(np.float32)   # km above 1737.4
        dem = cv2.resize(dem, (4096, 2048), interpolation=cv2.INTER_AREA)
        rows = dem.shape[0]
        lat = np.deg2rad(90 - (np.arange(rows) + 0.5) * 180 / rows)[:, None]
        dlon = 2 * math.pi / dem.shape[1]
        dlat = math.pi / rows
        gx = (np.roll(dem, -1, 1) - np.roll(dem, 1, 1)) / (2 * dlon * R_KM * np.maximum(np.cos(lat), 0.02))
        gy = (np.vstack([dem[:1], dem[:-1]]) - np.vstack([dem[1:], dem[-1:]])) / (2 * dlat * R_KM)
        np.save(fs, np.stack([gx, gy], -1).astype(np.float16))
    return np.load(f8), np.load(f4), np.load(fs).astype(np.float32)


@lru_cache(maxsize=1)
def elevation():
    dem = cv2.imread(str(DATA / "ldem_16.tif"), cv2.IMREAD_UNCHANGED).astype(np.float32)
    return cv2.resize(dem, (4096, 2048), interpolation=cv2.INTER_AREA)


def sph(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)], np.float64)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def slerp_ll(a, b, s):
    """Great-circle interpolation between (lat, lon) pairs."""
    va, vb = sph(*a), sph(*b)
    om = math.acos(max(-1, min(1, float(va @ vb))))
    v = va if om < 1e-6 else (math.sin((1 - s) * om) * va + math.sin(s * om) * vb) / math.sin(om)
    return math.degrees(math.asin(v[2])), math.degrees(math.atan2(v[1], v[0]))


ELEV_STOPS = [(-9.0, (40, 30, 110)), (-5.0, (40, 90, 190)), (-2.0, (60, 170, 190)), (0.0, (120, 200, 120)),
              (2.5, (230, 210, 110)), (5.0, (220, 120, 70)), (8.0, (250, 240, 235))]


def elev_colour(h):
    xs = np.array([s for s, _ in ELEV_STOPS], np.float32)
    out = np.stack([np.interp(h, xs, np.array([c[i] for _, c in ELEV_STOPS], np.float32)) for i in range(3)], -1) / 255.0
    return np.where(out <= 0.04045, out / 12.92, ((out + 0.055) / 1.055) ** 2.4)


_SRGB = None


def srgb_lut():
    global _SRGB
    if _SRGB is None:
        x = np.linspace(0, 1, 4096, dtype=np.float64)
        y = np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 0.0031308), 1 / 2.4) - 0.055)
        _SRGB = np.clip(y * 255 + 0.5, 0, 255).astype(np.uint8)
    return _SRGB


def basis(cam, target, up):
    cam = np.asarray(cam, np.float64)
    fwd = np.asarray(target, np.float64) - cam
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, np.asarray(up, np.float64))
    if np.linalg.norm(right) < 1e-6:
        right = np.cross(fwd, np.array([0, 1.0, 0]))
    right /= np.linalg.norm(right)
    return cam, fwd, right, np.cross(right, fwd)


def render(cam, target, sun, fov=30.0, up=(0, 0, 1), exposure=0.8, earthshine=0.006, mode="albedo", background=None):
    """Return an sRGB uint8 frame (H, W, 3). cam/target/sun are Moon-fixed vectors; radius 1 = lunar radius."""
    cam, fwd, right, upv = basis(cam, target, up)
    th = math.tan(math.radians(fov) / 2)
    out = np.zeros((H, W, 3), np.uint8) if background is None else background.copy()
    # bounding box of the disc on screen (or the whole frame when close)
    dist = float(np.linalg.norm(cam))
    x0, y0, x1, y1 = 0, 0, W, H
    if dist > 1.05:
        ang = math.asin(1 / dist)
        cdir = -cam / dist
        cx_ang = math.atan2(float(cdir @ right), float(cdir @ fwd))
        cy_ang = math.atan2(float(cdir @ upv), float(cdir @ fwd))
        if abs(cx_ang) + ang < math.pi / 2 and abs(cy_ang) + ang < math.pi / 2:
            sx = lambda a_: W / 2 + math.tan(a_) / th * (H / 2)
            sy = lambda a_: H / 2 - math.tan(a_) / th * (H / 2)
            x0, x1 = max(0, int(sx(cx_ang - ang)) - 3), min(W, int(sx(cx_ang + ang)) + 4)
            y0, y1 = max(0, int(sy(cy_ang + ang)) - 3), min(H, int(sy(cy_ang - ang)) + 4)
    if x1 <= x0 or y1 <= y0:
        return out
    xs = ((np.arange(x0, x1, dtype=np.float32) + 0.5 - W / 2) / (H / 2) * th)[None, :]
    ys = ((H / 2 - np.arange(y0, y1, dtype=np.float32) - 0.5) / (H / 2) * th)[:, None]
    f, r, u = fwd.astype(np.float32), right.astype(np.float32), upv.astype(np.float32)
    dx = f[0] + xs * r[0] + ys * u[0]
    dy = f[1] + xs * r[1] + ys * u[1]
    dz = f[2] + xs * r[2] + ys * u[2]
    inv = 1.0 / np.sqrt(dx * dx + dy * dy + dz * dz)
    dx, dy, dz = dx * inv, dy * inv, dz * inv
    c = cam.astype(np.float32)
    b = dx * c[0] + dy * c[1] + dz * c[2]
    cc = float(c @ c)
    disc = b * b - (cc - 1.0)
    s = -b - np.sqrt(np.maximum(disc, 0))
    hit = (disc > 0) & (s > 0)
    rho = np.sqrt(np.maximum(cc - b * b, 0))
    pxs = (2 * th / H) * np.maximum(-b, 1e-3)
    alpha = np.clip((1.0 - rho) / pxs + 0.5, 0, 1) * hit
    s = np.maximum(s, 0)
    px_, py_, pz_ = c[0] + s * dx, c[1] + s * dy, c[2] + s * dz
    n = 1.0 / np.maximum(np.sqrt(px_ * px_ + py_ * py_ + pz_ * pz_), 1e-6)
    px_, py_, pz_ = px_ * n, py_ * n, pz_ * n
    lat = np.arcsin(np.clip(pz_, -1, 1))
    lon = cv2.phase(px_, py_)                      # 0..2pi
    lon = np.where(lon > math.pi, lon - 2 * math.pi, lon)
    alb8, alb4, slopes = maps()
    per_px = float(np.median(pxs[hit])) if hit.any() else 1.0
    tex = alb8 if per_px < 2 * math.pi / 8192 * 2.2 else alb4
    u_ = (lon + math.pi) / (2 * math.pi)
    v_ = (math.pi / 2 - lat) / math.pi
    if mode == "elevation":
        hmap = elevation()
        h = cv2.remap(hmap, u_ * hmap.shape[1] - 0.5, v_ * hmap.shape[0] - 0.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        albedo = elev_colour(h).astype(np.float32) * 0.5
    else:
        albedo = cv2.remap(tex, u_ * tex.shape[1] - 0.5, v_ * tex.shape[0] - 0.5, cv2.INTER_LINEAR,
                           borderMode=cv2.BORDER_WRAP).astype(np.float32) * (1 / 65535.0)
    g = cv2.remap(slopes, u_ * slopes.shape[1] - 0.5, v_ * slopes.shape[0] - 0.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    ge, gn = g[..., 0] * RELIEF, g[..., 1] * RELIEF
    sl, cl, sp, cp = np.sin(lon), np.cos(lon), np.sin(lat), np.cos(lat)
    nx = px_ + ge * sl + gn * sp * cl
    ny = py_ - ge * cl + gn * sp * sl
    nz = pz_ - gn * cp
    n = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx * n, ny * n, nz * n
    L = np.asarray(sun, np.float64)
    L = (L / np.linalg.norm(L)).astype(np.float32)
    mu0 = np.maximum(nx * L[0] + ny * L[1] + nz * L[2], 0)
    mu = np.maximum(-(nx * dx + ny * dy + nz * dz), 1e-3)
    term = np.clip((px_ * L[0] + py_ * L[1] + pz_ * L[2]) * 12 + 0.5, 0, 1)
    shade = ((1.4 * mu0 / (mu0 + mu) + 0.5 * mu0) * term * 2.1 + earthshine * (1 - term)) * exposure
    lin = albedo * shade[..., None]
    rgb = srgb_lut()[np.clip(lin * 4095, 0, 4095).astype(np.int32)]
    a = alpha[..., None].astype(np.float32)
    box = out[y0:y1, x0:x1].astype(np.float32)
    out[y0:y1, x0:x1] = (box * (1 - a) + rgb * a + 0.5).astype(np.uint8)
    return out


def project(cam, target, fov, pts, up=(0, 0, 1)):
    """Screen positions of surface points (unit vectors) and whether each faces the camera."""
    cam, fwd, right, upv = basis(cam, target, up)
    th = math.tan(math.radians(fov) / 2)
    out = []
    for p in pts:
        v = p - cam
        z = v @ fwd
        x, y = (v @ right) / z / th * (H / 2) + W / 2, H / 2 - (v @ upv) / z / th * (H / 2)
        out.append((x, y, bool(p @ (cam - p) > 0.02 * np.linalg.norm(cam - p))))
    return out
