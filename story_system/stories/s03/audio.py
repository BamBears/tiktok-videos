"""Sound for story 3 (The Lunch Swap). All synthesized (sfx.py)."""
import json, os, sys
sys.path.insert(0, '/home/claude/stories/kit')
from sfx import *

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
DUR = TM['duration']
# shot start times, same as s03.py
CUTS = [('A', 0.0), ('B', 3.3), ('C', 6.0), ('D', 7.9), ('E', 9.9), ('F', 13.6), ('G', 15.6), ('H', 17.4), ('I', 19.45),
        ('J', 21.0), ('K', 22.6), ('L', 25.4), ('M', 27.0), ('N', 29.4), ('O', 32.4), ('P', 34.0), ('Q', 36.95),
        ('R', 37.7), ('S', 40.1), ('T', 42.5), ('U', 43.55), ('V', 46.1), ('W', 48.4), ('X', 50.35), ('Y', 52.1),
        ('Z', 55.1), ('AA', 58.25), ('AB', 59.6), ('AC', 60.75), ('AD', 62.5), ('AE', 64.55), ('AF', 66.7),
        ('AG', 68.6), ('AH', 71.75), ('AI', 74.15), ('AJ', 76.55), ('AK', 77.95)]
C = dict(CUTS)

b = Bus(DUR)
for k, t in CUTS[1:]:
    b.add(whoosh(0.45), t - 0.22, 0.08)
# A: the swap
b.add(swish(0.4), 1.55, 0.3, 0.3); b.add(thud(), 2.05, 0.25, -0.3); b.add(tap(700), 2.05, 0.2, -0.3)
b.add(sting(1.5), 5.62, 0.18)                       # made by my mom
b.add(tap(1300), 6.8, 0.12, 0.4); b.add(tap(1500), 7.05, 0.1, 0.4)   # wave
b.add(tap(900), 9.0, 0.15, 0.3)                     # cap tug
b.add(sting(1.8), 13.8, 0.2)                        # exactly how my mom makes them
b.add(tap(600), 17.5, 0.2, -0.2)                    # dino box
b.add(sting(2.0), 20.07, 0.22)                      # lost last summer
b.add(swish(0.4), 23.3, 0.2)                        # the note
b.add(sting(2.0), 27.5, 0.28)                       # birthday isn't until...
b.add(sting(2.5), 33.03, 0.3); b.add(boom(1.5), 33.03, 0.2)   # never heard of him
b.add(sting(3.0), 37.05, 0.5); b.add(boom(2.0), 37.05, 0.35)  # Meatloaf.
for i in range(9):                                  # sneaking down the hall
    b.add(step(), C['R'] + 0.15 + i * 0.27, 0.25, -0.3 + 0.07 * i)
for i in range(4):
    b.add(step(), C['S'] + 0.1 + i * 0.25, 0.22, 0.4)
b.add(creak(0.6, 170), 40.95, 0.25, 0.4); b.add(thud(), 42.35, 0.45, 0.4)
b.add(creak(0.8, 150), 42.75, 0.3, 0.2)
b.add(boom(2.0), 43.9, 0.3); b.add(sting(2.5), 43.93, 0.25)    # gone
for t in (46.55, 46.95, 47.35, 47.75):              # crossed out
    b.add(swish(0.25), t, 0.15)
b.add(sting(3.0), 48.93, 0.4); b.add(heartbeat(2.0, 90), 49.3, 0.45)
for i in range(3):
    b.add(step(), C['X'] + 0.2 + i * 0.3, 0.2, 0.3)
b.add(thud(), 51.6, 0.25, 0.3)
b.add(swish(0.6), 52.3, 0.25, 0.2); b.add(tap(650), 52.85, 0.2)
for i, f in enumerate((1568, 1760, 2093)):          # cake sparkle
    b.add(tap(f), 55.4 + i * 0.12, 0.1)
b.add(heartbeat(1.4, 100), 58.3, 0.4)
b.add(swish(0.5), 59.9, 0.3, 0.3)
b.add(sting(3.0), 60.3, 0.6); b.add(boom(2.5), 60.3, 0.45)     # cap off
b.add(heartbeat(2.0, 96), 62.6, 0.4)
b.add(swish(1.0), 65.4, 0.2)                        # whisper
b.add(sting(2.5), 67.9, 0.45); b.add(boom(1.5), 67.9, 0.3)
for i in range(6):
    b.add(step(), C['AG'] + 0.15 + i * 0.27, 0.25, 0.3)
b.add(creak(0.6, 160), 69.45, 0.25, 0.3); b.add(thud(), 70.95, 0.7, 0.3); b.add(tap(1200), 70.97, 0.3, 0.3)
b.add(swish(0.35), 76.8, 0.15)                      # sniff
b.add(sting(3.5), 77.38, 0.65); b.add(boom(2.5), 77.38, 0.45)

# music: a light music box that turns minor, drops for the creepy beats
mb = music_box(DUR, [(0, 72), (1, 76), (2, 79), (3, 76), (4, 74), (5, 71), (6, 67), (7, 71)], bpm=104, gain=1.0)
mb2 = music_box(DUR, [(0, 69), (1, 72), (2, 76), (3, 75), (4, 72), (5, 69), (6, 68), (7, 64)], bpm=96, gain=1.0)
pd = pad(DUR, [110.0, 130.81, 164.81], 700)
tt_ = np.arange(len(pd)) / SR
x = np.interp(tt_, [0, 29.0, 30.0, DUR], [1, 1, 0, 0])            # happy box -> minor box
env = np.interp(tt_, [0, 37.0, 37.2, 38.0, 43.8, 44.3, 50.3, 51.0, 60.2, 60.6, 62.0, 71.7, 72.3, 77.3, 77.6, DUR],
                [0.9, 0.9, 0.2, 0.7, 0.7, 0.3, 0.5, 0.8, 0.8, 0.15, 0.6, 0.6, 0.8, 0.8, 0.0, 0.0])
music = (norm(mb) * x + norm(mb2) * (1 - x)) * 0.55 * env + pd * 0.4 * env * (1 - 0.5 * x)
mix(HERE, b, music, DUR, music_gain=0.14, sfx_gain=0.6)
