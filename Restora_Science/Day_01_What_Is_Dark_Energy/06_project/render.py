"""Frame the observations to 9:16, grade them, and render the Short with slow zooms and cross-dissolves.

python render.py --frames     only write the processed 9:16 frames and the shot plan
python render.py              full render to 08_final/
"""
import json
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

from config import AUDIO, CAPS, DURATION, FINAL, FONT_DIR, FPS, H, OUTPUT, PROCESSED, PROJECT, RAW, W, XFADE, ff

Image.MAX_IMAGE_PIXELS = None
ZOOM = 1.07
FOCUS_Y = 0.40          # subject sits in the upper middle, above the captions
CW, CH = round(W * ZOOM), round(H * ZOOM)

# Order follows the narration. rot: quarter turns clockwise. (cx, cy): subject centre in the rotated source (0-1).
# win: height of the 9:16 window as a fraction of the rotated source height (>1 leaves dark sky around it).
SHOTS = [
    {"file": "spiral_amongst_thousands", "rot": 0, "cx": 0.445, "cy": 0.775, "win": 0.92, "beat": "Hook: something we cannot see"},
    {"file": "abell_s1063", "rot": 0, "cx": 0.50, "cy": 0.50, "win": 0.82, "beat": "Gravity expected to slow expansion"},
    {"file": "knots_and_bursts", "rot": 1, "cx": 0.50, "cy": 0.49, "win": 1.00, "beat": "The expansion of space; 1998"},
    {"file": "sn1994d", "rot": 0, "cx": 0.37, "cy": 0.7, "win": 1.00, "beat": "Two teams watch exploding stars"},
    {"file": "kepler_remnant", "rot": 0, "cx": 0.50, "cy": 0.485, "win": 1.28, "beat": "Their light was fainter than expected"},
    {"file": "edge_on_supernova_host", "rot": 0, "cx": 0.52, "cy": 0.45, "win": 1.10, "beat": "They sat farther away"},
    {"file": "distant_spiral_virgo", "rot": 3, "cx": 0.50, "cy": 0.54, "win": 1.08, "beat": "Not slowing; speeding up"},
    {"file": "flaky_disc_galaxy", "rot": 1, "cx": 0.50, "cy": 0.52, "win": 1.14, "beat": "We call it dark energy"},
    {"file": "cluster_portrait", "rot": 0, "cx": 0.62, "cy": 0.43, "win": 1.00, "beat": "68 percent: many galaxies across dark space"},
    {"file": "ngc1300", "rot": 1, "cx": 0.50, "cy": 0.52, "win": 1.14, "beat": "No one knows what it truly is"},
    {"file": "ngc1052_df2", "rot": 0, "cx": 0.50, "cy": 0.47, "win": 1.00, "beat": "Woven into empty space"},
    {"file": "antennae", "rot": 0, "cx": 0.50, "cy": 0.45, "win": 1.18, "beat": "Something that slowly changes"},
    {"file": "einstein_ring", "rot": 0, "cx": 0.50, "cy": 0.47, "win": 1.00, "beat": "Is our theory of gravity incomplete"},
    {"file": "isolated_galaxy", "rot": 0, "cx": 0.50, "cy": 0.45, "win": 1.00, "beat": "Closing: still, in the dark"},
    {"file": "webb_first_deep_field", "rot": 0, "cx": 0.47, "cy": 0.47, "win": 0.92, "beat": "Closing: deep-field horizon"},
]


def plan_boundaries():
    """Choose shot changes 3-4 s apart, as close as possible to the starts of sentences and caption phrases."""
    timing = json.load(open(AUDIO / "timing.json", encoding="utf-8"))
    cues = json.load(open(CAPS / "alignment.json", encoding="utf-8"))["cues"]
    anchors = [(t["start"] - 0.20, 0.0) for t in timing[1:]] + [(c["start"], 0.25) for c in cues[1:]]
    total, n = round(DURATION * FPS), len(SHOTS)
    cost = {f: min(abs(f / FPS - a) + w for a, w in anchors) for f in range(total + 1)}
    cost[total] = 0.0
    best = {0: (0.0, [0])}
    for k in range(1, n + 1):
        new = {}
        for f, (c, path) in best.items():
            for step in range(3 * FPS + 1, 4 * FPS):          # strictly inside 3-4 s
                g = f + step
                if g > total or (k == n) != (g == total):
                    continue
                v = c + cost[g]
                if g not in new or v < new[g][0]:
                    new[g] = (v, path + [g])
        best = new
    return best[total][1]


def load(shot):
    im = Image.open(RAW / f"{shot['file']}.jpg").convert("RGB")
    if shot["rot"]:
        im = im.transpose({1: Image.Transpose.ROTATE_270, 2: Image.Transpose.ROTATE_180, 3: Image.Transpose.ROTATE_90}[shot["rot"]])
    return np.asarray(im)


def frame_canvas(shot):
    """Crop (or float on dark sky) so the subject centre lands at FOCUS_Y, then grade. Returns canvas and source scale."""
    src = load(shot)
    sh, sw = src.shape[:2]
    wh = shot["win"] * sh
    ww = wh * W / H
    left, top = shot["cx"] * sw - ww / 2, shot["cy"] * sh - FOCUS_Y * wh
    scale = CH / wh
    # sky level sampled from the source border, so any area outside the photograph matches it
    edge = np.concatenate([src[:12].reshape(-1, 3), src[-12:].reshape(-1, 3), src[:, :12].reshape(-1, 3), src[:, -12:].reshape(-1, 3)])
    x0, y0, x1, y1 = max(0, int(left)), max(0, int(top)), min(sw, int(np.ceil(left + ww))), min(sh, int(np.ceil(top + wh)))
    part = src[y0:y1, x0:x1]
    pw, ph = round((x1 - x0) * scale), round((y1 - y0) * scale)
    part = cv2.resize(part, (pw, ph), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LANCZOS4).astype(np.float32) / 255
    # feather only the photograph edges that fall inside the frame
    alpha = np.ones((ph, pw), np.float32)
    feather = int(0.11 * CH)

    def ramp(n):
        r = np.linspace(0, 1, min(feather, n // 3))
        return r * r * (3 - 2 * r)

    if top < 0:
        r = ramp(ph); alpha[:len(r)] *= r[:, None]
    if top + wh > sh:
        r = ramp(ph); alpha[-len(r):] *= r[::-1][:, None]
    if left < 0:
        r = ramp(pw); alpha[:, :len(r)] *= r[None, :]
    if left + ww > sw:
        r = ramp(pw); alpha[:, -len(r):] *= r[None, ::-1]
    part = grade(part, np.percentile(edge, 30, axis=0) / 255)
    sky = np.array([6, 5, 4], np.float32)[::-1] / 255          # very deep blue-black (RGB)
    canvas = np.empty((CH, CW, 3), np.float32)
    canvas[:] = sky
    ox, oy = round((x0 - left) * scale), round((y0 - top) * scale)
    if ox < 0:                                                  # sub-pixel crop rounding
        part, alpha, ox = part[:, -ox:], alpha[:, -ox:], 0
    if oy < 0:
        part, alpha, oy = part[-oy:], alpha[-oy:], 0
    pw2, ph2 = min(part.shape[1], CW - ox), min(part.shape[0], CH - oy)
    a = alpha[:ph2, :pw2, None]
    canvas[oy:oy + ph2, ox:ox + pw2] = part[:ph2, :pw2] * a + sky * (1 - a)
    return canvas[:, :, ::-1].copy(), scale                     # BGR


def grade(x, floor):
    """Unified dark-cosmos grade: neutral deep blacks, soft highlight shoulder, slight cool shadow."""
    floor = np.clip(floor, 0, 0.11).astype(np.float32)
    x = np.clip((x - floor * 0.85) / (1 - floor * 0.85), 0, 1)
    x = np.where(x > 0.76, 0.76 + 0.22 * (1 - np.exp(-(x - 0.76) / 0.22)), x)
    lum = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    x = x ** 1.04 + (1 - lum[..., None]) ** 4 * np.array([0.004, 0.007, 0.014], np.float32)
    return np.clip(x, 0, 1).astype(np.float32)


def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.74)) ** 2 + ((yy - H * 0.43) / (H * 0.62)) ** 2)
    v = 1 - 0.42 * np.clip((d - 0.45) / 0.65, 0, 1) ** 1.5
    band = 1 - 0.34 * np.exp(-(((yy - 0.67 * H) / (0.085 * H)) ** 2))      # quiet shade behind the captions
    return (v * band)[:, :, None]


def zoomed(canvas, p):
    """Sub-pixel zoom from 1.00 to ZOOM about the focal point; p runs 0..1."""
    z = 1 + (ZOOM - 1) * p
    s = z / ZOOM
    fx, fy = 0.5, FOCUS_Y
    m = np.float32([[s, 0, W * fx - s * CW * fx], [0, s, H * fy - s * CH * fy]])
    return cv2.warpAffine(canvas, m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def main(frames_only=False):
    PROCESSED.mkdir(parents=True, exist_ok=True)
    for old in PROCESSED.glob("*.png"):             # regenerated below
        old.unlink()
    bounds = plan_boundaries()
    vig = vignette()
    canvases, plan = [], []
    for i, shot in enumerate(SHOTS):
        canvas, scale = frame_canvas(shot)
        canvases.append(canvas)
        still = np.clip(zoomed(canvas, 0.0) * vig * 255, 0, 255).astype(np.uint8)
        cv2.imwrite(str(PROCESSED / f"{i + 1:02d}_{shot['file']}.png"), still)
        plan.append({"shot": i + 1, "file": shot["file"], "beat": shot["beat"], "start_s": round(bounds[i] / FPS, 3), "end_s": round(bounds[i + 1] / FPS, 3),
                     "seconds": round((bounds[i + 1] - bounds[i]) / FPS, 3), "rotated_degrees": 90 * shot["rot"],
                     "source_to_screen_scale_max": round(float(scale), 3)})
        print(f"{i + 1:2d} {plan[-1]['start_s']:6.2f}-{plan[-1]['end_s']:6.2f} ({plan[-1]['seconds']:.2f}s) x{scale:.2f} {shot['file']}", flush=True)
    json.dump({"fps": FPS, "crossfade_s": XFADE, "zoom": [1.0, ZOOM], "shots": plan}, open(PROJECT / "shot_plan.json", "w", encoding="utf-8"), indent=1)
    if frames_only:
        return

    FINAL.mkdir(exist_ok=True)
    total, half = round(DURATION * FPS), round(XFADE * FPS / 2)
    cmd = [ff(), "-hide_banner", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(AUDIO / "final_mix.wav"),
           "-vf", f"scale=out_color_matrix=bt709:out_range=tv,format=yuv444p,ass=subtitles.ass:fontsdir=../06_project/{FONT_DIR.name},format=yuv420p",
           "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), "-fps_mode", "cfr",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-t", f"{DURATION}", "-movflags", "+faststart", str(OUTPUT)]
    with open(PROJECT / "render_log.txt", "w", encoding="utf-8") as log:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, cwd=CAPS, stderr=log)
        rng = np.random.default_rng(3)
        dither = (rng.random((H, W, 1), np.float32) - 0.5) / 255      # fixed pattern: prevents banding in dark skies
        for f in range(total):
            acc = np.zeros((H, W, 3), np.float32)
            for i in range(len(SHOTS)):
                a = bounds[i] - (half if i else 0)
                b = bounds[i + 1] + (half if i < len(SHOTS) - 1 else 0)
                if not a <= f < b:
                    continue
                weight = 1.0
                if i and f < bounds[i] + half:
                    weight = (f - a + 0.5) / (2 * half)
                if i < len(SHOTS) - 1 and f >= bounds[i + 1] - half:
                    weight = (b - f - 0.5) / (2 * half)
                acc += zoomed(canvases[i], (f - a) / (b - a - 1)) * weight
            t = f / FPS
            fade = min(1.0, t / 0.5) * min(1.0, max(0.0, (total - 1 - f) / FPS) / 1.0)
            out = np.clip((acc * vig + dither) * fade, 0, 1)
            proc.stdin.write((out * 255 + 0.5).astype(np.uint8).tobytes())
            if f % 300 == 0:
                print(f"frame {f}/{total}", flush=True)
        proc.stdin.close()
        if proc.wait():
            raise SystemExit("ffmpeg failed; see render_log.txt")
    print("wrote", OUTPUT)


if __name__ == "__main__":
    main("--frames" in sys.argv)
