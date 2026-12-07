"""Synthesized sound effects, music and mixing for the animated stories (all original, no samples)."""
import json, os
import numpy as np, soundfile as sf
from scipy import signal

SR = 48000
rng = np.random.default_rng(11)


def tt(d):
    return np.arange(int(d * SR)) / SR


def norm(x):
    m = np.max(np.abs(x))
    return x / m if m > 0 else x


def filt(x, kind, fc, order=4):
    return signal.sosfilt(signal.butter(order, fc, kind, fs=SR, output='sos'), x)


class Bus:
    def __init__(self, dur):
        self.N = int(dur * SR) + SR
        self.b = np.zeros((self.N, 2))

    def add(self, x, t0, g=1.0, pan=0.0):
        i = int(t0 * SR)
        if i >= self.N or i < 0:
            return
        x = x[:self.N - i]
        th = (pan + 1) * np.pi / 4
        self.b[i:i + len(x), 0] += x * g * np.cos(th)
        self.b[i:i + len(x), 1] += x * g * np.sin(th)


def whoosh(d=0.6):
    t = tt(d); n = len(t); nz = rng.standard_normal(n); out = np.zeros(n)
    for i in range(12):
        a, b = i * n // 12, (i + 1) * n // 12; fc = 300 + i / 12 * 3200
        out[a:b] = filt(nz, 'band', [fc * 0.6, fc * 1.4], 2)[a:b]
    return norm(out * np.sin(np.pi * t / d) ** 2)


def tap(f=900):
    t = tt(0.25)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 40) + 0.5 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 60)
    x += filt(rng.standard_normal(len(t)), 'band', [1500, 5000], 2) * np.exp(-t * 120) * 0.6
    return norm(x)


def step():
    t = tt(0.18)
    x = filt(rng.standard_normal(len(t)), 'low', 900) * np.exp(-t * 30) + np.sin(2 * np.pi * 90 * t) * np.exp(-t * 35) * 0.6
    return norm(x)


def creak(d=1.0, f0=180):
    t = tt(d)
    f = f0 + 60 * np.sin(2 * np.pi * 1.3 * t) + 40 * t
    x = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * (rng.random(len(t)) < 0.6))
    return norm(filt(x, 'band', [300, 2400], 2) * np.sin(np.pi * t / d) ** 0.6)


def swish(d=0.5):
    t = tt(d)
    return norm(filt(rng.standard_normal(len(t)), 'band', [500, 4000], 2) * np.sin(np.pi * t / d) ** 1.5)


def flop():
    t = tt(0.5)
    x = filt(rng.standard_normal(len(t)), 'low', 500) * np.exp(-t * 12) + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 14) * 0.7
    return norm(x)


def heartbeat(d, bpm=72):
    out = np.zeros(int(d * SR)); beat = 60 / bpm; t0 = 0.0
    while t0 < d - 0.4:
        for off, g in ((0, 1.0), (0.22, 0.7)):
            t = tt(0.25)
            x = np.sin(2 * np.pi * (55 * t - 20 * t * t)) * np.exp(-t * 18) * g
            i = int((t0 + off) * SR); out[i:i + len(x)] += x[:len(out) - i]
        t0 += beat
    return norm(out)


def chirp():
    t = tt(0.25); out = np.zeros(len(t))
    for j in range(3):
        a = int(j * 0.07 * SR); L = int(0.05 * SR); tl = np.arange(L) / SR
        f = 3600 + 1400 * np.sin(np.pi * tl / 0.05)
        out[a:a + L] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tl / 0.05)
    return norm(out)


def squeak(d=0.7):
    t = tt(d)
    f = 1400 + 500 * np.sin(2 * np.pi * 3 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * t))
    return norm(filt(x, 'band', [800, 4000], 2) * np.sin(np.pi * t / d))


def thud():
    t = tt(0.6)
    return norm(np.sin(2 * np.pi * (85 * t - 30 * t * t)) * np.exp(-t * 12) + filt(rng.standard_normal(len(t)), 'low', 350) * np.exp(-t * 15) * 0.5)


def sting(d=3.0):
    t = tt(d)
    x = sum(np.sin(2 * np.pi * f * t + p) for f, p in ((220, 0), (233.1, 1), (311.1, 2), (466.2, 0.5))) * np.exp(-t * 1.2)
    x += filt(rng.standard_normal(len(t)), 'low', 200) * np.exp(-t * 2) * 0.8
    return norm(x * np.minimum(1, t / 0.01))


def boom(d=2.5):
    t = tt(d)
    f = 30 + 45 * np.exp(-t * 7)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) + filt(rng.standard_normal(len(t)), 'low', 160) * np.exp(-t * 1.2) * 0.8
    return norm(x * np.minimum(1, t / 0.005))


def music_box(dur, notes, bpm=84, start=0.0, gain=1.0):
    """notes: list of (beat, midi) pairs, looped until dur."""
    out = np.zeros(int(dur * SR) + SR); beat = 60 / bpm
    loop = max(b for b, _ in notes) + 1
    k = 0
    while True:
        base = start + k * loop * beat
        if base > dur:
            break
        for b, m in notes:
            t0 = base + b * beat
            if t0 > dur:
                break
            f = 440 * 2 ** ((m - 69) / 12); t = tt(1.6)
            x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 4.02 * t) * np.exp(-t * 6)) * np.exp(-t * 3.2)
            i = int(t0 * SR); out[i:i + len(x)] += x[:len(out) - i] * gain
        k += 1
    return out[:int(dur * SR)]


def pad(dur, freqs, lp=900):
    t = tt(dur)
    x = sum(signal.sawtooth(2 * np.pi * f * (1 + 0.003 * i) * t) for i, f in enumerate(freqs))
    return norm(filt(x, 'low', lp)) * (0.8 + 0.2 * np.sin(2 * np.pi * t / 7))


def mix(story_dir, sfx_bus, music, dur, music_gain=0.12, sfx_gain=0.6):
    nar, nsr = sf.read(os.path.join(story_dir, 'narration.wav'))
    nar = signal.resample_poly(nar, SR // nsr, 1) if SR % nsr == 0 else signal.resample(nar, int(len(nar) * SR / nsr))
    N = sfx_bus.N
    voice = np.zeros(N); voice[:min(N, len(nar))] = nar[:N]
    e = np.abs(voice); e = signal.sosfiltfilt(signal.butter(2, 6, 'low', fs=SR, output='sos'), e)
    e = np.clip(e / (np.max(e) * 0.25), 0, 1)
    mus = np.zeros(N); mus[:min(N, len(music))] = music[:N]
    ir_t = tt(0.8); ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 6); ir = filt(ir, 'low', 4000); ir /= np.sqrt(np.sum(ir ** 2))
    wet = np.stack([signal.fftconvolve(sfx_bus.b[:, c], ir)[:N] for c in (0, 1)], 1)
    fx = sfx_bus.b + 0.25 * wet
    out = np.stack([voice, voice], 1) + np.stack([mus, mus], 1) * music_gain * (1 - 0.5 * e)[:, None] + fx * sfx_gain * (1 - 0.3 * e)[:, None]
    fo = np.clip((dur - np.arange(N) / SR) / 0.5, 0, 1)
    out = (out * fo[:, None])[:int(dur * SR)]
    out = out / np.max(np.abs(out)) * 0.95
    raw = os.path.join(story_dir, 'mix_raw.wav'); sf.write(raw, out, SR, subtype='PCM_24')
    os.system(f'ffmpeg -v error -y -i {raw} -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 {os.path.join(story_dir, "mix.wav")}')
    print('mix written', round(len(out) / SR, 2), 's')
