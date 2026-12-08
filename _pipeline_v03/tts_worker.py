"""Narrate chapters as their scripts appear. python tts_worker.py <worker> <workers>   (worker takes chapters n where n % workers == worker)"""
import sys, time
from common import N, SCRIPT, VOICE
import tts
w, k = int(sys.argv[1]), int(sys.argv[2])
mine = [n for n in range(1, N + 1) if n % k == w]
done = set()
while len(done) < len(mine):
    for n in mine:
        if n in done:
            continue
        p = SCRIPT / f"chapter_{n:02d}.md"
        if p.exists() and time.time() - p.stat().st_mtime > 20 and not (VOICE / f"chapter_{n:02d}/timing.json").exists():
            tts.build(n)
            done.add(n)
        elif (VOICE / f"chapter_{n:02d}/timing.json").exists():
            done.add(n)
    time.sleep(15)
print("worker finished", w)
