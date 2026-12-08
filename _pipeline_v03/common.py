"""Shared paths, script parsing and video settings for the RestoraScience pipeline."""
import re
from pathlib import Path

PIPE = Path(__file__).resolve().parent
ROOT = PIPE.parent
VIDEO = ROOT / "Video_03_History_of_the_Universe"
MODELS = ROOT / "_pipeline" / "models"          # shared Kokoro model files
BASENAME = "RestoraScience_History_of_the_Universe"
SCRIPT = VIDEO / "Script"
ASSETS = VIDEO / "Assets"
VOICE = VIDEO / "Voiceover"
EDIT = VIDEO / "Editing"
FINAL = VIDEO / "Final"
RESEARCH = VIDEO / "Research"

N = 24                      # chapters
FPS = 30
W, H = 1920, 1080
SR = 48000
TITLE = "The Entire History of the Universe While You Sleep"


def ff(name="ffmpeg"):
    import shutil
    p = shutil.which(name)
    if p:
        return p
    base = Path.home() / "AppData/Local/Microsoft/WinGet"
    hits = sorted(base.rglob(name + ".exe"))
    if not hits:
        raise SystemExit(f"{name} not found")
    return str(hits[-1])


def parse_chapter(n: int):
    """Return (title, scenes). scene = {vis: [query,...], text: str, sentences: [str]}"""
    lines = (SCRIPT / f"chapter_{n:02d}.md").read_text(encoding="utf-8").splitlines()
    title, scenes, vis = "", [], None
    for ln in lines:
        s = ln.strip()
        if s.startswith("# "):
            title = s.split(":", 1)[1].strip()
        elif s.startswith("@vis"):
            vis = [q.strip() for q in s[4:].split("|") if q.strip()]
        elif s:
            scenes.append({"vis": vis or [], "text": s, "sentences": split_sentences(s)})
            vis = None
    return title, scenes


def split_sentences(p: str):
    return [x.strip() for x in re.split(r"(?<=[.?!])\s+(?=[A-Z\"“])", p) if x.strip()]
