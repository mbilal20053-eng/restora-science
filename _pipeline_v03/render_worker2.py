"""Second chapter builder: works from the last chapter backwards, so it never meets the first builder's chapter."""
import subprocess, sys, time
from common import EDIT, N, PIPE, VOICE
PY = sys.executable
OUT = EDIT / "chapter_projects"
while True:
    pending = [n for n in range(N, 0, -1) if not (OUT / f"chapter_{n:02d}.mp4").exists() and not (OUT / f"chapter_{n:02d}.partial.mp4").exists()]
    if not pending:
        break
    ready = [n for n in pending if (VOICE / f"chapter_{n:02d}/timing.json").exists() and (OUT / f"chapter_{n:02d}.json").exists()]
    if not ready:
        time.sleep(30); continue
    n = ready[0]
    r = subprocess.run([PY, "-u", "render.py", str(n)], cwd=PIPE)
    if r.returncode:
        print(f"chapter {n} failed with {r.returncode}", flush=True); time.sleep(60)
print("worker 2 finished")
