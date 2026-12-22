"""Procedural Indian Classical Tanpura + Bansuri (Bamboo Flute) ambient score generator.

Synthesizes a serene, copyright-free Tanpura drone + soulful Rag Bhupali/Yaman
inspired Bansuri melody that starts gentle and meditative, then deepens and turns
warm & inspiring at a configurable swell timestamp (default 15.0s).
"""

from __future__ import annotations

import argparse
import os
import subprocess
import wave
from pathlib import Path

import numpy as np

from env_tools import get_ffmpeg

SR = 44100


def _moving_avg(x: np.ndarray, win: int) -> np.ndarray:
    win = max(1, int(win))
    if win == 1:
        return x
    return np.convolve(x, np.ones(win, dtype=np.float64) / win, mode="same")


def _tanpura_pluck(freq: float, dur: float, detune: float = 0.0) -> np.ndarray:
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    # Jawari bridge bloom: soft attack + blooming overtones + gentle long decay
    base_env = (1.0 - np.exp(-t / 0.08)) * np.exp(-t / 1.45)
    sig = np.zeros(n, dtype=np.float64)
    harmonics = [
        (1, 0.72, 1.45),
        (2, 0.42, 1.25),
        (3, 0.24, 1.05),
        (4, 0.14, 0.85),
        (5, 0.08, 0.70),
        (6, 0.04, 0.55),
    ]
    for h, amp, tau in harmonics:
        # Higher harmonics bloom slightly later (signature tanpura shimmer)
        bloom = (1.0 - np.exp(-t / (0.06 + 0.04 * h))) * np.exp(-t / tau)
        f = freq * h + detune * h
        sig += amp * bloom * np.sin(2.0 * np.pi * f * t + h * 0.4)
    return sig * base_env


def build_tanpura(total_dur: float, swell_sec: float) -> np.ndarray:
    n = int(SR * total_dur)
    out = np.zeros(n, dtype=np.float64)
    # D scale: Pa (A2=110), Sa (D3=146.83), Sa (D3=146.83 detuned), Low Sa (D2=73.42)
    cycle = [
        (110.00, 0.00, 0.78),
        (146.83, +0.22, 0.88),
        (146.83, -0.20, 0.85),
        (73.42, 0.00, 1.00),
    ]
    step_sec = 0.92
    t_cur = 0.0
    idx = 0
    while t_cur < total_dur:
        freq, det, gain = cycle[idx % 4]
        pluck = _tanpura_pluck(freq, 3.8, detune=det) * gain
        start_i = int(t_cur * SR)
        end_i = min(n, start_i + pluck.size)
        out[start_i:end_i] += pluck[: end_i - start_i]
        t_cur += step_sec
        idx += 1

    # Add warm deep sub-Sa foundation that enters smoothly at swell_sec
    t = np.linspace(0, total_dur, n, endpoint=False)
    swell_env = 1.0 / (1.0 + np.exp(-(t - swell_sec) / 1.4))
    deep_pad = (
        0.52 * np.sin(2.0 * np.pi * 73.42 * t)
        + 0.30 * np.sin(2.0 * np.pi * 110.00 * t)
        + 0.22 * np.sin(2.0 * np.pi * 146.83 * t)
        + 0.12 * np.sin(2.0 * np.pi * 220.00 * t)
    ) * (0.25 + 0.75 * swell_env)
    return out * 0.55 + deep_pad * 0.48


def _bansuri_phrase(
    notes: list[tuple[float, float, float]],
    total_dur: float,
    rng: np.random.Generator,
) -> np.ndarray:
    """Render connected bamboo flute phrase with smooth pitch glide (meend) & gentle vibrato."""
    n = int(SR * total_dur)
    out = np.zeros(n, dtype=np.float64)
    for start_s, dur_s, freq in notes:
        i0 = int(start_s * SR)
        length = int(dur_s * SR)
        if i0 >= n or length <= 10:
            continue
        length = min(length, n - i0)
        t = np.linspace(0, length / SR, length, endpoint=False)
        u = t / max(dur_s, 0.01)

        # Gentle upward meend scoop at attack + warm vibrato settling in
        glide = 1.0 - 0.014 * np.exp(-t / 0.14)
        vib_depth = 0.0045 * np.clip((t - 0.25) / 0.45, 0.0, 1.0)
        inst_freq = freq * glide * (1.0 + vib_depth * np.sin(2.0 * np.pi * 4.7 * t))
        phase = 2.0 * np.pi * np.cumsum(inst_freq) / SR

        # Warm hollow bamboo flute harmonic blend
        flute = (
            1.00 * np.sin(phase)
            + 0.19 * np.sin(2.0 * phase + 0.3)
            + 0.045 * np.sin(3.0 * phase)
        )
        # Soft breath airiness
        breath = (_moving_avg(rng.normal(0, 1, length), 12) - _moving_avg(rng.normal(0, 1, length), 48)) * 0.065

        # Expressive breath envelope (soft attack, gentle swell, smooth tail)
        attack = np.clip(t / 0.22, 0.0, 1.0) ** 1.3
        release = np.clip((dur_s - t) / 0.35, 0.0, 1.0) ** 1.4
        swell = 0.82 + 0.18 * np.sin(np.pi * np.clip(u, 0.0, 1.0))
        env = attack * release * swell

        out[i0 : i0 + length] += (flute + breath) * env
    return out


def generate_indian_score(
    out_path: Path,
    duration: float = 45.0,
    swell_sec: float = 15.0,
    seed: int = 108,
) -> Path:
    rng = np.random.default_rng(seed)
    tanpura = build_tanpura(duration, swell_sec)

    # Rag Bhupali (D pentatonic: Sa=D, Re=E, Ga=F#, Pa=A, Dha=B) — devotional, serene, inspiring
    # Act 1 (0 to swell_sec): Gentle, contemplative, quiet yearning
    Sa4, Re4, Ga4, Pa3, Dha3, Pa4, Dha4, Sa5 = 293.66, 329.63, 369.99, 220.00, 246.94, 440.00, 493.88, 587.33
    contemplative_notes = [
        (0.8, 2.6, Pa3),
        (3.2, 2.2, Dha3),
        (5.3, 3.0, Sa4),
        (9.0, 2.0, Ga4),
        (10.8, 1.8, Re4),
        (12.5, 2.4, Sa4),
    ]
    # Act 2 (swell_sec onward): Deeper, warm, uplifting awakening & timeless wisdom
    s = swell_sec
    inspiring_notes = [
        (s + 0.2, 2.0, Sa4),
        (s + 2.0, 1.8, Ga4),
        (s + 3.7, 2.6, Pa4),
        (s + 6.4, 2.0, Dha4),
        (s + 8.3, 2.8, Sa5),
        (s + 11.4, 2.2, Dha4),
        (s + 13.5, 2.5, Pa4),
        (s + 16.4, 2.0, Ga4),
        (s + 18.3, 1.8, Re4),
        (s + 20.0, 3.6, Sa4),
        (s + 24.5, 2.4, Pa4),
        (s + 27.0, 3.2, Ga4),
        (s + 30.2, 4.0, Sa4),
    ]

    flute_soft = _bansuri_phrase(contemplative_notes, duration, rng) * 0.34
    flute_rich = _bansuri_phrase(inspiring_notes, duration, rng) * 0.48

    # Subtle sacred bell shimmer right at the awakening swell point
    n = int(SR * duration)
    t = np.linspace(0, duration, n, endpoint=False)
    bell = np.zeros(n, dtype=np.float64)
    b0 = int(swell_sec * SR)
    if b0 < n:
        bt = np.linspace(0, min(4.5, duration - swell_sec), min(int(4.5 * SR), n - b0), endpoint=False)
        chime = (
            0.55 * np.sin(2.0 * np.pi * 587.33 * bt) * np.exp(-1.1 * bt)
            + 0.28 * np.sin(2.0 * np.pi * 1174.66 * bt) * np.exp(-1.7 * bt)
            + 0.14 * np.sin(2.0 * np.pi * 1760.00 * bt) * np.exp(-2.4 * bt)
        ) * np.minimum(1.0, bt / 0.015)
        bell[b0 : b0 + chime.size] = chime * 0.28

    mix = tanpura * 0.62 + flute_soft + flute_rich + bell

    # Smooth fade-in and fade-out
    fade_in = int(SR * 1.2)
    fade_out = int(SR * 2.0)
    env = np.ones(n, dtype=np.float64)
    env[:fade_in] = np.linspace(0.0, 1.0, fade_in)
    env[-fade_out:] = np.linspace(1.0, 0.0, fade_out)
    mix = mix * env

    peak = float(np.max(np.abs(mix))) or 1.0
    mix = mix / max(peak, 1.0) * 0.92
    pcm = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    raw_tmp = out_path.with_suffix(".raw.wav")
    with wave.open(str(raw_tmp), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    # Warm temple hall reverb + stereo width via FFmpeg
    ffmpeg = get_ffmpeg()
    af = (
        "highpass=f=50,lowpass=f=3800,"
        "aecho=0.82:0.86:70|165|310:0.32|0.20|0.12,"
        "stereotools=mlev=1.0,"
        "dynaudnorm=f=150:g=15:p=0.88"
    )
    subprocess.run(
        [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(raw_tmp), "-ac", "2", "-ar", "48000", "-af", af, str(out_path)],
        check=True,
    )
    os.remove(raw_tmp)
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthesize Indian Tanpura + Bansuri ambient score.")
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--duration", type=float, default=45.0)
    parser.add_argument("--swell-sec", type=float, default=15.0)
    args = parser.parse_args()
    path = generate_indian_score(args.output, duration=args.duration, swell_sec=args.swell_sec)
    print(f"Generated Indian Tanpura + Bansuri score -> {path}")


if __name__ == "__main__":
    main()
