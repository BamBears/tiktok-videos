"""Sound for story 2 (The Extra Step)."""
import json, os, sys
sys.path.insert(0, '/home/claude/stories/kit')
from sfx import *

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
DUR = TM['duration']


def wt(word, n=0):
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.,?!:').lower() == word.lower():
                if k == n:
                    return w['s']
                k += 1
    raise KeyError(word)


def LS(i):
    return TM['lines'][i]['s']


# cut times (same as s02.py)
C = dict(B1=LS(1) - 0.25, B2=wt('three') + 0.35, C=LS(2) - 0.25, D=LS(3) - 0.2, E1=LS(4) - 0.2, E2=wt('thirteen', 2) - 0.2,
         F=LS(5) - 0.2, G1=LS(6) - 0.15, G2=wt('something') - 0.15, H=LS(7) - 0.2, I=LS(8) - 0.2, J1=LS(9) - 0.2,
         J2=wt('thirteen', 3) - 0.2, K=LS(10) - 0.15, L1=LS(11) - 0.2, L2=wt('someone') - 0.15, M=LS(12) - 0.2, N=LS(13) - 0.2,
         O=LS(14) - 0.25, P=LS(15) - 0.25, Q=LS(16) - 0.2, R1=LS(17) - 0.2, R2=wt('going') - 0.15, S=LS(18) - 0.25)


def wood_step(g=1.0):
    return norm(step() + 0.35 * creak(0.18, 260)[:len(step())])


b = Bus(DUR)
for k, t in C.items():
    if k not in ('H', 'M'):
        b.add(whoosh(0.5), t - 0.25, 0.1)
# B: climbing, counting
for t in (wt('one'), wt('two'), wt('three'), wt('three') + 0.35):
    b.add(wood_step(), t, 0.4, 0.2)
tt0, tt1 = C['B2'] + 0.05, wt('thirteen', 1)
for k in range(6):
    b.add(wood_step(), tt0 + k * (tt1 - tt0) / 5, 0.35, 0.2)
b.add(creak(0.9, 170), wt('safe') - 0.35, 0.3, -0.3)
b.add(thud(), wt('room') + 0.35, 0.3, -0.3)
# C: fourteen?
b.add(sting(2.0), wt('fourteen') + 0.05, 0.3)
# E1: quick steps down
t0, t1 = C['E1'] + 0.1, C['E2'] - 0.25
for k in range(15):
    b.add(wood_step(), t0 + k * (t1 - t0) / 14, 0.28, 0.2)
# F: Tuesday climbing
for t in (C['F'] + 0.1, C['F'] + 0.55, C['F'] + 1.0, wt('fifteen') - 0.1):
    b.add(wood_step(), t, 0.3, 0.2)
# G2/H: the whisper back, Sixteen
b.add(swish(1.2), wt('something') + 0.1, 0.25, -0.4)
b.add(sting(3.0), wt('sixteen') - 0.05, 0.55)
b.add(boom(2.0), wt('sixteen') - 0.05, 0.35)
# I: running up, door slam
tI = C['I'] + 0.15
for k in range(8):
    b.add(wood_step(), tI + k * 0.2, 0.4, 0.2)
b.add(creak(0.5, 200), tI + 1.3, 0.25, -0.2)
b.add(thud(), tI + 2.2, 0.7, -0.2)
# J1: dad and kid climbing
tj0, tj1 = C['J1'] + 0.1, C['J2'] - 0.05
for k in range(7):
    b.add(wood_step(), tj0 + k * (tj1 - tj0) / 6, 0.3, -0.2)
    b.add(wood_step(), tj0 + (k + 0.5) * (tj1 - tj0) / 7, 0.35, 0.2)
# L2 / M: slow heavy steps, creaks
for t in (wt('counting'), wt('stairs', 2), wt('slowly'), wt('step', 1), wt('time')):
    b.add(thud(), t, 0.35, 0.3); b.add(creak(0.6, 120), t + 0.05, 0.18, 0.3)
for wd, n in (('fourteen', 1), ('fifteen', 2), ('sixteen', 1)):
    b.add(thud(), wt(wd, n), 0.6); b.add(creak(0.7, 110), wt(wd, n) + 0.05, 0.22)
# N: stopped outside the door
b.add(thud(), wt('stopped'), 0.5, -0.2)
b.add(heartbeat(6.0, 84), C['N'] + 0.6, 0.5)
# P: morning birds
for i, t in enumerate((C['P'] + 0.3, C['P'] + 1.1, C['P'] + 2.0)):
    b.add(chirp(), t, 0.12, 0.6 if i % 2 else -0.6)
# R: the reveal
b.add(sting(3.0), wt('room', 1) - 0.05, 0.4)
b.add(swish(1.0), wt('going') - 0.1, 0.2)
# S: one.
b.add(swish(0.9), wt('one', 2) - 0.2, 0.25)
b.add(sting(3.5), wt('one', 2) + 0.35, 0.65)
b.add(boom(2.5), wt('one', 2) + 0.35, 0.45)

# music: a slow minor music box over a low pad; it drops out for the creepy beats
mb = music_box(DUR, [(0, 64), (1, 67), (2, 71), (3, 69), (4, 67), (5, 66), (6, 64), (7, 59)], bpm=90, gain=1.0)
pd = pad(DUR, [82.41, 98.0, 123.47], 650)
t_s16 = wt('sixteen'); t_n = C['N']; t_p = C['P']; t_end = wt('one', 2)
env = np.interp(np.arange(len(pd)) / SR,
                [0, C['G2'], t_s16, t_s16 + 1.5, C['J1'], C['L1'], t_n, t_p, t_p + 0.5, C['R1'], t_end, t_end + 0.4],
                [0.8, 0.8, 0.2, 0.6, 0.9, 0.8, 0.5, 0.5, 1.0, 0.8, 0.8, 0.0])
music = norm(mb) * 0.55 * env + pd * 0.45 * env
mix(HERE, b, music, DUR, music_gain=0.14, sfx_gain=0.6)
