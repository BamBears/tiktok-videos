"""Sound for story 7 (Crush In My Closet). All synthesized (sfx.py)."""
import json, os, sys
sys.path.insert(0, '/home/claude/stories/kit')
from sfx import *
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
DUR = TM['duration']
C = dict(json.load(open(os.path.join(HERE, 'cuts.json'))))


def W(i, word, n=0):
    k = 0
    for w in TM['lines'][i]['words']:
        if w['w'].strip('.,?!:').lower() == word.lower():
            if k == n:
                return w['s']
            k += 1
    raise KeyError(word)


b = Bus(DUR)
r2 = np.random.default_rng(7)
for t in list(C.values())[1:]:
    b.add(whoosh(0.3), max(0, t - 0.15), 0.06)


def ding(f=1318.0, d=0.9):
    t = tt(d)
    return norm(sum(g * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, g, k in ((1, 1, 5), (1.5, 0.6, 6), (3.01, 0.2, 9))))


def achoo():
    a = tt(0.22); ah = np.sin(2 * np.pi * np.cumsum(420 + 900 * a) / SR) * np.sin(np.pi * a / 0.22) * 0.35
    c = tt(0.35); ch = filt(rng.standard_normal(len(c)), 'band', [1200, 6000], 2) * np.exp(-c * 11)
    return norm(np.concatenate([ah, np.zeros(int(0.05 * SR)), norm(ch)]))


def ring():
    t = tt(0.45)
    x = (np.sin(2 * np.pi * 1760 * t) + np.sin(2 * np.pi * 2217 * t)) * (np.sin(2 * np.pi * 22 * t) > 0)
    return norm(x * np.minimum(1, np.minimum(t, 0.45 - t) / 0.02))


def splash():
    t = tt(1.1)
    x = filt(rng.standard_normal(len(t)), 'band', [400, 5000], 2) * np.exp(-t * 4) * np.minimum(1, t / 0.01)
    x += filt(rng.standard_normal(len(t)), 'low', 300) * np.exp(-t * 8) * 1.5
    return norm(x)


def voiceoo(f, d=0.3):
    t = tt(d)
    fr = f * (1 + 0.03 * np.sin(2 * np.pi * 7 * t))
    x = signal.sawtooth(2 * np.pi * np.cumsum(fr) / SR)
    return norm(filt(x, 'band', [350, 1500], 2) * np.sin(np.pi * t / d) ** 0.5)


def steps(t0, t1, gap, g, fn=step):
    t = t0
    while t < t1:
        b.add(fn(), t, g); t += gap


# hook: sneeze in the closet + sting, all inside the first second
b.add(boom(1.4), 0.0, 0.45); b.add(achoo(), 0.02, 0.6); b.add(sting(1.2), 0.0, 0.14)
b.add(squeak(0.25), C['youjump'], 0.12); b.add(thud(), C['youjump'] + 0.35, 0.4)
b.add(creak(0.5, 260), C['crush'] + 0.05, 0.3); b.add(ding(1568), W(1, 'CRUSH'), 0.3); b.add(chirp(), W(1, 'CRUSH') + 0.2, 0.12)
b.add(creak(0.6, 150), C['momhome'], 0.3); b.add(boom(1.0), W(1, 'Mom'), 0.3); steps(C['momhome'] + 0.3, C['hoodie'], 0.33, 0.35)
b.add(swish(0.5), C['hoodie'] + 0.05, 0.25); b.add(ding(988), W(2, 'hoodie'), 0.2)
b.add(thud(), W(3, 'ONE'), 0.55); b.add(thud(), W(3, 'No'), 0.45); b.add(boom(1.6), W(3, 'EVER'), 0.55); b.add(sting(1.6), W(3, 'EVER'), 0.2)
for i in range(10):
    b.add(chirp(), C['club'] + 0.1 + i * 0.45, 0.05, float(r2.uniform(-0.8, 0.8)))
for i in range(5):
    b.add(ding(1046 * (1 + 0.12 * i), 0.5), C['eight'] + 0.1 + i * 0.18, 0.07)
b.add(achoo(), C['upstairs'] + 0.75, 0.55)
b.add(creak(0.4, 220), C['yell'] + 0.1, 0.3); b.add(boom(1.0), C['yell'] + 0.25, 0.35); steps(C['yell'] + 0.35, C['closetz'], 0.28, 0.4)
b.add(sting(1.8), W(6, 'CLOSET'), 0.35); b.add(boom(1.8), W(6, 'CLOSET'), 0.55)
b.add(swish(0.6), C['dive'], 0.5); b.add(thud(), C['dive'] + 0.5, 0.75)
b.add(heartbeat(C['ring'] - C['why'], 112), C['why'], 0.5)
b.add(squeak(0.2), C['uh'] + 0.2, 0.08)
b.add(tap(600), W(10, 'ONE'), 0.3); b.add(ding(400, 0.4), W(10, 'eyebrow'), 0.25)
for k in range(3):
    b.add(ring(), C['ring'] + 0.05 + k * 0.6, 0.3)
b.add(sting(1.2), W(11, 'RINGING'), 0.18)
for i, f in enumerate((262, 392, 330, 523, 247, 440, 294, 587, 220)):
    b.add(voiceoo(f), C['sing'] + i * 0.23, 0.16)
b.add(squeak(0.5), W(12, 'Badly'), 0.14)
steps(C['backout'] + 0.2, C['sweaty'] - 0.4, 0.3, 0.3); b.add(creak(0.4, 200), C['sweaty'] - 0.4, 0.25); b.add(tap(350), C['sweaty'] - 0.05, 0.5)
for i in range(3):
    b.add(ding(700 - i * 110, 0.3), C['sweaty'] + 0.1 + i * 0.2, 0.14)
b.add(flop(), C['sweaty'] + 0.05, 0.3)
b.add(swish(1.0), C['second'], 0.3); b.add(boom(1.6), W(15, 'SECOND'), 0.45); b.add(sting(1.4), W(15, 'SECOND'), 0.2)
steps(C['roof'] + 0.2, C['tree'], 0.22, 0.3, lambda: tap(500))
b.add(creak(0.8, 130), C['tree'] + 0.5, 0.22)
b.add(swish(0.8), C['jump1'] + 0.15, 0.45); b.add(flop(), C['bow'] - 0.45, 0.6); b.add(ding(1318), W(18, 'PERFECT'), 0.25)
for i, f in enumerate((784, 988, 1175)):
    b.add(ding(f, 0.8), C['bow'] + 0.3 + i * 0.1, 0.18)
b.add(swish(0.7), C['jump2'] + 0.2, 0.45)
for n in (0, 1):
    t_ = W(20, 'Branch', n)
    b.add(thud(), t_, 0.65); b.add(creak(0.25, 320), t_, 0.3); b.add(swish(0.3), t_ + 0.05, 0.3)
b.add(splash(), W(20, 'SPLASH') - 0.03, 0.8); b.add(boom(1.6), W(20, 'SPLASH'), 0.5)
b.add(sting(1.6), C['stare'], 0.18); b.add(thud(), W(22, 'closes') + 0.02, 0.65)
steps(C['steps'] + 0.3, C['sorry'] - 0.3, 0.3, 0.25); b.add(swish(0.5), C['steps'] + 0.1, 0.25)
b.add(ding(1046, 1.4), C['sorry'], 0.22); b.add(chirp(), C['sorry'] + 0.4, 0.12)
for i, f in enumerate((523, 659, 784, 1047, 1319)):
    b.add(ding(f, 1.6), W(25, 'READ') - 0.3 + i * 0.09, 0.22)
b.add(ding(880, 1.2), C['cake'], 0.3); b.add(flop(), W(26, 'towel'), 0.4)
b.add(heartbeat(C['shoes'] - C['lean'], 96), C['lean'], 0.55)
b.add(boom(2.0), W(28, 'SHOES'), 0.6); b.add(sting(2.2), W(28, 'SHOES'), 0.35)
b.add(ding(1568, 1.2), C['shoes'] + 0.4, 0.3); b.add(ding(2093, 1.2), W(29, 'sneakers'), 0.3)
b.add(boom(1.4), W(29, 'ALL'), 0.45); b.add(flop(), C['allnight'] + 0.4, 0.45)
for i in range(6):
    b.add(chirp(), C['allnight'] + 0.5 + i * 0.25, 0.07, (i % 3 - 1) * 0.6)

# music: bouncy sneaky at home, night waltz outside, sweet at the rescue
sneak = music_box(DUR, [(0, 57), (1, 60), (1.5, 62), (2, 63), (3, 64), (4, 57), (5, 60), (5.5, 59), (6, 58), (7, 57)], bpm=124)
dash = music_box(DUR, [(0, 60), (0.5, 67), (1, 64), (1.5, 67), (2, 62), (2.5, 69), (3, 65), (3.5, 69)], bpm=152)
sweet = music_box(DUR, [(0, 72), (0, 76), (1, 79), (2, 84), (3, 79), (4, 77), (4, 81), (5, 84), (6, 83), (7, 79)], bpm=104)
dk = pad(DUR, [110.0, 130.81, 164.81], 500)
wm = pad(DUR, [130.81, 164.81, 196.0], 900)
x = np.arange(len(dk)) / SR
a, s, n = C['window'], C['steps'], C['lean']
e_t = np.interp(x, [0, a - 0.2, a, n - 0.2, n, DUR], [1, 1, 0, 0, 0.8, 0.8])
e_c = np.interp(x, [0, a, a + 0.3, C['bath'] - 0.2, C['bath'], DUR], [0, 0, 1, 1, 0, 0])
e_s = np.interp(x, [0, s, s + 0.8, n - 0.3, n, DUR], [0, 0, 1, 1, 0, 0])
music = norm(sneak) * 0.55 * e_t + norm(dash) * 0.5 * e_c + norm(sweet) * 0.6 * e_s + dk * 0.25 * (e_t + e_c) + wm * 0.22 * e_s
mix(HERE, b, music, DUR, music_gain=0.14, sfx_gain=0.6)
