"""Sound for story 8 (The Map in My Cereal Box). All synthesized (sfx.py)."""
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


b = Bus(DUR)
r2 = np.random.default_rng(8)
for t in list(C.values())[1:]:
    b.add(whoosh(0.35), max(0, t - 0.18), 0.07)


def steps(t0, t1, gap, g, fn=step, pan=0.0):
    t = t0
    while t < t1:
        b.add(fn(), t, g, pan); t += gap


def bell(d=1.6, f=1047.0):
    t = tt(d)
    return norm(sum(g * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dk) for r, g, dk in ((1, 1, 3), (2.4, 0.4, 5), (3.9, 0.2, 7))))


def noise(d, lo, hi, fade=0.25):
    n = filt(rng.standard_normal(int(d * SR)), 'band', [lo, hi], 2)
    f = min(fade, d / 4)
    x = np.arange(len(n))
    e = np.minimum(1, np.minimum(x / (SR * f), (len(n) - x) / (SR * f)))
    return norm(n * e)


def pops(t, n, g, spread=0.8):
    for i in range(n):
        b.add(tap(int(r2.uniform(900, 2600))), t + r2.uniform(0, spread), g, r2.uniform(-0.8, 0.8))


# hook: the map bursts out
b.add(swish(0.7), 0.0, 0.6); b.add(boom(1.2), 0.0, 0.35); b.add(bell(1.6, 1568), 0.12, 0.3); b.add(bell(1.6, 2093), 0.32, 0.2)
pops(0.0, 30, 0.14, 1.4)
# X moves
x = W(1, 'started')
for i in range(8):
    b.add(tap(700 + i * 90), x + i * 0.11, 0.22, -0.4 + i * 0.1)
b.add(squeak(0.4), W(1, 'MOVE'), 0.14)
b.add(bell(1.4, 988), C['letters'], 0.18); b.add(sting(1.6), C['face'], 0.12)
b.add(tap(600), W(3, 'backpack'), 0.4); b.add(swish(0.4), W(3, 'backpack') - 0.1, 0.3)
b.add(creak(0.35, 300), C['ran'] - 0.05, 0.2)
steps(C['ran'], C['beach'], 0.16, 0.26)
for t in (C['ran'] + 0.4, C['town'] + 0.9, C['chase'] + 0.5):
    b.add(squeak(0.12), t, 0.16, -0.5); b.add(squeak(0.12), t + 0.17, 0.13, -0.5)
# sea
b.add(noise(C['jungle'] - C['beach'], 200, 1800, 0.8), C['beach'], 0.07)
steps(C['beach'], C['point'], 0.18, 0.2)
for i in range(6):
    b.add(chirp(), C['beach'] + 0.3 + i * 0.55, 0.07, r2.uniform(-0.8, 0.8))
b.add(tap(1200), W(5, 'ocean'), 0.2)
b.add(bell(1.2, 1319), W(6, 'loop'), 0.25)
b.add(heartbeat(C['eat'] - C['first'], 100), C['first'], 0.45)
b.add(creak(0.5, 260), C['eat'], 0.15)
t = C['row'] + 0.1
while t < C['shark'] - 0.3:
    b.add(noise(0.4, 400, 2500, 0.1), t, 0.18); t += 0.7
b.add(heartbeat(C['shark'] - C['follow'], 150), C['follow'], 0.8)
# shark
b.add(boom(1.8), C['shark'], 0.7); b.add(noise(0.9, 300, 4000, 0.05), C['shark'], 0.55); b.add(sting(1.6), C['shark'], 0.2)
b.add(boom(2.0), W(10, 'REALLY'), 0.55); b.add(creak(0.9, 90), W(10, 'REALLY') + 0.1, 0.35)
b.add(swish(0.7), W(11, 'threw'), 0.45)
chomp = C['loved'] - 0.12
b.add(flop(), chomp, 0.8); b.add(thud(), chomp, 0.5)
for i, f in enumerate((784, 988, 1175, 1568)):
    b.add(bell(1.0, f), C['loved'] + 0.25 + i * 0.13, 0.2, -0.3 + i * 0.2)
for i in range(4):
    b.add(tap(260), C['loved'] + 0.2 + i * 0.4, 0.3)
b.add(tap(1400), W(12, 'name'), 0.35); b.add(bell(1.4, 1760), W(12, 'Dave'), 0.25)
# jungle
for i in range(16):
    b.add(chirp(), C['jungle'] + 0.2 + r2.uniform(0, C['lastx'] - C['jungle'] - 1), 0.06, r2.uniform(-0.9, 0.9))
steps(C['jungle'], C['bridge'], 0.28, 0.2)
for i in range(7):
    b.add(tap(1500 + i * 110), W(13, 'trail') + i * 0.1, 0.1)
b.add(noise(C['lastx'] - C['bridge'], 150, 900, 0.6), C['bridge'], 0.1)
steps(C['bridge'], C['snap'], 0.34, 0.22, lambda: tap(230))
b.add(creak(1.0, 150), C['halfway'], 0.3); b.add(creak(0.9, 210), C['halfway'] + 0.9, 0.3)
sn = W(15, 'SNAP')
b.add(tap(320), sn, 0.9); b.add(boom(1.5), sn, 0.7); b.add(noise(0.35, 900, 7000, 0.02), sn, 0.55)
for i in range(14):
    b.add(tap(int(r2.uniform(180, 520))), sn + 0.1 + i * 0.09, 0.3, r2.uniform(-0.6, 0.6))
b.add(swish(0.6), C['jump'], 0.5); b.add(thud(), W(16, 'vine'), 0.45)
b.add(swish(1.2), C['scream'], 0.45, 0.3); b.add(squeak(1.0), W(17, 'tea'), 0.3)
b.add(bell(1.4, 1175), W(18, 'moved'), 0.22)
for i in range(6):
    b.add(tap(800 + i * 100), W(18, 'moved') + 0.1 + i * 0.09, 0.18)
# volcano
b.add(noise(C['glow'] - C['volcano'], 40, 160, 0.8), C['volcano'], 0.16)
b.add(boom(3.0), W(19, 'VOLCANO'), 0.8); b.add(sting(2.0), W(19, 'VOLCANO'), 0.16)
steps(C['sunset'], C['climb'], 0.16, 0.24)
steps(C['climb'], C['noodle'], 0.24, 0.24, lambda: tap(420))
steps(C['noodle'], C['gaveup'], 0.5, 0.26, lambda: tap(300))
b.add(squeak(0.5), W(21, 'noodles'), 0.16)
b.add(flop(), C['gaveup'] + 0.1, 0.45)
b.add(bell(1.4, 660), W(22, 'home'), 0.14)
b.add(bell(2.0, 1568), W(23, 'glowing'), 0.3); b.add(bell(2.0, 2093), W(23, 'glowing') + 0.15, 0.18)
# gag
for wd, t in (('gold', W(24, 'gold')), ('dia', W(24, 'diamonds'))):
    b.add(bell(0.7, 1760), t - 0.45, 0.2); b.add(thud(), t, 0.6); b.add(tap(160), t, 0.8)
    b.add(squeak(0.18), t + 0.03, 0.12)
b.add(tap(700), C['table'] + 0.2, 0.15); b.add(bell(1.4, 988), W(25, 'bowls'), 0.2)
# grandpa
g = W(26, 'GRANDPA')
for i, f in enumerate((523, 659, 784, 1047, 1319)):
    b.add(bell(1.8, f), g + i * 0.09, 0.24, -0.4 + i * 0.2)
b.add(boom(1.6), g, 0.45)
b.add(squeak(0.25), W(27, 'PAJAMAS') - 0.05, 0.14); b.add(flop(), W(27, 'PAJAMAS') + 0.1, 0.35)
steps(C['long'], C['long'] + 2.2, 0.55, 0.08, lambda: noise(0.3, 500, 2000, 0.08))
b.add(tap(1100), W(28, 'milk'), 0.3)
# flashback
b.add(swish(0.9), C['boxes'] - 0.3, 0.4); b.add(bell(2.0, 784), C['boxes'], 0.18)
for i in range(8):
    b.add(tap(500 + i * 90), C['stack'] + 0.12 + i * 0.125, 0.25, -0.5 + i * 0.14)
steps(C['alone'], C['sat'], 0.75, 0.07, lambda: tap(1900))
# together
b.add(swish(0.8), C['sat'] - 0.25, 0.4)
for i in range(7):
    b.add(tap(int(r2.uniform(1500, 2300))), C['sat'] + 0.2 + i * 0.3, 0.14, r2.uniform(-0.5, 0.5))
xm = W(31, 'moves')
for i in range(8):
    b.add(tap(700 + i * 90), xm + i * 0.11, 0.22, 0.4 - i * 0.1)
steps(C['run'], C['end'], 0.16, 0.26)
for i, f in enumerate((523, 659, 784, 1047)):
    b.add(bell(2.0, f), C['end'] + 0.1 + i * 0.16, 0.22)
for i in range(4):
    b.add(chirp(), C['end'] + 0.2 + i * 0.3, 0.08, r2.uniform(-0.7, 0.7))

# music: adventurous, tense at shark/bridge, warm from the reveal
adv = music_box(DUR, [(0, 72), (0.5, 74), (1, 76), (2, 79), (3, 76), (3.5, 79), (4, 81), (5, 79), (6, 76), (7, 74)], bpm=132)
tense = music_box(DUR, [(0, 57), (0.5, 60), (1, 57), (1.5, 63), (2, 57), (2.5, 60), (3, 56), (3.5, 59)], bpm=150)
warm = music_box(DUR, [(0, 72), (0, 64), (1, 76), (2, 79), (3, 84), (4, 81), (4, 65), (5, 79), (6, 76), (7, 74)], bpm=92)
pd = pad(DUR, [130.81, 164.81, 196.0], 800)
dk = pad(DUR, [110.0, 130.81, 164.81], 500)
xx = np.arange(len(pd)) / SR
pts = sorted([(0, 'a'), (C['follow'], 't'), (C['loved'], 'a'), (C['halfway'], 't'), (C['lastx'], 'a'),
              (C['glow'] - 0.6, 'w'), (C['run'], 'a'), (C['end'], 'w')])
env = {}
for k in 'atw':
    kx, ky = [], []
    prev = None
    for t, m in pts:
        v = 1.0 if m == k else 0.0
        if prev is None:
            kx.append(t); ky.append(v)
        else:
            kx += [t - 0.25, t + 0.25]; ky += [prev, v]
        prev = v
    env[k] = np.interp(xx, kx, ky)
music = norm(adv) * 0.55 * env['a'] + norm(tense) * 0.55 * env['t'] + norm(warm) * 0.55 * env['w'] + pd * 0.22 * (env['a'] + env['w']) + dk * 0.3 * env['t']
mix(HERE, b, music, DUR, music_gain=0.14, sfx_gain=0.6)
