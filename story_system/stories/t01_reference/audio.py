"""Sound for test t01 (lighthouse text). All synthesized."""
import json, os, sys
sys.path.insert(0, '/home/claude/stories/kit')
from sfx import *
HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json'))); DUR = TM['duration']
def wt(word, n=0):
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.,?!:').lower() == word.lower():
                if k == n: return w['s']
                k += 1
b = Bus(DUR)
for t in (3.2, 5.4, 7.49, 10.7, 13.1):
    b.add(whoosh(0.45), t - 0.22, 0.1)
b.add(chirp(), 0.15, 0.25); b.add(chirp(), 0.55, 0.2)                       # text ping
for i in range(9):                                                          # sprint footsteps
    b.add(step(), 3.3 + i * 0.22, 0.22, -0.3 + 0.07 * i)
b.add(heartbeat(2.0, 130), 4.6, 0.4)
b.add(creak(1.0, 150), wt('creaks'), 0.3, 0.2)                              # door
b.add(sting(2.0), wt('wide') - 0.1, 0.35); b.add(boom(1.4), wt('wide') - 0.1, 0.25)
b.add(chirp(), wt('buzzes'), 0.3); b.add(chirp(), wt('buzzes') + 0.2, 0.3)
b.add(sting(3.0), wt('who'), 0.6); b.add(boom(2.0), wt('who'), 0.45)
mb = music_box(DUR, [(0, 72), (1, 76), (2, 79), (3, 76), (4, 75), (5, 71), (6, 68), (7, 71)], bpm=112)
pd = pad(DUR, [110.0, 130.81, 164.81], 700)
music = norm(mb) * 0.55 + pd * 0.4
mix(HERE, b, music, DUR, music_gain=0.14, sfx_gain=0.6)
