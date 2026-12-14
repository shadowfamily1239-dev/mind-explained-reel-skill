---
name: mind-explained-reel
description: >-
  Generate faceless dark-mode minimalist psychology explainer Reels, Shorts,
  and widescreen story videos (monochrome charcoal background, geometric
  stick-figure animations, warm amber emotional highlights, bold condensed
  uppercase kinetic text, smooth multi-language neural voiceover with
  auto-ducked lo-fi indie background music). Prompts the user to choose
  language and aspect ratio before generating. Use when the user asks to
  create a faceless psychology Reel, dark minimalist explainer video, or
  animated cognitive-behavior Short.
---

# Mind Explained Reel Generator

Create 45–60 second faceless psychology explainer videos with high-contrast
dark charcoal visuals, minimalist geometric character animations, warm amber
(`#F5A623`) emotional accents, bold condensed uppercase kinetic text, smooth
multi-language neural voiceover (`edge-tts`), and auto-ducked dreamy lo-fi
background music.

## Prerequisites

Install Python packages (`playwright`, `numpy`, `edge-tts`) plus `ffmpeg`,
Playwright Chromium, and fonts (`Bebas Neue`, `Roboto`, plus `Noto Sans` for
non-Latin scripts):

```bash
python3 -m pip install --quiet numpy edge-tts playwright
python3 -m playwright install chromium
sudo apt-get install -y -qq ffmpeg fonts-bebas-neue fonts-roboto fonts-noto-core
```

See [references/style_guide.md](./references/style_guide.md) for the exact
color palette, Instagram Reels safe zones, supported `scene_type` catalog,
and companion caption formula.

## Workflow

### 1. Ask User for Language & Aspect Ratio (Required Before Generating)
Before authoring the storyboard or running the renderer, **always confirm**
these two settings if the user has not already specified them:

1. **Language & Voice**:
   - Choose any of the 20 built-in smooth neural presets via `--language <code>`
     and `--voice-gender female|male` (run `python3 scripts/generate_reel.py --list-languages`
     to view all presets):
     - `en` — English US (`en-US-AvaNeural` / `en-US-AndrewNeural`)
     - `en-gb` — English UK (`en-GB-SoniaNeural` / `en-GB-RyanNeural`)
     - `hi` — Hindi (`hi-IN-SwaraNeural` / `hi-IN-MadhurNeural`)
     - `es` / `es-mx` — Spanish (`es-ES-ElviraNeural` / `es-MX-DaliaNeural`)
     - `fr` — French (`fr-FR-DeniseNeural`)
     - `de` — German (`de-DE-KatjaNeural`)
     - `pt` — Portuguese Brazil (`pt-BR-FranciscaNeural`)
     - `ar` — Arabic (`ar-SA-ZariyahNeural`)
     - `ja` — Japanese (`ja-JP-NanamiNeural`)
     - `ko` — Korean (`ko-KR-SunHiNeural`)
     - `zh` — Chinese Mandarin (`zh-CN-XiaoxiaoNeural`)
     - Plus `id`, `tr`, `ru`, `it`, `ur`, `bn`, `ta`, `te`, or any explicit
       `--voice <EdgeVoiceName>`.
   - Author **all** storyboard text (`headline`, `caption`, `cues`, `narration`,
     and `caption_post`) natively in the chosen language.

2. **Aspect Ratio (`--aspect`)**:
   - `9:16` (`1080×1920`) — Full vertical Instagram Reels / TikTok / YouTube Shorts
   - `16:9-in-9:16` (`1080×1920`) — Widescreen dark-cinema stage centered inside a 9:16 vertical frame
   - `16:9` (`1920×1080`) — Standard landscape YouTube / Desktop
   - `4:5` (`1080×1350`) — Portrait Instagram Feed
   - `1:1` (`1080×1080`) — Square Instagram Feed / LinkedIn

*(If running directly from a terminal, pass `--interactive` to prompt for
language, voice gender, and aspect ratio interactively before rendering.)*

### 2. Draft the Storyboard JSON
Create a `storyboard.json` with 10–14 scenes totaling **50–60 seconds** (4–6.5s
per scene). Include `"language"`, `"aspect"`, `"renderer"` (`renderer.html`
for vertical minimalist explainers or `story_renderer.html` for widescreen
cinema story scenes), and a concise `"narration"` line per scene (~10–14 words
so every spoken sentence finishes cleanly inside its scene window with zero
time-stretching):
1. **Relatable Habit / Question Hook (0–9s)**
2. **Everyday Proof & Contrast (9–20s)**
3. **Psychology / Research Mechanism (20–38s)**
4. **Emotional / Cognitive Takeaway (38–52s)**
5. **Memorable Finale & CTA (52–60s)**

Refer to [examples/fidgeting_creativity.json](./examples/fidgeting_creativity.json)
and [examples/why_men_cry_less.json](./examples/why_men_cry_less.json) for
complete reference storyboards.

### 3. Background Music & Voiceover Modes (Mandatory Default BGM)
- **Always-Used Default Background Music (`--music default`)**: **ALWAYS** use
  the user's permanent background track **`Meant To Be (Slowed)_24_111.mp3`**
  from Google Drive:
  - Drive URL: `https://drive.google.com/file/d/1hDJCSxBoha6Hae1cOR54HPHd3A1IfWY-/view?usp=drivesdk`
  - Drive File ID: `1hDJCSxBoha6Hae1cOR54HPHd3A1IfWY-`
  - Local cache path: `assets/default_bgm.mp3`
  - Never substitute the procedural synth unless the user explicitly asks for
    `--music synth`, `--music none`, or a different `--audio` track.
  - When `--music default` is used, `scripts/generate_reel.py` checks
    `assets/default_bgm.mp3` and **automatically downloads** file ID
    `1hDJCSxBoha6Hae1cOR54HPHd3A1IfWY-` via `gdrive readonly download` if the
    local file is missing on a fresh machine. If `gdrive` is unavailable, ensure
    `assets/default_bgm.mp3` is downloaded from Drive first before rendering.
  - The track is automatically loudness-normalized (`loudnorm I=-16`), smoothly
    faded in/out, looped/trimmed to exact duration, and sidechain-ducked under
    the narrator.
- **Custom Track Override**: Only if explicitly requested by the user, pass
  `--audio /path/to/track.mp3`.
- **Procedural Royalty-Free Synth (Fallback Only)**: Pass
  `--music synth --mood indie` or `--music synth --mood melancholic` only when
  explicitly requested.
- **Voiceover-Only / No-Voice Modes**: Pass `--music none` for voiceover-only
  (ready for native Instagram Reels / TikTok audio pairing), or `--no-voice`
  for music-only / silent exports.

### 4. Render (or Fast-Remux Audio)
Run [scripts/generate_reel.py](./scripts/generate_reel.py):

```bash
python3 scripts/generate_reel.py \
  --storyboard examples/why_men_cry_less.json \
  --output output/reel.mp4 \
  --language en \
  --voice-gender female \
  --aspect 16:9-in-9:16 \
  --music default \
  --fps 30 \
  --preview-frames output/previews \
  --caption-out output/caption.txt
```

To swap voiceover language or background music onto an already-rendered MP4 in
~15 seconds without re-rendering frames, pass `--remux-video output/reel.mp4`.

### 5. Verify Before Delivery
1. Confirm every scene's `[VO scene XX]` line ends cleanly before the total
   video duration (zero clipped ending).
2. Confirm stream metadata with `ffprobe` (`h264`, `yuv420p`, `aac 44.1kHz`,
   expected resolution & duration) and audio levels (`volumedetect`).
3. Visually inspect at least 4 exported PNG keyframes from `--preview-frames`
   to confirm typography rendering, contrast, and safe-zone clearance.
