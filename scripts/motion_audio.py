"""Word-timed narration, diegetic cues and music for vertical motion storyboards."""

import asyncio
import math
import os
from pathlib import Path
import subprocess
import wave

import edge_tts
import edge_tts.communicate
import numpy as np

from voiceover import get_scene_narration

RATE = 44100
LEAD_IN = 0.12


def samples(path: Path, channels: int) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-ar", str(RATE),
        "-ac", str(channels), "-f", "f32le", "-",
    ])
    return np.frombuffer(raw, dtype="<f4").reshape(-1, channels)


async def narrate(text, path, voice, rate, pitch):
    # Edge TTS bundles certifi. Also honor the system trust store on proxied hosts.
    proxy = os.getenv("HTTPS_PROXY") or os.getenv("https_proxy")
    if proxy and hasattr(edge_tts.communicate, "SSL_CTX"):
        edge_tts.communicate.SSL_CTX.load_default_certs()
    speech = edge_tts.Communicate(
        text, voice, rate=rate, pitch=pitch, boundary="WordBoundary",
        proxy=proxy,
    )
    words = []
    with path.open("wb") as audio:
        async for part in speech.stream():
            if part["type"] == "audio":
                audio.write(part["data"])
            elif part["type"] == "WordBoundary":
                words.append({
                    "at": part["offset"] / 10_000_000 + LEAD_IN,
                    "word": part["text"],
                })
    # Restore punctuation only when tokens line up with speech boundaries.
    tokens = text.split()
    if len(tokens) == len(words):
        for word, token in zip(words, tokens):
            word["word"] = token
    return words


def prepare_narration(scenes, folder, voice, rate, pitch, fps, remux):
    """Resolve timings before splitting frames between rendering workers."""
    clips = []
    for index, scene in enumerate(scenes):
        text = get_scene_narration(scene)
        duration = float(scene.get("duration", 4.5))
        if duration <= 0:
            raise ValueError(f"Scene {index + 1} needs a positive duration")
        words = []
        clip = None
        if voice and text:
            path = folder / f"voice-{index}.mp3"
            words = asyncio.run(narrate(text, path, voice, rate, pitch))
            clip = samples(path, 1)
            seconds = len(clip) / RATE
            if remux and seconds + LEAD_IN > duration:
                raise ValueError(f"Scene {index + 1} narration outlasts the video. Render again without --remux-video.")
            if not remux:
                tail = max(LEAD_IN, float(scene.get("tail", 0.42)))
                duration = max(duration, math.ceil((seconds + tail) * fps) / fps)
            print(f"  [VO scene {index + 1:02}] {seconds:.2f}s in {duration:.2f}s", flush=True)
        if not words:
            tokens = text.split()
            words = [{"word": token, "at": i * duration / len(tokens)}
                     for i, token in enumerate(tokens)]
        scene["duration"] = duration
        scene["words"] = words
        clips.append(clip)
    return clips


def tone(frequency, volume, seconds):
    t = np.arange(int(RATE * seconds)) / RATE
    phase = 2 * np.pi * frequency * t
    envelope = np.minimum(1, t / .007) * np.exp(-5 * t / seconds)
    return volume * (np.sin(phase) + .28 * np.sin(2 * phase)) * envelope


# Duration, gain and pitch. Slides and pencil strokes use filtered noise.
EFFECTS = {
    "pencil": (.22, .031, None), "slide": (.31, .043, None),
    "pop": (.13, .057, 430), "bell": (.50, .046, 660),
    "tap": (.10, .037, 285), "clink": (.28, .033, 1550),
    "send": (.28, .052, 560),
}


def effect_samples(name, rng):
    if name == "chime":
        return tone(1030, .088, .48)
    if name == "tone":
        return tone(760, .05, .30)
    if name == "melody":
        notes = np.zeros(round(1.67 * RATE))
        for index, frequency in enumerate((440, 554.37, 659.25)):
            start = round(index * .31 * RATE)
            note = tone(frequency, .052, 1.05)
            notes[start:start + len(note)] += note
        return notes
    if name not in EFFECTS:
        raise ValueError(f"Unknown motion effect: {name}")
    length, gain, frequency = EFFECTS[name]
    t = np.arange(round(RATE * length)) / RATE
    noise = rng.normal(size=len(t))
    if name == "pencil":
        signal = (noise - np.roll(noise, 1)) * .42
    elif name == "slide":
        signal = noise * .48 + .24 * np.sin(2 * np.pi * (110 * t + 900 * t**2))
    else:
        sweep = 1400 if name == "send" else -frequency / 2
        signal = np.sin(2 * np.pi * (frequency * t + sweep * t**2))
        signal += .29 * np.sin(2 * np.pi * frequency * 2.12 * t) + .13 * noise
    if frequency is None:
        envelope = np.sin(np.pi * t / length) ** 2
    else:
        envelope = np.minimum(1, t / .008) * np.exp(-t / (length / 3.5))
    return .71 * gain * signal * envelope


def mix_motion(scenes, clips, music, out_path, gain_db, seed, muted):
    length = round(sum(scene["duration"] for scene in scenes) * RATE)
    mix = np.zeros((length, 2), dtype=np.float32)
    if music:
        bed = samples(music, 2)[:length]
        rms = max(float(np.sqrt(np.mean(bed**2))), 1e-6)
        mix[:len(bed)] = bed * (.030 / rms) * 10 ** ((gain_db + 11) / 20)

    rng = np.random.default_rng(seed)
    cursor = 0.0
    for scene, clip in zip(scenes, clips, strict=True):
        start = round(cursor * RATE)
        cursor += scene["duration"]
        segment = mix[start:round(cursor * RATE)]
        segment *= float(scene.get("music_level", 1))
        if clip is not None:
            begin = round(LEAD_IN * RATE)
            end = begin + len(clip)
            segment[begin-3000:begin] *= np.linspace(1, .56, 3000)[:, None]
            segment[begin:end] *= .56
            release = segment[end:end+6500]
            release *= np.linspace(.56, 1, len(release))[:, None]
            rms = max(float(np.sqrt(np.mean(clip**2))), .045)
            segment[begin:end] += np.tanh(clip * (.135 / rms))
        if not muted:
            for cue in scene.get("effects", []):
                at = float(cue["at"])
                if at < 0:
                    at += scene["duration"]
                first = round(at * RATE)
                if not 0 <= first < len(segment):
                    raise ValueError(f"Effect outside scene {scene.get('headline')}: {cue}")
                effect = effect_samples(cue["name"], rng)[:len(segment)-first]
                segment[first:first+len(effect)] += effect[:, None]

    intro, ending = mix[:750], mix[-30000:]
    intro *= np.linspace(0, 1, len(intro))[:, None]
    ending *= np.linspace(1, 0, len(ending))[:, None]
    with wave.open(str(out_path), "wb") as output:
        output.setparams((2, 2, RATE, length, "NONE", "not compressed"))
        output.writeframes((np.clip(mix, -.93, .93) * 32767).astype("<i2").tobytes())
    return out_path
