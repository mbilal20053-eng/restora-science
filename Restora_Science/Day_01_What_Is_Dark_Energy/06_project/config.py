"""Shared paths, constants and the narration script for the Day 01 Short."""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESEARCH, SCRIPT, ASSETS = ROOT / "01_research", ROOT / "02_script", ROOT / "03_assets"
AUDIO, CAPS, PROJECT = ROOT / "04_audio", ROOT / "05_captions", ROOT / "06_project"
THUMB, FINAL = ROOT / "07_thumbnail", ROOT / "08_final"
RAW, PROCESSED = ASSETS / "raw", ASSETS / "processed"
MODELS = ROOT.parents[1] / "_pipeline/models"          # Kokoro model files (Apache 2.0)
FONT_DIR = PROJECT / "fonts"
OUTPUT = FINAL / "Restora_Science_Day01_What_Is_Dark_Energy.mp4"

W, H, FPS, SR = 1080, 1920, 30, 48000
DURATION = 55.0
XFADE = 0.40                                            # seconds
TITLE = "What is dark energy?"

# One entry per sentence: (beat, caption chunks separated by "|"). Chunks are 3-5 words.
LINES = [
    ("Hook", "Most of the universe|is something we cannot see."),
    ("Core", "Astronomers expected gravity|to slow the|expansion of space."),
    ("Core", "But in 1998,|two teams watched|distant exploding stars."),
    ("Core", "Their light was|fainter than expected."),
    ("Core", "They sat farther away."),
    ("Core", "The expansion was not slowing."),
    ("Core", "It was speeding up."),
    ("Core", "We call it dark energy."),
    ("Core", "It makes up roughly|68 percent of|the universe's energy."),
    ("Mystery", "Yet no one knows|what it truly is."),
    ("Mystery", "Perhaps it is energy|woven into empty space."),
    ("Mystery", "Or something that slowly changes."),
    ("Mystery", "Or a sign our theory|of gravity is incomplete."),
    ("Closing", "And still, in the dark,|distant galaxies drift apart."),
]
TEXT = [t.replace("|", " ") for _, t in LINES]
# What the voice is asked to say where digits appear
SPOKEN = {"1998": "nineteen ninety-eight", "68": "sixty-eight"}


def ff(name="ffmpeg"):
    p = shutil.which(name)
    if p:
        return p
    hits = sorted((Path.home() / "AppData/Local/Microsoft/WinGet").rglob(name + ".exe"))
    if not hits:
        raise SystemExit(f"{name} not found")
    return str(hits[-1])
