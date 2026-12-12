"""Sound for story 4 (Everything in This Town Is Tall). All synthesized (sfx.py)."""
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
for t in list(C.values())[1:]:
    b.add(whoosh(0.4), t - 0.2, 0.07)
for t, g in ((0.05, 0.5), (0.45, 0.8), (0.9, 0.6), (1.3, 0.9)):      # giant footsteps
    b.add(boom(0.9), t, g * 0.55); b.add(thud(), t, g * 0.6)
for i in range(4):                                                   # tiny steps under the door
    b.add(step(), C['crack'] + 0.3 + i * 0.3, 0.22)
for i in range(6):                                                   # dog trots in
    b.add(thud(), C['dogs'] + 0.1 + i * 0.28, 0.25, 0.3)
b.add(flop(), W(3, 'licked'), 0.7); b.add(swish(0.7), W(3, 'licked'), 0.6)
b.add(squeak(0.5), W(3, 'licked') + 0.3, 0.15)
for i in range(9):                                                   # dripping
    b.add(tap(1500 + 180 * (i % 3)), C['wet'] + 0.15 + i * 0.14, 0.08, (i % 3 - 1) * 0.4)
for i in range(10):                                                  # climbing
    b.add(tap(500 + i * 70), C['school'] + 0.25 + i * 0.3, 0.18)
b.add(swish(0.8), C['gym'] + 0.1, 0.35); b.add(swish(0.7), C['ball'] + 0.1, 0.35)
b.add(tap(700), W(5, 'ball') + 0.05, 0.35); b.add(thud(), W(5, 'ball') + 0.25, 0.45)
b.add(squeak(0.3), C['ball'] + 0.05, 0.14)
b.add(thud(), C['mom'] + 0.05, 0.35); b.add(boom(0.9), C['dad'] + 0.05, 0.35)
b.add(tap(1100), W(7, 'juice'), 0.2)
b.add(creak(0.9, 140), C['bellfar'] + 0.1, 0.35); b.add(boom(1.5), C['bellfar'], 0.25)
b.add(creak(0.7, 190), C['bellnear'] + 0.05, 0.3)
b.add(sting(2.5), W(9, 'FOREVER'), 0.35); b.add(boom(1.8), W(9, 'FOREVER'), 0.3)
b.add(thud(), W(10, 'Too'), 0.4); b.add(thud(), W(10, 'WAY'), 0.55)
b.add(creak(0.5, 220), C['jam'] + 0.1, 0.3)
b.add(sting(2.0), W(13, 'ME'), 0.45); b.add(boom(1.4), W(13, 'ME'), 0.35)
for i in range(5):
    b.add(step(), C['keyhole'] + 0.1 + i * 0.13, 0.3)
b.add(swish(0.5), C['gears'] + 0.15, 0.4, -0.3); b.add(tap(600), (C['gears'] + C['pound']) / 2, 0.3)
b.add(swish(0.6), (C['gears'] + C['pound']) / 2 + 0.15, 0.4, 0.3)
b.add(heartbeat(C['budge'] - C['pound'] + 0.3, 130), C['pound'], 0.7)
for i in range(5):                                                   # gear clanks closing in
    b.add(tap(260), C['squish'] + 0.15 + i * 0.36, 0.3 + i * 0.07, -0.4)
b.add(creak(1.6, 110), C['squish'], 0.35, -0.4); b.add(heartbeat(1.8, 140), C['squish'], 0.6)
b.add(swish(0.35), W(16, 'kick') - 0.2, 0.4); b.add(thud(), W(16, 'kick'), 0.9); b.add(tap(1000), W(16, 'kick') + 0.02, 0.45)


def bell(d=3.2, f=196.0):
    t = tt(d)
    x = sum(g * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dk) for r, g, dk in
            ((1, 1.0, 1.1), (2.0, 0.6, 1.5), (2.4, 0.45, 2.0), (3.0, 0.3, 2.4), (4.5, 0.2, 3.5), (0.5, 0.4, 0.8)))
    return norm(x * np.minimum(1, t / 0.004))


b.add(bell(), C['bong'] + 0.02, 0.85); b.add(boom(2.0), C['bong'], 0.4)
b.add(bell(2.0), C['bong'] + 1.0, 0.3)
rng2 = np.random.default_rng(4)
for i in range(50):                                                  # confetti / cheering sparkle
    b.add(tap(int(rng2.uniform(900, 2400))), C['cheer'] + rng2.uniform(0, 2.6), 0.07, rng2.uniform(-0.8, 0.8))
b.add(swish(0.9), W(18, 'lifted'), 0.25)
for i, f in enumerate((1047, 1319, 1568, 2093)):                     # tiny door / cake sparkle
    b.add(tap(f), C['mydoor'] + 0.1 + i * 0.11, 0.14)
    b.add(tap(f), C['cake'] + 0.1 + i * 0.11, 0.12)
b.add(tap(1568), W(20, 'name'), 0.2)
for i in range(8):                                                   # tiny wake-up bell
    b.add(tap(2000), C['morning'] + 0.15 + i * 0.16, 0.16, 0.3)
b.add(thud(), W(22, 'wakes') + 0.35, 0.35); b.add(boom(1.0), W(22, 'wakes') + 0.35, 0.25)
for i in range(4):
    b.add(thud(), C['dogback'] + 0.1 + i * 0.22, 0.3)
b.add(flop(), C['lick2'] + 0.25, 0.75); b.add(swish(0.7), C['lick2'] + 0.25, 0.6)
b.add(squeak(0.5), W(23, 'Day') + 0.1, 0.18)

# music: bouncy music box; drops into a tense pulse for the gear room; triumphant after the bell
happy = music_box(DUR, [(0, 72), (1, 76), (2, 79), (2.5, 81), (3, 79), (4, 74), (5, 77), (6, 76), (7, 72)], bpm=126, gain=1.0)
tense = music_box(DUR, [(0, 57), (0.5, 60), (1, 57), (1.5, 63), (2, 57), (2.5, 60), (3, 56), (3.5, 59)], bpm=140, gain=1.0)
grand = music_box(DUR, [(0, 72), (0, 76), (1, 79), (2, 84), (3, 79), (4, 77), (4, 81), (5, 84), (6, 83), (7, 79)], bpm=112, gain=1.0)
pd = pad(DUR, [130.81, 164.81, 196.0], 800)
tt_ = np.arange(len(pd)) / SR
g0, g1 = C['keyhole'], C['bong']
e_h = np.interp(tt_, [0, C['bellfar'] - 0.3, C['bellfar'], C['wake'], C['mayor'], g0 - 0.2, g0, C['room'] - 0.5, C['room'], DUR],
                [0.8, 0.8, 0.15, 0.6, 0.6, 0.6, 0.0, 0.0, 0.8, 0.8])
e_t = np.interp(tt_, [0, g0 - 0.2, g0, g1 - 0.15, g1, DUR], [0, 0, 1, 1, 0, 0])
e_g = np.interp(tt_, [0, g1 + 0.8, C['cheer'], C['room'] - 0.5, C['room'], DUR], [0, 0, 1, 1, 0, 0])
music = norm(happy) * 0.55 * e_h + norm(tense) * 0.5 * e_t + norm(grand) * 0.6 * e_g + pd * 0.25 * np.maximum(e_h, e_g)
mix(HERE, b, music, DUR, music_gain=0.14, sfx_gain=0.6)
