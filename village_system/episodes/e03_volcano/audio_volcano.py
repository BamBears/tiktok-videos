import numpy as np, pickle, wave

SR = 44100
DUR = 88.2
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
# cold open
rumble(0, 3.6, 0.45); fireln(0, 3.6, 0.35); whoosh(0.0, 1.8, 0.25, True); whoosh(1.9, 1.2, 0.3); whoosh(3.2, 0.42, 0.5, True); add(boom(1.1, 0.9), 3.62, 0.7)
for k in range(2): add(chirp(2600, 2500, 0.03), 3.85 + k * 0.25, 0.2)
# campfire
fireln(5.2, 7.4, 0.2); ding(5.35, 84); ding(5.85, 88); add(chirp(1800, 1700, 0.05), 7.4, 0.05)
for tb in [9.0, 9.2, 9.9]: add(chirp(3600, 3300, 0.05), tb, 0.05)
for tb in [10.7, 11.2, 11.7]: add(chirp(500, 900, 0.1), tb, 0.08)
rumble(12.75, 1.95, 0.6)
for k in range(12): crunch(12.85 + k * 0.12, 0.35, 12)
add(chirp(700, 1500, 0.12), 12.97, 0.16); add(chirp(800, 1700, 0.12), 13.12, 0.16)
add(boom(2.4, 2.8), 14.6, 1.3); rumble(14.6, 2.0, 0.6); whistle(14.8, 500, 1600, 0.8, 0.12); whistle(15.6, 1500, 300, 0.75, 0.14); add(thump(), 16.37, 0.9); add(thump(), 16.45, 0.7)
for k in range(10): add(thump(), 15.2 + k * 0.13, 0.3 * rng.uniform(0.4, 1))
# eyes
add(chirp(300, 1300, 0.12), 19.6, 0.3); ding(19.65, 79); giggle(19.9, 4, 0.05)
# house drop, hammer, hot feet
whistle(20.85, 1400, 500, 0.58, 0.14); add(thump(), 21.45, 1.1); add(boom(0.8, 0.8), 21.45, 0.5)
for k in range(6): add(knock(), 21.5 + k * 0.05, 0.4)
ding(22.0, 86)
for k in range(5): add(chirp(500, 900, 0.07), 24.95 + k * 0.28, 0.14)
add(lpn(1.6, 1, 2) * np.linspace(0.1, 0.6, int(1.6 * SR)), 24.6, 0.1)
# burp
for k in range(5): add(chirp(110 + k * 14, 150 + k * 18, 0.22), 26.4 + k * 0.27, 0.32)
burp(27.85, 1.25, 1.0); add(boom(1.8, 1.5), 27.85, 0.9); whistle(28.0, 500, 2200, 1.5, 0.12); add(chirp(1400, 1900, 0.2), 28.3, 0.06)
for j, m_ in enumerate([96, 103]): add(pluck(mtof(m_), 0.8, 0.3), 30.72 + j * 0.08, 0.16)
# lava
add(boom(1.6, 1.8), 31.45, 0.9); rumble(31.4, 4.0, 0.4); fireln(31.5, 24.4, 0.22)
for tb in [31.5, 31.95, 32.45]: splash(tb, 0.5)
for k in range(14): add(chirp(rng.uniform(700, 1100), rng.uniform(1200, 1800), 0.1), 33.0 + k * 0.14, 0.06)
for k in range(10): add(chirp(350, 900, 0.14), 35.25 + k * 0.12, 0.1); add(thump(), 35.85 + k * 0.12, 0.3)
# Bob hops
for tb in [37.64, 38.54, 39.39]: add(chirp(250, 800, 0.22), tb, 0.22)
whoosh(38.5, 0.6, 0.3)
for tb in [38.4, 39.25]: add(thump(), tb, 0.7); ding(tb, 84, 0.1)
# Steve
add(chirp(300, 900, 0.2), 40.75, 0.2); splash(41.15, 0.9); add(chirp(600, 90, 0.35), 41.15, 0.25); add(lpn(0.6, 1, 2) * ar(int(0.6 * SR), 4), 41.25, 0.2)
add(boom(0.8, 0.7), 41.85, 0.6); whistle(41.85, 400, 2600, 1.1, 0.2); splash(41.85, 0.8)
# Tim
add(chirp(300, 800, 0.2), 43.55, 0.2); bonk(44.25, 0.9); add(thump(), 44.25, 1.0); whistle(44.5, 900, 350, 0.65, 0.1)
for k in range(4): add(chirp(160, 130, 0.12), 45.2 + k * 0.07, 0.2)
splash(45.55, 0.9); add(thump(), 45.5, 0.8)
rumble(46.4, 4.5, 0.3); whoosh(46.4, 1.8, 0.4, True); whoosh(48.15, 0.7, 0.35); splash(48.2, 0.7); whoosh(49.0, 0.9, 0.4); splash(49.95, 0.9); ding(50.1, 91, 0.16)
for k in range(8): add(chirp(rng.uniform(700, 1100), rng.uniform(1300, 1900), 0.14), 49.1 + k * 0.1, 0.06)
# fishing
for tb in [51.4, 52.6]: add(chirp(260, 520, 0.1), tb, 0.12)
for k in range(8): add(knock(), 54.12 + k * 0.035, 0.22)
splash(54.2, 0.6); ding(54.35, 88, 0.14); sadt(55.0, 0.08)
# feeding
for t0 in [58.2, 58.85, 59.5, 64.3]:
    add(knock(), t0 - 0.1, 0.7); whoosh(t0 - 0.08, 0.45, 0.5); add(chirp(180, 420, 0.2), t0 - 0.05, 0.25); add(thump(), t0, 0.6)
whistle(59.5, 900, 1500, 0.8, 0.12)
for tb in [59.12, 59.78, 60.43, 65.45]: splash(tb, 0.5); [crunch(tb + 0.05 + k * 0.12, 0.4, 12) for k in range(3)]
for k in range(3): crunch(65.6 + k * 0.2, 0.5, 11)
burp(60.95, 0.45, 0.8, 130, 80); whistle(61.0, 1500, 350, 1.0, 0.14); add(thump(), 62.07, 1.0); bonk(62.07, 0.4)
ding(62.8, 84); giggle(63.0, 5, 0.06); add(chirp(130, 70, 0.4), 66.1, 0.4)
# quiet... tummy
for tb in [67.1, 67.9]: add(chirp(3600, 3300, 0.05), tb, 0.06); add(chirp(3600, 3300, 0.05), tb + 0.1, 0.06)
burp(67.5, 0.5, 0.25, 70, 55); rumble(68.4, 1.65, 0.7)
for k in range(9): add(chirp(90 + k * 12, 150 + k * 16, 0.17), 68.45 + k * 0.17, 0.35)
whistle(68.7, 200, 1300, 1.3, 0.1)
# popcorn!
add(boom(2.6, 2.8), 70.0, 1.4); rumble(70.0, 1.6, 0.5)
tt_ = 70.1
while tt_ < 77.5:
    popp(tt_, 0.36 * rng.uniform(0.4, 1) * (1 if tt_ < 74 else 0.6)); tt_ += rng.exponential(0.028 if tt_ < 73 else 0.06 if tt_ < 75 else 0.17)
choir([60, 64, 67, 72], 70.6, 2.2, 0.28)
for j, m_ in enumerate([72, 76, 79, 84, 88, 91]): add(pluck(mtof(m_), 0.7, 0.4), 70.75 + j * 0.07, 0.13)
for k in range(7): crunch(76.45 + k * 0.23, 0.28, 14)
giggle(76.8, 6, 0.05)
whistle(78.2, 1800, 500, 0.8, 0.14); add(boom(1.0, 1.0), 79.0, 0.7); add(thump(), 79.0, 1.0); [popp(79.0 + k * 0.05, 0.25) for k in range(7)]; ding(79.35, 84)
# the kernel
fireln(80.1, 8.0, 0.2)
for k in range(9): add(knock(), 82.0 + k * 0.1, 0.06 + k * 0.02)
popp(83.0, 1.3); add(thump(), 83.0, 0.5)
for j, m_ in enumerate([79, 84, 88, 96]): add(pluck(mtof(m_), 0.8, 0.4), 83.06 + j * 0.07, 0.15)
add(chirp(500, 900, 0.15), 84.95, 0.12); crunch(85.3, 0.8, 9); crunch(85.5, 0.5, 11); crunch(85.75, 0.4, 12); add(chirp(130, 70, 0.3), 86.2, 0.3)
burp(87.35, 0.4, 0.35, 120, 80)
import soundfile as sf
voice = np.zeros(N)
for i, l in enumerate(LINES):
    v, sr = sf.read('/home/claude/tts/e03_%d.wav' % i); v = v.mean(1) if v.ndim > 1 else v; assert sr == SR
    i0 = int(l['t'] * SR); j = min(N, i0 + len(v)); voice[i0:j] += v[:j - i0]
voice /= np.abs(voice).max()
bed = score([(0, 3.65, 'epic'), (3.65, 12.6, 'goofy'), (12.6, 20.8, 'mystery'), (20.8, 31.4, 'happy'), (31.4, 43.3, 'tense'), (43.3, 51.0, 'epic'), (51.0, 66.5, 'goofy'), (66.5, 70.0, 'mystery'), (70.0, 80.1, 'wonder'), (80.1, 88.2, 'goofy')], total=DUR, seed=33)[:N]
if len(bed) < N: bed = np.pad(bed, (0, N - len(bed)))
sfx = np.tanh(out * 1.1); sfx /= np.abs(sfx).max()
mix = duck(bed, voice, 0.75) * 0.2 + duck(sfx, voice, 0.7) * 0.42 + voice * 1.0
fo = int(0.25 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix = np.tanh(mix * 1.25) / np.tanh(1.25); mix *= 0.95 / np.abs(mix).max(); pcm = (mix * 32767).astype(np.int16)
with wave.open('audio_volcano.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())
for n_, x in (('voice', voice * .98), ('bed', duck(bed, voice) * .4), ('sfx', duck(sfx, voice, .5) * .62)):
    print(n_, 'rms', [round(float(np.sqrt(np.mean(x[int(a * SR):int((a + 8) * SR)] ** 2))), 3) for a in range(0, 88, 8)])
