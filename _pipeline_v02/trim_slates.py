"""Find the usable range of clips that open or close on a logo slate; store it as ss/se overrides."""
import json
import subprocess

import numpy as np

from common import ASSETS, PIPE, ff

SLATE = {1157: (1, 1), 1168: (1, 1), 1166: (1, 1), 1176: (1, 1), 1185: (0, 1), 1159: (1, 1), 1191: (1, 1), 1183: (1, 1), 1214: (1, 1), 1212: (1, 1), 1278: (1, 1), 1163: (1, 1), 1292: (1, 1), 1445: (1, 1), 1441: (1, 1), 1431: (1, 1)}
MANUAL = {1185: (29.0, None), 1202: (5.5, 18.5),1261: (0.0, 11.0), 1242: (1.2, None), 1448: (0.0, 9.5)}


def frames(path):
    r = subprocess.run([ff(), "-v", "error", "-i", path, "-vf", "fps=5,scale=96:54,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, 54, 96).astype(np.float32)


def main(extra=()):
    assets = json.load(open(ASSETS / "assets.json", encoding="utf-8"))
    ov = json.load(open(PIPE / "overrides.json", encoding="utf-8"))
    flags = dict(SLATE)
    flags.update({k: (1, 1) for k in extra})
    for n, (head, tail) in flags.items():
        r = assets.get(str(n))
        if not r:
            continue
        f = frames(r["file"])
        dur = len(f) / 5
        ss, se = 0.0, dur
        if head:
            d = np.abs(f - f[0]).mean(axis=(1, 2))
            idx = np.where(d > 6)[0]
            ss = idx[0] / 5 + 1.4 if len(idx) else 0.0
        if tail:
            d = np.abs(f - f[-1]).mean(axis=(1, 2))
            idx = np.where(d > 6)[0]
            se = idx[-1] / 5 - 1.4 if len(idx) else dur
        if se - ss < 4:
            print(n, "too little content", round(ss, 1), round(se, 1))
            ov.setdefault(str(n), {})["drop"] = True
            continue
        ov.setdefault(str(n), {}).update(ss=round(float(ss), 2), se=round(float(se), 2))
        print(n, f"use {ss:.1f}-{se:.1f}s of {dur:.1f}s")
    for n, (ss, se) in MANUAL.items():
        o = ov.setdefault(str(n), {})
        o["ss"] = ss
        if se:
            o["se"] = se
    json.dump(ov, open(PIPE / "overrides.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    import sys
    main([int(a) for a in sys.argv[1:]])
