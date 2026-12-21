import numpy as np, pickle, wave

SR = 44100
DUR = 70.0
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
# chicken sounds (all synthesized)
def bawk(t0, g=0.4, f0=520, d=0.32):
    n = int(d * SR); x = np.linspace(0, 1, n); tt = np.arange(n) / SR
    f = f0 * (1 + 0.5 * np.sin(np.pi * np.minimum(1, x * 1.6)) - 0.35 * x); ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sign(np.sin(ph)) * 0.35 + np.sin(ph) * 0.5 + 0.3 * np.sin(2 * ph); s = np.convolve(s, np.ones(8) / 8, 'same') + lpn(d, 4, 8) * 0.25
    add(s * np.minimum(1, x / 0.06) * np.minimum(1, (1 - x) / 0.3), t0, g)
def cluck(t0, n=4, g=0.22, f0=300):
    for k in range(n): bawk(t0 + k * 0.17, g, f0 * (1 + 0.08 * (k % 2)), 0.1)
def peep(t0, g=0.2, f0=2600): add(chirp(f0, f0 * 1.35, 0.09), t0, g); add(chirp(f0 * 1.3, f0 * 1.05, 0.08), t0 + 0.1, g * 0.8)
def roll(t0, d, g):
    n = int(d * SR); tt = np.arange(n) / SR; add((lpn(d, 50, 30) + 0.4 * np.sin(2 * np.pi * 38 * tt)) * (0.7 + 0.3 * np.sin(2 * np.pi * 5 * tt)) * np.minimum(1, tt / 0.2) * np.minimum(1, (d - tt) / 0.2), t0, g)
def crackS(t0, g=0.4): add(np.diff(rng.standard_normal(int(0.06 * SR)), prepend=0) * ar(int(0.06 * SR), 60), t0, g); add(knock(), t0, g * 0.5)
# cold open: egg rolling at the pins
roll(0, 3.3, 0.55); for_ = [scream(0.6 + k * 0.12, 0.9, rng.uniform(500, 800), rng.uniform(700, 1000), 0.05) for k in range(6)]
bawk(0.2, 0.35, 480, 0.5); add(boom(1.4, 1.0), 2.4, 0.9); [add(knock(), 2.45 + k * 0.05, 0.3) for k in range(8)]; whoosh(2.9, 0.4, 0.5, True)
# breakfast
ding(5.2, 84); ding(5.6, 88); add(knock(), 7.7, 0.3); add(knock(), 8.9, 0.3); sadt(9.75, 0.08); giggle(9.0, 6, 0.07)
add(thump(), 10.8, 0.5); ding(11.3, 79, 0.1)
# delivery
for j, m_ in enumerate([72, 76, 79, 84, 88]): add(pluck(mtof(m_), 0.9, 0.4), 12.95 + j * 0.1, 0.12)
whoosh(12.9, 1.4, 0.3); [bawk(13.3 + k * 0.45, 0.25, 560 + 40 * (k % 2), 0.25) for k in range(5)]; whistle(15.4, 1500, 400, 0.55, 0.25)
add(boom(2.6, 2.4), 16.0, 1.4); rumble(16.05, 1.1, 0.5); [crunch(16.05 + k * 0.08, 0.35, 12) for k in range(5)]; bawk(16.9, 0.55, 460, 0.5)
# run + trip
for k in range(10): scream(18.0 + k * 0.13, rng.uniform(0.4, 0.8), rng.uniform(450, 850), rng.uniform(700, 1150), 0.06)
for k in range(30): add(thump(), 18.0 + k * 0.06, 0.16)
add(chirp(500, 200, 0.2), 18.9, 0.3); add(thump(), 19.1, 0.6)
# the stare + peck
cluck(20.3, 3, 0.2); add(chirp(300, 900, 0.16), 21.6, 0.2); add(lpn(1.6, 40, 20) * np.linspace(0, 1, int(1.6 * SR)), 22.6, 0.25)
whoosh(23.95, 0.35, 0.6, True); add(boom(1.4, 1.0), 24.3, 1.2); popp(24.32, 0.6); [crunch(24.35 + k * 0.06, 0.4, 14) for k in range(4)]
whistle(24.4, 700, 1800, 0.6, 0.15); add(thump(), 25.2, 0.6); [add(chirp(2200 + 200 * (k % 2), 2500, 0.05), 25.3 + k * 0.14, 0.06) for k in range(5)]; add(chirp(300, 800, 0.14), 26.1, 0.3)
# Mike's house
[add(thump(), 27.3 + k * 0.36, 0.35) for k in range(8)]; cluck(28.2, 4, 0.16); ding(28.0, 86, 0.1)
add(chirp(400, 1100, 0.2), 31.0, 0.25); whoosh(31.5, 0.6, 0.5, True); bawk(31.6, 0.35, 540, 0.4)
add(boom(1.6, 1.2), 32.1, 1.1); [crunch(32.1 + k * 0.06, 0.5, 10) for k in range(6)]; sadt(32.6, 0.08); cluck(33.4, 5, 0.12, 260)
# the egg
bawk(35.9, 0.7, 600, 0.6); whoosh(35.9, 0.6, 0.4, True); popp(36.0, 0.8); ding(36.3, 91, 0.15); add(thump(), 37.2, 0.7)
roll(37.3, 4.2, 0.7); [add(thump(), 37.4 + k * 0.4, 0.35) for k in range(10)]
for k in range(6): scream(39.0 + k * 0.1, 0.8, rng.uniform(500, 800), rng.uniform(750, 1100), 0.06)
add(boom(1.0, 0.8), 39.8, 0.9); [add(knock(), 39.8 + k * 0.03, 0.35) for k in range(10)]; [whistle(40.0 + k * 0.08, rng.uniform(500, 800), rng.uniform(1500, 2200), 0.6, 0.06) for k in range(4)]
ding(40.6, 96, 0.2); ding(40.75, 100, 0.16); [add(thump(), 41.5 + k * 0.13, 0.2) for k in range(5)]
# pan + crack + hatch
add(knock(), 42.3, 0.3); sadt(43.2, 0.06)
for k in range(9): crackS(44.9 + k * 0.25, 0.25 + k * 0.03)
add(lpn(2.0, 40, 20) * np.linspace(0, 1, int(2.0 * SR)), 45.2, 0.2)
add(boom(0.8, 0.6), 47.2, 0.7); [crackS(47.2 + k * 0.04, 0.5) for k in range(5)]; whoosh(47.25, 0.5, 0.4, True)
for k in range(6): peep(47.6 + k * 0.3, 0.22, 1700)
ding(48.6, 84, 0.14); ding(48.8, 91, 0.14)
# mom
for j in range(6): ding(50.4 + j * 0.4, [84, 88, 91, 86, 89, 93][j], 0.07)
for k in range(5): peep(50.8 + k * 0.55, 0.18, 1600)
sadt(53.2, 0.07); peep(54.4, 0.2, 1500)
# follow + bump + nap
for k in range(9): add(thump(), 55.5 + k * 0.24, 0.35); peep(55.6 + k * 0.48, 0.12, 1700)
add(thump(), 57.65, 0.8); add(chirp(500, 200, 0.2), 57.7, 0.3); add(thump(), 58.0, 0.5)
snore(58.6, 0.3); peep(60.0, 0.08, 1300)
# the normal egg
for j, m_ in enumerate([72, 76, 79, 84, 88]): add(pluck(mtof(m_), 0.9, 0.4), 60.6 + j * 0.1, 0.12)
whoosh(60.6, 1.2, 0.2); add(knock(), 62.2, 0.4); ding(62.4, 91, 0.12)
for k in range(3): add(knock(), 63.5 + k * 0.3, 0.3)
crackS(64.4, 0.6); popp(64.45, 0.4); peep(64.8, 0.25, 3000); peep(65.3, 0.25, 3100)
add(chirp(300, 1000, 0.2), 65.4, 0.25); sadt(65.7, 0.08)
peep(66.9, 0.18, 1700); peep(67.1, 0.18, 3100); giggle(67.5, 6, 0.07)
for j in range(4): ding(67.0 + j * 0.45, [84, 88, 91, 96][j], 0.08)
import soundfile as sf
voice = np.zeros(N)
for i, l in enumerate(LINES):
    v, sr = sf.read('/home/claude/tts/e06_%d.wav' % i); v = v.mean(1) if v.ndim > 1 else v; assert sr == SR
    i0 = int(l['t'] * SR); j = min(N, i0 + len(v)); voice[i0:j] += v[:j - i0]
voice /= np.abs(voice).max()
bed = score([(0, 3.3, 'epic'), (3.3, 12.9, 'goofy'), (12.9, 16.0, 'wonder'), (16.0, 19.8, 'tense'), (19.8, 24.3, 'mystery'), (24.3, 27.2, 'goofy'), (27.2, 32.0, 'mystery'), (32.0, 37.3, 'goofy'), (37.3, 41.8, 'epic'), (41.8, 44.4, 'goofy'), (44.4, 47.2, 'tense'), (47.2, 55.4, 'wonder'), (55.4, 60.5, 'happy'), (60.5, 65.3, 'happy'), (65.3, 70.0, 'goofy')], total=DUR, seed=66)[:N]
if len(bed) < N: bed = np.pad(bed, (0, N - len(bed)))
sfx = np.tanh(out * 1.1); sfx /= np.abs(sfx).max(); sfx = np.sign(sfx) * np.abs(sfx) ** 0.8   # lift the quiet gags
mix = duck(bed, voice, 0.75) * 0.2 + duck(sfx, voice, 0.7) * 0.42 + voice * 1.0
fo = int(0.25 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix = np.tanh(mix * 1.25) / np.tanh(1.25); mix *= 0.95 / np.abs(mix).max(); pcm = (mix * 32767).astype(np.int16)
with wave.open('audio_chicken.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())
for n_, x in (('voice', voice * .98), ('bed', duck(bed, voice) * .4), ('sfx', duck(sfx, voice, .5) * .62)):
    print(n_, 'rms', [round(float(np.sqrt(np.mean(x[int(a * SR):int((a + 8) * SR)] ** 2))), 3) for a in range(0, 70, 8)])
