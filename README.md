# Auto Edit AtelixAI for Vertical Content

![Auto Edit AtelixAI cover with a presenter, captions, and an editing timeline inside a phone](assets/cover.jpg)

Turn raw talking-head footage into a reviewable **1080 × 1920, 30 fps MP4** for Reels, TikTok, or Shorts. Auto Edit guides Codex or Claude from clip prep and transcription through cuts, captions, a storyboard, and final export.

## What it does

- Removes false starts, duplicate takes, and dead air while preserving intentional pauses.
- Uses an offline catalog of 105 style codes for hooks, captions, layout, motion, sound, and more. Pick the codes and copy an English editing prompt.
- Builds captions from the cut timeline and checks clearance around the presenter and app interface.
- Shows a storyboard before final rendering and verifies the exported file.

**Why try it?** A creator can review pacing and framing before waiting for the final export. A team making a recurring series can reuse its caption style, brand spelling, and approval steps. On Codex and Claude Code the edit runs locally, which is useful when the source footage should stay on the machine.

## Install

Clone the private repository with an account that has access.

```sh
git clone https://github.com/arcana263/auto-edit-atelixai-for-vertical-content.git
cd auto-edit-atelixai-for-vertical-content
```

### Codex

From the clone, use the following commands for a new personal install. If you already have an `auto-edit-skill` installation, back it up and update that copy to avoid duplicate skill names.

```sh
mkdir -p "$HOME/.agents/skills"
rsync -a --exclude='.git' --exclude='.auto-edit' ./ "$HOME/.agents/skills/auto-edit-skill/"
```

For a project-only install, use `<project>/.agents/skills/auto-edit-skill/` as the destination. Start a Codex session in your editing project and run **Use $auto-edit-skill to open the Auto Edit style guide.** [Codex skills documentation](https://developers.openai.com/codex/skills)

### Claude Code

```sh
mkdir -p "$HOME/.claude/skills"
rsync -a --exclude='.git' --exclude='.auto-edit' ./ "$HOME/.claude/skills/auto-edit-skill/"
```

For a project-only install, use `<project>/.claude/skills/auto-edit-skill/`. In a Claude Code session for your project, run **`/auto-edit-skill` Open the Auto Edit style guide.** [Claude Code skills documentation](https://code.claude.com/docs/en/skills)

### Set up the local video tools

Codex and Claude Code both use Node.js 22+, npm, Python 3, FFmpeg, ffprobe, Chrome, and whisper.cpp (`whisper-cli` on PATH). On macOS, Chrome can be supplied by your local installation. Install the pinned renderer and check the environment from the clone.

```sh
npm install --prefix "${CODEX_HOME:-$HOME/.codex}/tools/auto-edit-hyperframes" \
  --save-exact hyperframes@0.9.91 gsap@3.14.2
./scripts/auto-edit hyperframes doctor
./scripts/auto-edit ffmpeg -version
command -v whisper-cli
```

The first transcription may need its Whisper model weights. See the [local workflow](codex-workflow.md) for the command sequence and export checks.

### Claude chat

Create the skill ZIP from the clone.

```sh
git archive --format=zip --prefix=auto-edit-skill/ \
  --output=../auto-edit-skill.zip HEAD
```

Enable code execution and file creation if your account requires it. In Claude, upload the ZIP under **Plugins → Add → Upload plugin** or **Customize → Skills → Create skill → Upload a skill**, depending on your interface. Enable the skill and ask **Open the Auto Edit style guide**. Attach the footage and copied prompt in your editing chat. Rendering depends on the session’s file tools and sandbox dependencies. [Claude skill installation documentation](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

## Sample prompts

**A 30-second Visa Finder tutorial**

> Use Auto Edit on the attached talking-head clip and screen recording. Make a 25–35 second vertical Reel using **H10 C9 L4 M1**. Open with “Find your visa in 60 seconds,” use staircase captions in clear space, and show the actual Visa Finder screen when I describe the filters. Keep the navigation readable. Preserve my voice, skip background music, and end with “Try Visa Finder at atelix.si.” Share the storyboard and wait for approval before rendering a 1080 × 1920, 30 fps MP4.

**A milestone clip with a single signature effect**

> Edit `raw.mp4` with **H10 L4 X1 S2**. At the milestone line, make the three attached screenshots orbit around me for one beat. Keep the screenshots readable, leave my face clear, and use light effects under the spoken audio. Keep the rest of the video simple. Show the storyboard first and export a vertical MP4.

## Learn from each project

Auto Edit reads the active project’s existing brief, glossary, approved references, and editing profile before planning. It carries forward confirmed recurring preferences and verified workflow fixes in that project’s `.auto-edit/profile.md`. The current brief can override a saved default for a single edit.

> Remember this for future Visa Finder tutorials in this project. Use H10 and L4 by default, spell Atelix exactly, keep captions clear of the app navigation, and wait for storyboard approval.

In Claude chat, keep the returned profile in the relevant Claude project or attach it in later sessions. See [project learning](project-learning.md) for the profile rules.

## Style reference

Open [the offline guide](guide/index.html) from the cloned folder or browse [the Markdown style reference](styles.md) on GitHub.

## Rights and notices

AtelixAI maintains this edition. See [Third-party notices](THIRD_PARTY_NOTICES.md) for bundled material.
