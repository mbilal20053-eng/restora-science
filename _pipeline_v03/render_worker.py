"""Build chapters one at a time, as soon as narration and pictures are ready (low priority, one process, to protect RAM)."""
import subprocess, sys, time
from common import EDIT, N, PIPE, VOICE
PY = sys.executable
LOW = 0x00000020   # NORMAL_PRIORITY_CLASS
while True:
    pending = [n for n in range(1, N + 1) if not (EDIT / "chapter_projects" / f"chapter_{n:02d}.mp4").exists()]
    if not pending:
        break
    ready = [n for n in pending if (VOICE / f"chapter_{n:02d}/timing.json").exists()]
    if not ready:
        time.sleep(30); continue
    subprocess.run([PY, "-u", "edl.py"], cwd=PIPE, creationflags=LOW)
    n = ready[0]
    r = subprocess.run([PY, "-u", "render.py", str(n)], cwd=PIPE, creationflags=LOW)
    if r.returncode:
        print(f"chapter {n} failed with {r.returncode}; retrying in 60 s", flush=True); time.sleep(60)
print("all chapters built")
