#!/usr/bin/env python3
"""Original music for the counter film, made from sine waves and noise (no samples, no licences).
96 beats a minute: a bar is 2.5 s, so every scene change (7.5, 20, 32.5, 45, 52.5 s) falls on a bar.
  uv run --with numpy make_audio.py out.wav
"""
import sys
import wave

import numpy as np

SR, LEN, BEAT = 48000, 60, .625
BAR, N = 4 * BEAT, SR * LEN
rng, mix = np.random.default_rng(7), np.zeros((SR * (LEN + 4), 2))


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def add(sig, t, gain, pan=0.):
    i = int(t * SR)
    for c, g in enumerate((np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4))):
        mix[i:i + len(sig), c] += sig[:len(mix) - i] * gain * g


def pad(notes, t, d, gain):
    x = np.arange(int((d + 1) * SR)) / SR
    env = np.minimum(1, x / .7) * np.clip((d + 1 - x) / 1.2, 0, 1)
    for k, m in enumerate(notes):
        for det, pan in ((-.05, -.6), (.05, .6)):
            add(sum(np.sin(2 * np.pi * hz(m + det) * h * x + k) / h ** 2 for h in (1, 2, 3)) * env, t, gain, pan)


def pluck(m, t, gain, pan=0.):
    x = np.arange(int(1.6 * SR)) / SR
    s = sum(np.sin(2 * np.pi * hz(m) * h * x) * np.exp(-x * (2.4 + 1.8 * h)) / h for h in range(1, 7)) * np.minimum(1, x / .004)
    for k, g in enumerate((1, .35, .14)):                    # soft echo
        add(s, t + k * BEAT * .75, gain * g, pan if k % 2 == 0 else -pan)


def kick(t, gain):
    x = np.arange(int(.3 * SR)) / SR
    add(np.sin(2 * np.pi * (46 * x + 8 * (1 - np.exp(-x * 30)))) * np.exp(-x * 12), t, gain)


def tick(t, gain, pan):
    x = np.arange(int(.04 * SR)) / SR
    add(np.diff(rng.standard_normal(len(x) + 1)) * np.exp(-x * 120), t, gain, pan)


CH = [(45, 57, 60, 64), (41, 57, 60, 65), (48, 55, 60, 64), (43, 55, 59, 62)]     # Am F C G
TUNE = [(76, 0, 72, 0, 69, 0, 72, 0), (77, 0, 72, 0, 69, 0, 72, 0), (79, 0, 76, 0, 72, 0, 76, 0), (74, 0, 71, 0, 67, 0, 71, 0)]
for b in range(23):
    t, ch = b * BAR, CH[b % 4]
    quiet = b < 3 or 10 <= b < 13                            # scene 1, and the moment the picture is dropped
    pad(ch[1:], t, BAR, .045)
    pad(ch[:1], t, BAR, .07)
    if not quiet:
        for k in range(4):
            kick(t + k * BEAT, .34 if k % 2 == 0 else .2)
        for k in range(8):
            tick(t + (k + .5) * BEAT / 2, .03, .4 if k % 2 else -.4)
    for k, m in enumerate(TUNE[b % 4]):
        if m and (not quiet or k in (0, 4)):
            pluck(m, t + k * BEAT / 2, .12, .35 if k % 4 else -.35)
pad((48, 55, 60, 64, 67), 57.5, 1.6, .05)
for k, m in enumerate((72, 76, 79, 84)):
    pluck(m, 57.5 + k * BEAT / 2, .12, -.3 + .2 * k)

out = mix[:N] * np.interp(np.arange(N) / SR, [0, .4, 58, 59.9, 60], [0, 1, 1, 0, 0])[:, None]
out = np.tanh(out / np.abs(out).max() * 1.2) * .6
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((out * 32767).astype("<i2").tobytes())
