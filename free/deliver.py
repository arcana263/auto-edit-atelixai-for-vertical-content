#!/usr/bin/env python3
"""Auto Edit, Free mode: final mix and hand-off.

- Loudness to about -14 LUFS (true peak -1.5 dB), so the voice sits right on TikTok and Reels.
- Keeps the file under the chat download limit (30 MB) by picking the video bitrate
  from the duration (two-pass H.264, capped at 10 Mbps).
- Writes to /mnt/user-data/outputs/ (or the folder you give) with +faststart.

Usage: python3 deliver.py RENDER.mp4 edit-v001.mp4 [--outdir /mnt/user-data/outputs] [--max-mb 28]
"""
import argparse, os, subprocess, tempfile

def probe(path, entry):
    return subprocess.run(["ffprobe", "-v", "error", "-show_entries", entry, "-of", "csv=p=0", path],
                          capture_output=True, text=True).stdout.strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("name")
    ap.add_argument("--outdir", default="/mnt/user-data/outputs")
    ap.add_argument("--max-mb", type=float, default=28.0)
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    out = os.path.join(a.outdir, a.name)
    dur = float(probe(a.src, "format=duration"))
    audio_k = 160
    budget_k = int(a.max_mb * 8 * 1024 / dur) - audio_k - 64   # kbit/s left for video, with headroom
    v_k = max(1500, min(10000, budget_k))
    tmp = tempfile.mkdtemp(prefix="ae-deliver-")
    log = os.path.join(tmp, "x264")
    base = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", a.src]
    venc = ["-c:v", "libx264", "-preset", "medium", "-b:v", f"{v_k}k", "-maxrate", f"{int(v_k * 1.5)}k",
            "-bufsize", f"{v_k * 2}k", "-pix_fmt", "yuv420p", "-r", "30", "-passlogfile", log]
    subprocess.run(base + venc + ["-pass", "1", "-an", "-f", "mp4", os.devnull], check=True)
    subprocess.run(base + venc + ["-pass", "2", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                                  "-c:a", "aac", "-b:a", f"{audio_k}k", "-ar", "48000",
                                  "-movflags", "+faststart", out], check=True)
    size = os.path.getsize(out) / 1048576
    lufs = subprocess.run(["ffmpeg", "-hide_banner", "-i", out, "-af", "ebur128", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    i_line = [l.strip() for l in lufs.splitlines() if l.strip().startswith("I:")]
    print(f"[deliver] {out}")
    print(f"[deliver] {dur:.1f}s  {size:.1f} MB  video {v_k} kbps  loudness {i_line[-1] if i_line else '?'}")
    if size > 30:
        print("[deliver] WARNING: over 30 MB, run again with a lower --max-mb")

if __name__ == "__main__":
    main()
