"""Story 5: The Tiny Mayor (71 s). Blocky 3D open world, Cycles.
Run: python3 s05.py cuts | mids [NAMES] | still F,F,... | render F0 F1"""
import json, math, os, random, sys
sys.path.insert(0, '/home/claude/stories/kit')
from kit import *
from mathutils import Vector
import bmesh
import kit as _kit

_PRIM = {}


def _prim(kind, r, h=0.0, verts=24):
    k = (kind, r, h, verts)
    if k not in _PRIM:
        bm = bmesh.new()
        if kind == 's':
            bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r)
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
    ('shoe', 0.0), ('slam', W(0, 'CRUSH') - 0.35), ('daily', L(1)), ('nobody', W(1, 'nobody')), ('mail', L(2)),
    ('teacher', W(2, 'Not', 1)), ('sat', W(2, 'Not', 2)), ('move', L(3)), ('antpop', W(3, 'And')), ('town', L(4)),
    ('stare', L(5)), ('bow', W(5, 'Then')), ('pack', L(6)), ('crumb', W(6, 'One', 1)), ('mayor', L(7)),
    ('cap', L(8)), ('desk', W(8, 'and')), ('law', L(9)), ('loved', W(9, 'They')), ('play', L(10)), ('sky', L(11)),
    ('drop', L(12)), ('bomb', W(12, 'To', 1)), ('flood', L(13)), ('babies', L(14)), ('leaf', L(15)),
    ('steal', W(15, 'The')), ('wall', L(16)), ('ate', W(16, 'The')), ('looked', L(17)), ('noplan', W(17, 'I')),
    ('saw', L(18)), ('clog', W(18, 'The')), ('hop', L(19)), ('surf', W(19, 'and')), ('pull', L(20)),
    ('strain', W(20, 'It')), ('leg', L(21)), ('leg2', W(21, 'And')), ('chain', L(22)), ('heave', W(22, 'On')),
    ('pop', L(23)), ('almost', L(24)), ('safe', L(25)), ('huge', W(25, 'Then')), ('street', L(26)),
    ('both', W(26, 'I')), ('medal', L(27)), ('give', W(27, 'They')), ('big', L(28)), ('cant', W(28, 'I')),
    ('days', L(29)), ('end', W(29, 'The'))]
C = dict(CUTS)
NAMES = [n for n, _ in CUTS]


def F(t):
    return int(round(t * FPS)) + 1


def s0(k):
    return 1 if k == NAMES[0] else F(C[k])


def s1(k):
    i = NAMES.index(k)
    return NF if i == len(NAMES) - 1 else F(CUTS[i + 1][1]) - 1


AX, GX = 500.0, 1000.0          # ant town, gutter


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
    """Hard cut: hold the current value through f-1, then jump."""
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


def put(c, f, x, y, z=0.0, fd=0.0, e=None, rx=0.0, **pose):
    c.place(f, x, y, fd, z=z, rx=rx)
    snap(c, f, **pose)
    if e:
        c.expr(f, e)


def heading(p0, p1):
    return math.atan2(-(p1[0] - p0[0]), (p1[1] - p0[1])) + PI


def go(c, f0, f1, p0, p1, run=False, amp=0.5, step=8, fd=None):
    """Walk/run from p0 to p1 (x,y,z) with leg swing, hard cut into the start."""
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


def hop(c, f0, f1, p0, p1, height, fd=0.0, spin=0.0):
    c.place(f0, p0[0], p0[1], fd, z=p0[2], rx=0.0)
    n = max(1, f1 - f0)
    for i in range(1, n + 1):
        u = i / n
        st = [p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u,
              p0[2] + (p1[2] - p0[2]) * u + height * 4 * u * (1 - u), spin * u, fd]
        c._key_state(f0 + i, st); c.state = st


# ------------------------------------------------------------------ ants
ANT_PARTS = {}


def make_ant(name, col='#c2552f'):
    """Cute ant, faces -Y, about 2 units tall."""
    e = empty(name)
    body = empty(name + '_b', (0, 0, 0), e)
    m = mat(col, 0.45); dk = mat('#5a2414', 0.55); wh = mat('#ffffff', 0.3, emit=0.25, key=('antw',))
    pu = mat('#15100e', 0.25)
    sphere(name + '_ab', 0.62, (0, 1.15, 0.85), m, body, scale=(1.0, 1.25, 0.95))
    sphere(name + '_th', 0.38, (0, 0.2, 0.8), m, body)
    head = empty(name + '_h', (0, -0.35, 1.25), body)
    sphere(name + '_hd', 0.62, (0, -0.1, 0.05), m, head, scale=(1.05, 0.95, 1.0))
    for sx in (-0.27, 0.27):
        sphere(name + '_eye', 0.22, (sx, -0.6, 0.18), wh, head, scale=(1, 0.6, 1.15))
        sphere(name + '_pu', 0.12, (sx, -0.74, 0.16), pu, head, scale=(1, 0.6, 1.1))
        cyl(name + '_an', 0.045, 0.75, (sx * 1.3, -0.3, 0.8), dk, head, rot=(0.35, sx * 1.3, 0), verts=8)
        sphere(name + '_ti', 0.13, (sx * 2.45, -0.43, 1.14), dk, head)
    box(name + '_mouth', (0.3, 0.05, 0.08), (0, -0.69, -0.22), pu, 0.02, head)
    legs = []
    for sx in (-1, 1):
        for k, ly in enumerate((-0.15, 0.3, 0.8)):
            lg = empty(name + '_lg', (sx * 0.28, ly, 0.75), body)
            box(name + '_l1', (0.6, 0.12, 0.12), (0, 0, 0), dk, 0.03, lg, origin=(sx * 0.28, 0, 0.02))
            box(name + '_l2', (0.12, 0.12, 0.8), (sx * 0.58, 0, -0.36), dk, 0.03, lg)
            legs.append((lg, (k + (sx > 0)) % 2))
    ANT_PARTS[name] = (e, body, head, legs)
    return e


def ant_put(name, f, x, y, z=0.0, fd=0.0, s=1.0, rx=0.0):
    e, body, head, legs = ANT_PARTS[name]
    tele(e, f, (x, y, z), (rx, 0, fd), (s, s, s))
    tele(body, f, (0, 0, 0), (0, 0, 0))
    tele(head, f, rot=(0, 0, 0))
    for lg, _ in legs:
        tele(lg, f, rot=(0, 0, 0))


def ant_walk(name, f0, f1, p0, p1, s=1.0, fd=None, z=0.0):
    e, body, head, legs = ANT_PARTS[name]
    fd = heading(p0, p1) if fd is None else fd
    ant_put(name, f0, p0[0], p0[1], z, fd, s)
    key(e, f1, loc=(p1[0], p1[1], z), rot=(0, 0, fd))
    f, k = f0, 0
    while f <= f1:
        for lg, ph in legs:
            key(lg, f, rot=(0.45 if (k + ph) % 2 else -0.45, 0, 0))
        key(body, f, loc=(0, 0, 0.1 * (k % 2)))
        f += 3; k += 1


def ant_jump(name, f0, f1, height=0.7, period=10, off=0):
    e, body, head, legs = ANT_PARTS[name]
    f = f0 + off; key(body, f0, loc=(0, 0, 0))
    while f < f1:
        key(body, f, loc=(0, 0, 0)); key(body, f + period // 2, loc=(0, 0, height)); key(body, f + period, loc=(0, 0, 0))
        f += period


def ant_bow(name, f):
    e, body, head, legs = ANT_PARTS[name]
    key(head, f, rot=(0, 0, 0)); key(head, f + 6, rot=(0.75, 0, 0))
    key(body, f, rot=(0, 0, 0)); key(body, f + 6, rot=(0.25, 0, 0))


def ant_look(name, f, nod=-0.35, turn=0.0):
    e, body, head, legs = ANT_PARTS[name]
    key(head, f, rot=(0, 0, 0)); key(head, f + 4, rot=(nod, 0, turn))


# ------------------------------------------------------------------ props
def blade(x, y, h, rnd, col=None):
    cols = ['#3f9e3a', '#57b545', '#2f8a35', '#6cc44e']
    m = mat(col or cols[rnd.randrange(4)], 0.8)
    lean = rnd.uniform(-0.2, 0.2); w = h * 0.075 + 0.3
    box('blade', (w, 0.25, h * 0.65), (x, y, h * 0.32), m, 0.08, rot=(0, lean, 0))
    box('blade_t', (w * 0.6, 0.2, h * 0.42), (x + math.sin(lean) * h * 0.62, y, h * 0.76), m, 0.08, rot=(0, lean * 2.2, 0))


def dandelion(x, y, h):
    cyl('dstem', 0.3, h, (x, y, h / 2), mat('#5aa83c', 0.8))
    sphere('dhead', h * 0.16, (x, y, h), mat('#ffd423', 0.8), scale=(1, 1, 0.65))
    sphere('dmid', h * 0.07, (x, y - h * 0.02, h + h * 0.06), mat('#ff9f1c', 0.8))


def pebble(x, y, r, col='#9aa0a8', z=None):
    return sphere('pebble', r, (x, y, r * 0.6 if z is None else z), mat(col, 0.85), scale=(1.15, 1.0, 0.75))


def cloud(x, y, z, s):
    m = mat('#ffffff', 1.0, emit=0.35, key=('cloud',))
    for dx, dz, r in ((0, 0, 1.0), (1.1, -0.15, 0.75), (-1.1, -0.2, 0.7), (0.4, 0.5, 0.7)):
        sphere('cloud', r * s, (x + dx * s, y, z + dz * s), m, scale=(1.2, 0.8, 0.8))


def tree(x, y, s):
    tr = mat('#7a4a28', 0.9); lf = mat('#2f9a50', 0.9)
    box('trunk', (4 * s, 4 * s, 18 * s), (x, y, 9 * s), tr, 0.3)
    box('leaves', (17 * s, 17 * s, 13 * s), (x, y, 23 * s), lf, 1.6)
    box('leaves2', (10 * s, 10 * s, 8 * s), (x, y, 33 * s), lf, 1.2)


def house(x, y, col, roof, w=30, h=34):
    box('gh_body', (w, 14, h), (x, y, h / 2), mat(col, 0.75), 0.4)
    for k in range(5):
        box('gh_roof', (w + 3 - k * (w / 5.2), 17, 3.4), (x, y, h + 1.7 + k * 3.4), mat(roof, 0.7), 0.3)
    box('gh_door', (8, 0.6, 20), (x - w * 0.22, y - 7.2, 10), mat('#8a4f2c', 0.6), 0.2)
    sphere('gh_knob', 0.7, (x - w * 0.22 + 2.6, y - 7.9, 9), mat('#ffd24a', 0.3, metal=0.8))
    win = mat('#bfe8ff', 0.2, emit=0.6, key=('gwin',)); fr = mat('#ffffff', 0.5)
    for wx, wz in ((w * 0.24, 11), (w * 0.24, 25), (-w * 0.22, 28)):
        box('gh_win', (6.5, 0.4, 6.5), (x + wx, y - 7.1, wz), win, 0.1)
        box('gh_wh', (7.0, 0.6, 0.5), (x + wx, y - 7.2, wz), fr, 0.1)
        box('gh_wv', (0.5, 0.6, 7.0), (x + wx, y - 7.2, wz), fr, 0.1)


def backdrop(cx, rnd, far=170):
    for x, z, s in ((-90, 95, 13), (50, 70, 10), (140, 115, 15), (-15, 135, 12), (-160, 55, 9), (95, 45, 7)):
        cloud(cx + x, far + 90, z, s)
    hm = mat('#4f9a86', 1.0); hm2 = mat('#6aa8a0', 1.0)
    for i, (x, a, h) in enumerate([(-170, 100, 42), (-30, 120, 30), (110, 90, 50), (230, 80, 36)]):
        sphere('hill', 1.0, (cx + x, far + 70, 0), hm if i % 2 else hm2, scale=(a, 30, h))


def lawn(cx, cy, sx, sy):
    g = mat('#58ae4c', 0.95, tex_polka('grass_s05', '#58ae4c', '#69c05a', 14, 0.16), scale=0.1)
    box('ground', (sx, sy, 0.4), (cx, cy, -0.45), g, 0)


def paving(cx, x0, x1, y0, y1):
    """Giant sidewalk slabs with dark joints."""
    box('joint', (x1 - x0, y1 - y0, 0.2), (cx + (x0 + x1) / 2, (y0 + y1) / 2, -0.16), mat('#6f6a66', 0.95), 0)
    cols = ['#cfc8bd', '#c4bdb2', '#d6d0c6']
    rnd = random.Random(5)
    y = y0
    while y < y1:
        x = x0
        while x < x1:
            box('slab', (13.6, 13.6, 0.2), (cx + x + 7, y + 7, -0.1), mat(cols[rnd.randrange(3)], 0.9), 0.08)
            x += 14
        y += 14


def shoe(name):
    e = empty(name)
    sole = mat('#f2efe8', 0.6); up = mat('#d9363a', 0.5); dk = mat('#2a2a30', 0.7)
    box(name + '_sole', (7.5, 14, 1.6), (0, 0, 0.8), sole, 0.7, e)
    for i in range(9):
        box(name + '_tread', (6.6, 0.55, 0.5), (0, -5.6 + i * 1.4, -0.1), dk, 0.1, e)
    box(name + '_toe', (7.0, 6.5, 2.6), (0, -3.4, 2.8), up, 1.1, e)
    box(name + '_heel', (7.0, 6.5, 4.8), (0, 3.2, 3.9), up, 1.0, e)
    box(name + '_cap', (7.2, 2.4, 1.4), (0, -5.9, 2.0), sole, 0.6, e)
    for i in range(4):
        box(name + '_lace', (5.0, 0.45, 0.35), (0, -3.6 + i * 1.1, 4.2 + i * 0.25), sole, 0.12, e, rot=(0, 0.12 if i % 2 else -0.12, 0))
    box(name + '_sock', (4.6, 5.0, 9), (0, 3.4, 10.4), mat('#e8e8f0', 0.8), 1.0, e)
    box(name + '_pant', (6.0, 6.4, 22), (0, 3.4, 25), mat('#3b4a6b', 0.8), 1.0, e)
    return e


def leaf(name):
    e = empty(name)
    m = mat('#7ac943', 0.6); dk = mat('#3f8a2a', 0.7)
    sphere(name + '_blade', 1.0, (0, 0, 0), m, e, scale=(2.7, 2.0, 0.22))
    box(name + '_vein', (5.2, 0.12, 0.1), (0, 0, 0.22), dk, 0.02, e)
    for k in (-1.4, 0, 1.4):
        for s in (-1, 1):
            box(name + '_v', (0.1, 1.3, 0.1), (k + 0.3, s * 0.6, 0.2), dk, 0.02, e, rot=(0, 0, -s * 0.6))
    cyl(name + '_stem', 0.14, 2.2, (-3.2, 0, -0.1), dk, e, rot=(0, PI / 2, 0), verts=8)
    return e


def wrapper(name):
    e = empty(name)
    m = mat('#ff3fa0', 0.28, metal=0.35); y = mat('#ffe23f', 0.3, metal=0.3); w = mat('#ffffff', 0.4)
    box(name + '_mid', (6.2, 2.0, 3.6), (0, 0, 0), m, 0.9, e)
    for k in (-1.7, 0, 1.7):
        box(name + '_stripe', (0.7, 2.1, 3.7), (k, 0, 0), y, 0.3, e, rot=(0, 0.35, 0))
    for s in (-1, 1):
        box(name + '_neck', (0.9, 0.8, 0.9), (s * 3.5, 0, 0), m, 0.25, e)
        for a in (-0.55, 0, 0.55):
            box(name + '_fan', (1.9, 0.25, 0.8), (s * 4.7, 0, a * 1.7), m, 0.1, e, rot=(0, -s * a * 0.8, 0))
    return e


def crumb(name, rnd):
    e = empty(name)
    m = mat('#e0a85a', 0.9); m2 = mat('#c98a3c', 0.9)
    sphere(name + '_c', 0.8, (0, 0, 0), m, e)
    for i in range(14):
        a, b = rnd.uniform(0, 6.28), rnd.uniform(-1, 1)
        sphere(name + '_k', rnd.uniform(0.25, 0.42), (0.68 * math.cos(a), 0.68 * math.sin(a), 0.6 * b), m if i % 3 else m2, e)
    return e


def bcap(name, r, col, parent=None, loc=(0, 0, 0)):
    e = empty(name, loc, parent)
    m = mat(col, 0.3, metal=0.5)
    cyl(name + '_top', r, r * 0.42, (0, 0, 0), m, e, verts=32)
    for i in range(20):
        a = i / 20 * 2 * PI
        box(name + '_r', (r * 0.16, r * 0.16, r * 0.4), (r * math.cos(a), r * math.sin(a), -r * 0.06), m, 0.02, e, rot=(0, 0, a))
    cyl(name + '_dot', r * 0.55, 0.05, (0, 0, r * 0.22), mat('#ffffff', 0.5), e, verts=32)
    return e


def mushroom(x, y, s):
    cyl('mstem', 0.35 * s, 2.6 * s, (x, y, 1.3 * s), mat('#f4ead8', 0.8))
    sphere('mcap', 1.3 * s, (x, y, 2.8 * s), mat('#e8473a', 0.5), scale=(1, 1, 0.6))
    for a in range(5):
        sphere('mdot', 0.2 * s, (x + math.cos(a * 1.3) * s * 0.85, y - abs(math.sin(a * 1.3)) * s * 0.85, 3.25 * s), mat('#ffffff', 0.6))


def matchbox_home(x, y, col, roof):
    box('mh_body', (4.4, 3.0, 3.2), (x, y, 1.6), mat(col, 0.7), 0.2)
    box('mh_roof', (5.0, 3.6, 0.5), (x, y, 3.45), mat(roof, 0.6), 0.15)
    box('mh_roof2', (3.4, 2.4, 0.5), (x, y, 3.95), mat(roof, 0.6), 0.15)
    box('mh_door', (1.2, 0.2, 1.8), (x - 0.8, y - 1.52, 0.9), mat('#4a2c1c', 0.7), 0.3)
    box('mh_win', (1.0, 0.15, 0.9), (x + 1.1, y - 1.52, 1.8), mat('#ffe9a0', 0.3, emit=1.5, key=('mwin',)), 0.1)


def anthill(x, y):
    d = mat('#a8713f', 0.95)
    for k, (r, z) in enumerate(((7.0, 0.0), (5.4, 1.8), (3.8, 3.4), (2.2, 4.8))):
        sphere('hill%d' % k, r, (x, y + 1.5 + k * 0.3, z), d, scale=(1, 0.8, 0.55))
    sphere('hole', 2.4, (x, y - 3.4, 0.8), mat('#1a0f08', 1.0), scale=(1, 0.5, 1.0))


# ------------------------------------------------------------------ rain and water
RAIN = []


def make_rain(rnd):
    m = mat('#bfe4ff', 0.08, emit=0.7, key=('rain',))
    for g in range(6):
        e = empty('raing%d' % g)
        for i in range(70):
            sphere('rn%d_%d' % (g, i), 0.11, (rnd.uniform(-28, 28), rnd.uniform(-14, 34), rnd.uniform(-5, 5)), m, e, scale=(0.7, 0.7, 4.5))
        RAIN.append(e)


def rain_run(cx, f0, f1):
    """Falling rain around x=cx from f0 to f1."""
    for g, e in enumerate(RAIN):
        vis(e, f0, True)
        period = 12
        for f in range(f0, f1 + 1):
            ph = ((f + g * 2) % period) / period
            key(e, f, loc=(cx, 0, 26 - 28 * ((ph + g / 6.0) % 1.0)))
        vis(e, f1 + 1, False)


def splash(name):
    e = empty(name, (0, 0, -50))
    m = mat('#bfe4ff', 0.08, emit=0.6, key=('splash',))
    rnd = random.Random(2)
    drops = []
    for i in range(30):
        a = i / 30 * 2 * PI
        drops.append((sphere(name + '_d', rnd.uniform(0.18, 0.42), (0, 0, 0), m, e), a, rnd.uniform(2.0, 5.0), rnd.uniform(1.5, 4.0)))
    return e, drops


def burst(sp, f, pos, dur=18, size=1.0):
    e, drops = sp
    tele(e, f, pos)
    vis(e, f, True)
    for o, a, r, h in drops:
        for i in range(0, dur + 1, 3):
            u = i / dur
            key(o, f + i, loc=(math.cos(a) * r * u * size, math.sin(a) * r * u * size, h * 4 * u * (1 - u * 0.9) * size))
    vis(e, f + dur, False)


# ------------------------------------------------------------------ build
def build():
    sc = new_scene(NF, samples=4)
    try:
        sc.cycles.use_light_tree = False
    except Exception:
        pass
    world('#8fd0ff', 1.0)
    sc.view_settings.exposure = 0.35
    rnd = random.Random(21)
    S = dict(sc=sc)
    sun_o, sun_l = sun(3.0, (0.85, 0.15, -0.6), '#fff0d8', 0.12)
    sun2_o, sun2_l = sun(0.7, (1.2, 0.0, 0.8), '#d8e6ff', 0.3)
    S.update(sun=sun_l, sun2=sun2_l)

    # ============ sidewalk world (origin)
    lawn(0, 60, 420, 380)
    paving(0, -28, 28, -42, 56)
    backdrop(0, rnd, 190)
    for x, y, col, roof in ((-52, 112, '#ffb59a', '#c4473c'), (-8, 128, '#9fd0f5', '#3d5fa8'), (38, 112, '#ffe28a', '#3f8f6a'),
                            (78, 90, '#d9b3ff', '#7a3f8f'), (-90, 90, '#a8e6b0', '#c4473c')):
        house(x, y, col, roof)
    for x, y, s in ((-68, 66, 1.3), (62, 58, 1.2), (-110, 40, 1.0), (105, 40, 1.1), (20, 150, 1.2), (-35, 155, 1.0)):
        tree(x, y, s)
    for i in range(46):   # white picket fence far back
        x = -92 + i * 4.1
        box('picket', (1.4, 0.6, 9), (x, 74, 4.5), mat('#f6f3ec', 0.6), 0.3)
    box('frail', (190, 0.5, 1.0), (0, 74.4, 6), mat('#f6f3ec', 0.6), 0.1)
    for i in range(330):
        side = -1 if i % 2 else 1
        x = side * rnd.uniform(28.5, 55); y = rnd.uniform(-35, 68)
        blade(x, y, rnd.uniform(3, 10), rnd)
    for x, y, h in ((-31, 14, 13), (33, 30, 15), (-36, 46, 11), (31, -2, 9), (-30, -16, 10), (40, 52, 13)):
        dandelion(x, y, h)
    for i in range(60):
        pebble(rnd.choice((-1, 1)) * rnd.uniform(9, 26), rnd.uniform(-30, 50), rnd.uniform(0.15, 0.7))
    for x, y in ((-14, 14), (0, 28), (14, 0), (-7, 42), (9, 45)):   # tufts in the joints
        for k in range(6):
            blade(x + rnd.uniform(-1.5, 1.5), y + rnd.uniform(-0.6, 0.6), rnd.uniform(1.0, 2.6), rnd)
    # tiny home (gets sat on)
    home = empty('thome', (10.0, 8.0, 0))
    box('th_body', (6, 5, 4.6), (0, 0, 2.3), mat('#ffd9a0', 0.75), 0.2, home)
    for k in range(3):
        box('th_roof', (7.2 - k * 2.0, 6, 0.8), (0, 0, 5.0 + k * 0.8), mat('#d8483c', 0.6), 0.15, home)
    box('th_door', (1.6, 0.2, 2.8), (-1.3, -2.55, 1.4), mat('#4f8fd8', 0.55), 0.15, home)
    box('th_win', (1.6, 0.2, 1.4), (1.5, -2.55, 2.6), mat('#bfe8ff', 0.2, emit=0.8, key=('thw',)), 0.1, home)
    S['home'] = home
    S['shoe'] = shoe('shoe')
    area((10, -26, 22), 3000, 14, '#fff0e0', (0, 4, 3))

    # ============ ant town
    lawn(AX, 60, 300, 340)
    paving(AX, -28, 28, -42, 28)
    box('dirt', (56, 16, 0.1), (AX, 9, 0.03), mat('#c59a63', 0.95, tex_polka('dirt_s05', '#c59a63', '#b4884f', 18, 0.2), scale=0.16), 0)
    backdrop(AX, rnd, 150)
    house(AX - 48, 108, '#ffb59a', '#c4473c'); house(AX + 44, 112, '#9fd0f5', '#3d5fa8')
    tree(AX - 78, 76, 1.1); tree(AX + 76, 80, 1.3); tree(AX + 6, 140, 1.2)
    for i in range(240):
        x = AX + rnd.uniform(-55, 55); y = rnd.uniform(27, 62)
        if abs(x - AX) < 10 and y < 34:
            continue
        blade(x, y, rnd.uniform(4, 12), rnd)
    for i in range(70):
        side = -1 if i % 2 else 1
        blade(AX + side * rnd.uniform(23, 40), rnd.uniform(-18, 27), rnd.uniform(3, 9), rnd)
    anthill(AX + 13, 19)
    matchbox_home(AX - 13, 15, '#ffcf5a', '#c4473c'); matchbox_home(AX - 6, 21, '#7fc4f0', '#8a5a36')
    matchbox_home(AX + 1.5, 23, '#f59ac0', '#5a7a3a'); matchbox_home(AX - 19, 7, '#a8e6b0', '#7a3f8f')
    mushroom(AX - 10, 9, 1.0); mushroom(AX + 7, 14, 0.9); mushroom(AX - 17, 19, 1.5); mushroom(AX + 21, 9, 1.2)
    for x, y, h in ((-24, 22, 13), (25, 25, 12), (-3, 33, 15)):
        dandelion(AX + x, y, h)
    for i in range(50):
        pebble(AX + rnd.choice((-1, 1)) * rnd.uniform(7, 23), rnd.uniform(-14, 24), rnd.uniform(0.12, 0.45), '#b9a58c')
    # mayor podium + sugar desk
    bcap('podium', 2.3, '#3f8fd0', loc=(AX, 7.0, 0.5))
    desk = box('sugar', (2.0, 1.7, 1.55), (AX + 2.6, 2.2, 0.8), mat('#ffffff', 0.45, tex_polka('sugar_s05', '#f8f8ff', '#dfe6ff', 20, 0.3), scale=0.5), 0.14)
    cyl('pen', 0.1, 1.2, (AX + 2.6, 1.9, 1.68), mat('#ffb000', 0.4), rot=(PI / 2, 0, 0.6), verts=8)
    box('paper', (1.0, 0.8, 0.05), (AX + 2.3, 2.1, 1.6), mat('#fff7c0', 0.6), 0.01)
    # playground
    px, py = AX - 9.0, -1.0
    for dx in (-1.0, 1.0):
        cyl('sl_leg', 0.15, 3.8, (px - 2.6 + dx * 0.7, py + 0.0, 1.9), mat('#8a5a36', 0.7), verts=8)
    box('sl_top', (2.2, 2.0, 0.3), (px - 2.6, py, 3.8), mat('#ffb000', 0.5), 0.1)
    box('sl_ramp', (5.6, 1.7, 0.25), (px + 0.9, py, 2.05), mat('#ff4f6d', 0.35), 0.1, rot=(0, 0.62, 0))
    for s in (-0.9, 0.9):
        box('sl_side', (5.6, 0.2, 0.55), (px + 0.9, py + s, 2.3), mat('#ffd23f', 0.4), 0.1, rot=(0, 0.62, 0))
    for dx in (-2.0, 2.0):
        cyl('sw_post', 0.18, 5.2, (AX + 9 + dx, 1.0, 2.6), mat('#3f7fd0', 0.5), verts=10)
    cyl('sw_bar', 0.18, 4.4, (AX + 9, 1.0, 5.1), mat('#3f7fd0', 0.5), rot=(0, PI / 2, 0), verts=10)
    swing = empty('swing', (AX + 9, 1.0, 5.1))
    for dx in (-0.8, 0.8):
        cyl('sw_rope', 0.05, 3.6, (dx, 0, -1.8), mat('#f2f2f2', 0.6), swing, verts=6)
    btn = cyl('sw_seat', 1.1, 0.3, (0, 0, -3.7), mat('#58c46a', 0.4), swing, verts=24)
    S['swing'] = swing
    area((AX + 8, -26, 20), 3600, 14, '#fff0e0', (AX, 5, 2))
    _, S['nfill'] = area((AX + 12, 6, 6), 250, 4, '#ffd9a0', (AX + 13, 16, 1))
    _, S['afill'] = area((AX - 14, -10, 12), 0, 8, '#9fc4ff', (AX, 5, 1))

    # ============ gutter world
    lawn(GX, 80, 300, 340)
    paving(GX, -42, -7, -70, 42)          # sidewalk (left, high side)
    box('gbed', (14, 120, 0.4), (GX, -10, -0.55), mat('#5c5f68', 0.85), 0)
    box('road', (60, 120, 0.3), (GX + 37, -10, -0.3), mat('#4a4d56', 0.9, tex_polka('road_s05', '#4a4d56', '#595c66', 30, 0.2), scale=0.14), 0)
    for i in range(8):
        box('lane', (2.2, 9, 0.05), (GX + 34, -62 + i * 16, -0.12), mat('#ffd23f', 0.7), 0)
    box('curb', (2.2, 120, 2.0), (GX - 8.0, -10, 0.4), mat('#ddd7cb', 0.9), 0.3)
    # end wall with the storm drain (at y = 30)
    cm = mat('#c9c2b6', 0.9)
    box('dw_l', (16, 4, 13), (GX - 13, 32, 6), cm, 0.3); box('dw_r', (16, 4, 13), (GX + 13, 32, 6), cm, 0.3)
    box('dw_t', (10, 4, 6.5), (GX, 32, 9.5), cm, 0.3)
    box('dw_hole', (10, 0.5, 6.5), (GX, 33.6, 2.7), mat('#07070a', 1.0), 0)
    for i in range(5):
        cyl('bar', 0.22, 6.4, (GX - 4 + i * 2.0, 30.4, 2.7), mat('#3a3d46', 0.35, metal=0.85), verts=10)
    box('lip', (11, 1.2, 0.7), (GX, 30.2, 6.2), mat('#8a8d96', 0.5, metal=0.6), 0.2)
    backdrop(GX, rnd, 150)
    house(GX - 46, 96, '#ffe28a', '#3f8f6a'); house(GX + 4, 108, '#d9b3ff', '#7a3f8f'); house(GX + 52, 100, '#ffb59a', '#c4473c')
    tree(GX - 74, 50, 1.2); tree(GX + 74, 56, 1.1)
    for i in range(200):
        x = GX + rnd.choice((rnd.uniform(-70, -43), rnd.uniform(-30, 30))); y = rnd.uniform(38, 70) if x > GX - 43 else rnd.uniform(-30, 70)
        blade(x, y, rnd.uniform(4, 11), rnd)
    for i in range(24):
        pebble(GX + rnd.uniform(-6, 6), rnd.uniform(-45, 24), rnd.uniform(0.15, 0.4), '#8d9098')
    area((GX + 16, -22, 24), 4200, 14, '#fff0e0', (GX, 12, 2))
    water = mat('#2fa8e8', 0.06, emit=0.22, key=('water',)); foam = mat('#e8f8ff', 0.3, emit=0.45, key=('foam',))
    gw = empty('gwater', (GX, 0, -1.0))
    box('gw_body', (13.8, 100, 0.5), (0, -20, 0), water, 0.2, gw)
    for i in range(46):
        box('gw_streak', (rnd.uniform(0.15, 0.35), rnd.uniform(1.5, 4.0), 0.08), (rnd.uniform(-6.2, 6.2), rnd.uniform(-68, 26), 0.3), foam, 0.03, gw)
    S['gwater'] = gw

    # ============ flood wall of water (ant town)
    fl = empty('flood', (AX - 60, 8, 0))
    box('fl_body', (30, 36, 1.6), (-15, 0, 0.6), water, 0.7, fl)
    for i in range(34):
        sphere('fl_foam', rnd.uniform(0.6, 1.7), (rnd.uniform(-1.0, 0.6), -17 + i, rnd.uniform(0.6, 2.2)), foam if i % 3 else water, fl)
    S['flood'] = fl

    # ============ characters
    kid = Char('kid', -300, 0, 0.0, skin='#d69a70', shirt='#21b3a6', pants='#31406e', hair='curly', hair_col='#3a2114', shoes='#ffd23f')
    mail = Char('mail', -300, 30, 0.0, skin='#f0c9a4', shirt='#3f6fd0', pants='#2a3560', hair='cap', hair_col='#24407f', kid=False, scale=9.0, blush=False)
    bag = box('mailbag', (0.75, 0.4, 0.7), (0.58, -0.3, 0.15), mat('#8a5a36', 0.6), 0.1, mail.torso)
    teach = Char('teach', -300, 60, 0.0, skin='#8a5a3c', shirt='#c0567a', pants='#4a3a5a', hair='bun', hair_col='#1f140e', glasses=True, kid=False, scale=9.0)
    box('tbook', (0.75, 0.15, 0.55), (0, -0.55, 0.55), mat('#3f8f5a', 0.6), 0.04, teach.torso)
    sit = Char('sit', -300, 90, 0.0, skin='#f6d8bc', shirt='#e8803a', pants='#3a5a8a', hair='short', hair_col='#b0702a', kid=False, scale=8.0)
    box('phone', (0.3, 0.1, 0.55), (0, -0.1, -1.1), mat('#22222a', 0.3, emit=0.0), 0.03, sit.sh_r)
    girl = Char('girl', -300, 120, 0.0, skin='#f4d2b0', shirt='#ffcf3a', pants='#d0567a', hair='long', hair_col='#8a3a1a', scale=9.0)
    boss = Char('boss', -300, 150, 0.0, skin='#c98e66', shirt='#7a3fb0', pants='#2a2a38', hair='short', hair_col='#e8e8ee', kid=False, scale=8.0, glasses=True)
    hm = mat('#1d1d26', 0.5)
    cyl('hat_brim', 0.68, 0.07, (0, 0.02, 1.1), hm, boss.head)
    cyl('hat_top', 0.46, 0.6, (0, 0.02, 1.42), hm, boss.head)
    cyl('hat_band', 0.47, 0.14, (0, 0.02, 1.2), mat('#ffd23f', 0.4), boss.head)
    S.update(kid=kid, mail=mail, teach=teach, sit=sit, girl=girl, boss=boss, cam=Camera(30))
    S['cam'].data.clip_end = 1500
    S['hat'] = bcap('kcap', 0.6, '#e8473a', kid.head, (0.0, 0.05, 1.33))
    # bindle
    b = empty('bindle', (0, 0, 0), kid.torso)
    cyl('bstick', 0.06, 2.2, (0.52, 0.35, 1.25), mat('#8a5a36', 0.7), b, rot=(-0.75, 0, 0), verts=8)
    sphere('bsack', 0.45, (0.52, 1.05, 2.0), mat('#e8473a', 0.7), b)
    S['bindle'] = b
    # medal
    med = empty('medal', (-300, 0, 0))
    gold = mat('#ffc62e', 0.25, metal=0.85)
    cyl('md_disc', 3.0, 0.6, (0, 0, 0), gold, med, verts=48)
    cyl('md_ring', 2.3, 0.75, (0, 0, 0), mat('#ffdf6a', 0.3, metal=0.8), med, verts=48)
    cyl('md_mid', 2.0, 0.8, (0, 0, 0), gold, med, verts=48)
    for i in range(5):
        box('md_star', (0.5, 2.4, 0.9), (0, 0, 0), mat('#fff0a0', 0.3, metal=0.6), 0.1, med, rot=(0, 0, i * PI / 5))
    for s in (-1, 1):
        box('md_ribbon', (1.4, 5.0, 0.3), (s * 0.9, 4.6, -0.1), mat('#e8344a' if s < 0 else '#3f6fe0', 0.6), 0.1, med, rot=(0, 0, -s * 0.2))
    S['medal'] = med

    # ============ ants
    for i in range(12):
        make_ant('a%d' % i, ['#c2552f', '#b04a2e', '#cf6a35'][i % 3])
    for i in range(8):
        make_ant('b%d' % i, '#f0c9a0')       # babies
    base = make_ant('crowd0', '#b85030')
    S['crowd'] = [base]
    for i in range(1, 60):                    # linked copies (shared meshes) for the long chain and crowds
        def dup(o, parent):
            c = o.copy(); sc.collection.objects.link(c)
            if parent is not None:
                c.parent = parent
            for ch in o.children:
                dup(ch, c)
            return c
        S['crowd'].append(dup(base, None))
    for o in S['crowd']:
        o.location = (-300, -200, 0)
    for i in range(12):
        ANT_PARTS['a%d' % i][0].location = (-300, -300 - i * 5, 0)
    for i in range(8):
        ANT_PARTS['b%d' % i][0].location = (-300, -400 - i * 5, 0)
    bp = empty('antpack', (0, 1.0, 1.75), ANT_PARTS['a3'][1])
    box('ap_bag', (1.1, 0.9, 0.9), (0, 0, 0), mat('#3f7fd0', 0.6), 0.25, bp)
    box('ap_flap', (1.15, 0.5, 0.25), (0, -0.25, 0.4), mat('#ffd23f', 0.6), 0.08, bp)
    S['antpack'] = bp

    # ============ movable props
    S['crumbs'] = [crumb('cr%d' % i, rnd) for i in range(6)]
    for o in S['crumbs']:
        o.location = (-300, 0, 0)
    S['leaf'] = leaf('leaf'); S['leaf'].location = (-300, 0, 0)
    S['wall'] = []
    for row in range(3):
        for i in range(12 - row):
            o = pebble(-300, 0, 0.95, ['#9aa0a8', '#8a8f98', '#aab0b8'][(i + row) % 3], z=0.0)
            S['wall'].append((o, (AX - 3.0 + rnd.uniform(-0.2, 0.2), -2.5 + i * 1.65 + row * 0.8, 0.6 + row * 1.15)))
    S['wrap'] = wrapper('wrap'); S['wrap'].location = (GX, 28.0, 2.0)
    stick = empty('stick', (-300, 0, 0))
    box('st_b', (1.7, 6.0, 0.4), (0, 0, 0), mat('#e8c488', 0.7, tex_planks('pstick', '#e8c488', 3, 8), scale=0.3), 0.2, stick)
    for s in (-3.0, 3.0):
        cyl('st_end', 0.85, 0.4, (0, s, 0), mat('#e8c488', 0.7), stick)
    S['stick'] = stick
    S['splash'] = splash('splashA'); S['splash2'] = splash('splashB')
    bd = empty('bigdrop', (-300, 0, 0))
    wm = mat('#8fd4ff', 0.04, emit=0.35, key=('bigdrop',))
    sphere('bd_b', 1.6, (0, 0, 0), wm, bd, scale=(1, 1, 1.15))
    sphere('bd_t', 0.85, (0, 0, 1.6), wm, bd, scale=(1, 1, 1.6))
    sphere('bd_g', 0.3, (-0.6, -1.4, 0.4), mat('#ffffff', 0.2, emit=2.0, key=('glint',)), bd)
    S['bigdrop'] = bd
    make_rain(rnd)
    rnd2 = random.Random(8)
    conf = []
    for i in range(110):
        o = box('conf', (0.3, 0.06, 0.45), (-300, 0, 0), mat(['#ff5a7a', '#ffd23f', '#4ad6ff', '#7ee06a', '#b98bff'][i % 5], 0.5, emit=0.3, key=('conf', i % 5)), 0)
        conf.append((o, rnd2.uniform(-9, 9), rnd2.uniform(-4, 9), rnd2.uniform(4, 14), rnd2.uniform(0, 6)))
    S['conf'] = conf
    return S


def confetti_run(S, cx, f0, f1):
    for o, x, y, z, r in S['conf']:
        tele(o, f0, (cx + x, y + 4, z), (r, r * 1.7, r * 0.6))
        key(o, f1, loc=(cx + x + math.sin(r) * 1.5, y + 4, z - 3.2 * (f1 - f0) / FPS), rot=(r + 7, r * 1.7 + 5, r + 4))
        key(o, f1 + 1, loc=(-300, 0, 0))


# ------------------------------------------------------------------ stage
def stage(S):
    kid, mail, teach, sit, girl, boss, cam = S['kid'], S['mail'], S['teach'], S['sit'], S['girl'], S['boss'], S['cam']
    hat, bindle, med = S['hat'], S['bindle'], S['medal']
    fl, gw, wr, stick, lf, bd = S['flood'], S['gwater'], S['wrap'], S['stick'], S['leaf'], S['bigdrop']
    crumbs, crowd = S['crumbs'], S['crowd']
    sh_ = S['shoe']
    ants = ['a%d' % i for i in range(12)]
    babies = ['b%d' % i for i in range(8)]

    def shot(name, pos, tgt, pos1=None, tgt1=None, lens=30, lens1=None):
        cam.shot(s0(name), s1(name), pos, tgt, pos1, tgt1, lens, lens1)

    def shake(name, f, pos, tgt, amp=0.7, lens=30):
        for i in range(10):
            a = amp * (1 - i / 10) * (1 if i % 2 else -1)
            cam.cam.location = (pos[0] + a * 0.6, pos[1], pos[2] + a); cam.cam.keyframe_insert('location', frame=f + i)
        cam.cam.location = pos; cam.cam.keyframe_insert('location', frame=f + 10)

    def day(f, mode):
        """Lighting: sunny / dusk-storm / warm."""
        bg = bpy.context.scene.world.node_tree.nodes['Background']
        col, st, a, b, af, nf = {'sun': ('#8fd0ff', 1.0, 3.0, 0.7, 0, 250),
                                 'grey': ('#5a6c94', 0.85, 1.2, 0.7, 700, 250),
                                 'storm': ('#3d4f80', 0.95, 0.95, 0.9, 1500, 600),
                                 'gold': ('#ffd9a8', 0.95, 3.2, 0.7, 0, 400)}[mode]
        if f > 1:
            bg.inputs[0].keyframe_insert('default_value', frame=f - 1); bg.inputs[1].keyframe_insert('default_value', frame=f - 1)
            for ld in (S['sun'], S['sun2'], S['afill'], S['nfill']):
                ld.keyframe_insert('energy', frame=f - 1)
            S['sun'].keyframe_insert('color', frame=f - 1)
        key_world(f, col, st)
        key_light(S['sun'], f, a, '#ffd29a' if mode == 'gold' else '#fff0d8')
        key_light(S['sun2'], f, b); key_light(S['afill'], f, af); key_light(S['nfill'], f, nf)

    def nocap(f):
        vis(hat, f, False)

    for c in (kid, mail, teach, sit, girl, boss):
        c.rest(1)
    vis(hat, 1, False); vis(bindle, 1, False); vis(S['antpack'], 1, False)
    for e in RAIN:
        vis(e, 1, False)
    for sp in (S['splash'], S['splash2']):
        vis(sp[0], 1, False)
    key(fl, 1, loc=(AX - 90, 8, 0)); key(gw, 1, loc=(GX, 0, -1.0))
    key(S['home'], 1, scale=(1, 1, 1))
    key(sh_, 1, loc=(0, -3.0, 17)); key(bd, 1, loc=(-300, 0, 0))
    key(wr, 1, loc=(GX, 28.6, 2.0), rot=(0, 0, 0), scale=(1, 1, 1))
    key(stick, 1, loc=(-300, 0, 0)); key(lf, 1, loc=(-300, 0, 0), rot=(0, 0, 0))
    key(med, 1, loc=(-300, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1))
    day(1, 'sun')
    S['bothcap'] = bcap('bothcap', 2.6, '#3f8fd0', loc=(0.0, -4.0, 1.2))
    vis(S['bothcap'], 1, False)

    # ============ HOOK: giant shoe coming down
    put(kid, 1, 0.0, 0.0, e='shock', arm_l=(2.6, 0.5), arm_r=(2.6, 0.5), head=(-0.55, 0, 0))
    key(sh_, 1, loc=(0.5, -1.0, 13.0), rot=(0.12, 0, 0.25))
    key(sh_, s1('shoe'), loc=(0.2, -0.6, 5.6), rot=(0.02, 0, 0.25))
    kid.shiver(4, s1('shoe'), 0.07)
    shot('shoe', (13, -23, 2.2), (0, 0, 6.6), (11.5, -20, 2.0), (0, 0, 5.4), lens=30)
    f = s0('slam')
    hop(kid, f, f + 9, (0.0, 0.0, 0.0), (-9.0, -4.0, 0.0), 2.2, fd=0.0)
    snap(kid, f, arm_l=(2.2, 0.8), arm_r=(2.2, 0.8), leg_l=0.7, leg_r=-0.7)
    snap(kid, f + 11, arm_l=(1.0, 0.5), arm_r=(1.0, 0.5)); kid.expr(f, 'scared')
    key(sh_, f, loc=(0.2, -0.6, 5.6)); key(sh_, f + 7, loc=(0.0, -0.4, 0.2), rot=(0, 0, 0.25))
    p, t = (-5, -27, 4.5), (-4, -1, 4.5)
    shot('slam', p, t, lens=30)
    shake('slam', f + 7, p, t, 1.1)
    burst(S['splash'], f + 7, (30, 200, -40), 12)

    # ============ nobody notices
    f = s0('daily')
    tele(sh_, f, (-300, 0, 0))
    go(kid, f, s1('daily'), (-3.0, -2.0, 0), (1.0, -2.0, 0), amp=0.4)
    kid.expr(f, 'sad')
    put(mail, f, -40, 30, fd=PI / 2); go(mail, f, s1('daily'), (-30, 17, 0), (-2, 17, 0), step=14, amp=0.35)
    go(teach, f, s1('daily'), (30, 34, 0), (6, 34, 0), step=14, amp=0.35)
    shot('daily', (4, -24, 8), (0, 8, 9), (3, -21, 7), (0, 8, 8), lens=24)
    f = s0('nobody')
    put(kid, f, 0.0, -2.0, e='sad', head=(0.2, 0, 0.08))
    kid.expr(f + 16, 'closed'); kid.expr(f + 22, 'sad')
    go(mail, f, s1('nobody'), (-18, 16, 0), (8, 16, 0), step=14, amp=0.35)
    shot('nobody', (1.2, -10.5, 3.6), (0, -2, 2.6), (0.8, -8.8, 3.3), (0, -2, 2.5), lens=40)
    # mailman steps right over him
    f = s0('mail')
    put(teach, f, -300, 60)
    put(kid, f, -3.0, -1.0, e='happy', fd=-0.25); kid.wave(f + 2, f + 26, 'r'); kid.talk(f + 2, f + 20, 'happy')
    kid.expr(f + 28, 'sad')
    go(mail, f, s1('mail'), (-16, 4, 0), (20, 4, 0), step=12, amp=0.45)
    mail.expr(f, 'happy')
    shot('mail', (-4, -34, 3.0), (-1, 0, 9.5), (-2, -32, 3.0), (2, 0, 9.5), lens=30)
    f = s0('teacher')
    put(mail, f, -300, 30)
    put(kid, f, 3.0, -1.0, e='talk', fd=0.25, arm_l=(2.8, 0.6), arm_r=(2.8, 0.6)); kid.talk(f, s1('teacher'), 'shock')
    go(teach, f, s1('teacher'), (18, 5, 0), (-18, 5, 0), step=12, amp=0.45)
    teach.expr(f, 'smile'); teach.pose(f, arm_l=(1.1, -0.35), arm_r=(1.1, -0.35), head=(0.2, 0, 0))
    shot('teacher', (6, -32, 2.6), (1, 0, 9.5), (4, -30, 2.6), (-2, 0, 9.5), lens=30)
    # someone sits on his house
    f = s0('sat')
    put(teach, f, -300, 60)
    sit.place(f, 10.0, 9.0, 0.35, z=2.0); snap(sit, f, leg_l=1.5, leg_r=1.5, arm_r=(0.9, 0.0), head=(0.25, 0, 0))
    sit.expr(f, 'smile')
    hit = F(W(2, 'sat'))
    sit._key_state(hit, [10.0, 9.0, -6.2, 0.0, 0.35]); sit.state = [10.0, 9.0, -6.2, 0.0, 0.35]
    key(S['home'], hit - 2, scale=(1, 1, 1)); key(S['home'], hit + 2, scale=(1.25, 1.15, 0.45))
    put(kid, f, -1.5, -6.0, e='neutral', fd=-2.4)
    kid.expr(hit, 'shock'); kid.pose(hit, arm_l=(0.3, 1.2), arm_r=(0.3, 1.2))
    p, t = (-18, -30, 9), (6, 6, 7)
    shot('sat', p, t, (-16, -27, 8), (6, 6, 6.5), lens=30)

    # ============ move out, meet the ants
    f = s0('move')
    put(sit, f, -300, 90); tele(S['home'], f, scale=(1, 1, 1))
    vis(bindle, f, True)
    go(kid, f, s1('move'), (-2.0, 14.0, 0), (1.0, -1.0, 0), amp=0.55)
    kid.expr(f, 'sad')
    shot('move', (7, -13, 5.0), (0, 8, 2.0), (6, -14, 4.0), (0.5, 1, 2.0), lens=34)
    f = s0('antpop')
    put(kid, f, AX - 3.0, -1.0, fd=heading((AX - 3, -1, 0), (AX + 2, 2, 0)), e='neutral')
    spots = [(AX + 1.2, 1.8), (AX + 3.6, 0.2), (AX + 2.8, 3.6)]
    for i, (x, y) in enumerate(spots):
        fd = heading((x, y, 0), (AX - 3, -1, 0))
        ant_put(ants[i], f, x, y, -2.4, fd)
        key(ANT_PARTS[ants[i]][0], f + 4 + i * 5, loc=(x, y, -2.4))
        key(ANT_PARTS[ants[i]][0], f + 10 + i * 5, loc=(x, y, 0.0))
    kid.expr(f + 12, 'shock')
    shot('antpop', (-5 + AX, -11, 4.6), (AX + 0.5, 1.0, 1.6), (AX - 4.2, -9.6, 4.0), (AX + 0.8, 1.0, 1.5), lens=36)

    # ============ the town under the crack
    f = s0('town')
    vis(bindle, f, False)
    put(kid, f, AX, -5.0, fd=PI, e='happy')
    walkers = [((-12, 4), (2, 6)), ((10, 10), (-5, 9)), ((-3, 14), (11, 12)), ((14, 3), (3, 1)), ((-8, 18), (-12, 6)), ((6, 18), (-6, 14))]
    for i, (p0, p1) in enumerate(walkers):
        ant_walk(ants[i], f, s1('town'), (AX + p0[0], p0[1]), (AX + p1[0], p1[1]))
    shot('town', (AX - 10, -30, 25), (AX, 9, 1.0), (AX + 3, -24, 13), (AX, 10, 2.0), lens=30)

    # stare / bow
    ring = [(-4.6, 2.0), (-2.6, 4.2), (0.0, 5.0), (2.6, 4.2), (4.6, 2.0), (-5.4, -0.8), (5.4, -0.8)]
    f = s0('stare')
    put(kid, f, AX, 0.0, fd=PI, e='neutral')
    for i, (x, y) in enumerate(ring):
        ant_put(ants[i], f, AX + x, y, 0, heading((x, y, 0), (0, 0, 0)))
        ant_look(ants[i], f + 3 + i * 2, -0.3, 0.25 if i % 2 else -0.25)
    for i in range(7, 12):
        ant_put(ants[i], f, -300, -300 - i * 5)
    kid.wave(F(W(5, 'I')), F(W(5, 'I')) + 18, 'r')
    shot('stare', (AX + 1.0, -12, 6.0), (AX, 2.0, 1.6), (AX + 0.6, -10.5, 5.4), (AX, 2.0, 1.6), lens=34)
    f = s0('bow')
    put(kid, f, AX, 0.0, fd=0.0, e='shock')
    for i, (x, y) in enumerate(ring):
        ant_put(ants[i], f, AX + x * 0.95, y * 0.6 - 4.0, 0, heading((x, y * 0.6 - 4, 0), (0, 0, 0)))
        ant_bow(ants[i], f + 2 + i)
    kid.expr(f + 18, 'happy')
    shot('bow', (AX + 12.0, -10.0, 7.0), (AX, -1.8, 1.4), (AX + 10.0, -9.0, 5.8), (AX, -1.8, 1.5), lens=34)

    # backpack + crumb
    f = s0('pack')
    vis(S['antpack'], f, True)
    for i in range(12):
        ant_put(ants[i], f, -300, -300 - i * 5)
    ant_walk('a3', f, s1('pack'), (AX + 1.2, -0.8), (AX + 7.2, -0.8))
    go(kid, f, s1('pack'), (AX - 2.4, -0.2, 0), (AX + 3.6, -0.2, 0))
    kid.expr(f, 'happy')
    shot('pack', (AX + 1.0, -13, 4.0), (AX + 1.2, -0.5, 1.8), (AX + 5.6, -12, 3.8), (AX + 4.2, -0.5, 1.8), lens=36)
    f = s0('crumb')
    vis(S['antpack'], f, False)
    put(kid, f, AX - 1.8, 0.0, fd=PI / 2, e='shock')
    ant_walk('a3', f, f + 18, (AX + 5.0, 0.0), (AX + 1.6, 0.0))
    ant_walk('a4', f, f + 18, (AX + 7.6, 0.6), (AX + 4.2, 0.6))
    key(crumbs[0], f - 1, loc=(-300, 0, 0)); key(crumbs[0], f, loc=(AX + 5.0, -0.1, 3.4), scale=(1.4, 1.4, 1.4)); key(crumbs[0], f + 18, loc=(AX + 1.6, -0.1, 3.4))
    kid.expr(f + 20, 'happy'); kid.pose(f + 18, arm_l=(1.5, 0.3), arm_r=(1.5, 0.3), head=(-0.2, 0, 0))
    shot('crumb', (AX - 3.0, -12.5, 4.4), (AX + 0.4, 0, 2.4), (AX - 2.2, -10.5, 4.0), (AX + 0.2, 0, 2.5), lens=36)

    # mayor ceremony
    f = s0('mayor')
    tele(crumbs[0], f, (-300, 0, 0))
    put(kid, f, AX, 6.2, z=1.0, fd=0.0, e='neutral')
    rows = [(-5.0, 2.0), (-3.0, 0.6), (-1.0, 0.0), (1.2, 0.2), (3.4, 1.0), (5.4, 2.6), (-6.2, -1.6), (-3.8, -2.6), (-1.2, -3.0), (1.6, -2.8), (4.4, -2.0), (6.6, 0.0)]
    for i, (x, y) in enumerate(rows):
        ant_put(ants[i], f, AX + x, y, 0, heading((x, y, 0), (0, 6, 0)), 0.85)
        ant_jump(ants[i], f + 8, s1('mayor'), 0.9, 10, i % 5)
    cap_at = F(W(7, 'MAYOR'))
    vis(hat, cap_at, True)
    key(hat, cap_at - 1, loc=(0.0, 0.05, 4.0)); key(hat, cap_at, loc=(0.0, 0.05, 4.0)); key(hat, cap_at + 6, loc=(0.0, 0.05, 1.33))
    kid.expr(cap_at + 6, 'happy'); kid.pose(cap_at + 6, arm_l=(2.8, 0.45), arm_r=(2.8, 0.45))
    confetti_run(S, AX, cap_at, s1('mayor'))
    shot('mayor', (AX + 2.0, -18, 9.0), (AX, 4.0, 2.4), (AX + 1.2, -13, 6.4), (AX, 5.0, 3.0), lens=34)
    f = s0('cap')
    put(kid, f, AX, 6.2, z=1.0, e='happy', arm_r=(1.6, -0.3))
    kid.talk(f, s1('cap') - 3, 'smirk')
    for i in range(12):
        ant_put(ants[i], f, -300, -300 - i * 5)
    ant_put('a0', f, AX - 3.4, 6.0, 0, 0.35, 0.9); ant_put('a1', f, AX + 3.4, 6.4, 0, -0.35, 0.9)
    shot('cap', (AX + 1.6, -3.4, 5.6), (AX, 6.2, 4.6), (AX + 1.0, -1.8, 5.4), (AX, 6.2, 4.7), lens=40)
    f = s0('desk')
    put(kid, f, AX + 2.6, 3.8, e='smirk', arm_l=(1.3, -0.15), arm_r=(1.3, -0.15), head=(0.2, 0, 0))
    ant_put('a2', f, AX + 0.2, 2.6, 0, 1.1, 0.9)
    ant_walk('a2', f, f + 12, (AX - 1.6, 1.6), (AX + 0.4, 2.3), s=0.9)
    shot('desk', (AX + 5.6, -6.4, 5.4), (AX + 2.0, 3.0, 1.8), (AX + 4.8, -5.2, 5.0), (AX + 2.1, 3.0, 1.9), lens=40)

    # first law: crumbs for everyone
    f = s0('law')
    for i in range(12):
        ant_put(ants[i], f, -300, -300 - i * 5)
    put(kid, f, AX, 2.0, e='talk', arm_r=(2.0, 0.1)); kid.talk(f, s1('law'), 'happy')
    line = [(-6.0, -1.0), (-3.6, -2.6), (3.6, -2.6), (6.0, -1.0)]
    for i, (x, y) in enumerate(line):
        ant_put(ants[i], f, AX + x, y, 0, heading((x, y, 0), (0, 2, 0)))
        k = crumbs[1 + i]
        key(k, f - 1, loc=(-300, 0, 0)); key(k, f, loc=(AX, 1.2, 3.0), scale=(0.7, 0.7, 0.7))
        t_ = f + 14 + i * 7
        key(k, t_ - 9, loc=(AX, 1.2, 3.0)); key(k, t_ - 4, loc=(AX + x * 0.5, y * 0.5, 5.4))
        key(k, t_, loc=(AX + x * 0.82, y * 0.8, 1.6))
        ant_jump(ants[i], t_, s1('law'), 0.6, 10)
    shot('law', (AX + 0.5, -15, 7.0), (AX, 0.0, 2.0), (AX - 0.5, -13, 6.0), (AX, 0.0, 2.0), lens=34)
    f = s0('loved')
    for k in crumbs:
        tele(k, f, (-300, 0, 0))
    put(kid, f, AX, 2.0, z=0.0, e='happy', arm_l=(2.9, 0.45), arm_r=(2.9, 0.45))
    hop(kid, f, s1('loved'), (AX, 1.0, 3.0), (AX, 1.0, 3.0), 2.4)
    for i, (x, y) in enumerate([(-1.8, 1.0), (1.8, 1.0), (0.0, 2.4), (-3.8, -0.8), (3.8, -0.8), (-4.8, 2.4), (4.8, 2.4), (0.0, -2.0)]):
        ant_put(ants[i], f, AX + x, y, 0, heading((x, y, 0), (0, 1, 0)) if i != 7 else PI)
        ant_jump(ants[i], f, s1('loved'), 1.1, 9, i % 4)
    confetti_run(S, AX, f, s1('loved'))
    shot('loved', (AX + 6, -13, 3.0), (AX, 1.0, 3.6), (AX + 2, -13, 3.6), (AX, 1.0, 3.8), lens=32)

    # playground
    f = s0('play')
    for i in range(12):
        ant_put(ants[i], f, -300, -300 - i * 5)
    px, py = AX - 9.0, -1.0
    a0 = ANT_PARTS['a0'][0]
    ant_put('a0', f, px - 2.4, py, 3.9, PI / 2, 0.75)
    key(a0, f + 6, loc=(px - 1.6, py, 3.8), rot=(0, 0.55, PI / 2))
    key(a0, f + (s1('play') - f) // 2 - 3, loc=(px + 3.6, py, 0.35), rot=(0, 0.55, PI / 2))
    key(a0, f + (s1('play') - f) // 2 + 2, loc=(px + 4.4, py, 0.0), rot=(0, 0, PI / 2))
    ant_put('a1', f, AX + 9, 1.0, 1.2, 0.0, 0.7)
    a1 = ANT_PARTS['a1'][0]
    for i in range(0, s1('play') - f + 1, 2):
        an = 0.55 * math.sin(i / 7.0)
        key(S['swing'], f + i, rot=(an, 0, 0))
        key(a1, f + i, loc=(AX + 9, 1.0 + 3.5 * math.sin(an), 5.1 - 3.6 * math.cos(an)), rot=(an, 0, 0))
    put(kid, f, AX - 0.5, 1.0, e='happy'); kid.wave(f, s1('play'), 'r')
    ant_put('a2', f, AX + 2.4, 0.0, 0, -0.3, 0.8); ant_jump('a2', f, s1('play'), 0.6, 10)
    mid = f + (s1('play') - f) // 2
    cam.shot(f, mid - 1, (AX - 5, -19, 7.0), (AX - 8, -0.5, 2.4), (AX - 7, -17, 6.0), (AX - 8, -0.5, 2.2), 34)
    cam.shot(mid, s1('play'), (AX + 5, -18, 6.0), (AX + 7.5, 0.5, 2.4), (AX + 7, -15, 5.0), (AX + 8, 0.5, 2.4), 34)

    # ============ the storm
    f = s0('sky')
    day(f, 'grey'); day(f + 18, 'storm')
    for i in range(12):
        ant_put(ants[i], f, -300, -300 - i * 5)
    put(kid, f, AX, 0.0, e='happy', head=(0, 0, 0))
    kid.expr(f + 8, 'scared'); kid.pose(f + 10, head=(-0.55, 0, 0))
    for i, (x, y) in enumerate([(-3.0, 1.5), (3.2, 1.0), (-4.6, -1.2)]):
        ant_put(ants[i], f, AX + x, y, 0, heading((x, y, 0), (0, -6, 0)))
        ant_look(ants[i], f + 8 + i * 2, -0.6)
    clouds = empty('stormc', (-300, 0, 0))
    dm = mat('#5a6280', 1.0, emit=0.08, key=('dcloud',))
    for i, (x, z, s) in enumerate([(-22, 20, 9), (-8, 24, 10), (7, 21, 9), (21, 25, 11), (0, 30, 12), (-30, 29, 10), (30, 18, 8)]):
        for dx, dz, r in ((0, 0, 1.0), (0.9, -0.1, 0.7), (-0.9, -0.15, 0.7)):
            sphere('sc', r * s, (x + dx * s, 0, z + dz * s), dm, clouds, scale=(1.2, 0.7, 0.65))
    key(clouds, f - 1, loc=(-300, 0, 0)); key(clouds, f, loc=(AX - 45, 58, 4)); key(clouds, s1('sky'), loc=(AX, 52, -2))
    key(clouds, s0('safe') - 1, loc=(AX, 60, 6)); key(clouds, s0('safe'), loc=(-300, 0, 0))
    shot('sky', (AX + 1.5, -13, 1.6), (AX, 3, 6.0), (AX + 1.0, -11.5, 1.5), (AX, 4, 7.0), lens=26)

    storm_end = s0('safe') - 1
    rain_start = F(W(12, 'To', 0))
    rain_run(AX, rain_start, s1('steal') if False else s1('noplan'))
    f = s0('drop')
    put(kid, f, AX - 1.0, 0.0, e='neutral', fd=0.0, head=(-0.3, 0.2, 0))
    kid.expr(F(W(12, 'nothing')), 'smirk')
    for i in range(12):
        ant_put(ants[i], f, -300, -300 - i * 5)
    ant_put('a0', f, AX + 2.8, 0.6, 0, -0.4)
    key(bd, f - 1, loc=(-300, 0, 0)); key(bd, f, loc=(AX + 2.0, -1.0, 17)); key(bd, s1('drop'), loc=(AX + 2.4, -0.6, 8.5))
    shot('drop', (AX + 0.5, -15, 4.0), (AX + 0.8, 0, 5.0), (AX + 0.5, -14, 3.6), (AX + 1.0, 0, 4.4), lens=30)
    f = s0('bomb')
    hit = F(W(12, 'BOMB'))
    key(bd, f, loc=(AX + 3.4, -0.4, 12.0)); key(bd, hit, loc=(AX + 3.8, 0.0, 1.2)); key(bd, hit + 1, loc=(-300, 0, 0))
    burst(S['splash'], hit, (AX + 3.8, 0.0, 0.3), s1('bomb') - hit - 4, 1.6)
    put(kid, f, AX - 1.0, 0.0, e='scared', head=(-0.4, -0.5, 0))
    hop(kid, hit, s1('bomb') - 1, (AX - 1.0, 0.0, 0.0), (AX - 5.0, -1.0, 0.0), 2.6, spin=0.0)
    kid.expr(hit, 'shock'); kid.pose(min(hit + 2, s1('bomb')), arm_l=(2.4, 0.9), arm_r=(2.4, 0.9), leg_l=0.6, leg_r=-0.6)
    ant_put('a0', f, AX + 3.0, 1.0, 0, -0.4)
    a0 = ANT_PARTS['a0'][0]
    key(a0, hit, loc=(AX + 3.0, 1.0, 0)); key(a0, (hit + s1('bomb')) // 2, loc=(AX + 6.5, 1.0, 4.5), rot=(2.0, 0, -0.4)); key(a0, s1('bomb') - 1, loc=(AX + 8.5, 1.0, 0), rot=(3.14, 0, -0.4))
    p, t = (AX - 0.5, -17, 5.0), (AX, 0, 3.4)
    shot('bomb', p, t, lens=30)
    shake('bomb', hit, p, t, 1.0)

    f = s0('flood')
    for i in range(12):
        ant_put(ants[i], f, -300, -300 - i * 5)
    put(kid, f, AX + 2.0, -5.0, e='shock', fd=heading((AX + 2, -5, 0), (AX - 20, 8, 0)), arm_l=(1.5, 0.7), arm_r=(1.5, 0.7))
    key(fl, f - 1, loc=(AX - 90, 8, 0)); key(fl, f, loc=(AX - 18, 8, 0)); key(fl, s1('flood'), loc=(AX - 7, 8, 0))
    key(fl, s0('leaf') - 1, loc=(AX - 7, 8, 0))
    for i, (x, y) in enumerate([(-1, 6), (1.5, 9), (-3, 12)]):
        ant_walk(ants[i], f, s1('flood'), (AX + x, y), (AX + x + 9, y + 4))
    shot('flood', (AX + 17, -14, 11), (AX - 6, 7, 1.0), (AX + 14, -12, 9), (AX - 2, 8, 1.0), lens=30)
    f = s0('babies')
    for i in range(12):
        ant_put(ants[i], f, -300, -300 - i * 5)
    put(kid, f, -300, 0)
    for i, (x, y, z) in enumerate([(-1.6, 0.0, 0), (0.1, -0.7, 0), (1.7, 0.1, 0), (-0.8, 0.9, 0.9), (0.9, 1.0, 0.9), (-3.0, -0.9, 0), (3.0, -0.8, 0), (0.1, 1.6, 1.8)]):
        ant_put(babies[i], f, AX + 13 + x, 13.6 + y, z, (i - 3) * 0.12, 0.62)
        ant_jump(babies[i], f, s1('babies'), 0.3, 8, i % 4)
    ant_put('a5', f, AX + 8.6, 13.0, 0, 0.7); ant_look('a5', f + 6, -0.2, 0.8)
    shot('babies', (AX + 9.0, 1.5, 4.6), (AX + 13, 14.5, 1.3), (AX + 10.5, 5.0, 3.6), (AX + 13, 14.5, 1.2), lens=38)

    # plan A: leaf
    f = s0('leaf')
    key(fl, f, loc=(AX - 14, 8, 0)); key(fl, s1('steal'), loc=(AX - 9, 8, 0))
    put(kid, f, AX - 1.0, -2.0, e='angry', fd=-0.6, arm_l=(2.7, 0.25), arm_r=(2.7, 0.25))
    key(lf, f - 1, loc=(-300, 0, 0)); key(lf, f, loc=(AX - 1.0, -2.0, 4.6), rot=(0.25, 0, 0))
    ant_put('a0', f, AX + 3.0, -0.6, 0, -0.7); ant_put('a1', f, AX + 4.6, 1.6, 0, -0.9)
    for i in range(5):
        ant_put(ants[2 + i], f, -300, -300 - i * 5)
    shot('leaf', (AX - 6, -14, 4.2), (AX - 1, -1.5, 3.4), (AX - 5.2, -12.5, 4.0), (AX - 1, -1.5, 3.5), lens=34)
    f = s0('steal')
    gust = F(W(15, 'stole'))
    key(lf, gust - 4, loc=(AX - 1.0, -2.0, 4.6), rot=(0.25, 0, 0))
    key(lf, gust + 6, loc=(AX + 3.5, 0.0, 9.0), rot=(1.2, 1.5, 0.8))
    key(lf, s1('steal'), loc=(AX + 16, 8.0, 14.0), rot=(3.0, 4.0, 2.0))
    kid.expr(gust, 'shock'); kid.pose(gust + 2, arm_l=(2.0, 0.9), arm_r=(2.2, 1.2), head=(-0.3, -0.6, 0), torso=(0, 0.35))
    shot('steal', (AX - 4, -18, 4.0), (AX + 1, 0, 5.4), (AX - 3.4, -17, 4.0), (AX + 3, 1, 6.4), lens=30)

    # plan B: pebble wall
    f = s0('wall')
    tele(lf, f, (-300, 0, 0))
    for o, p_ in S['wall']:
        tele(o, f, (-300, 0, 0))
    for i, (o, p_) in enumerate(S['wall']):
        t_ = f + int(i * 0.65)
        key(o, t_ - 1, loc=(-300, 0, 0)); key(o, t_, loc=(p_[0], p_[1], p_[2] + 4.0)); key(o, t_ + 4, loc=p_)
    key(fl, f - 1, loc=(AX - 9, 8, 0)); key(fl, f, loc=(AX - 18, 8, 0)); key(fl, s1('wall'), loc=(AX - 9, 8, 0))
    put(kid, f, AX + 2.0, 3.0, e='smirk', fd=-0.9, arm_r=(1.4, 0.2))
    ant_put('a0', f, AX + 1.0, 7.0, 0, -1.3); ant_put('a1', f, AX + 1.4, -0.4, 0, -1.1); ant_put('a2', f, AX + 3.6, 9.4, 0, -1.4)
    ant_walk('a2', f, s1('wall'), (AX + 7, 8.0), (AX + 0.4, 9.0))
    shot('wall', (AX + 12, -13, 9.0), (AX - 3, 5, 1.2), (AX + 10.5, -12, 8.0), (AX - 3, 5, 1.2), lens=32)
    f = s0('ate')
    br = F(W(16, 'ate'))
    key(fl, f, loc=(AX - 7.5, 8, 0)); key(fl, br, loc=(AX - 4.0, 8, 0)); key(fl, s1('ate'), loc=(AX + 4.0, 8, 0))
    for i, (o, p_) in enumerate(S['wall']):
        key(o, br - 2 + (i % 4), loc=p_)
        key(o, min(br + 10 + (i % 4), s1('ate') - 2), loc=(p_[0] + 4 + (i % 5), p_[1] + ((i % 3) - 1) * 3, p_[2] + 3 + (i % 4)))
        key(o, s1('ate'), loc=(p_[0] + 7 + (i % 5) * 1.4, p_[1] + ((i % 3) - 1) * 4, 0.5))
    burst(S['splash'], br, (AX - 3.0, 4.0, 1.0), s1('ate') - br - 4, 1.8); burst(S['splash2'], br + 1, (AX - 2.0, 10.0, 1.0), s1('ate') - br - 5, 1.6)
    put(kid, f, AX + 2.6, 2.0, e='shock', fd=-1.2)
    hop(kid, br, min(br + 12, s1('ate') - 1), (AX + 2.6, 2.0, 0.0), (AX + 7.0, 0.0, 0.0), 2.0, fd=-1.2)
    kid.pose(br + 2, arm_l=(2.4, 0.8), arm_r=(2.4, 0.8), leg_l=0.7, leg_r=-0.5)
    p, t = (AX + 13, -14, 6.0), (AX - 1, 4, 2.0)
    shot('ate', p, t, lens=30)
    shake('ate', br, p, t, 0.8)

    # everyone looks at me
    f = s0('looked')
    for o, p_ in S['wall']:
        tele(o, f, (-300, 0, 0))
    key(fl, f - 1, loc=(AX + 4, 8, 0)); key(fl, f, loc=(AX - 90, 8, 0))
    put(kid, f, -300, 0)
    k_ = 0
    for row in range(5):
        for col in range(7 + row):
            if k_ >= 40:
                break
            x = (col - (6 + row) / 2) * 1.9 + (row % 2) * 0.4; y = 1.0 + row * 2.6
            o = crowd[k_]
            tele(o, f, (AX + x, y, 0.0), (0, 0, heading((x, y, 0), (0, -9, 0))), (0.9, 0.9, 0.9))
            k_ += 1
    for i in range(12):
        ant_put(ants[i], f, -300, -300 - i * 5)
    shot('looked', (AX, -10, 6.0), (AX, 3.0, 0.8), (AX, -7.6, 4.6), (AX, 3.0, 1.0), lens=30)
    f = s0('noplan')
    for o in crowd[:40]:
        tele(o, f, (-300, -200, 0))
    put(kid, f, AX, 0.0, e='scared')
    kid.expr(F(W(17, 'C')), 'sad'); kid.shiver(f + 3, s1('noplan') - 4, 0.05)
    ant_put('a0', f, AX - 2.8, 2.4, 0, 0.5); ant_put('a1', f, AX + 2.8, 2.6, 0, -0.5); ant_put('a2', f, AX + 0.6, 4.6, 0, 0)
    shot('noplan', (AX + 0.4, -9.5, 3.4), (AX, 0, 2.6), (AX + 0.2, -7.0, 3.1), (AX, 0, 2.6), lens=42)

    # ============ the drain
    f = s0('saw')
    rain_run(GX, f, storm_end)
    for i in range(12):
        ant_put(ants[i], f, -300, -300 - i * 5)
    put(kid, f, GX - 7.4, 2.0, z=1.4, fd=heading((GX - 7.4, 2, 0), (GX, 28, 0)), e='sad')
    kid.expr(f + 8, 'shock'); kid.pose(f + 10, arm_r=(1.65, 0.0))
    ant_put('a0', f, GX - 10.4, 1.6, 1.4, heading((GX - 10.4, 1.6, 0), (GX, 28, 0)))
    key(gw, f - 1, loc=(GX, 0, -1.0)); key(gw, f, loc=(GX, 0, 0.35))
    shot('saw', (GX - 12.0, -12.0, 7.0), (GX - 3.0, 14, 1.8), (GX - 11.0, -8.0, 6.2), (GX - 2.0, 18, 1.8), lens=30)
    f = s0('clog')
    put(kid, f, -300, 0)
    key(gw, f, loc=(GX, 0, 0.2)); key(gw, s1('clog'), loc=(GX, 0, 0.95))
    key(wr, f, loc=(GX, 28.6, 2.2))
    shot('clog', (GX + 7.0, 6.0, 9.0), (GX, 29, 2.0), (GX + 3.0, 14.0, 5.6), (GX, 29, 2.0), lens=36)

    f = s0('hop')
    key(gw, f, loc=(GX, 0, 0.6))
    key(stick, f - 1, loc=(-300, 0, 0)); key(stick, f, loc=(GX - 2.6, -24.0, 1.1))
    hop(kid, f + 3, f + 20, (GX - 7.6, -28.0, 1.4), (GX - 2.6, -23.6, 1.35), 3.6, fd=PI)
    kid.expr(f, 'angry'); snap(kid, f + 3, arm_l=(2.4, 0.8), arm_r=(2.4, 0.8), leg_l=0.7, leg_r=-0.5)
    snap(kid, f + 21, arm_l=(0.2, 1.3), arm_r=(0.2, 1.3), leg_l=0.35, leg_r=-0.35)
    burst(S['splash'], f + 20, (GX - 2.6, -24, 1.0), 14, 1.0)
    shot('hop', (GX + 9.0, -36, 7.0), (GX - 4, -24, 2.4), (GX + 7.6, -34.5, 6.4), (GX - 3, -23, 2.4), lens=34)
    f = s0('surf')
    e_ = s1('surf')
    n = e_ - f
    y0, y1 = -30.0, 18.0
    kid.place(f, GX - 2.6, y0, PI, z=1.35, rx=0.0); snap(kid, f, arm_l=(0.2, 1.3), arm_r=(0.2, 1.3), leg_l=0.35, leg_r=-0.35)
    kid.expr(f, 'happy')
    for i in range(1, n + 1):
        u = i / n
        x = GX + 2.8 * math.sin(u * 2 * PI - PI / 2); y = y0 + (y1 - y0) * u
        z = 1.35 + 0.25 * math.sin(i * 0.9)
        kid._key_state(f + i, [x, y, z, 0.0, PI - 0.3 * math.cos(u * 2 * PI - PI / 2)]); kid.state = [x, y, z, 0.0, PI]
        key(stick, f + i, loc=(x, y, z - 0.25), rot=(0, 0.12 * math.cos(u * 2 * PI), -0.3 * math.cos(u * 2 * PI - PI / 2)))
        cam.cam.location = (GX + 2.0 * math.sin(u * 2 * PI - PI / 2) + 2.0, y - 14, 7.0); cam.cam.keyframe_insert('location', frame=f + i)
        cam.tgt.location = (x * 0.6 + GX * 0.4, y + 6, 2.2); cam.tgt.keyframe_insert('location', frame=f + i)
    cam.cam.location = (GX - 0.0, y0 - 14, 7.0); cam.cam.keyframe_insert('location', frame=f)
    cam.tgt.location = (GX - 1.6, y0 + 6, 2.2); cam.tgt.keyframe_insert('location', frame=f)
    cam.data.lens = 28; cam.data.keyframe_insert('lens', frame=f); cam.data.keyframe_insert('lens', frame=e_)
    for i in range(0, n + 1, 4):
        tele(gw, f + i, (GX, (i % 8) * 0.5, 0.6))

    f = s0('pull')
    tele(stick, f, (-300, 0, 0)); tele(gw, f, (GX, 0, 0.85))
    put(kid, f, GX - 4.6, 26.6, z=1.5, fd=heading((GX - 4.6, 26.6, 0), (GX - 4.0, 29, 0)), e='angry', arm_l=(1.5, -0.1), arm_r=(1.5, -0.1), torso=(-0.25, 0), leg_l=0.3, leg_r=-0.2)
    kid.shiver(F(W(20, 'and')), s1('pull'), 0.06)
    key(wr, f, loc=(GX, 28.6, 2.2))
    shot('pull', (GX - 13.0, 13.0, 6.0), (GX - 2.4, 28, 2.6), (GX - 11.6, 15.0, 5.4), (GX - 2.6, 28, 2.6), lens=36)
    f = s0('strain')
    put(kid, f, GX - 4.6, 26.6, z=1.5, fd=heading((GX - 4.6, 26.6, 0), (GX - 4.0, 29, 0)), e='shock', arm_l=(1.5, -0.1), arm_r=(1.5, -0.1), torso=(-0.4, 0), leg_l=0.5, leg_r=-0.2)
    kid.shiver(f + 1, s1('strain') - 1, 0.09)
    for i in range(0, s1('strain') - f, 3):
        kid.expr(f + i, 'angry' if (i // 12) % 2 == 0 else 'closed')
    shot('strain', (GX - 10.5, 22.0, 5.6), (GX - 4.4, 27.2, 4.0), (GX - 9.4, 22.8, 5.2), (GX - 4.4, 27.2, 3.9), lens=42)

    # ants grab on
    f = s0('leg')
    put(kid, f, GX - 2.0, 25.4, z=1.6, fd=PI, e='angry', arm_l=(1.6, -0.1), arm_r=(1.6, -0.1), torso=(-0.3, 0))
    g1 = F(W(21, 'An'))
    ant_walk('a0', f, g1, (GX - 2.0, 15.0), (GX - 2.0, 23.4), fd=PI, z=1.0)
    kid.expr(g1, 'shock'); kid.pose(g1, head=(0.35, 0.7, 0))
    shot('leg', (GX - 13.0, 16.0, 5.0), (GX - 2.0, 23.0, 2.4), (GX - 11.8, 16.6, 4.6), (GX - 2.0, 23.0, 2.4), lens=36)
    f = s0('leg2')
    ant_put('a0', f, GX - 2.0, 23.4, 1.0, PI)
    ant_walk('a1', f, f + 12, (GX - 2.0, 15.0), (GX - 2.0, 20.8), fd=PI, z=1.0)
    ant_walk('a2', f, f + 22, (GX - 2.0, 9.0), (GX - 2.0, 18.2), fd=PI, z=1.0)
    kid.expr(f, 'happy')
    shot('leg2', (GX - 15.0, 12.0, 6.0), (GX - 2.0, 21.0, 2.0), (GX - 15.0, 8.0, 7.0), (GX - 2.0, 18.0, 2.0), lens=34)
    f = s0('chain')
    for i in range(3):
        ant_put(ants[i], f, GX - 2.0, 23.4 - i * 2.6, 1.0, PI)
    for i in range(48):
        u = i
        y = 15.6 - u * 2.5; x = GX - 2.0 + 2.8 * math.sin(u * 0.22)
        o = crowd[i]
        tele(o, f, (x, y, 0.9), (0, 0, PI - 0.55 * math.cos(u * 0.22) * 0.4), (1, 1, 1))
    kid.expr(f, 'angry')
    shot('chain', (GX + 14, 33, 15), (GX - 2, 6, 0.5), (GX + 17, 22, 22), (GX - 2, -8, 0.5), lens=28)
    f = s0('heave')
    pl_ = F(W(22, 'PULLED'))
    for i in range(3):
        o = ANT_PARTS[ants[i]][0]
        key(o, pl_ - 6, loc=(GX - 2.0, 23.4 - i * 2.6, 1.0)); key(o, pl_, loc=(GX - 2.0, 22.4 - i * 2.6, 1.0))
    kid.pose(f, arm_l=(1.6, -0.1), arm_r=(1.6, -0.1), torso=(-0.3, 0))
    kid._key_state(pl_ - 6, kid.state); kid._key_state(pl_, [GX - 2.0, 24.4, 1.6, 0.0, PI]); kid.state = [GX - 2.0, 24.4, 1.6, 0.0, PI]
    kid.pose(pl_, torso=(-0.55, 0))
    key(wr, f, loc=(GX - 1.0, 28.4, 2.6), rot=(0, 0, 0)); key(wr, pl_ - 6, loc=(GX - 1.0, 28.4, 2.6)); key(wr, pl_, loc=(GX - 1.2, 27.3, 2.8), rot=(0, 0.2, 0))
    shot('heave', (GX - 14, 14, 7.0), (GX - 1, 23, 2.6), (GX - 11.5, 17, 5.6), (GX - 1, 25, 2.8), lens=34)

    # POP
    f = s0('pop')
    for i in range(3):
        ant_put(ants[i], f, GX - 5.0, 17.0 - i * 3.0, 1.0, PI, rx=-0.5)
    for o in crowd[:48]:
        tele(o, f, (-300, -200, 0))
    key(wr, f, loc=(GX - 1.2, 27.3, 2.8), rot=(0, 0.2, 0)); key(wr, f + 14, loc=(GX - 3.0, 16.0, 11.0), rot=(3.0, 2.0, 1.0)); key(wr, s1('pop'), loc=(GX - 8.0, 2.0, 2.0), rot=(5.0, 4.0, 2.0))
    burst(S['splash'], f, (GX, 28, 1.0), 20, 2.2); burst(S['splash2'], f + 6, (GX + 2, 27, 1.0), 18, 1.6)
    put(kid, f, GX - 2.0, 22.0, z=2.0, fd=PI, e='happy', arm_l=(2.6, 0.7), arm_r=(2.6, 0.7), leg_l=0.6, leg_r=-0.6)
    for i in range(0, s1('pop') - f + 1, 3):
        tele(gw, f + i, (GX, (i % 9) * 0.6, 0.9 - 1.3 * i / max(1, s1('pop') - f)))
    p, t = (GX - 11, 4.0, 10.0), (GX - 0.5, 24, 3.0)
    shot('pop', p, t, lens=30)
    shake('pop', f, p, t, 0.9)
    f = s0('almost')
    tele(wr, f, (-300, 0, 0)); tele(gw, f, (GX, 0, 0.2))
    lie2 = [GX - 2.0, 27.0, 2.3, PI / 2, PI]
    put(kid, f, lie2[0], lie2[1], z=lie2[2], fd=PI, rx=PI / 2, e='scared', arm_l=(2.9, 0.2), arm_r=(2.9, 0.2), head=(-1.0, 0.9, 0))
    tug = F(W(24, 'But'))
    for i in range(3):
        ant_put(ants[i], f, GX - 2.0, 25.6 - i * 2.6, 1.3, PI)
    kid._key_state(tug, lie2); back = [GX - 2.0, 23.6, 2.3, PI / 2, PI]
    kid._key_state(s1('almost'), back); kid.state = list(back)
    for i in range(3):
        key(ANT_PARTS[ants[i]][0], tug, loc=(GX - 2.0, 25.6 - i * 2.6, 1.3)); key(ANT_PARTS[ants[i]][0], s1('almost'), loc=(GX - 2.0, 22.2 - i * 2.6, 1.3))
    for i in range(3, s1('almost') - f, 5):
        kid.pose(f + i, leg_l=0.3 if (i // 5) % 2 else -0.3, leg_r=-0.3 if (i // 5) % 2 else 0.3)
    kid.expr(F(W(24, 'NOT')), 'smile')
    for i in range(0, s1('almost') - f + 1, 4):
        tele(gw, f + i, (GX, (i % 8) * 0.6, 0.2))
    shot('almost', (GX - 14.0, 21.0, 9.0), (GX - 2.0, 26.6, 2.4), (GX - 13.0, 19.0, 8.0), (GX - 2.0, 25.0, 2.4), lens=36)

    # ============ sunshine again
    f = s0('safe')
    day(f, 'sun')
    put(kid, f, AX + 8.0, 12.0, fd=-0.9, e='happy', arm_r=(2.6, 0.3))
    for i in range(8):
        x, y, z = [(-1.6, 0.0, 0), (0.1, -0.7, 0), (1.7, 0.1, 0), (-0.8, 0.9, 0.9), (0.9, 1.0, 0.9), (-3.0, -0.9, 0), (3.0, -0.8, 0), (0.1, 1.6, 1.8)][i]
        ant_put(babies[i], f, AX + 13 + x, 13.6 + y, z, (i - 3) * 0.12, 0.62)
        ant_jump(babies[i], f, s1('safe'), 0.5, 8, i % 4)
    for i in range(12):
        ant_put(ants[i], f, -300, -300 - i * 5)
    ant_put('a0', f, AX + 17.6, 12.0, 0, -0.7); ant_jump('a0', f, s1('safe'), 0.7)
    shot('safe', (AX + 14.0, -1.0, 6.4), (AX + 12.5, 13, 1.6), (AX + 13.6, 3.0, 5.0), (AX + 12, 13, 1.7), lens=36)
    f = s0('huge')
    put(kid, f, AX, -2.0, e='neutral', fd=0.0)
    kid.expr(f + 8, 'shock'); kid.pose(F(W(25, 'cheering')), head=(-0.6, 0, 0))
    ant_put('a0', f, AX + 2.8, -1.0, 0, 0.1); ant_put('a1', f, AX - 2.8, -0.6, 0, -0.1); ant_look('a0', f + 10, -0.7); ant_look('a1', f + 12, -0.7)
    put(girl, f, AX - 18, 24, fd=0.35, e='happy', arm_l=(2.9, 0.4), arm_r=(2.9, 0.4))
    put(boss, f, AX + 2, 34, e='happy', arm_l=(2.9, 0.3), arm_r=(2.9, 0.3))
    put(mail, f, AX + 22, 26, fd=-0.35, e='happy', arm_l=(2.9, 0.4), arm_r=(2.9, 0.4))
    for k, c in enumerate((girl, boss, mail)):
        for i in range(6, s1('huge') - f, 8):
            c.pose(f + i + k, arm_l=(2.9, 0.2 if (i // 8) % 2 else 0.6), arm_r=(2.9, 0.2 if (i // 8) % 2 else 0.6))
    shot('huge', (AX + 1.0, -14, 1.6), (AX, 4, 6.0), (AX + 1.5, -27, 2.4), (AX, 20, 14.0), lens=26)

    f = s0('street')
    put(girl, f, -13, 14, fd=0.3, e='happy', arm_l=(2.9, 0.4), arm_r=(2.9, 0.4))
    put(boss, f, 1, 20, e='happy', arm_l=(2.9, 0.3), arm_r=(2.9, 0.3))
    put(mail, f, 16, 14, fd=-0.3, e='happy', arm_l=(2.9, 0.4), arm_r=(2.9, 0.4))
    put(teach, f, -27, 28, fd=0.45, e='smile'); put(sit, f, 30, 28, fd=-0.45, e='happy')
    teach.wave(f, s1('street'), 'r'); sit.wave(f + 3, s1('street'), 'r')
    for k, c in enumerate((girl, boss, mail)):
        for i in range(2, s1('street') - f, 8):
            c.pose(f + i + k * 2, arm_l=(2.9, 0.2 if (i // 8) % 2 else 0.65), arm_r=(2.9, 0.2 if (i // 8) % 2 else 0.65))
    put(kid, f, -300, 0)
    confetti_run(S, 0, f, s1('street'))
    for i in range(12):
        ant_put(ants[i], f, -300, -300 - i * 5)
    shot('street', (-8, -54, 7.0), (0, 14, 13), (4, -50, 9.0), (1, 14, 13), lens=30)
    f = s0('both')
    put(kid, f, 0.0, -4.0, z=1.9, e='smirk', fd=0.0, arm_l=(0.0, 0.7), arm_r=(0.0, 0.7), head=(-0.15, 0, 0))
    kid.expr(F(W(26, 'BOTH')), 'happy'); kid.pose(F(W(26, 'BOTH')), arm_l=(2.9, 0.45), arm_r=(2.9, 0.45))
    vis(S['bothcap'], f, True)
    for i, x in enumerate((-4.6, 4.6, -7.4, 7.4)):
        ant_put(ants[i], f, x, -4.0 + (i > 1) * 1.6, 0, x * -0.03)
        ant_jump(ants[i], f, s1('both'), 0.8, 10, i * 2)
    shot('both', (2.6, -18, 2.4), (0, -3, 4.8), (1.6, -15, 2.2), (0, -3, 5.0), lens=34)

    # medal
    f = s0('medal')
    for i in range(12):
        ant_put(ants[i], f, -300, -300 - i * 5)
    put(kid, f, 0.0, -4.0, z=1.9, e='shock', fd=PI, head=(-0.65, 0, 0))
    put(boss, f, 0, 17, e='smile', arm_l=(1.5, -0.3), arm_r=(1.5, -0.3), torso=(0.45, 0), head=(0.2, 0, 0))
    put(girl, f, -19, 19, fd=0.4, e='happy'); put(mail, f, 20, 19, fd=-0.4, e='happy'); put(teach, f, -300, 60); put(sit, f, -300, 90)
    boss.talk(f, s1('medal'), 'smile')
    shot('medal', (9, -26, 7.0), (0, 4, 10), (7, -23, 6.0), (0, 4, 10), lens=28)
    f = s0('give')
    put(boss, f, 0, 17, e='happy', arm_l=(1.9, -0.3), arm_r=(1.9, -0.3), torso=(0.55, 0), head=(0.3, 0, 0))
    put(kid, f, 0.0, -4.0, z=1.9, e='happy', fd=0.0, arm_l=(2.7, 0.3), arm_r=(2.7, 0.3))
    key(med, f - 1, loc=(-300, 0, 0)); key(med, f, loc=(0.0, -3.4, 18.0), rot=(PI / 2, 0, 0), scale=(0.62, 0.62, 0.62))
    key(med, s1('give'), loc=(0.0, -3.6, 9.6), rot=(PI / 2, 0, 0))
    kid.expr(f + 16, 'neutral'); kid.pose(f + 18, head=(-0.5, 0, 0), arm_l=(2.9, 0.4), arm_r=(2.9, 0.4))
    shot('give', (5, -24, 3.0), (0, -2, 9.0), (4, -21, 2.8), (0, -3, 7.0), lens=30)
    f = s0('big')
    fall = f + 8
    vis(hat, fall, False)
    med_at = (0.0, -3.2, 3.05)
    key(med, f, loc=(0.0, -3.5, 9.0), rot=(PI / 2, 0, 0)); key(med, fall, loc=med_at, rot=(0, 0, 0))
    key(med, fall + 3, loc=(0.0, -3.2, 3.6)); key(med, fall + 6, loc=med_at)
    put(kid, f, 0.0, -4.0, z=1.9, e='shock', arm_l=(2.9, 0.4), arm_r=(2.9, 0.4))
    lie = [0.0, -2.65, 2.15, -PI / 2, PI]
    kid._key_state(f + 2, kid.state); kid._key_state(fall, lie); kid.state = list(lie)
    kid.pose(fall, arm_l=(0.0, 2.3), arm_r=(0.0, 2.3), leg_l=0.15, leg_r=-0.1, head=(0.15, 0, 0))
    p, t = (6.5, -17, 11.0), (0, -4, 2.6)
    shot('big', p, t, lens=36)
    shake('big', fall, p, t, 0.8, 36)
    f = s0('cant')
    put(kid, f, lie[0], lie[1], z=lie[2], fd=PI, rx=-PI / 2, e='sad', arm_l=(0.0, 2.3), arm_r=(0.0, 2.3), head=(0.15, 0, 0))
    key(med, f, loc=med_at, rot=(0, 0, 0))
    kid.talk(f, s1('cant') - 2, 'sad')
    for i in range(6, s1('cant') - f, 6):
        k_ = (i // 6) % 2
        kid.pose(f + i, arm_l=(0.5 if k_ else 0.0, 2.3), arm_r=(0.0 if k_ else 0.5, 2.3))
    shot('cant', (1.6, 2.2, 15.0), (0, -4.2, 2.2), (1.0, 0.8, 13.0), (0, -4.6, 2.3), lens=42)

    f = s0('days')
    day(f, 'gold')
    put(boss, f, -300, 150); put(girl, f, -300, 120); put(mail, f, -300, 30)
    pushers = [(-3.2, -3.6), (-3.0, -1.6), (3.2, -3.6), (3.0, -1.6), (-1.0, -0.2), (1.2, -0.2)]
    for i, (x, y) in enumerate(pushers):
        ant_put(ants[i], f, x, y, 0.0, heading((x, y, 0), (0, -3.2, 0)), 1.0, rx=-0.45)
        ant_jump(ants[i], f, NF, 0.35, 8, i)
    for i, x in enumerate((-2.0, 2.0)):
        ant_put(ants[6 + i], f, x, -4.6, 1.9, heading((x, -4.6, 0), (0, -3.0, 0)), 0.7)
        ant_jump(ants[6 + i], f, NF, 0.3, 8, 3 * i)
    for i in range(0, NF - f, 6):
        key(med, f + i, loc=(0.18 if (i // 6) % 2 else -0.18, -3.2, 3.05), rot=(0, 0.07 if (i // 6) % 2 else -0.07, 0))
    kid.expr(f, 'neutral')
    shot('days', (9, -17, 9.0), (0, -3.6, 2.4), (7.5, -15, 8.0), (0, -3.6, 2.4), lens=36)
    f = s0('end')
    kid.expr(f + 6, 'closed'); kid.expr(f + 24, 'smile')
    for i in range(12, 48):
        o = crowd[i]
        j = i - 12
        x = (j % 9 - 4) * 2.3 + (j // 9) * 0.4
        tele(o, f, (x * 1.3, 8.0 + (j // 9) * 3.4, 0.0), (0, 0, 0), (1, 1, 1))
        key(o, NF, loc=(x, 2.0 + (j // 9) * 3.0, 0.0))
    shot('end', (8, -16, 9.0), (0, -3.0, 2.6), (15, -33, 24), (0, 4.0, 2.0), lens=34)

    finalize()
    for e in RAIN:
        ad = e.animation_data
        if ad and ad.action:
            from kit import _fcurves
            for fc in _fcurves(ad.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'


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
