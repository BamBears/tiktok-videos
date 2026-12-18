import numpy as np, pickle, wave

SR = 44100
DUR = 60.0
N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(1)
import json
D = json.load(open('met2.json'))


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

# cold open 0-3.5
n = int(3.5 * SR); tt = np.arange(n) / SR
add((np.sin(2 * np.pi * 41 * tt) + 0.5 * np.sin(2 * np.pi * 43.5 * tt)) * np.minimum(1, tt / 0.4) * 0.5, 0.0, 0.5)
add(lpn(3.5, 60, 25) * np.minimum(1, tt / 0.5), 0.0, 0.35)
for tb in [0.4, 0.7, 1.4, 1.7, 2.4, 2.7]: add(thump(), tb, 0.8)
add(noise_sweep(0.35, True), 3.15, 0.6)
add(boom(1.4, 1.0), 3.48, 0.9)
for k in range(3): add(chirp(2600, 2500, 0.03), 3.7 + k * 0.25, 0.25)
# morning
bpm = 112; beat = 60 / bpm
mel = [72, 76, 79, 76, 74, 76, 72, 69, 72, 74, 76, 79, 81, 79, 76, 74]
basses = [48, 48, 45, 45, 41, 41, 43, 43]
t = 4.55; k = 0
while t < 10.2:
    g = 0.5 if 8.5 < t < 10.0 else 1.0
    add(pluck(mtof(mel[k % 16]), 0.3), t, 0.16 * g)
    if k % 2 == 0: add(bass(mtof(basses[(k // 2) % 8]), beat * 0.9), t, 0.26 * g)
    add(hat(), t + beat * 0.5, 0.2 * g)
    t += beat; k += 1
for tb in [5.0, 6.3, 7.2]: add(chirp(3200, 4200, 0.08), tb, 0.06); add(chirp(3600, 4600, 0.07), tb + 0.1, 0.05)
# boot: reel + sad trombone + Tim giggling
for k in range(8): add(chirp(1500, 1700, 0.03), 7.9 + k * 0.07, 0.1)
add(lpn(0.3, 2, 8) * np.exp(-np.arange(int(0.3 * SR)) / SR * 9), 8.5, 0.3)
for j, (m_, d_) in enumerate([(55, 0.35), (54, 0.35), (53, 0.35), (52, 0.9)]): add(trombone(m_, d_), 8.65 + j * 0.37, 0.16)
giggle(8.9, 7, 0.06)
# doom
add(chirp(800, 90, 0.5), 10.35, 0.3)
n = int(29 * SR); tt = np.arange(n) / SR
dr = (np.sin(2 * np.pi * mtof(33) * tt) + 0.7 * np.sin(2 * np.pi * mtof(34) * tt) + 0.35 * np.sin(2 * np.pi * mtof(40) * tt)) * np.minimum(1, tt / 1.0)
add(dr * 0.5, 10.4, 0.24)
for k in range(16):
    t0 = 10.5 + k * 0.42 + (k % 3) * 0.13
    if t0 < 14: add(noise_sweep(1.0, False) * 0.6 + chirp(1600, 500, 1.0, 0.15), t0, 0.12)
add(chirp(700, 1400, 0.15) + chirp(1050, 2100, 0.15), 14.3, 0.25)
add(noise_sweep(0.4, True), 14.75, 0.4)
# impacts
last_w = -9
for m in D['meteors']:
    ti, s = m[0], m[3]
    if ti < 4.5: continue
    big = s > 2
    if ti - 1.0 - last_w > 0.3 or big:
        add(noise_sweep(1.0, True) * (1.5 if big else 1), ti - 1.0, 0.18 if not big else 0.5); last_w = ti - 1.0
    add(boom(s if not big else 2.5, 1.8 if not big else 4.0), ti, (0.5 if not big else 1.0) * (1.25 if abs(ti - 15.2) < 0.01 else 1))
n = int(1.6 * SR); tt = np.arange(n) / SR
add(np.sin(2 * np.pi * 3100 * tt) * np.exp(-tt * 1.8), 15.25, 0.05)
for k in range(8): add(chirp(2400, 3400, 0.09), 15.6 + k * 0.3, 0.08)
# action music
bpm = 150; beat = 60 / bpm
ost = [57, 60, 64, 60, 57, 60, 65, 60, 56, 59, 64, 59, 57, 60, 64, 67]
t = 19.6; k = 0
while t < 37.6:
    add(pluck(mtof(ost[k % 16]), 0.18, 1.4), t, 0.085)
    if k % 2 == 0:
        add(kick(), t, 0.38); add(bass(mtof([45, 45, 41, 44][(k // 8) % 4]), beat * 0.9), t, 0.24)
    else: add(hat(), t, 0.24)
    t += beat / 2; k += 1
# house launch + landing crash
add(chirp(200, 900, 0.9, 0.6), 23.25, 0.3)
add(boom(1.0, 1.2), 24.45, 0.6); add(lpn(0.5, 1, 4) * np.exp(-np.arange(int(0.5 * SR)) / SR * 7), 24.45, 0.4)
# chopper keeps chopping
tk = 25.5
while tk < 27.4:
    add(knock(), tk, 0.35); tk += 0.9
# close call skid, trip, marshmallow, drag
add(lpn(0.35, 3, 10) * np.linspace(1, 0, int(0.35 * SR)), 28.0, 0.3)
add(thump(), 29.45, 0.9); add(chirp(300, 160, 0.2), 29.5, 0.2)
add(pluck(mtof(84), 0.4), 32.85, 0.12); add(pluck(mtof(88), 0.4), 32.95, 0.1)
add(noise_sweep(0.4, False), 34.0, 0.25)
add(chirp(600, 1200, 0.12), 34.6, 0.15)
# bonks
lb = -9
for ev in D['events']:
    if ev[1] == 'bonk' and ev[0] > 4.5 and ev[0] - lb > 0.18:
        lb = ev[0]; add(chirp(rng.uniform(220, 300), rng.uniform(700, 900), 0.22), ev[0], 0.12)
# big one
add(chirp(1500, 220, 1.4, 1.0), 37.6, 0.22)
n = int(3 * SR); tt = np.arange(n) / SR
add(np.sin(2 * np.pi * 2600 * tt) * np.exp(-tt * 1.2), 39.05, 0.04)
# egg
n = int(8.5 * SR); tt = np.arange(n) / SR
pad = sum(np.sin(2 * np.pi * mtof(m_) * tt + i) for i, m_ in enumerate([57, 60, 64, 71]))
add(pad * np.minimum(1, tt / 1.5) * np.minimum(1, (8.5 - tt) / 1.0) * 0.12, 39.8, 0.6)
for tb in [43.5, 43.85, 44.15, 44.4]: add(thump(), tb, 0.7)
add(lpn(0.35, 1, 3) * np.exp(-np.arange(int(0.35 * SR)) / SR * 10), 44.6, 0.8)
add(boom(0.6, 0.8), 44.6, 0.5)
for k in range(12):
    tk = 44.9 + k * 0.14
    if tk < 46.6: add(chirp(1800, 1500, 0.03), tk, 0.12)
add(chirp(400, 1600, 0.12), 46.6, 0.4); add(pluck(mtof(96), 0.5), 46.65, 0.15); add(pluck(mtof(100), 0.5), 46.72, 0.12)
n = int(0.4 * SR); tt = np.arange(n) / SR
sq = np.sin(2 * np.pi * np.cumsum(900 + 500 * np.sin(2 * np.pi * 7 * tt) + 600 * tt) / SR) * env(n, 0.01)
add(sq, 47.0, 0.25)
for ts in [47.8, 53.5]:
    add(chirp(500, 900, 0.35, 0.7), ts - 0.4, 0.18)
    add(lpn(0.25, 1, 2) * np.exp(-np.arange(int(0.25 * SR)) / SR * 12), ts, 0.6)
    add(noise_sweep(0.6, False), ts + 0.02, 0.45)
for k in range(3): add(chirp(250, 600, 0.15), 48.4 + k * 0.27, 0.12)
for j, m_ in enumerate([84, 88, 91, 88, 86, 88, 84, 91, 93, 91, 88, 86, 84, 88, 91, 96]):
    add(pluck(mtof(m_), 0.8, 0.3), 49.3 + j * 0.25, 0.11)
add(bass(mtof(48), 2.0), 49.3, 0.18); add(bass(mtof(45), 2.0), 51.3, 0.18)
# hair on fire: panicked yelps, then splash + sizzle
for k in range(10): add(chirp(900 + 300 * (k % 2), 1500, 0.1), 53.85 + k * 0.15, 0.1)
add(lpn(0.4, 1, 3) * np.exp(-np.arange(int(0.4 * SR)) / SR * 8), 55.3, 0.7)
n = int(0.4 * SR); add(sweep(700, 150, 0.4) * env(n, 0.002), 55.32, 0.4)
n = int(2.4 * SR); tt = np.arange(n) / SR
add(np.diff(rng.standard_normal(n), prepend=0) * np.exp(-tt * 1.2) * 0.4, 55.45, 0.25)
# goofy outro
for j, m_ in enumerate([72, 76, 74, 71, 72, 79, 76, 72, 74, 72]):
    add(pluck(mtof(m_), 0.25, 1.2), 56.2 + j * 0.3, 0.13)
    if j % 2 == 0: add(bass(mtof(48 if j < 6 else 43), 0.5), 56.2 + j * 0.3, 0.2)
giggle(56.3, 9, 0.07); giggle(58.0, 7, 0.06)

# narration + ducking
import soundfile as sf
music = out.copy(); voice = np.zeros(N)
NT = [0.3, 3.7, 5.0, 8.6, 10.5, 12.3, 14.4, 20.0, 23.5, 25.95, 29.5, 32.6, 35.4, 41.5, 43.8, 50.4, 52.3, 56.6]
for i, t0 in enumerate(NT):
    v, sr = sf.read('../tts/m2_%d.wav' % i)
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
out *= 0.92 / max(1e-6, np.abs(out).max())
pcm = (out * 32767).astype(np.int16)
with wave.open('audio_met2.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())
print('ok')
