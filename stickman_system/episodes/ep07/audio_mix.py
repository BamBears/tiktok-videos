"""Sound design + original score + narration mix for episode 7 (Halifax Explosion).
Everything is synthesized here (no third-party audio), so it is safe for commercial use."""
import json, numpy as np, soundfile as sf
from scipy import signal

SR = 48000
TM = json.load(open('/home/claude/ep07/timings.json'))
DUR = TM['duration'] + 1.0
N = int(DUR * SR) + SR
rng = np.random.default_rng(7)


def wt(word, n=0):
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.,?!:').lower() == word.lower():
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
    dark = filt(dark, 'low', 480)
    tense = sum(saw(f, d) for f, d in [(110, 0.002), (116.54, -0.002), (164.81, 0.003), (220, -0.001)])
    tense = filt(tense, 'low', 900)
    pulse = np.sin(2 * np.pi * 880 * t) * (np.sin(2 * np.pi * 4 * t) > 0.6)
    pulse = filt(pulse, 'low', 2500)

    def env(points):
        xs, ys = zip(*points)
        return np.interp(t, xs, ys)

    B = wt('explodes')
    e_dark = env([(0, 0.8), (16, 0.9), (B - 0.1, 1.0), (B + 3, 0.9), (60, 0.8), (62.5, 0.4), (DUR, 0.0)])
    e_tense = env([(0, 0.4), (18, 0.6), (27, 0.8), (B - 0.3, 1.0), (B + 1, 0.5), (48, 0.8), (54, 0.7), (60, 0.2), (DUR, 0)])
    e_pulse = env([(0, 0), (20, 0), (22, 0.5), (B - 0.2, 0.9), (B, 0), (DUR, 0)])
    swell = 0.75 + 0.25 * np.sin(2 * np.pi * t / 6.0)
    mus = norm(dark) * e_dark * swell + norm(tense) * e_tense + norm(pulse) * e_pulse * 0.35
    drums = np.zeros(N)
    beat = 60 / 100
    k = 0
    tb = 0.3
    while tb < 62.0:
        if not (34.8 < tb < wt('explodes') + 0.6 or 50.8 < tb < 53.6):
            g = 0.95 if (k % 4 == 0) else (0.7 if k % 2 == 0 else 0.45)
            x = hit(0.5) * g
            i = int(tb * SR)
            drums[i:i + len(x)] += x[:N - i]
        tb += beat
        k += 1
    return norm(mus) * 0.85 + norm(drums) * 0.5


# ------------------------------------------------------------------ build the mix
def main():
    sfx = Bus()

    def sweep(d, f0, f1):
        t = tt(d); f = f0 * (f1 / f0) ** (t / d)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
        env = np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.3)
        return norm(x * env)

    def tick():
        t = tt(0.08)
        return norm(filt(rng.standard_normal(len(t)), 'band', [2000, 6000], 2) * np.exp(-t * 90))

    def rumble(d):
        t = tt(d); n = len(t)
        x = filt(rng.standard_normal(n), 'low', 90) + 0.6 * np.sin(2 * np.pi * 31 * t)
        return norm(x * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.8))

    def roar(d, fc=380):
        t = tt(d); n = len(t)
        x = filt(rng.standard_normal(n), 'low', fc) + 0.5 * filt(rng.standard_normal(n), 'band', [150, 900], 2)
        lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.7 * t)
        return norm(x * lfo * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.6))

    def creak(d=1.4, f0=70):
        t = tt(d)
        f = f0 + 25 * np.sin(2 * np.pi * 0.9 * t) + 15 * t
        x = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * (rng.random(len(t)) < 0.5))
        x = filt(x, 'band', [200, 1600], 2)
        return norm(x * np.sin(np.pi * t / d) ** 0.7)

    def bell(f=392):
        t = tt(3.0)
        x = sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * dcy) for r, a, dcy in [(1, 1, 1.1), (2.0, 0.5, 1.6), (2.4, 0.35, 2.2), (3.0, 0.25, 2.8), (4.2, 0.15, 3.5)])
        return norm(x * np.minimum(1, t / 0.003))

    def ping(f=2400):
        t = tt(0.5)
        return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 14) + 0.4 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 20))

    def gush(d=2.5):
        t = tt(d); n = len(t)
        x = filt(rng.standard_normal(n), 'low', 600) * (1 - np.exp(-t * 6)) * np.exp(-t * 0.8)
        gl = np.sin(2 * np.pi * np.cumsum(90 + 40 * np.sin(2 * np.pi * 5 * t)) / SR) * 0.3
        return norm(x + gl * np.exp(-t))

    def squelch():
        t = tt(0.45)
        f = 160 + 300 * t / 0.45
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) + filt(rng.standard_normal(len(t)), 'low', 700) * np.exp(-t * 10) * 0.6
        return norm(x)

    def chirp():
        t = tt(0.25)
        out = np.zeros(len(t))
        for j in range(3):
            a = int(j * 0.07 * SR); L = int(0.05 * SR); tl = np.arange(L) / SR
            f = 3600 + 1400 * np.sin(np.pi * tl / 0.05)
            out[a:a + L] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tl / 0.05)
        return norm(out)

    def clang(f=900):
        t = tt(0.6)
        x = sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * d) for r, a, d in [(1, 1, 9), (2.76, 0.6, 12), (5.4, 0.4, 16), (8.9, 0.25, 20)])
        x += filt(rng.standard_normal(len(t)), 'high', 2500) * np.exp(-t * 60) * 0.8
        return norm(x)

    def battle(d, dens=6):
        out = np.zeros(int(d * SR) + SR)
        tc = 0.0
        while tc < d:
            c = clang(float(rng.uniform(700, 1500))) * rng.uniform(0.3, 1.0)
            i = int(tc * SR); out[i:i + len(c)] += c[:len(out) - i]
            tc += rng.exponential(1 / dens)
        return norm(out[:int(d * SR)] + 0.6 * roar(d, 500))

    def march(d, bpm=120):
        out = np.zeros(int(d * SR) + SR)
        tc = 0.0
        while tc < d:
            th = thud(); cr = crunch(); x = th * 0.7; x[:len(cr)] += cr * 0.5
            i = int(tc * SR); out[i:i + len(x)] += x[:len(out) - i]
            tc += 60 / bpm
        return norm(out[:int(d * SR)])

    # A: hook
    import sys
    sys.path.insert(0, '/home/claude/ep07'); sys.path.insert(0, '/home/claude/ep')
    import ep07
    cuts = [sc[0] for sc in ep07.SCENES[1:]]
    for i, c in enumerate(cuts):
        sfx.add(whoosh(0.45, i % 2 == 0), c - 0.12, 0.2, (-1) ** i * 0.3)
    A = sfx.add
    A(hit(1.0), 0.1, 0.45); A(boom(2.0, 0.5), wt('blast'), 0.35)
    A(wind(3.0, 0.6), 4.3, 0.12); A(bell(196), wt('harbor') - 0.2, 0.2)
    A(hit(0.7), wt('floating'), 0.35); A(thud(), wt('tnt') + 0.2, 0.55); A(thud(), wt('picric') + 0.05, 0.55)
    for i in range(6): A(clang(500 + 60 * i), wt('barrels') + 0.12 * i, 0.18)
    A(sweep(1.0, 300, 700), wt('another'), 0.1)
    A(boom(1.4, 1.0), wt('crunch'), 0.4); A(clang(420), wt('crunch'), 0.45); A(crunch(), wt('crunch') + 0.05, 0.5)
    A(crackle(3.0, 60), wt('sparks'), 0.28)
    for i in range(6): A(gush(0.35), wt('lifeboats') + 0.22 * i, 0.15)
    A(ping(1500), wt('knows'), 0.2); A(sweep(1.0, 120, 500), wt('knows'), 0.15)
    A(march(1.6, 160), wt('walk') - 0.3, 0.2); A(ping(2600), wt('kids'), 0.2)
    A(hit(0.6), wt('vince'), 0.3)
    for i in range(14): A(tick(), wt('taps') + i * 0.075 + 0.03 * (i % 3), 0.35)
    A(roar(1.5, 500), wt('stop') - 0.1, 0.2); A(siren(1.4), wt('incoming') - 0.2, 0.1)
    A(bell(131), wt('goodbye'), 0.4)
    for i in range(4): A(tick(), wt('9:04') + 0.25 * i, 0.5)
    B = wt('explodes')
    A(boom(3.6, 1.0), B, 1.0); A(boom(3.0, 0.8), B + 0.18, 0.6); A(rumble(3.0), B, 0.4)
    A(hit(1.0), wt('flattened'), 0.4)
    for i in range(16): A(tick(), wt('12,000') + 0.06 * i, 0.18)
    A(whistle(1.0), wt('anchor'), 0.2); A(clang(300), wt('anchor') + 1.15, 0.4)
    for i in range(14): A(ping(float(2600 + 190 * i)), wt('turns') + 0.04 * i, 0.12)
    A(crunch(), wt('turns'), 0.5); A(hit(0.6), wt('blinded'), 0.3)
    A(roar(2.6, 700), wt('wave') - 0.3, 0.45); A(gush(2.2), wt('drags'), 0.3)
    A(bell(98), wt('1,700'), 0.4); A(bell(131), wt('9,000'), 0.3)
    A(boom(2.0, 0.3), wt('worse'), 0.35); A(wind(5.6, 1.0), wt('blizzard') - 0.3, 0.3)
    A(roar(1.8, 450), wt('boston') - 0.1, 0.2)
    for i, f in enumerate((523, 659, 784, 1047)): A(bell(f), wt('christmas') + 0.22 * i, 0.22)
    A(bell(523), wt('thank'), 0.3); A(bell(784), wt('thank') + 0.2, 0.2)
    A(hit(0.8), ep07.TEND, 0.4)

    # light room reverb on effects
    ir_t = tt(0.9)
    ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 6)
    ir = filt(ir, 'low', 4000); ir /= np.sqrt(np.sum(ir ** 2))
    wet = np.stack([signal.fftconvolve(sfx.b[:, c], ir)[:N] for c in (0, 1)], 1)
    fx = sfx.b + 0.22 * wet

    nar, nsr = sf.read('/home/claude/ep07/narration.wav')
    nar = signal.resample_poly(nar, SR // nsr if SR % nsr == 0 else SR, 1 if SR % nsr == 0 else nsr)
    voice = np.zeros(N); voice[:len(nar)] = nar[:N]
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
    fo = np.clip((DUR - np.arange(N) / SR) / 0.6, 0, 1)
    mix *= fo[:, None]
    mix = mix[:int(DUR * SR)]
    mix = mix / np.max(np.abs(mix)) * 0.95
    sf.write('/home/claude/ep07/mix_raw.wav', mix, SR, subtype='PCM_24')
    print('mix written', mix.shape[0] / SR, 's')


if __name__ == '__main__':
    main()
