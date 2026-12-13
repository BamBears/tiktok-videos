"""Sound for story 5 (The Tiny Mayor). All synthesized (sfx.py)."""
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
r2 = np.random.default_rng(6)
for t in list(C.values())[1:]:
    b.add(whoosh(0.35), max(0, t - 0.18), 0.07)


def steps(t0, t1, gap, g, fn=step, pan=0.0):
    t = t0
    while t < t1:
        b.add(fn(), t, g, pan); t += gap


def bell(d=1.6, f=1047.0):
    t = tt(d)
    return norm(sum(g * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dk) for r, g, dk in ((1, 1, 3), (2.4, 0.4, 5), (3.9, 0.2, 7))))


# hook: falling shoe and slam
b.add(swish(1.2), 0.05, 0.6); b.add(sting(1.8), 0.0, 0.22)
slam = C['slam'] + 0.3
b.add(boom(2.0), slam, 0.8); b.add(thud(), slam, 0.8); b.add(squeak(0.25), C['slam'] + 0.02, 0.2)
steps(C['daily'], C['mail'], 0.55, 0.3, thud, -0.3)
steps(C['mail'], C['sat'], 0.5, 0.35, thud, 0.2)
b.add(squeak(0.4), C['nobody'] + 0.4, 0.08)
crush = W(2, 'sat')
b.add(boom(1.2), crush + 0.1, 0.45); b.add(flop(), crush + 0.1, 0.7); b.add(creak(0.5, 200), crush + 0.15, 0.3)
steps(C['move'], C['antpop'], 0.24, 0.16)
for i in range(3):
    b.add(tap(900 + 250 * i), C['antpop'] + 0.2 + i * 0.22, 0.28, (i - 1) * 0.5)
steps(C['town'], C['stare'], 0.12, 0.05, lambda: tap(1900))
for i in range(5):
    b.add(tap(1400 + i * 90), C['bow'] + 0.1 + i * 0.09, 0.12)
steps(C['pack'], C['crumb'], 0.18, 0.1, lambda: tap(1200))
b.add(tap(520), C['crumb'] + 0.75, 0.35); b.add(bell(1.0, 1320), C['crumb'] + 0.8, 0.12)
crown = W(7, 'MAYOR')
for i, f in enumerate((784, 988, 1175, 1568)):
    b.add(bell(1.2, f), crown + i * 0.1, 0.2)
for i in range(46):
    b.add(tap(int(r2.uniform(1000, 2600))), crown + r2.uniform(0, 1.3), 0.06, r2.uniform(-0.8, 0.8))
    b.add(tap(int(r2.uniform(1000, 2600))), C['loved'] + r2.uniform(0, 0.6), 0.04, r2.uniform(-0.8, 0.8))
b.add(tap(1100), C['cap'] + 0.1, 0.2); b.add(tap(600), C['desk'] + 0.3, 0.25)
for i in range(4):
    b.add(tap(700 + i * 120), C['law'] + 0.6 + i * 0.3, 0.25, (i - 1.5) * 0.4)
b.add(swish(0.8), C['play'] + 0.1, 0.3, -0.4); b.add(creak(0.6, 320), (C['play'] + C['sky']) / 2 + 0.1, 0.15, 0.4)

# storm
def noise(d, lo, hi):
    n = filt(rng.standard_normal(int(d * SR)), 'band', [lo, hi], 2)
    f = min(1.0, d / 4)
    e = np.minimum(1, np.minimum(np.arange(len(n)) / (SR * f), (len(n) - np.arange(len(n))) / (SR * f)))
    return norm(n * e)


b.add(boom(2.5), C['sky'] + 0.3, 0.7); b.add(creak(1.2, 60), C['sky'] + 0.2, 0.2)
rain0 = C['drop'] - 0.4
b.add(noise(C['safe'] - rain0, 900, 7000), rain0, 0.085)
b.add(swish(0.9), C['bomb'] - 0.1, 0.4)
hit = W(12, 'BOMB')
b.add(boom(2.0), hit, 0.8); b.add(flop(), hit, 0.8); b.add(noise(0.9, 400, 3000), hit, 0.3)
b.add(noise(C['babies'] - C['flood'], 150, 1400), C['flood'], 0.4)
for i in range(5):
    b.add(squeak(0.22), C['babies'] + 0.15 + i * 0.3, 0.08, (i % 3 - 1) * 0.5)
b.add(swish(0.6), W(15, 'stole'), 0.6); b.add(swish(1.0), W(15, 'stole') + 0.15, 0.3, 0.6)
for i in range(14):
    b.add(tap(300 + 20 * (i % 4)), C['wall'] + 0.1 + i * 0.075, 0.22)
br = W(16, 'ate')
b.add(noise(1.0, 200, 2500), br - 0.1, 0.55); b.add(boom(1.4), br, 0.55); b.add(thud(), br, 0.6)
b.add(heartbeat(C['saw'] - C['looked'], 110), C['looked'], 0.75)
b.add(bell(1.5, 1568), W(18, 'saw'), 0.2)
b.add(tap(200), W(18, 'clogged'), 0.4)
b.add(flop(), C['hop'] + 0.85, 0.6); b.add(swish(0.6), C['hop'] + 0.15, 0.3)
b.add(noise(C['pull'] - C['surf'] + 0.1, 500, 4000), C['surf'], 0.4); b.add(swish(1.0), C['surf'], 0.35)
b.add(creak(1.0, 240), C['pull'] + 0.2, 0.25); b.add(creak(0.8, 290), C['strain'], 0.3)
b.add(tap(800), W(21, 'grabbed'), 0.35); b.add(tap(1000), W(21, 'another', 0) + 0.3, 0.35)
steps(C['chain'], C['heave'], 0.09, 0.07, lambda: tap(1500))
b.add(creak(0.8, 170), C['heave'], 0.4); b.add(swish(0.8), W(22, 'PULLED') - 0.5, 0.3)
pop = C['pop']
b.add(boom(1.8), pop, 0.7); b.add(tap(350), pop, 0.8); b.add(noise(1.6, 250, 2500), pop, 0.55); b.add(swish(0.9), pop + 0.05, 0.5)
b.add(heartbeat(C['safe'] - C['almost'], 140), C['almost'], 0.6)

# sunshine and payoff
for i in range(8):
    b.add(chirp(), C['safe'] + 0.1 + i * 0.3, 0.1, (i % 3 - 1) * 0.6)
crowd = noise(C['medal'] - C['huge'], 300, 2600)
crowd *= 0.7 + 0.3 * np.sin(2 * np.pi * 5.3 * np.arange(len(crowd)) / SR)
b.add(crowd, C['huge'], 0.16)
for i in range(60):
    b.add(tap(int(r2.uniform(900, 2400))), r2.uniform(C['street'], C['medal']), 0.05, r2.uniform(-0.8, 0.8))
for i, f in enumerate((523, 659, 784, 1047)):
    b.add(bell(1.4, f), C['medal'] + i * 0.14, 0.22)
b.add(swish(0.6), C['big'], 0.35)
fall = C['big'] + 0.34
b.add(boom(1.6), fall, 0.7); b.add(bell(2.0, 392), fall, 0.5); b.add(flop(), fall, 0.5)
b.add(bell(0.8, 440), fall + 0.25, 0.2)
for i in range(3):
    b.add(squeak(0.25), C['cant'] + 0.2 + i * 0.3, 0.1)
steps(C['days'], DUR - 0.8, 0.33, 0.18, lambda: tap(420))
b.add(chirp(), C['days'] + 0.1, 0.12); b.add(bell(2.0, 1568), W(29, 'working'), 0.15)

# music: bouncy, tense in the storm, triumphant at the pop
happy = music_box(DUR, [(0, 72), (1, 76), (2, 79), (2.5, 81), (3, 79), (4, 74), (5, 77), (6, 76), (7, 72)], bpm=126)
tense = music_box(DUR, [(0, 57), (0.5, 60), (1, 57), (1.5, 63), (2, 57), (2.5, 60), (3, 56), (3.5, 59)], bpm=144)
grand = music_box(DUR, [(0, 72), (0, 76), (1, 79), (2, 84), (3, 79), (4, 77), (4, 81), (5, 84), (6, 83), (7, 79)], bpm=116)
pd = pad(DUR, [130.81, 164.81, 196.0], 800)
dk = pad(DUR, [110.0, 130.81, 164.81], 500)
x = np.arange(len(pd)) / SR
s, p, m = C['sky'], C['pop'], C['medal']
e_h = np.interp(x, [0, s - 0.3, s, m - 0.3, DUR], [0.8, 0.8, 0, 0, 0])
e_t = np.interp(x, [0, s, s + 0.8, p - 0.1, p, DUR], [0, 0, 1, 1, 0, 0])
e_g = np.interp(x, [0, p, p + 0.4, DUR], [0, 0, 1, 1])
music = norm(happy) * 0.55 * e_h + norm(tense) * 0.55 * e_t + norm(grand) * 0.6 * e_g + pd * 0.22 * (e_h + e_g) + dk * 0.3 * e_t
mix(HERE, b, music, DUR, music_gain=0.14, sfx_gain=0.6)
