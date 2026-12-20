import numpy as np, pickle, wave

SR = 44100
DUR = 72.8
N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(1)
import json
LINES = json.load(open('lines.json'))['lines']


def add(sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= N: return
    j = min(N, i + len(sig))
    out[i:j] += sig[:j - i] * gain


def env(n, a=0.005, r=None):
    e = np.ones(n)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na)
    if r is None:
        e[na:] = np.exp(-np.linspace(0, 6, n - na))
    return e


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


def pluck(freq, dur=0.35, bright=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t) + 0.35 * bright * np.sin(4 * np.pi * freq * t) + 0.12 * bright * np.sin(6 * np.pi * freq * t)
    return s * env(n, 0.003)


def bass(freq, dur=0.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t) + 0.2 * np.sin(4 * np.pi * freq * t)
    e = np.minimum(1, t / 0.01) * np.exp(-t * 4)
    return s * e


def kick():
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    f = 50 + 120 * np.exp(-t * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 10)


def hat():
    n = int(0.05 * SR)
    s = rng.standard_normal(n)
    s = np.diff(s, prepend=0)
    return s * np.exp(-np.arange(n) / SR * 80) * 0.3


def sweep(f0, f1, dur, kind='sine'):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph)


def noise_sweep(dur, up=True):
    n = int(dur * SR)
    s = rng.standard_normal(n)
    # crude moving-average lowpass with time-varying width
    out_s = np.zeros(n)
    cs = np.cumsum(s)
    for k in range(0, n, 512):
        frac = k / n if up else 1 - k / n
        w = int(60 - 55 * frac) + 1
        seg = slice(k, min(n, k + 512))
        idx = np.arange(seg.start, seg.stop)
        lo = np.maximum(0, idx - w)
        out_s[seg] = (cs[idx] - cs[lo]) / w
    e = (np.linspace(0, 1, n) ** 2) if up else np.linspace(1, 0, n) ** 2
    return out_s * e



def lpn(dur, w0, w1):
    n = int(dur * SR); s = rng.standard_normal(n); cs = np.cumsum(s); o = np.zeros(n)
    for k in range(0, n, 512):
        w = int(w0 + (w1 - w0) * k / n) + 1; idx = np.arange(k, min(n, k + 512)); lo = np.maximum(0, idx - w)
        o[idx] = (cs[idx] - cs[lo]) / w
    return o / (np.abs(o).max() + 1e-9)
def boom(size=1.0, dur=1.6):
    n = int(dur * SR); tt = np.arange(n) / SR
    b = np.sin(2 * np.pi * (35 + 70 * np.exp(-tt * 9)) * tt) * np.exp(-tt * (3.0 / size))
    nz = lpn(dur, 3, 30) * np.exp(-tt * (4.0 / size))
    return b * 0.9 + nz * 0.6
def chirp(f0, f1, dur, g=1.0):
    n = int(dur * SR); return sweep(f0, f1, dur) * env(n, 0.003) * g
def thump():
    n = int(0.35 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 14)


def knock():
    n = int(0.12 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 420 * tt) + 0.5 * np.sin(2 * np.pi * 890 * tt)) * np.exp(-tt * 45)
def trombone(m, dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = mtof(m) * (1 + 0.012 * np.sin(2 * np.pi * 6 * tt)) * (1 - 0.03 * tt / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sign(np.sin(ph)) * 0.4 + np.sin(ph) * 0.6
    s = np.convolve(s, np.ones(18) / 18, 'same')
    return s * np.minimum(1, tt / 0.03) * np.minimum(1, (dur - tt) / 0.08)
def giggle(t0, n=5, g=0.08):
    for k in range(n): add(chirp(900 + 80 * (k % 2), 1300, 0.07), t0 + k * 0.11, g)


def ar(n, d): return np.exp(-np.arange(n) / SR * d)
def crunch(t0, g=0.3, d=14):
    n = int(0.16 * SR); s = np.diff(rng.standard_normal(n), prepend=0) * ar(n, d) ; gate = (rng.random(n // 300 + 1) > 0.45).repeat(300)[:n]; add(s * gate, t0, g)
def rumble(t0, dur, g):
    n = int(dur * SR); tt = np.arange(n) / SR
    add((lpn(dur, 70, 40) + 0.5 * np.sin(2 * np.pi * 42 * tt)) * np.minimum(1, tt / 0.3) * np.minimum(1, (dur - tt) / 0.1) * (0.75 + 0.25 * np.sin(2 * np.pi * 5 * tt)), t0, g)
def choir(ms, t0, dur, g):
    n = int(dur * SR); tt = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        for dt_ in (-0.08, 0.0, 0.09):
            f = mtof(m + dt_) * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * tt + m)); ph = 2 * np.pi * np.cumsum(f) / SR
            s += np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.22 * np.sin(3 * ph) + 0.1 * np.sin(4 * ph)
    add(s / (3 * len(ms)) * np.minimum(1, tt / 0.15) * np.minimum(1, (dur - tt) / 0.3), t0, g)
def bonk(t0, g=0.3): add(chirp(260, 620, 0.16), t0, g * 0.5); add(knock(), t0, g)
def groove(t0, t1, bpm, mel, bas, g=1.0, drums=True):
    beat = 60 / bpm; t = t0; k = 0
    while t < t1 - 0.05:
        if mel[k % len(mel)] is not None: add(pluck(mtof(mel[k % len(mel)]), 0.22, 1.2), t, 0.12 * g)
        if k % 2 == 0: add(bass(mtof(bas[(k // 4) % len(bas)]), beat * 0.9), t, 0.24 * g)
        if drums:
            if k % 4 == 0: add(kick(), t, 0.36 * g)
            if k % 2 == 1: add(hat(), t, 0.25 * g)
        t += beat / 2; k += 1


import sys; sys.path.insert(0, '/home/claude/tiktok-videos/village_system/engine')
from music import score, duck
def splash(t0, g=0.5): add(lpn(0.45, 2, 12) * ar(int(0.45 * SR), 8), t0, g); [add(chirp(rng.uniform(200, 420), rng.uniform(500, 900), 0.08), t0 + 0.05 + k * 0.06, 0.12 * g * 2) for k in range(5)]
def whoosh(t0, d=0.4, g=0.3, up=False): add(noise_sweep(d, up), t0, g)
def fireln(t0, dur, g):
    n = int(dur * SR); s = lpn(dur, 25, 25) * 0.8; cr = np.zeros(n)
    for k in range(int(dur * 14)): i = rng.integers(0, max(1, n - 400)); cr[i:i + 300] += np.diff(rng.standard_normal(300), prepend=0) * ar(300, 120) * rng.uniform(0.2, 0.8)
    e = np.minimum(1, np.minimum(np.arange(n) / 4000, (n - np.arange(n)) / 4000)); add((s + cr * 0.6) * e, t0, g)
def popp(t0, g=0.3): add(chirp(rng.uniform(280, 480), rng.uniform(900, 1500), 0.045), t0, g); add(knock(), t0, g * 0.6)
def whistle(t0, a, b, d, g): add(sweep(a, b, d) * np.minimum(1, np.linspace(0, 12, int(d * SR))) * np.linspace(1, 0.3, int(d * SR)), t0, g)
def burp(t0, d, g, f0=95, f1=48):
    n = int(d * SR); tt = np.arange(n) / SR; f = f0 * (f1 / f0) ** (tt / d) * (1 + 0.16 * np.sin(2 * np.pi * 23 * tt)); ph = np.cumsum(f) / SR
    s = np.convolve(2 * (ph % 1) - 1, np.ones(14) / 14, 'same') * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * tt)); s += lpn(d, 12, 20) * 0.35; add(s * np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.12), t0, g)
ding = lambda t0, m=91, g=0.12: (add(pluck(mtof(m), 0.6, 0.4), t0, g), add(pluck(mtof(m + 5), 0.6, 0.4), t0 + 0.07, g))
def sadt(t0, g=0.11):
    for j, (m_, d_) in enumerate([(55, 0.25), (54, 0.25), (53, 0.6)]): add(trombone(m_, d_), t0 + j * 0.28, g)
# helpers for this episode
def baa(t0, g=0.3, f0=330, d=0.55):
    n = int(d * SR); tt = np.arange(n) / SR; f = f0 * (1 - 0.12 * tt / d) * (1 + 0.05 * np.sin(2 * np.pi * 9 * tt)); ph = np.cumsum(f) / SR
    s = 2 * (ph % 1) - 1; s = np.convolve(s, np.ones(10) / 10, 'same') * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * tt)); add(s * np.minimum(1, tt / 0.04) * np.minimum(1, (d - tt) / 0.12), t0, g)
def clank(t0, g=0.5):
    n = int(0.5 * SR); tt = np.arange(n) / SR; add(sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, d in ((410, 12), (1130, 16), (1890, 22), (2730, 30))) / 3, t0, g * 0.5); add(thump(), t0, g * 1.6)
def floaty(t0, d, g=0.1, up=True): add(sweep(180, 620, d) * (1 + 0.3 * np.sin(2 * np.pi * 7 * np.arange(int(d * SR)) / SR)) * np.minimum(1, np.linspace(0, 8, int(d * SR))) * np.linspace(1, 0, int(d * SR)), t0, g)
def scream(t0, d, f0, f1, g):
    n = int(d * SR); tt = np.arange(n) / SR; f = f0 * (f1 / f0) ** (tt / d) * (1 + 0.03 * np.sin(2 * np.pi * 11 * tt)); ph = 2 * np.pi * np.cumsum(f) / SR; add((np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * np.minimum(1, tt / 0.05) * np.minimum(1, (d - tt) / 0.1), t0, g)
def snore(t0, g=0.25):
    n = int(0.8 * SR); tt = np.arange(n) / SR; add(lpn(0.8, 10, 18) * (0.5 + 0.5 * np.sin(2 * np.pi * 26 * tt)) * np.sin(np.pi * tt / 0.8), t0, g); add(sweep(900, 600, 0.5) * np.sin(np.pi * np.linspace(0, 1, int(0.5 * SR))), t0 + 0.95, g * 0.12)
def click_(t0, g=1.0): clank(t0, g * 0.7); add(knock(), t0, g); add(boom(1.0, 0.9), t0, g * 0.6)
def yankS(t0, g=0.3): whistle(t0, 1500, 420, 0.38, g * 0.5); whoosh(t0, 0.35, g); add(chirp(220, 700, 0.18), t0 + 0.38, g * 0.6)
# helpers: cat sounds (all synthesized)
def meow(t0, d=0.7, f0=520, g=0.35, up=1.35):
    n = int(d * SR); x = np.linspace(0, 1, n); tt = np.arange(n) / SR
    f = f0 * (1 + (up - 1) * np.sin(np.pi * np.minimum(1, x * 1.25)) - 0.18 * x) * (1 + 0.012 * np.sin(2 * np.pi * 6 * tt)); ph = 2 * np.pi * np.cumsum(f) / SR
    o = np.sin(np.pi * np.clip(x * 1.1, 0, 1)); s = np.sin(ph) + (0.25 + 0.6 * o) * np.sin(2 * ph) + 0.45 * o * np.sin(3 * ph) + 0.2 * o * np.sin(4 * ph)
    add(s * np.minimum(1, x / 0.12) * np.minimum(1, (1 - x) / 0.25), t0, g * 0.5)
def purr(t0, d, g=0.4):
    n = int(d * SR); tt = np.arange(n) / SR; am = (0.5 + 0.5 * np.sin(2 * np.pi * 24 * tt)) ** 2 * (0.75 + 0.25 * np.sin(2 * np.pi * 0.8 * tt))
    add((lpn(d, 22, 22) + 0.6 * np.sin(2 * np.pi * 52 * tt) + 0.35 * np.sin(2 * np.pi * 104 * tt)) * am * np.minimum(1, tt / 0.25) * np.minimum(1, (d - tt) / 0.25), t0, g)
def squeak(t0, g=0.12): add(chirp(2100, 2900, 0.07), t0, g); add(chirp(2700, 2200, 0.06), t0 + 0.08, g)
def scurry(t0, n, g=0.08): [add(knock(), t0 + k * 0.07, g) for k in range(n)]
def hork(t0, g=0.4):
    n = int(0.3 * SR); tt = np.arange(n) / SR; add(lpn(0.3, 8, 25) * (0.5 + 0.5 * np.sin(2 * np.pi * 38 * tt)) * np.sin(np.pi * tt / 0.3), t0, g); add(chirp(150, 90, 0.2), t0, g * 0.5)
# cold open
for k in range(8): add(chirp(150 + 30 * (k % 2), 200 + 30 * (k % 2), 0.09), 0.35 + k * 0.17, 0.16)
whoosh(1.7, 0.5, 0.5, True); meow(1.8, 1.2, 430, 0.6, 1.6); whoosh(2.6, 0.7, 0.6, True); add(boom(1.3, 0.9), 3.25, 0.9)
for k in range(2): add(chirp(2600, 2500, 0.03), 3.45 + k * 0.25, 0.2)
# cheese
ding(5.2, 84); ding(5.6, 88); ding(6.4, 91, 0.1)
scurry(7.3, 17); squeak(7.5); squeak(8.4); whoosh(8.7, 0.3, 0.3, True); popp(9.0, 0.8); squeak(9.1, 0.18); scurry(9.1, 12); sadt(9.25, 0.07)
add(thump(), 10.0, 0.6); add(knock(), 10.05, 0.4); ding(10.9, 79, 0.1)
# delivery
for j, m_ in enumerate([72, 76, 79, 84, 88]): add(pluck(mtof(m_), 0.9, 0.4), 12.15 + j * 0.1, 0.12)
whoosh(12.1, 1.2, 0.3); meow(13.35, 0.55, 560, 0.35); whistle(14.3, 1500, 500, 0.25, 0.2)
add(boom(2.6, 2.4), 14.55, 1.4); rumble(14.6, 1.1, 0.5); [crunch(14.6 + k * 0.08, 0.35, 12) for k in range(5)]; meow(15.45, 0.5, 600, 0.25)
# run
for k in range(10): scream(17.3 + k * 0.13, rng.uniform(0.4, 0.8), rng.uniform(450, 850), rng.uniform(700, 1150), 0.06)
for k in range(30): add(thump(), 17.3 + k * 0.06, 0.16)
add(chirp(500, 200, 0.2), 18.2, 0.3); add(thump(), 18.4, 0.6)
# the stare
for tb in (20.0, 20.5, 21.0): add(chirp(300, 900, 0.16), tb, 0.2)
add(lpn(2.5, 40, 20) * np.linspace(0, 1, int(2.5 * SR)), 19.6, 0.2)
for k in range(13): add(chirp(150 + 35 * (k % 2), 200 + 35 * (k % 2), 0.09), 22.75 + k * 0.15, 0.22)
baa(23.6, 0.1, 400)
whoosh(24.7, 0.6, 0.6, True); meow(24.72, 0.65, 480, 0.5, 1.6); add(boom(1.8, 1.4), 25.35, 1.2); popp(25.4, 0.7)
for k in range(5): add(chirp(2200 + 200 * (k % 2), 2500, 0.05), 25.6 + k * 0.14, 0.06)
add(chirp(300, 800, 0.14), 26.9, 0.3); ding(27.0, 88, 0.12)
# Mike's house
whoosh(29.5, 0.6, 0.15, True)
for a_, d_ in ((30.1, 0.4), (31.9, 0.4), (32.75, 0.45)): [crunch(a_ + k * 0.07, 0.5, 10) for k in range(int(d_ / 0.07))]; rumble(a_, d_ + 0.1, 0.5)
meow(31.35, 0.35, 620, 0.16)
crunch(33.2, 0.6, 8); whistle(33.35, 1700, 350, 1.0, 0.2); add(boom(1.8, 1.6), 34.35, 1.0); splash(34.35, 1.3); splash(34.45, 1.0); add(lpn(1.0, 1, 5) * ar(int(1.0 * SR), 4), 34.38, 0.5); sadt(34.95, 0.06)
# tail
for k in range(4): whoosh(35.7 + k * 0.55, 0.5, 0.3); scream(36.9, 0.9, 550, 900, 0.08); ding(35.9, 86)
whoosh(37.8, 0.5, 0.7); add(chirp(250, 1100, 0.2), 37.9, 0.5); whistle(37.95, 600, 2200, 1.4, 0.14); ding(39.4, 96, 0.22)
# hairball
for k in range(6): hork(40.55 + k * 0.357 - 0.1, 0.5 + k * 0.05)
burp(42.15, 0.35, 0.7, 180, 90); splash(42.25, 0.5); add(thump(), 42.9, 1.0); popp(43.75, 1.0); add(chirp(250, 900, 0.2), 43.75, 0.35); ding(44.2, 84, 0.12)
# rake
for k in range(21): add(lpn(0.11, 2, 4) * np.sin(np.pi * np.linspace(0, 1, int(0.11 * SR))), 45.6 + k * 0.209, 0.3 if k < 14 else 0.16)
meow(46.9, 0.6, 560, 0.2); purr(47.0, 1.6, 0.5); purr(48.5, 2.9, 1.0); rumble(48.5, 2.8, 0.35); [add(knock(), 48.5 + k * 0.07, 0.07) for k in range(39)]
for j in range(6): ding(48.7 + j * 0.42, [84, 88, 91, 86, 89, 93][j], 0.07)
# yawn + flop
meow(51.6, 1.7, 380, 0.4, 1.35); [add(chirp(700, 900, 0.1), tb, 0.1) for tb in (53.1, 53.35)]
whistle(54.5, 1200, 280, 0.7, 0.25); whoosh(54.5, 0.7, 0.6, True)
for k in range(7): scream(54.5 + k * 0.06, 0.6, rng.uniform(600, 900), rng.uniform(800, 1100), 0.05)
add(boom(3.0, 2.8), 55.2, 1.5); rumble(55.2, 1.6, 0.7); [crunch(55.22 + k * 0.07, 0.6, 10) for k in range(12)]
snore(56.0, 0.3); snore(57.5, 0.25)
# Catville
for tb in (58.75, 59.25, 59.75, 60.3, 60.8, 61.2): popp(tb, 0.8); add(thump(), tb + 0.05, 0.6)
for k in range(20): add(knock(), 58.9 + k * 0.17 + rng.uniform(0, 0.05), 0.16)
ding(61.5, 91, 0.16); purr(62.4, 2.8, 0.55); baa(62.9, 0.16, 380); baa(64.2, 0.12, 430)
ding(65.3, 88); ding(66.2, 91)
squeak(67.8); whoosh(67.9, 0.25, 0.3, True); popp(68.15, 0.8); squeak(68.25, 0.18); scurry(68.2, 8)
snore(69.65, 0.35); [crunch(69.8 + k * 0.17, 0.2, 30) for k in range(4)]
add(boom(1.0, 1.0), 70.45, 0.7); add(chirp(300, 1000, 0.2), 70.45, 0.25); add(chirp(400, 1300, 0.2), 70.95, 0.28); add(chirp(500, 1600, 0.22), 71.35, 0.3); squeak(71.5, 0.2); meow(71.75, 0.8, 520, 0.5, 1.5)
import soundfile as sf
voice = np.zeros(N)
for i, l in enumerate(LINES):
    v, sr = sf.read('/home/claude/tts/e05_%d.wav' % i); v = v.mean(1) if v.ndim > 1 else v; assert sr == SR
    i0 = int(l['t'] * SR); j = min(N, i0 + len(v)); voice[i0:j] += v[:j - i0]
voice /= np.abs(voice).max()
bed = score([(0, 3.3, 'epic'), (3.3, 12.1, 'goofy'), (12.1, 17.3, 'mystery'), (17.3, 19.1, 'tense'), (19.1, 24.7, 'mystery'), (24.7, 28.3, 'goofy'), (28.3, 33.3, 'mystery'), (33.3, 45.4, 'goofy'), (45.4, 51.3, 'happy'), (51.3, 55.2, 'tense'), (55.2, 58.4, 'sad'), (58.4, 67.7, 'wonder'), (67.7, 72.8, 'goofy')], total=DUR, seed=55)[:N]
if len(bed) < N: bed = np.pad(bed, (0, N - len(bed)))
sfx = np.tanh(out * 1.1); sfx /= np.abs(sfx).max(); sfx = np.sign(sfx) * np.abs(sfx) ** 0.8   # lift the quiet gags
mix = duck(bed, voice, 0.75) * 0.2 + duck(sfx, voice, 0.7) * 0.42 + voice * 1.0
fo = int(0.25 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix = np.tanh(mix * 1.25) / np.tanh(1.25); mix *= 0.95 / np.abs(mix).max(); pcm = (mix * 32767).astype(np.int16)
with wave.open('audio_cat.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())
for n_, x in (('voice', voice * .98), ('bed', duck(bed, voice) * .4), ('sfx', duck(sfx, voice, .5) * .62)):
    print(n_, 'rms', [round(float(np.sqrt(np.mean(x[int(a * SR):int((a + 8) * SR)] ** 2))), 3) for a in range(0, 72, 8)])
