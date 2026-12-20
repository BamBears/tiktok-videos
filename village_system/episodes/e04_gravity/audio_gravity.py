import numpy as np, pickle, wave

SR = 44100
DUR = 99.2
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
# cold open
whoosh(0, 1.6, 0.25, True)
for k in range(7): add(chirp(140 + 14 * k, 180 + 16 * k, 0.2), 0.2 + k * 0.23, 0.14)
floaty(1.9, 1.5, 0.16); baa(2.3, 0.22); scream(2.5, 0.8, 500, 900, 0.06); whoosh(3.1, 0.42, 0.5, True); add(boom(1.1, 0.9), 3.48, 0.7)
for k in range(2): add(chirp(2600, 2500, 0.03), 3.7 + k * 0.25, 0.2)
# pond
for tb in [5.4, 6.1, 7.2, 8.0]: add(chirp(260, 520, 0.1), tb, 0.08)
ding(5.5, 84); ding(6.0, 88)
splash(8.9, 0.6); ding(9.0, 86, 0.1); sadt(9.25, 0.07)
splash(10.0, 0.6); whoosh(10.35, 0.5, 0.2); add(lpn(0.5, 1, 2), 10.5, 0.15)
giggle(11.7, 12, 0.11); giggle(12.1, 9, 0.08)
clank(13.75, 0.8); clank(14.4, 0.8); add(chirp(250, 700, 0.18), 14.92, 0.2); clank(15.25, 1.2); add(boom(0.8, 0.8), 15.25, 0.5)
# switch
for j, m_ in enumerate([72, 79, 84]): add(pluck(mtof(m_), 1.0, 0.5), 15.95 + j * 0.1, 0.1)
whoosh(16.2, 1.0, 0.25, True)
for tb in [18.35, 18.7, 19.05]: add(chirp(500, 700, 0.09), tb, 0.06)
whoosh(19.5, 0.25, 0.3); click_(19.75, 1.1)
add(sweep(700, 60, 0.9) * np.linspace(1, 0, int(0.9 * SR)), 19.85, 0.16)
# lift
baa(20.4, 0.25); floaty(21.1, 1.5, 0.14); baa(21.7, 0.3, 380); add(chirp(600, 1100, 0.1), 21.25, 0.1)
for k in range(12): floaty(22.7 + rng.uniform(0, 1.6), 0.9, 0.06); scream(22.75 + k * 0.15, rng.uniform(0.3, 0.6), rng.uniform(450, 800), rng.uniform(700, 1100), 0.035)
add(thump(), 25.4, 0.4); ding(26.5, 88, 0.12); rumble(27.0, 1.6, 0.5); [crunch(27.1 + k * 0.1, 0.35, 12) for k in range(6)]; add(boom(1.0, 1.0), 27.6, 0.6); floaty(27.8, 1.6, 0.12); whistle(28.2, 600, 1200, 0.8, 0.05)
rumble(29.75, 1.2, 0.35); splash(29.9, 0.6); add(lpn(2.0, 1, 3) * np.linspace(0.8, 0.1, int(2.0 * SR)), 29.9, 0.16); floaty(30.1, 1.7, 0.12)
for k in range(26): add(chirp(rng.uniform(250, 500), rng.uniform(600, 1100), 0.07), 32.0 + k * 0.1, 0.09)
for k in range(10): add(chirp(rng.uniform(500, 800), rng.uniform(900, 1300), 0.1), 34.7 + k * 0.2, 0.07)
giggle(35.2, 5, 0.04); ding(35.6, 91, 0.1)
# sneeze
for k in range(3): add(chirp(500 + k * 90, 800 + k * 150, 0.22), 38.75 + k * 0.42, 0.14)
add(lpn(0.35, 2, 1) * np.linspace(0, 1, int(0.35 * SR)), 39.95, 0.2); add(chirp(900, 1500, 0.3), 39.95, 0.07)
add(lpn(0.5, 1, 3) * ar(int(0.5 * SR), 7), 40.3, 0.9); add(chirp(700, 180, 0.3), 40.3, 0.4); add(boom(1.0, 0.8), 40.3, 0.7); whoosh(40.35, 1.0, 0.5); whistle(40.4, 1700, 700, 1.0, 0.1); add(lpn(0.4, 6, 12) * ar(int(0.4 * SR), 8), 40.5, 0.4)
bonk(41.8, 0.9); add(thump(), 41.8, 1.1); [add(chirp(2200 + 200 * (k % 2), 2500, 0.05), 42.0 + k * 0.14, 0.05) for k in range(5)]; whistle(42.4, 700, 350, 0.8, 0.07)
# sleeper
snore(43.45); snore(45.2)
for j, tb in enumerate([43.7, 44.5, 45.3, 46.1]): add(chirp(300, 620, 0.15), tb, 0.08); baa(tb + 0.2, 0.09, 420, 0.35)
add(lpn(3.8, 6, 6) * 0.5, 46.5, 0.14); whistle(47.9, 900, 500, 1.2, 0.05)
# Bob alone
add(lpn(1.8, 8, 8) * 0.4, 50.3, 0.14); [add(chirp(3600, 3300, 0.05), tb, 0.05) for tb in (50.9, 51.05, 51.6)]
for k, m_ in enumerate([79, 81, 83, 79, 76, 79, 81, 76, 74, 79]): add(sweep(mtof(m_), mtof(m_) * 1.01, 0.2) * np.sin(np.pi * np.linspace(0, 1, int(0.2 * SR))), 52.05 + k * 0.23, 0.07)
for tb in [54.6, 55.5, 56.4]: add(chirp(130, 110, 0.35), tb, 0.12)
add(chirp(700, 1600, 0.12), 57.68, 0.22); ding(59.1, 79, 0.1); add(boom(0.7, 0.8), 59.1, 0.4)
whoosh(60.82, 0.4, 0.6); whistle(60.95, 700, 2400, 0.95, 0.1); [add(knock(), 61.0 + k * 0.045, 0.1) for k in range(18)]
yankS(62.1); yankS(62.95); baa(63.3, 0.35, 360); yankS(63.85); clank(64.25, 0.4); sadt(64.6, 0.06)
whoosh(65.45, 0.4, 0.4); whistle(65.5, 500, 1800, 0.8, 0.1)
rumble(66.5, 1.6, 0.4); [add(knock(), 66.5 + k * 0.06, 0.14) for k in range(24)]; whistle(66.5, 1300, 350, 1.4, 0.1); add(chirp(200, 420, 0.3), 67.9, 0.2); ding(68.0, 86)
# the whole town
for j, m_ in enumerate([72, 76, 79, 84, 88, 91]): add(pluck(mtof(m_), 0.8, 0.4), 68.75 + j * 0.07, 0.13)
choir([60, 64, 67, 72], 69.0, 3.0, 0.22); whoosh(68.6, 1.0, 0.3); baa(70.5, 0.1, 400)
for k in range(13): add(chirp(95 + 7 * k, 125 + 10 * k, 0.17), 72.5 + k * 0.18, 0.26)
add(chirp(260, 1300, 0.12), 74.9, 0.6); popp(74.9, 1.2); clank(75.0, 0.4); whistle(75.1, 450, 1900, 1.6, 0.12); scream(76.6, 1.3, 520, 950, 0.08)
whoosh(78.5, 0.9, 0.25, True); click_(80.45, 1.1); add(sweep(60, 700, 0.5) * np.linspace(0.2, 1, int(0.5 * SR)), 80.45, 0.14)
# uh oh
for tb in [81.2, 82.1]: add(chirp(3600, 3300, 0.05), tb, 0.06); add(chirp(3600, 3300, 0.05), tb + 0.1, 0.06)
whistle(82.95, 1800, 500, 1.5, 0.18); whoosh(82.95, 1.6, 0.4, True)
for k in range(9): scream(82.95 + k * 0.05 + (0.35 if k == 8 else 0), 1.3, rng.uniform(600, 1000), rng.uniform(300, 480), 0.05)
baa(83.1, 0.2, 450, 0.9); snore(83.6, 0.15)
add(boom(2.4, 2.4), 84.75, 1.3); splash(84.75, 1.4); splash(84.85, 1.1); add(lpn(1.4, 1, 5) * ar(int(1.4 * SR), 3), 84.78, 0.5)
for k in range(22): splash(85.1 + k * 0.075 + rng.uniform(0, 0.04), 0.3)
baa(86.5, 0.2); whistle(86.82, 1500, 400, 0.28, 0.15); add(boom(1.8, 1.8), 87.1, 1.1); [crunch(87.12 + k * 0.07, 0.5, 12) for k in range(5)]; add(chirp(250, 900, 0.25), 88.15, 0.25); ding(88.5, 86)
for k in range(4): add(thump(), 88.6 + k * 0.57, 0.3)
# the fish
for tb in [91.05, 91.25, 91.45]: add(chirp(260, 520, 0.08), tb, 0.12)
splash(91.6, 0.9); ding(91.9, 88, 0.16); [add(pluck(mtof(m_), 0.6, 0.4), 91.95 + j * 0.07, 0.12) for j, m_ in enumerate([79, 84, 88, 91])]
for k in range(9): add(lpn(0.06, 4, 8) * ar(int(0.06 * SR), 20), 93.7 + k * 0.14, 0.4)
whistle(94.4, 500, 1700, 0.9, 0.1); [add(chirp(3600, 3300, 0.05), tb, 0.06) for tb in (95.75, 95.85)]
whistle(95.8, 1900, 500, 0.7, 0.16); bonk(96.5, 1.0); clank(96.5, 1.0); clank(97.0, 0.25); [add(chirp(2200 + 200 * (k % 2), 2500, 0.05), 96.7 + k * 0.14, 0.05) for k in range(4)]
giggle(97.4, 12, 0.07)
import soundfile as sf
voice = np.zeros(N)
for i, l in enumerate(LINES):
    v, sr = sf.read('/home/claude/tts/e04_%d.wav' % i); v = v.mean(1) if v.ndim > 1 else v; assert sr == SR
    i0 = int(l['t'] * SR); j = min(N, i0 + len(v)); voice[i0:j] += v[:j - i0]
voice /= np.abs(voice).max()
bed = score([(0, 3.5, 'epic'), (3.5, 15.9, 'goofy'), (15.9, 20.1, 'mystery'), (20.1, 29.6, 'happy'), (29.6, 43.4, 'wonder'), (43.4, 46.6, 'sad'), (46.6, 57.2, 'mystery'), (57.2, 68.6, 'tense'), (68.6, 76.6, 'epic'), (76.6, 82.9, 'mystery'), (82.9, 86.8, 'tense'), (86.8, 99.2, 'goofy')], total=DUR, seed=44)[:N]
if len(bed) < N: bed = np.pad(bed, (0, N - len(bed)))
sfx = np.tanh(out * 1.1); sfx /= np.abs(sfx).max(); sfx = np.sign(sfx) * np.abs(sfx) ** 0.8   # lift the quiet gags
mix = duck(bed, voice, 0.75) * 0.2 + duck(sfx, voice, 0.7) * 0.42 + voice * 1.0
fo = int(0.25 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix = np.tanh(mix * 1.25) / np.tanh(1.25); mix *= 0.95 / np.abs(mix).max(); pcm = (mix * 32767).astype(np.int16)
with wave.open('audio_gravity.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())
for n_, x in (('voice', voice * .98), ('bed', duck(bed, voice) * .4), ('sfx', duck(sfx, voice, .5) * .62)):
    print(n_, 'rms', [round(float(np.sqrt(np.mean(x[int(a * SR):int((a + 8) * SR)] ** 2))), 3) for a in range(0, 96, 8)])
