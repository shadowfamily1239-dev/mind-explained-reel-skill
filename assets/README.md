# Custom Default Background Music (`assets/`)

Drop any licensed or royalty-free audio file named **`default_bgm.mp3`** into
this folder to automatically use it as the background track on every video
generated with `--music default`.

- The generator automatically loudness-normalizes (`loudnorm I=-16`), trims or
  loops it cleanly with smooth fade-in/out, and sidechain-ducks it underneath
  the voiceover.
- If `default_bgm.mp3` is not present, `--music default` automatically falls
  back to the built-in 100% royalty-free procedural lo-fi synth
  (`scripts/synth_audio.py`).
- Audio files (`*.mp3`, `*.wav`, `*.m4a`) are gitignored by default so licensed
  or personal audio files are never accidentally committed to public repos.
