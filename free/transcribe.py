#!/usr/bin/env python3
"""Auto Edit, Free mode: transcribe a video inside the claude.ai sandbox.

Uses sherpa-onnx (PyPI) with a multilingual Whisper model and the Silero voice
detector, both downloaded from GitHub releases (k2-fsa/sherpa-onnx, tag asr-models).
No HuggingFace, no CapCut, no account.

The voice detector splits speech at pauses, so every segment has a real start and
end time. Whisper gives text only, so word times inside a segment are spread by
word length ("approx": true). Good for phrase captions; close enough for word pops.

Output JSON (OpenAI verbose_json shape, which `hyperframes transcribe` can import):
  {"language","duration","text","segments":[{"id","start","end","text"}],
   "words":[{"word","start","end","segment"}]}
It also prints a numbered list of segments so you can pick which takes to keep.

Usage: python3 transcribe.py VIDEO OUT.json [--model small] [--lang id]
Models: tiny, base, small (default), medium, turbo. Bigger = more accurate, slower.
"""
import argparse, json, os, re, subprocess, sys, tarfile, urllib.request

REL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/"
SR = 16000

def fetch(url, dest):
    tmp = dest + ".part"
    try:
        urllib.request.urlretrieve(url, tmp)
    except Exception:
        subprocess.run(["curl", "-sSfL", "-o", tmp, url], check=True)
    os.replace(tmp, dest)

def ensure_models(model, root):
    os.makedirs(root, exist_ok=True)
    vad = os.path.join(root, "silero_vad.onnx")
    if not os.path.exists(vad):
        print("[transcribe] downloading voice detector (GitHub)", flush=True)
        fetch(REL + "silero_vad.onnx", vad)
    d = os.path.join(root, f"sherpa-onnx-whisper-{model}")
    def find():
        names = os.listdir(d) if os.path.isdir(d) else []
        pick = lambda suf: next((os.path.join(d, n) for n in sorted(names) if n.endswith(suf)), None)
        return pick("encoder.int8.onnx"), pick("decoder.int8.onnx"), pick("tokens.txt")
    if not all(find()):
        print(f"[transcribe] downloading Whisper {model} (GitHub, once per chat, a few minutes)", flush=True)
        arc = os.path.join(root, f"whisper-{model}.tar.bz2")
        fetch(REL + f"sherpa-onnx-whisper-{model}.tar.bz2", arc)
        with tarfile.open(arc, "r:bz2") as t:
            keep = [m for m in t.getmembers() if m.isfile() and re.search(r"(int8\.onnx|tokens\.txt)$", m.name)]
            for m in keep:
                m.name = os.path.join(f"sherpa-onnx-whisper-{model}", os.path.basename(m.name))
                t.extract(m, root, filter="data") if sys.version_info >= (3, 12) else t.extract(m, root)
        os.remove(arc)
    enc, dec, tok = find()
    if not all((enc, dec, tok)):
        sys.exit(f"[transcribe] model files missing in {d}")
    return vad, enc, dec, tok

def load_audio(video):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", video, "-vn", "-ac", "1",
                          "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--model", default="small", choices=["tiny", "base", "small", "medium", "turbo"])
    ap.add_argument("--lang", default="id", help="Whisper language code, e.g. id, en. Empty = auto")
    ap.add_argument("--min-silence", type=float, default=0.3, help="pause (s) that splits segments")
    ap.add_argument("--threads", type=int, default=max(1, os.cpu_count() or 1))
    a = ap.parse_args()

    import sherpa_onnx
    root = os.path.join(os.environ.get("AE_HOME", os.path.expanduser("~/ae")), "models")
    vad_path, enc, dec, tok = ensure_models(a.model, root)
    samples = load_audio(a.video)
    total = len(samples) / SR

    cfg = sherpa_onnx.VadModelConfig()
    cfg.silero_vad.model = vad_path
    cfg.silero_vad.threshold = 0.5
    cfg.silero_vad.min_silence_duration = a.min_silence
    cfg.silero_vad.min_speech_duration = 0.2
    cfg.silero_vad.max_speech_duration = 20
    cfg.sample_rate = SR
    vad = sherpa_onnx.VoiceActivityDetector(cfg, buffer_size_in_seconds=int(total) + 60)
    win = cfg.silero_vad.window_size
    chunks = []
    def drain():
        while not vad.empty():
            s = vad.front
            chunks.append((s.start / SR, list(s.samples)))
            vad.pop()
    for i in range(0, len(samples), win):
        vad.accept_waveform(samples[i:i + win]); drain()
    vad.flush(); drain()

    rec = sherpa_onnx.OfflineRecognizer.from_whisper(
        encoder=enc, decoder=dec, tokens=tok, language=a.lang, task="transcribe", num_threads=a.threads)
    segs, words = [], []
    for n, (start, pcm) in enumerate(chunks):
        st = rec.create_stream(); st.accept_waveform(SR, pcm); rec.decode_stream(st)
        text = st.result.text.strip()
        end = start + len(pcm) / SR
        if not text:
            continue
        sid = len(segs)
        segs.append({"id": sid, "start": round(start, 3), "end": round(end, 3), "text": text})
        toks = text.split()
        weights = [len(re.sub(r"\W", "", w)) + 1 for w in toks]
        t, span = start, end - start
        for w, k in zip(toks, weights):
            d = span * k / sum(weights)
            words.append({"word": w, "start": round(t, 3), "end": round(t + d, 3), "segment": sid, "approx": True})
            t += d
        print(f"[transcribe] {n + 1}/{len(chunks)}", flush=True)

    out = {"language": a.lang or "auto", "duration": round(total, 3),
           "text": " ".join(s["text"] for s in segs), "segments": segs, "words": words,
           "source": os.path.abspath(a.video), "model": f"whisper-{a.model} (sherpa-onnx)"}
    with open(a.out, "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"\n[transcribe] {len(segs)} segments, {total:.1f}s -> {a.out}\n")
    for s in segs:
        print(f"[{s['id']}] {s['start']:7.2f}-{s['end']:7.2f}  {s['text']}")

if __name__ == "__main__":
    main()
