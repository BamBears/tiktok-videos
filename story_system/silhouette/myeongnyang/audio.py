import os, sys
sys.path.insert(0, '/home/claude/stories/kit'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfx import *
import c02
from c02 import wt, SCENES, DUR
HERE = os.path.dirname(os.path.abspath(__file__))
song = np.zeros(int(DUR * SR))   # Sam, Dec 14: NO music at all, only narration and sound effects
b = Bus(DUR)
for s in SCENES[1:-1]:
    b.add(whoosh(0.4), s[0] - 0.2, 0.12)
start = {i: s[0] for i, s in enumerate(SCENES)}
b.add(boom(1.5), 0.05, 0.4); b.add(sting(1.5), wt('to') - 0.05, 0.3)
b.add(boom(1.0), wt('arrested'), 0.3); b.add(boom(1.0), wt('tortured'), 0.3); b.add(boom(1.2), wt('stripped'), 0.35)
b.add(boom(2.0), wt('lost'), 0.35); b.add(boom(1.2), wt('dozen') - 0.1, 0.3)
b.add(boom(1.5), wt('twelve') - 0.05, 0.4); b.add(boom(1.2), wt('thirteen', 1), 0.3)
b.add(swish(1.6), wt('where') + 0.3, 0.3); b.add(sting(1.8), wt('then'), 0.35)
for i in range(8):                                   # drums of oars / approach
    b.add(thud(), wt('then') + i * 0.24, 0.15, -0.4 + 0.1 * i)
b.add(boom(1.5), wt('alone') - 0.4, 0.4)
for i in range(6):                                   # cannon fire
    b.add(boom(0.9), wt('held') + i * 0.8, 0.3, -0.4 + 0.15 * i)
for i in range(6):
    b.add(thud(), wt('captains') + i * 0.3, 0.2, -0.3 + 0.1 * i)
b.add(swish(1.8), wt('turned') - 0.1, 0.4); b.add(boom(1.8), wt('drove') + 0.8, 0.45)
for i in range(4):
    b.add(thud(), wt('drove') + 0.9 + i * 0.2, 0.3, -0.3 + 0.2 * i)
b.add(sting(1.5), wt('kurushima'), 0.3); b.add(thud(), wt('killed') + 0.6, 0.4)
b.add(boom(1.5), wt('thirty') - 0.1, 0.35); b.add(boom(1.5), wt('lose') - 0.1, 0.35)
for i in range(3):
    b.add(boom(0.9), wt('a', 2) + i * 0.6, 0.2, -0.3 + 0.3 * i)
b.add(thud(), wt('bullet') + 0.15, 0.55); b.add(sting(2.0), wt('bullet') + 0.15, 0.3)
b.add(heartbeat(3.0, 60), wt('accounts'), 0.3)
for i in range(5):                                   # war drum, same beat as the picture
    k = int(wt('so') * 2.2) + i
    b.add(thud(), k / 2.2, 0.5)
b.add(boom(1.8), wt('won') - 0.05, 0.45); b.add(boom(2.0), wt('who'), 0.35)
mix(HERE, b, song, DUR, music_gain=0.0, sfx_gain=0.55)
