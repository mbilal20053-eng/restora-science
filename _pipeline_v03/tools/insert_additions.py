"""One-off: insert the extra scenes from additions.json into the chapter scripts (run once)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import SCRIPT  # noqa: E402

add = json.load(open(Path(__file__).with_name("additions.json"), encoding="utf-8"))
total = 0
for ch, items in add.items():
    p = SCRIPT / f"chapter_{int(ch):02d}.md"
    lines = p.read_text(encoding="utf-8").strip().split("\n")
    head, body = lines[0], "\n".join(lines[1:]).strip()
    scenes = [s.strip() for s in body.split("\n\n") if s.strip()]
    assert all(s.startswith("@vis") for s in scenes), ch
    if any(items[0][2][:40] in s for s in scenes):
        print(ch, "already inserted")
    else:
        for after, vis, text in sorted(items, key=lambda x: -x[0]):
            scenes.insert(after, f"@vis {vis}\n{text}")
        p.write_text(head + "\n\n" + "\n\n".join(scenes) + "\n", encoding="utf-8")
    w = sum(len(s.split("\n", 1)[1].split()) for s in scenes)
    total += w
    print(ch, len(scenes), "scenes", w, "words")
print("total", total)
