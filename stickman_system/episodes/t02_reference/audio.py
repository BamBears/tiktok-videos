import json, os, sys
sys.path.insert(0, '/home/claude/stories/kit')
from sfx import *
HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json'))); DUR = TM['duration'] + 1.6
def wt(word, n=0):
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.,?!').lower() == word.lower():
                if k == n: return w['s']
                k += 1
b = Bus(DUR)
for t in (2.76, 4.05, 5.0, 6.43, 7.79, 8.99, 10.42, 13.4):
    b.add(whoosh(0.4), t - 0.2, 0.12)
b.add(sting(1.5), wt('bc'), 0.3); b.add(boom(1.2), wt('war'), 0.4); b.add(boom(1.2), wt('alps'), 0.4)
b.add(sting(1.5), wt('nightmare'), 0.3)
for i in range(8):
    b.add(thud(), 6.45 + i * 0.17, 0.2, -0.3 + 0.08 * i)
b.add(boom(1.2), wt('freezing'), 0.35); b.add(swish(0.5), 8.2, 0.3)
b.add(sting(2.0), wt('half'), 0.4)
b.add(boom(2.0), 11.08, 0.6); b.add(sting(2.0), wt('crushed'), 0.4); b.add(thud(), 11.3, 0.4)
mb = music_box(DUR, [(0, 62), (1, 65), (2, 69), (3, 65), (4, 62), (5, 65), (6, 70), (7, 67)], bpm=128)
pd = pad(DUR, [82.4, 98.0, 123.5], 700)
mix(HERE, b, norm(mb) * 0.5 + pd * 0.5, DUR, music_gain=0.15, sfx_gain=0.6)
