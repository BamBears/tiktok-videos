"""Sound design + original score + narration mix for the Stalingrad test episode.
Everything is synthesized here (no third-party audio), so it is safe for commercial use."""
import json, numpy as np, soundfile as sf
from scipy import signal

SR = 48000
TM = json.load(open('/home/claude/ep2/timings.json'))
DUR = TM['duration']
N = int(DUR * SR) + SR
rng = np.random.default_rng(7)


def wt(word, n=0):
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.,').lower() == word.lower():
                if k == n:
                    return w['s']
                k += 1
    raise KeyError(word)


def filt(x, kind, fc, order=4):
    sos = signal.butter(order, fc, kind, fs=SR, output='sos')
    return signal.sosfilt(sos, x)


def tt(d):
    return np.arange(int(d * SR)) / SR


def norm(x):
    m = np.max(np.abs(x))
    return x / m if m > 0 else x


class Bus:
    def __init__(self):
        self.b = np.zeros((N, 2))

    def add(self, x, t0, g=1.0, pan=0.0):
        i = int(t0 * SR)
        if i >= N:
            return
        x = x[:N - i]
        th = (pan + 1) * np.pi / 4
        self.b[i:i + len(x), 0] += x * g * np.cos(th)
        self.b[i:i + len(x), 1] += x * g * np.sin(th)


# ------------------------------------------------------------------ sound effects
def boom(d=3.2, big=1.0):
    t = tt(d); n = len(t)
    f = 28 + 50 * np.exp(-t * 7)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.0)
    nz = rng.standard_normal(n)
    body = filt(nz, 'low', 900) * np.exp(-t * 3.0)
    crack = filt(nz, 'high', 2500) * np.exp(-t * 30)
    rumble = filt(rng.standard_normal(n), 'low', 180) * np.exp(-t * 0.8)
    att = np.minimum(1, t / 0.004)
    return norm((sub * 1.1 + norm(body) * 0.9 + norm(crack) * 0.55 * big + norm(rumble) * 0.8) * att)


def gunshot(d=0.9):
    t = tt(d); n = len(t)
    nz = rng.standard_normal(n)
    crack = filt(nz, 'high', 1800) * np.exp(-t * 55)
    body = filt(nz, 'low', 1400) * np.exp(-t * 14)
    tail = filt(rng.standard_normal(n), 'low', 600) * np.exp(-t * 5) * 0.35
    thump = np.sin(2 * np.pi * (90 * t - 40 * t * t)) * np.exp(-t * 20)
    return norm(norm(crack) * 0.9 + norm(body) * 0.7 + norm(tail) * 0.4 + thump * 0.5)


def siren(d):
    t = tt(d)
    u = t / d
    f = 520 + 650 * np.sin(np.pi * np.clip(u * 1.1, 0, 1)) ** 0.8 + 18 * np.sin(2 * np.pi * 7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)
    env = np.sin(np.pi * u) ** 1.5
    return norm(filt(x, 'low', 3500) * env)


def whistle(d):
    t = tt(d); u = t / d
    f = 1900 - 1250 * u
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.3 + 0.7 * u) * np.minimum(1, (d - t) / 0.03)
    return norm(x)


def whoosh(d=0.7, up=True):
    t = tt(d); n = len(t)
    nz = rng.standard_normal(n)
    out = np.zeros(n)
    k = 12
    for i in range(k):
        a, b = i * n // k, (i + 1) * n // k
        fc = 300 + (i / k if up else 1 - i / k) * 3500
        out[a:b] = filt(nz, 'band', [fc * 0.6, fc * 1.4], 2)[a:b]
    env = np.sin(np.pi * t / d) ** 2
    return norm(out * env)


def wind(d, gust=1.0):
    t = tt(d); n = len(t)
    nz = rng.standard_normal(n)
    low = filt(nz, 'low', 500)
    howl = filt(rng.standard_normal(n), 'band', [350, 950], 2)
    lfo = 0.55 + 0.45 * np.sin(2 * np.pi * 0.35 * t + 1) * gust
    env = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.8)
    return norm((norm(low) * 0.6 + norm(howl) * 0.8) * lfo * env)


def crackle(d, rate=35):
    t = tt(d); n = len(t)
    out = filt(rng.standard_normal(n), 'low', 700) * 0.25
    pops = np.zeros(n)
    idx = rng.integers(0, n, int(rate * d))
    pops[idx] = rng.uniform(0.3, 1.0, len(idx)) * rng.choice([-1, 1], len(idx))
    pops = filt(pops, 'high', 1500)
    k = np.exp(-np.arange(int(0.01 * SR)) / (0.002 * SR))
    pops = np.convolve(pops, k)[:n]
    env = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4)
    return norm((out + norm(pops) * 0.9) * env)


def squeak():
    t = tt(0.32); out = np.zeros(len(t))
    for j in range(3):
        a = int(j * 0.1 * SR); L = int(0.06 * SR)
        tl = np.arange(L) / SR
        f = 3200 + 1600 * tl / 0.06
        out[a:a + L] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tl / 0.06)
    return norm(out)


def thud():
    t = tt(0.6)
    x = np.sin(2 * np.pi * (85 * t - 30 * t * t)) * np.exp(-t * 12) + filt(rng.standard_normal(len(t)), 'low', 350) * np.exp(-t * 15) * 0.5
    return norm(x)


def plop():
    t = tt(1.0)
    x = np.sin(2 * np.pi * np.cumsum(320 * np.exp(-t * 10) + 90) / SR) * np.exp(-t * 14)
    hiss = filt(rng.standard_normal(len(t)), 'high', 3000) * np.exp(-t * 3.5) * np.minimum(1, t / 0.05)
    return norm(x * 0.9 + norm(hiss) * 0.35)


def crunch():
    t = tt(0.14); n = len(t)
    g = (rng.random(n) < 0.18) * rng.uniform(0.3, 1, n)
    x = filt(g * rng.standard_normal(n), 'band', [900, 4000], 2) * np.exp(-t * 22)
    return norm(x)


def hit(big=1.0):
    t = tt(2.2)
    sub = np.sin(2 * np.pi * np.cumsum(38 + 40 * np.exp(-t * 9)) / SR) * np.exp(-t * 2.4)
    tr = filt(rng.standard_normal(len(t)), 'low', 2500) * np.exp(-t * 40)
    ring = np.sin(2 * np.pi * 220 * t) * np.exp(-t * 3) * 0.12
    return norm(sub + norm(tr) * 0.5 * big + ring)


# ------------------------------------------------------------------ original score
def score():
    t = np.arange(N) / SR

    def saw(f, det=0.0):
        ph = (t * f * (1 + det)) % 1.0
        return 2 * ph - 1

    dark = sum(saw(f, d) for f, d in [(55, 0), (55, 0.004), (82.41, -0.003), (110, 0.002)])
    dark = filt(dark, 'low', 520)
    minor = sum(saw(f, d) for f, d in [(110, 0.002), (130.81, -0.002), (164.81, 0.003), (220, -0.001)])
    minor = filt(minor, 'low', 900)

    def env(points):
        xs, ys = zip(*points)
        return np.interp(t, xs, ys)

    e_dark = env([(0, 0), (0.8, 0.6), (7.3, 0.5), (11.5, 0.9), (16.3, 1.0), (41.0, 1.0), (47.0, 0.5), (DUR, 0.0)])
    e_minor = env([(0, 0.5), (7.0, 0.3), (41.0, 0.2), (47.0, 0.7), (56.0, 0.8), (DUR - 0.3, 0.6), (DUR + 0.3, 0)])
    swell = 0.75 + 0.25 * np.sin(2 * np.pi * t / 6.0)
    mus = norm(dark) * e_dark * swell + norm(minor) * e_minor
    # war drums: 80 bpm through the battle, half-time in the pocket
    drums = np.zeros(N)
    beat = 60 / 80
    k = 0
    tb = 16.3
    while tb < 41.0:
        if True:
            g = 0.9 if (k % 4 == 0) else 0.55
            x = hit(0.6) * g
            i = int(tb * SR)
            drums[i:i + len(x)] += x[:N - i]
        tb += beat
        k += 1
    return norm(mus) * 0.85 + norm(drums) * 0.6


# ------------------------------------------------------------------ build the mix
def main():
    sfx = Bus()
    def rumble(d, k=1.0):
        t = tt(d); n = len(t)
        x = filt(rng.standard_normal(n), 'low', 120) + 0.5 * np.sin(2 * np.pi * 34 * t) * (1 + 0.3 * np.sin(2 * np.pi * 3 * t))
        env = np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.5)
        return norm(x * env * k)
    # A: ash and dust
    sfx.add(wind(5.4, 0.3), 0.0, 0.18)
    # B: map
    sfx.add(whoosh(0.6), 4.95, 0.28)
    sfx.add(hit(1.0), wt('79') - 0.05, 0.5)
    # C: the warning quake
    sfx.add(whoosh(0.5), 7.05, 0.2)
    sfx.add(hit(0.8), wt('Seventeen') - 0.05, 0.4)
    sfx.add(rumble(1.8), wt('earthquake') - 0.1, 0.8)
    sfx.add(boom(1.8, 0.6), wt('earthquake') + 0.65, 0.55, 0.1)
    sfx.add(thud(), wt('earthquake') + 0.85, 0.5)
    sfx.add(whoosh(0.5), wt('rebuilt') - 0.1, 0.22)
    sfx.add(rumble(2.4, 0.6), wt('Nobody') + 0.4, 0.35)
    # D: eruption
    sfx.add(boom(4.5, 1.3), wt('exploded'), 1.0)
    sfx.add(rumble(8.0), wt('exploded') + 0.3, 0.55)
    for tl in (wt('exploded') + 1.2, wt('exploded') + 2.3, wt('column') + 1.9, wt('33') + 0.8, wt('Nearly') + 0.4):
        sfx.add(gunshot(1.2), tl, 0.35, rng.uniform(-0.5, 0.5))
        sfx.add(boom(1.6, 0.4), tl + 0.05, 0.3)
    sfx.add(hit(1.0), wt('33') - 0.1, 0.5)
    sfx.add(hit(0.7), wt('Nearly'), 0.4)
    # E: stones from the sky
    sfx.add(crackle(9.6, 90), 24.35, 0.35)
    sfx.add(rumble(9.6, 0.5), 24.35, 0.25)
    sfx.add(boom(2.2, 0.8), wt('Roofs') + 0.42, 0.65, 0.15)
    sfx.add(thud(), wt('cracked'), 0.7)
    sfx.add(gunshot(0.4), wt('cracked'), 0.35)
    # F: the surge
    sfx.add(rumble(7.0, 1.0), 34.0, 0.75)
    sfx.add(wind(7.0, 1.0), 34.0, 0.45)
    sfx.add(whoosh(1.4, up=True), 39.6, 0.5)
    # G: Herculaneum
    sfx.add(whoosh(0.6), 40.9, 0.35)
    sfx.add(hit(1.0), wt('hot') - 0.1, 0.45)
    hiss = filt(rng.standard_normal(int(1.4 * SR)), 'high', 4000) * np.minimum(1, tt(1.4) / 0.1) * np.exp(-tt(1.4) * 1.5)
    sfx.add(norm(hiss), wt('brain'), 0.25)
    sfx.add(hit(0.6), wt('glass') - 0.15, 0.4)
    # H: buried
    sfx.add(whoosh(0.6), 46.8, 0.2)
    sfx.add(crackle(2.0, 60), wt('buried') - 0.2, 0.2)
    sfx.add(wind(4.5, 0.4), 51.0, 0.15)
    # I: 1863
    sfx.add(whoosh(0.5), 55.75, 0.2)
    sfx.add(hit(1.0), wt('1863') - 0.05, 0.5)
    pour = filt(rng.standard_normal(int(2.0 * SR)), 'band', [300, 1800], 2) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt(2.0))) * np.minimum(1, tt(2.0) / 0.1) * np.minimum(1, (2.0 - tt(2.0)) / 0.3)
    sfx.add(norm(pour), wt('poured'), 0.22)
    # J: they came back
    for k in range(10):
        sfx.add(thud(), 61.2 + k * 0.17 + rng.uniform(0, 0.08), 0.12, rng.uniform(-0.5, 0.5))
    sfx.add(hit(0.8), wt('back') - 0.05, 0.4)
    sfx.add(boom(3.0, 0.2), 65.05, 0.35)

    # light room reverb on effects
    ir_t = tt(0.9)
    ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 6)
    ir = filt(ir, 'low', 4000); ir /= np.sqrt(np.sum(ir ** 2))
    wet = np.stack([signal.fftconvolve(sfx.b[:, c], ir)[:N] for c in (0, 1)], 1)
    fx = sfx.b + 0.22 * wet

    # narration
    nar, nsr = sf.read('/home/claude/ep2/narration.wav')
    nar = signal.resample_poly(nar, SR // nsr if SR % nsr == 0 else SR, 1 if SR % nsr == 0 else nsr)
    voice = np.zeros(N); voice[:len(nar)] = nar[:N]
    # ducking envelope from the voice
    e = np.abs(voice)
    e = signal.sosfiltfilt(signal.butter(2, 6, 'low', fs=SR, output='sos'), e)
    e = np.clip(e / (np.max(e) * 0.25), 0, 1)
    duck_m = 1 - 0.55 * e
    duck_fx = 1 - 0.35 * e

    mus = score()
    mix = np.zeros((N, 2))
    mix += np.stack([voice, voice], 1) * 1.0
    mix += np.stack([mus, mus], 1) * 0.13 * duck_m[:, None]
    mix += fx * 0.55 * duck_fx[:, None]
    # fade out
    fo = np.clip((DUR - np.arange(N) / SR) / 0.6, 0, 1)
    mix *= fo[:, None]
    mix = mix[:int(DUR * SR)]
    mix = mix / np.max(np.abs(mix)) * 0.95
    sf.write('/home/claude/ep2/mix_raw.wav', mix, SR, subtype='PCM_24')
    print('mix written', mix.shape[0] / SR, 's')


if __name__ == '__main__':
    main()
