"""Island layout for e03 volcano: same island as sim3, with a hand-placed ring of houses around the volcano (the crowd is functions of time in volcano.js)."""
import json, math, random
from sim3 import make_layout, W, CX, CY, FIRE, POND, FIELD, HOUSE_R
ANG = math.radians(246)
U = (-math.cos(ANG), -math.sin(ANG)); A = (math.sin(ANG), -math.cos(ANG))   # U = screen right, A = camera side (sunny)
sl = lambda x, y: (((x-CX)*U[0]+(y-CY)*U[1])/10, ((x-CX)*A[0]+(y-CY)*A[1])/10)
xy = lambda s, l: (CX+10*(U[0]*s+A[0]*l), CY+10*(U[1]*s+A[1]*l))
H, T = make_layout(random.Random(2))
INNER = [(-49, 29), (-35, 34), (-21, 38), (24, 38), (38, 33), (36, -26), (18, -36), (-3, -42), (-25, -33), (-42, -17), (-56, 4), (52, -14)]
houses = [xy(*p) for p in INNER]
for x, y in H:
    s, l = sl(x, y); r = math.hypot(s, l)
    if r < 69 or (abs(s+4) < 40 and l > 30) or (s > 55 and -5 < l < 34): continue
    if 0 < s < 80 and l > 55: continue
    houses.append((x, y))
houses.append(xy(0, 1.0)); mike = len(houses)-1
trees = []
for x, y in T:
    s, l = sl(x, y); r = math.hypot(s, l)
    if r < 66 or (-46 < s < 34 and l > 30): continue
    trees.append((x, y))
doors = [xy(0, 22)] + [(hx+(CX-hx)/math.hypot(CX-hx, CY-hy)*(HOUSE_R+12), hy+(CY-hy)/math.hypot(CX-hx, CY-hy)*(HOUSE_R+12)) for hx, hy in houses[:-1]]
acts = ['walk']*10 + ['farm']*12 + ['walk']*118
print('houses', len(houses), 'trees', len(trees))
json.dump(dict(houses=houses, trees=trees, doors=doors, fire=FIRE, well=xy(-78, 48), logpile=xy(-66, 58), pond=POND, field=FIELD, W=W,
               acts=acts, frames=[[0]*len(acts)], mikeH=mike, U=U, A=A, inner=len(INNER)), open('volcano.json', 'w'), separators=(',', ':'))
