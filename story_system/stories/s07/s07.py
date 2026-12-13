"""Story 7 (clips3): Crush In My Closet. Romcom, blocky 3D, Cycles.
Run: python3 s07.py cuts | mids [NAMES] | still F,F,... | render F0 F1"""
from common import *

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
DUR = TM['duration']
NF = int(math.ceil(DUR * FPS))
BY = 100.0      # backyard centre
HX = -40.0      # front hall centre


def L(i):
    return TM['lines'][i]['s'] - 0.06


def W(i, word, n=0):
    k = 0
    for w in TM['lines'][i]['words']:
        if w['w'].strip('.,?!:').lower() == word.lower():
            if k == n:
                return w['s'] - 0.04
            k += 1
    raise KeyError(word)


CUTS = [
    ('hook', 0.0), ('youjump', W(0, 'sneezed')), ('crush', L(1)), ('momhome', W(1, 'Mom')),
    ('hoodie', L(2)), ('rule', L(3)), ('ever', W(3, 'EVER')), ('club', L(4)), ('eight', L(5)), ('upstairs', W(5, 'One')),
    ('yell', L(6)), ('closetz', W(6, 'from')), ('dive', L(7)), ('why', L(8)), ('uh', L(9)), ('brow', L(10)),
    ('ring', L(11)), ('sing', L(12)), ('badly', W(12, 'Loudly')), ('backout', L(13)), ('sweaty', L(14)),
    ('window', L(15)), ('second', W(15, 'Lily')), ('roof', L(16)), ('tree', L(17)), ('jump1', L(18)),
    ('bow', L(19)), ('jump2', L(20)), ('splash', W(20, 'SPLASH')), ('bath', L(21)), ('stare', L(22)),
    ('close', W(22, 'Mom')), ('steps', L(23)), ('sorry', L(24)), ('lights', L(25)), ('cake', L(26)),
    ('towel', W(26, 'You')), ('lean', L(27)), ('whisper', L(28)), ('shoes', L(29)), ('allnight', W(29, 'ALL'))]
C = dict(CUTS)
NAMES = [n for n, _ in CUTS]


def F(t):
    return int(round(t * FPS)) + 1


def s0(k):
    return 1 if k == NAMES[0] else F(C[k])


def s1(k):
    i = NAMES.index(k)
    return NF if i == len(NAMES) - 1 else F(CUTS[i + 1][1]) - 1


def E(name, loc=(-300, 0, 0)):
    return empty(name, loc)


def emis(col, s, k):
    return mat(col, 0.5, emit=s, key=(k, col, s))


# ------------------------------------------------------------------ bedroom (x=0)
def bedroom():
    wall = mat('#8fa6e0', 0.85, tex_stripes('s07_wall', '#8fa6e0', '#9db3ea', 12), scale=0.25)
    floor = mat('#a8744a', 0.55, tex_planks('s07_floor', '#a8744a', 7, 6), scale=0.28)
    box('floor', (14, 18, 0.2), (0, -2.5, -0.1), floor, 0)
    box('wall_back', (14, 0.3, 9), (0, 6.65, 4.5), wall, 0)
    for x in (-6.4, 6.4):
        box('wall_s', (0.3, 18, 9), (x, -2.5, 4.5), wall, 0)
    box('skirt', (12.6, 0.14, 0.3), (0, 6.45, 0.15), mat('#f3efe6', 0.5), 0.02)
    box('rug', (5.6, 4.2, 0.05), (0.2, 2.0, 0.03), mat('#e86a7a', 0.95, tex_polka('s07_rug', '#e86a7a', '#f4909c', 9, 0.18), scale=0.3), 0.01)
    # window on back wall
    box('winsky', (2.2, 0.05, 2.3), (3.6, 6.47, 3.6), emis('#2b3f8f', 0.7, 'winsky'), 0)
    sphere('winmoon', 0.33, (4.1, 6.4, 4.15), emis('#fff4c2', 3.0, 'winmoon'), scale=(1, 0.2, 1))
    for i, (x, z) in enumerate(((2.9, 4.4), (3.3, 3.7), (4.4, 3.1), (2.8, 2.9))):
        sphere('winstar', 0.05, (x, 6.4, z), emis('#ffffff', 4.0, 'star'))
    white = mat('#fff8ee', 0.5)
    for x, z, w, h in ((3.6, 4.8, 2.5, 0.16), (3.6, 2.4, 2.5, 0.2), (2.45, 3.6, 0.16, 2.4), (4.75, 3.6, 0.16, 2.4), (3.6, 3.6, 0.08, 2.3)):
        box('wfr', (w, 0.2, h), (x, 6.38, z), white, 0.03)
    for x in (2.15, 5.05):
        box('curtain', (0.55, 0.2, 2.9), (x, 6.3, 3.55), mat('#ffd166', 0.85), 0.12)
    # posters, shelf, fairy lights
    for i, (x, z, col, txt) in enumerate(((-0.95, 5.6, '#ff8fab', 'ROCK'), (1.0, 5.7, '#57cc99', 'GOAL'))):
        decal(f'post{i}', 1.4, 1.0, (x, 6.44, z), tex_sign(f's07_post{i}', txt, col, '#ffffff', 384, 280, 100))
    for i in range(26):
        x = -6.0 + i * 0.48
        sphere('fairy', 0.07, (x, 6.42, 6.9 - 0.3 * abs(math.sin(i * 0.8))), emis(['#ffd166', '#ff8fab', '#8ecae6'][i % 3], 4.0, 'fairy'))
    box('shelf', (1.9, 0.5, 0.12), (-5.1, 6.25, 4.6), mat('#6e4326', 0.6), 0.02)
    for i in range(5):
        box('bk', (0.2, 0.36, 0.7 - (i % 2) * 0.15), (-5.8 + i * 0.3, 6.25, 5.0), mat(['#e07a5f', '#81b29a', '#f2cc8f', '#6d8fd6', '#ffffff'][i], 0.6), 0.02)
    sphere('globe', 0.35, (-4.45, 6.25, 5.02), mat('#4d96ff', 0.4))
    bed(4.5, 3.9, 0.0, '#4f8fd9')
    box('nstand', (1.0, 0.9, 1.1), (5.6, 1.4, 0.55), mat('#8a5a34', 0.6), 0.06)
    lamp(5.6, 1.4, 1.1, '#ffd27a', 70)
    box('desk', (1.4, 2.4, 0.16), (-5.4, 1.6, 1.7), mat('#8a5a34', 0.55), 0.04)
    for dy in (-1.0, 1.0):
        box('dleg', (1.1, 0.14, 1.7), (-5.4, 1.6 + dy, 0.85), mat('#8a5a34', 0.55), 0.03)
    box('laptop', (0.9, 1.0, 0.08), (-5.4, 1.4, 1.83), mat('#c9ccd4', 0.3, metal=0.5), 0.02)
    box('screen', (0.08, 1.0, 0.75), (-5.85, 1.4, 2.25), emis('#8ecae6', 1.5, 'screen'), 0.02)
    sphere('ball', 0.45, (1.9, 0.6, 0.45), mat('#f77f00', 0.6))
    for i, (x, y, col) in enumerate(((-4.4, 3.0, '#e05555'), (-4.0, 2.5, '#ffffff'), (2.3, 4.6, '#57cc99'))):
        box('sock', (0.55, 0.28, 0.12), (x, y, 0.09), mat(col, 0.9), 0.05, rot=(0, 0, i * 0.9))
    # closet: open box with two hinged doors, front at y=5.05
    wd = mat('#b57b4a', 0.55); wd2 = mat('#caa06c', 0.55); dark = mat('#2a1c14', 0.9)
    cx = -2.8
    box('cl_back', (2.4, 0.08, 4.3), (cx, 6.42, 2.15), dark, 0.01)
    for sx in (-1.25, 1.25):
        box('cl_side', (0.14, 1.5, 4.4), (cx + sx, 5.75, 2.2), wd, 0.03)
    box('cl_top', (2.8, 1.6, 0.2), (cx, 5.73, 4.5), wd, 0.05)
    box('rail', (2.3, 0.06, 0.06), (cx, 6.15, 3.9), mat('#c9ccd4', 0.3, metal=0.8), 0)
    for i, (dx, col) in enumerate(((-0.95, '#e05555'), (-0.65, '#f2b134'), (0.7, '#57cc99'), (0.98, '#9d7ad6'))):
        box('shirt', (0.2, 0.3, 1.5), (cx + dx, 6.2, 3.05), mat(col, 0.85), 0.08)
    hinges = []
    for side in (-1, 1):
        h = empty('cdoor', (cx + side * 1.17, 5.02, 0))
        box('cpanel', (1.16, 0.1, 4.3), (0, 0, 0), wd2, 0.04, h, origin=(-side * 0.58, 0, 2.2))
        for z in (1.2, 3.2):
            box('cinset', (0.8, 0.05, 1.5), (-side * 0.58, -0.07, z), wd, 0.03, h)
        sphere('cknob', 0.09, (-side * 1.02, -0.12, 2.2), mat('#ffd24a', 0.3, metal=0.8), h)
        hinges.append(h)
    _, dh = door(0.55, 6.38, 0.0, '#f3efe6', '#d9cbb3', 1.8, 4.2)
    return hinges, dh


# ------------------------------------------------------------------ front hall (x=HX)
def hall():
    wall = mat('#f2c6a0', 0.85, tex_stripes('s07_hwall', '#f2c6a0', '#eab992', 10), scale=0.25)
    box('hfloor', (12, 18, 0.2), (HX, -3, -0.1), mat('#8a5a34', 0.45, tex_planks('s07_hfloor', '#8a5a34', 8, 9), scale=0.3), 0)
    box('hwall', (12, 0.3, 9), (HX, 5.15, 4.5), wall, 0)
    for x in (-5.4, 5.4):
        box('hws', (0.3, 18, 9), (HX + x, -3, 4.5), wall, 0)
    _, fh = door(HX - 1.0, 4.9, 0.0, '#2f7d77', '#fff3e6', 2.2, 4.6)
    decal('welcome', 2.2, 0.7, (HX - 1.0, 4.85, 5.4), tex_sign('s07_welc', 'HOME', '#fff3e6', '#2f7d77', 384, 128, 80))
    box('mat', (2.3, 1.2, 0.08), (HX - 1.0, 3.8, 0.05), mat('#c56a45', 0.95), 0.03)
    # the red sneakers
    red = mat('#ff1f3d', 0.35, emit=0.25, key=('sneak',)); sole = mat('#ffffff', 0.5)
    for i, x in enumerate((1.0, 1.75)):
        e = empty('sneaker', (HX + x, 2.7 + i * 0.15, 0)); e.rotation_euler = (0, 0, 0.35 - i * 0.2)
        box('s_sole', (0.56, 1.05, 0.16), (0, 0, 0.09), sole, 0.07, e)
        box('s_body', (0.52, 0.9, 0.3), (0, 0.02, 0.32), red, 0.13, e)
        box('s_ankle', (0.52, 0.48, 0.36), (0, 0.22, 0.55), red, 0.12, e)
        for k in range(3):
            box('s_lace', (0.36, 0.06, 0.05), (0, -0.2 + k * 0.14, 0.49 + k * 0.03), sole, 0.01, e)
    box('bench', (2.2, 0.9, 0.2), (HX + 3.4, 4.3, 1.1), mat('#6e4326', 0.6), 0.05)
    for x in (2.5, 4.3):
        box('bleg', (0.18, 0.8, 1.0), (HX + x, 4.3, 0.5), mat('#6e4326', 0.6), 0.03)
    for i, x in enumerate((2.6, 3.5, 4.4)):
        cyl('hook', 0.08, 0.3, (HX + x, 4.9, 3.9), mat('#3a3a40', 0.4), rot=(PI / 2, 0, 0))
        box('coat', (0.75, 0.3, 1.5), (HX + x, 4.75, 3.1), mat(['#6d8fd6', '#f2b134', '#81b29a'][i], 0.85), 0.15)
    for i, (x, z, col) in enumerate(((-3.8, 4.6, '#6d8fd6'), (-3.7, 2.8, '#d98ba0'), (1.6, 5.5, '#c9b458'))):
        box('fr', (1.1, 0.1, 1.2), (HX + x, 4.95, z), mat('#6e4326', 0.5), 0.04)
        box('art', (0.85, 0.05, 0.95), (HX + x, 4.88, z), mat(col, 0.8), 0)
    cyl('pot', 0.45, 0.9, (HX - 3.9, 3.6, 0.45), mat('#c56a45', 0.7))
    for dx, dz, r in ((0, 1.5, 0.62), (-0.35, 1.15, 0.4), (0.35, 1.2, 0.42), (0, 2.0, 0.36)):
        sphere('leaf', r, (HX - 3.9 + dx, 3.6, dz), mat('#3b9b52', 0.8))
    return fh


# ------------------------------------------------------------------ backyard (x=BY)
def chair2(x, y, rz, col='#fff3e6'):
    e = empty('chair', (x, y, 0)); e.rotation_euler = (0, 0, rz)
    m = mat(col, 0.5)
    box('seat', (1.15, 1.0, 0.14), (0, 0, 0.82), m, 0.05, e)
    box('back', (1.15, 0.14, 1.3), (0, 0.55, 1.55), m, 0.06, e)
    for sx in (-0.48, 0.48):
        for sy in (-0.4, 0.45):
            box('cleg', (0.1, 0.1, 0.8), (sx, sy, 0.4), m, 0.02, e)
    return e


def backyard():
    rnd = random.Random(7)
    box('ground', (90, 110, 0.3), (BY, 12, -0.17), mat('#3f8a4a', 0.95, tex_polka('s07_grass', '#3f8a4a', '#4a9c57', 24, 0.14), scale=0.1), 0)
    box('patio', (11, 7, 0.08), (BY, 0.2, 0.0), mat('#c9b8a0', 0.85, tex_bricks('s07_patio', '#c2ae96', '#9b8d78'), scale=0.3), 0)
    # house
    box('house', (10.6, 4.0, 9.6), (BY - 1.0, 10.0, 4.8), mat('#e8a89a', 0.8), 0.1)
    for i, z in enumerate((1.6, 3.2, 8.2)):
        box('trim', (10.7, 0.1, 0.12), (BY - 1.0, 7.98, z), mat('#f7d9ce', 0.7), 0.02)
    for x in (-1, 1):
        box('rooftop', (6.4, 4.8, 0.4), (BY - 1.0 + x * 2.7, 10.0, 10.55), mat('#7a3b3b', 0.7), 0.08, rot=(0, x * 0.33, 0))
    box('chimney', (0.9, 0.9, 2.0), (BY + 2.5, 10.0, 11.4), mat('#8f4a3a', 0.8), 0.06)
    white = mat('#fff8ee', 0.5); warm = emis('#ffd98a', 2.2, 'housewin')

    def win(x, z, w, h):
        box('hwin', (w, 0.08, h), (x, 7.98, z), warm, 0.01)
        for dx, dz, sw, sh in ((0, h / 2, w + 0.3, 0.16), (0, -h / 2, w + 0.3, 0.2), (-w / 2, 0, 0.16, h), (w / 2, 0, 0.16, h), (0, 0, 0.08, h)):
            box('hfr', (sw, 0.18, sh), (x + dx, 7.93, z + dz), white, 0.02)
    win(BY - 2.0, 6.4, 2.6, 2.7)
    win(BY + 2.4, 6.6, 1.4, 1.6)
    win(BY - 4.6, 2.2, 1.4, 1.8)
    box('bdoor', (1.6, 0.12, 3.2), (BY + 1.6, 7.95, 1.6), mat('#2f7d77', 0.6), 0.05)
    # porch roof the kids crawl on (top at z = 4.35)
    box('proof', (7.6, 2.4, 0.3), (BY - 1.6, 6.9, 4.2), mat('#8f4444', 0.75), 0.06)
    for i in range(14):
        box('shingle', (0.04, 2.36, 0.05), (BY - 5.2 + i * 0.55, 6.9, 4.36), mat('#6d3030', 0.8), 0)
    for x in (-5.1, 1.9):
        box('post', (0.24, 0.24, 4.1), (BY + x, 5.9, 2.05), white, 0.05)
    # big tree next to the roof
    box('trunk', (0.9, 0.9, 5.0), (BY + 5.4, 5.6, 2.5), mat('#7a4a28', 0.9), 0.15)
    box('branch', (2.4, 0.35, 0.35), (BY + 4.2, 5.5, 3.6), mat('#7a4a28', 0.9), 0.1, rot=(0, 0.25, 0))
    lf = mat('#2f7d46', 0.85); lf2 = mat('#3b9b52', 0.85)
    for i, (dx, dy, dz, r) in enumerate(((0, 0, 6.6, 1.7), (-1.1, 0, 5.5, 1.0), (1.2, 0.2, 5.6, 1.2), (0, -0.3, 8.0, 1.2), (0.9, 0, 7.4, 1.0))):
        sphere('crown', r, (BY + 5.4 + dx, 5.6 + dy, dz), lf if i % 2 else lf2)
    # fence, neighbours, trees far away
    for i in range(36):
        x = BY - 17.5 + i
        box('picket', (0.55, 0.14, 2.1), (x, 14.5, 1.05), mat('#f3efe6', 0.6), 0.1)
    box('rail', (36, 0.1, 0.2), (BY, 14.65, 1.5), mat('#e2ded4', 0.6), 0.02)
    for i, (x, col) in enumerate(((-15, '#6d8fd6'), (-9, '#c9a9e8'), (9, '#f2d98a'), (16, '#81b29a'))):
        h = 5.0 + (i % 2) * 1.6
        box('nb', (4.6, 3, h), (BY + x, 20, h / 2), mat(col, 0.85), 0.1)
        box('nbroof', (3.5, 3.2, 3.5), (BY + x, 20, h), mat('#5a3a4a', 0.8), 0.1, rot=(0, PI / 4, 0))
        for dx in (-1.1, 1.1):
            box('nbwin', (1.0, 0.06, 1.0), (BY + x + dx, 18.47, 2.8), emis('#ffd98a', 2.0, 'nbwin'), 0.02)
    for x, y in ((-12, 14), (-20, 24), (13, 13), (22, 26), (-5, 27), (6, 28)):
        tree(BY + x, y + 3, rnd.uniform(1.0, 1.4))
    for x, y in ((-8.2, 3.5), (-7.6, -3.5), (8.4, 1.0), (7.8, -5.0)):
        tree(BY + x, y, rnd.uniform(0.8, 1.0))
    # moon and stars
    sphere('moon', 3.4, (BY + 7.5, 48, 24), emis('#fff1bd', 2.2, 'moon'))
    for dx, dz, r in ((-1.0, 0.8, 0.6), (0.9, -0.4, 0.45), (0.1, -1.5, 0.35)):
        sphere('crater', r, (BY + 7.5 + dx, 45.0, 24 + dz), emis('#e8d38f', 1.6, 'crater'), scale=(1, 0.3, 1))
    st = emis('#ffffff', 5.0, 'bstar')
    for i in range(110):
        sphere('star', rnd.uniform(0.07, 0.16), (BY + rnd.uniform(-35, 35), 55, rnd.uniform(9, 46)), st)
    # string lights
    for y, z0 in ((3.4, 5.6), (-1.2, 6.2)):
        for x in (-7.0, 7.0):
            cyl('spole', 0.07, z0, (BY + x, y, z0 / 2), mat('#3a3a40', 0.5))
        for i in range(29):
            u = i / 28
            x = BY - 7 + 14 * u; z = z0 - 1.1 * math.sin(PI * u)
            sphere('slbulb', 0.11, (x, y, z), emis(['#ffd166', '#ff8fab', '#8ecae6'][i % 3], 7.0, 'sl'))
    # table with snacks
    box('tabletop', (6.2, 1.9, 0.16), (BY, 0.3, 1.7), mat('#fff3e6', 0.6), 0.06)
    box('cloth', (6.3, 1.98, 0.5), (BY, 0.3, 1.45), mat('#e86a7a', 0.85, tex_polka('s07_cloth', '#e86a7a', '#ffffff', 10, 0.12), scale=0.35), 0.08)
    for x in (-2.8, 2.8):
        box('tleg', (0.18, 1.4, 1.3), (BY + x, 0.3, 0.65), mat('#6e4326', 0.6), 0.03)
    for i, x in enumerate((-2.3, -0.8, 0.8, 2.3)):
        cyl('cupb', 0.16, 0.34, (BY + x, -0.1, 1.95), mat(['#ffd166', '#8ecae6', '#ffffff', '#57cc99'][i], 0.3))
    cyl('cakeplate', 0.55, 0.06, (BY + 0.05, 0.3, 1.82), mat('#e8e4dc', 0.3))
    cyl('cake', 0.42, 0.4, (BY + 0.05, 0.3, 2.03), mat('#ffb3c1', 0.5))
    sphere('cherry', 0.11, (BY + 0.05, 0.3, 2.3), mat('#d62839', 0.3))
    # birdbath
    bx, by = BY + 2.3, -3.6
    stone = mat('#b9c0c9', 0.6)
    cyl('bbase', 0.6, 0.2, (bx, by, 0.12), stone)
    cyl('bstem', 0.28, 0.9, (bx, by, 0.6), stone)
    cyl('bbowl', 1.15, 0.3, (bx, by, 1.15), stone)
    cyl('bwater', 1.0, 0.04, (bx, by, 1.32), mat('#4cc9f0', 0.1, emit=0.35, key=('water',)))
    # bushes + flowers (Lily lands behind these)
    bm1 = mat('#2f7d46', 0.9); bm2 = mat('#3b9b52', 0.9)
    for i, (dx, dy, r) in enumerate(((-4.9, -1.6, 0.95), (-4.0, -1.9, 0.8), (-5.7, -1.2, 0.75), (-4.4, -1.0, 0.85))):
        sphere('bush', r, (BY + dx, dy, r * 0.75), bm1 if i % 2 else bm2)
    flowers(BY - 4.6, -2.5, 0.5, rnd, 12, 1.2, 0.3)
    flowers(BY + 5.6, -0.6, 0.5, rnd, 14, 0.8, 1.0)
    flowers(BY - 6.0, 4.6, 0.5, rnd, 14, 1.0, 0.8)


# ------------------------------------------------------------------ props
def openbook(col, parent=None, loc=(0, 0, 0), name='obk'):
    e = empty(name, loc, parent)
    for s in (-1, 1):
        box(name + 'c', (0.48, 0.06, 0.62), (s * 0.23, 0, 0), mat(col, 0.6), 0.02, e, rot=(0, 0, -s * 0.28))
        box(name + 'p', (0.42, 0.03, 0.54), (s * 0.22, 0.045, 0), mat('#fffdf4', 0.8), 0.01, e, rot=(0, 0, -s * 0.28))
    box(name + 's', (0.07, 0.08, 0.62), (0, 0, 0), mat(col, 0.6), 0.02, e)
    return e


def closedbook(col, parent=None, loc=(-300, 0, 0), name='cbk'):
    e = empty(name, loc, parent)
    box(name + 'c', (0.6, 0.18, 0.76), (0, 0, 0), mat(col, 0.55), 0.04, e)
    box(name + 'p', (0.54, 0.14, 0.06), (0, 0, 0.39), mat('#fffdf4', 0.8), 0.01, e)
    decal(name + 'l', 0.5, 0.22, (0, -0.1, 0.1), tex_sign('s07_' + name, 'CH. 9', '#fffdf4', '#c2185b', 320, 140, 80), e)
    return e


def rims(c):
    for o in list(c.head.children):
        if '_lens' in o.name:
            bpy.data.objects.remove(o, do_unlink=True)
    mg = mat('#1d1d22', 0.3)
    for gx in (-0.19, 0.19):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.145, minor_radius=0.017, major_segments=28, minor_segments=8)
        o = bpy.context.object; o.name = c.name + '_rim'
        o.parent = c.head; o.location = (gx, -0.485, 0.49); o.rotation_euler = (PI / 2, 0, 0)
        o.data.materials.append(mg)


def build():
    sc = new_scene(NF, samples=3)
    try:
        sc.cycles.use_light_tree = False
    except Exception:
        pass
    world('#33427c', 0.75)
    S = {}
    S['cdoors'], S['bdoor'] = bedroom()
    S['fdoor'] = hall()
    backyard()
    you = Char('you', 0, 0, 0, skin='#f0cba8', shirt='#3f7bd9', pants='#39406a', hair='short', hair_col='#4a2e1c')
    lily = Char('lily', -2.8, 5.75, 0, skin='#eec4a2', shirt='#ee6f86', pants='#4b4f7d', hair='long', hair_col='#8a3b1e')
    mom = Char('mom', -300, 0, 0, skin='#f0cba8', shirt='#7b4fc9', pants='#2f2f45', hair='bun', hair_col='#4a2e1c', glasses=True, kid=False)
    rims(mom)
    S.update(you=you, lily=lily, mom=mom)
    # seven other moms in the book club: (x, y, face_dir)
    seats = [(-2.4, 2.0, 0.0), (-0.8, 2.0, 0.0), (0.8, 2.0, 0.0), (2.4, 2.0, 0.0), (-3.9, 0.5, 1.15), (3.9, 0.5, -1.15), (-3.6, -1.1, 1.7)]
    skins = ['#8d5a3a', '#f2d2b1', '#c98f68', '#eec4a2', '#a86f4a', '#f0cba8', '#d9a57c']
    shirts = ['#f2b134', '#3b9b52', '#e05555', '#4d96ff', '#ff8fab', '#57cc99', '#f77f00']
    hairs = ['curly', 'long', 'short', 'bun', 'long', 'curly', 'short']
    hcols = ['#1c120c', '#c98a2b', '#2b1a12', '#9a9a9a', '#8a3b1e', '#4a2e1c', '#e0c070']
    moms = []
    for i, (x, y, fd) in enumerate(seats):
        c = Char(f'm{i}', BY + x, y, fd, skin=skins[i], shirt=shirts[i], pants='#3a3a48', hair=hairs[i], hair_col=hcols[i], glasses=(i in (1, 5)), kid=False)
        chair2(BY + x, y + 0.0, fd)
        b = openbook(['#c0392b', '#2f7d77', '#7a4a8a', '#3d5a99'][i % 4], c.torso, (0, -0.95, 0.75), f'mbk{i}')
        if i in (1, 5):
            rims(c)
        moms.append(c)
    S['moms'] = moms
    chair2(BY + 3.6, -1.1, -1.7)     # Mom's own chair
    S['mombook'] = openbook('#d62839', mom.torso, (0, -0.95, 0.75), 'mombk')
    S['momclosed'] = closedbook('#d62839', mom.torso, (0, -0.9, 0.7), 'momcl')
    S['lilybook'] = closedbook('#d62839', None, (-300, 0, 0), 'lbk')
    hd = E('hoodie')
    box('hd_body', (1.15, 0.22, 1.05), (0, 0, 0), mat('#2f9e5a', 0.85), 0.16, hd)
    for s in (-1, 1):
        box('hd_arm', (0.34, 0.2, 0.95), (s * 0.7, 0, -0.02), mat('#2f9e5a', 0.85), 0.12, hd, rot=(0, -s * 0.4, 0))
    sphere('hd_hood', 0.36, (0, 0.04, 0.68), mat('#27854b', 0.85), hd, scale=(1, 0.5, 0.9))
    decal('hd_star', 0.55, 0.4, (0, -0.14, 0.05), tex_sign('s07_hd', 'YOU', '#2f9e5a', '#ffffff', 256, 190, 90), hd)
    S['hoodie'] = hd
    ph = E('phone')
    box('ph_body', (0.5, 0.12, 0.85), (0, 0, 0), mat('#20222c', 0.3), 0.07, ph)
    box('ph_scr', (0.42, 0.03, 0.72), (0, -0.07, 0), emis('#7dff9b', 3.0, 'phscr'), 0.02, ph)
    S['phone'] = ph
    notes = []
    for i in range(7):
        n = E(f'note{i}')
        m = emis(['#ffd166', '#ff8fab', '#8ecae6', '#57cc99'][i % 4], 2.0, 'note')
        sphere('nhead', 0.17, (0, 0, 0), m, n, scale=(1.2, 0.6, 0.85))
        box('nstem', (0.07, 0.07, 0.62), (0.17, 0, 0.3), m, 0.01, n)
        box('nflag', (0.3, 0.07, 0.11), (0.3, 0, 0.56), m, 0.01, n, rot=(0, 0.45, 0))
        notes.append(n)
    S['notes'] = notes
    drops = []
    for i in range(46):
        d = E(f'drop{i}')
        sphere('dr', random.Random(i).uniform(0.07, 0.17), (0, 0, 0), mat('#9be7ff', 0.1, emit=0.8, key=('drop',)), d)
        drops.append(d)
    S['drops'] = drops
    sweat = []
    for i in range(3):
        d = E(f'sweat{i}')
        sphere('sw', 0.09, (0, 0, 0), mat('#9be7ff', 0.1, emit=1.0, key=('sweat',)), d, scale=(1, 1, 1.6))
        sweat.append(d)
    S['sweat'] = sweat
    S['hearts'] = [heart3d(f'hrt{i}', 0.2) for i in range(6)]
    leaves = []
    for i in range(14):
        o = box(f'leaf{i}', (0.3, 0.06, 0.18), (-300, 0, 0), mat('#57cc99', 0.8), 0.02)
        leaves.append(o)
    S['leaves'] = leaves
    hl = E('headleaf')
    box('hl1', (0.42, 0.22, 0.07), (0, 0, 0), mat('#57cc99', 0.8), 0.02, hl, rot=(0, 0.4, 0.3))
    box('hl2', (0.34, 0.18, 0.07), (0.25, 0, 0.06), mat('#2f9e5a', 0.8), 0.02, hl, rot=(0, -0.4, -0.2))
    S['headleaf'] = hl
    cs = E('cakeslice')
    box('cs_b', (0.62, 0.5, 0.42), (0, 0, 0), mat('#ffb3c1', 0.5), 0.05, cs)
    box('cs_t', (0.64, 0.52, 0.1), (0, 0, 0.24), mat('#ffffff', 0.5), 0.03, cs)
    sphere('cs_c', 0.11, (0, 0, 0.38), mat('#d62839', 0.3), cs)
    S['cakeslice'] = cs
    tw = empty('towel', (0, 0, 0), you.torso)
    tm = mat('#fff8ee', 0.95, tex_stripes('s07_towel', '#fff8ee', '#8ecae6', 8, False), scale=0.6)
    box('tw_top', (1.75, 0.82, 0.34), (0, 0.04, 1.15), tm, 0.14, tw)
    box('tw_back', (1.75, 0.2, 1.5), (0, 0.42, 0.45), tm, 0.09, tw)
    for s in (-1, 1):
        box('tw_fr', (0.42, 0.16, 1.2), (s * 0.55, -0.36, 0.6), tm, 0.07, tw)
    S['towel'] = tw

    # lights
    moon_o, moon_l = sun(1.1, (0.8, -0.35, -0.3), '#b7c8ff', 0.1)
    area((-3.5, -4.5, 7.0), 620, 5, '#ffe0b8', (-0.5, 4, 2.2))
    area((4.5, -3.0, 5.0), 230, 4, '#ffd6e8', (0, 4, 2))
    area((0.0, 2.2, 8.5), 380, 5, '#fff0d0', (0, 4, 0))
    area((HX - 2.0, -3.5, 7.0), 650, 5, '#ffe4c0', (HX, 4, 1.5))
    area((HX + 2.5, 0.5, 5.0), 160, 2, '#ffffff', (HX + 1.4, 2.8, 0.3))
    area((BY - 7.0, -11.0, 8.5), 1500, 6, '#ffdcae', (BY, 2, 2))
    area((BY + 8.0, -9.0, 6.0), 700, 5, '#e7c2ff', (BY, 1, 2))
    area((BY, -0.5, 8.5), 420, 5, '#ffe2b0', (BY, 0.5, 0))
    area((BY - 1.0, 0.0, 10.0), 650, 4, '#cfdcff', (BY - 1.5, 7.5, 4.5))
    S['cam'] = Camera(35)
    return S


def stage(S):
    cam = S['cam']
    you, lily, mom, moms = S['you'], S['lily'], S['mom'], S['moms']
    cdl, cdr = S['cdoors']
    hd, ph, lbook, cs, hl, towel = S['hoodie'], S['phone'], S['lilybook'], S['cakeslice'], S['headleaf'], S['towel']

    def shot(k, p0, t0, p1=None, t1=None, lens=35):
        cam.shot(s0(k), s1(k), p0, t0, p1 or p0, t1 or t0, lens)

    def shake(f, p, t, amp, n=10):
        r = random.Random(f)
        for i in range(n):
            a = amp * (1 - i / n)
            cam.cam.location = (p[0] + r.uniform(-a, a), p[1], p[2] + r.uniform(-a, a)); cam.cam.keyframe_insert('location', frame=f + i)
        cam.cam.location = p; cam.cam.keyframe_insert('location', frame=f + n)

    def doors(f, a, over=1):
        key(cdl, max(1, f - over), rot=tuple(cdl.rotation_euler)); key(cdr, max(1, f - over), rot=tuple(cdr.rotation_euler))
        key(cdl, f, rot=(0, 0, -a)); key(cdr, f, rot=(0, 0, a))

    def bdoor(f, a, over=6):
        h = S['bdoor']
        key(h, max(1, f - over), rot=tuple(h.rotation_euler)); key(h, f, rot=(0, 0, -a))

    def gone(c, f):
        put(c, f, -300, 0)

    def off(o, f):
        tele(o, f, (-300, 0, 0))

    # ---- frame 1
    for o in [hd, ph, lbook, cs, hl] + S['notes'] + S['drops'] + S['sweat'] + S['hearts'] + S['leaves']:
        key(o, 1, loc=(-300, 0, 0))
    vis(towel, 1, False)
    vis(S['mombook'], 1, True); vis(S['momclosed'], 1, False)
    for c in [you, lily, mom] + moms:
        c.rest(1)
    for i, m in enumerate(moms):
        x, y, z = m.root.location
        sit(m, 1, x, y, fd=m.state[4], e=['smile', 'neutral', 'happy'][i % 3], arm_l=(1.0, -0.25), arm_r=(1.0, -0.25), head=(0.2, 0, 0))
        for k in range(30 + i * 9, NF - 40, 70):
            m.blink(k)
    key(cdl, 1, rot=(0, 0, -0.95)); key(cdr, 1, rot=(0, 0, 0.95))
    key(S['bdoor'], 1, rot=(0, 0, 0)); key(S['fdoor'], 1, rot=(0, 0, 0))

    # ---- hook: the closet sneezes
    put(lily, 1, -2.8, 5.72, e='closed', head=(-0.3, 0, 0), arm_r=(1.9, -0.55), arm_l=(1.9, -0.55))
    lily.pose(8, head=(-0.4, 0, 0))
    lily.pose(F(W(0, 'sneezed')) - 8, head=(0.35, 0, 0), torso=(0.2, 0)); lily.expr(F(W(0, 'sneezed')) - 8, 'shock')
    put(you, 1, -0.3, 2.6, fd=PI + 0.6, e='neutral')
    p, t = (-2.8, -1.6, 2.8), (-2.8, 5.4, 2.65)
    shot('hook', p, t, (-2.8, -0.2, 2.75), (-2.8, 5.4, 2.65), lens=50)
    f = s0('youjump')
    put(you, f, -0.4, 2.4, fd=-0.55, e='shock', arm_l=(0.6, 0.9), arm_r=(0.6, 0.9), head=(0, -0.35, 0))
    hop(you, f, f + 9, (-0.4, 2.4, 0), (0.0, 2.1, 0), 0.55, fd=-0.55)
    shot('youjump', (0.2, -3.4, 2.9), (-0.5, 3.0, 2.55), (0.2, -2.8, 2.85), (-0.5, 3.0, 2.55), lens=40)

    # ---- crush revealed
    f = s0('crush')
    put(lily, f, -2.8, 5.72, e='shock', arm_r=(0.3, 0.1), arm_l=(0.3, 0.1))
    doors(f + 7, 2.0, 6)
    lily.expr(f + 16, 'smile'); lily.wave(f + 18, s1('crush') - 3, 'r')
    put(you, f, -300, 0)
    for i in range(3):
        h = S['hearts'][i]; t_ = f + 16 + i * 5
        x = -2.8 + (-0.75, 0.8, -0.3)[i]
        key(h, t_ - 1, loc=(-300, 0, 0)); key(h, t_, loc=(x, 4.6, 3.2 + i * 0.2), scale=(0.5, 0.5, 0.5))
        key(h, s1('crush'), loc=(x, 4.5, 4.2 + i * 0.2), scale=(1, 1, 1))
    shot('crush', (-2.8, -3.8, 3.1), (-2.8, 5.4, 2.4), (-2.8, -2.4, 3.0), (-2.8, 5.4, 2.45), lens=46)
    f = s0('momhome')
    for h in S['hearts'][:3]:
        off(h, f)
    fh = S['fdoor']
    key(fh, f, rot=(0, 0, 0)); key(fh, f + 8, rot=(0, 0, -1.55))
    put(mom, f, HX - 1.0, 4.6, e='smile')
    go(mom, f + 6, s1('momhome'), (HX - 1.0, 4.6, 0), (HX - 0.6, 1.2, 0), amp=0.4, step=10, fd=0.0)
    vis(S['mombook'], f, False)
    shot('momhome', (HX + 0.3, -7.0, 3.9), (HX, 3.0, 2.2), (HX + 0.3, -6.4, 3.8), (HX, 2.6, 2.2), lens=34)

    # ---- hoodie
    f = s0('hoodie')
    doors(f, 2.0)
    put(lily, f, -2.0, 3.6, fd=0.75, e='happy', arm_r=(1.45, -0.3), arm_l=(1.45, -0.3))
    put(you, f, 0.0, 3.6, fd=-0.75, e='smile', head=(0, 0, 0.12))
    key(hd, f - 1, loc=(-300, 0, 0)); key(hd, f, loc=(-1.15, 2.85, 2.2), rot=(0, 0, 0.3))
    key(hd, f + 14, loc=(-1.0, 2.8, 2.45), rot=(0, 0.08, 0.3))
    you.expr(F(W(2, 'hoodie')), 'happy')
    shot('hoodie', (-0.9, -4.6, 3.3), (-1.0, 3.5, 2.3), (-0.95, -3.6, 3.2), (-1.0, 3.5, 2.35), lens=40)

    # ---- the rule
    f = s0('rule')
    off(hd, f); off(fh, f) if False else None
    put(mom, f, HX - 0.3, 1.4, e='angry', arm_r=(2.0, 0.25), arm_l=(0.3, 0.5))
    mom.talk(F(W(3, 'ONE')), F(W(3, 'visitors')), 'angry')
    mom.pose(F(W(3, 'visitors')), arm_r=(1.5, -0.55), head=(0, 0.3, 0)); mom.pose(F(W(3, 'visitors')) + 6, head=(0, -0.3, 0))
    shot('rule', (HX - 0.3, -5.0, 3.3), (HX - 0.3, 1.4, 3.05), (HX - 0.3, -3.7, 3.25), (HX - 0.3, 1.4, 3.1), lens=42)
    f = s0('ever')
    put(you, f, 0.0, 3.6, fd=0.0, e='scared', arm_l=(0.2, 0.3), arm_r=(0.2, 0.3))
    you.shiver(f + 2, s1('ever'), 0.05)
    put(lily, f, -300, 0)
    p, t = (0.0, -0.6, 3.0), (0.0, 3.6, 2.8)
    shot('ever', p, t, (0.0, 0.2, 2.95), t, lens=55)

    # ---- book club (open world)
    f = s0('club')
    fdm = -1.7
    sit(mom, f, BY + 3.6, -1.1, fd=fdm, e='happy', arm_l=(1.0, -0.25), arm_r=(1.0, -0.25))
    vis(S['mombook'], f, True)
    shot('club', (BY - 8.0, -19.0, 13.0), (BY, 3.0, 3.5), (BY - 2.0, -16.0, 6.0), (BY, 2.0, 3.4), lens=30)
    f = s0('eight')
    for i, m in enumerate(moms):
        m.expr(f + 4 + i * 3, 'happy'); m.pose(f + 4 + i * 3, head=(-0.05, 0.2 * (-1) ** i, 0))
    shot('eight', (BY - 4.2, -8.2, 4.2), (BY - 1.6, 1.0, 2.5), (BY + 3.6, -8.2, 4.2), (BY + 1.4, 1.0, 2.5), lens=36)
    f = s0('upstairs')
    doors(f, 1.6)
    put(lily, f, -2.8, 5.6, e='neutral', head=(-0.35, 0, 0), arm_l=(1.6, -0.55), arm_r=(1.6, -0.55))
    lily.pose(f + 12, head=(-0.45, 0, 0)); lily.expr(f + 12, 'shock')
    lily.pose(f + 19, head=(0.45, 0, 0), torso=(0.25, 0)); lily.expr(f + 19, 'closed')
    lily.pose(f + 34, head=(0, 0, 0), torso=(0, 0)); lily.expr(f + 34, 'shock')
    p, t = (-1.2, -1.2, 3.3), (-2.8, 5.4, 2.55)
    shot('upstairs', p, t, (-1.7, 0.0, 3.1), t, lens=46)
    shake(f + 19, (-1.5, -0.5, 3.18), t, 0.2)

    # ---- mom storms up
    f = s0('yell')
    doors(f, 0.0)
    put(lily, f, -2.8, 5.75, e='scared')
    put(you, f, 0.9, 2.2, fd=-2.6, e='shock', head=(0, 0, 0))
    bdoor(f + 6, 1.7, 6)
    put(mom, f, 0.55, 6.1, e='happy', arm_r=(2.4, 0.35))
    vis(S['mombook'], f, False)
    go(mom, f + 7, s1('yell'), (0.55, 6.1, 0), (0.6, 4.2, 0), amp=0.35, step=10, fd=-0.1)
    mom.pose(f + 8, arm_r=(2.4, 0.35)); mom.talk(F(W(6, 'yells')), s1('yell'), 'happy')
    shot('yell', (-1.4, -6.6, 4.2), (-0.6, 4.4, 2.6), (-1.2, -5.8, 4.0), (-0.6, 4.4, 2.6), lens=30)
    f = s0('closetz')
    p, t = (-2.8, -0.8, 3.0), (-2.8, 5.0, 2.6)
    shot('closetz', (-2.8, -3.4, 3.2), t, p, t, lens=46)
    shake(F(W(6, 'CLOSET')), (-2.8, -1.6, 3.07), t, 0.22)

    # ---- goalie dive
    f = s0('dive')
    put(mom, f, 0.9, 3.4, fd=-1.0, e='shock')
    hop(you, f, f + 12, (0.3, 2.4, 0), (-2.8, 4.3, 0), 1.3, fd=0.0)
    you.pose(f + 6, arm_l=(0.2, 1.7), arm_r=(0.2, 1.7), leg_l=0.4, leg_r=-0.4); you.expr(f, 'angry')
    you.pose(f + 14, arm_l=(0.1, 1.45), arm_r=(0.1, 1.45), leg_l=0, leg_r=0)
    shot('dive', (-1.7, -5.6, 3.3), (-1.8, 4.2, 2.3), (-2.4, -4.2, 3.1), (-2.5, 4.3, 2.35), lens=36)
    f = s0('why')
    put(mom, f, -0.5, 3.0, fd=-1.0, e='smirk', arm_l=(0.3, 0.55), arm_r=(0.3, 0.55), head=(0.15, 0, 0.12))
    mom.talk(f, s1('why') - 4, 'smirk')
    shot('why', (-4.0, -0.9, 3.9), (-0.5, 3.0, 3.05), (-3.6, -0.3, 3.8), (-0.5, 3.0, 3.1), lens=42)
    f = s0('uh')
    put(you, f, -2.75, 4.35, e='happy', arm_l=(-0.3, 1.5), arm_r=(-0.3, 1.5), head=(0, 0, 0.25))
    you.talk(f + 2, s1('uh') - 2, 'happy')
    shot('uh', (-1.8, -0.8, 2.9), (-2.7, 4.3, 2.5), (-2.1, -0.2, 2.85), (-2.7, 4.3, 2.55), lens=42)
    f = s0('brow')
    put(mom, f, -0.5, 3.0, fd=-0.4, e='smirk', head=(0.12, 0, -0.16))
    mom.expr(f + 10, 'angry'); mom.expr(f + 18, 'smirk'); mom.pose(f + 10, head=(0.2, 0, -0.2))
    shot('brow', (-1.4, -0.9, 3.45), (-0.5, 3.0, 3.35), (-1.0, 0.5, 3.4), (-0.5, 3.0, 3.35), lens=62)

    # ---- the phone
    f = s0('ring')
    put(you, f, -2.75, 4.35, e='shock', arm_l=(0.1, 1.45), arm_r=(0.1, 1.45))
    doors(f, 0.55, 4)
    put(lily, f, -2.8, 5.72, e='shock', arm_r=(1.7, -0.6), arm_l=(1.7, -0.6), head=(0.2, 0, 0))
    key(ph, f - 1, loc=(-300, 0, 0))
    for i in range(0, s1('ring') - f, 3):
        k_ = (i // 3) % 2
        key(ph, f + i, loc=(-1.55 + (0.09 if k_ else -0.09), 3.85, 3.55), rot=(0, 0.3 if k_ else -0.3, 0), scale=(1.15, 1.15, 1.15))
    p, t = (-2.0, -2.4, 3.3), (-2.3, 4.3, 2.9)
    shot('ring', p, t, (-2.0, -1.4, 3.3), t, lens=44)
    shake(f, p, t, 0.18)

    # ---- singing
    f = s0('sing')
    off(ph, f); doors(f, 0.0)
    put(you, f, -2.4, 3.6, e='talk', arm_l=(2.6, 0.7), arm_r=(1.4, -0.7), head=(-0.3, 0, 0.15))
    for i in range(0, s1('badly') - f, 6):
        k_ = (i // 6) % 2
        you.pose(f + i, arm_l=(2.6 if k_ else 1.2, 0.8), arm_r=(1.2 if k_ else 2.6, 0.8), torso=(0, 0.22 if k_ else -0.22), head=(-0.3, 0, 0.2 if k_ else -0.2))
        you.expr(f + i, 'talk' if k_ else 'closed')
    for i, n in enumerate(S['notes']):
        t_ = f + i * 6
        x = -2.4 + (1.0 if i % 2 else -1.0) * (0.8 + 0.12 * (i % 3))
        key(n, t_ - 1 if t_ > 1 else 1, loc=(-300, 0, 0)); key(n, t_, loc=(x, 3.2, 2.6), scale=(0.7, 0.7, 0.7))
        key(n, t_ + 30, loc=(x + (0.6 if i % 2 else -0.6), 3.0, 4.8), scale=(1.2, 1.2, 1.2))
    shot('sing', (-1.6, -4.2, 3.1), (-2.4, 3.6, 2.8), (-2.0, -3.0, 3.0), (-2.4, 3.6, 2.8), lens=38)
    f = s0('badly')
    for n in S['notes']:
        off(n, f)
    put(mom, f, -0.5, 3.0, fd=-0.2, e='closed', arm_l=(2.2, -0.35), arm_r=(2.2, -0.35), head=(0.2, 0, 0.2))
    mom.shiver(f + 3, s1('badly'), 0.05)
    shot('badly', (-0.9, -1.6, 3.4), (-0.5, 3.0, 3.2), (-0.8, -0.8, 3.35), (-0.5, 3.0, 3.2), lens=52)
    f = s0('backout')
    put(you, f, -2.7, 4.2, e='happy', arm_r=(2.8, 0.3))
    you.wave(f + 4, s1('backout') - 4, 'r')
    put(mom, f, 0.3, 3.4, fd=-0.55, e='shock', arm_l=(1.2, 0.3), arm_r=(1.2, 0.3))
    mom.move(f + 4, s1('backout') - 6, 0.55, 6.0, -0.1)
    for i in range(6, s1('backout') - f - 8, 6):
        k_ = (i // 6) % 2
        mom.pose(f + i, leg_l=0.35 if k_ else -0.35, leg_r=-0.35 if k_ else 0.35)
    bdoor(s1('backout'), 0.0, 8)
    shot('backout', (-1.4, -6.6, 4.3), (-0.8, 4.4, 2.6), (-1.3, -6.0, 4.1), (-0.8, 4.4, 2.6), lens=32)
    f = s0('sweaty')
    put(mom, f, -300, 0)
    put(you, f, -2.6, 4.3, z=-0.55, e='closed', leg_l=1.45, leg_r=1.45, arm_l=(0.2, 0.35), arm_r=(0.2, 0.35), head=(-0.2, 0, 0.2))
    for i, d in enumerate(S['sweat']):
        x = -2.6 + (-0.72, 0.72, 0.55)[i]; z = 2.9 - i * 0.2
        t_ = f + i * 4
        key(d, t_ - 1, loc=(-300, 0, 0)); key(d, t_, loc=(x, 3.7, z)); key(d, s1('sweaty'), loc=(x, 3.7, z - 0.8))
    shot('sweaty', (-2.6, -1.6, 2.7), (-2.6, 4.2, 2.0), (-2.6, -0.4, 2.55), (-2.6, 4.2, 2.0), lens=44)

    # ---- window
    f = s0('window')
    for d in S['sweat']:
        off(d, f)
    doors(f, 2.0)
    put(you, f, 2.0, 3.2, fd=-0.75, e='neutral', arm_r=(0.2, 0.1), arm_l=(1.7, 0.9))
    put(lily, f, 0.3, 3.0, fd=0.8, e='scared', arm_l=(0.3, 0.3), arm_r=(0.3, 0.3))
    you.talk(F(W(15, 'window')), F(W(15, 'whisper')) + 6, 'neutral')
    shot('window', (-0.6, -4.8, 3.6), (1.8, 3.8, 2.6), (-0.3, -4.0, 3.5), (1.9, 3.8, 2.65), lens=36)
    f = s0('second')
    put(you, f, -300, 0); put(lily, f, -300, 0)
    shot('second', (BY - 3.0, 5.3, 10.5), (BY - 0.5, -0.5, 0.5), (BY - 2.4, 4.6, 9.4), (BY + 0.8, -2.0, 0.5), lens=28)

    # ---- roof
    f = s0('roof')
    put(you, f, BY - 3.4, 6.5, z=3.75, e='scared', leg_l=1.4, leg_r=1.4, arm_l=(1.3, 0.2), arm_r=(1.3, 0.2), torso=(0.35, 0))
    put(lily, f, BY - 1.6, 6.5, z=3.75, e='shock', leg_l=1.4, leg_r=1.4, arm_l=(1.3, 0.2), arm_r=(1.3, 0.2), torso=(0.35, 0))
    you.move(f + 2, s1('roof'), BY - 2.4, 6.4); lily.move(f + 2, s1('roof'), BY - 0.4, 6.4)
    for i in range(0, s1('roof') - f, 7):
        k_ = (i // 7) % 2
        for c in (you, lily):
            c.pose(f + i, arm_l=(1.6 if k_ else 1.0, 0.2), arm_r=(1.0 if k_ else 1.6, 0.2))
    mn = [o for o in bpy.data.objects if o.name.startswith(('moon', 'crater'))]
    base = {o.name: tuple(o.location) for o in mn}
    for o in mn:
        x, y, z = base[o.name]
        sc_ = tuple(o.scale)
        tele(o, f, (BY - 3.2 + (x - BY - 7.5) * 0.75, 14.0 + (y - 48) * 0.75, 17.0 + (z - 24) * 0.75), None, tuple(v * 0.75 for v in sc_))
        tele(o, s1('roof') + 1, base[o.name], None, sc_)
    shot('roof', (BY - 4.5, -13.0, 2.0), (BY - 1.6, 8.0, 9.0), (BY - 3.6, -11.5, 2.4), (BY - 1.2, 8.0, 8.8), lens=32)
    f = s0('tree')
    put(you, f, BY - 0.2, 6.2, z=4.35, fd=PI / 2 - 0.35, e='scared', arm_l=(0.3, 0.5), arm_r=(0.3, 0.5), head=(0.25, 0, 0))
    put(lily, f, BY + 1.2, 6.2, z=4.35, fd=PI / 2 - 0.25, e='smile')
    you.shiver(f + 4, s1('tree'), 0.05)
    shot('tree', (BY - 1.5, -8.5, 7.6), (BY + 2.0, 6.0, 5.4), (BY - 0.4, -6.4, 7.2), (BY + 2.0, 6.0, 5.4), lens=42)

    # ---- jumps
    f = s0('jump1')
    put(you, f, BY - 1.2, 6.6, z=4.35, e='shock', head=(0.3, 0, 0))
    put(lily, f, BY + 0.2, 6.0, z=4.35, e='happy', leg_l=0.5, leg_r=0.5)
    n = F(W(18, 'PERFECT')) - f
    hop(lily, f + 5, f + max(14, n), (BY + 0.2, 6.0, 4.35), (BY - 5.3, -3.4, 0.0), 2.6, fd=0.0)
    lily.pose(f + 8, arm_l=(2.6, 0.6), arm_r=(2.6, 0.6))
    lily.pose(f + max(14, n) + 3, arm_l=(2.9, 0.45), arm_r=(2.9, 0.45), leg_l=0, leg_r=0)
    shot('jump1', (BY - 6.5, -16.0, 4.5), (BY - 1.6, 2.0, 3.2), (BY - 6.2, -13.5, 3.8), (BY - 3.4, -0.5, 2.5), lens=34)
    f = s0('bow')
    put(lily, f, BY - 5.3, -3.4, fd=0.0, e='happy', arm_l=(0.4, 1.3), arm_r=(0.4, 1.3))
    lily.pose(f + 9, torso=(0.75, 0), head=(0.2, 0, 0), arm_l=(-0.4, 1.3), arm_r=(-0.4, 1.3)); lily.expr(f + 9, 'closed')
    lily.pose(f + 22, torso=(0, 0), head=(0, 0, 0)); lily.expr(f + 22, 'smirk')
    shot('bow', (BY - 5.0, -10.6, 2.8), (BY - 5.2, -3.4, 2.2), (BY - 5.1, -9.6, 2.75), (BY - 5.2, -3.4, 2.2), lens=44)

    f = s0('jump2')
    put(lily, f, -300, 0)
    put(you, f, BY + 0.6, 6.0, z=4.35, e='scared', leg_l=0.5, leg_r=0.5, arm_l=(2.7, 0.6), arm_r=(2.7, 0.6))
    b1, b2 = F(W(20, 'Branch')), F(W(20, 'Branch', 1))
    hop(you, f + 6, b1, (BY + 0.6, 6.0, 4.35), (BY + 4.2, 4.7, 3.2), 1.6)
    hop(you, b1, b2, (BY + 4.2, 4.7, 3.2), (BY + 3.4, 2.4, 3.0), 1.0)
    hop(you, b2, F(W(20, 'SPLASH')), (BY + 3.4, 2.4, 3.0), (BY + 2.3, -3.6, 0.25), 2.0)
    for k, (bf, at) in enumerate(((b1, (BY + 4.2, 4.0, 4.2)), (b2, (BY + 3.6, 1.8, 3.9)))):
        for i in range(7):
            o = S['leaves'][k * 7 + i]; r = random.Random(k * 7 + i)
            key(o, bf - 1, loc=(-300, 0, 0)); key(o, bf, loc=at, rot=(r.random() * 3, r.random() * 3, 0))
            key(o, bf + 16, loc=(at[0] + r.uniform(-1.6, 1.6), at[1] - r.uniform(0, 1), at[2] + r.uniform(-1.6, 1.0)), rot=(r.random() * 6, r.random() * 6, 1))
            key(o, bf + 17, loc=(-300, 0, 0))
    for i in range(0, F(W(20, 'SPLASH')) - f - 6, 5):
        k_ = (i // 5) % 2
        you.pose(f + 6 + i, arm_l=(2.9 if k_ else 1.2, 1.0), arm_r=(1.2 if k_ else 2.9, 1.0), leg_l=0.9 if k_ else -0.3, leg_r=-0.3 if k_ else 0.9)
    shot('jump2', (BY - 3.0, -15.0, 6.0), (BY + 3.0, 2.0, 3.8), (BY - 2.0, -14.0, 5.0), (BY + 2.8, 0.0, 3.0), lens=36)
    f = s0('splash')
    sit(you, f, BY + 2.3, -3.6, fd=0.15, e='shock', z=0.25, arm_l=(2.5, 1.0), arm_r=(2.5, 1.0))
    for i, d in enumerate(S['drops']):
        r = random.Random(100 + i); a = r.uniform(0, 2 * PI); rad = r.uniform(0.7, 2.8)
        key(d, f - 1, loc=(-300, 0, 0)); key(d, f, loc=(BY + 2.3, -3.6, 1.5), scale=(1, 1, 1))
        key(d, f + 8, loc=(BY + 2.3 + rad * 0.65 * math.cos(a), -3.6 + rad * 0.65 * math.sin(a), 2.4 + r.uniform(0, 2.4)))
        key(d, f + 20, loc=(BY + 2.3 + rad * math.cos(a), -3.6 + rad * math.sin(a), 0.2))
        key(d, f + 21, loc=(-300, 0, 0))
    p, t = (BY + 2.0, -10.6, 3.6), (BY + 2.3, -3.6, 2.2)
    shot('splash', p, t, lens=38)
    shake(f, p, t, 0.35)

    f = s0('bath')
    you.expr(f, 'sad'); you.pose(f, arm_l=(0.7, 0.3), arm_r=(0.7, 0.3))
    for i, m in enumerate(moms):
        m.expr(f, 'shock')
    mom.expr(f, 'shock')
    sit(mom, f, BY + 3.6, -1.1, fd=fdm + 1.2, e='shock', arm_l=(1.0, -0.25), arm_r=(1.0, -0.25))
    vis(S['mombook'], f, True)
    shot('bath', (BY + 0.5, -15.5, 6.5), (BY + 1.0, 0.0, 2.4), (BY + 1.0, -13.5, 5.6), (BY + 1.4, -1.0, 2.3), lens=34)
    f = s0('stare')
    for i, m in enumerate(moms):
        m.pose(f + i * 2, head=(0.05, -0.45 if m.root.location[0] < BY + 2.3 else 0.3, 0))
    shot('stare', (BY + 4.6, -8.0, 3.9), (BY - 1.8, 1.6, 2.6), (BY + 3.0, -8.4, 3.8), (BY - 0.6, 1.6, 2.6), lens=40)
    f = s0('close')
    put(you, f, -300, 0)
    sit(mom, f, BY + 3.6, -1.1, fd=-0.5, e='angry', arm_l=(1.0, -0.25), arm_r=(1.0, -0.25), head=(0.15, 0, 0))
    snapf = F(W(22, 'closes'))
    vis(S['mombook'], snapf, False); vis(S['momclosed'], snapf, True)
    p, t = (BY + 2.4, -5.4, 3.2), (BY + 3.6, -1.1, 2.75)
    shot('close', p, t, (BY + 2.6, -4.8, 3.15), t, lens=46)
    shake(snapf, (BY + 2.5, -5.1, 3.17), t, 0.16, 7)

    # ---- Lily saves the day
    f = s0('steps')
    put(lily, f, BY - 5.3, -3.4, fd=0.0, e='smile')
    go(lily, f + 6, s1('steps') - 6, (BY - 5.3, -3.4, 0), (BY - 1.9, -3.3, 0), amp=0.4, step=10, fd=0.0)
    key(hl, f - 1, loc=(-300, 0, 0)); key(hl, f, loc=(BY - 5.3, -3.7, 3.48))
    key(hl, f + 6, loc=(BY - 5.3, -3.7, 3.48)); key(hl, s1('steps') - 6, loc=(BY - 1.9, -3.6, 3.48))
    lx, ly = BY - 1.9, -3.3
    key(lbook, f - 1, loc=(-300, 0, 0)); key(lbook, f, loc=(BY - 5.3, -4.25, 2.0))
    key(lbook, f + 6, loc=(BY - 5.3, -4.25, 2.0)); key(lbook, s1('steps') - 6, loc=(lx, ly - 0.85, 2.0))
    lily.pose(s1('steps') - 3, arm_l=(1.35, -0.55), arm_r=(1.35, -0.55))
    shot('steps', (BY - 5.0, -11.0, 3.8), (BY - 4.2, -3.3, 2.2), (BY - 2.6, -9.6, 3.4), (BY - 2.2, -3.3, 2.3), lens=40)
    f = s0('sorry')
    put(lily, f, lx, ly, fd=0.0, e='happy', arm_l=(1.35, -0.55), arm_r=(1.35, -0.55), head=(0, 0, 0.12))
    lily.talk(f, s1('sorry') - 6, 'happy')
    tele(lbook, f, (lx, ly - 0.85, 2.05)); tele(hl, f, (lx, ly - 0.3, 3.48))
    shot('sorry', (lx, -8.6, 3.0), (lx, ly, 2.55), (lx, -7.6, 2.95), (lx, ly, 2.6), lens=46)
    f = s0('lights')
    put(you, f, -300, 0)
    put(mom, f, BY + 3.0, -1.4, fd=-0.55, e='happy', arm_l=(2.7, 0.55), arm_r=(2.7, 0.55))
    vis(S['momclosed'], f, False)
    mom.talk(F(W(25, 'Somebody')), s1('lights') - 4, 'happy')
    for i in range(0, s1('lights') - f - 4, 8):
        k_ = (i // 8) % 2
        mom.pose(f + i, torso=(0, 0.12 if k_ else -0.12), arm_l=(2.7, 0.75 if k_ else 0.4), arm_r=(2.7, 0.4 if k_ else 0.75))
    for i, h in enumerate(S['hearts']):
        t_ = f + 3 + i * 4
        x = BY + 3.0 + (1.0 if i % 2 else -1.0) * (0.9 + 0.15 * (i % 3))
        key(h, t_ - 1, loc=(-300, 0, 0)); key(h, t_, loc=(x, -1.8, 3.2), scale=(0.6, 0.6, 0.6))
        key(h, s1('lights'), loc=(x, -1.8, 4.6 + i * 0.15), scale=(1.1, 1.1, 1.1))
    shot('lights', (BY + 1.2, -7.6, 3.4), (BY + 3.0, -1.4, 3.2), (BY + 1.5, -6.8, 3.35), (BY + 3.0, -1.4, 3.25), lens=40)
    f = s0('cake')
    for h in S['hearts']:
        off(h, f)
    tele(lbook, f, (-300, 0, 0))
    put(lily, f, lx, ly, fd=0.0, e='happy', arm_l=(1.3, -0.45), arm_r=(1.3, -0.45))
    tele(cs, f, (lx, ly - 0.95, 1.85))
    put(mom, f, BY + 3.0, -1.4, fd=-0.55, e='smile')
    shot('cake', (lx + 0.3, -8.0, 3.4), (lx, ly, 2.4), (lx + 0.2, -7.0, 3.25), (lx, ly, 2.45), lens=46)
    f = s0('towel')
    vis(towel, f, True)
    put(you, f, BY + 0.2, -6.0, fd=0.0, e='sad', head=(0.3, 0, 0), arm_l=(0.5, -0.15), arm_r=(0.5, -0.15))
    put(mom, f, BY + 3.6, -1.1, fd=-0.6, e='smile')
    you.shiver(f + 2, s1('towel'), 0.04)
    shot('towel', (BY + 0.2, -10.9, 3.1), (BY + 0.2, -6.0, 2.3), (BY + 0.2, -9.9, 3.0), (BY + 0.2, -6.0, 2.4), lens=46)
    f = s0('lean')
    put(mom, f, BY + 1.5, -6.0, fd=-1.2, e='smirk')
    mom.pose(f + 16, torso=(0.32, 0), head=(-0.15, 0.3, 0))
    put(you, f, BY + 0.0, -6.0, fd=0.45, e='scared', head=(0, 0, 0))
    put(lily, f, -300, 0); tele(cs, f, (-300, 0, 0)); tele(hl, f, (-300, 0, 0))
    mom.talk(F(W(27, 'whispers')), s1('lean') - 2, 'smirk')
    shot('lean', (BY + 0.7, -13.1, 3.5), (BY + 0.7, -6.0, 2.6), (BY + 0.7, -11.5, 3.3), (BY + 0.7, -6.0, 2.7), lens=44)
    f = s0('whisper')
    put(mom, f, BY + 1.5, -6.0, fd=-0.55, e='smirk', torso=(0.2, 0), head=(0.05, 0, -0.12))
    mom.talk(f, F(W(28, 'SHOES')) - 2, 'smirk')
    mom.pose(F(W(28, 'SHOES')), head=(0.12, 0, -0.2), arm_r=(1.9, -0.5))
    put(you, f, -300, 0)
    shot('whisper', (BY - 0.1, -9.5, 3.3), (BY + 1.4, -6.05, 3.2), (BY + 0.4, -8.5, 3.3), (BY + 1.4, -6.05, 3.2), lens=55)

    # ---- the shoes
    f = s0('shoes')
    put(mom, f, -300, 0)
    key(fh, f, rot=(0, 0, 0))
    shot('shoes', (HX - 0.2, -5.4, 4.6), (HX + 0.6, 3.0, 1.3), (HX + 1.0, -1.6, 2.6), (HX + 1.4, 2.8, 0.45), lens=44)
    f = s0('allnight')
    put(you, f, BY + 0.0, -6.0, fd=0.0, e='shock', arm_r=(2.3, -0.55), arm_l=(0.3, 0.2), head=(0.1, 0, 0))
    you.expr(f + 10, 'closed')
    put(lily, f, BY - 1.9, -5.9, fd=0.15, e='closed', head=(0.2, 0, 0.18), arm_l=(1.5, -0.55), arm_r=(1.5, -0.55))
    lily.expr(f + 14, 'happy')
    put(mom, f, BY + 1.9, -5.9, fd=-0.2, e='smirk', arm_l=(0.3, 0.55), arm_r=(0.3, 0.55))
    mom.expr(f + 12, 'closed'); mom.expr(f + 20, 'happy')
    for i, m in enumerate(moms):
        m.expr(f + 2 + i * 2, 'happy')
    shot('allnight', (BY + 0.0, -15.0, 3.6), (BY + 0.0, -6.0, 2.5), (BY - 1.5, -21.0, 8.5), (BY + 0.5, 0.0, 3.4), lens=40)
    finalize()


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'cuts'
    if mode == 'cuts':
        json.dump(CUTS, open(os.path.join(HERE, 'cuts.json'), 'w'))
        for n, t in CUTS:
            print(f'{n:8s} {t:6.2f} f{s0(n)}-{s1(n)}')
        print('NF', NF)
        sys.exit()
    S = build(); stage(S)
    if mode == 'render':
        bpy.context.scene.render.use_overwrite = False
        bpy.context.scene.render.use_placeholder = False
        render(os.path.join(HERE, 'frames'), int(sys.argv[2]), int(sys.argv[3]))
    else:
        out = os.path.join(HERE, 'stills'); os.makedirs(out, exist_ok=True)
        if mode == 'mids':
            names = sys.argv[2].split(',') if len(sys.argv) > 2 else NAMES
            frames = [(n, int(s0(n) + (s1(n) - s0(n)) * float(os.environ.get('AT', '0.6')))) for n in names]
        else:
            frames = [(str(f), int(f)) for f in sys.argv[2].split(',')]
        sc = bpy.context.scene
        if os.environ.get('FAST'):
            sc.cycles.samples = 2; sc.render.resolution_percentage = 50
        for n, f in frames:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(out, f'{n}.png')
            bpy.ops.render.render(write_still=True)
            print('STILL', n, f, flush=True)
