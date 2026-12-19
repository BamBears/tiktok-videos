import numpy as np, pickle, wave

SR = 44100
DUR = 62.2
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

# cold open: slow-mo rolling rumble
rumble(0.0, 3.5, 0.55)
for tb in [0.4, 0.75, 1.4, 1.75, 2.4, 2.75]: add(thump(), tb, 0.8)
for k in range(5): add(chirp(900, 1500, 0.1), 0.5 + k * 0.55, 0.06)
add(noise_sweep(0.35, True), 3.15, 0.6); add(boom(1.2, 0.9), 3.48, 0.8)
for k in range(3): add(chirp(2600, 2500, 0.03), 3.85 + k * 0.25, 0.22)
# sad village life, plodding
groove(4.7, 9.8, 92, [60, None, 63, None, 62, None, 58, None, 60, None, 63, 65, 63, None, 58, None], [48, 46, 44, 43], 0.9, False)
for tb in [5.0, 6.6]: add(chirp(3200, 4200, 0.08), tb, 0.06)
for tb in [5.9, 7.0, 8.0]: add(chirp(220, 420, 0.12), tb, 0.12)   # bubbling pot
add(lpn(0.25, 2, 8) * ar(int(0.25 * SR), 14), 9.2, 0.4)
for j, (m_, d_) in enumerate([(51, 0.3), (50, 0.3), (49, 0.75)]): add(trombone(m_, d_), 8.6 + j * 0.36, 0.1)
# the hand
choir([48, 55, 60, 63], 9.9, 3.0, 0.3); rumble(10.0, 2.9, 0.3)
for tb in [10.4, 10.55]: add(chirp(700, 1200, 0.1), tb, 0.12)
add(chirp(1000, 1500, 0.08) , 12.6, 0.15); add(knock(), 12.9, 0.5)
add(chirp(1800, 260, 0.8), 12.9, 0.28); add(noise_sweep(0.8, True), 12.9, 0.4)
add(boom(2.2, 2.6), 13.7, 1.3); add(lpn(0.5, 1, 5) * ar(int(0.5 * SR), 7), 13.7, 0.6)
for k in range(9): add(lpn(0.12, 2, 6) * ar(int(0.12 * SR), 25), 14.2 + k * 0.13, 0.16)  # soup splats
n = int(1.2 * SR); add(np.sin(2 * np.pi * 2900 * np.arange(n) / SR) * ar(n, 2.4), 13.8, 0.035)
# turnip bonk + silence + Tim
bonk(16.25, 0.55); bonk(16.75, 0.2); giggle(16.5, 5, 0.06)
for tb in [17.5, 18.2]: add(chirp(3600, 3300, 0.05), tb, 0.05); add(chirp(3600, 3300, 0.05), tb + 0.09, 0.05)
for k in range(5): add(knock(), 17.6 + k * 0.23, 0.1)
for tb in [18.95, 19.43, 19.91]: add(chirp(350, 900, 0.22, 0.8) , tb, 0.22)
for j, m_ in enumerate([84, 88, 91, 96, 100, 103]): add(pluck(mtof(m_), 0.7, 0.4), 20.2 + j * 0.07, 0.13)
choir([60, 64, 67, 72], 20.2, 1.1, 0.22)
# frenzy
groove(21.3, 30.7, 164, [72, 72, 79, 76, 72, 74, 76, 79, 81, 79, 76, 74, 72, 76, 74, 71], [48, 45, 41, 43], 0.95)
for k in range(26): crunch(21.9 + k * 0.085 + rng.uniform(0, 0.03), 0.22)
for k in range(10): add(chirp(rng.uniform(700, 1100), rng.uniform(1200, 1800), 0.1), 21.35 + k * 0.2, 0.06)
# fight
for k in range(4): add(chirp(200, 320, 0.16), 24.15 + k * 0.28, 0.12)
for k in range(13): bonk(25.2 + k * 0.135, 0.3 * rng.uniform(0.6, 1.1))
add(lpn(1.8, 4, 8) * np.minimum(1, np.linspace(0, 12, int(1.8 * SR))), 25.15, 0.2)
add(chirp(500, 1300, 0.2), 25.2, 0.2); add(pluck(mtof(88), 0.3), 26.3, 0.18); add(pluck(mtof(93), 0.4), 26.4, 0.18)
# mike: three bonks
for tb, g in [(28.15, 0.8), (29.1, 0.9), (29.95, 1.1)]: add(thump(), tb, g); bonk(tb, 0.5); add(chirp(300, 240, 0.25), tb + 0.05, 0.08)
# church
choir([60, 64, 67, 72], 30.8, 1.35, 0.42); choir([57, 60, 65, 72], 32.1, 1.35, 0.42); choir([55, 59, 62, 67], 33.4, 0.95, 0.38)
for tb in [30.8, 32.1, 33.4]:
    n = int(2.0 * SR); tt = np.arange(n) / SR; add(sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, d in [(523, 2), (1046, 3), (1440, 4), (2090, 6)]), tb, 0.09)
# Tim eating: the choir is cut, tiptoe bass + crunches
for k, m_ in enumerate([48, 51, 54, 51, 48, 51, 54, 57]): add(pluck(mtof(m_), 0.25, 0.6), 34.35 + k * 0.4, 0.16)
for k in range(9): crunch(34.42 + k * 0.36, 0.5, 11); crunch(34.5 + k * 0.36, 0.3, 14)
add(chirp(120, 70, 0.35), 37.3, 0.3)
# wobble, creak, roll
for k in range(4): add(sweep(180 + 30 * (k % 2), 130, 0.26) * env(int(0.26 * SR), 0.02), 37.65 + k * 0.28, 0.25)
for k in range(5): add(chirp(800, 1500, 0.12), 38.1 + k * 0.17, 0.09)
rumble(38.7, 10.9, 0.62)
groove(39.6, 49.4, 176, [57, 60, 64, 60, 57, 60, 65, 60, 56, 59, 64, 59, 57, 60, 64, 67], [45, 45, 41, 44], 1.0)
tb = 39.7
while tb < 49.3: add(thump(), tb, 0.5); tb += 0.42
# steve
add(chirp(900, 1600, 0.1), 41.1, 0.14); add(lpn(0.4, 1, 6) * ar(int(0.4 * SR), 9), 41.2, 0.6); add(chirp(700, 90, 0.35), 41.2, 0.28)
add(chirp(150, 1400, 0.18), 43.45, 0.4); add(pluck(mtof(91), 0.3), 43.5, 0.12)
# mike's house
add(chirp(700, 1400, 0.14), 44.0, 0.2); add(boom(1.3, 1.6), 44.8, 0.9)
for k in range(12): add(knock(), 44.8 + k * 0.075, 0.45 * rng.uniform(0.4, 1)); crunch(44.8 + k * 0.08, 0.35)
add(lpn(0.8, 1, 4) * ar(int(0.8 * SR), 5), 44.85, 0.5)
for j, (m_, d_) in enumerate([(55, 0.25), (54, 0.25), (53, 0.6)]): add(trombone(m_, d_), 45.95 + j * 0.28, 0.1)
# dive, crash, crack
add(noise_sweep(0.45, False), 48.35, 0.3); add(thump(), 48.85, 0.8)
add(boom(2.0, 2.0), 49.6, 1.2)
for k in range(6): crunch(49.6 + k * 0.05, 0.6, 9)
add(lpn(0.3, 1, 2) * ar(int(0.3 * SR), 14), 50.35, 0.9); add(boom(0.9, 1.0), 50.85, 0.6)
for k in range(8): crunch(50.35 + k * 0.06, 0.5, 9)
add(chirp(300, 1500, 0.5, 0.7), 51.15, 0.2); add(noise_sweep(0.5, True), 51.1, 0.15)
choir([48, 54, 60, 63], 51.5, 3.3, 0.2)
for j, m_ in enumerate([76, 82, 75]): add(pluck(mtof(m_), 1.2, 0.3), 52.7 + j * 0.45, 0.12)
# they look: drop to near silence, sting
add(lpn(0.05, 1, 2), 55.55, 0.2); add(bass(mtof(33), 1.4) , 55.6, 0.6)
n = int(1.3 * SR); tt = np.arange(n) / SR
add(sum(np.sin(2 * np.pi * mtof(m_) * tt * (1 + 0.003 * np.sin(38 * tt))) for m_ in (81, 82, 87)) * np.minimum(1, tt / 0.05) * np.minimum(1, (1.3 - tt) / 0.3), 55.6, 0.05)
add(chirp(3600, 3300, 0.05), 56.5, 0.05); add(chirp(3600, 3300, 0.05), 56.6, 0.05)
# milk
for j, m_ in enumerate([72, 76, 79, 84]): add(pluck(mtof(m_), 0.3), 57.0 + j * 0.1, 0.12)
n = int(1.45 * SR); tt = np.arange(n) / SR
add(lpn(1.45, 3, 7) * np.minimum(1, tt / 0.05) * np.minimum(1, (1.45 - tt) / 0.3), 57.85, 0.45)
for k in range(14): add(chirp(rng.uniform(250, 500), rng.uniform(600, 900), 0.07), 57.95 + k * 0.1, 0.1)
giggle(58.3, 7, 0.05)
# outro
for j, m_ in enumerate([72, 76, 74, 71, 72, 79, 76, 72]):
    add(pluck(mtof(m_), 0.25, 1.2), 59.65 + j * 0.26, 0.13)
    if j % 2 == 0: add(bass(mtof(48 if j < 4 else 43), 0.5), 59.65 + j * 0.26, 0.22)
for k in range(6): crunch(59.9 + k * 0.22, 0.14, 18)
add(chirp(260, 120, 0.22), 61.3, 0.35); add(pluck(mtof(60), 0.5), 61.75, 0.22); add(pluck(mtof(72), 0.5), 61.75, 0.16)

# narration + ducking
import soundfile as sf
music = out.copy(); voice = np.zeros(N)
NT = [l['t'] for l in LINES]
for i, t0 in enumerate(NT):
    v, sr = sf.read('/home/claude/tts/e02_%d.wav' % i)
    if v.ndim > 1: v = v.mean(1)
    xs = np.arange(int(len(v) * SR / sr)) / SR
    v = np.interp(xs, np.arange(len(v)) / sr, v)
    i0 = int(t0 * SR); j = min(N, i0 + len(v)); voice[i0:j] += v[:j - i0]
vn = voice / (np.abs(voice).max() + 1e-9)
env_v = np.convolve(np.abs(vn), np.ones(2205) / 2205, 'same')
duck = 1 - 0.55 * np.clip(env_v * 8, 0, 1)
duck = np.convolve(duck, np.ones(4410) / 4410, 'same')
out = np.tanh(music * 1.2) / (np.abs(np.tanh(music * 1.2)).max() + 1e-9) * duck * 0.7 + vn * 0.95
fi = int(0.1 * SR); out[:fi] *= np.linspace(0, 1, fi)
fo = int(0.5 * SR); out[-fo:] *= np.linspace(1, 0, fo)
out = np.tanh(out * 1.3) / np.tanh(1.3)
out *= 0.84 / max(1e-6, np.abs(out).max())
pcm = (out * 32767).astype(np.int16)
with wave.open('audio_cookie.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())
print('ok')
