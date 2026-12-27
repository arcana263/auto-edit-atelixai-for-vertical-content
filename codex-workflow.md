# Local Auto Edit in Codex and Claude Code

Use the same local runtime from Codex and Claude Code. Set `SKILL_DIR` to the directory containing this document. Run the launcher by its absolute path so tools are available with a minimal shell PATH. It resolves skill resources from its own folder.

```sh
AUTO_EDIT="$SKILL_DIR/scripts/auto-edit"
"$AUTO_EDIT" hyperframes --version
"$AUTO_EDIT" ffmpeg -version
"$AUTO_EDIT" ffprobe -version
```

HyperFrames and GSAP are pinned in `~/.codex/tools/auto-edit-hyperframes`. The launcher adds the local tool paths for each command and puts renderer locks and automatic snapshot history in the user's temporary directory. Keep the project and any storyboard or export you want to preserve in your workspace. To set up another Mac with Node 22+, npm, FFmpeg, FFprobe, Python 3, Chrome and whisper.cpp, run `npm install --prefix "${CODEX_HOME:-$HOME/.codex}/tools/auto-edit-hyperframes" --save-exact hyperframes@0.9.91 gsap@3.14.2`. Inspect dependencies with `"$AUTO_EDIT" hyperframes doctor`. Optional providers such as Kokoro are unnecessary for an edit with original speech.

## Prep, speech and cuts

Run these from a fresh work directory. Pass multiple input paths to prep in the desired order.

```sh
"$AUTO_EDIT" python3 "$SKILL_DIR/free/prep.py" source.mp4 /absolute/path/to/clip.mp4
"$AUTO_EDIT" transcribe en-US source.mp4
"$AUTO_EDIT" python3 "$SKILL_DIR/scripts/prepare-transcript.py" source.mp4 transcript.json work-transcript.json
```

Use `en-US` for US English and `id-ID` for Indonesian. Both transcribe locally using Whisper on the CPU. This also works in Desktop shell sessions where Metal allocation is unavailable. The English model uses Whisper's `en` language setting with `small.en`. Review the captions for US spelling, punctuation and user-supplied names. The Indonesian model uses `id` with multilingual `small`. Select the locale based on the source or an explicit user preference. On Jun's Mac both models are already cached. On a fresh machine, the first use may download model weights. If weights are unavailable, use an existing reviewed word transcript in HyperFrames `[{text,start,end}]` format. If there is no speech, skip the transcript and use visual timecodes to cut.

Review and correct `work-transcript.json` before cutting. Whisper's word times can be estimates. For one-word captions, check individual cues against the audio. For example, `ffmpeg -hide_banner -i source.mp4 -af silencedetect=n=-40dB:d=0.3 -vn -f null -` can flag dead air to compare with the transcript. Set the threshold for the noise floor and correct the segment and word times before cutting. Correct both the segment text and matching words when a name was misheard. The helper starts a numbered segment at a punctuation break or when the gap between words is at least 0.45 s. Review any suggested pause against the source, especially near breaths, before accepting cuts. Numbering starts at 0.

```sh
# Replace the example indices after reviewing the actual transcript.
"$AUTO_EDIT" python3 "$SKILL_DIR/free/cut.py" source.mp4 work-transcript.json cut.mp4 cut.json --keep 0,2,4-6
"$AUTO_EDIT" project "$PWD/project" "$PWD/cut.mp4"
```

The project initializer stages the video, original catalog fonts and local GSAP. It leaves the original input alone. Read the scaffolded project `AGENTS.md` for HyperFrames authoring rules. Style the project's `index.html` and use `cut.json` as the caption clock. Give each overlay a unique ID and timed track in the HTML. Build captions into phrases or word cues as the chosen C code requires. Escape transcript text when inserting it into HTML. Keep animation seekable so snapshots and renders can seek directly to a time.

For effects behind the presenter, use `"$AUTO_EDIT" hyperframes remove-background` on only the relevant cut section and layer the transparent WebM above the effect and the base shot. Keep cutout audio muted so it does not duplicate the base track. A first run may need model weights. Review matte edges on actual footage. For proof, use the user's supplied originals or other authorized sources, then add source labels. If an input is missing, continue useful work and identify which requested style depends on it.

## Storyboard, render and review

```sh
cd project
"$AUTO_EDIT" hyperframes lint
"$AUTO_EDIT" hyperframes snapshot --frames 5 --output ../storyboard
"$AUTO_EDIT" hyperframes render --fps 30 --quality standard --no-best-effort --output ../render-v001.mp4
"$AUTO_EDIT" ffmpeg -hide_banner -n -i ../render-v001.mp4 -map 0:v:0 -map '0:a:0?' \
  -c:v copy -af 'loudnorm=I=-14:TP=-1.5:LRA=11' -c:a aac -ar 48000 -b:a 192k \
  -movflags +faststart ../edit-v001.mp4
"$AUTO_EDIT" ffprobe -v error -show_entries stream=codec_name,codec_type,width,height,avg_frame_rate:format=duration \
  -of json ../edit-v001.mp4
```

HyperFrames serves the composition to Chrome on `127.0.0.1` during a render. If Desktop reports `listen EPERM ... 127.0.0.1`, use a Codex workspace session that permits network access for the render, or run the same command from Terminal. Keep the input media and outputs in the workspace. Local transcription can run in a workspace that blocks network access when the weights are cached.

Share the storyboard sheet before final render. Choose exact snapshot times for hooks, selected effects and captions that an evenly spaced sheet could miss. Choose a new filename before rerendering an existing version. Play the export and review the full edit. If playback is unavailable, decode the entire export with FFmpeg, inspect stills and disclose the remaining review. If the browser renderer fails, diagnose with `"$AUTO_EDIT" hyperframes doctor`. FFmpeg can still deliver basic cuts, titles and ASS captions when the requested effect can be faithfully reproduced in it.

HyperFrames commands and options checked against the locally installed version and the [official Codex guide](https://github.com/heygen-com/hyperframes/blob/main/docs/guides/with-codex.mdx).
