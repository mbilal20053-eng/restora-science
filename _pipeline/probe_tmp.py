import hashlib
from common import EDIT
d=EDIT/"chapter_projects"
for n in range(1,13):
    j=d/f"chapter_{n:02d}.json"; s=d/f"chapter_{n:02d}.done"
    print(n,"not rendered" if not s.exists() else ("current" if s.read_text()==hashlib.sha1(j.read_bytes()).hexdigest() else "to re-render"), end="; ")
