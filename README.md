# `mind-explained-reel` — Antigravity Skill

An installable [Antigravity](https://antigravity.google) skill and standalone CLI engine for generating faceless dark-mode minimalist psychology explainer videos (Instagram Reels, TikTok, YouTube Shorts, and widescreen story videos).

- **Dark Monochrome + Warm Amber Visual Engine**: High-contrast charcoal spotlight backgrounds, minimalist geometric animated characters, glowing neural-network heads, cinema story scenes, charts, and bold condensed uppercase kinetic captions (`Bebas Neue` + `Roboto` + `Noto Sans`).
- **Pre-Generation Language & Aspect Ratio Selection**: Prompts you to choose from **20 languages** (with smooth female & male neural voices via `edge-tts`) and **5 aspect ratios** (`9:16`, `16:9-in-9:16`, `16:9`, `4:5`, `1:1`) before generating any video.
- **Smart Audio Pipeline**: Supports dropping your own default background track (`assets/default_bgm.mp3`), passing `--audio <file>`, built-in 100% royalty-free procedural lo-fi indie / melancholic ambient synthesis (`--music synth`), or voiceover-only export (`--music none`) for pairing native Instagram/TikTok sounds — all with automatic loudness normalization and smooth sidechain ducking.

---

## Animated vertical stories

Use the existing generator for three new 1080 × 1920 storyboards. The characters
walk, gesture, react and interact with props. Narration highlights each spoken word,
and timed sound effects connect the action across scenes.

| Editable storyboard | Story device |
| --- | --- |
| [The Sound You Missed](examples/the_sound_you_missed.json) | A timed search and an audible reveal |
| [Coffee Next Week?](examples/coffee_next_week.json) | Two perspectives on the same conversation |
| [Three Notes From Home](examples/three_notes_from_home.json) | A musical phrase linking a memory to the present |

After installation, run this from the skill directory.

```bash
python3 scripts/generate_reel.py --storyboard examples/coffee_next_week.json \
  --output output/coffee.mp4 --preview-frames output/frames \
  --caption-out output/caption.txt --description-out output/description.txt
```

For an offline preview, add `--no-voice --music synth`. See the
[motion scene catalog](references/style_guide.md#motion-storyboards) to author
a new sequence or localize dialogue. Full narration requires Edge TTS and network access.
Existing installations can refresh the Python dependencies with `python3 -m pip install -r requirements.txt`.

## Previews

| Minimalist Crowd Spotlight (`9:16`) | Amber Feelings Gauge (`16:9-in-9:16`) | Cinema Story Finale (`16:9-in-9:16`) |
| :---: | :---: | :---: |
| ![Crowd Row Preview](./docs/previews/crowd_row.jpg) | ![Feelings Gauge Preview](./docs/previews/feelings_gauge.jpg) | ![Cinema Outro Preview](./docs/previews/cinema_outro.jpg) |

---

## Quick Install (For Antigravity Users)

### Option 1: One-Line Installer (Recommended)

Install **globally** (available in all your Antigravity workspaces at `~/.gemini/config/skills/mind-explained-reel`):

```bash
curl -fsSL https://raw.githubusercontent.com/shadowfamily1239-dev/mind-explained-reel-skill/main/install.sh | bash
```

Or install into the **current workspace** (`.agents/skills/mind-explained-reel`):

```bash
curl -fsSL https://raw.githubusercontent.com/shadowfamily1239-dev/mind-explained-reel-skill/main/install.sh | bash -s -- --workspace
```

Add `--install-deps` to also install Python packages (`playwright`, `numpy`, `edge-tts`) and Chromium:

```bash
curl -fsSL https://raw.githubusercontent.com/shadowfamily1239-dev/mind-explained-reel-skill/main/install.sh | bash -s -- --global --install-deps
```

### Option 2: Direct `git clone`

```bash
# Global skill (all projects)
git clone https://github.com/shadowfamily1239-dev/mind-explained-reel-skill.git ~/.gemini/config/skills/mind-explained-reel

# Or project/workspace skill
git clone https://github.com/shadowfamily1239-dev/mind-explained-reel-skill.git .agents/skills/mind-explained-reel
```

### System Requirements

```bash
pip install -r requirements.txt
playwright install chromium
# Ubuntu / Debian
sudo apt-get install -y ffmpeg fonts-bebas-neue fonts-roboto fonts-noto-core
```

---

## Using the Skill in Antigravity

Once installed, simply ask Antigravity in chat:

> *"Use `mind-explained-reel` to make a psychology explainer video about why we overthink at 2 AM."*

The agent will automatically **ask you to choose your preferred Language (and Female/Male voice) and Aspect Ratio** before authoring the storyboard and rendering the finished `.mp4` + ready-to-paste caption & hashtags.

---

## Supported Languages (`--language`)

Run `python3 scripts/generate_reel.py --list-languages` to see all 20 built-in smooth neural voice presets:

| Code | Language | Default Female Voice | Default Male Voice |
| :--- | :--- | :--- | :--- |
| `en` | English (US) | `en-US-AvaNeural` | `en-US-AndrewNeural` |
| `en-gb` | English (UK) | `en-GB-SoniaNeural` | `en-GB-RyanNeural` |
| `hi` | Hindi | `hi-IN-SwaraNeural` | `hi-IN-MadhurNeural` |
| `es` / `es-mx` | Spanish | `es-ES-ElviraNeural` / `es-MX-DaliaNeural` | `es-ES-AlvaroNeural` / `es-MX-JorgeNeural` |
| `fr` | French | `fr-FR-DeniseNeural` | `fr-FR-HenriNeural` |
| `de` | German | `de-DE-KatjaNeural` | `de-DE-ConradNeural` |
| `pt` | Portuguese (Brazil) | `pt-BR-FranciscaNeural` | `pt-BR-AntonioNeural` |
| `ar` | Arabic | `ar-SA-ZariyahNeural` | `ar-SA-HamedNeural` |
| `ja` | Japanese | `ja-JP-NanamiNeural` | `ja-JP-KeitaNeural` |
| `ko` | Korean | `ko-KR-SunHiNeural` | `ko-KR-InJoonNeural` |
| `zh` | Chinese (Mandarin) | `zh-CN-XiaoxiaoNeural` | `zh-CN-YunxiNeural` |
| `id`, `tr`, `ru`, `it`, `ur`, `bn`, `ta`, `te` | Additional Languages | Built-in smooth Neural presets | Built-in smooth Neural presets |

You can also override with any Edge TTS voice via `--voice <VoiceName>`.

---

## Supported Aspect Ratios (`--aspect`)

| Mode | Resolution | Best For |
| :--- | :--- | :--- |
| `9:16` | `1080 × 1920` | Full vertical Instagram Reels, TikTok, YouTube Shorts |
| `16:9-in-9:16` | `1080 × 1920` | Widescreen cinema stage centered in dark 9:16 Reels |
| `16:9` | `1920 × 1080` | Landscape YouTube / Desktop |
| `4:5` | `1080 × 1350` | Portrait Instagram Feed |
| `1:1` | `1080 × 1080` | Square Instagram Feed / LinkedIn |

---

## CLI Usage

### Interactive Mode (Prompts for Language & Aspect Ratio)

```bash
python3 scripts/generate_reel.py \
  --storyboard examples/why_men_cry_less.json \
  --output output/reel.mp4 \
  --interactive
```

### Direct CLI Mode

```bash
python3 scripts/generate_reel.py \
  --storyboard examples/fidgeting_creativity.json \
  --output output/fidgeting_reel.mp4 \
  --language en \
  --voice-gender female \
  --aspect 9:16 \
  --music default \
  --fps 30 \
  --preview-frames output/previews \
  --caption-out output/caption.txt
```

### Custom Default Background Music

Place any licensed `.mp3` track at `assets/default_bgm.mp3` and every video rendered with `--music default` will automatically loudness-normalize, fade, and sidechain-duck it underneath the narration. If no `assets/default_bgm.mp3` is present, the generator automatically falls back to the built-in royalty-free procedural synth (`synth_audio.py`).

### Fast Audio/Voice Remux (~10–15s)

Swap voiceover language or background music onto an already-rendered video without re-rendering frames:

```bash
python3 scripts/generate_reel.py \
  --storyboard examples/why_men_cry_less.json \
  --remux-video output/reel.mp4 \
  --output output/reel_new_audio.mp4 \
  --audio /path/to/my_music.mp3
```

---

## Repository Structure

```text
.
├── SKILL.md                          # Antigravity skill instructions & workflow
├── install.sh                        # One-line skill installer (global or workspace)
├── requirements.txt                  # Python dependencies
├── assets/
│   └── README.md                     # Instructions for optional default_bgm.mp3
├── references/
│   └── style_guide.md                # Visual grammar, palette, safe zones, scene catalog
├── scripts/
│   ├── renderer.html                 # Minimalist 9:16 & multi-aspect Canvas engine
│   ├── motion.js                     # Animated 9:16 scenes and synchronized subtitles
│   ├── motion_audio.py               # Speech timing, effects and music mixing
│   ├── story_renderer.html           # 10-scene widescreen cinema story engine
│   ├── voiceover.py                  # 20-language smooth neural TTS & sidechain ducking
│   ├── synth_audio.py                # Royalty-free indie & melancholic lo-fi synth
│   └── generate_reel.py              # Parallel multi-worker CLI video generator
└── examples/
    ├── the_sound_you_missed.json     # Attention challenge
    ├── coffee_next_week.json         # Conversation and perspective
    ├── three_notes_from_home.json    # Music and autobiographical memory
    ├── fidgeting_creativity.json     # 56s minimalist psychology explainer storyboard
    └── why_men_cry_less.json         # 60s widescreen cinema story storyboard
```

---

## License

MIT License — see [LICENSE](./LICENSE).
