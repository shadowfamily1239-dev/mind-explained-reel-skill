#!/usr/bin/env python3
"""
CLI Video Generator for Dark-Mode Minimalist Psychology Explainer Reels & Shorts.

Renders a storyboard JSON deterministically frame-by-frame via parallel
Playwright headless Chromium workers + renderer.html (fast single-trip
canvas.toDataURL capture), optionally generates per-scene neural voiceover
(edge-tts) with smooth sidechain-ducked background music (royalty-free lo-fi
indie synth, user-supplied track via --audio, or voice-only/silent for native
Instagram Reels audio pairing), and encodes an Instagram-ready MP4.
"""

import argparse
import base64
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_BGM_PATH = SCRIPT_DIR.parent / "assets" / "default_bgm.mp3"
DEFAULT_BGM_DRIVE_ID = "1hDJCSxBoha6Hae1cOR54HPHd3A1IfWY-"
DEFAULT_BGM_DRIVE_URL = f"https://drive.google.com/file/d/{DEFAULT_BGM_DRIVE_ID}/view?usp=drivesdk"
sys.path.insert(0, str(SCRIPT_DIR))
from motion_audio import mix_motion, prepare_narration  # noqa: E402
from synth_audio import (  # noqa: E402
    generate_lofi_indie_track,
    generate_melancholic_ambient_track,
    save_wav,
)
from voiceover import (  # noqa: E402
    DEFAULT_PITCH,
    DEFAULT_RATE,
    DEFAULT_VOICE,
    LANGUAGE_VOICES,
    mix_voice_and_music,
    resolve_voice,
    synthesize_storyboard_voiceover,
)


ASPECT_DIMS = {
    "9:16": (1080, 1920),
    "16:9-in-9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "4:5": (1080, 1350),
    "1:1": (1080, 1080),
}


def compute_total_duration(storyboard: dict) -> float:
    return sum(float(s.get("duration", 4.5)) for s in storyboard.get("scenes", []))


def ensure_default_bgm() -> Path | None:
    """Return local default_bgm.mp3, fetching the permanent Drive BGM if missing."""
    if DEFAULT_BGM_PATH.exists() and DEFAULT_BGM_PATH.stat().st_size > 1024:
        return DEFAULT_BGM_PATH

    skill_bgm = Path.home() / ".gemini" / "skills" / "mind-explained-reel" / "assets" / "default_bgm.mp3"
    if skill_bgm.exists() and skill_bgm.stat().st_size > 1024:
        DEFAULT_BGM_PATH.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(skill_bgm, DEFAULT_BGM_PATH)
        return DEFAULT_BGM_PATH

    gdrive_bin = shutil.which("gdrive")
    if not gdrive_bin:
        candidate = Path("/opt/antigravity/bin/gdrive")
        if candidate.exists():
            gdrive_bin = str(candidate)

    if gdrive_bin and DEFAULT_BGM_DRIVE_ID:
        DEFAULT_BGM_PATH.parent.mkdir(parents=True, exist_ok=True)
        tmp_dl = DEFAULT_BGM_PATH.with_suffix(".mp3.tmp")
        try:
            print(
                f"Downloading permanent default BGM from Google Drive ({DEFAULT_BGM_DRIVE_ID})...",
                flush=True,
            )
            subprocess.run(
                [gdrive_bin, "readonly", "download", DEFAULT_BGM_DRIVE_ID, "--out", str(tmp_dl)],
                check=True,
            )
            if tmp_dl.exists() and tmp_dl.stat().st_size > 1024:
                os.replace(tmp_dl, DEFAULT_BGM_PATH)
                return DEFAULT_BGM_PATH
        except Exception as exc:
            print(f"Warning: could not download default BGM from Drive ({exc}); falling back to synth.", flush=True)
            if tmp_dl.exists():
                tmp_dl.unlink(missing_ok=True)

    return None


def prepare_music_wav(
    mode: str,
    custom_audio: str | None,
    duration: float,
    bpm: float,
    seed: int,
    tmp_dir: Path,
    mood: str = "indie",
    offset: float = 0,
) -> Path | None:
    """Return path to a prepared music WAV file, or None when no music bed is requested."""
    if mode in ("silent", "none") and not custom_audio:
        return None

    # Resolve explicit --audio or permanent default_bgm.mp3 when mode == 'default'
    audio_src: Path | None = None
    if custom_audio:
        audio_src = Path(custom_audio).expanduser().resolve()
        if not audio_src.exists():
            raise FileNotFoundError(f"Custom audio file not found: {audio_src}")
    elif mode == "default":
        audio_src = ensure_default_bgm()

    if audio_src is not None:
        print(f"Using background music track: {audio_src}", flush=True)
        wav_out = tmp_dir / "bgm_track.wav"
        fade_out_start = max(0.0, duration - 2.4)
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-stream_loop", "-1", "-i", str(audio_src),
            *(["-ss", str(offset)] if offset else []),
            "-t", f"{duration:.3f}",
            "-af", (
                f"loudnorm=I=-16:TP=-1.5:LRA=11,"
                f"afade=t=in:st=0:d=0.6,"
                f"afade=t=out:st={fade_out_start:.3f}:d=2.4"
            ),
            "-ar", "44100", "-ac", "2",
            str(wav_out),
        ]
        subprocess.run(cmd, check=True)
        return wav_out

    if mode in ("synth", "default"):
        wav_out = tmp_dir / "synth_lofi.wav"
        if mood == "melancholic":
            audio = generate_melancholic_ambient_track(duration_sec=duration, bpm=bpm, seed=seed)
        else:
            audio = generate_lofi_indie_track(duration_sec=duration, bpm=bpm, seed=seed)
        save_wav(audio, str(wav_out))
        return wav_out

    raise ValueError(f"Unsupported music mode: {mode}")


def build_final_audio_wav(
    storyboard: dict,
    duration: float,
    music: str,
    custom_audio: str | None,
    bpm: float,
    seed: int,
    voice: str | None,
    voice_rate: str,
    voice_pitch: str,
    music_gain_db: float,
    tmp_dir: Path,
    mood: str = "indie",
) -> Path | None:
    """Build combined audio track (voice + ducked music, voice-only, music-only, or None)."""
    music_wav = prepare_music_wav(music, custom_audio, duration, bpm, seed, tmp_dir, mood=mood)

    voice_wav = None
    if voice:
        print(f"Synthesizing neural voiceover ({voice})...", flush=True)
        voice_wav = tmp_dir / "voiceover.wav"
        synthesize_storyboard_voiceover(
            storyboard=storyboard,
            out_wav=voice_wav,
            voice=voice,
            rate=voice_rate,
            pitch=voice_pitch,
        )

    if voice_wav and music_wav:
        mixed_wav = tmp_dir / "mixed_audio.wav"
        mix_voice_and_music(
            voice_wav=voice_wav,
            music_wav=music_wav,
            out_wav=mixed_wav,
            duration=duration,
            music_gain_db=music_gain_db,
        )
        return mixed_wav
    if voice_wav:
        return voice_wav
    if music_wav:
        return music_wav
    return None


def _render_segment_worker(job: dict) -> str:
    """Render a contiguous frame range [start_frame, end_frame) to an MP4 video-only segment."""
    worker_id = job["worker_id"]
    start_frame = job["start_frame"]
    end_frame = job["end_frame"]
    fps = job["fps"]
    width = job["width"]
    height = job["height"]
    aspect = job["aspect"]
    storyboard = job["storyboard"]
    renderer_url = job["renderer_url"]
    seg_path = Path(job["seg_path"])
    preview_map: dict[int, str] = job["preview_map"]
    preview_dir = Path(job["preview_dir"]) if job["preview_dir"] else None
    crf = job["crf"]

    ffmpeg_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(fps), "-i", "-",
        "-vf", "scale=in_range=full:out_range=limited:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:v", "libx264", "-preset", "fast", "-crf", str(crf),
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-level:v", "4.1",
        str(seg_path),
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    t0 = time.time()
    n_seg = end_frame - start_frame
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
            page.goto(renderer_url, wait_until="load")
            page.evaluate("() => document.fonts.ready")
            page.evaluate(
                "([w, h, asp, sb]) => { window.configureCanvas(w, h, asp); window.loadStoryboard(sb); }",
                [width, height, aspect, storyboard],
            )

            for idx, frame_idx in enumerate(range(start_frame, end_frame)):
                t_sec = frame_idx / fps
                data_url = page.evaluate(
                    '(t) => { window.renderAt(t); return document.getElementById("stage").toDataURL("image/jpeg", 0.96); }',
                    t_sec,
                )
                jpg_bytes = base64.b64decode(data_url.split(",", 1)[1])
                proc.stdin.write(jpg_bytes)

                if preview_dir and frame_idx in preview_map:
                    png_url = page.evaluate('() => document.getElementById("stage").toDataURL("image/png")')
                    png_bytes = base64.b64decode(png_url.split(",", 1)[1])
                    (preview_dir / preview_map[frame_idx]).write_bytes(png_bytes)

                if (idx + 1) % 150 == 0 or idx == n_seg - 1:
                    elapsed = time.time() - t0
                    fps_eff = (idx + 1) / max(elapsed, 0.001)
                    print(
                        f"  [worker {worker_id}] {idx + 1}/{n_seg} frames ({fps_eff:.1f} fps)",
                        flush=True,
                    )

            browser.close()
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg worker {worker_id} exited with code {ret}")

    return str(seg_path)


def render_video(
    storyboard_path: Path,
    output_path: Path,
    aspect: str | None = None,
    fps: int = 30,
    music: str = "default",
    custom_audio: str | None = None,
    bpm: float | None = None,
    mood: str | None = None,
    seed: int = 42,
    language: str | None = None,
    voice_gender: str = "female",
    voice: str | None = None,
    no_voice: bool = False,
    voice_rate: str | None = None,
    voice_pitch: str = DEFAULT_PITCH,
    music_gain_db: float = -11.0,
    preview_frames_dir: Path | None = None,
    caption_out: Path | None = None,
    crf: int = 18,
    workers: int = 0,
    remux_video: Path | None = None,
    renderer_name: str | None = None,
    description_out: Path | None = None,
):
    storyboard = json.loads(storyboard_path.read_text(encoding="utf-8"))
    scenes = storyboard.get("scenes", [])
    if not scenes:
        raise ValueError("Storyboard has no scenes.")

    resolved_aspect = aspect or storyboard.get("aspect") or "9:16"
    if resolved_aspect not in ASPECT_DIMS:
        raise ValueError(f"Unsupported aspect ratio '{resolved_aspect}'. Choose from: {list(ASPECT_DIMS.keys())}")
    resolved_lang = language or storyboard.get("language") or "en"
    resolved_voice = None if no_voice else resolve_voice(
        language=resolved_lang,
        gender=voice_gender,
        explicit_voice=voice or (None if language else storyboard.get("voice")),
    )

    width, height = ASPECT_DIMS[resolved_aspect]
    resolved_renderer = renderer_name or storyboard.get("renderer") or "renderer.html"
    motion = storyboard.get("motion", False) or any(
        scene.get("scene_type") in {"attention", "conversation", "memory"} for scene in scenes
    )
    if motion:
        storyboard["motion"] = True
        if resolved_aspect != "9:16" or resolved_renderer != "renderer.html":
            raise ValueError("Motion scenes require the 9:16 canvas and renderer.html")
    voice_rate = voice_rate or storyboard.get("voice_rate") or DEFAULT_RATE
    renderer_url = (SCRIPT_DIR / resolved_renderer).as_uri()
    resolved_mood = mood or storyboard.get("mood") or "indie"
    resolved_bpm = float(bpm if bpm is not None else storyboard.get("bpm", 96.0))
    num_workers = workers if workers > 0 else max(1, min(os.cpu_count() or 2, 4))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if preview_frames_dir:
        preview_frames_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.time()

    with tempfile.TemporaryDirectory(prefix="mind_reel_", dir=output_path.parent.resolve()) as td:
        tmp_dir = Path(td)
        if motion:
            clips = prepare_narration(
                scenes, tmp_dir, resolved_voice, voice_rate, voice_pitch, fps, remux_video
            )
        duration = compute_total_duration(storyboard)
        total_frames = int(round(duration * fps))
        if total_frames < 120:
            num_workers = 1

        if motion:
            background = prepare_music_wav(
                music, custom_audio, duration, resolved_bpm, seed, tmp_dir, resolved_mood,
                offset=0 if custom_audio else float(storyboard.get("music_offset", 0)),
            )
            final_audio_wav = mix_motion(
                scenes, clips, background, tmp_dir / "motion.wav", music_gain_db, seed,
                muted=music in ("none", "silent") and not custom_audio,
            )
        else:
            final_audio_wav = build_final_audio_wav(
                storyboard=storyboard,
                duration=duration,
                music=music,
                custom_audio=custom_audio,
                bpm=resolved_bpm,
                seed=seed,
                voice=resolved_voice,
                voice_rate=voice_rate,
                voice_pitch=voice_pitch,
                music_gain_db=music_gain_db,
                tmp_dir=tmp_dir,
                mood=resolved_mood,
            )

        if remux_video:
            print(f"Fast-remuxing new audio onto existing video stream {remux_video}...", flush=True)
            video_input_args = ["-i", str(remux_video)]
        else:
            preview_frame_map: dict[int, str] = {}
            if preview_frames_dir:
                cursor = 0.0
                for idx, sc in enumerate(scenes):
                    dur = float(sc.get("duration", 4.5))
                    mid_t = cursor + dur * 0.65
                    f_idx = min(total_frames - 1, max(0, int(round(mid_t * fps))))
                    safe_type = sc.get("scene_type", "scene")
                    preview_frame_map[f_idx] = f"scene_{idx+1:02d}_{safe_type}.png"
                    cursor += dur

            print(
                f"Rendering {total_frames} frames ({duration:.1f}s @ {fps}fps, {width}x{height}, "
                f"renderer={resolved_renderer}, aspect={resolved_aspect}, lang={resolved_lang}, "
                f"voice={resolved_voice or 'none'}, music={custom_audio or music}/{resolved_mood}, workers={num_workers})...",
                flush=True,
            )

            chunk = (total_frames + num_workers - 1) // num_workers
            jobs = []
            for w_idx in range(num_workers):
                s_f = w_idx * chunk
                e_f = min(total_frames, s_f + chunk)
                if s_f >= e_f:
                    continue
                seg_preview = {k: v for k, v in preview_frame_map.items() if s_f <= k < e_f}
                jobs.append({
                    "worker_id": w_idx + 1,
                    "start_frame": s_f,
                    "end_frame": e_f,
                    "fps": fps,
                    "width": width,
                    "height": height,
                    "aspect": resolved_aspect,
                    "storyboard": storyboard,
                    "renderer_url": renderer_url,
                    "seg_path": str(tmp_dir / f"seg_{w_idx:02d}.mp4"),
                    "preview_map": seg_preview,
                    "preview_dir": str(preview_frames_dir) if preview_frames_dir else None,
                    "crf": crf,
                })

            if len(jobs) == 1:
                seg_paths = [_render_segment_worker(jobs[0])]
            else:
                with concurrent.futures.ProcessPoolExecutor(max_workers=len(jobs)) as ex:
                    seg_paths = list(ex.map(_render_segment_worker, jobs))

            concat_file = tmp_dir / "concat.txt"
            concat_file.write_text(
                "".join(f"file '{p}'\n" for p in seg_paths),
                encoding="utf-8",
            )
            video_input_args = ["-f", "concat", "-safe", "0", "-i", str(concat_file)]

        # Avoid overwriting in-place when remux_video == output_path
        tmp_out = tmp_dir / "final_mux.mp4"
        mux_cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *video_input_args]
        if final_audio_wav is not None:
            mux_cmd += ["-i", str(final_audio_wav)]
        else:
            mux_cmd += [
                "-f", "lavfi", "-t", f"{duration:.3f}",
                "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            ]

        # Motion audio is already cut to the storyboard. With stream copy,
        # -shortest can discard the last reordered H.264 pictures at low FPS.
        mux_cmd += [
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
            "-movflags", "+faststart",
            *([] if motion and not remux_video else ["-shortest"]),
            str(tmp_out),
        ]
        subprocess.run(mux_cmd, check=True)
        os.replace(tmp_out, output_path)

    if caption_out and storyboard.get("caption_post"):
        caption_out.parent.mkdir(parents=True, exist_ok=True)
        caption_out.write_text(storyboard["caption_post"].strip() + "\n", encoding="utf-8")
        print(f"Saved companion caption -> {caption_out}", flush=True)

    if description_out and storyboard.get("description"):
        description_out.parent.mkdir(parents=True, exist_ok=True)
        description_out.write_text(storyboard["description"].strip() + "\n", encoding="utf-8")
        print(f"Saved description -> {description_out}", flush=True)

    elapsed_total = time.time() - t0
    size_mb = output_path.stat().st_size / (1024 * 1024)
    print(f"Done! Output: {output_path} ({size_mb:.2f} MB) in {elapsed_total:.1f}s", flush=True)


def prompt_interactive_options(default_lang: str = "en", default_aspect: str = "9:16"):
    """Interactively prompt user to choose language, voice gender, and aspect ratio."""
    print("\n=== Mind Explained Reel — Pre-Generation Setup ===")
    print("Supported languages:")
    for code, info in LANGUAGE_VOICES.items():
        print(f"  {code:<6} — {info['name']} (female: {info['female']}, male: {info['male']})")
    lang = input(f"\nChoose language code [{default_lang}]: ").strip().lower() or default_lang
    gender = input("Choose voice gender (female / male) [female]: ").strip().lower() or "female"
    if gender not in ("female", "male"):
        gender = "female"

    print("\nSupported aspect ratios:")
    for asp, (w, h) in ASPECT_DIMS.items():
        print(f"  {asp:<13} ({w}x{h})")
    aspect = input(f"\nChoose aspect ratio [{default_aspect}]: ").strip() or default_aspect
    if aspect not in ASPECT_DIMS:
        print(f"Unknown aspect '{aspect}', falling back to {default_aspect}.")
        aspect = default_aspect
    return lang, gender, aspect


def main():
    parser = argparse.ArgumentParser(description="Generate a dark-mode minimalist psychology explainer video.")
    parser.add_argument("--storyboard", help="Path to storyboard JSON file")
    parser.add_argument("--output", help="Output MP4 file path")
    parser.add_argument("--aspect", choices=list(ASPECT_DIMS.keys()), default=None, help="Output aspect ratio (9:16, 16:9-in-9:16, 16:9, 4:5, 1:1)")
    parser.add_argument("--language", "--lang", dest="language", default=None, help="Language code for narration voice preset (e.g., en, hi, es, fr, de, ar, ja)")
    parser.add_argument("--voice-gender", choices=["female", "male"], default="female", help="Voice gender preset when resolving --language (default: female)")
    parser.add_argument("--list-languages", action="store_true", help="Print supported language codes and neural voice presets, then exit")
    parser.add_argument("--interactive", action="store_true", help="Prompt interactively for language, voice gender, and aspect ratio before rendering")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second (default: 30)")
    parser.add_argument("--music", choices=["default", "synth", "none", "silent"], default="default", help="Background music mode (default uses assets/default_bgm.mp3)")
    parser.add_argument("--mood", choices=["indie", "melancholic"], default=None, help="Synth music mood override")
    parser.add_argument("--audio", default=None, help="Optional path to custom local music track (.mp3/.wav)")
    parser.add_argument("--voice", default=None, help="Explicit Edge neural TTS voice override (overrides --language/--voice-gender)")
    parser.add_argument("--no-voice", action="store_true", help="Disable voiceover narration (music-only / silent)")
    parser.add_argument("--voice-rate", default=None, help="TTS speaking rate (default: +0%%)")
    parser.add_argument("--voice-pitch", default=DEFAULT_PITCH, help="TTS pitch shift (default: +0Hz)")
    parser.add_argument("--music-gain", type=float, default=-11.0, help="Music bed level in dB under voiceover (default: -11.0)")
    parser.add_argument("--bpm", type=float, default=None, help="Tempo override for procedural synth")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for procedural synth")
    parser.add_argument("--renderer", default=None, help="HTML renderer filename override")
    parser.add_argument("--preview-frames", default=None, help="Optional directory to save per-scene keyframe PNGs")
    parser.add_argument("--description-out", help="Optional file for the storyboard description")
    parser.add_argument("--caption-out", default=None, help="Optional path to write ready-to-post Instagram caption")
    parser.add_argument("--crf", type=int, default=18, help="H.264 CRF quality (lower = higher quality, default 18)")
    parser.add_argument("--workers", type=int, default=0, help="Parallel render workers (0 = auto)")
    parser.add_argument("--remux-video", default=None, help="Reuse existing MP4 video stream and only rebuild/remux audio")
    args = parser.parse_args()

    if args.list_languages:
        for code, info in LANGUAGE_VOICES.items():
            print(f"{code:<6}  {info['name']:<22}  female={info['female']:<24}  male={info['male']}")
        return

    if not args.storyboard or not args.output:
        parser.error("--storyboard and --output are required unless --list-languages is passed.")

    lang = args.language
    gender = args.voice_gender
    aspect = args.aspect
    if args.interactive:
        lang, gender, aspect = prompt_interactive_options(
            default_lang=lang or "en",
            default_aspect=aspect or "9:16",
        )

    render_video(
        storyboard_path=Path(args.storyboard),
        output_path=Path(args.output),
        aspect=aspect,
        fps=args.fps,
        music=args.music,
        custom_audio=args.audio,
        bpm=args.bpm,
        mood=args.mood,
        seed=args.seed,
        language=lang,
        voice_gender=gender,
        voice=args.voice,
        no_voice=args.no_voice,
        voice_rate=args.voice_rate,
        voice_pitch=args.voice_pitch,
        music_gain_db=args.music_gain,
        preview_frames_dir=Path(args.preview_frames) if args.preview_frames else None,
        description_out=Path(args.description_out) if args.description_out else None,
        caption_out=Path(args.caption_out) if args.caption_out else None,
        crf=args.crf,
        workers=args.workers,
        remux_video=Path(args.remux_video) if args.remux_video else None,
        renderer_name=args.renderer,
    )


if __name__ == "__main__":
    main()
