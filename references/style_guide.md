# Dark-Mode Minimalist Psychology Explainer Style Guide

This guide codifies the visual language, color palette, safe zones, pacing, narrative structure, and audio strategy for faceless dark-mode minimalist psychology explainer videos.

---

## 1. Color Palette (High-Contrast Dark Monochrome)

| Token | Hex | Usage |
| :--- | :--- | :--- |
| `bg_outer` | `#060608` | Outer vignette edge / letterbox margin |
| `bg_base` | `#0B0B0F` | Primary canvas backdrop |
| `bg_spotlight` | `#1C1C24` | Soft radial ambient glow behind active character/diagram |
| `figure_dim` | `#6E6E78` | Background / crowd characters & inactive props |
| `figure_base` | `#AEAEB8` | Standard minimalist character fill (head, torso, limbs) |
| `figure_highlight` | `#F4F4FA` | Active protagonist, glowing brain silhouette, focal highlights |
| `face_detail` | `#14141A` | Minimalist dot eyes & neutral/subtle expression mouth |
| `prop_stroke` | `#7A7A86` | Chairs, desks, monitor frames, subtle floor lines |
| `accent_glow` | `rgba(255,255,255,0.28)` | Soft radial aura around glowing mind / active neurons |
| `text_primary` | `#FFFFFF` | Bold condensed uppercase scene headline |
| `text_secondary` | `#B8B8C4` | Supporting bottom narrative caption |
| `text_muted` | `#6C6C78` | Watermark `@handle` and subtle labels |

---

## 2. Canvas & Instagram Reels Safe Zones

### Native `9:16` Vertical (`1080 × 1920`, 30 fps) — Default
- **Top UI Clearance**: `y = 0..210px` (keep free except subtle `3px` progress bar at `y = 16px`).
- **Headline Zone**: `y = 240..470px`, centered, horizontal margins `90px` left/right.
- **Primary Visual Stage**: `y = 500..1240px`, centered horizontally (`x = 540px`).
- **Narrative Sub-Caption Zone**: `y = 1280..1460px`, centered, max 2–3 crisp lines.
- **Watermark / Handle**: `y = 1500px`, subtle centered `@handle` (`opacity 0.55`).
- **Bottom & Right Instagram UI Clearance**: `y = 1540..1920px` and `x = 940..1080px` kept clear of critical text.

### Letterboxed `16:9-in-9:16` (`1080 × 1920`)
- Renders a `1080 × 608` (`16:9`) dark stage centered vertically inside a seamless `#060608` vertical frame, matching the exact TikTok framing style.

---

## 3. Typography Rules

- **Primary Headline**: Bold condensed uppercase sans-serif (`Bebas Neue`, `Oswald`, `Liberation Sans Narrow`, or condensed system fallback), `88–104px`, `letter-spacing: 2–3px`, all caps, 2–5 punchy words per line (max 2 lines).
- **Sub-Caption**: Clean geometric sans-serif (`Roboto`, `Liberation Sans`, `DejaVu Sans`), `36–40px`, regular/medium weight, wrapped to ≤36 characters per line, optional `*emphasis*` words highlighted in pure white `#FFFFFF`.
- **No Clutter**: Never cram paragraphs onto screen. Each 3.5–5.5 second scene delivers **one** sharp visual beat + **one** concise thought.

---

## 4. Character & Iconography Language

- **Minimalist Geometric Figure**:
  - Round circular head (`r = 32–44px`), two tiny dark dot eyes (`r = 3.5px`), small clean mouth stroke, natural periodic blink (~3.2s cadence).
  - Smooth rounded trapezoid torso with subtle neck gap.
  - Articulated rounded-cap limbs (`stroke-linecap: round`) supporting looping micro-animations (leg bounce, finger tap, pen spin, breathing bob, head tilt).
- **Signature Neural Brain Silhouette**:
  - Side-profile head silhouette filled with an interconnected graph of nodes and synaptic pathways that pulse with traveling white light signals (or stay dim/locked when illustrating mental stagnation).

---

## 5. Supported `scene_type` Catalog

| `scene_type` | Description & Key `props` |
| :--- | :--- |
| `spotlight_seated` | Single character seated in a minimalist chair under a dramatic radial spotlight. Props: `pose` (`idle`, `bounce_leg`, `thinking`, `calm_aura`), `glow` (`true/false`). |
| `desk_fidget` | Seated character at a minimalist desk with softly glowing monitor. Props: `action` (`bounce_leg`, `tap_fingers`, `spin_pen`, `all`). |
| `crowd_row` | Row of 5 seated identical gray figures in minimalist chairs; `highlight_index` (default `2`) glows white and subtly moves while others sit rigid. |
| `brain_network` | Large glowing side-profile head silhouette with animated neural graph. Props: `mode` (`intro`, `dim_locked`, `active_firing`), `motion_ripples` (`true/false`). |
| `idea_sparks` | Glowing neural head/figure radiating branching pathways and sparkling solution nodes. Props: `intensity` (`0.5–1.5`). |
| `dual_meters` | Minimalist monochrome cognitive meters comparing stable vs. rising traits. Props: `bars`: `[{"label": "ATTENTION", "from": 0.78, "to": 0.80}, ...]`. |
| `split_compare` | Two-panel contrast (top/bottom in 9:16, left/right in 16:9). Props: `left_label`, `right_label`, `left_state` (`still`), `right_state` (`moving`). |
| `outro_cta` | Branded closing card with glowing neural head emblem, bold title, follow subtitle, and `@handle`. Props: `handle`, `cta_line`. |

---

## 6. Narrative Arc & Pacing (50–58 Seconds)

1. **Hook (0–9s, 2 scenes)**: Name a hyper-relatable unconscious habit (*"Why do you constantly bounce your leg?"*).
2. **Everyday Proof (9–19s, 2 scenes)**: Show extra relatable examples + social misconception (*"Most people call it restlessness"*).
3. **Psychological Twist (19–36s, 3 scenes)**: Zoom into the brain — explain *why* the habit happens cognitively.
4. **Research Takeaway (36–47s, 2–3 scenes)**: Show the positive/surprising effect visually (sparks, meters, contrast).
5. **Memorable Closing Line + CTA (47–56s, 2 scenes)**: One quotable truth + branded outro (`Follow @handle`).

---

## 7. Audio Strategy

- Use narration by default. With `--no-voice`, let the visual timing and music carry the mood.
- **Mode 1 (`--music synth`)**: Royalty-free procedural dreamy lo-fi bedroom-indie guitar/keys track (`96 BPM`, warm Dmaj7 → Bm7 → Gmaj7 → A6 loop) evoking the nostalgic feel of *Lucky Number 3 / Meant To Be*.
- **Mode 2 (`--audio <file>`)**: Mixes any local licensed `.mp3`/`.wav` track with automatic trim/loop, fade-in/out, and loudness normalization.
- **Mode 3 (`--music silent`)**: Exports silent audio track timed to `56s` so you can attach the official trending sound directly inside Instagram Reels / TikTok Audio Library.

---

## 8. Companion Caption & Hashtag Template

```text
[Opening relatable question hook?]

[1–2 sentences reframing the habit with psychological insight.]
[1 sentence citing what cognitive research suggests.]

[1 short, quotable closing punchline.]

Follow @[handle] for more insights into how people think.

#[topic_tag1] #cognitivepsychology #[topic_tag2] #brainbehavior #psychologyfacts
```

## Motion storyboards

Use `"motion": true`, `"aspect": "9:16"` and `"renderer": "renderer.html"`.
Each scene has a short `headline`, a spoken `narration`, a minimum `duration`
in seconds and a `scene_type`. For the three families below, pick an action
by name. You can rearrange the actions and mix them with the original
vertical scenes. Match the visuals to the subject. Add a new drawing routine
in `scripts/motion.js` when the action needs a different setting or prop.

| Scene type | Available values for `props.action` |
| --- | --- |
| `attention` | `search`, `reveal`, `chime`, `call`, `answer`, `listening`, `compare`, `harder`, `magnify`, `wave`, `notice`, `replay` |
| `conversation` | `doubt`, `delight`, `split`, `perspectives`, `interview`, `guess`, `reply`, `rewind`, `stumble`, `listen`, `draft`, `invite` |
| `memory` | `sink`, `kitchen`, `dance`, `photo`, `recall`, `diary`, `ride`, `mixed`, `nostalgia`, `return`, `player`, `share` |

```json
{
  "scene_type": "conversation",
  "props": {"action": "doubt", "labels": {"DID I RAMBLE?": "WAS I TOO QUIET?"}},
  "headline": "Walking home",
  "narration": "On your way home, you wonder if you said enough.",
  "duration": 4.5,
  "effects": [{"name": "slide", "at": 0.13}]
}
```

- Use `props.labels` to replace the exact English text in a drawing, including speech bubbles and phone messages. Translate these along with the headlines and narration. Set scene `accent` to true for an amber headline.
- The generator reads Edge TTS word boundaries and extends short scenes to fit the recorded line. Set `tail` for extra time after speech (default 0.42 seconds including lead-in). With `--no-voice`, subtitle timing is estimated from the text and duration. The examples use storyboard `voice_rate` of `+6%`. The CLI's `--voice-rate` takes precedence.
- Optional scene `effects` support `pencil`, `slide`, `pop`, `bell`, `tap`, `clink`, `send`, `tone`, `chime` and `melody`. Set `at` in seconds from the scene start, or use a negative value to count back from its end. Leave space for the sound to finish within the scene. Use the same `chime` for both plays of the listening challenge.
- Set scene `music_level` to a multiplier such as 0.17 under a quiet sound. Storyboard `music_offset` selects the start in seconds of the default track. The voice ducks the background automatically. The `none` and `silent` music modes also mute the effects when no custom track is supplied.
- Keep 9:16 action between the headline and subtitles. Animate on the 540 × 960 design grid at double resolution. Put the key gesture near the center and keep important text clear of platform controls. A change of pose or focus should carry the viewer into the next shot.
