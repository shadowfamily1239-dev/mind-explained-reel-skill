#!/usr/bin/env python3
"""
Procedural Dreamy Lo-Fi Bedroom-Indie Music Synthesizer
Generates a warm, nostalgic, 100% royalty-free instrumental track inspired by
the mellow indie-pop / bedroom-pop atmosphere used on @yourmindexplaineddaily.

Uses Karplus-Strong plucked guitar synthesis, warm detuned electric piano pads,
soft melodic counter-line with dotted-eighth delay, muted bass, gentle brushed
lo-fi drums, stereo chorus, Schroeder-style lush reverb, and subtle tape warmth.
"""

import argparse
import math
import wave
import numpy as np


SAMPLE_RATE = 44100


def midi_to_freq(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


def one_pole_lowpass(signal: np.ndarray, cutoff_hz: float, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Fast vectorized single-pole IIR low-pass filter using FFT/chunked smoothing or exact recurrence."""
    rc = 1.0 / (2.0 * math.pi * cutoff_hz)
    dt = 1.0 / sr
    alpha = dt / (rc + dt)
    # Exact 1-pole lowpass via FFT convolution of truncated exponential impulse response
    # (much faster in pure numpy than Python sample loop!)
    ir_len = min(len(signal), max(64, int(sr * 6.0 * rc)))
    n = np.arange(ir_len, dtype=np.float64)
    ir = alpha * ((1.0 - alpha) ** n)
    ir /= np.sum(ir)
    fft_len = 1 << (len(signal) + ir_len - 1).bit_length()
    out = np.fft.irfft(np.fft.rfft(signal, fft_len) * np.fft.rfft(ir, fft_len), fft_len)
    return out[:len(signal)]


def one_pole_highpass(signal: np.ndarray, cutoff_hz: float, sr: int = SAMPLE_RATE) -> np.ndarray:
    return signal - one_pole_lowpass(signal, cutoff_hz, sr)


def karplus_strong_pluck(
    freq: float,
    duration: float,
    velocity: float = 0.8,
    brightness: float = 0.65,
    decay: float = 0.9965,
    rng: np.random.Generator = None,
    sr: int = SAMPLE_RATE,
) -> np.ndarray:
    """
    Generate a warm plucked indie electric guitar note using Karplus-Strong
    waveguide synthesis with soft-pick noise excitation and damping.
    """
    if rng is None:
        rng = np.random.default_rng()
    n_samples = int(duration * sr)
    period = max(2, int(round(sr / freq)))

    # Softened pick excitation (warm filtered noise + tiny fundamental body)
    noise = rng.uniform(-1.0, 1.0, period)
    # Smooth excitation to remove harsh metallic clicks
    kernel_size = max(2, int(round((1.0 - brightness) * 6)) + 2)
    kernel = np.ones(kernel_size) / kernel_size
    buf = np.convolve(noise, kernel, mode="same")
    # Add subtle body warmth
    t_init = np.arange(period) / sr
    buf = 0.72 * buf + 0.28 * np.sin(2.0 * math.pi * freq * t_init)
    buf = buf.astype(np.float64)

    # Efficient block-wise Karplus-Strong synthesis (runs in milliseconds in NumPy)
    out = np.zeros(n_samples, dtype=np.float64)
    pos = 0
    damp = decay
    # Lowpass blend factor along string
    b_blend = 0.5 + 0.28 * (1.0 - brightness)
    while pos < n_samples:
        chunk = min(period, n_samples - pos)
        out[pos : pos + chunk] = buf[:chunk]
        # Next period: damped average of adjacent samples
        shifted = np.roll(buf, 1)
        buf = damp * ((1.0 - b_blend) * buf + b_blend * shifted)
        pos += period

    # Soft pick attack (6ms) & gentle release tail (40ms)
    attack = min(int(0.006 * sr), n_samples)
    if attack > 1:
        out[:attack] *= np.linspace(0.0, 1.0, attack)
    release = min(int(0.045 * sr), n_samples)
    if release > 1:
        out[-release:] *= np.linspace(1.0, 0.0, release)

    return out * velocity


def warm_epiano_chord(
    midi_notes: list,
    duration: float,
    velocity: float = 0.35,
    sr: int = SAMPLE_RATE,
) -> np.ndarray:
    """Dreamy warm detuned Rhodes/electric-piano chord with gentle tape wow."""
    n = int(duration * sr)
    t = np.arange(n, dtype=np.float64) / sr
    out = np.zeros(n, dtype=np.float64)

    # Subtle tape pitch drift (wow)
    wow = 1.0 + 0.0012 * np.sin(2.0 * math.pi * 0.45 * t)

    for idx, m in enumerate(midi_notes):
        f = midi_to_freq(m)
        # Slight per-voice detuning for lush lo-fi shimmer
        detune = 1.0 + (idx - len(midi_notes) / 2.0) * 0.0008
        phase = 2.0 * math.pi * f * detune * np.cumsum(wow) / sr
        # Warm Rhodes spectrum: strong fundamental, gentle 2nd & decaying bell 3rd
        bell_env = np.exp(-t * 3.8)
        body_env = np.exp(-t * 0.55)
        voice = (
            0.70 * np.sin(phase) * body_env
            + 0.22 * np.sin(2.0 * phase) * np.exp(-t * 1.1)
            + 0.08 * np.sin(3.0 * phase) * bell_env
        )
        out += voice

    out /= max(1, len(midi_notes))
    # Smooth attack/release
    atk = min(int(0.045 * sr), n)
    rel = min(int(0.18 * sr), n)
    if atk > 1:
        out[:atk] *= np.linspace(0.0, 1.0, atk) ** 1.5
    if rel > 1:
        out[-rel:] *= np.linspace(1.0, 0.0, rel) ** 1.5
    return out * velocity


def soft_bass_note(midi: float, duration: float, velocity: float = 0.45, sr: int = SAMPLE_RATE) -> np.ndarray:
    n = int(duration * sr)
    t = np.arange(n, dtype=np.float64) / sr
    f = midi_to_freq(midi)
    sig = (
        0.78 * np.sin(2.0 * math.pi * f * t)
        + 0.18 * np.sin(2.0 * math.pi * 2.0 * f * t) * np.exp(-t * 2.5)
        + 0.04 * np.sin(2.0 * math.pi * 3.0 * f * t) * np.exp(-t * 5.0)
    )
    env = np.exp(-t * 1.1)
    atk = min(int(0.015 * sr), n)
    rel = min(int(0.05 * sr), n)
    if atk > 1:
        env[:atk] *= np.linspace(0.0, 1.0, atk)
    if rel > 1:
        env[-rel:] *= np.linspace(1.0, 0.0, rel)
    return sig * env * velocity


def soft_kick(sr: int = SAMPLE_RATE) -> np.ndarray:
    dur = 0.22
    n = int(dur * sr)
    t = np.arange(n, dtype=np.float64) / sr
    freq = 46.0 + 78.0 * np.exp(-t * 32.0)
    phase = 2.0 * math.pi * np.cumsum(freq) / sr
    env = np.exp(-t * 14.0)
    atk = min(int(0.003 * sr), n)
    env[:atk] *= np.linspace(0.0, 1.0, atk)
    return np.sin(phase) * env * 0.55


def soft_snare(rng: np.random.Generator, sr: int = SAMPLE_RATE) -> np.ndarray:
    dur = 0.16
    n = int(dur * sr)
    t = np.arange(n, dtype=np.float64) / sr
    noise = rng.normal(0.0, 1.0, n)
    noise = one_pole_highpass(one_pole_lowpass(noise, 4200.0, sr), 900.0, sr)
    body = np.sin(2.0 * math.pi * 185.0 * t) * np.exp(-t * 34.0)
    env = np.exp(-t * 24.0)
    return (0.55 * noise * env + 0.45 * body) * 0.26


def soft_hat(rng: np.random.Generator, sr: int = SAMPLE_RATE) -> np.ndarray:
    dur = 0.06
    n = int(dur * sr)
    t = np.arange(n, dtype=np.float64) / sr
    noise = rng.normal(0.0, 1.0, n)
    noise = one_pole_highpass(one_pole_lowpass(noise, 9500.0, sr), 4800.0, sr)
    return noise * np.exp(-t * 58.0) * 0.09


def add_stereo_reverb(left: np.ndarray, right: np.ndarray, wet: float = 0.28, sr: int = SAMPLE_RATE):
    """Lush dreamy stereo reverb via multi-tap exponentially decaying velvet-noise convolution."""
    rng = np.random.default_rng(777)
    ir_dur = 1.65
    ir_len = int(ir_dur * sr)
    t = np.arange(ir_len, dtype=np.float64) / sr

    def make_ir(seed_offset: int):
        r = np.random.default_rng(777 + seed_offset)
        ir = r.normal(0.0, 1.0, ir_len) * np.exp(-t * 3.1)
        # Pre-delay ~18ms
        pre = int(0.018 * sr)
        ir[:pre] = 0.0
        # Warm dark reverb tail (roll off highs)
        ir = one_pole_lowpass(ir, 3200.0, sr)
        ir = one_pole_highpass(ir, 180.0, sr)
        ir /= np.sqrt(np.sum(ir ** 2) + 1e-12)
        return ir

    ir_l = make_ir(1)
    ir_r = make_ir(2)

    fft_len = 1 << (len(left) + ir_len - 1).bit_length()
    wet_l = np.fft.irfft(np.fft.rfft(left, fft_len) * np.fft.rfft(ir_l, fft_len), fft_len)[: len(left)]
    wet_r = np.fft.irfft(np.fft.rfft(right, fft_len) * np.fft.rfft(ir_r, fft_len), fft_len)[: len(right)]

    out_l = (1.0 - wet) * left + wet * wet_l
    out_r = (1.0 - wet) * right + wet * wet_r
    return out_l, out_r


def mix_into(dest: np.ndarray, src: np.ndarray, start_sample: int):
    if start_sample >= len(dest) or start_sample + len(src) <= 0:
        return
    s0 = max(0, start_sample)
    src0 = s0 - start_sample
    length = min(len(dest) - s0, len(src) - src0)
    if length > 0:
        dest[s0 : s0 + length] += src[src0 : src0 + length]


def generate_lofi_indie_track(
    duration_sec: float = 56.0,
    bpm: float = 96.0,
    seed: int = 42,
    sr: int = SAMPLE_RATE,
) -> np.ndarray:
    """
    Generate stereo float64 array shape (N, 2) of a dreamy lo-fi bedroom-indie track.
    """
    rng = np.random.default_rng(seed)
    total_samples = int(math.ceil(duration_sec * sr))
    left = np.zeros(total_samples, dtype=np.float64)
    right = np.zeros(total_samples, dtype=np.float64)

    beat_sec = 60.0 / bpm
    bar_sec = beat_sec * 4.0
    n_bars = int(math.ceil(duration_sec / bar_sec)) + 1

    # Nostalgic dreamy bedroom-pop progression in D major / B minor:
    # Dmaj7 -> Bm7 -> Gmaj7 -> A6 (classic introspective indie vibe)
    chords = [
        # (bass_midi, epiano_voicing, guitar_arp_notes)
        (50, [50, 57, 61, 66, 69], [50, 57, 61, 66, 69, 66, 61, 57]),  # Dmaj7
        (47, [47, 54, 57, 62, 66], [47, 54, 57, 62, 66, 62, 57, 54]),  # Bm7
        (43, [43, 50, 54, 59, 62], [43, 50, 54, 59, 62, 59, 54, 50]),  # Gmaj7
        (45, [45, 52, 54, 61, 64], [45, 52, 57, 61, 64, 61, 57, 52]),  # A6 / A
    ]

    # Simple dreamy lead counter-melody (enters bar 4+, rests occasionally for breathing room)
    # List of (step_in_8ths_within_4bar_loop, midi_note, duration_beats)
    lead_phrase_a = [
        (0, 73, 1.5), (3, 74, 1.0), (5, 78, 2.0),
        (8, 76, 1.5), (11, 74, 1.0), (13, 73, 2.0),
        (16, 71, 1.5), (19, 73, 1.0), (21, 74, 2.0),
        (24, 73, 2.0), (28, 69, 2.0),
    ]
    lead_phrase_b = [
        (0, 78, 1.5), (3, 76, 1.0), (5, 74, 1.5),
        (8, 73, 2.0), (12, 71, 1.5),
        (16, 74, 1.5), (19, 73, 1.0), (21, 71, 2.0),
        (24, 69, 2.5), (29, 73, 1.5),
    ]

    kick = soft_kick(sr)

    # Track stems separately for clean stereo placement & reverb balance
    gtr_l = np.zeros(total_samples, dtype=np.float64)
    gtr_r = np.zeros(total_samples, dtype=np.float64)
    pad_l = np.zeros(total_samples, dtype=np.float64)
    pad_r = np.zeros(total_samples, dtype=np.float64)
    bass_mono = np.zeros(total_samples, dtype=np.float64)
    drums_l = np.zeros(total_samples, dtype=np.float64)
    drums_r = np.zeros(total_samples, dtype=np.float64)

    for bar in range(n_bars):
        bar_start = bar * bar_sec
        if bar_start >= duration_sec:
            break
        chord_idx = bar % len(chords)
        bass_midi, ep_notes, arp_notes = chords[chord_idx]

        # 1. Warm Rhodes pad chord (gentle swell every bar)
        pad = warm_epiano_chord(ep_notes, bar_sec * 1.08, velocity=0.30, sr=sr)
        mix_into(pad_l, pad * 0.92, int(bar_start * sr))
        mix_into(pad_r, pad * 1.00, int((bar_start + 0.008) * sr))  # subtle Haas width

        # 2. Dreamy indie electric guitar arpeggio (8th notes with human feel)
        eighth = beat_sec / 2.0
        for step in range(8):
            note_midi = arp_notes[step % len(arp_notes)]
            # Slight human timing drift & velocity phrasing
            jitter = rng.uniform(-0.007, 0.007)
            t_note = max(0.0, bar_start + step * eighth + jitter)
            vel = 0.25 if step % 2 == 0 else 0.19
            if bar == 0 and step < 2:
                vel *= 0.75
            note = karplus_strong_pluck(
                midi_to_freq(note_midi),
                duration=min(2.4, eighth * 4.5),
                velocity=vel,
                brightness=0.58,
                decay=0.9968,
                rng=rng,
                sr=sr,
            )
            # Gentle stereo pan alternation
            pan = 0.36 if step % 2 == 0 else 0.64
            mix_into(gtr_l, note * (1.0 - pan), int(t_note * sr))
            mix_into(gtr_r, note * pan, int(t_note * sr))

        # 3. Soft warm bass (enters from bar 1)
        if bar >= 1:
            b1 = soft_bass_note(bass_midi - 12, beat_sec * 2.4, velocity=0.36, sr=sr)
            mix_into(bass_mono, b1, int(bar_start * sr))
            b2 = soft_bass_note(bass_midi - 12, beat_sec * 1.6, velocity=0.28, sr=sr)
            mix_into(bass_mono, b2, int((bar_start + beat_sec * 2.5) * sr))

        # 4. Mellow bedroom-pop drums (enter softly at bar 2, drop out gently on final bar)
        if 2 <= bar < n_bars - 2:
            # Kick on beat 1 and syncopated 2.5 / 3.5
            mix_into(drums_l, kick * 0.85, int(bar_start * sr))
            mix_into(drums_r, kick * 0.85, int(bar_start * sr))
            mix_into(drums_l, kick * 0.60, int((bar_start + beat_sec * 2.5) * sr))
            mix_into(drums_r, kick * 0.60, int((bar_start + beat_sec * 2.5) * sr))

            # Soft brushed snare on beats 2 and 4
            for b_pos in (1.0, 3.0):
                sn = soft_snare(rng, sr)
                t_sn = bar_start + b_pos * beat_sec + rng.uniform(-0.004, 0.004)
                mix_into(drums_l, sn * 0.9, int(t_sn * sr))
                mix_into(drums_r, sn * 1.0, int(t_sn * sr))

            # Gentle swung hi-hats on 8ths
            for step in range(8):
                ht = soft_hat(rng, sr)
                swing = 0.018 if step % 2 == 1 else 0.0
                t_ht = bar_start + step * eighth + swing
                amp = 0.85 if step % 2 == 0 else 0.45
                mix_into(drums_l, ht * amp * 0.65, int(t_ht * sr))
                mix_into(drums_r, ht * amp * 1.05, int(t_ht * sr))

        # 5. Nostalgic lead guitar motif (starts at bar 4, alternates phrases)
        if bar >= 4 and bar % 4 == 0 and bar < n_bars - 2:
            phrase = lead_phrase_a if ((bar // 4) % 2 == 1) else lead_phrase_b
            for step8, midi_n, dur_beats in phrase:
                t_l = bar_start + step8 * eighth + rng.uniform(-0.006, 0.006)
                if t_l >= duration_sec - 1.5:
                    continue
                lead_note = karplus_strong_pluck(
                    midi_to_freq(midi_n),
                    duration=dur_beats * beat_sec * 1.35,
                    velocity=0.22,
                    brightness=0.52,
                    decay=0.9972,
                    rng=rng,
                    sr=sr,
                )
                # Direct + dreamy dotted-eighth ping-pong echo
                mix_into(gtr_l, lead_note * 0.42, int(t_l * sr))
                mix_into(gtr_r, lead_note * 0.62, int(t_l * sr))
                delay_t = t_l + beat_sec * 0.75
                mix_into(gtr_l, lead_note * 0.24, int(delay_t * sr))
                mix_into(gtr_r, lead_note * 0.14, int(delay_t * sr))

    # Warm lo-fi tone shaping on guitars & pads
    gtr_l = one_pole_lowpass(gtr_l, 4200.0, sr)
    gtr_r = one_pole_lowpass(gtr_r, 4200.0, sr)
    pad_l = one_pole_lowpass(pad_l, 2200.0, sr)
    pad_r = one_pole_lowpass(pad_r, 2200.0, sr)
    bass_mono = one_pole_lowpass(bass_mono, 260.0, sr)

    # Apply lush dreamy reverb to guitars & pads
    melodic_l = gtr_l + pad_l
    melodic_r = gtr_r + pad_r
    melodic_l, melodic_r = add_stereo_reverb(melodic_l, melodic_r, wet=0.34, sr=sr)

    # Subtle vinyl / tape room warmth (-42 dB pink-ish noise + rare tiny warm dust ticks)
    white = rng.normal(0.0, 1.0, total_samples)
    tape_hiss = one_pole_lowpass(one_pole_highpass(white, 400.0, sr), 5500.0, sr) * 0.0055
    crackle_idx = rng.integers(0, total_samples, size=max(1, int(duration_sec * 2.2)))
    crackle = np.zeros(total_samples, dtype=np.float64)
    crackle[crackle_idx] = rng.uniform(-0.018, 0.018, size=len(crackle_idx))
    crackle = one_pole_highpass(crackle, 2400.0, sr)

    # Combine master bus
    left = melodic_l + bass_mono * 0.85 + drums_l * 0.85 + tape_hiss + crackle
    right = melodic_r + bass_mono * 0.85 + drums_r * 0.85 + tape_hiss * 0.95 - crackle * 0.7

    # Gentle analog tape saturation + loudness normalization
    peak = max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-9)
    left = np.tanh((left / peak) * 1.15)
    right = np.tanh((right / peak) * 1.15)

    # Normalize to clean social-media level (-1.5 dBFS peak, comfortable RMS)
    final_peak = max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-9)
    target_peak = 0.82
    left *= target_peak / final_peak
    right *= target_peak / final_peak

    # Smooth fade-in (0.8s) and fade-out (2.6s)
    fi = min(int(0.8 * sr), total_samples)
    fo = min(int(2.6 * sr), total_samples)
    if fi > 1:
        curve = np.linspace(0.0, 1.0, fi) ** 1.4
        left[:fi] *= curve
        right[:fi] *= curve
    if fo > 1:
        curve = np.linspace(1.0, 0.0, fo) ** 1.8
        left[-fo:] *= curve
        right[-fo:] *= curve

    return np.stack([left, right], axis=1)


def generate_melancholic_ambient_track(
    duration_sec: float = 60.0,
    bpm: float = 84.0,
    seed: int = 108,
    sr: int = SAMPLE_RATE,
) -> np.ndarray:
    """
    Generate a heartfelt, cinematic, melancholic lo-fi felt-piano & dreamy clean
    guitar ambient score (Am9 -> Fmaj7 -> Cmaj7 -> G6 @ 84 BPM) tailored for
    reflective, emotional psychology storytelling Reels.
    """
    rng = np.random.default_rng(seed)
    total_samples = int(math.ceil(duration_sec * sr))

    beat_sec = 60.0 / bpm
    bar_sec = beat_sec * 4.0
    n_bars = int(math.ceil(duration_sec / bar_sec)) + 1

    # Bittersweet cinematic progression: Am9 -> Fmaj7 -> Cmaj7 -> Em7/G
    chords = [
        (45, [45, 52, 57, 60, 64, 71], [57, 60, 64, 71, 64, 60, 64, 67]),  # Am9
        (41, [41, 48, 53, 57, 60, 64], [53, 57, 60, 64, 60, 57, 60, 64]),  # Fmaj7
        (48, [48, 55, 60, 64, 67, 71], [60, 64, 67, 71, 67, 64, 67, 71]),  # Cmaj7
        (43, [43, 50, 55, 59, 62, 64], [55, 59, 62, 64, 62, 59, 55, 59]),  # G6
    ]

    melody_a = [
        (0, 76, 2.0), (4, 74, 1.5), (6, 72, 2.0),
        (8, 71, 2.0), (12, 69, 2.5),
        (16, 72, 2.0), (20, 74, 1.5), (22, 76, 2.0),
        (24, 74, 3.0), (30, 71, 1.5),
    ]
    melody_b = [
        (0, 79, 2.0), (4, 76, 2.0),
        (8, 74, 2.0), (12, 72, 2.5),
        (16, 71, 2.0), (20, 72, 1.5), (22, 74, 2.0),
        (24, 71, 3.5),
    ]

    pad_l = np.zeros(total_samples, dtype=np.float64)
    pad_r = np.zeros(total_samples, dtype=np.float64)
    gtr_l = np.zeros(total_samples, dtype=np.float64)
    gtr_r = np.zeros(total_samples, dtype=np.float64)
    bass_mono = np.zeros(total_samples, dtype=np.float64)

    eighth = beat_sec / 2.0
    for bar in range(n_bars):
        bar_start = bar * bar_sec
        if bar_start >= duration_sec:
            break
        bass_midi, piano_notes, arp_notes = chords[bar % len(chords)]

        # 1. Warm felt-piano chord swell (soft, intimate, sustained)
        pad = warm_epiano_chord(piano_notes, bar_sec * 1.18, velocity=0.38, sr=sr)
        mix_into(pad_l, pad * 0.96, int(bar_start * sr))
        mix_into(pad_r, pad * 1.00, int((bar_start + 0.011) * sr))

        # 2. Gentle warm clean indie guitar picking (sparse, emotional)
        for step in (0, 2, 3, 5, 6, 7):
            note_midi = arp_notes[step % len(arp_notes)]
            t_note = max(0.0, bar_start + step * eighth + rng.uniform(-0.008, 0.008))
            vel = 0.22 if step in (0, 3) else 0.16
            note = karplus_strong_pluck(
                midi_to_freq(note_midi),
                duration=min(2.8, eighth * 5.2),
                velocity=vel,
                brightness=0.42,
                decay=0.9974,
                rng=rng,
                sr=sr,
            )
            pan = 0.35 if step % 2 == 0 else 0.65
            mix_into(gtr_l, note * (1.0 - pan), int(t_note * sr))
            mix_into(gtr_r, note * pan, int(t_note * sr))

        # 3. Deep warm cello-like sub bass (from bar 1)
        if bar >= 1:
            b = soft_bass_note(bass_midi - 12, bar_sec * 0.96, velocity=0.40, sr=sr)
            mix_into(bass_mono, b, int(bar_start * sr))

        # 4. Expressive melancholic piano/bell top melody (from bar 2)
        if bar >= 2 and bar % 4 == 2 and bar < n_bars - 1:
            phrase = melody_a if ((bar // 4) % 2 == 0) else melody_b
            for step8, midi_n, dur_beats in phrase:
                t_m = bar_start + step8 * eighth
                if t_m >= duration_sec - 2.0:
                    continue
                m_note = warm_epiano_chord([midi_n], dur_beats * beat_sec * 1.3, velocity=0.28, sr=sr)
                mix_into(gtr_l, m_note * 0.52, int(t_m * sr))
                mix_into(gtr_r, m_note * 0.48, int((t_m + 0.006) * sr))
                # Soft dreamy echo
                echo_t = t_m + beat_sec * 0.75
                mix_into(gtr_l, m_note * 0.14, int(echo_t * sr))
                mix_into(gtr_r, m_note * 0.22, int(echo_t * sr))

    pad_l = one_pole_lowpass(pad_l, 1850.0, sr)
    pad_r = one_pole_lowpass(pad_r, 1850.0, sr)
    gtr_l = one_pole_lowpass(gtr_l, 3200.0, sr)
    gtr_r = one_pole_lowpass(gtr_r, 3200.0, sr)
    bass_mono = one_pole_lowpass(bass_mono, 210.0, sr)

    melodic_l, melodic_r = add_stereo_reverb(pad_l + gtr_l, pad_r + gtr_r, wet=0.44, sr=sr)

    # Gentle warm room air (-44 dB)
    white = rng.normal(0.0, 1.0, total_samples)
    room_air = one_pole_lowpass(one_pole_highpass(white, 300.0, sr), 4200.0, sr) * 0.004

    left = melodic_l + bass_mono * 0.85 + room_air
    right = melodic_r + bass_mono * 0.85 + room_air * 0.95

    peak = max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-9)
    left = np.tanh((left / peak) * 1.1)
    right = np.tanh((right / peak) * 1.1)
    final_peak = max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-9)
    left *= 0.80 / final_peak
    right *= 0.80 / final_peak

    fi = min(int(1.2 * sr), total_samples)
    fo = min(int(3.0 * sr), total_samples)
    if fi > 1:
        c = np.linspace(0.0, 1.0, fi) ** 1.5
        left[:fi] *= c
        right[:fi] *= c
    if fo > 1:
        c = np.linspace(1.0, 0.0, fo) ** 1.8
        left[-fo:] *= c
        right[-fo:] *= c

    return np.stack([left, right], axis=1)


def save_wav(stereo_audio: np.ndarray, out_path: str, sr: int = SAMPLE_RATE):
    pcm = np.clip(stereo_audio * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(out_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def main():
    parser = argparse.ArgumentParser(description="Synthesize royalty-free dreamy lo-fi indie backing track.")
    parser.add_argument("--output", required=True, help="Output .wav file path")
    parser.add_argument("--duration", type=float, default=56.0, help="Duration in seconds")
    parser.add_argument("--bpm", type=float, default=96.0, help="Tempo in BPM")
    parser.add_argument("--mood", choices=["indie", "melancholic"], default="indie", help="Musical mood preset")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args()

    if args.mood == "melancholic":
        audio = generate_melancholic_ambient_track(duration_sec=args.duration, bpm=args.bpm, seed=args.seed)
    else:
        audio = generate_lofi_indie_track(duration_sec=args.duration, bpm=args.bpm, seed=args.seed)
    save_wav(audio, args.output)
    rms = float(np.sqrt(np.mean(audio ** 2)))
    print(f"Synthesized {args.duration:.2f}s {args.mood} track -> {args.output} (RMS={rms:.4f})")


if __name__ == "__main__":
    main()
