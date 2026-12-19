"""Continuous background score for the Tiny Village series (Sam, Dec 19: "Add music or something too").
Original synthesized music only (numpy/scipy), never downloaded songs.

    from music import score, duck
    bed = score([(0, 12, 'happy'), (12, 20, 'mystery'), (20, 38, 'tense'), (38, 52, 'wonder'), (52, 70, 'goofy')], total=70, seed=3)
    mix = duck(bed, voice, 0.75) * 0.2 + duck(sfx, voice, 0.7) * 0.42 + voice   # voice LOUD (Sam: "increase the voice volume")

Moods: happy, mystery, tense, epic, wonder, goofy, sad. Each section loops whole bars of its own groove,
with a 0.35 s crossfade at section changes. Music must run the WHOLE video (no silent gaps)."""
import numpy as np
from scipy.signal import lfilter

SR = 44100
mtof = lambda m: 440.0 * 2 ** ((m - 69) / 12)


def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    return lfilter([1 - a], [1, -a], x)


def adsr(n, a=0.005, d=0.1, s=0.6, r=0.1):
    e = np.ones(n) * s
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = max(1, min(na, n)); e[:na] = np.linspace(0, 1, na)
    nd = max(0, min(nd, n - na)); e[na:na + nd] = np.linspace(1, s, nd)
    nr = max(1, min(nr, n)); e[-nr:] *= np.linspace(1, 0, nr)
    return e


def osc(f, n, kind='sine', ph=0.0):
    t = np.arange(n) / SR
    p = 2 * np.pi * f * t + ph
    if kind == 'sine': return np.sin(p)
    if kind == 'saw': return 2 * ((f * t + ph / 6.283) % 1) - 1
    if kind == 'square': return np.sign(np.sin(p))
    if kind == 'tri': return 2 * np.abs(2 * ((f * t) % 1) - 1) - 1


def pluck(m, dur):
    n = int(dur * SR); f = mtof(m); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (3 + h * 2.5)) / h for h in range(1, 6))
    return x * adsr(n, 0.002, 0.05, 1, 0.03) * 0.5


def bell(m, dur):
    n = int(dur * SR); f = mtof(m); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t + 2.2 * np.exp(-t * 3) * np.sin(2 * np.pi * f * 3.5 * t)) * np.exp(-t * 2.2) * 0.35


def marimba(m, dur):
    n = int(dur * SR); f = mtof(m); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)) * np.exp(-t * 7) * 0.5


def pad(ms, dur, bright=1800):
    n = int(dur * SR)
    x = sum(osc(mtof(m) * d, n, 'saw', ph=m * 0.37 + d) for m in ms for d in (0.996, 1.004))
    return lp(lp(x, bright), bright) * adsr(n, 0.25, 0.3, 0.8, 0.35) * 0.09


def bass(m, dur, kind='sine', cut=600):
    n = int(dur * SR)
    x = osc(mtof(m), n, 'sine') * 0.7 + lp(osc(mtof(m), n, kind), cut) * 0.5
    return x * adsr(n, 0.004, 0.08, 0.75, 0.05) * 0.55


def lead(m, dur, kind='square', cut=2500):
    n = int(dur * SR); t = np.arange(n) / SR
    f = mtof(m) * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.15))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) if kind == 'square' else (2 * ((ph / 6.283) % 1) - 1)
    return lp(x, cut) * adsr(n, 0.01, 0.08, 0.6, 0.06) * 0.16


def kick():
    n = int(0.32 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-t * 28)) / SR) * np.exp(-t * 9) * 0.9


def snare(rng):
    n = int(0.2 * SR); t = np.arange(n) / SR
    return (lp(rng.standard_normal(n), 6000) * 0.6 + np.sin(2 * np.pi * 190 * t) * 0.4) * np.exp(-t * 18) * 0.5


def clap(rng):
    n = int(0.18 * SR); t = np.arange(n) / SR
    e = np.exp(-t * 22) + 0.6 * np.exp(-np.maximum(0, t - 0.012) * 40) * (t > 0.012)
    return np.diff(rng.standard_normal(n), prepend=0) * e * 0.35


def hat(rng, open_=False):
    n = int((0.18 if open_ else 0.045) * SR); t = np.arange(n) / SR
    return np.diff(rng.standard_normal(n), prepend=0) * np.exp(-t * (14 if open_ else 70)) * 0.16


def tom(m):
    n = int(0.4 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(mtof(m) * (1 + 0.6 * np.exp(-t * 20))) / SR) * np.exp(-t * 7) * 0.6


# mood: bpm, chord progression (MIDI roots + quality), scale for melodies, instruments
MAJ, MIN = [0, 4, 7], [0, 3, 7]
MOODS = {
    'happy':   dict(bpm=112, prog=[(60, MAJ), (67, MAJ), (69, MIN), (65, MAJ)], scale=[0, 2, 4, 7, 9], lead='pluck', drums='pop'),
    'goofy':   dict(bpm=124, prog=[(67, MAJ), (62, MAJ), (67, MAJ), (60, MAJ)], scale=[0, 2, 4, 5, 7, 9, 11], lead='marimba', drums='oompah'),
    'mystery': dict(bpm=92,  prog=[(57, MIN), (53, MAJ), (60, MAJ), (55, MAJ)], scale=[0, 2, 3, 5, 7, 8, 10], lead='bell', drums='soft'),
    'tense':   dict(bpm=140, prog=[(62, MIN), (62, MIN), (58, MAJ), (60, MAJ)], scale=[0, 2, 3, 5, 7, 8, 10], lead='saw', drums='drive'),
    'epic':    dict(bpm=100, prog=[(60, MIN), (56, MAJ), (63, MAJ), (58, MAJ)], scale=[0, 2, 3, 5, 7, 8, 10], lead='saw', drums='toms'),
    'wonder':  dict(bpm=80,  prog=[(65, MAJ), (69, MIN), (62, MIN), (70, MAJ)], scale=[0, 2, 4, 7, 9], lead='bell', drums='none'),
    'sad':     dict(bpm=76,  prog=[(57, MIN), (53, MAJ), (48, MAJ), (55, MAJ)], scale=[0, 2, 3, 5, 7, 8, 10], lead='pluck', drums='none'),
}


def section(mood, dur, rng):
    M = MOODS[mood]; beat = 60 / M['bpm']; bar = beat * 4
    n = int(dur * SR) + SR; out = np.zeros(n)

    def put(x, t, g=1.0):
        i = int(t * SR)
        if i >= n: return
        j = min(n, i + len(x)); out[i:j] += x[:j - i] * g
    # a 2-bar melody motif per chord, reused with variation (catchy, not random noodling)
    motif = [(s, rng.choice([0, 1, 2, 3, 4])) for s in [0, 1, 1.5, 2, 3, 3.5]]
    bars = int(np.ceil(dur / bar)) + 1
    for b in range(bars):
        t0 = b * bar
        root, q = M['prog'][b % len(M['prog'])]
        chord = [root + i for i in q]
        put(pad([c - 12 for c in chord] + [chord[0]], bar + 0.3, 2200 if mood != 'tense' else 1400), t0, 1.0)
        # bass
        if mood in ('tense',):
            for k in range(16): put(bass(root - 24 + (12 if k % 4 == 2 else 0), beat / 4 * 0.9, 'saw', 500), t0 + k * beat / 4, 0.8)
        elif mood == 'goofy':
            for k in range(4): put(bass(root - 24 + (7 if k % 2 else 0), beat * 0.45, 'square', 700), t0 + k * beat, 0.9)
        elif mood in ('wonder', 'sad'):
            put(bass(root - 24, bar * 0.95), t0, 0.7)
        else:
            for k in range(8): put(bass(root - 24 + (12 if k in (3, 7) else 0), beat / 2 * 0.85), t0 + k * beat / 2, 0.75)
        # melody: motif on chord/scale tones, varied every other bar
        sc = M['scale']
        for s, deg in motif:
            if b % 4 == 3 and s > 2: continue
            d2 = (deg + (b % 2) * (1 if s == 3 else 0)) % len(sc)
            m = root + 12 + sc[d2] - (12 if mood in ('epic', 'tense') else 0)
            L = M['lead']
            x = pluck(m, beat * 0.9) if L == 'pluck' else bell(m, beat * 1.6) if L == 'bell' else marimba(m, beat * 0.7) if L == 'marimba' else lead(m, beat * 0.5, 'saw', 2000)
            put(x, t0 + s * beat, 0.55 if L != 'saw' else 0.8)
        if mood in ('wonder', 'mystery', 'sad'):
            for k in range(8): put(bell(chord[k % 3] + 12 + (12 if k > 3 else 0), beat), t0 + k * beat / 2, 0.25)
        # drums
        D = M['drums']
        for k in range(4):
            tb = t0 + k * beat
            if D == 'pop':
                if k in (0, 2): put(kick(), tb)
                if k in (1, 3): put(clap(rng), tb)
                for h in range(2): put(hat(rng), tb + h * beat / 2, 0.8)
            elif D == 'drive':
                put(kick(), tb)
                if k in (1, 3): put(snare(rng), tb)
                for h in range(4): put(hat(rng), tb + h * beat / 4, 0.7 if h % 2 else 1)
            elif D == 'oompah':
                if k in (0, 2): put(kick(), tb, 0.7)
                if k in (1, 3): put(snare(rng), tb, 0.5)
                put(hat(rng), tb + beat / 2, 0.8)
            elif D == 'soft':
                if k == 0: put(kick(), tb, 0.6)
                put(hat(rng), tb + beat / 2, 0.5)
            elif D == 'toms':
                if k in (0, 2): put(kick(), tb)
                if k == 3: [put(tom(45 - j * 3), tb + j * beat / 3, 0.7) for j in range(3)]
                if k in (1, 3): put(snare(rng), tb, 0.8)
    return out[:int(dur * SR)]


def score(sections, total, seed=1):
    """sections = [(t0, t1, mood), ...] covering 0..total. Returns mono float array at 44.1 kHz, peak ~0.9."""
    rng = np.random.default_rng(seed)
    out = np.zeros(int(total * SR) + 1)
    X = int(0.35 * SR)
    for t0, t1, mood in sections:
        s = section(mood, (t1 - t0) + 0.35, rng)
        s[:X] *= np.linspace(0, 1, X) if t0 > 0 else 1
        s[-X:] *= np.linspace(1, 0, X)
        i = int(t0 * SR); j = min(len(out), i + len(s)); out[i:j] += s[:j - i]
    out = np.tanh(out * 1.5) / 1.5
    return out / (np.abs(out).max() + 1e-9) * 0.9


def duck(music, voice, depth=0.75):
    """Lower the music under narration (smooth). voice and music same length."""
    v = np.abs(voice) / (np.abs(voice).max() + 1e-9)
    e = np.convolve(v, np.ones(2205) / 2205, 'same')
    g = 1 - depth * np.clip(e * 8, 0, 1)
    g = np.convolve(g, np.ones(6615) / 6615, 'same')
    return music * g
