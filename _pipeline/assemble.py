"""Join the 12 chapter renders and their mixes into the final MP4 with chapter markers."""
import json
import subprocess

from common import EDIT, FINAL, TITLE, ff

BASENAME = "RestoraScience_The_Dark_Universe"
OUT = EDIT / "chapter_projects"


def listfile(path, files):
    path.write_text("".join("file '%s'\n" % str(f).replace("\\", "/").replace("'", "'\\''") for f in files), encoding="utf-8")


def main():
    edls = [json.load(open(OUT / f"chapter_{n:02d}.json", encoding="utf-8")) for n in range(1, 13)]
    videos = [OUT / f"chapter_{n:02d}.mp4" for n in range(1, 13)]
    audios = [EDIT / "audio" / f"chapter_{n:02d}_mix.wav" for n in range(1, 13)]
    for n, (v, a, e) in enumerate(zip(videos, audios, edls), 1):
        assert v.exists() and a.exists(), f"chapter {n} missing"
        got = subprocess.run([ff("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(v)], capture_output=True, text=True).stdout.strip()
        assert int(got) == e["frames"], f"chapter {n}: {got} frames, expected {e['frames']}"
    listfile(OUT / "concat_video.txt", videos)
    listfile(OUT / "concat_audio.txt", audios)
    meta = [";FFMETADATA1", f"title={TITLE}", "artist=RestoraScience",
            "comment=Narration synthesised with the Kokoro-82M neural voice. Visual credits are listed in the video description."]
    pos = 0
    for e in edls:
        end = pos + e["frames"]
        meta += ["[CHAPTER]", "TIMEBASE=1/30", f"START={pos}", f"END={end}", f"title=Chapter {e['chapter']}: {e['title']}"]
        pos = end
    (OUT / "chapters.ffmeta").write_text("\n".join(meta) + "\n", encoding="utf-8")
    target = FINAL / f"{BASENAME}_1080p.mp4"
    cmd = [ff(), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(OUT / "concat_video.txt"),
           "-f", "concat", "-safe", "0", "-i", str(OUT / "concat_audio.txt"), "-i", str(OUT / "chapters.ffmeta"),
           "-map", "0:v:0", "-map", "1:a:0", "-map_metadata", "2", "-map_chapters", "2",
           "-c:v", "copy", "-af", "volume=-1.8dB", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(target)]
    subprocess.run(cmd, check=True)
    print(f"wrote {target} ({target.stat().st_size / 1e9:.2f} GB), {pos / 30 / 60:.2f} min")


if __name__ == "__main__":
    main()
