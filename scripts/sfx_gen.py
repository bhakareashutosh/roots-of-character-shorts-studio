"""Procedural cinematic SFX & ambient drone synthesizer (NumPy + stdlib wave + FFmpeg).

Generates zero-cost, royalty-free sound effects and dark/epic historical drones
into public/sfx/ without requiring external audio downloads or SciPy.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import wave
from pathlib import Path

import numpy as np

from env_tools import ROOT_DIR, get_ffmpeg

SR = 44100


def _write_wav(path: Path, samples: np.ndarray, sr: int = SR) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(samples))) if samples.size else 1.0
    if peak > 0:
        samples = samples / max(peak, 1.0)
    pcm = np.clip(samples * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def _ffmpeg_post(src: Path, dst: Path, af: str) -> None:
    ffmpeg = get_ffmpeg()
    tmp = dst.with_suffix(".tmp.wav")
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), "-af", af, str(tmp)]
    subprocess.run(cmd, check=True)
    os.replace(tmp, dst)


def _moving_avg(x: np.ndarray, win: int) -> np.ndarray:
    win = max(1, int(win))
    if win == 1:
        return x
    kernel = np.ones(win, dtype=np.float64) / win
    return np.convolve(x, kernel, mode="same")


def gen_boom(duration: float = 2.6, seed: int = 10) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)
    freqs = 135.0 * np.exp(-6.5 * t) + 32.0
    phase = 2.0 * np.pi * np.cumsum(freqs) / SR
    sub = np.sin(phase)
    grit = np.tanh(np.sin(phase * 0.5) * 3.2) * 0.35
    noise = _moving_avg(rng.normal(0, 1, t.size), 24) * np.exp(-24.0 * t) * 1.8
    env = np.minimum(1.0, t / 0.008) * np.exp(-1.55 * t)
    return (sub + grit + noise) * env


def gen_whoosh(duration: float = 0.75, seed: int = 20) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)
    noise = rng.normal(0, 1, t.size)
    # Two smoothed bands crossfaded to create sweeping air pitch feel
    low = _moving_avg(noise, 36)
    mid = _moving_avg(noise, 10) - _moving_avg(noise, 36)
    sweep = np.sin(np.pi * (t / duration)) ** 2
    tone = np.sin(2.0 * np.pi * np.cumsum(160.0 + 480.0 * sweep) / SR) * 0.14
    out = (low * 0.9 + mid * 1.4 * sweep + tone) * sweep
    return out


def gen_riser(duration: float = 2.8, seed: int = 30) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)
    u = t / duration
    freqs = 85.0 * np.exp(np.log(18.0) * (u ** 1.35))
    phase = 2.0 * np.pi * np.cumsum(freqs) / SR
    tone = (
        np.sin(phase) * 0.6
        + np.sin(phase * 1.5) * 0.32
        + np.sin(phase * 2.0) * 0.22
    )
    shimmer = _moving_avg(rng.normal(0, 1, t.size), 8) * (u ** 2.2) * 0.55
    # Sudden cutoff right at peak for dramatic transition impact
    fade_end = np.where(u > 0.96, np.maximum(0.0, (1.0 - u) / 0.04), 1.0)
    env = (u ** 2.1) * fade_end
    return (tone + shimmer) * env


def gen_gong(duration: float = 3.8, seed: int = 40) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)
    # Inharmonic metallic bronze partials
    partials = [
        (110.0, 1.0, 0.85),
        (164.8, 0.7, 1.0),
        (246.9, 0.55, 1.3),
        (371.0, 0.38, 1.8),
        (533.0, 0.28, 2.4),
        (788.0, 0.18, 3.1),
    ]
    sig = np.zeros_like(t)
    for freq, amp, decay in partials:
        wobble = 1.0 + 0.004 * np.sin(2.0 * np.pi * 3.2 * t)
        sig += amp * np.sin(2.0 * np.pi * freq * wobble * t) * np.exp(-decay * t)
    strike = _moving_avg(rng.normal(0, 1, t.size), 6) * np.exp(-38.0 * t) * 0.9
    attack = np.minimum(1.0, t / 0.01)
    return (sig + strike) * attack


def gen_heartbeat(duration: float = 1.2) -> np.ndarray:
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)

    def _thump(center: float, f0: float, amp: float) -> np.ndarray:
        dt = t - center
        mask = dt >= 0
        out = np.zeros_like(t)
        d = dt[mask]
        freqs = f0 * np.exp(-12.0 * d) + 34.0
        phase = 2.0 * np.pi * np.cumsum(freqs) / SR
        out[mask] = np.sin(phase) * np.exp(-11.0 * d) * amp
        return out

    return _thump(0.05, 88.0, 1.0) + _thump(0.32, 74.0, 0.72)


def gen_tick(duration: float = 0.18, seed: int = 50) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)
    click = np.sin(2.0 * np.pi * 1650.0 * t) * np.exp(-65.0 * t)
    wood = np.sin(2.0 * np.pi * 620.0 * t) * np.exp(-42.0 * t) * 0.6
    snap = rng.normal(0, 1, t.size) * np.exp(-110.0 * t) * 0.35
    return click + wood + snap


def gen_drone(duration: float = 60.0, mood: str = "ancient", seed: int = 60) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)

    if mood == "ancient":
        # D2 (73.42Hz), A2 (110Hz), D3 (146.83Hz), F3 (174.61Hz) dark modal ancient bed
        notes = [(55.0, 0.55), (73.42, 0.72), (110.0, 0.45), (146.83, 0.28), (174.61, 0.18), (220.0, 0.12)]
        lfo_rate = 0.09
    elif mood == "epic":
        # Warm orchestral C2-G2-C3-E3-G3 pad
        notes = [(65.41, 0.65), (98.0, 0.55), (130.81, 0.45), (196.0, 0.3), (261.63, 0.18)]
        lfo_rate = 0.12
    else:
        # Suspense: dissonant minor second + sub tritone
        notes = [(55.0, 0.7), (58.27, 0.52), (110.0, 0.35), (155.56, 0.22), (233.08, 0.14)]
        lfo_rate = 0.16

    pad = np.zeros_like(t)
    for idx, (freq, amp) in enumerate(notes):
        detune = 1.0 + 0.0025 * np.sin(2.0 * np.pi * (lfo_rate + idx * 0.023) * t + idx)
        swell = 0.65 + 0.35 * np.sin(2.0 * np.pi * (lfo_rate * 0.7 + idx * 0.017) * t + idx * 1.1)
        pad += amp * swell * np.sin(2.0 * np.pi * freq * detune * t)

    # Subtle filtered wind/sand texture
    wind = _moving_avg(rng.normal(0, 1, t.size), 90)
    wind_swell = 0.5 + 0.5 * np.sin(2.0 * np.pi * 0.07 * t)
    sig = pad + wind * 0.14 * wind_swell

    # Smooth fade-in and fade-out for clean looping
    fade_samples = int(SR * 1.5)
    env = np.ones_like(t)
    env[:fade_samples] = np.linspace(0.0, 1.0, fade_samples)
    env[-fade_samples:] = np.linspace(1.0, 0.0, fade_samples)
    return sig * env


def generate_library(out_dir: Path, drone_duration: float = 60.0) -> dict[str, str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    generated: dict[str, str] = {}

    items = [
        ("boom.wav", gen_boom(), "lowpass=f=4200,aecho=0.8:0.85:55|140|290:0.35|0.22|0.12,dynaudnorm=p=0.9"),
        ("whoosh.wav", gen_whoosh(), "highpass=f=120,lowpass=f=5500,aecho=0.8:0.7:35:0.25"),
        ("riser.wav", gen_riser(), "highpass=f=70,lowpass=f=8000,aecho=0.8:0.8:60|150:0.3|0.15"),
        ("hit_gong.wav", gen_gong(), "highpass=f=60,lowpass=f=7500,aecho=0.8:0.88:70|190|380:0.4|0.25|0.15"),
        ("heartbeat.wav", gen_heartbeat(), "lowpass=f=450,aecho=0.8:0.75:45:0.2"),
        ("tick.wav", gen_tick(), "highpass=f=300,aecho=0.8:0.6:28:0.18"),
        ("drone_ancient.wav", gen_drone(drone_duration, "ancient"), "lowpass=f=1600,aecho=0.8:0.88:90|240:0.35|0.2"),
        ("drone_epic.wav", gen_drone(drone_duration, "epic"), "lowpass=f=2200,aecho=0.8:0.88:85|210:0.32|0.18"),
        ("drone_suspense.wav", gen_drone(drone_duration, "suspense"), "lowpass=f=1400,aecho=0.8:0.88:110|280:0.38|0.22"),
    ]

    for filename, samples, af in items:
        target = out_dir / filename
        _write_wav(target, samples)
        _ffmpeg_post(target, target, af)
        generated[filename] = str(target)

    return generated


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthesize procedural cinematic SFX & ambient drones.")
    parser.add_argument("--out-dir", type=Path, default=ROOT_DIR / "public" / "sfx")
    parser.add_argument("--drone-duration", type=float, default=60.0)
    args = parser.parse_args()

    files = generate_library(args.out_dir, drone_duration=args.drone_duration)
    for name, path in files.items():
        print(f"Generated {name} -> {path}")


if __name__ == "__main__":
    main()
