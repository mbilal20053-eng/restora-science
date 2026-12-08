"""Rebuild the Short from scratch, in order.

    <venv python> build.py            voice, captions, picture, thumbnail, checks, documents
    <venv python> build.py --online   also re-download pictures and re-verify research sources first

Needs: FFmpeg with libass; Python packages numpy, opencv-python-headless, pillow, requests, soundfile,
scipy, pyloudnorm, kokoro-onnx, faster-whisper; Kokoro model files in ../../../_pipeline/models and the
faster-whisper small.en model in the Hugging Face cache. On this PC the environment is
../../../_pipeline/venv. fetch_assets.py also reads the image catalogue from the Video 01 project.
"""
import subprocess
import sys

from config import PROJECT, SCRIPT, TEXT


def step(name):
    print(f"=== {name}", flush=True)
    subprocess.run([sys.executable, "-u", name], cwd=PROJECT, check=True)


if __name__ == "__main__":
    if "--online" in sys.argv:
        step("research.py")
        step("fetch_assets.py")
        step("verify_credits.py")
    SCRIPT.mkdir(exist_ok=True)
    (SCRIPT / "narration_clean.txt").write_text("\n".join(TEXT) + "\n", encoding="utf-8")
    for s in ("voice.py", "captions.py", "render.py", "thumbnail.py", "qc.py", "docs.py"):
        step(s)
    print("Done. Inspect the sheets in 08_final/qc/ before publishing.")
