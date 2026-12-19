"""Island layout for e02 (same island as sim3, with a clear rolling lane). Crowd is simulated in cookie.js itself (deterministic)."""
import json, math, random
from sim3 import make_layout, W, CX, CY, FIRE, WELL, LOGPILE, POND, FIELD, HOUSE_R
ANG = math.radians(246)
U = (math.cos(ANG), math.sin(ANG)); A = (U[1], -U[0])   # U = rolling direction, A = camera side (sunny)
sl = lambda x, y: (((x-CX)*U[0]+(y-CY)*U[1])/10, ((x-CX)*A[0]+(y-CY)*A[1])/10)
xy = lambda s, l: (CX+10*(U[0]*s+A[0]*l), CY+10*(U[1]*s+A[1]*l))
H, T = make_layout(random.Random(2))
houses = []
mike = None
for k, (x, y) in enumerate(H):
    s, l = sl(x, y)
    if math.hypot(s-9, l-26) < 4 or math.hypot(s-81, l-20) < 4: continue  # open plaza on the camera side
    if k == 14: mike = len(houses); houses.append(xy(54, 0)); continue
    if s > 0 and abs(l) < 17:
        if s < 40: houses.append(xy(s-1, math.copysign(16.5, l)))
        continue
    houses.append((x, y))
trees = []
for x, y in T:
    s, l = sl(x, y)
    if s > 0 and abs(l) < 18: continue
    if 80 < s < 125 and -20 < l < 46: continue
    if math.hypot(x-CX, y-CY) < 500: continue
    trees.append((x, y))
doors = [(hx+(CX-hx)/math.hypot(CX-hx, CY-hy)*(HOUSE_R+12), hy+(CY-hy)/math.hypot(CX-hx, CY-hy)*(HOUSE_R+12)) for hx, hy in houses]
acts = ['hero', 'hero', 'walk', 'walk', 'walk', 'walk', 'walk', 'walk'] + ['sit']*8 + ['farm']*12 + ['walk']*122
WELL = xy(-38, 14); LOGPILE = xy(-20, -36)
print('houses', len(houses), 'mike', mike, 'trees', len(trees), 'U', U, 'A', A)
json.dump(dict(houses=houses, trees=trees, doors=doors, fire=FIRE, well=WELL, logpile=LOGPILE, pond=POND, field=FIELD, W=W,
               acts=acts, frames=[[0]*len(acts)], mikeH=mike, U=U, A=A), open('cookie.json', 'w'), separators=(',', ':'))
