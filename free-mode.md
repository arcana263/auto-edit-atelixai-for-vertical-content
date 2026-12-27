# Auto Edit in claude.ai chat (Free plan and other chat users)

Use this file when you run in a claude.ai chat sandbox instead of Claude Code: the user's files are in `/mnt/user-data/uploads`, results go to `/mnt/user-data/outputs`, and nothing can be installed on the user's computer. The user may be on the Free plan, so work in as few steps as you can and never print long files into the chat.

Use this workflow only when the session can run code and create downloadable files. Check the current attachment limits and available runtime before promising a render. If the session cannot render, deliver the edit plan and storyboard when possible and identify the missing capability.

Below, `SKILL_DIR` is this skill's folder and `WORK` is a fresh folder for one edit. Use [project learning](project-learning.md) with a user-provided profile or project context. Return any confirmed updates as a new downloadable profile.

## Show the styles

When the user asks to see the styles ("Open the Auto Edit style guide" or similar), show the catalog as an **artifact**:

1. Read `$SKILL_DIR/guide/katalog-artifact.html` in full.
2. Create one HTML artifact titled "Video Style Catalog · Auto Edit AtelixAI" whose content is that file **exactly as it is**, from the first line to the last. Do not shorten it, restyle it, reorder it, summarize the style list or drop the sketch code. It is the same catalog as `guide/index.html` (same layout, colours, 105 sketches, Add, Copy prompt), made to run inside an artifact: everything is inline, and fonts fall back to the device's system font because artifacts cannot load font files.
3. After the artifact, one line only: "Select Add on the styles you want, choose Copy prompt, then attach your clips and paste the prompt here."

Do not regenerate the artifact in the same chat if it is already there; point to it. If an artifact cannot be created, or it comes out cut off, fall back to the file instead (it also carries the original fonts):

```bash
mkdir -p /mnt/user-data/outputs && cp "$SKILL_DIR/guide/katalog-chat.html" /mnt/user-data/outputs/katalog-style-auto-edit.html
```

Share that file (never paste it into the chat). If neither works, list the style groups from `styles.md`.

## Ordering

Same as SKILL.md. In the same reply as the style card, ask one question if the user has not said it yet: "Are there any brand names, people’s names, or specialist terms to spell exactly in the captions?" Do not hold the work for the answer: start setup and transcription while you wait.

Cutout styles (anything "behind you", "cut out", "wrap you", "in front of"): H1, L1, L3, X1, X2, X4, X8, X13, X14, X15, X17, and G6's lifted subject. They work in chat but cost time. Use cutout only on short sections (5 seconds or less each, usually the hook) and say so on the style card. Where a cutout style is asked for the whole video, propose using it on the hook only.

Styles that need outside material (official logos, company footage, article screenshots, real social posts: H2, H7, H9, P1, P2, P4, P6 to P8, V1, V2, V4, V12, B8, B11): ask the user to upload the logos, screenshots or clips. You cannot download them from the web in this sandbox, and Real proof only still applies. If they have none, swap in a style that does not need them and say which.

## Setup (once per chat)

Tell the user in one line: "I’ll set up the video tools in this session." Then:

```bash
bash "$SKILL_DIR/free/setup.sh"            # add --cutout if a cutout style is in the mix
source ~/ae/env.sh
```

This installs, from npm and PyPI only: HyperFrames 0.9.84, a Chromium that ships inside the `@sparticuz/chromium` npm package (HyperFrames is pointed at it with `HYPERFRAMES_BROWSER_PATH`), GSAP, and sherpa-onnx. Run `source ~/ae/env.sh` at the start of every later command block, since shell state does not carry over.

## The edit, step by step

Follow SKILL.md for editing decisions. Use the steps below to run the edit in chat.

1. **Copy, never overwrite.** Join the uploads into one source file. The originals stay untouched. Order clips by what the user said, else by file name, and say the order you used.
   ```bash
   python3 "$SKILL_DIR/free/prep.py" "$WORK/source.mp4" /mnt/user-data/uploads/clip1.mp4 /mnt/user-data/uploads/clip2.mp4
   ```
   Every clip becomes 1080x1920, 30 fps. A landscape clip is fitted on a blurred copy of itself, never stretched.

2. **Transcribe** with the bundled script (Whisper through sherpa-onnx, models from GitHub, no HuggingFace):
   ```bash
   python3 "$SKILL_DIR/free/transcribe.py" "$WORK/source.mp4" "$WORK/transcript.json"            # --lang id by default
   ```
   It prints numbered segments with times. Segment times are exact (from a voice detector); word times inside a segment are spread by word length and marked `"approx": true`. Fix misheard words now, using the names the user gave and the context: edit `text` in `segments` and `word` in `words` in the JSON. If the transcript is clearly poor and the video is short, rerun with `--model turbo` (slower, more accurate). Use `--lang en` for English videos.

3. **Cut dead air, false starts and repeated takes. Preserve intentional pauses.** Read the numbered segments, keep the last clean take of every line, drop false starts. Then:
   ```bash
   python3 "$SKILL_DIR/free/cut.py" "$WORK/source.mp4" "$WORK/transcript.json" "$WORK/cut.mp4" "$WORK/cut.json" --keep 1,3,4-9
   ```
   Pauses between kept segments are removed automatically. `cut.json` holds the transcript on the new timeline: build every caption from it.

4. **Edit thesis and sections.** Same as SKILL.md.

5. **Stay on budget.** Same as SKILL.md.

6. **Storyboard.** Start the project, build it, then capture stills before the full render:
   ```bash
   bash "$SKILL_DIR/free/new_project.sh" "$WORK/project" "$WORK/cut.mp4"
   # build the composition in $WORK/project/index.html, then:
   cd "$WORK/project" && hyperframes snapshot --at 1,6,12,20 -o "$WORK/story"
   ```
   Share only `$WORK/story/contact-sheet.jpg` (one image) and wait for a yes. One image costs the user far less than several.

7. **Build and render.** Write the composition like any HyperFrames project, with these chat rules:
   - **No URLs.** GSAP is already local (`gsap.min.js`). Fonts available: Plus Jakarta Sans, Instrument Serif italic, Inter 500 and 600, Inter Tight 800, JetBrains Mono, already declared with `@font-face`. Any image, logo or clip must be a file in the project folder.
   - Captions come from `cut.json`. Word-by-word styles (C2, C9) start each word at its `start`; the timing is approximate, so keep word animations short and snappy.
   - Inside an HTML `style="..."` attribute, quote font names with single quotes (`font:800 96px 'Inter Tight'`). Double quotes break the attribute and the text renders tiny.
   - Cutout: cut the short section out first, then remove the background and place the WebM in the composition.
     ```bash
     ffmpeg -ss 0 -t 4 -i "$WORK/cut.mp4" -c:v libx264 -preset veryfast -an "$WORK/project/hook.mp4"
     cd "$WORK/project" && hyperframes remove-background hook.mp4 -o hook-cutout.webm
     ```
   - Render in the background and check on it, because a long render can outlast one command:
     ```bash
     bash "$SKILL_DIR/free/render.sh" "$WORK/project" "$WORK/render-v001.mp4"
     sleep 90; bash "$SKILL_DIR/free/render.sh" --status "$WORK/render-v001.mp4"     # repeat until DONE
     ```
     If the status stays RUNNING with no progress for several checks, or the job disappears, run `hyperframes render -o "$WORK/render-v001.mp4" --quality looks --no-browser-gpu` directly in the project folder. For videos over about 60 seconds, tell the user before you start that the render takes several minutes.
   - New filename for every version (`render-v001`, `v002`...).

8. **Check it.** Probe the file, make a contact sheet and look at it:
   ```bash
   ffmpeg -v error -i "$WORK/render-v001.mp4" -vf "fps=1/2,scale=270:-1,tile=5x3" -frames:v 1 "$WORK/check.jpg"
   ```
   Look for faces covered, text outside the safe zone, text in the wrong font or size, captions out of sync.

## Sound

- S3 music bed: only a track the user uploads and has the rights to. You cannot download music here.
- S1 and S2 effects: use sound files the user uploads. If they have none, make short, quiet effects with ffmpeg (a soft pop, tick or whoosh from filtered noise and sine tones) and keep them well under the voice, or skip S1 and say so.
- Final loudness is handled in Deliver.

## Deliver

```bash
python3 "$SKILL_DIR/free/deliver.py" "$WORK/render-v001.mp4" edit-v001.mp4
```

This mixes to about -14 LUFS, keeps the file under 30 MB so it can be downloaded, and writes it to `/mnt/user-data/outputs/`. Share that file. Then, as in SKILL.md: how long it is, which codes you used, anything you were unsure about (always mention when caption timing is approximate on word-by-word styles, and any style you swapped). Offer 2 to 3 short alternates only for the part they hesitate on.

## If HyperFrames will not render at all

If setup or render fails twice, do not loop. Fall back to plain ffmpeg so the user still gets a video: hard cuts from step 3, punch-in zooms (M1, M5, M6, X5) with `crop` and `scale`, captions as ASS subtitles burned in with the `ass` filter (C1, C2, C4, C5, C8 work well this way), title boxes (H5, H10) and colour grades (G1, G2, G7) with ffmpeg filters, then `deliver.py`. Tell the user in one line which styles could not be made this time.
