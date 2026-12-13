"""Story 6 (clips3): Don't Turn Around. Romantic thriller, blocky 3D, Cycles.
Run: python3 s06.py cuts | mids [NAMES] | still F,F,... | render F0 F1"""
import json, math, os, random, sys
sys.path.insert(0, '/home/claude/stories/kit')
from kit import *
from PIL import Image, ImageDraw, ImageFont
import bmesh
import kit as _kit

_PRIM = {}


def _prim(kind, r, h=0.0, verts=24):
    k = (kind, r, h, verts)
    if k not in _PRIM:
        bm = bmesh.new()
        if kind == 's':
            bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=r)
        else:
            bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=h)
        me = bpy.data.meshes.new(kind); bm.to_mesh(me); bm.free()
        me.shade_smooth()
        if kind == 'c':
            me.set_sharp_from_angle(angle=0.6)
        _PRIM[k] = me
    return _PRIM[k]


def _obj(name, proto, m, parent, loc):
    me = proto.copy()
    if m is not None:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    o.location = loc
    return o


def sphere(name, r, loc=(0, 0, 0), m=None, parent=None, scale=(1, 1, 1)):
    o = _obj(name, _prim('s', r), m, parent, loc); o.scale = scale
    return o


def cyl(name, r, h, loc=(0, 0, 0), m=None, parent=None, rot=(0, 0, 0), verts=24):
    o = _obj(name, _prim('c', r, h, verts), m, parent, loc); o.rotation_euler = rot
    return o


_kit.sphere, _kit.cyl = sphere, cyl

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
DUR = TM['duration']
NF = int(math.ceil(DUR * FPS))
PI = math.pi
FONT_B = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
EX = 100.0      # exterior street centre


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
    ('hook', 0.0), ('dont', W(0, "DON'T")), ('alone', L(1)), ('never', W(1, 'Mia')),
    ('shadow', L(2)), ('man', W(2, 'man')), ('behind', W(2, 'RIGHT')), ('silent', L(3)), ('breath', L(4)),
    ('note', W(4, 'holding')), ('pages', L(5)), ('buzz1', L(6)), ('bus', W(6, 'from')), ('step', L(7)),
    ('another', W(7, 'Then')), ('stare', L(8)), ('earth', W(8, 'interesting')), ('buzz2', L(9)),
    ('where', W(9, 'Wait')), ('menu', L(10)), ('mia', W(10, "It's")), ('count', L(11)), ('flip', L(12)),
    ('door', W(12, 'sprint')), ('stop', L(13)), ('street', L(14)), ('bench', W(14, 'over')), ('manbench', L(15)),
    ('coat', L(16)), ('yank', L(17)), ('inch', L(18)), ('breathe', W(18, 'She')), ('already', L(19)),
    ('boots', L(20)), ('loom', L(21)), ('thisis', L(22)), ('lifts', L(23)), ('gasp', W(23, 'gasps')),
    ('left', L(24)), ('six', W(24, "I've")), ('nice', L(25)), ('wind', L(26)), ('her', W(26, 'Right')),
    ('pages2', L(27)), ('move', L(28)), ('bag', L(29)), ('same', L(30)), ('name', W(30, 'YOUR')),
    ('blush', L(31)), ('wins', L(32))]
C = dict(CUTS)
NAMES = [n for n, _ in CUTS]


def F(t):
    return int(round(t * FPS)) + 1


def s0(k):
    return 1 if k == NAMES[0] else F(C[k])


def s1(k):
    i = NAMES.index(k)
    return NF if i == len(NAMES) - 1 else F(CUTS[i + 1][1]) - 1


# ------------------------------------------------------------------ keyframe helpers
def vis(o, f, on):
    for oo in [o] + list(o.children_recursive):
        if oo.type == 'MESH':
            oo.hide_render = not on; oo.keyframe_insert('hide_render', frame=f)


def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None:
        o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None:
        o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None:
        o.scale = scale; o.keyframe_insert('scale', frame=f)


def tele(o, f, loc=None, rot=None, scale=None):
    if f > 1:
        key(o, f - 1, loc=tuple(o.location) if loc is not None else None,
            rot=tuple(o.rotation_euler) if rot is not None else None,
            scale=tuple(o.scale) if scale is not None else None)
    key(o, f, loc, rot, scale)


def snap(c, f, **kw):
    for o in (c.sh_l, c.sh_r, c.leg_l, c.leg_r, c.head, c.torso):
        lf, lv = c.last_pose.get(o.name, (1, (0.0, 0.0, 0.0)))
        if lf < f - 1:
            o.rotation_euler = lv; o.keyframe_insert('rotation_euler', frame=f - 1)
            c.last_pose[o.name] = (f - 1, lv)
    full = dict(arm_l=(0, 0.06), arm_r=(0, 0.06), leg_l=0, leg_r=0, head=(0, 0, 0), torso=(0, 0))
    full.update(kw)
    c.pose(f, **full)


def put(c, f, x, y, z=0.0, fd=0.0, e=None, **pose):
    c.place(f, x, y, fd, z=z, rx=0.0)
    snap(c, f, **pose)
    if e:
        c.expr(f, e)


def sit(c, f, x, y, fd=0.0, e=None, z=-0.35, **pose):
    d = dict(leg_l=1.5, leg_r=1.5, arm_l=(0.7, 0.05), arm_r=(0.7, 0.05))
    d.update(pose)
    put(c, f, x, y, z=z, fd=fd, e=e, **d)


def heading(p0, p1):
    return math.atan2(-(p1[0] - p0[0]), (p1[1] - p0[1])) + PI


def go(c, f0, f1, p0, p1, run=False, amp=0.5, step=8, fd=None):
    fd = heading(p0, p1) if fd is None else fd
    c.place(f0, p0[0], p0[1], fd, z=p0[2], rx=0.0)
    n = max(1, f1 - f0)
    for i in range(1, n + 1):
        u = i / n
        st = [p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, p0[2] + (p1[2] - p0[2]) * u, 0.0, fd]
        c._key_state(f0 + i, st); c.state = st
    a = amp * (1.6 if run else 1.0)
    f, ph = f0, PI / 2
    while f <= f1:
        s = math.sin(ph)
        c.pose(f, arm_l=(-a * s * 0.9, 0.06), arm_r=(a * s * 0.9, 0.06), leg_l=a * s, leg_r=-a * s,
               torso=((0.18 if run else 0.04), 0))
        f += step // 2; ph += PI / 2


def hop(c, f0, f1, p0, p1, height, fd=0.0):
    c.place(f0, p0[0], p0[1], fd, z=p0[2], rx=0.0)
    n = max(1, f1 - f0)
    for i in range(1, n + 1):
        u = i / n
        st = [p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u,
              p0[2] + (p1[2] - p0[2]) * u + height * 4 * u * (1 - u), 0.0, fd]
        c._key_state(f0 + i, st); c.state = st


# ------------------------------------------------------------------ textures
def font(s):
    return ImageFont.truetype(FONT_B, s)


def heart_2d(d, x, y, r, col):
    d.ellipse((x - r, y - r, x, y), fill=col); d.ellipse((x, y - r, x + r, y), fill=col)
    d.polygon([(x - r * 0.96, y - r * 0.3), (x + r * 0.96, y - r * 0.3), (x, y + r * 0.95)], fill=col)


def tex_page(name, word, seed, ink='#c2185b', n=1):
    p = f'{TEX}/{name}.png'
    im = Image.new('RGBA', (512, 700), '#fffdf4'); d = ImageDraw.Draw(im)
    for y in range(90, 700, 62):
        d.line((0, y, 512, y), fill='#b9d3ee', width=3)
    d.line((60, 0, 60, 700), fill='#f0a0a0', width=3)
    r = random.Random(seed)
    for row in range(5):
        x = r.randint(80, 130) + (row % 2) * 60; y = 50 + row * 130
        d.text((x, y), word, font=font(r.randint(78, 92)), fill=ink)
        heart_2d(d, x + d.textlength(word, font=font(88)) + 60, y + 60, 30, '#e83e6b')
    im.save(p)
    return p


def tex_sign(name, text, bg, fg, w=512, h=160, size=100):
    p = f'{TEX}/{name}.png'
    im = Image.new('RGBA', (w, h), bg); d = ImageDraw.Draw(im)
    d.rectangle((8, 8, w - 9, h - 9), outline=fg, width=8)
    f = font(size); tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, (h - size * 1.45) / 2 + size * 0.1), text, font=f, fill=fg)
    im.save(p)
    return p


def decal(name, w, h, loc, tex, parent=None, emit=0.25, rz=0.0):
    m = mat('#ffffff', 0.7, tex, emit=emit, alpha_tex=True, key=('decal', name))
    o = plane(name, w, h, loc, m, parent)
    o.rotation_euler = (0, 0, rz)
    return o


def open_book(name, word, cover, ink, seed):
    """Open notebook facing -Y, 2.0 wide x 1.3 tall, centred on its empty."""
    e = empty(name, (-300, 0, 0))
    box(name + '_cov', (2.1, 0.1, 1.4), (0, 0.06, 0), mat(cover, 0.6), 0.04, e)
    for i, x in enumerate((-0.5, 0.5)):
        decal(f'{name}_p{i}', 0.95, 1.26, (x, -0.02, 0), tex_page(f'{name}{i}', word, seed + i, ink), e, emit=0.22)
    box(name + '_spine', (0.05, 0.06, 1.3), (0, -0.02, 0), mat('#999999', 0.7), 0.01, e)
    return e


def closed_book(name, cover, label):
    e = empty(name, (-300, 0, 0))
    box(name + '_cov', (0.95, 0.2, 1.2), (0, 0, 0), mat(cover, 0.55), 0.05, e)
    box(name + '_pg', (0.9, 0.14, 0.08), (0, 0, -0.62), mat('#fffdf4', 0.8), 0.01, e)
    decal(name + '_lab', 0.8, 0.34, (0, -0.11, 0.18), tex_sign(name + '_l', label, '#fffdf4', '#c2185b', 384, 160, 96), e)
    return e


def heart3d(name, s=0.3):
    e = empty(name, (-300, 0, 0))
    m = mat('#ff3d6e', 0.4, emit=0.9, key=('heart3d',))
    sphere(name + 'a', s * 0.62, (-s * 0.45, 0, s * 0.35), m, e)
    sphere(name + 'b', s * 0.62, (s * 0.45, 0, s * 0.35), m, e)
    box(name + 'c', (s * 0.95, s * 0.8, s * 0.95), (0, 0, -s * 0.05), m, 0.08, e, rot=(0, PI / 4, 0))
    return e


# ------------------------------------------------------------------ cafe
def cup(x, y, z, col='#ffffff', s=1.0):
    cyl('cup', 0.2 * s, 0.36 * s, (x, y, z + 0.18 * s), mat(col, 0.3))
    cyl('coffee', 0.17 * s, 0.02, (x, y, z + 0.36 * s), mat('#4a2712', 0.2))
    cyl('saucer', 0.34 * s, 0.04, (x, y, z + 0.02), mat('#e8e4dc', 0.3))


def table(x, y, top=1.75):
    cyl('ttop', 1.05, 0.14, (x, y, top), mat('#a8673a', 0.45))
    cyl('tleg', 0.12, top, (x, y, top / 2), mat('#3b3b42', 0.4, metal=0.6))
    cyl('tfoot', 0.6, 0.1, (x, y, 0.05), mat('#3b3b42', 0.4, metal=0.6))


def chair(x, y, col='#2f7d77'):
    e = empty('chair', (x, y, 0))
    m = mat(col, 0.5); leg = mat('#3b3b42', 0.4)
    box('seat', (1.15, 1.0, 0.14), (0, 0, 0.82), m, 0.05, e)
    box('back', (1.15, 0.14, 1.3), (0, 0.55, 1.55), m, 0.06, e)
    for sx in (-0.48, 0.48):
        for sy in (-0.4, 0.45):
            box('cleg', (0.1, 0.1, 0.8), (sx, sy, 0.4), leg, 0.02, e)
    return e


def plant(x, y, s=1.0):
    cyl('pot', 0.45 * s, 0.8 * s, (x, y, 0.4 * s), mat('#c56a45', 0.7))
    lf = mat('#3b9b52', 0.8)
    for dx, dy, dz, r in ((0, 0, 1.3, 0.6), (-0.4, 0, 1.0, 0.4), (0.4, 0.1, 1.05, 0.42), (0.05, -0.1, 1.85, 0.38)):
        sphere('leaf', r * s, (x + dx * s, y + dy * s, dz * s), lf)


def cafe(sc):
    wall = mat('#e9b78c', 0.85, tex_stripes('cafe_wall', '#e9b78c', '#e2a97c', 10), scale=0.22)
    floor = mat('#9a6a42', 0.55, tex_planks('cafe_floor', '#9a6a42', 7, 4), scale=0.28)
    box('floor', (19, 21, 0.2), (0, -3, -0.1), floor, 0)
    box('wall_back', (19, 0.3, 8.4), (0, 7.3, 4.2), wall, 0)
    box('wall_l', (0.3, 21, 8.4), (-9.3, -3, 4.2), wall, 0)
    box('wall_r', (0.3, 21, 8.4), (9.3, -3, 4.2), wall, 0)
    box('wall_f', (19, 0.3, 8.4), (0, -13.4, 4.2), wall, 0)
    box('ceil', (19, 21, 0.2), (0, -3, 8.4), mat('#f4ead9', 0.9), 0)
    wood = mat('#6e4326', 0.5)
    box('wainscot', (18.6, 0.12, 1.5), (0, 7.1, 0.75), wood, 0.03)
    for x in (-9.08, 9.08):
        box('wains_s', (0.12, 20.6, 1.5), (x, -3, 0.75), wood, 0.03)
    # big window with a little street outside
    box('sky_pane', (6.6, 0.05, 3.6), (1.6, 7.12, 3.9), mat('#a9dcff', 0.3, emit=1.0, key=('cafesky',)), 0)
    for i, (x, h, col) in enumerate([(-0.8, 1.7, '#e8a0a0'), (0.7, 2.4, '#f2d98a'), (2.3, 1.5, '#b9a4e0'), (3.9, 2.1, '#9fd0b0')]):
        box('ob', (1.4, 0.04, h), (x, 7.07, 2.1 + h / 2), mat(col, 0.8, emit=0.4, key=('ob', i)), 0)
        for wz in range(int(h / 0.6)):
            box('ow', (0.35, 0.02, 0.3), (x, 7.04, 2.45 + wz * 0.6), mat('#fff3c4', 0.5, emit=1.2, key=('oww',)), 0)
    white = mat('#fff8ee', 0.5)
    for x, z, w, h in ((1.6, 5.75, 6.9, 0.18), (1.6, 2.05, 6.9, 0.24), (-1.75, 3.9, 0.18, 3.8), (4.95, 3.9, 0.18, 3.8), (1.6, 3.9, 0.1, 3.7)):
        box('wframe', (w, 0.25, h), (x, 7.0, z), white, 0.03)
    for i in range(9):
        box('awn', (0.76, 0.5, 0.55), (-1.45 + i * 0.77, 6.85, 6.15), mat('#d9534f' if i % 2 else '#fff3e6', 0.7), 0.08)
    decal('cafesign', 3.4, 1.06, (1.6, 7.08, 7.1), tex_sign('cafe_s', 'CAFE', '#2f4f4a', '#ffe9b0'))
    # counter, machine, shelves
    box('counter', (4.6, 1.4, 2.0), (-6.3, 5.6, 1.0), mat('#7a4a2b', 0.6), 0.08)
    box('ctop', (4.9, 1.6, 0.16), (-6.3, 5.55, 2.08), mat('#efe6d8', 0.25), 0.04)
    box('machine', (1.4, 0.9, 1.2), (-7.4, 5.7, 2.75), mat('#c0392b', 0.25, metal=0.4), 0.15)
    box('mpanel', (1.0, 0.05, 0.3), (-7.4, 5.22, 3.0), mat('#d9dde2', 0.2, metal=0.9), 0.02)
    for i in range(3):
        cyl('jar', 0.22, 0.6, (-5.9 + i * 0.6, 5.4, 2.46), mat(['#d8a15a', '#8a5a34', '#f0e0c0'][i], 0.25))
    rnd = random.Random(2)
    for z in (4.1, 5.3, 6.5):
        box('shelf', (4.6, 0.55, 0.12), (-6.3, 6.95, z), wood, 0.02)
        x = -8.3
        while x < -4.3:
            h = rnd.uniform(0.35, 0.75)
            cyl('sj', rnd.uniform(0.14, 0.24), h, (x, 6.95, z + 0.06 + h / 2), mat(['#e07a5f', '#81b29a', '#f2cc8f', '#6d8fd6'][rnd.randrange(4)], 0.35))
            x += rnd.uniform(0.45, 0.7)
    # framed pictures
    for i, (x, z, col) in enumerate([(6.6, 4.9, '#6d8fd6'), (8.0, 3.6, '#81b29a'), (7.9, 5.9, '#f2cc8f')]):
        box('fr', (1.2, 0.1, 1.0), (x, 7.08, z), wood, 0.04)
        box('art', (0.95, 0.05, 0.75), (x, 7.0, z), mat(col, 0.8), 0)
        sphere('artdot', 0.18, (x + 0.15, 6.97, z + 0.08), mat('#fff3e6', 0.8), scale=(1, 0.2, 1))
    for i, y in enumerate((-9, -4, 1.5)):
        box('lfr', (0.1, 1.8, 1.4), (-9.1, y, 4.4), wood, 0.04)
        box('lart', (0.06, 1.5, 1.1), (-9.04, y, 4.4), mat(['#d98ba0', '#7fb3c8', '#c9b458'][i], 0.8), 0)
    # pendant lamps
    for x, y in ((-5.0, 3.2), (0.0, 3.6), (5.2, 2.6), (-3.5, -4), (4, -5)):
        cyl('cord', 0.03, 1.8, (x, y, 7.5), mat('#222228', 0.5))
        sphere('shade', 0.5, (x, y, 6.55), mat('#2f4f4a', 0.4), scale=(1, 1, 0.7))
        sphere('bulb', 0.24, (x, y, 6.25), mat('#ffdf9e', 0.3, emit=7.0, key=('bulb',)))
    # tables and plants
    table(0.0, -1.55); table(-5.2, 2.2); table(5.6, 3.6); table(-5.4, -5.0); table(5.4, -5.6)
    chair(-5.2, 3.3, '#b5533c'); chair(5.6, 4.7, '#b5533c'); chair(-5.4, -3.9); chair(5.4, -4.5)
    plant(-8.2, 1.0, 1.2); plant(8.1, 5.9, 1.2); plant(8.2, -7.0, 1.1); plant(-8.0, -8.5, 1.1)
    cup(5.3, 3.4, 1.82, '#f2a1c2'); cup(-5.0, -5.1, 1.82, '#81b29a')
    box('rug', (6.5, 5.0, 0.04), (0, -0.8, 0.02), mat('#b5533c', 0.95, tex_polka('rug_s06', '#b5533c', '#c96a50', 9, 0.18), scale=0.25), 0.01)


# ------------------------------------------------------------------ street
def shop(x, y, w, h, col, roof, side, sign=None, i=0):
    """Building beside the street; side = -1 left, +1 right; facade looks toward the street."""
    box('bld', (6.0, w, h), (x + side * 3.0, y, h / 2), mat(col, 0.8), 0.15)
    box('bldroof', (6.6, w + 0.5, 0.6), (x + side * 3.0, y, h + 0.3), mat(roof, 0.7), 0.1)
    fx = x - side * 0.06
    win = mat('#ffe6a3', 0.25, emit=0.8, key=('swin',)); fr = mat('#ffffff', 0.6)
    for z in [5.6 + 2.6 * k for k in range(int((h - 4.6) / 2.6))]:
        for dy in (-w * 0.26, w * 0.26):
            box('wfr', (0.12, 1.6, 1.8), (fx, y + dy, z), fr, 0.03)
            box('wgl', (0.08, 1.3, 1.5), (fx - side * 0.05, y + dy, z), win, 0.02)
    box('sdoor', (0.14, 1.5, 3.0), (fx, y - w * 0.28, 1.5), mat('#7a4a2b', 0.6), 0.05)
    box('swinfr', (0.12, 3.0, 2.2), (fx, y + w * 0.18, 1.9), fr, 0.03)
    box('swingl', (0.08, 2.7, 1.9), (fx - side * 0.05, y + w * 0.18, 1.9), win, 0.02)
    for k in range(7):
        box('awn', (1.1, w * 0.13, 0.22), (x - side * 0.55, y - w * 0.39 + k * w * 0.13, 3.55), mat(roof if k % 2 else '#fff3e6', 0.7), 0.06, rot=(0, -side * 0.25, 0))
    if sign:
        decal(f'sign{i}', 4.2, 1.2, (x - side * 0.2, y, 4.5), tex_sign(f'sg{i}', sign, '#2f4f4a', '#ffe9b0', 512, 150, 90), rz=-side * PI / 2)


def tree(x, y, s):
    box('trunk', (0.6 * s, 0.6 * s, 3.0 * s), (x, y, 1.5 * s), mat('#7a4a28', 0.9), 0.1)
    lf = mat('#3b9b52', 0.85)
    for dx, dy, dz, r in ((0, 0, 4.0, 1.4), (-0.8, 0, 3.4, 0.9), (0.8, 0.2, 3.5, 0.95), (0, -0.2, 5.0, 0.95)):
        sphere('crown', r * s, (x + dx * s, y + dy * s, dz * s), lf)


def lamppost(x, y):
    cyl('lpole', 0.11, 5.4, (x, y, 2.7), mat('#2a2d33', 0.4, metal=0.6))
    sphere('lbulb', 0.36, (x, y, 5.6), mat('#ffd98a', 0.3, emit=3.0, key=('lpbulb',)))


def flowers(x, y, z, rnd, n, sx, sy):
    cols = ['#ff5a7a', '#ffd23f', '#ff8c42', '#c77dff', '#ffffff']
    for i in range(n):
        fx, fy, fz = x + rnd.uniform(-sx, sx), y + rnd.uniform(-sy, sy), z + rnd.uniform(0, 0.5)
        cyl('stem', 0.04, 0.5, (fx, fy, fz - 0.2), mat('#3b9b52', 0.8), verts=8)
        sphere('bloom', 0.22, (fx, fy, fz + 0.1), mat(cols[rnd.randrange(5)], 0.6))
        sphere('core', 0.09, (fx, fy - 0.19, fz + 0.12), mat('#ffb703', 0.6))


def street(sc):
    rnd = random.Random(11)
    box('sground', (80, 130, 0.3), (EX, 5, -0.26), mat('#5aa84c', 0.95, tex_polka('grass_s06', '#5aa84c', '#68b85a', 24, 0.14), scale=0.1), 0)
    box('walk', (12.4, 120, 0.12), (EX, 5, -0.07), mat('#d8cdbb', 0.85, tex_bricks('walk_s06', '#cbbfae', '#a89d8d'), scale=0.3), 0)
    for x in (-6.4, 6.4):
        box('curb', (0.4, 120, 0.3), (EX + x, 5, 0.08), mat('#8f877c', 0.8), 0.05)
    cols = [('#e8a0a0', '#b5533c'), ('#f2d98a', '#2f7d77'), ('#a9c9e8', '#3d5a99'), ('#c9a9e8', '#7a4a8a'), ('#9fd0b0', '#d9534f'), ('#f5b78a', '#6e4326')]
    y = -32.0; i = 0
    while y < 46:
        for side in (-1, 1):
            col, roof = cols[(i + (side > 0) * 3) % 6]
            sign = 'BAKERY' if (side < 0 and i == 4) else ('BOOKS' if (side > 0 and i == 2) else ('CAFE' if (side > 0 and i == 6) else None))
            shop(EX + side * 8.6, y, 8.4, 8.0 + rnd.uniform(-1, 3.5), col, roof, side, sign, i * 2 + (side > 0))
        y += 10.0; i += 1
    for y in range(-26, 44, 14):
        lamppost(EX - 5.6, y); lamppost(EX + 5.6, y + 7)
    for x, y in ((-7, 48), (7, 49), (0, 56), (-13, 55), (14, 57), (-5, -38), (8, -40)):
        tree(EX + x, y, rnd.uniform(1.0, 1.5))
    hm = mat('#4f9a86', 1.0); hm2 = mat('#6aa8a0', 1.0)
    for k, (x, y, a, h) in enumerate([(-45, 80, 30, 17), (5, 92, 40, 13), (50, 78, 28, 19), (-20, -70, 35, 12), (35, -75, 30, 10)]):
        sphere('hill', 1.0, (EX + x, y, 0), hm if k % 2 else hm2, scale=(a, 14, h))
    cm = mat('#ffffff', 1.0, emit=0.5, key=('cloud',))
    for x, y, z, s in ((-22, 70, 30, 4), (16, 80, 38, 5), (2, 90, 24, 3.5), (30, 60, 26, 3)):
        for dx, dz, r in ((0, 0, 1.0), (1.1, -0.15, 0.75), (-1.1, -0.2, 0.7), (0.4, 0.5, 0.7)):
            sphere('cloud', r * s, (EX + x + dx * s, y, z + dz * s), cm, scale=(1.2, 0.8, 0.8))
    # bench across the sidewalk
    wm = mat('#a8673a', 0.5)
    for k in range(3):
        box('bseat', (6.0, 0.36, 0.18), (EX, 1.6 + k * 0.42, 1.0), wm, 0.05)
    box('bback', (6.0, 0.16, 0.55), (EX, 2.75, 1.7), wm, 0.05)
    for x in (-2.8, 0, 2.8):
        box('bleg', (0.18, 1.3, 1.0), (EX + x, 2.0, 0.5), mat('#2a2d33', 0.4), 0.04)
        box('bsup', (0.14, 0.14, 1.0), (EX + x, 2.75, 1.35), mat('#2a2d33', 0.4), 0.02)
    # flower cart (kids hide on the -Y side of it)
    cx, cy = EX + 1.0, -17.8
    box('cart', (4.6, 1.4, 1.5), (cx, cy, 1.25), mat('#2f7d77', 0.6), 0.1)
    box('cartrim', (4.9, 1.6, 0.18), (cx, cy, 2.05), mat('#fff3e6', 0.6), 0.04)
    for x in (-1.7, 1.7):
        cyl('wheel', 0.7, 0.2, (cx + x, cy - 0.82, 0.7), mat('#6e4326', 0.7), rot=(PI / 2, 0, 0))
        cyl('hub', 0.2, 0.26, (cx + x, cy - 0.84, 0.7), mat('#ffd24a', 0.4, metal=0.6), rot=(PI / 2, 0, 0))
    flowers(cx, cy, 2.55, rnd, 34, 2.1, 0.55)
    for x in (-4.6, 5.0):
        cyl('bucket', 0.6, 0.9, (EX + x, -17.0, 0.45), mat('#9aa6b2', 0.35, metal=0.6))
        flowers(EX + x, -17.0, 1.35, rnd, 10, 0.45, 0.35)


# ------------------------------------------------------------------ build
def build():
    sc = new_scene(NF, samples=3)
    try:
        sc.cycles.use_light_tree = False
    except Exception:
        pass
    world('#a7d8ff', 0.75)
    cafe(sc); street(sc)
    S = {}
    S['you'] = Char('you', 0, 0, 0, skin='#f0cba8', shirt='#3f7bd9', pants='#39406a', hair='short', hair_col='#4a2e1c', kid=False)
    S['mia'] = Char('mia', -5.2, 3.3, 0, skin='#eec4a2', shirt='#ee6f86', pants='#4b4f7d', hair='long', hair_col='#8a3b1e', kid=False)
    man = Char('man', 0, 40, 0, skin='#e6b795', shirt='#777d88', pants='#33353d', hair='cap', hair_col='#3f434c', scale=1.18, kid=False)
    box('man_coat', (1.14, 0.66, 1.15), (0, 0, 0), mat('#777d88', 0.65), 0.08, man.torso, origin=(0, 0, -0.45))
    for i in range(3):
        sphere('man_btn', 0.07, (0.12, -0.35, 1.0 - i * 0.42), mat('#2a2a30', 0.4), man.torso)
    box('man_stache', (0.46, 0.08, 0.11), (0, -0.5, 0.375), mat('#c9c9c9', 0.8), 0.03, man.head)
    box('man_sb', (0.95, 0.3, 0.25), (0, 0.3, 0.62), mat('#c9c9c9', 0.8), 0.06, man.head)
    S['man'] = man
    S['barista'] = Char('barista', -6.4, 6.5, 0.3, skin='#c98f68', shirt='#3b9b52', pants='#33353d', hair='bun', hair_col='#2b1a12', kid=False)
    S['p1'] = Char('p1', 5.6, 4.7, -0.5, skin='#8d5a3a', shirt='#f2b134', pants='#33355a', hair='curly', hair_col='#1c120c', kid=False)
    S['p2'] = Char('p2', -5.4, -3.9, 0.9, skin='#f2d2b1', shirt='#9d7ad6', pants='#3a3a48', hair='spiky', hair_col='#c98a2b', kid=False)

    # props
    ph = empty('phone', (-300, 0, 0))
    box('ph_body', (0.55, 0.12, 0.95), (0, 0, 0), mat('#20222c', 0.3), 0.08, ph)
    sphere('ph_lens', 0.07, (-0.12, -0.07, 0.3), mat('#55607a', 0.1, metal=0.8), ph)
    heart = empty('ph_h', (0, -0.07, -0.05), ph)
    for o in (sphere('h1', 0.07, (-0.05, 0, 0.04), mat('#ff5a7a', 0.4, emit=0.6), heart),
              sphere('h2', 0.07, (0.05, 0, 0.04), mat('#ff5a7a', 0.4, emit=0.6), heart)):
        o.scale = (1, 0.4, 1)
    box('h3', (0.11, 0.04, 0.11), (0, 0, -0.01), mat('#ff5a7a', 0.4, emit=0.6), 0.01, heart, rot=(0, PI / 4, 0))
    S['phone'] = ph
    cup(0.55, -1.35, 1.82, '#ffffff', 1.1)
    plate = cyl('plate', 0.36, 0.04, (-0.5, -1.6, 1.84), mat('#e8e4dc', 0.3))
    sphere('muffin', 0.23, (-0.5, -1.6, 2.0), mat('#b5773c', 0.8), scale=(1, 1, 0.8))
    S['mychair'] = chair(0.0, 0.55)
    S['nb'] = closed_book('nb', '#c0392b', 'MIA')
    S['openm'] = open_book('openm', 'Mia', '#c0392b', '#c2185b', 3)
    S['pink'] = closed_book('pink', '#ff7fa8', 'YOU')
    S['openy'] = open_book('openy', 'YOU', '#ff7fa8', '#1f4fbf', 9)
    menu = empty('menu', (-300, 0, 0))
    box('menu_b', (2.4, 0.12, 2.5), (0, 0, 0), mat('#7a1f2b', 0.6), 0.05, menu)
    decal('menu_t', 2.1, 0.7, (0, -0.07, 0.7), tex_sign('menu_s', 'MENU', '#7a1f2b', '#ffe9b0', 384, 128, 80), menu)
    for k in range(4):
        box('mline', (1.7 - (k % 2) * 0.4, 0.03, 0.09), (0, -0.07, 0.05 - k * 0.3), mat('#ffe9b0', 0.6), 0, menu)
    S['menu'] = menu
    bag = empty('bag', (-300, 0, 0))
    box('bag_b', (0.95, 0.5, 0.8), (0, 0, 0), mat('#f2b134', 0.6), 0.15, bag)
    box('bag_s', (0.7, 0.08, 0.6), (0, 0, 0.6), mat('#8a5a34', 0.6), 0.04, bag)
    S['bag'] = bag
    S['hearts'] = [heart3d(f'hrt{i}', 0.24) for i in range(6)]
    pages = []
    rnd = random.Random(4)
    for i in range(16):
        o = box(f'loose{i}', (0.42, 0.03, 0.55), (-300, 0, 0), mat('#fffdf4', 0.7, emit=0.2, key=('loose',)), 0.01)
        pages.append((o, rnd.uniform(-2.6, 2.6), rnd.uniform(0.5, 4.5), rnd.uniform(-1.0, 1.0), rnd.uniform(2, 6)))
    S['loose'] = pages

    # lights: sun for the street, warm cafe lamps + front softbox
    sun_o, sun_l = sun(3.0, (0.85, 0.2, 0.45), '#fff0d8', 0.2)
    k_o, k_l = area((-3.0, -8.5, 6.5), 650, 5, '#ffe2bd', (0, 0.5, 2.5))
    f_o, f_l = area((5.5, -5.0, 5.5), 260, 4, '#ffd6e8', (0, 1, 2.5))
    t_o, t_l = area((0.0, 2.0, 8.0), 600, 7, '#fff0d0', (0, 2.0, 0))
    b_o, b_l = area((0.0, 5.8, 5.0), 120, 3, '#bfe3ff', (0, 1.0, 2.5))
    fill_o, fill_l = area((EX, -30.0, 9.0), 900, 8, '#ffe6d0', (EX, -15, 2))
    S.update(sun=sun_l, key=k_l, fill=f_l, top=t_l, back=b_l, sfill=fill_l, sfill_o=fill_o)
    S['cam'] = Camera(35)
    return S


def stage(S):
    cam = S['cam']
    you, mia, man = S['you'], S['mia'], S['man']
    ph, nb, om, pink, oy, menu, bag, mychair = (S[k] for k in ('phone', 'nb', 'openm', 'pink', 'openy', 'menu', 'bag', 'mychair'))

    def shot(k, p0, t0, p1=None, t1=None, lens=35):
        cam.shot(s0(k), s1(k), p0, t0, p1 or p0, t1 or t0, lens)

    def shake(k, f, p, t, amp, lens=35, n=9):
        r = random.Random(f)
        n = max(2, min(n, s1(k) - f))
        for i in range(n):
            a = amp * (1 - i / n)
            cam.cam.location = (p[0] + r.uniform(-a, a), p[1], p[2] + r.uniform(-a, a)); cam.cam.keyframe_insert('location', frame=f + i)
        cam.cam.location = p; cam.cam.keyframe_insert('location', frame=f + n)

    def mood(f, kind):
        v = dict(warm=(650, 260, 600, 120), cold=(400, 110, 230, 450))[kind]
        for lt, e in zip((S['key'], S['fill'], S['top'], S['back']), v):
            key_light(lt, max(1, f - 1), energy=lt.energy); key_light(lt, f, energy=e)
        col = '#ffe2bd' if kind == 'warm' else '#a8c4ff'
        key_light(S['key'], max(1, f - 1), color='#ffe2bd' if kind == 'cold' else '#a8c4ff')
        key_light(S['key'], f, color=col)

    def gone(c, f):
        put(c, f, -300, 0)

    # visibility at frame 1
    for o in (ph, nb, om, pink, oy, menu, bag, mychair):
        vis(o, 1, True)
    key(ph, 1, loc=(-300, 0, 0))
    for c in (you, mia, man):
        c.rest(1); c.hide(1, False)
    S['barista'].rest(1)
    sit(S['p1'], 1, 5.6, 4.7, fd=-0.5, e='smile'); sit(S['p2'], 1, -5.4, -3.9, fd=0.9, e='neutral')

    def phone_hand(f, x=0.62, y=-0.95, z=2.3, rz=-0.25):
        tele(ph, f, (x, y, z), (-0.2, 0, rz))

    MAN_Y = 2.6
    BEH = (0.35, MAN_Y)
    # ---------------- cafe: the text
    mood(1, 'warm')
    sit(you, 1, 0.0, 0.0, e='scared', arm_r=(1.5, -0.1), arm_l=(0.7, 0.05))
    put(man, 1, BEH[0], BEH[1], e='angry', head=(0.25, 0, 0))
    phone_hand(1)
    sit(mia, 1, -5.2, 3.3, fd=0.6, e='neutral')
    key(menu, 1, loc=(-5.0, 2.45, 2.9), rot=(0, 0, 0.45))
    shot('hook', (0.2, -9.2, 4.2), (0.1, 0.8, 3.15), (0.15, -7.6, 4.1), (0.15, 0.8, 3.2), lens=36)
    f = s0('dont')
    you.expr(f, 'shock'); you.shiver(f + 4, s1('dont') - 2, 0.035)
    shot('dont', (-0.3, -5.4, 3.9), (0.15, 0, 3.1), (-0.25, -4.7, 3.85), (0.15, 0, 2.95), lens=42)
    f = s0('alone')
    gone(man, f)
    you.expr(f, 'neutral'); snap(you, f, leg_l=1.5, leg_r=1.5, arm_l=(0.7, 0.05), arm_r=(1.4, -0.1), head=(0.3, 0, 0))
    shot('alone', (4.5, -12.5, 6.4), (-0.6, 0.5, 2.4), (3.0, -11.0, 5.4), (-0.4, 0.4, 2.4), lens=30)
    f = s0('never')
    you.expr(f, 'shock'); you.pose(f + 4, head=(0.0, 0, 0))
    shot('never', (3.0, -5.6, 3.4), (0.25, -0.3, 2.7), (2.5, -4.9, 3.3), (0.25, -0.3, 2.7), lens=40)

    f = s0('shadow')
    mood(f, 'cold')
    put(man, f, BEH[0], 5.2, e='neutral')
    go(man, f + 1, s1('shadow'), (BEH[0], 5.2, 0), (BEH[0], MAN_Y, 0), amp=0.35, step=10, fd=0.0)
    you.expr(f, 'scared'); snap(you, f, leg_l=1.5, leg_r=1.5, arm_l=(0.7, 0.05), arm_r=(1.3, -0.1), head=(0.25, 0, 0))
    shot('shadow', (0.3, -6.6, 6.6), (0.1, 0.4, 2.0), (0.3, -6.0, 6.0), (0.1, 0.6, 2.4), lens=34)
    f = s0('man')
    put(man, f, BEH[0], MAN_Y, e='neutral', head=(0.3, 0, 0))
    shot('man', (2.4, -4.2, 1.9), (0.35, MAN_Y, 3.5), (2.0, -3.7, 1.9), (0.35, MAN_Y, 3.6), lens=32)
    f = s0('behind')
    man.expr(f, 'angry')
    you.expr(f, 'shock')
    p, t = (-0.1, -8.6, 4.3), (0.2, 1.2, 3.2)
    shot('behind', p, t, lens=40)
    shake('behind', f, p, t, 0.4, 40)

    f = s0('silent')
    put(man, f, BEH[0], MAN_Y, e='neutral', head=(0.35, 0.0, 0.18))
    man.expr(f + 14, 'angry')
    shot('silent', (0.9, -2.6, 4.2), (0.35, MAN_Y, 3.9), (0.7, -1.4, 4.15), (0.35, MAN_Y, 3.9), lens=44)
    f = s0('breath')
    put(man, f, BEH[0], MAN_Y, e='talk', head=(0.25, 0, 0))
    for i in range(0, s1('breath') - f, 6):
        k_ = (i // 6) % 2
        man.expr(f + i, 'talk' if k_ else 'closed'); man.pose(f + i, torso=(0.1 if k_ else 0.0, 0))
    snap(you, f, leg_l=1.5, leg_r=1.5, arm_l=(0.7, 0.05), arm_r=(0.7, 0.05)); tele(ph, f, (-300, 0, 0))
    shot('breath', (4.4, -3.6, 3.9), (0.2, 1.2, 3.1), (3.9, -3.0, 3.8), (0.2, 1.2, 3.1), lens=38)
    f = s0('note')
    put(man, f, BEH[0], MAN_Y, e='neutral', arm_r=(1.45, 0.1), head=(0.2, 0, 0))
    key(nb, f - 1, loc=(-300, 0, 0)); key(nb, f, loc=(BEH[0] + 0.95, 1.2, 3.15), rot=(0, 0.1, -0.1), scale=(1, 1, 1))
    key(nb, s1('note'), loc=(BEH[0] + 0.95, 1.1, 3.25))
    shot('note', (2.2, -3.4, 3.4), (1.2, 1.2, 3.15), (1.9, -2.4, 3.35), (1.25, 1.2, 3.2), lens=42)
    f = s0('pages')
    tele(nb, f, (-300, 0, 0))
    key(om, f - 1, loc=(-300, 0, 0)); key(om, f, loc=(0.8, 0.9, 4.0), rot=(0, 0, 0), scale=(1.1, 1.1, 1.1))
    gone(you, f); put(man, f, -300, 0)
    shot('pages', (0.8, -3.5, 4.05), (0.8, 0.9, 4.0), (0.8, -2.5, 4.0), (0.8, 0.9, 3.98), lens=40)

    f = s0('buzz1')
    tele(om, f, (-300, 0, 0))
    sit(you, f, 0.0, 0.0, e='scared', arm_r=(1.5, -0.1))
    phone_hand(f)
    put(man, f, BEH[0], MAN_Y, e='neutral', head=(0.3, 0, 0))
    for i in range(6):
        key(ph, f + i * 2, loc=(0.62 + (0.07 if i % 2 else -0.07), -0.95, 2.3))
    shot('buzz1', (-1.7, -5.3, 3.5), (0.2, 0.2, 2.95), (-1.4, -4.7, 3.4), (0.2, 0.2, 2.95), lens=40)
    f = s0('bus')
    you.expr(f, 'shock'); man.expr(f, 'smirk')
    shot('bus', (0.0, -7.4, 2.6), (0.2, 1.4, 3.4), (0.0, -6.6, 2.5), (0.2, 1.6, 3.5), lens=40)
    f = s0('step')
    put(man, f, BEH[0], 3.6, e='neutral')
    go(man, f + 2, s1('step'), (BEH[0], 3.6, 0), (BEH[0], 2.3, 0), amp=0.4, step=10, fd=0.0)
    sit(you, f, -300, 0); tele(ph, f, (-300, 0, 0)); tele(mychair, f, (-300, 0, 0))
    shot('step', (3.8, -2.4, 1.3), (0.35, 3.0, 1.0), (3.6, -2.6, 1.3), (0.35, 2.4, 1.0), lens=32)
    f = s0('another')
    tele(mychair, f, (0.0, 0.55, 0))
    sit(you, f, 0.0, 0.0, e='scared'); put(man, f, BEH[0], 2.3, e='neutral', head=(0.3, 0, 0))
    go(man, f + 3, s1('another'), (BEH[0], 2.3, 0), (BEH[0], 1.6, 0), amp=0.3, step=10, fd=0.0)
    shot('another', (-4.8, -6.6, 4.4), (0.1, 0.6, 2.8), (-4.3, -6.0, 4.2), (0.1, 0.6, 2.8), lens=36)

    f = s0('stare')
    put(man, f, BEH[0], 1.7, e='neutral', head=(0.35, 0, 0))
    sit(you, f, 0.0, 0.0, e='shock', torso=(0.3, 0), head=(0.25, -0.3, 0), arm_l=(1.3, -0.3), arm_r=(1.3, -0.3))
    you.shiver(f + 6, s1('stare') - 2, 0.03)
    shot('stare', (2.6, -5.8, 3.3), (0.3, -0.8, 2.5), (2.2, -5.0, 3.1), (0.3, -0.8, 2.45), lens=42)
    f = s0('earth')
    put(man, f, -300, 0)
    you.expr(f, 'shock'); you.pose(f, torso=(0.42, 0), head=(0.1, -0.25, 0))
    shot('earth', (1.0, -4.3, 2.75), (0.3, -0.9, 2.4), (0.85, -3.7, 2.65), (0.3, -0.9, 2.4), lens=48)

    f = s0('buzz2')
    put(man, f, BEH[0], 1.7, e='neutral', head=(0.35, 0, 0))
    sit(you, f, 0.0, 0.0, e='neutral', arm_r=(1.5, -0.1), head=(0.25, 0, 0)); phone_hand(f)
    you.expr(F(W(9, 'run')), 'shock'); you.pose(F(W(9, 'run')), head=(0, 0, 0))
    shot('buzz2', (1.4, -5.6, 3.2), (0.25, 0, 2.9), (1.1, -4.9, 3.15), (0.25, 0, 2.9), lens=42)
    f = s0('where')
    you.expr(f, 'scared'); you.pose(f + 2, head=(0, 0.6, 0)); you.pose(f + 14, head=(0, -0.6, 0))
    put(man, f, -300, 0)
    shot('where', (3.0, -8.5, 4.0), (3.5, 1.0, 2.6), (2.0, -8.5, 4.0), (-3.6, 2.6, 2.8), lens=34)
    f = s0('menu')
    mood(f, 'warm')
    sit(mia, f, -5.2, 3.3, fd=0.45, e='scared', arm_l=(1.6, -0.1), arm_r=(1.6, -0.1))
    key(menu, f, loc=(-4.75, 2.1, 3.05), rot=(0, 0, 0.45))
    key(menu, f + 10, loc=(-4.75, 2.1, 3.05))
    shot('menu', (-1.8, -5.0, 3.7), (-4.9, 2.6, 2.95), (-2.3, -3.9, 3.6), (-4.9, 2.6, 2.95), lens=40)
    f = s0('mia')
    key(menu, f - 1, loc=(-4.75, 2.1, 3.05)); key(menu, f + 8, loc=(-4.6, 1.8, 0.7), rot=(0.3, 0, 0.45))
    mia.expr(f, 'smirk'); mia.pose(f + 8, arm_l=(0.7, 0.05), arm_r=(0.7, 0.05))
    shot('mia', (-2.5, -2.9, 3.45), (-5.15, 3.2, 2.9), (-2.9, -2.1, 3.4), (-5.15, 3.2, 2.9), lens=48)
    f = s0('count')
    put(mia, f, -4.6, 2.9, fd=0.55, e='talk', arm_r=(2.6, 0.5))
    tele(menu, f, (-300, 0, 0))
    mia.expr(F(W(11, 'Two')), 'angry'); mia.pose(F(W(11, 'Two')), arm_r=(2.2, 0.4))
    mia.expr(F(W(11, 'GO')), 'shock'); mia.pose(F(W(11, 'GO')), arm_r=(1.6, -0.1), torso=(0.2, 0))
    p, t = (-1.6, -4.2, 3.6), (-4.6, 2.9, 3.0)
    shot('count', p, t, lens=42)
    shake('count', F(W(11, 'GO')), p, t, 0.35, 42, 6)

    f = s0('flip')
    tele(ph, f, (-300, 0, 0))
    key(mychair, f, loc=(0.0, 0.55, 0), rot=(0, 0, 0)); key(mychair, f + 9, loc=(-0.9, 1.6, 0.9), rot=(-1.3, 0.4, 0.3))
    key(mychair, f + 17, loc=(-1.4, 2.4, 0.3), rot=(-1.57, 0.6, 0.5))
    put(you, f, 0.6, 0.3, e='shock', fd=PI / 2, arm_l=(2.2, 0.9), arm_r=(2.2, 0.9))
    go(you, f + 8, s1('flip'), (0.6, 0.3, 0), (4.6, -0.2, 0), run=True, step=6)
    go(mia, f, s1('flip'), (-3.6, 2.4, 0), (2.0, 0.6, 0), run=True, step=6); mia.expr(f, 'shock')
    put(man, f, BEH[0] - 0.2, 2.4, e='shock', arm_l=(1.6, 1.0), arm_r=(1.6, 1.0), torso=(-0.25, 0))
    shot('flip', (3.4, -10.2, 4.8), (0.4, 0.8, 2.4), (4.4, -9.8, 4.6), (1.6, 0.5, 2.3), lens=32)
    f = s0('door')
    mood(f, 'warm')
    go(you, f, s1('door'), (4.8, -0.2, 0), (8.6, -1.0, 0), run=True, step=6)
    go(mia, f, s1('door'), (2.4, 0.5, 0), (7.0, -0.8, 0), run=True, step=6)
    put(man, f, -300, 0)
    shot('door', (1.0, -8.0, 3.6), (7.0, -0.6, 2.4), (1.8, -7.6, 3.5), (8.0, -0.8, 2.4), lens=35)
    f = s0('stop')
    gone(you, f); gone(mia, f)
    put(man, f, 0.6, 0.6, fd=1.35, e='angry', arm_r=(2.8, 0.2))
    man.talk(f, s1('stop'), 'angry', 3)
    p, t = (4.6, -5.6, 3.6), (0.6, 0.6, 3.6)
    shot('stop', p, t, lens=40)
    shake('stop', F(W(13, 'STOP')), p, t, 0.5, 40)

    # ---------------- street chase (runners come toward the camera, -Y)
    f = s0('street')
    vis(S['barista'].root, f, False)
    n = s1('street') - f
    go(you, f, s1('street'), (EX - 1.2, 24.0, 0), (EX - 1.2, 11.0, 0), run=True, step=6, fd=0.0); you.expr(f, 'scared')
    go(mia, f, s1('street'), (EX + 1.2, 25.0, 0), (EX + 1.2, 12.0, 0), run=True, step=6, fd=0.0); mia.expr(f, 'happy')
    go(man, f, s1('street'), (EX, 34.0, 0), (EX, 21.0, 0), run=True, step=6, fd=0.0); man.expr(f, 'angry')
    shot('street', (EX + 2.6, 10.0, 4.6), (EX, 25.0, 2.8), (EX + 2.6, -3.0, 4.6), (EX, 12.0, 2.8), lens=34)
    f = s0('bench')
    mid = f + (s1('bench') - f) // 2
    go(you, f, f + 8, (EX - 1.2, 8.0, 0), (EX - 1.2, 4.6, 0), run=True, step=6, fd=0.0)
    go(mia, f, f + 11, (EX + 1.2, 9.4, 0), (EX + 1.2, 4.6, 0), run=True, step=6, fd=0.0)
    hop(you, f + 9, f + 24, (EX - 1.2, 4.6, 0), (EX - 1.2, -0.6, 0), 2.6)
    hop(mia, f + 12, min(f + 28, s1('bench')), (EX + 1.2, 4.6, 0), (EX + 1.2, -0.6, 0), 2.6)
    snap(you, f + 10, arm_l=(2.3, 0.7), arm_r=(2.3, 0.7), leg_l=1.1, leg_r=-0.5)
    snap(mia, f + 13, arm_l=(2.3, 0.7), arm_r=(2.3, 0.7), leg_l=-0.5, leg_r=1.1)
    put(man, f, EX, 16.0, e='angry')
    shot('bench', (EX + 6.0, -6.5, 3.8), (EX - 0.5, 3.0, 2.4), (EX + 5.6, -7.5, 3.6), (EX - 0.5, 1.6, 2.4), lens=34)
    f = s0('manbench')
    gone(you, f); gone(mia, f)
    go(man, f, f + 7, (EX, 7.6, 0), (EX, 4.8, 0), run=True, step=6, fd=0.0)
    hop(man, f + 8, s1('manbench'), (EX, 4.8, 0), (EX, -1.0, 0), 3.0)
    snap(man, f + 9, arm_l=(2.6, 0.9), arm_r=(2.6, 0.9), leg_l=1.2, leg_r=-0.6)
    man.expr(f + 8, 'shock')
    shot('manbench', (EX - 3.4, -8.0, 1.4), (EX, 2.0, 3.6), (EX - 3.0, -8.6, 1.4), (EX, 0.5, 3.6), lens=32)
    f = s0('coat')
    go(man, f, s1('coat'), (EX, 2.0, 0), (EX, -5.0, 0), run=True, step=5, fd=0.0); man.expr(f, 'angry')
    shot('coat', (EX + 1.6, -6.0, 3.8), (EX, 2.0, 3.6), (EX + 1.6, -12.6, 3.8), (EX, -5.0, 3.6), lens=42)

    # ---------------- behind the flower cart
    f = s0('yank')
    put(man, f, -300, 0)
    cy = -20.2
    go(mia, f, f + 14, (EX - 4.0, -23.0, 0), (EX + 1.7, -20.6, 0), run=True, step=6); mia.expr(f, 'angry')
    go(you, f, f + 17, (EX - 6.0, -23.4, 0), (EX + 0.2, -20.6, 0), run=True, step=6); you.expr(f, 'shock')
    put(mia, f + 18, EX + 1.8, cy, z=-0.9, fd=-0.5, e='neutral', leg_l=1.5, leg_r=1.5)
    put(you, f + 19, EX + 0.1, cy, z=-0.9, fd=0.5, e='shock', leg_l=1.5, leg_r=1.5)
    shot('yank', (EX - 2.0, -31.0, 4.4), (EX - 0.4, -20.5, 2.2), (EX - 0.6, -29.5, 4.0), (EX + 0.6, -20.0, 2.0), lens=36)
    f = s0('inch')
    key_light(S['sfill'], f - 1, energy=900); key_light(S['sfill'], f, energy=1100)
    put(you, f, EX + 0.35, cy - 0.2, z=-0.9, fd=0.6, e='shock', leg_l=1.5, leg_r=1.5, torso=(0.0, 0), head=(0, 0, 0.08))
    put(mia, f, EX + 1.55, cy - 0.2, z=-0.9, fd=-0.6, e='scared', leg_l=1.5, leg_r=1.5, head=(0, 0, -0.08))
    shot('inch', (EX + 0.95, -28.5, 2.6), (EX + 0.95, -20.3, 1.9), (EX + 0.95, -27.0, 2.5), (EX + 0.95, -20.3, 1.95), lens=46)
    f = s0('breathe')
    mia.expr(f, 'neutral'); mia.talk(F(W(18, "don't")), s1('breathe') - 2, 'neutral')
    mia.pose(f + 4, arm_l=(2.3, -0.5), head=(0, 0.1, -0.12))
    shot('breathe', (EX - 0.1, -25.0, 2.3), (EX + 1.45, -20.4, 2.05), (EX + 0.2, -24.2, 2.25), (EX + 1.45, -20.4, 2.05), lens=52)
    f = s0('already')
    you.expr(f, 'closed'); you.expr(f + 16, 'happy')
    mia.pose(f, arm_l=(0.7, 0.05), head=(0, 0, 0))
    for i, h in enumerate(S['hearts'][:3]):
        t_ = f + 6 + i * 5
        key(h, t_ - 1, loc=(-300, 0, 0)); key(h, t_, loc=(EX + 0.1 + i * 0.4, cy - 0.6, 2.9), scale=(0.5, 0.5, 0.5))
        key(h, s1('already'), loc=(EX + 0.0 + i * 0.55, cy - 0.6, 3.9 + i * 0.25), scale=(1, 1, 1))
    shot('already', (EX + 1.3, -25.4, 2.9), (EX + 0.45, -20.4, 2.4), (EX + 1.2, -24.6, 2.85), (EX + 0.45, -20.4, 2.4), lens=50)

    f = s0('boots')
    for h in S['hearts']:
        tele(h, f, (-300, 0, 0))
    you.expr(f, 'shock'); mia.expr(f, 'scared')
    put(man, f, EX + 6.4, -20.8, fd=-PI / 2, e='neutral')
    go(man, f + 1, s1('boots') - 8, (EX + 6.4, -20.8, 0), (EX + 3.15, -20.9, 0), amp=0.45, step=10, fd=-PI / 2)
    shot('boots', (EX + 2.5, -27.0, 1.1), (EX + 2.6, -20.6, 1.35), (EX + 2.7, -25.8, 1.0), (EX + 2.7, -20.6, 1.3), lens=40)
    f = s0('loom')
    put(man, f, EX + 1.0, -16.4, z=1.15, e='neutral', torso=(0.2, 0), head=(0.3, 0, 0))
    man.pose(f + 18, torso=(0.35, 0), head=(0.35, 0, 0))
    for c in (you, mia):
        c.expr(f, 'scared'); c.pose(f + 6, head=(-0.4, 0, 0))
    key_light(S['sfill'], f - 1, energy=1100); key_light(S['sfill'], f, energy=420)
    key_light(S['sun'], f - 1, energy=3.0); key_light(S['sun'], f, energy=1.3)
    shot('loom', (EX + 1.0, -28.0, 1.2), (EX + 1.0, -17.0, 3.4), (EX + 1.0, -26.5, 1.0), (EX + 1.0, -16.6, 3.9), lens=35)
    f = s0('thisis')
    for c in (you, mia):
        c.expr(f, 'closed')
    you.pose(f, head=(0.15, 0, 0.2), arm_r=(1.4, -0.3), arm_l=(1.4, -0.3)); mia.pose(f, head=(0.15, 0, -0.2), arm_r=(1.4, -0.3), arm_l=(1.4, -0.3))
    you.shiver(f + 2, s1('thisis') - 2, 0.07); mia.shiver(f + 2, s1('thisis') - 2, 0.07)
    shot('thisis', (EX + 0.95, -27.0, 2.3), (EX + 0.95, -20.3, 1.9), (EX + 0.95, -25.6, 2.2), (EX + 0.95, -20.3, 1.9), lens=46)

    f = s0('lifts')
    key_light(S['sfill'], f - 1, energy=420); key_light(S['sfill'], f, energy=1000)
    key_light(S['sun'], f - 1, energy=1.3); key_light(S['sun'], f, energy=3.0)
    put(man, f, EX - 3.4, -19.6, fd=0.35, e='closed', torso=(0.45, 0), head=(0.2, 0, 0))
    man.pose(f + 6, arm_r=(0.3, 0.2)); man.pose(f + 26, arm_r=(2.5, 0.35), torso=(0.15, 0), head=(0, 0, 0))
    tele(nb, f, (EX - 2.2, -20.4, 1.7), (0, 0.15, 0), (1.15, 1.15, 1.15)); key(nb, f + 6, loc=(EX - 2.2, -20.4, 1.7))
    key(nb, f + 26, loc=(EX - 2.1, -20.2, 4.3))
    put(you, f, EX + 0.3, -20.3, z=-0.9, fd=-0.7, e='scared', leg_l=1.5, leg_r=1.5)
    put(mia, f, EX + 1.8, -20.1, z=-0.9, fd=-0.7, e='scared', leg_l=1.5, leg_r=1.5)
    shot('lifts', (EX - 1.0, -30.5, 3.8), (EX - 1.3, -20.0, 2.8), (EX - 1.2, -29.0, 3.6), (EX - 1.4, -20.0, 3.0), lens=35)
    f = s0('gasp')
    for i in range(0, s1('gasp') - f, 5):
        k_ = (i // 5) % 2
        man.expr(f + i, 'talk' if k_ else 'closed'); man.pose(f + i, torso=(0.3 if k_ else 0.1, 0))
    shot('gasp', (EX - 2.6, -26.0, 4.4), (EX - 3.1, -19.7, 3.8), (EX - 2.7, -25.2, 4.3), (EX - 3.1, -19.7, 3.8), lens=45)
    f = s0('left')
    put(man, f, EX - 3.4, -19.6, fd=0.2, e='happy', arm_r=(2.2, 0.3), arm_l=(0.7, 0.5))
    man.talk(f, s1('left'), 'happy', 3)
    tele(nb, f, (EX - 2.15, -20.7, 3.95))
    shot('left', (EX - 2.3, -27.0, 3.9), (EX - 2.9, -19.8, 3.7), (EX - 2.4, -25.8, 3.85), (EX - 2.9, -19.8, 3.7), lens=44)
    f = s0('six')
    man.talk(f, s1('six'), 'happy', 3)
    man.pose(f + 2, arm_l=(2.4, 0.8), arm_r=(2.4, 0.5), torso=(0.2, 0))
    man.pose(F(W(24, 'SIX')), arm_l=(2.9, 0.9), torso=(-0.15, 0))
    tele(nb, f, (EX - 2.0, -20.6, 4.25))
    put(you, f, EX + 0.3, -20.3, fd=-0.55, e='neutral'); put(mia, f, EX + 1.9, -20.2, fd=-0.55, e='neutral')
    shot('six', (EX - 0.6, -31.0, 4.6), (EX - 1.0, -20.0, 3.0), (EX - 0.6, -29.6, 4.4), (EX - 1.0, -20.0, 3.0), lens=36)
    f = s0('nice')
    put(you, f, EX + 0.1, -20.6, fd=0.0, e='neutral'); put(mia, f, EX + 1.8, -20.5, fd=0.0, e='neutral')
    put(man, f, -300, 0); tele(nb, f, (-300, 0, 0))
    you.blink(f + 8); mia.blink(f + 16)
    you.expr(F(W(25, 'nice')), 'smile'); you.pose(F(W(25, 'nice')), head=(0, -0.4, 0)); mia.pose(F(W(25, 'nice')), head=(0, 0.4, 0))
    shot('nice', (EX + 0.95, -28.0, 3.2), (EX + 0.95, -20.5, 2.8), (EX + 0.95, -27.0, 3.2), (EX + 0.95, -20.5, 2.8), lens=44)

    f = s0('wind')
    put(you, f, EX - 0.9, -20.8, fd=0.45, e='shock', arm_l=(2.0, 0.2), arm_r=(1.7, 0.2), torso=(0.25, 0))
    put(mia, f, EX + 2.1, -20.6, fd=-0.45, e='neutral')
    key(om, f - 1, loc=(-300, 0, 0)); key(om, f, loc=(EX - 0.3, -21.6, 2.4), rot=(0, -0.5, 0.2), scale=(0.7, 0.7, 0.7))
    key(om, s1('wind'), loc=(EX + 1.1, -21.7, 3.5), rot=(0, 0.25, -0.1), scale=(0.95, 0.95, 0.95))
    mia.expr(f + 14, 'shock'); mia.pose(f + 16, head=(-0.2, 0.35, 0))
    for o, dx, dz, dy, sp in S['loose']:
        key(o, f - 1, loc=(-300, 0, 0)); key(o, f, loc=(EX - 0.5, -21.4, 2.4), rot=(0, 0, 0))
        key(o, s1('her'), loc=(EX - 0.5 + dx * 1.3, -21.4 + dy, 0.8 + dz), rot=(sp, sp * 0.7, sp * 0.4))
    shot('wind', (EX + 0.6, -30.0, 3.8), (EX + 0.5, -20.8, 2.6), (EX + 0.6, -28.6, 3.6), (EX + 0.6, -20.8, 2.8), lens=38)
    f = s0('her')
    tele(om, f, (EX + 0.55, -21.9, 2.7), (0, 0.15, 0.3), (0.75, 0.75, 0.75)); key(om, s1('her'), loc=(EX + 0.75, -21.9, 2.85))
    mia.expr(f, 'shock'); mia.pose(f, head=(0.2, 0.45, 0))
    shot('her', (EX + 1.3, -26.6, 3.3), (EX + 1.6, -20.8, 2.9), (EX + 1.5, -25.6, 3.3), (EX + 1.8, -20.7, 3.0), lens=46)
    f = s0('pages2')
    for o, *_ in S['loose']:
        tele(o, f, (-300, 0, 0))
    gone(you, f); gone(mia, f)
    tele(om, f, (EX + 0.6, -22.0, 3.0), (0, 0, 0), (1.15, 1.15, 1.15))
    for k_, wd in enumerate((0, 1, 2)):
        tt_ = F(W(27, 'Mia', wd))
        key(om, max(f + 1, tt_ - 1), scale=(1.15, 1.15, 1.15)); key(om, tt_ + 2, scale=(1.3, 1.3, 1.3)); key(om, tt_ + 6, scale=(1.15, 1.15, 1.15))
    shot('pages2', (EX + 0.6, -27.0, 3.0), (EX + 0.6, -22.0, 3.0), (EX + 0.6, -25.8, 3.0), (EX + 0.6, -22.0, 3.0), lens=40)
    f = s0('move')
    tele(om, f, (-300, 0, 0))
    put(you, f, EX - 0.9, -20.8, fd=0.15, e='sad', arm_l=(2.5, -0.55), arm_r=(2.5, -0.55), head=(0.25, 0, 0))
    put(mia, f, EX + 2.1, -20.6, fd=-0.5, e='neutral')
    go(you, f + 12, s1('move'), (EX - 0.9, -20.8, 0), (EX - 3.6, -21.6, 0), amp=0.4, step=10, fd=-1.0)
    you.pose(f + 14, arm_l=(2.5, -0.55), arm_r=(2.5, -0.55))
    shot('move', (EX - 0.6, -29.0, 3.6), (EX - 0.8, -20.8, 2.7), (EX - 1.8, -28.4, 3.5), (EX - 2.0, -21.0, 2.7), lens=40)
    f = s0('bag')
    put(mia, f, EX + 1.2, -20.8, fd=-0.15, e='neutral', arm_l=(1.0, -0.4), arm_r=(1.0, -0.4), head=(0.3, 0, 0))
    put(you, f, -300, 0)
    tele(bag, f, (EX + 1.1, -21.8, 1.9), (0, 0, -0.1))
    key(pink, f - 1, loc=(-300, 0, 0)); key(pink, f, loc=(EX + 1.1, -21.75, 1.9), rot=(0, 0, 0), scale=(0.8, 0.8, 0.8))
    up = F(W(29, 'opens'))
    key(pink, up, loc=(EX + 1.1, -21.75, 1.9)); key(pink, up + 12, loc=(EX + 1.1, -22.0, 2.4), scale=(1.0, 1.0, 1.0))
    mia.pose(up, arm_l=(1.0, -0.4), arm_r=(1.0, -0.4)); mia.pose(up + 12, arm_l=(1.6, -0.35), arm_r=(1.6, -0.35), head=(0, 0, 0))
    mia.expr(up + 12, 'smirk')
    shot('bag', (EX + 2.6, -27.2, 3.4), (EX + 1.15, -21.2, 2.7), (EX + 2.3, -26.2, 3.3), (EX + 1.15, -21.2, 2.7), lens=44)
    f = s0('same')
    tele(pink, f, (-300, 0, 0)); tele(bag, f, (-300, 0, 0)); put(mia, f, -300, 0)
    tele(om, f, (EX + 0.6, -22.0, 3.85), (0, 0.05, 0), (0.95, 0.95, 0.95))
    two = F(W(30, 'Same', 1))
    key(oy, f - 1, loc=(-300, 0, 0)); key(oy, f, loc=(-300, 0, 0)); key(oy, two - 1, loc=(-300, 0, 0))
    key(oy, two, loc=(EX + 0.6, -22.0, 2.35), rot=(0, -0.05, 0), scale=(0.95, 0.95, 0.95))
    shot('same', (EX + 0.6, -28.6, 3.1), (EX + 0.6, -22.0, 3.1), (EX + 0.6, -27.2, 3.1), (EX + 0.6, -22.0, 3.1), lens=42)
    f = s0('name')
    tele(om, f, (-300, 0, 0))
    tele(oy, f, (EX + 0.6, -22.0, 3.0), (0, 0, 0), (1.15, 1.15, 1.15))
    p, t = (EX + 0.6, -26.6, 3.0), (EX + 0.6, -22.0, 3.0)
    shot('name', p, t, lens=42)
    shake('name', f, p, t, 0.25, 42)
    f = s0('blush')
    tele(oy, f, (-300, 0, 0))
    put(mia, f, EX + 1.2, -20.8, fd=-0.1, e='closed', head=(0.2, 0, 0.18), arm_l=(1.5, -0.45), arm_r=(1.5, -0.45))
    tele(pink, f, (EX + 1.15, -22.0, 2.0), (0, 0, 0), (0.9, 0.9, 0.9))
    mia.expr(F(W(31, 'mine')), 'happy'); mia.pose(F(W(31, 'mine')), head=(-0.05, 0, -0.1))
    for i, h in enumerate(S['hearts']):
        t_ = f + 4 + i * 6
        x = EX + 1.2 + (1.0 if i % 2 else -1.0) * (0.75 + 0.1 * (i % 3))
        key(h, t_ - 1, loc=(-300, 0, 0)); key(h, t_, loc=(x, -21.0, 2.7), scale=(0.5, 0.5, 0.5))
        key(h, s1('blush'), loc=(x + (0.2 if i % 2 else -0.2), -21.0, 4.0 + i * 0.15), scale=(1, 1, 1))
    shot('blush', (EX + 1.2, -26.4, 3.4), (EX + 1.2, -20.8, 3.0), (EX + 1.2, -25.0, 3.35), (EX + 1.2, -20.8, 3.05), lens=46)
    f = s0('wins')
    for h in S['hearts']:
        tele(h, f, (-300, 0, 0))
    put(mia, f, EX + 1.3, -20.8, fd=-0.15, e='happy', arm_r=(2.8, 0.3), arm_l=(0.4, 0.7))
    put(you, f, EX - 0.9, -20.8, fd=0.3, e='happy', arm_r=(1.4, -0.1), head=(0, -0.3, 0))
    put(man, f, EX - 3.8, -14.0, fd=0.25, e='happy'); man.wave(f, NF - 6, 'r')
    tele(pink, f, (EX + 2.45, -20.95, 4.25), (0, 0.2, 0), (0.9, 0.9, 0.9))
    tele(nb, f, (EX - 0.2, -22.0, 2.4), (0, -0.15, 0), (0.8, 0.8, 0.8))
    for i in range(6, NF - f, 9):
        k_ = (i // 9) % 2
        mia.pose(f + i, arm_r=(2.8, 0.55 if k_ else 0.2)); you.pose(f + i, torso=(0.06 if k_ else -0.04, 0))
    for i, h in enumerate(S['hearts']):
        t_ = f + 2 + i * 4
        key(h, t_ - 1, loc=(-300, 0, 0)); key(h, t_, loc=(EX + 0.2 + (i % 3 - 1) * 0.5, -20.6, 3.6), scale=(0.5, 0.5, 0.5))
        key(h, NF, loc=(EX + 0.2 + (i % 3 - 1) * 1.8, -20.6, 5.4 + i * 0.3), scale=(1, 1, 1))
    shot('wins', (EX + 0.8, -28.5, 3.4), (EX + 0.2, -20.6, 3.0), (EX + 2.0, -37.0, 7.5), (EX, -16.0, 3.2), lens=38)
    finalize()


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'cuts'
    if mode == 'cuts':
        json.dump(CUTS, open(os.path.join(HERE, 'cuts.json'), 'w'))
        for n, t in CUTS:
            print(f'{n:8s} {t:6.2f} f{s0(n)}-{s1(n)}')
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
