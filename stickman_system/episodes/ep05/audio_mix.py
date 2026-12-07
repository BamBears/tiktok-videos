"""Sound design + original score + narration mix for episode 5 (Battle of Cannae).
Everything is synthesized here (no third-party audio), so it is safe for commercial use."""
import json, numpy as np, soundfile as sf
from scipy import signal

SR = 48000
TM = json.load(open('/home/claude/ep05/timings.json'))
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

    dark = sum(saw(f, d) for f, d in [(49, 0), (49, 0.004), (73.42, -0.003), (98, 0.002)])
    dark = filt(dark, 'low', 520)
    minor = sum(saw(f, d) for f, d in [(98, 0.002), (116.54, -0.002), (146.83, 0.003), (196, -0.001)])
    minor = filt(minor, 'low', 900)
    warm = sum(saw(f, d) for f, d in [(130.81, 0.002), (164.81, -0.002), (196, 0.003), (261.63, -0.001)])
    warm = filt(warm, 'low', 1100)

    def env(points):
        xs, ys = zip(*points)
        return np.interp(t, xs, ys)

    e_dark = env([(0, 0.8), (5.3, 0.9), (14.0, 0.6), (18.0, 0.8), (37.2, 1.0), (42.4, 0.9), (52.2, 0.7), (61.2, 0.6), (69.9, 0.3), (DUR, 0.0)])
    e_minor = env([(0, 0.5), (14.0, 0.5), (18.0, 0.7), (37.2, 0.9), (42.4, 1.0), (52.2, 0.8), (69.9, 0.6), (70.5, 0.2), (DUR + 0.3, 0)])
    e_warm = env([(0, 0), (73.0, 0), (74.5, 0.9), (DUR, 0.9)])
    swell = 0.75 + 0.25 * np.sin(2 * np.pi * t / 6.0)
    mus = norm(dark) * e_dark * swell + norm(minor) * e_minor + norm(warm) * e_warm * 0.8
    drums = np.zeros(N)
    beat = 60 / 96
    k = 0
    tb = 5.4
    while tb < 42.3:
        if not (14.1 < tb < 18.1):
            g = 0.95 if (k % 4 == 0) else (0.7 if k % 2 == 0 else 0.45)
            g *= 0.6 if tb < 18 else 1.0
            x = hit(0.6) * g
            i = int(tb * SR)
            drums[i:i + len(x)] += x[:N - i]
        tb += beat
        k += 1
    return norm(mus) * 0.85 + norm(drums) * 0.6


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
    sfx.add(battle(5.4, 7), 0.0, 0.5)
    sfx.add(rumble(DUR - 1), 0.0, 0.2)
    sfx.add(hit(1.0), wt('single') - 0.05, 0.5)
    sfx.add(hit(0.8), wt('fifty') - 0.05, 0.4)
    sfx.add(boom(2.0, 0.5), wt('butchered'), 0.45)
    sfx.add(whoosh(0.6), 5.15, 0.25)
    # B: the army marches
    sfx.add(march(8.6, 116), 5.4, 0.45)
    sfx.add(wind(8.6, 0.5), 5.4, 0.12)
    sfx.add(hit(0.8), wt('August') - 0.05, 0.4)
    sfx.add(hit(0.5), wt('Cannae') - 0.05, 0.3)
    tk = wt('eighty')
    while tk < wt('eighty') + 0.8:
        sfx.add(tick(), tk, 0.22); tk += 0.06
    sfx.add(hit(0.7), wt('eighty') + 0.8, 0.35)
    sfx.add(whoosh(0.6), 13.95, 0.25)
    # C: Hannibal
    sfx.add(wind(4.0, 0.8), 14.15, 0.2)
    sfx.add(hit(1.0), wt('Hannibal') - 0.05, 0.5)
    sfx.add(whoosh(0.8), wt('fifty', 1) - 0.1, 0.25)
    sfx.add(whoosh(0.6), 17.9, 0.25)
    # D-F: the map
    sfx.add(hit(1.0), wt('trap') - 0.05, 0.5)
    sfx.add(sweep(1.0, 200, 500), wt('crescent') - 0.2, 0.15)
    sfx.add(boom(2.2, 0.5), wt('smashed') - 0.02, 0.5)
    sfx.add(battle(5.5, 3), 24.0, 0.25)
    sfx.add(sweep(1.0, 500, 180), wt('backwards') - 0.1, 0.15)
    sfx.add(hit(0.7), wt('pocket') - 0.05, 0.4)
    sfx.add(whoosh(0.9), wt('African') - 0.1, 0.3, -0.5)
    sfx.add(whoosh(0.9), wt('sides') - 0.3, 0.3, 0.5)
    for i in range(10):
        sfx.add(thud(), wt('cavalry') - 0.6 + i * 0.16, 0.25, (-1) ** i * 0.6)
    sfx.add(boom(2.5, 0.8), wt('behind') - 0.05, 0.55)
    sfx.add(hit(1.0), wt('surrounded') - 0.05, 0.6)
    sfx.add(whoosh(0.6), 37.05, 0.25)
    # G: the crush
    sfx.add(battle(5.2, 10), 37.25, 0.6)
    for i in range(6):
        sfx.add(thud(), 38.25 + i * 0.6, 0.3)
    sfx.add(hit(0.9), wt('hours') - 0.05, 0.45)
    sfx.add(whoosh(0.6), 42.2, 0.25)
    # H: the toll
    sfx.add(hit(1.0), wt('fifty', 2) - 0.05, 0.55)
    for i in range(70):
        sfx.add(tick(), wt('fifty', 2) + 0.02 * i, 0.12)
    sfx.add(hit(0.6), wt('six') - 0.05, 0.35)
    sfx.add(hit(0.9), wt('consul') - 0.05, 0.45)
    sfx.add(thud(), wt('killed') + 0.3, 0.5)
    sfx.add(bell(196), wt('eighty', 1) - 0.05, 0.3)
    sfx.add(whoosh(0.6), 52.05, 0.25)
    # I: the next morning
    sfx.add(wind(8.9, 0.9), 52.3, 0.3)
    for i, tc in enumerate([53.0, 54.6, 56.8, 58.9, 60.3]):
        sfx.add(squeak(), tc, 0.08, (-1) ** i * 0.6)
    sfx.add(hit(0.6), wt('slashed') - 0.05, 0.35)
    sfx.add(whoosh(1.0), wt('dug') - 0.6, 0.25)
    for i in range(4):
        sfx.add(crunch(), wt('dug') + 0.1 + i * 0.22, 0.3)
    sfx.add(whoosh(0.6), 61.0, 0.25)
    # J: Livy
    sfx.add(whoosh(0.7, False), 61.25, 0.25)
    sfx.add(squelch(), wt('pulled') - 0.05, 0.35)
    sfx.add(crunch(), wt('teeth') - 0.02, 0.45)
    sfx.add(hit(0.9), wt('teeth') - 0.05, 0.4)
    sfx.add(whoosh(0.6), 69.75, 0.25)
    # K: Rome holds + end card
    sfx.add(wind(7.6, 0.5), 69.95, 0.15)
    sfx.add(thud(), wt('refused') + 0.2, 0.55)
    sfx.add(hit(1.0), wt('fourteen') - 0.05, 0.5)
    sfx.add(bell(262), wt('won') - 0.05, 0.4)
    sfx.add(hit(1.0), 76.5, 0.55)
    sfx.add(boom(2.0, 0.2), 76.55, 0.35)

    # light room reverb on effects
    ir_t = tt(0.9)
    ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 6)
    ir = filt(ir, 'low', 4000); ir /= np.sqrt(np.sum(ir ** 2))
    wet = np.stack([signal.fftconvolve(sfx.b[:, c], ir)[:N] for c in (0, 1)], 1)
    fx = sfx.b + 0.22 * wet

    nar, nsr = sf.read('/home/claude/ep05/narration.wav')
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
    sf.write('/home/claude/ep05/mix_raw.wav', mix, SR, subtype='PCM_24')
    print('mix written', mix.shape[0] / SR, 's')


if __name__ == '__main__':
    main()
