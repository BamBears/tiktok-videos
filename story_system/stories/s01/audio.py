"""Sound for story 1 (My Reflection Is Late)."""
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
            if w['w'].strip('.,?!').lower() == word.lower():
                if k == n:
                    return w['s']
                k += 1
    raise KeyError(word)


b = Bus(DUR)
for t in (3.0, 8.9, 11.55, 13.15, 18.1, 21.0, 24.2, 28.2, 30.4, 42.3, 44.8, 48.2, 49.5, 57.1, 59.4, 61.2, 65.3):
    b.add(whoosh(0.5), t - 0.25, 0.12)
b.add(creak(1.0, 160), 13.9, 0.35, -0.5)
for i in range(6):
    b.add(step(), 13.3 + i * 0.17, 0.35, -0.3)
for i in range(4):
    b.add(step(), 14.3 + i * 0.2, 0.3, -0.4)
b.add(swish(0.6), wt('covered') - 0.1, 0.5)
b.add(flop(), wt('covered') + 0.45, 0.45)
for t in (wt('tapping'), wt('tapping') + 0.45, wt('from'), wt('glass'), wt('slow'), wt('patient'), wt('waiting'), wt('asleep')):
    b.add(tap(820), t, 0.55, -0.3)
b.add(heartbeat(4.0, 70), 38.5, 0.45)
for i, t in enumerate((42.6, 43.3, 44.1)):
    b.add(chirp(), t, 0.12, 0.6 if i % 2 else -0.6)
b.add(squeak(0.9), wt('someone') - 0.1, 0.22)
b.add(sting(3.0), wt('your') - 0.05, 0.5)
b.add(thud(), wt('hit') - 0.02, 0.7)
b.add(tap(600), wt('hit'), 0.5)
b.add(sting(3.5), 65.75, 0.6)
b.add(boom(2.0), 65.75, 0.4)

# music: a slow minor music-box loop over a soft pad; darker at night, sweeter in the morning, a hush at the end
mb = music_box(DUR, [(0, 69), (1, 72), (2, 76), (3, 74), (4, 72), (5, 71), (6, 69), (7, 64)], bpm=96, gain=1.0)
pd = pad(DUR, [110, 130.81, 164.81], 700)
env = np.interp(np.arange(len(pd)) / SR, [0, 32, 32.5, 42.2, 42.6, 51, 57, 61, 65.7, 66.2], [0.8, 0.8, 1.0, 1.0, 0.6, 0.9, 1.0, 0.7, 0.7, 0.0])
music = norm(mb) * 0.55 * env + pd * 0.45 * env
mix(HERE, b, music, DUR, music_gain=0.14, sfx_gain=0.6)
