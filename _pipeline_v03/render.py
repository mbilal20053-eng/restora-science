"""Render chapter projects to 1920x1080 30fps H.264 (video only; audio is muxed at assembly).

Usage: python render.py 1 2 3 ...        render chapters (skips finished ones unless --force)
       python render.py --still CH SEC OUT.png
"""
import hashlib
import json
import subprocess
import sys
import time

import cv2
import numpy as np
from PIL import Image

import brand
import diagrams
from common import ASSETS, EDIT, FPS, H, W, ff
from gfx import GREY, SANS, SANS_B, WHITE, Canvas, ease

Image.MAX_IMAGE_PIXELS = None
cv2.setNumThreads(2)
OUT = EDIT / "chapter_projects"
ENCODER = ["-c:v", "h264_qsv", "-preset", "medium", "-global_quality", "21", "-look_ahead", "0", "-profile:v", "high", "-g", "60"]


def load_rgb(path):
    with Image.open(path) as im:
        im.draft("RGB", (3000, 3000))
        return np.asarray(im.convert("RGB"))


def trim_borders(a):
    """Remove uniform black frames that some archive files carry."""
    g = a.max(axis=2)
    rows = np.where((g > 12).mean(axis=1) > 0.004)[0]
    cols = np.where((g > 12).mean(axis=0) > 0.004)[0]
    if len(rows) < a.shape[0] * 0.5 or len(cols) < a.shape[1] * 0.5:
        return a
    return a[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]


def blur_fill(a):
    s = max(W / a.shape[1], H / a.shape[0])
    small = cv2.resize(a, (int(a.shape[1] * s / 8) + 1, int(a.shape[0] * s / 8) + 1), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 7)
    big = cv2.resize(small, (small.shape[1] * 8, small.shape[0] * 8), interpolation=cv2.INTER_CUBIC)
    y, x = (big.shape[0] - H) // 2, (big.shape[1] - W) // 2
    return (big[y:y + H, x:x + W].astype(np.float32) * 0.28).astype(np.uint8)


class Still:
    """Slow, sub-pixel pan and zoom over a still image."""

    def __init__(self, shot, n):
        a = trim_borders(load_rgb(shot["file"]))
        h, w = a.shape[:2]
        ar = w / h
        fit = shot.get("fit")
        if fit is None:
            fit = not (1.42 <= ar <= 2.15)
        self.fit, self.n = bool(fit), max(2, n)
        seed = int(hashlib.sha1(str(shot["file"]).encode()).hexdigest()[:8], 16)
        rng = np.random.default_rng(seed)
        self.zoom_in = bool(seed % 3 != 0)
        if self.fit:
            self.bg = blur_fill(a)
            s = min(W * 0.96 / w, H * 0.845 / h)      # leaves the top band free for the caption
            self.z0, self.z1 = 0.955, 1.0
            self.src = cv2.resize(a, (max(2, int(w * s * 1.02)), max(2, int(h * s * 1.02))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
            self.s = s * w / self.src.shape[1]
        else:
            cover = max(W / w, H / h)
            self.z0, self.z1 = 1.0, 1.0 + min(0.10, 0.0042 * n / FPS + 0.025)
            target = cover * 1.12
            self.src = cv2.resize(a, (int(np.ceil(w * target)), int(np.ceil(h * target))), interpolation=cv2.INTER_AREA if target < 1 else cv2.INTER_CUBIC)
            self.s = cover * w / self.src.shape[1]
        focus = shot.get("focus") or [0.5, 0.5]
        self.p0 = np.array(focus) + rng.uniform(-0.5, 0.5, 2) * np.array([0.55, 0.45]) * (0 if self.fit else 1)
        self.p1 = np.array(focus) + rng.uniform(-0.5, 0.5, 2) * np.array([0.55, 0.45]) * (0 if self.fit else 1)

    def frame(self, i):
        u = i / (self.n - 1)
        u = min(max(u, -0.2), 1.2)
        e = u * 0.7 + 0.3 * (u * u * (3 - 2 * u)) if 0 <= u <= 1 else u
        if not self.zoom_in:
            e = 1 - e
        z = self.z0 + (self.z1 - self.z0) * e
        sc = self.s * z
        sh, sw = self.src.shape[:2]
        if self.fit:
            tx, ty = (W - sw * sc) / 2, (H - sh * sc) / 2 + 40
            M = np.float32([[sc, 0, tx], [0, sc, ty]])
            out = self.bg.copy()
            cv2.warpAffine(self.src, M, (W, H), dst=out, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
            return out
        p = np.clip(self.p0 + (self.p1 - self.p0) * e, 0, 1)
        tx = -(sw * sc - W) * p[0]
        ty = -(sh * sc - H) * p[1]
        M = np.float32([[sc, 0, tx], [0, sc, ty]])
        return cv2.warpAffine(self.src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


class Clip:
    """Sequential video reader scaled to the full frame."""
    total_held = 0

    def __init__(self, shot, n):
        j = subprocess.run([ff("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", shot["file"]],
                           capture_output=True, text=True).stdout.strip().split(",")
        w, h = int(j[0]), int(j[1])
        ar = w / h
        fit = shot.get("fit")
        if fit is None:
            fit = not (1.55 <= ar <= 2.0)
        if fit:
            vf = (f"fps={FPS},split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=32,"
                  f"colorchannelmixer=rr=0.28:gg=0.28:bb=0.28[bg];[b]scale={W}:{int(H * 0.845)}:force_original_aspect_ratio=decrease:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2+40,format=rgb24")
        else:
            vf = f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=bicubic,crop={W}:{H},format=rgb24"
        self.p = subprocess.Popen([ff(), "-v", "error", "-ss", str(shot.get("ss", 0)), "-i", shot["file"], "-filter_complex", vf, "-f", "rawvideo", "-"],
                                  stdout=subprocess.PIPE)
        self.last, self.idx = None, -1

    def frame(self, i):
        while self.idx < max(i, 0):
            buf = self.p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                Clip.total_held += max(i, 0) - self.idx
                self.idx = max(i, 0)
                break
            self.last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            self.idx += 1
        if self.last is None:
            raise RuntimeError("video produced no frames")
        return self.last

    def close(self):
        self.p.kill()
        self.p.wait()


def caption_layer(shot):
    c = Canvas(np.zeros((H, W, 3), np.uint8))
    head = shot["caption"]
    if shot.get("label"):
        head = f"{shot['label'].upper()}  ·  {head}"
    c.text(44, 44, head, 24, (255, 255, 255), "l", SANS_B if shot.get("label") else SANS)
    c.text(44, 78, shot["credit"], 19, (205, 212, 225), "l", SANS)
    a = c.img[:110, :1500].astype(np.float32)
    cover = a.max(axis=2) / 255.0
    cols = np.where(cover.max(axis=0) > 0.05)[0]
    width = int(cols[-1]) + 40 if len(cols) else 10
    a, cover = a[:, :width], cover[:, :width]
    shadow = np.clip(cv2.GaussianBlur(cover.astype(np.float32), (0, 0), 6) * 3.2, 0, 0.62)
    shadow = np.maximum(shadow, cover * 0.9)
    return a * 0.92, (1 - np.maximum(shadow, 0))[..., None], cover[..., None]


class Shot:
    def __init__(self, spec, nxt_fade):
        self.s, self.kind = spec, spec["kind"]
        self.n = spec["end"] - spec["start"]
        self.src = None
        self.cap = None

    def open(self, xf):
        s = self.s
        if self.kind == "image":
            self.src = Still(s, self.n + xf)
        elif self.kind == "video":
            self.src = Clip(s, self.n + xf)
        elif self.kind == "card":
            self.src = Still({"file": s["background"], "fit": False}, self.n + xf)
        elif self.kind in ("intro", "outro"):
            self.src = None
        if self.kind in ("image", "video"):
            self.cap = caption_layer(s)

    def frame(self, i, ctx):
        t = i / FPS
        if self.kind in ("image", "video"):
            img = self.src.frame(i).copy()
            a = ease(t, 1.0, 1.0) * (1 - ease(t, self.n / FPS - 0.9, 0.8))
            if a > 0.01:
                txt, keep, cover = self.cap
                h, w = txt.shape[:2]
                roi = img[:h, :w].astype(np.float32)
                dark = roi * (1 - (1 - keep) * a)
                img[:h, :w] = (dark * (1 - cover * a * 0.92) + txt * a + 0.5).clip(0, 255).astype(np.uint8)
            return img
        if self.kind == "diagram":
            return diagrams.frame(self.s["name"], t)
        if self.kind == "card":
            return brand.card_frame(self.src.frame(i), t, self.n / FPS, self.s["chapter"], self.s["title"])
        if self.kind == "intro":
            if self.src is None:
                self.src = Clip({"file": self.s["file"], "ss": self.s.get("ss", 0)}, self.n)
            return brand.intro_overlay(self.src.frame(i), t, self.n / FPS, self.s["credit"])
        if self.kind == "outro":
            return brand.outro_frame(ctx["last"], diagrams.base(t), t, self.n / FPS)
        raise ValueError(self.kind)

    def close(self):
        if isinstance(self.src, Clip):
            self.src.close()
        self.src = None


def intro_source():
    meta = json.load(open(ASSETS / "intro.json", encoding="utf-8"))

    def make():
        return Clip({"file": meta["file"], "ss": meta.get("ss", 0)}, 900)
    return make


def frames(edl):
    """Yield every frame of a chapter, with cross-dissolves and edge fades."""
    xf, fade, total = edl["crossfade_frames"], edl["fade_frames"], edl["frames"]
    shots = edl["shots"]
    ctx = {"intro_video": intro_source(), "last": np.zeros((H, W, 3), np.uint8)}
    prev = None
    for k, spec in enumerate(shots):
        cur = Shot(spec, None)
        cur.open(xf)
        blend = min(xf, cur.n // 2)
        for i in range(cur.n):
            img = cur.frame(i, ctx)
            if prev is not None and i < blend:
                u = (i + 1) / (blend + 1)
                u = u * u * (3 - 2 * u)
                old = prev.frame(prev.n + i, ctx)
                img = cv2.addWeighted(old, 1 - u, img, u, 0)
            elif prev is not None:
                prev.close()
                prev = None
            g = spec["start"] + i
            edge = min(1.0, (g + 1) / fade, (total - g) / fade)
            if edge < 1.0:
                img = cv2.convertScaleAbs(img, alpha=edge * edge * (3 - 2 * edge), beta=0)
            yield img
        if prev is not None:
            prev.close()
        if spec["kind"] in ("image", "video", "diagram"):
            ctx["last"] = img.copy()
        prev = cur
    prev.close()


def render(n, force=False):
    path = OUT / f"chapter_{n:02d}.json"
    edl = json.load(open(path, encoding="utf-8"))
    target = OUT / f"chapter_{n:02d}.mp4"
    stamp = OUT / f"chapter_{n:02d}.done"
    key = hashlib.sha1(path.read_bytes()).hexdigest()
    if not force and target.exists() and stamp.exists() and stamp.read_text() == key:
        print(f"ch{n:02d} already rendered", flush=True)
        return
    tmp = OUT / f"chapter_{n:02d}.partial.mp4"
    cmd = [ff(), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=nv12", *ENCODER,
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", "-r", str(FPS), str(tmp)]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0, count = time.time(), 0
    for img in frames(edl):
        enc.stdin.write(img.tobytes() if not img.flags["C_CONTIGUOUS"] else memoryview(img))
        count += 1
        if count % 1800 == 0:
            print(f"ch{n:02d} {count}/{edl['frames']} {count / (time.time() - t0):.1f} fps", flush=True)
    enc.stdin.close()
    if enc.wait() != 0:
        raise RuntimeError(f"encoder failed for chapter {n}")
    assert count == edl["frames"], (count, edl["frames"])
    tmp.replace(target)
    stamp.write_text(key)
    print(f"DONE ch{n:02d} held_frames={Clip.total_held} {count} frames in {(time.time() - t0) / 60:.1f} min", flush=True)


def still(n, sec, out):
    edl = json.load(open(OUT / f"chapter_{n:02d}.json", encoding="utf-8"))
    g = int(sec * FPS)
    spec = next(s for s in edl["shots"] if s["start"] <= g < s["end"])
    sh = Shot(spec, None)
    sh.open(edl["crossfade_frames"])
    ctx = {"intro_video": intro_source(), "last": np.zeros((H, W, 3), np.uint8)}
    if spec["kind"] == "video":
        for i in range(g - spec["start"]):
            sh.src.frame(i)
    Image.fromarray(sh.frame(g - spec["start"], ctx)).save(out)
    sh.close()


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--still"]:
        still(int(args[1]), float(args[2]), args[3])
    else:
        force = "--force" in args
        for n in [int(a) for a in args if a.isdigit()]:
            render(n, force)
