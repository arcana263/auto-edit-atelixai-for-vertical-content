#!/usr/bin/env python3
"""Convert a HyperFrames word transcript into Auto Edit's cut.py input."""

import argparse
import json
import math
from pathlib import Path
import subprocess


def prepare(words, duration, pause):
    segments, timed_words = [], []
    for entry in words:
        text = entry["text"].strip()
        start, end = float(entry["start"]), float(entry["end"])
        if not math.isfinite(start) or not math.isfinite(end) or end < start:
            raise ValueError(f"Invalid word timestamp: {entry}")
        if not text or end <= 0 or start >= duration:
            continue
        start, end = max(0, start), min(duration, end)
        if timed_words and start < timed_words[-1]["start"]:
            raise ValueError("Transcript must be ordered by word start")

        previous = segments[-1] if segments else None
        new_segment = (
            previous is None
            or start - previous["end"] >= pause
            or timed_words[-1]["word"].endswith((".", "!", "?", "…", "。", "！", "？"))
        )
        if new_segment:
            segments.append({"id": len(segments), "start": start, "end": end, "text": text})
        else:
            previous["end"] = max(previous["end"], end)
            previous["text"] += " " + text
        timed_words.append({"word": text, "start": start, "end": end, "segment": segments[-1]["id"]})
    if not segments:
        raise ValueError("No speech timestamps. Review the audio before making cuts.")
    return {
        "duration": duration,
        "segments": segments,
        "words": timed_words,
        "text": " ".join(segment["text"] for segment in segments),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("words", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pause", type=float, default=0.45)
    args = parser.parse_args()
    if not math.isfinite(args.pause) or args.pause <= 0:
        parser.error("--pause must be a positive number")
    duration = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", str(args.video),
    ], text=True).strip())
    words = json.loads(args.words.read_text(encoding="utf-8"))
    transcript = prepare(words, duration, args.pause)
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(transcript, output, ensure_ascii=False, indent=2)
        output.write("\n")
    for segment in transcript["segments"]:
        print(f'{segment["id"]:>3} {segment["start"]:.2f}–{segment["end"]:.2f}  {segment["text"]}')


if __name__ == "__main__":
    main()
