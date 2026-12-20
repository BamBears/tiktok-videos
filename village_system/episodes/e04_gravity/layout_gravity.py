"""Island layout for e04 gravity: the pond is the stage in the middle, a ring of houses around it. Everything else is functions of time in gravity.js."""
import json, math, random
from sim3 import make_layout, W, CX, CY, FIELD, HOUSE_R
ANG = math.radians(246)
U = (-math.cos(ANG), -math.sin(ANG)); A = (math.sin(ANG), -math.cos(ANG))   # U = screen right, A = camera side (sunny)
sl = lambda x, y: (((x-CX)*U[0]+(y-CY)*U[1])/10, ((x-CX)*A[0]+(y-CY)*A[1])/10)
xy = lambda s, l: (CX+10*(U[0]*s+A[0]*l), CY+10*(U[1]*s+A[1]*l))
H, T = make_layout(random.Random(2))
INNER = [(-46, 14), (-40, -8), (-28, -27), (-10, -36), (10, -37), (28, -28), (41, -10), (48, 14), (-44, 38), (45, 38)]
houses = [xy(*p) for p in INNER]
for x, y in H:
    s, l = sl(x, y); r = math.hypot(s, l)
    if r < 60 or (abs(s) < 34 and l > 0): continue
    houses.append((x, y))
houses.append(xy(27, 6)); mike = len(houses)-1
trees = []
for x, y in T:
    s, l = sl(x, y); r = math.hypot(s, l)
    if r < 54 or (abs(s) < 36 and l > 0): continue
    trees.append((x, y))
doors = [(hx+(CX-hx)/math.hypot(CX-hx, CY-hy)*(HOUSE_R+12), hy+(CY-hy)/math.hypot(CX-hx, CY-hy)*(HOUSE_R+12)) for hx, hy in houses[:-1]]
acts = ['walk']*112
print('houses', len(houses), 'trees', len(trees))
json.dump(dict(houses=houses, trees=trees, doors=doors, fire=(CX, CY), well=xy(-70, 52), logpile=xy(-60, 62), pond=(CX, CY, 170, 170), field=FIELD, W=W,
               acts=acts, frames=[[0]*len(acts)], mikeH=mike, U=U, A=A, inner=len(INNER)), open('gravity.json', 'w'), separators=(',', ':'))
