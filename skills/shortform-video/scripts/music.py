#!/usr/bin/env python3
"""Licence-free music beds, synthesised locally (no download, no attribution).

Usage:
    python3 music.py out.wav [mood] [seconds] [seed]
    moods: lofi (84 bpm, default), upbeat (112), calm (70)
"""
import sys
import wave

import numpy as np

SR = 44100
MOODS = {
    "lofi": {"bpm": 84, "chords": [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]],
             "bass": [36, 33, 29, 31], "drums": 0.8},
    "upbeat": {"bpm": 112, "chords": [[60, 64, 67, 72], [55, 59, 62, 67], [53, 57, 60, 65], [55, 59, 62, 65]],
               "bass": [36, 31, 29, 31], "drums": 1.0},
    "calm": {"bpm": 70, "chords": [[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
             "bass": [33, 29, 31, 28], "drums": 0.45},
}


def _env(n, a=0.01, d=0.2, s=0.7, r=0.3):
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    s_n = max(0, n - a_n - d_n - r_n)
    return np.concatenate([np.linspace(0, 1, a_n), np.linspace(1, s, d_n),
                           np.full(s_n, s), np.linspace(s, 0, r_n)])[:n]


def _note(freq, dur, amp, detune=0.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    w = np.sin(2 * np.pi * freq * t) + 0.15 * np.sin(4 * np.pi * freq * t)
    if detune:
        w = 0.6 * w + 0.4 * np.sin(2 * np.pi * freq * (1 + detune) * t)
    return w * _env(n) * amp


def _noise(n, amp, hp):
    x = np.random.default_rng(11).normal(0, 1, n)
    y = np.empty(n)
    prev = 0.0
    for i in range(n):
        prev = hp * prev + (1 - hp) * x[i]
        y[i] = x[i] - prev
    return y * _env(n, 0.001, 0.05, 0.3, 0.05) * amp


def _add(buf, sig, at):
    i = int(at * SR)
    j = min(len(buf), i + len(sig))
    if i < len(buf):
        buf[i:j] += sig[: j - i]


def build(mood="lofi", seconds=30.0, seed=3):
    cfg = MOODS.get(mood, MOODS["lofi"])
    beat = 60.0 / cfg["bpm"]
    bar = 4 * beat
    bars = max(2, int(seconds / bar) + 1)
    buf = np.zeros(int(bars * bar * SR))
    np.random.seed(seed)

    for b in range(bars):
        t0 = b * bar
        for m in cfg["chords"][b % 4]:
            _add(buf, _note(440.0 * 2 ** ((m - 69) / 12), bar * 1.05, 0.045, 0.004), t0)
        for beat_idx in (0, 2):
            sig = _note(440.0 * 2 ** ((cfg["bass"][b % 4] - 69) / 12), beat * 0.9, 0.20)
            _add(buf, sig * np.linspace(1, 0.3, len(sig)), t0 + beat_idx * beat)
        for beat_idx in range(4):
            if beat_idx in (0, 2):
                n = int(0.28 * SR)
                t = np.arange(n) / SR
                f = 120 * np.exp(-t * 28) + 42
                k = np.sin(2 * np.pi * f * t) * np.exp(-t * 14) * 0.55 * cfg["drums"]
                _add(buf, k, t0 + beat_idx * beat)
            else:
                _add(buf, _noise(int(0.16 * SR), 0.16 * cfg["drums"], 0.55), t0 + beat_idx * beat)
        for e in range(8):
            _add(buf, _noise(int(0.03 * SR), 0.05 * cfg["drums"], 0.85), t0 + e * beat / 2)

    b = np.copy(buf)
    for _ in range(2):
        b[1:] = 0.75 * b[1:] + 0.25 * b[:-1]
    fi, fo = int(0.8 * SR), int(1.4 * SR)
    b[:fi] *= np.linspace(0, 1, fi)
    b[-fo:] *= np.linspace(1, 0, fo)
    peak = np.max(np.abs(b)) or 1
    return b / peak * 0.6


def write(path, mood="lofi", seconds=30.0, seed=3):
    pcm = (build(mood, seconds, seed) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "music.wav"
    mood = sys.argv[2] if len(sys.argv) > 2 else "lofi"
    secs = float(sys.argv[3]) if len(sys.argv) > 3 else 30.0
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    write(out, mood, secs, seed)
    print("wrote", out)
