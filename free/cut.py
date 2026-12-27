#!/usr/bin/env python3
"""Auto Edit, Free mode: cut silences, false starts and repeated takes.

Keeps only the transcript segments you choose, with a little padding, and joins
them with hard cuts. Writes the cut video and a transcript remapped to the new
timeline, ready for captions.

Usage: python3 cut.py SOURCE.mp4 TRANSCRIPT.json OUT.mp4 OUT.json [--keep 0,2,4-9] [--pad 0.08]
--keep  segment ids to keep (default: all). Drop false starts and every take but the last clean one.
--pad   seconds kept before and after each segment (default 0.08)
"""
import argparse, json, subprocess

def parse_keep(spec, n):
    if not spec:
        return list(range(n))
    ids = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-"); ids.update(range(int(a), int(b) + 1))
        elif part:
            ids.add(int(part))
    return sorted(i for i in ids if 0 <= i < n)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("transcript"); ap.add_argument("out"); ap.add_argument("out_json")
    ap.add_argument("--keep", default=""); ap.add_argument("--pad", type=float, default=0.08)
    a = ap.parse_args()
    tr = json.load(open(a.transcript))
    segs = {s["id"]: s for s in tr["segments"]}
    keep = parse_keep(a.keep, len(tr["segments"]))
    dur = tr["duration"]

    # ranges in the source timeline, merged when they touch
    ranges = []
    for i in keep:
        s, e = max(0.0, segs[i]["start"] - a.pad), min(dur, segs[i]["end"] + a.pad)
        if ranges and s <= ranges[-1][1] + 0.05:
            ranges[-1][1] = max(ranges[-1][1], e); ranges[-1][2].append(i)
        else:
            ranges.append([s, e, [i]])

    fc, labels = [], []
    for k, (s, e, _) in enumerate(ranges):
        fc.append(f"[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS[v{k}];"
                  f"[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,"
                  f"afade=t=out:st={max(0, e - s - 0.01):.3f}:d=0.01[a{k}]")
        labels.append(f"[v{k}][a{k}]")
    fc.append("".join(labels) + f"concat=n={len(ranges)}:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", a.src,
                    "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-g", "30", "-keyint_min", "30",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", a.out], check=True)

    # remap transcript
    new_segs, new_words, offset = [], [], 0.0
    for s, e, ids in ranges:
        shift = offset - s
        for i in ids:
            seg = segs[i]
            nid = len(new_segs)
            new_segs.append({"id": nid, "start": round(seg["start"] + shift, 3), "end": round(seg["end"] + shift, 3),
                             "text": seg["text"], "source_id": i})
            for w in tr["words"]:
                if w["segment"] == i:
                    new_words.append({**w, "start": round(w["start"] + shift, 3), "end": round(w["end"] + shift, 3), "segment": nid})
        offset += e - s
    out = {**tr, "duration": round(offset, 3), "text": " ".join(s["text"] for s in new_segs),
           "segments": new_segs, "words": new_words, "source": a.out, "cuts": [[round(s, 3), round(e, 3)] for s, e, _ in ranges]}
    json.dump(out, open(a.out_json, "w"), ensure_ascii=False, indent=1)
    print(f"[cut] kept {len(keep)} of {len(segs)} segments in {len(ranges)} pieces: {dur:.1f}s -> {offset:.1f}s")
    print(f"[cut] {a.out}\n[cut] {a.out_json}")

if __name__ == "__main__":
    main()
