#!/usr/bin/env python3
"""Auto Edit, Free mode: join the user's raw clips into one clean source file.

Every clip is converted to 1080x1920, 30 fps, H.264 with a keyframe every second,
48 kHz stereo AAC, then joined in the order given. Landscape or odd-sized clips are
scaled to fit and padded with a blurred copy of themselves, never stretched.

Usage: python3 prep.py OUT.mp4 CLIP1 [CLIP2 ...]
"""
import os, subprocess, sys, tempfile

def run(cmd):
    subprocess.run(cmd, check=True)

def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    out, clips = sys.argv[1], sys.argv[2:]
    vf = ("split[a][b];"
          "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5[bg];"
          "[b]scale=1080:1920:force_original_aspect_ratio=decrease[fg];"
          "[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,fps=30,format=yuv420p")
    tmp = tempfile.mkdtemp(prefix="ae-prep-")
    parts = []
    for i, clip in enumerate(clips):
        p = os.path.join(tmp, f"part{i:02d}.mp4")
        has_audio = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
             "-of", "csv=p=0", clip], capture_output=True, text=True).stdout.strip() != ""
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", clip]
        if not has_audio:
            cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        cmd += ["-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]",
                "-map", "0:a:0" if has_audio else "1:a:0", "-shortest",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-g", "30", "-keyint_min", "30",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", p]
        run(cmd)
        parts.append(p)
        print(f"[prep] clip {i + 1}/{len(clips)} ready")
    if len(parts) == 1:
        os.replace(parts[0], out)
    else:
        lst = os.path.join(tmp, "list.txt")
        with open(lst, "w") as f:
            f.writelines(f"file '{p}'\n" for p in parts)
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
             "-i", lst, "-c", "copy", "-movflags", "+faststart", out])
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                         capture_output=True, text=True).stdout.strip()
    print(f"[prep] {out}  {float(dur):.1f}s  1080x1920 30fps")

if __name__ == "__main__":
    main()
