"""Sound for story 6 (Don't Turn Around). All synthesized (sfx.py)."""
import json, os, sys
sys.path.insert(0, '/home/claude/stories/kit')
from sfx import *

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


L = lambda i: TM['lines'][i]['s']
b = Bus(DUR)
r2 = np.random.default_rng(6)
for t in list(C.values())[1:]:
    b.add(whoosh(0.3), max(0, t - 0.15), 0.06)


def buzz():
    t = tt(0.32)
    x = np.sign(np.sin(2 * np.pi * 155 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 28 * t)))
    return norm(filt(x, 'low', 900) * np.minimum(1, np.minimum(t, 0.32 - t) / 0.02))


def ding(f=1318.0, d=0.9):
    t = tt(d)
    return norm(sum(g * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, g, k in ((1, 1, 5), (1.5, 0.6, 6), (3.01, 0.2, 9))))


def steps(t0, t1, gap, g, fn=step, pan=0.0):
    t = t0
    while t < t1:
        b.add(fn(), t, g, pan); t += gap


# hook
b.add(buzz(), 0.0, 0.55); b.add(ding(), 0.05, 0.3); b.add(sting(1.8), 0.0, 0.25); b.add(boom(1.5), 0.0, 0.35)
b.add(sting(1.2), W(0, "DON'T"), 0.14)
# stalker
b.add(heartbeat(L(10) - L(2), 92), L(2), 0.45)
b.add(boom(2.0), W(2, 'man'), 0.6); b.add(sting(2.2), W(2, 'RIGHT'), 0.4)
for i in range(4):
    b.add(swish(0.5), L(4) + i * 0.45, 0.14, -0.2)
b.add(creak(0.7, 140), L(3) + 0.3, 0.14)
b.add(tap(600), W(4, 'holding'), 0.35); b.add(sting(1.4), L(5), 0.18); b.add(swish(0.4), L(5), 0.3)
for i in (6, 9):
    b.add(buzz(), L(i) - 0.05, 0.6); b.add(ding(), L(i), 0.3)
for t in (L(7) + 0.35, L(7) + 0.75, W(7, 'another'), W(7, 'another') + 0.4):
    b.add(thud(), t, 0.55)
b.add(tap(1800), W(8, 'coffee'), 0.2); b.add(squeak(0.3), W(8, 'EARTH'), 0.07)
b.add(swish(0.8), C['where'] + 0.1, 0.25)
b.add(flop(), W(10, "It's") - 0.05, 0.45); b.add(ding(1760), W(10, 'Mia'), 0.3)
for w, f in (('Three', 660), ('Two', 660), ('GO', 990)):
    b.add(ding(f, 0.5), W(11, w), 0.45)
b.add(thud(), C['flip'] + 0.35, 0.8); b.add(tap(300), C['flip'] + 0.5, 0.5); b.add(flop(), C['flip'] + 0.7, 0.5)
steps(C['flip'] + 0.2, C['stop'], 0.17, 0.35)
b.add(creak(0.3, 400), C['door'] + 0.5, 0.2); b.add(tap(2200), C['door'] + 0.7, 0.2)
b.add(boom(1.0), W(13, 'STOP'), 0.45)
# chase
steps(C['street'], C['bench'], 0.15, 0.3, step, -0.3); steps(C['street'] + 0.07, C['bench'], 0.19, 0.25, thud, 0.3)
b.add(swish(0.8), W(14, 'over') + 0.1, 0.5); b.add(thud(), C['manbench'] - 0.1, 0.4)
b.add(swish(0.9), C['manbench'] + 0.3, 0.5); b.add(boom(1.0), C['coat'] - 0.15, 0.5)
steps(C['coat'], C['yank'], 0.2, 0.45, thud)
b.add(swish(0.6), C['yank'], 0.45); steps(C['yank'], C['yank'] + 0.7, 0.13, 0.3); b.add(flop(), C['yank'] + 0.75, 0.45)
# hiding
b.add(heartbeat(C['boots'] - C['inch'], 118), C['inch'], 0.7)
b.add(squeak(0.2), W(18, 'BREATHE'), 0.04)
for i in range(3):
    b.add(ding(1568 + 200 * i, 0.7), C['already'] + 0.25 + i * 0.2, 0.16)
for t in (C['boots'] + 0.1, C['boots'] + 0.5, C['boots'] + 0.9):
    b.add(thud(), t, 0.65)
b.add(boom(2.0), C['loom'], 0.55); b.add(sting(2.0), C['loom'], 0.3); b.add(heartbeat(C['lifts'] - C['loom'], 140), C['loom'], 0.75)
b.add(swish(0.8), C['lifts'] + 0.3, 0.35)
for i in range(4):
    b.add(swish(0.25), C['gasp'] + i * 0.3, 0.2)
# relief and payoff
b.add(ding(784, 1.4), L(25), 0.3); b.add(flop(), L(25) + 0.05, 0.3); b.add(chirp(), C['nice'] + 0.5, 0.15)
for i in range(16):
    b.add(swish(0.18), C['wind'] + 0.05 + i * 0.09, 0.22, float(r2.uniform(-0.8, 0.8)))
b.add(swish(1.4), C['wind'], 0.4); b.add(sting(1.4), W(26, 'HER'), 0.22)
for n in (0, 1, 2):
    b.add(thud(), W(27, 'Mia', n), 0.4)
b.add(flop(), W(28, 'another'), 0.25); steps(C['move'] + 0.5, C['bag'], 0.3, 0.2)
b.add(tap(500), W(29, 'bag'), 0.35); b.add(ding(988, 1.6), W(30, 'YOUR'), 0.4); b.add(boom(1.6), W(30, 'YOUR'), 0.45)
for i, f in enumerate((1047, 1319, 1568, 2093)):
    b.add(ding(f, 1.2), W(31, 'forty') + i * 0.12, 0.2)
for i, f in enumerate((523, 659, 784, 1047)):
    b.add(ding(f, 1.8), W(32, 'WINS') + i * 0.09, 0.3)
for i in range(6):
    b.add(chirp(), C['wins'] + 0.2 + i * 0.3, 0.08, (i % 3 - 1) * 0.6)

# music: tense in the cafe, fast in the chase, sweet at the end
tense = music_box(DUR, [(0, 69), (1, 72), (2, 69), (2.5, 75), (3, 69), (4, 68), (5, 72), (6, 68), (7, 74)], bpm=112)
chase = music_box(DUR, [(0, 57), (0.5, 64), (1, 60), (1.5, 64), (2, 57), (2.5, 65), (3, 62), (3.5, 65)], bpm=168)
sweet = music_box(DUR, [(0, 72), (0, 76), (1, 79), (2, 84), (3, 79), (4, 77), (4, 81), (5, 84), (6, 83), (7, 79)], bpm=100)
dk = pad(DUR, [110.0, 130.81, 164.81], 500)
wm = pad(DUR, [130.81, 164.81, 196.0], 900)
x = np.arange(len(dk)) / SR
a, s, n = C['flip'], C['loom'], C['nice']
e_t = np.interp(x, [0, a - 0.3, a, DUR], [1, 1, 0, 0]) + np.interp(x, [0, C['inch'] - 0.3, C['inch'], n - 0.2, n, DUR], [0, 0, 0.8, 0.8, 0, 0])
e_c = np.interp(x, [0, a, a + 0.4, C['inch'] - 0.3, C['inch'], DUR], [0, 0, 1, 1, 0, 0])
e_s = np.interp(x, [0, n, n + 1.0, DUR], [0, 0, 1, 1])
music = norm(tense) * 0.5 * e_t + norm(chase) * 0.55 * e_c + norm(sweet) * 0.6 * e_s + dk * 0.3 * (e_t + e_c) + wm * 0.22 * e_s
mix(HERE, b, music, DUR, music_gain=0.14, sfx_gain=0.6)
