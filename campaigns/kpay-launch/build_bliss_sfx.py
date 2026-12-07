"""Synthesize studio-clean bespoke SFX for KPay Video 2 (Bliss Meadow -> Spa Pings -> Sped-Up FINANZAMT Jump Scare):
  - sfx_money_ping_1.wav / _2.wav / _3.wav / _4.wav: authentic warm glass-marimba smartphone payment chimes
  - sfx_finanzamt_jumpscare.wav: sudden violent horror-comedy door slam + 45Hz sub-drop + dissonant violin screech
  - sfx_office_stamp.wav: crisp dry heavy German rubber office stamp THUNK for the deadpan end card
"""
from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np

SR = 48_000
OUT = Path(r"C:\Projekte\marketing-video-forge\campaigns\kpay-launch\audio\bliss_sfx")


def write_wav(path: Path, stereo: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(stereo))) if len(stereo) else 0.0
    if peak > 0.92:
        stereo = stereo * (0.92 / peak)
    pcm = (np.clip(stereo, -0.98, 0.98) * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def synth_money_ping(f1: float, f2: float, dur_s: float = 0.72) -> np.ndarray:
    """Authentic crisp modern smartphone payment received chime (two rising glassy bell-marimba notes)."""
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sig_l = np.zeros(n, dtype=np.float64)
    sig_r = np.zeros(n, dtype=np.float64)

    def add_note(start_s: float, freq: float, amp: float, pan: float) -> None:
        idx0 = int(start_s * SR)
        tn = t[idx0:] - start_s
        # Fast silky attack (3.5ms), exponential woody-bell decay
        env = (1.0 - np.exp(-tn / 0.0035)) * np.exp(-tn / 0.145)
        # Fundamental + octave + gentle bell shimmer overtone
        tone = (
            1.00 * np.sin(2.0 * math.pi * freq * tn)
            + 0.28 * np.sin(2.0 * math.pi * (freq * 2.0) * tn) * np.exp(-tn / 0.070)
            + 0.11 * np.sin(2.0 * math.pi * (freq * 3.005) * tn) * np.exp(-tn / 0.040)
            + 0.05 * np.sin(2.0 * math.pi * (freq * 4.0) * tn) * np.exp(-tn / 0.025)
        )
        # Subtle mallet click transient
        click = np.sin(2.0 * math.pi * (freq * 5.2) * tn) * np.exp(-tn / 0.004) * 0.08
        note = (tone + click) * env * amp
        gl = math.sqrt(0.5 * (1.0 - pan))
        gr = math.sqrt(0.5 * (1.0 + pan))
        sig_l[idx0:] += note * gl
        sig_r[idx0:] += note * gr

    add_note(0.000, f1, 0.72, -0.08)
    add_note(0.082, f2, 0.90, +0.08)
    # Soft fade-out tail
    tail = int(0.04 * SR)
    fade = np.linspace(1.0, 0.0, tail)
    sig_l[-tail:] *= fade
    sig_r[-tail:] *= fade
    return np.stack([sig_l, sig_r], axis=1)


def synth_finanzamt_jumpscare(dur_s: float = 2.65) -> np.ndarray:
    """Violent horror-comedy jump-scare sting:
    1) Door-slam impact burst + 95Hz -> 36Hz massive sub-bass drop
    2) Dissonant Psycho-style screeching high string cluster (E6, F6, Bb6, B6)
    3) Subtle metallic tension rattle decaying cleanly before end-card cut
    """
    rng = np.random.default_rng(20261207)
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float64) / SR

    # 1. Massive cinema sub-bass impact drop (110Hz -> 38Hz)
    freq_sub = 38.0 + 75.0 * np.exp(-t / 0.055)
    phase_sub = 2.0 * math.pi * np.cumsum(freq_sub) / SR
    env_sub = (1.0 - np.exp(-t / 0.003)) * np.exp(-t / 0.62)
    sub = np.sin(phase_sub) * env_sub * 0.95

    # 2. Door-slam broadband impact crack (filtered noise + low-mid wooden thump)
    noise = rng.standard_normal(n)
    # Simple 1-pole lowpass for woody body + sharp snap transient
    wood_thump = np.sin(2.0 * math.pi * (145.0 * np.exp(-t / 0.03) + 62.0) * t) * np.exp(-t / 0.065) * 0.80
    crack = noise * np.exp(-t / 0.035) * 0.70
    # Slight stereo decorrelation for huge cinema width
    noise_r = rng.standard_normal(n)
    crack_r = noise_r * np.exp(-t / 0.038) * 0.70

    # 3. Dissonant Psycho horror violin screech cluster (semitone + tritone clash)
    # Pitch slightly swoops upward into a razor-sharp shriek right at t=0.01s
    glide = 1.0 - 0.06 * np.exp(-t / 0.045)
    vib = 1.0 + 0.016 * np.sin(2.0 * math.pi * 11.5 * t)
    screech_l = np.zeros(n, dtype=np.float64)
    screech_r = np.zeros(n, dtype=np.float64)
    cluster_freqs = [
        (1318.5, -0.35),  # E6
        (1396.9, +0.35),  # F6 (harsh minor 2nd clash!)
        (1864.7, -0.20),  # Bb6 (tritone tension!)
        (1975.5, +0.25),  # B6 (cluster shriek!)
        (659.25, 0.00),   # E5 low bowed grit
    ]
    screech_env = (1.0 - np.exp(-t / 0.012)) * np.exp(-t / 1.05)
    # Add two sharp rhythmic staccato bow accents (t=0.00s, t=0.26s, t=0.52s) like Hitchcock Psycho!
    bow_pulses = (
        1.00 * np.exp(-((t - 0.02) / 0.14) ** 2)
        + 0.85 * np.exp(-((t - 0.28) / 0.11) ** 2)
        + 0.72 * np.exp(-((t - 0.54) / 0.12) ** 2)
        + 0.45 * np.exp(-t / 1.10)
    )
    for base_f, pan in cluster_freqs:
        inst_f = base_f * glide * vib
        ph = 2.0 * math.pi * np.cumsum(inst_f) / SR
        # Bowed string harmonics (rich odd/even rolloff, capped below Nyquist)
        voice = (
            0.55 * np.sin(ph)
            + 0.30 * np.sin(2.0 * ph)
            + 0.16 * np.sin(3.0 * ph)
            + 0.08 * np.sin(4.0 * ph)
        )
        voice = np.tanh(voice * 1.45) * screech_env * bow_pulses * 0.24
        screech_l += voice * math.sqrt(0.5 * (1.0 - pan))
        screech_r += voice * math.sqrt(0.5 * (1.0 + pan))

    # 4. Metallic brass/braam low grit layer for modern trailer jump-scare weight
    braam_f = 55.0 + 4.0 * np.sin(2.0 * math.pi * 6.0 * t)
    ph_b = 2.0 * math.pi * np.cumsum(braam_f) / SR
    braam = np.tanh((np.sin(ph_b) + 0.6 * np.sin(2 * ph_b) + 0.45 * np.sin(3 * ph_b)) * 2.2) * np.exp(-t / 0.95) * 0.34

    left = sub + wood_thump + crack + screech_l + braam
    right = sub + wood_thump + crack_r + screech_r + braam
    stereo = np.stack([left, right], axis=1)
    # Soft saturation glue & clean tail fade
    stereo = np.tanh(stereo * 0.95)
    tail = int(0.12 * SR)
    stereo[-tail:] *= np.linspace(1.0, 0.0, tail)[:, None]
    return stereo


def synth_office_stamp(dur_s: float = 0.38) -> np.ndarray:
    """Crisp dry deadpan German bureaucratic rubber-stamp THUNK on paper/desk."""
    rng = np.random.default_rng(77)
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float64) / SR
    thud = np.sin(2.0 * math.pi * (160.0 * np.exp(-t / 0.014) + 58.0) * t) * np.exp(-t / 0.038) * 0.85
    # Crisp plastic/wood handle slap right before thud settles
    slap = rng.standard_normal(n) * np.exp(-((t - 0.004) / 0.005) ** 2) * 0.42
    # Tiny double-click spring bounce of a self-inking German Trodat stamp at 34ms!
    spring = np.sin(2.0 * math.pi * 920.0 * np.maximum(0.0, t - 0.032)) * np.exp(-np.maximum(0.0, t - 0.032) / 0.012) * (t >= 0.032) * 0.22
    mono = (thud + slap + spring) * (1.0 - np.exp(-t / 0.0015))
    return np.stack([mono, mono], axis=1)


def main() -> None:
    # 4 subtly escalating warm cash/payment chimes (D major pentatonic sparkle)
    pings = [
        ("sfx_money_ping_1.wav", 880.0, 1174.66),   # A5 -> D6
        ("sfx_money_ping_2.wav", 987.77, 1318.51),  # B5 -> E6
        ("sfx_money_ping_3.wav", 1174.66, 1567.98), # D6 -> G6
        ("sfx_money_ping_4.wav", 1318.51, 1760.00), # E6 -> A6
    ]
    for fn, f1, f2 in pings:
        write_wav(OUT / fn, synth_money_ping(f1, f2))
        print(f"Wrote {OUT / fn}")

    write_wav(OUT / "sfx_finanzamt_jumpscare.wav", synth_finanzamt_jumpscare())
    print(f"Wrote {OUT / 'sfx_finanzamt_jumpscare.wav'}")

    write_wav(OUT / "sfx_office_stamp.wav", synth_office_stamp())
    print(f"Wrote {OUT / 'sfx_office_stamp.wav'}")


if __name__ == "__main__":
    main()
