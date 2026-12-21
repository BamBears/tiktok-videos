"""Island layout for e06 chicken: open plaza in the middle, empty lawn behind it for the giant cat, Mike's house alone on the cliff edge."""
import json, math, random
from sim3 import make_layout, W, CX, CY, FIELD, HOUSE_R
ANG = math.radians(246)
U = (-math.cos(ANG), -math.sin(ANG)); A = (math.sin(ANG), -math.cos(ANG))
sl = lambda x, y: (((x-CX)*U[0]+(y-CY)*U[1])/10, ((x-CX)*A[0]+(y-CY)*A[1])/10)
xy = lambda s, l: (CX+10*(U[0]*s+A[0]*l), CY+10*(U[1]*s+A[1]*l))
H, T = make_layout(random.Random(2))
INNER = [(-31, -13), (31, -15), (-35, 9), (-32, 33), (35, 33), (-50, -28), (50, -32), (-53, 18)]
POND = (-72, 48)
bad = lambda s, l, m=0: math.hypot(s, l) < 60+m or (abs(s) < 36 and l > 0) or (abs(s) < 42+m and -112 < l < 0) or (s > 82 and -60 < l < 120) or math.hypot(s-POND[0], l-POND[1]) < 19 or (s > 28 and -24 < l < 28)
houses = [xy(*p) for p in INNER]
houses += [(x, y) for x, y in H if not bad(*sl(x, y))]
houses.append(xy(150, 0)); mike = len(houses)-1
trees = [(x, y) for x, y in T if not bad(*sl(x, y), -4)]
doors = [(hx+(CX-hx)/math.hypot(CX-hx, CY-hy)*(HOUSE_R+12), hy+(CY-hy)/math.hypot(CX-hx, CY-hy)*(HOUSE_R+12)) for hx, hy in houses[:-1]]
acts = ['walk']*100
print('houses', len(houses), 'trees', len(trees))
json.dump(dict(houses=houses, trees=trees, doors=doors, fire=(CX, CY), well=xy(-60, 66), logpile=xy(-46, 74), pond=(*xy(*POND), 110, 110), field=FIELD, W=W,
               acts=acts, frames=[[0]*len(acts)], mikeH=mike, U=U, A=A, inner=len(INNER)), open('chicken.json', 'w'), separators=(',', ':'))
