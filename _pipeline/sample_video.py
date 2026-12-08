"""Contact sheet of frames sampled from a rendered video.  Usage: sample_video.py IN.mp4 OUT.jpg t1,t2,..."""
import sys

import cv2
from PIL import Image, ImageDraw

cap = cv2.VideoCapture(sys.argv[1])
cells = []
for t in [float(x) for x in sys.argv[3].split(",")]:
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * 30)))
    ok, fr = cap.read()
    if not ok:
        print("unreadable", t)
        continue
    im = Image.fromarray(cv2.cvtColor(cv2.resize(fr, (480, 270), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im)
    d.rectangle([420, 254, 480, 270], fill=(0, 0, 0))
    d.text((424, 256), f"{int(t // 60)}:{t % 60:04.1f}", fill=(255, 235, 0))
    cells.append(im)
cols = 4
sheet = Image.new("RGB", (cols * 484, ((len(cells) + cols - 1) // cols) * 274), (255, 255, 255))
for i, c in enumerate(cells):
    sheet.paste(c, ((i % cols) * 484, (i // cols) * 274))
sheet.save(sys.argv[2], quality=88)
print(len(cells), "frames")
