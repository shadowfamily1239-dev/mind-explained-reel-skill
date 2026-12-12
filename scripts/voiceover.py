#!/usr/bin/env python3
"""
Neural Voiceover Synthesizer & Smooth Sidechain-Ducked Audio Mixer
for dark-mode minimalist psychology explainer videos.

Uses Microsoft Edge Neural TTS (default: en-US-AvaNeural) at native untouched
prosody (rate=+0%, pitch=+0Hz) with zero time-stretching or harsh silence
chopping so the narration sounds silky-smooth, warm, and natural.
"""

import asyncio
import re
import subprocess
import tempfile
from pathlib import Path

import edge_tts


DEFAULT_VOICE = "en-US-AvaNeural"
DEFAULT_RATE = "+0%"
DEFAULT_PITCH = "+0Hz"

# Curated smooth Edge Neural TTS voice presets by language code
LANGUAGE_VOICES = {
    "en":    {"female": "en-US-AvaNeural",       "male": "en-US-AndrewNeural",   "name": "English (US)"},
    "en-gb": {"female": "en-GB-SoniaNeural",     "male": "en-GB-RyanNeural",     "name": "English (UK)"},
    "hi":    {"female": "hi-IN-SwaraNeural",     "male": "hi-IN-MadhurNeural",   "name": "Hindi"},
    "es":    {"female": "es-ES-ElviraNeural",    "male": "es-ES-AlvaroNeural",   "name": "Spanish (Spain)"},
    "es-mx": {"female": "es-MX-DaliaNeural",     "male": "es-MX-JorgeNeural",    "name": "Spanish (Mexico)"},
    "fr":    {"female": "fr-FR-DeniseNeural",    "male": "fr-FR-HenriNeural",    "name": "French"},
    "de":    {"female": "de-DE-KatjaNeural",     "male": "de-DE-ConradNeural",   "name": "German"},
    "pt":    {"female": "pt-BR-FranciscaNeural", "male": "pt-BR-AntonioNeural",  "name": "Portuguese (Brazil)"},
    "ar":    {"female": "ar-SA-ZariyahNeural",   "male": "ar-SA-HamedNeural",    "name": "Arabic"},
    "ja":    {"female": "ja-JP-NanamiNeural",    "male": "ja-JP-KeitaNeural",    "name": "Japanese"},
    "ko":    {"female": "ko-KR-SunHiNeural",     "male": "ko-KR-InJoonNeural",   "name": "Korean"},
    "zh":    {"female": "zh-CN-XiaoxiaoNeural",  "male": "zh-CN-YunxiNeural",    "name": "Chinese (Mandarin)"},
    "id":    {"female": "id-ID-GadisNeural",     "male": "id-ID-ArdiNeural",     "name": "Indonesian"},
    "tr":    {"female": "tr-TR-EmelNeural",      "male": "tr-TR-AhmetNeural",    "name": "Turkish"},
    "ru":    {"female": "ru-RU-SvetlanaNeural",  "male": "ru-RU-DmitryNeural",   "name": "Russian"},
    "it":    {"female": "it-IT-ElsaNeural",      "male": "it-IT-DiegoNeural",    "name": "Italian"},
    "ur":    {"female": "ur-PK-UzmaNeural",      "male": "ur-PK-AsadNeural",     "name": "Urdu"},
    "bn":    {"female": "bn-IN-TanishaaNeural",  "male": "bn-IN-BashkarNeural",  "name": "Bengali"},
    "ta":    {"female": "ta-IN-PallaviNeural",   "male": "ta-IN-ValluvarNeural", "name": "Tamil"},
    "te":    {"female": "te-IN-ShrutiNeural",    "male": "te-IN-MohanNeural",    "name": "Telugu"},
}


def resolve_voice(
    language: str | None = None,
    gender: str = "female",
    explicit_voice: str | None = None,
) -> str:
    """Resolve an Edge Neural TTS voice name from explicit voice or language+gender."""
    if explicit_voice:
        return explicit_voice
    lang_key = (language or "en").strip().lower().replace("_", "-")
    if lang_key in LANGUAGE_VOICES:
        entry = LANGUAGE_VOICES[lang_key]
        return entry.get(gender.lower(), entry["female"])
    # Match by primary language prefix (e.g., 'hi-in' -> 'hi')
    prefix = lang_key.split("-")[0]
    if prefix in LANGUAGE_VOICES:
        entry = LANGUAGE_VOICES[prefix]
        return entry.get(gender.lower(), entry["female"])
    return DEFAULT_VOICE


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def clean_text_for_tts(text: str) -> str:
    text = text.replace("*", "").replace("...", ", ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def get_scene_narration(scene: dict) -> str:
    if scene.get("narration") is not None:
        return clean_text_for_tts(str(scene["narration"]))
    if scene.get("scene_type") == "outro_cta":
        props = scene.get("props", {})
        return clean_text_for_tts(props.get("cta_line", "Follow to understand how people think."))
    parts = []
    if scene.get("headline"):
        parts.append(scene["headline"].strip().capitalize())
    if scene.get("caption"):
        parts.append(scene["caption"].strip())
    return clean_text_for_tts(". ".join(parts))


async def _synth_clip_async(text: str, out_mp3: Path, voice: str, rate: str, pitch: str):
    kwargs = {"text": text, "voice": voice}
    if rate and rate != "+0%":
        kwargs["rate"] = rate
    if pitch and pitch != "+0Hz":
        kwargs["pitch"] = pitch
    comm = edge_tts.Communicate(**kwargs)
    await comm.save(str(out_mp3))


def synthesize_storyboard_voiceover(
    storyboard: dict,
    out_wav: Path,
    voice: str = DEFAULT_VOICE,
    rate: str = DEFAULT_RATE,
    pitch: str = DEFAULT_PITCH,
    lead_in_sec: float = 0.18,
) -> Path:
    """
    Generate a single full-length stereo 44.1kHz WAV voiceover track aligned
    smoothly to each scene's timing without pitch-shift or atempo distortion.
    """
    scenes = storyboard.get("scenes", [])
    total_duration = sum(float(s.get("duration", 4.5)) for s in scenes)

    with tempfile.TemporaryDirectory(prefix="mind_vo_") as td:
        tmp = Path(td)
        placed_clips: list[tuple[Path, float]] = []

        cursor = 0.0
        prev_end = 0.0
        for idx, sc in enumerate(scenes):
            scene_dur = float(sc.get("duration", 4.5))
            text = get_scene_narration(sc)
            if text:
                raw_mp3 = tmp / f"vo_{idx:02d}_raw.mp3"
                clean_wav = tmp / f"vo_{idx:02d}.wav"
                asyncio.run(_synth_clip_async(text, raw_mp3, voice, rate, pitch))

                clip_dur = probe_duration(raw_mp3)
                fade_out_st = max(0.0, clip_dur - 0.045)

                # Clean, transparent broadcast warmth: no atempo, no harsh chop
                af = (
                    f"highpass=f=70,"
                    f"acompressor=threshold=-20dB:ratio=2.0:attack=20:release=240:makeup=2dB,"
                    f"volume=3.5dB,"
                    f"afade=t=in:st=0:d=0.015,"
                    f"afade=t=out:st={fade_out_st:.3f}:d=0.045,"
                    f"alimiter=limit=0.90"
                )
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                        "-i", str(raw_mp3),
                        "-af", af,
                        "-ar", "44100", "-ac", "2",
                        str(clean_wav),
                    ],
                    check=True,
                )

                # Place at scene start + lead_in, ensuring natural breathing gap after previous line
                start_t = max(cursor + lead_in_sec, prev_end + 0.16)
                end_t = start_t + clip_dur
                prev_end = end_t
                print(
                    f"  [VO scene {idx+1:02d}] @{start_t:5.2f}s–{end_t:5.2f}s "
                    f"(clip {clip_dur:.2f}s / scene {scene_dur:.1f}s): {text[:64]}",
                    flush=True,
                )
                placed_clips.append((clean_wav, start_t))

            cursor += scene_dur

        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "lavfi", "-t", f"{total_duration:.3f}",
            "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
        ]
        for clip_path, _ in placed_clips:
            cmd += ["-i", str(clip_path)]

        filter_parts = []
        mix_inputs = ["[0:a]"]
        for i, (_, start_sec) in enumerate(placed_clips, start=1):
            delay_ms = int(round(start_sec * 1000))
            filter_parts.append(f"[{i}:a]adelay={delay_ms}|{delay_ms}[v{i}]")
            mix_inputs.append(f"[v{i}]")

        n_inputs = len(mix_inputs)
        filter_parts.append(
            f"{''.join(mix_inputs)}amix=inputs={n_inputs}:duration=first:normalize=0,"
            f"alimiter=limit=0.92[vo_out]"
        )

        cmd += [
            "-filter_complex", ";".join(filter_parts),
            "-map", "[vo_out]",
            "-t", f"{total_duration:.3f}",
            "-ar", "44100", "-ac", "2",
            str(out_wav),
        ]
        subprocess.run(cmd, check=True)

    return out_wav


def mix_voice_and_music(
    voice_wav: Path,
    music_wav: Path,
    out_wav: Path,
    duration: float,
    music_gain_db: float = -11.0,
) -> Path:
    """
    Mix neural voiceover on top of background music using silky, slow-release
    sidechain compression so the music never pumps abruptly.
    """
    fc = (
        f"[0:a]asplit=2[vo_main][vo_sc];"
        f"[1:a]volume={music_gain_db}dB[mus_base];"
        f"[mus_base][vo_sc]sidechaincompress="
        f"threshold=0.025:ratio=3.8:attack=50:release=550:makeup=1[mus_ducked];"
        f"[vo_main][mus_ducked]amix=inputs=2:duration=first:normalize=0,"
        f"alimiter=limit=0.92[mix]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(voice_wav),
            "-i", str(music_wav),
            "-filter_complex", fc,
            "-map", "[mix]",
            "-t", f"{duration:.3f}",
            "-ar", "44100", "-ac", "2",
            str(out_wav),
        ],
        check=True,
    )
    return out_wav
