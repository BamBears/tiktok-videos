"""Sound for c01 (The Locked Envelope). All synthesized (sfx.py)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from sfx import *
from c01 import SHOTS, TM, W_

DUR = TM['duration']
S = [s for s, _ in SHOTS]
T = {}
for s, fn in SHOTS:
    T.setdefault(fn.__name__, s)
b = Bus(DUR)


def ding(f=1318.0, d=0.9):
    t = tt(d)
    return norm(sum(g * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, g, k in ((1, 1, 5), (1.5, 0.6, 6), (3.01, 0.2, 9))))


def tick(f=2400):
    t = tt(0.06)
    return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 130) + filt(rng.standard_normal(len(t)), 'band', [2000, 7000], 2) * np.exp(-t * 200))


def rip(d=0.7):
    t = tt(d)
    g = (rng.random(len(t) // 240 + 1) > 0.3).repeat(240)[:len(t)]
    return norm(filt(rng.standard_normal(len(t)), 'band', [900, 7000], 2) * g * np.sin(np.pi * t / d) ** 0.5)


for s in S[1:]:
    b.add(whoosh(0.28), max(0, s - 0.14), 0.09)

# the ticking runs from frame 1 until three o'clock, faster near the end
x, k = 0.0, 0
while x < W_(19, 'Ask') - 0.3:
    b.add(tick(2400 if k % 2 == 0 else 1800), x, 0.3 if x < 2.2 else 0.16)
    x += 0.5 if x < W_(18, 'Ten') else 0.25
    k += 1
b.add(boom(1.4), 0.0, 0.45); b.add(sting(1.4), 0.0, 0.16)
b.add(ding(988), T['s_openat3'] + 0.1, 0.12)
b.add(boom(1.0), T['s_clock'], 0.3)
b.add(tap(500), T['s_door'] + 0.45, 0.6); b.add(thud(), T['s_door'] + 0.47, 0.55)
b.add(ding(1568), T['s_peek'] + 0.3, 0.14)
b.add(swish(0.5), T['s_pale'], 0.3); b.add(sting(1.3), T['s_pale'] + 0.1, 0.2)
b.add(boom(1.6), W_(6, 'YOU'), 0.55); b.add(sting(1.4), W_(6, 'YOU'), 0.25)
b.add(thud(), T['s_grab'] + 0.1, 0.5); b.add(rip(0.8), T['s_rip'] + 0.02, 0.6)
for i, f in zip((8, 9, 10, 13), (660, 740, 830, 932)):
    b.add(thud(), TM['lines'][i]['s'] - 0.1, 0.35); b.add(ding(f, 0.7), TM['lines'][i]['s'], 0.14)
b.add(creak(0.5, 200), TM['lines'][10]['e'] - 0.3, 0.2)
for i, f in enumerate((1047, 1319, 1568)):
    b.add(ding(f, 0.9), TM['lines'][11]['s'] + 0.2 + i * 0.1, 0.14)
b.add(squeak(0.4), TM['lines'][12]['s'] + 0.2, 0.07)
b.add(heartbeat(TM['lines'][16]['e'] - TM['lines'][14]['s'], 110), TM['lines'][14]['s'], 0.4)
b.add(boom(1.8), W_(14, 'behind'), 0.5); b.add(sting(1.8), W_(14, 'behind'), 0.25)
b.add(creak(0.7, 130), TM['lines'][15]['s'], 0.18)
b.add(thud(), W_(17, 'WAIT'), 0.45)
for i in range(6):
    b.add(tap(700 + i * 90), TM['lines'][18]['s'] + i * 0.2, 0.25)
b.add(rip(0.9), W_(18, 'rip'), 0.6)
r = W_(19, 'Ask')
b.add(boom(2.0), r, 0.6); b.add(sting(2.0), r, 0.22)
b.add(boom(1.6), W_(20, 'YOURS'), 0.55); b.add(sting(1.6), W_(20, 'YOURS'), 0.25)
for i in range(5):
    b.add(tap(420), TM['lines'][21]['s'] + 0.1 + i * 0.12, 0.14)
b.add(ding(1175), TM['lines'][22]['s'], 0.2)
b.add(thud(), W_(23, 'locked'), 0.45)
for i in range(7):
    b.add(tap(1200), W_(23, 'RUN') + i * 0.07, 0.2)
for i in range(6):
    b.add(tick(), TM['lines'][24]['s'] + i * 0.4, 0.35)
b.add(swish(0.6), TM['lines'][25]['s'], 0.25)
for i, f in enumerate((784, 988, 1175, 1568)):
    b.add(ding(f, 1.4), W_(26, 'Ask') + i * 0.09, 0.2)
b.add(boom(1.3), W_(27, 'racing'), 0.35)
y = TM['lines'][28]['e']
for i, f in enumerate((523, 659, 784, 1047, 1319)):
    b.add(ding(f, 1.6), y - 0.7 + i * 0.08, 0.2)
x = TM['lines'][29]['s']
while x < DUR - 0.2:
    b.add(tick(1800), x, 0.2); x += 0.5
b.add(ding(1568, 1.6), TM['lines'][30]['e'], 0.25)

# music: tense minor pulse, then warm and sweet after the reveal
tense = music_box(DUR, [(0, 57), (1, 60), (2, 56), (3, 60), (4, 57), (5, 63), (6, 62), (7, 56)], bpm=132)
sweet = music_box(DUR, [(0, 72), (0, 76), (1, 79), (2, 84), (3, 79), (4, 77), (4, 81), (5, 84), (6, 83), (7, 79)], bpm=108)
dk = pad(DUR, [110.0, 130.81, 164.81], 500)
wm = pad(DUR, [130.81, 164.81, 196.0], 900)
x = np.arange(len(dk)) / SR
et = np.interp(x, [0, r - 0.2, r, DUR], [1, 1, 0, 0])
es = np.interp(x, [0, r, r + 0.5, DUR], [0, 0, 1, 1])
music = norm(tense) * 0.55 * et + norm(sweet) * 0.55 * es + dk * 0.3 * et + wm * 0.22 * es
mix(HERE, b, music, DUR, music_gain=0.14, sfx_gain=0.6)
