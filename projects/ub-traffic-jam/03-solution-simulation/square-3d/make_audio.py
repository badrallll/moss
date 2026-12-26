#!/usr/bin/env python3
"""Original soundtrack for square-3d.mp4, synthesised from scratch (no samples, no licences).
96 bpm, so one bar = 2.5 s and every scene change (5, 15, 25, 40 s) falls on a bar line.

  uv run --with numpy make_audio.py out.wav
"""
import sys
import wave

import numpy as np

SR, LEN, BEAT = 48000, 46.0, 0.625
BAR = 4 * BEAT
N = int(SR * LEN)
rng = np.random.default_rng(4)
mix, wet = np.zeros((N, 2)), np.zeros((N, 2))      # dry bus, reverb send
hz = lambda m: 440 * 2 ** ((m - 69) / 12)  # noqa: E731


def add(sig, t, gain=1.0, pan=0.0, send=0.0):
    i = int(t * SR)
    sig = sig[:max(0, N - i)]
    st = np.stack([sig * np.cos((pan + 1) * np.pi / 4), sig * np.sin((pan + 1) * np.pi / 4)], 1) * gain
    mix[i:i + len(sig)] += st
    wet[i:i + len(sig)] += st * send


def band(x, lo, hi):                                # smooth band filter in the frequency domain
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (f / hi) ** 6) * np.sqrt(1 - 1 / (1 + (f / lo) ** 6)), len(x))


def env(n, a, r):
    e = np.ones(n); a, r = int(a * SR), int(r * SR)
    e[:a] = np.linspace(0, 1, a) ** 2; e[-r:] *= np.linspace(1, 0, r) ** 2
    return e


def pad(notes, t, d, gain, bright):
    n = int((d + .5) * SR); x = np.arange(n) / SR
    for k, m in enumerate(notes):
        for det, pan in ((-.06, -.6), (.06, .6)):
            f = hz(m + det); s = sum(np.sin(2 * np.pi * f * h * x + k + h) / h ** (2.4 - bright) for h in range(1, 7))
            add(s * env(n, .35, .6), t, gain, pan, .5)


def pluck(m, t, gain=.2, pan=0., d=1.6):            # soft plucked string
    x = np.arange(int(d * SR)) / SR; f = hz(m)
    s = sum(np.sin(2 * np.pi * f * h * (1 + .0003 * h * h) * x) * np.exp(-x * (2.2 + 1.7 * h)) / h for h in range(1, 9))
    add(s * np.minimum(1, x / .003), t, gain, pan, .45)


def bass(m, t, d, gain=.34):
    n = int(d * SR); x = np.arange(n) / SR; f = hz(m)
    add((np.sin(2 * np.pi * f * x) + .35 * np.sin(4 * np.pi * f * x) + .12 * np.sin(6 * np.pi * f * x)) * env(n, .008, .08), t, gain)


def kick(t, gain=.6):
    x = np.arange(int(.32 * SR)) / SR
    add(np.sin(2 * np.pi * (48 * x + 9 * (1 - np.exp(-x * 28)))) * np.exp(-x * 11), t, gain)


def noise(t, d, lo, hi, decay, gain, pan=0., send=0.):
    n = int(d * SR); x = np.arange(n) / SR
    add(band(rng.standard_normal(n), lo, hi) * np.exp(-x * decay), t, gain, pan, send)


def horn(t, d, f, gain, pan):                       # two-tone car horn, far away
    n = int(d * SR); x = np.arange(n) / SR
    s = sum(np.sign(np.sin(2 * np.pi * g * x)) for g in (f, f * 1.26))
    add(band(s, 300, 1500) * env(n, .015, .05), t, gain, pan, .8)


def passby(t, gain, d=1.5, way=1):                  # a car driving past, left to right or back
    n = int(d * SR); x = np.linspace(-1, 1, n); s = band(rng.standard_normal(n), 140, 1100) * np.exp(-(x * 2.6) ** 2)
    p = (x * way * .9 + 1) * np.pi / 4; i = int(t * SR); m = min(n, N - i)
    mix[i:i + m] += (np.stack([s * np.cos(p), s * np.sin(p)], 1) * gain)[:m]


def curve(points):
    t, v = zip(*points)
    return np.interp(np.arange(N) / SR, t, v)


# --- traffic bed: idling engines, heavy "today", nearly gone after the fixes
x = np.arange(N) / SR
idle = band(rng.standard_normal(N), 45, 260) * (1 + .35 * np.sin(2 * np.pi * 11 * x) * np.sin(2 * np.pi * .37 * x))
idle2 = band(rng.standard_normal(N), 45, 300)
lvl = curve([(0, 0), (1.5, .5), (5, .7), (6, 1), (14.4, 1.1), (15.4, .22), (40, .2), (45, 0), (46, 0)])
mix[:, 0] += idle * lvl * .30; mix[:, 1] += (idle * .5 + idle2 * .7) * lvl * .30
for t, d, f, p in ((5.9, .28, 392, -.7), (6.3, .55, 392, -.7), (8.45, .4, 440, .6), (10.1, .2, 349, .1), (10.4, .2, 349, .1), (10.7, .7, 349, .1), (12.6, .45, 466, -.4), (13.5, .8, 415, .7)):
    horn(t, d, f, .045, p)

# --- music: (bar, bass, chord)
Am, F, Dm, E = (45, (57, 60, 64)), (41, (57, 60, 65)), (38, (57, 62, 65)), (40, (56, 59, 64))
C, G = (36, (60, 64, 67)), (43, (59, 62, 67))
bars = [Am, F, Am, F, Dm, E, C, G, Am, F, C, G, Am, F, C, G]
for b, (lo, ch) in enumerate(bars):
    t = b * BAR
    good, full = b >= 6, b >= 10
    pad(ch, t, BAR, .030 if not good else .034, .25 if not good else .7)
    if b < 2:
        for k, m in ((0, 69), (1.5, 72), (3, 76)):
            pluck(m, t + k * BEAT, .13, .2)
    elif not good:                                  # stuck: one low pulse and a ticking clock
        for k in range(8):
            bass(lo - (0 if lo < 43 else 0), t + k * BEAT / 2, .2, .20 if k % 2 else .28)
        for k in range(4):
            noise(t + k * BEAT, .04, 3500, 9000, 90, .10, .3)
    else:                                           # moving
        for k, d in ((0, 1.4), (1.5, .45), (2, .9), (3, .45), (3.5, .45)):
            bass(lo + (12 if lo < 38 else 0), t + k * BEAT, d * BEAT, .30)
        for k in (0, 2) if not full else (0, 1.5, 2):
            kick(t + k * BEAT, .55)
        for k in (1, 3):
            noise(t + k * BEAT, .22, 900, 6500, 22, .16, 0, .35)
        for k in range(8):
            noise(t + k * BEAT / 2, .05, 6500, 15000, 75, .09 if k % 2 else .05, -.3)
        tune = [[76, None, 79, 81, None, 79, 76, 74], [74, None, 76, 79, None, 76, 74, 72], [72, None, 74, 76, 79, None, 76, 74], [72, 74, None, 76, None, 74, 72, 69]]
        for k, m in enumerate(tune[(b - 6) % 4]):   # pentatonic melody
            if m:
                pluck(m, t + k * BEAT / 2, .17, .25)
        if full:
            for k in range(16):
                pluck(ch[k % 3] + 12, t + k * BEAT / 4, .045, -.5 if k % 2 else .5, .5)
# ending: one held chord, resolved
pad((48, 55, 60, 64, 67), 40, 4.6, .034, .6); bass(36, 40, 3.5, .30); kick(40, .55)
for k, m in enumerate((72, 76, 79, 84)):
    pluck(m, 40 + k * BEAT / 2, .18, -.2 + .15 * k, 3)
# scene changes: a rising breath, then cars that finally move
for t in (15, 25, 40):
    n = int(1.4 * SR); add(band(rng.standard_normal(n), 500, 5000) * np.linspace(0, 1, n) ** 3, t - 1.4, .10, 0, .5)
for k, t in enumerate((15.3, 17.4, 19.0, 21.2, 23.3, 26.2, 29.0, 32.1, 35.3, 38.0)):
    passby(t, .30, 1.5, 1 if k % 2 else -1)

# --- small room reverb, soft limit, fades
n = int(1.8 * SR); xr = np.arange(n) / SR
for c in range(2):
    ir = band(rng.standard_normal(n), 200, 5000) * np.exp(-xr * 4.2); ir /= np.sqrt((ir ** 2).sum())
    size = 1 << int(np.ceil(np.log2(N + n)))
    mix[:, c] += .55 * np.fft.irfft(np.fft.rfft(wet[:, c], size) * np.fft.rfft(ir, size), size)[:N]
mix *= curve([(0, 0), (.25, 1), (44, 1), (45.9, 0), (46, 0)])[:, None]
mix = np.tanh(mix / np.abs(mix).max() * 1.1) * .8
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
