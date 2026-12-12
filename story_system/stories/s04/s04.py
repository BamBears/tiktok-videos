"""Story 4: Everything in This Town Is Tall (76 s). Blocky 3D open world.
Run: python3 s04.py render F0 F1 | still F,F,... | mids [NAMES] | cuts"""
import json, math, os, random, sys
sys.path.insert(0, '/home/claude/stories/kit')
from kit import *
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
DUR = TM['duration']
NF = int(math.ceil(DUR * FPS))
PI = math.pi
FONT_B = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'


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


# shot start times in seconds (audio.py imports them through cuts.json)
CUTS = [
    ('hook', 0.0), ('short', W(0, 'And')), ('door', L(1)), ('crack', W(1, 'I')), ('mail', L(2)), ('dogs', W(2, 'And')),
    ('lick', L(3)), ('wet', W(3, 'I')), ('school', L(4)), ('desk', W(4, 'just')), ('gym', L(5)), ('ball', W(5, "I'm")),
    ('mom', L(6)), ('dad', W(6, 'My', 1)), ('juice', L(7)), ('bellfar', L(8)), ('bellnear', W(8, 'bell')), ('wake', L(9)),
    ('sleep', W(9, 'No')), ('forever', W(9, 'FOREVER')), ('mayor', L(10)), ('dadtry', W(10, 'My')), ('acorn', L(11)),
    ('jam', W(11, 'jammed')), ('only', L(12)), ('look', L(13)), ('me', W(13, 'At')), ('keyhole', L(14)),
    ('gears', W(14, 'I', 1)), ('pound', W(14, 'My')), ('budge', L(15)), ('squish', W(15, 'And')), ('kickup', L(16)),
    ('kick', W(16, 'tiny')), ('bong', L(17)), ('hair', W(17, 'it')), ('cheer', L(18)), ('finger', W(18, 'The', 1)),
    ('said', L(19)), ('missing', W(19, 'This')), ('mydoor', L(20)), ('name', W(20, 'With')), ('room', L(21)),
    ('cake', W(21, 'and')), ('morning', L(22)), ('giants', W(22, 'wakes')), ('dogback', L(23)), ('lick2', W(23, 'licks')),
    ('every', W(23, 'Every'))]
C = dict(CUTS)
NAMES = [n for n, _ in CUTS]


def F(t):
    return int(round(t * FPS)) + 1


def s0(k):
    return 1 if k == NAMES[0] else F(C[k]) + 1


def s1(k):
    i = NAMES.index(k)
    return NF if i == len(NAMES) - 1 else F(CUTS[i + 1][1])


# ------------------------------------------------------------------ textures
def tex_sign(name, lines, bg='#ffffff', fg='#222222', W_=512, H=256, size=90, border=None):
    p = f'{TEX}/{name}.png'
    im = Image.new('RGB', (W_, H), bg); d = ImageDraw.Draw(im)
    if border:
        d.rectangle((6, 6, W_ - 7, H - 7), outline=border, width=14)
    fnt = ImageFont.truetype(FONT_B, size)
    y = (H - len(lines) * size * 1.15) / 2
    for ln in lines:
        w = d.textlength(ln, font=fnt); d.text(((W_ - w) / 2, y), ln, font=fnt, fill=fg); y += size * 1.15
    im.save(p)
    return p


def tex_glyph(name, txt, col):
    p = f'{TEX}/{name}.png'
    S = 256; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fnt = ImageFont.truetype(FONT_B, 210 if len(txt) == 1 else 66)
    w = d.textlength(txt, font=fnt)
    d.text(((S - w) / 2, -16 if len(txt) == 1 else 82), txt, font=fnt, fill=col, stroke_width=12, stroke_fill='#1b2250')
    im.save(p)
    return p


def sign(path, w, h, loc, key, emit=0.25, rot=None):
    m = mat('#ffffff', 0.6, path, alpha_tex=True, emit=emit, key=('img', key))
    o = plane(key, w, h, loc, m)
    if rot:
        o.rotation_euler = rot
    return o


# ------------------------------------------------------------------ helpers
def vis(o, f, on):
    o.hide_render = not on; o.keyframe_insert('hide_render', frame=f)


def visg(objs, f, on):
    for o in objs:
        for oo in [o] + list(o.children_recursive):
            if oo.type == 'MESH':
                vis(oo, f, on)


def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None:
        o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None:
        o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None:
        o.scale = scale; o.keyframe_insert('scale', frame=f)


def snap(c, f, **kw):
    """Pose change as a hard cut at frame f (holds the old pose through f-1)."""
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


def hop(c, f0, f1, p0, p1, height, spin=0.0, fd=0.0):
    """Jump along an arc from p0 to p1."""
    if c.last_root < f0 - 1:
        c._key_state(f0 - 1, c.state)
    n = max(1, f1 - f0)
    for i in range(0, n + 1):
        u = i / n
        st = [p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u,
              p0[2] + (p1[2] - p0[2]) * u + height * 4 * u * (1 - u), spin * u, fd]
        c._key_state(f0 + i, st); c.state = st


def tree(x, y, s, rnd):
    tr = mat('#7a4a28', 0.9)
    lf = mat(['#2f9a50', '#3bab5c', '#278a46'][rnd.randrange(3)], 0.9)
    box('trunk', (3 * s, 3 * s, 14 * s), (x, y, 7 * s), tr, 0.3)
    box('leaves', (13 * s, 13 * s, 10 * s), (x, y, 18 * s), lf, 1.2)
    box('leaves2', (8 * s, 8 * s, 6 * s), (x, y, 26 * s), lf, 0.9)


def cloud(x, y, z, s):
    m = mat('#ffffff', 1.0, emit=0.35, key=('cloud',))
    for dx, dz, r in ((0, 0, 1.0), (1.1, -0.15, 0.75), (-1.1, -0.2, 0.7), (0.4, 0.5, 0.7)):
        sphere('cloud', r * s, (x + dx * s, y, z + dz * s), m, scale=(1.2, 0.8, 0.8))


def meadow(cx, cy, rnd, sx=500, sy=460, tufts=260):
    g = mat('#58b45a', 0.95, tex_polka('grass_s04', '#58b45a', '#69c468', 14, 0.16), scale=0.12)
    box('ground', (sx, sy, 0.4), (cx, cy, -0.2), g, 0)
    cols = ['#ff7aa8', '#ffe05a', '#ffffff', '#a77bff', '#ff9a4a']
    for _ in range(tufts):
        x = cx + rnd.uniform(-38, 38); y = cy + rnd.uniform(-95, 40)
        if abs(x - cx) < 9:
            continue
        if rnd.random() < 0.45:
            box('stem', (0.1, 0.1, 0.6), (x, y, 0.3), mat('#2f8a44', 0.9), 0)
            sphere('bloom', 0.28, (x, y, 0.72), mat(cols[rnd.randrange(5)], 0.6))
        else:
            box('tuft', (0.35, 0.35, rnd.uniform(0.3, 0.8)), (x, y, 0.2), mat('#3f9e48', 0.9), 0.05)


def sky_dress(cx, rnd):
    for x, y, z, s in ((-90, 250, 105, 14), (60, 270, 75, 11), (150, 220, 120, 16), (-170, 200, 60, 10),
                       (20, 290, 140, 13), (-40, 300, 45, 8)):
        cloud(cx + x, y, z, s)
    hm = mat('#4f9a86', 1.0); hm2 = mat('#6aa8a0', 1.0)
    for i, (x, y, a, b, h) in enumerate([(-150, 250, 90, 40, 45), (10, 300, 110, 40, 38), (160, 260, 80, 40, 52),
                                          (-240, 130, 70, 50, 35), (250, 140, 70, 50, 40)]):
        sphere('hill', 1.0, (cx + x, y, 0), hm if i % 2 else hm2, scale=(a, b, h))


def giant_house(x, y, col, roof, rz=0.0, w=22, h=30):
    e = empty('ghouse', (x, y, 0)); e.rotation_euler = (0, 0, rz)
    box('gh_body', (w, 16, h), (0, 0, h / 2), mat(col, 0.75), 0.4, e)
    for k in range(5):
        box('gh_roof', (w + 3 - k * (w / 5.2), 19, 3.0), (0, 0, h + 1.5 + k * 3.0), mat(roof, 0.7), 0.3, e)
    box('gh_door', (7, 0.6, 20), (-w * 0.22, -8.2, 10), mat('#8a4f2c', 0.6), 0.2, e)
    sphere('gh_knob', 0.6, (-w * 0.22 + 2.4, -8.9, 9), mat('#ffd24a', 0.3, metal=0.8), e)
    win = mat('#bfe8ff', 0.2, emit=0.7, key=('gwin',)); fr = mat('#ffffff', 0.5)
    for wx, wz in ((w * 0.24, 10), (w * 0.24, 22), (-w * 0.22, 26)):
        box('gh_win', (5.5, 0.4, 5.5), (wx, -8.1, wz), win, 0.1, e)
        box('gh_wh', (6.0, 0.6, 0.4), (wx, -8.2, wz), fr, 0.1, e)
        box('gh_wv', (0.4, 0.6, 6.0), (wx, -8.2, wz), fr, 0.1, e)
        box('gh_sill', (6.4, 1.2, 0.6), (wx, -8.4, wz - 3.1), fr, 0.15, e)
    return e


def mailbox(x, y, col, rz=0.0):
    e = empty('mbox', (x, y, 0)); e.rotation_euler = (0, 0, rz)
    box('mb_post', (1.8, 1.8, 20), (0, 0, 10), mat('#8a5a36', 0.8), 0.2, e)
    box('mb_box', (6, 8, 5), (0, 0, 22.5), mat(col, 0.45), 1.6, e)
    box('mb_flag', (0.5, 0.8, 4), (3.3, 1.5, 24.5), mat('#ffd23f', 0.5), 0.1, e)
    box('mb_flag2', (0.5, 2.4, 1.6), (3.3, 2.4, 25.9), mat('#ffd23f', 0.5), 0.1, e)
    box('mb_slot', (3.5, 0.2, 0.5), (0, -4.05, 23), mat('#222222', 0.5), 0, e)
    return e


def lamppost(x, y):
    m = mat('#39404f', 0.4)
    cyl('lp_pole', 0.6, 30, (x, y, 15), m)
    sphere('lp_lamp', 1.8, (x, y, 31), mat('#fff0b0', 0.3, emit=2.0, key=('lp',)))
    box('lp_cap', (3.6, 3.6, 0.8), (x, y, 33), m, 0.2)


def dog(name='dog'):
    e = empty(name, (0, 0, 0))
    fur = mat('#d89a52', 0.85); dark = mat('#8a5528', 0.85); light = mat('#f4dcb4', 0.85); blk = mat('#1b1718', 0.4)
    box(name + '_body', (7.5, 13, 7), (0, 6, 9.5), fur, 1.2, e)
    for lx in (-2.6, 2.6):
        for ly in (1.0, 11.0):
            box(name + '_leg', (2.2, 2.4, 6.5), (lx, ly, 3.25), fur, 0.4, e)
            box(name + '_paw', (2.6, 3.0, 1.2), (lx, ly - 0.3, 0.6), light, 0.3, e)
    box(name + '_tail', (1.4, 1.4, 6), (0, 13.0, 14), dark, 0.5, e, rot=(-0.6, 0, 0))
    head = empty(name + '_head', (0, -1.0, 11.0), e)
    box(name + '_skull', (7.4, 6.0, 6.6), (0, -1.5, 2.2), fur, 1.2, head)
    box(name + '_muzzle', (4.4, 3.0, 2.8), (0, -5.4, 0.8), light, 0.8, head)
    sphere(name + '_nose', 0.8, (0, -7.0, 1.9), blk, head)
    for sx in (-1.7, 1.7):
        sphere(name + '_eye', 0.75, (sx, -4.6, 3.6), blk, head)
        sphere(name + '_glint', 0.22, (sx - 0.2, -5.3, 3.95), mat('#ffffff', 0.3, emit=1.5, key=('glint',)), head)
    for sx in (-4.1, 4.1):
        box(name + '_ear', (1.3, 3.0, 5.4), (sx, -0.8, 2.0), dark, 0.6, head)
    tongue = box(name + '_tongue', (2.2, 0.7, 4.6), (0, -6.3, -0.6), mat('#ff6f8a', 0.35), 0.3, head, origin=(0, 0, -2.0))
    return e, head, tongue


def drops(name, rnd):
    e = empty(name, (0, 0, 0))
    m = mat('#7fd4ff', 0.1, emit=0.8, key=('drop',))
    for i in range(34):
        a = rnd.uniform(0, 2 * PI); r = rnd.uniform(0.75, 1.6)
        sphere(name + '_d%d' % i, rnd.uniform(0.05, 0.12), (r * math.cos(a), r * math.sin(a) * 0.6 - 0.3, rnd.uniform(0.2, 3.8)), m, e, scale=(1, 1, 1.7))
    box(name + '_puddle', (4.6, 3.6, 0.06), (0, 0, 0.05), mat('#8fdcff', 0.05, emit=0.25, key=('puddle',)), 0.02, e)
    return e


def gear(name, r, loc, col, teeth=12, th=1.0):
    e = empty(name, loc)
    m = mat(col, 0.35, metal=0.55)
    cyl(name + '_disc', r, th, (0, 0, 0), m, e, rot=(PI / 2, 0, 0), verts=40)
    for i in range(teeth):
        a = i / teeth * 2 * PI
        box(name + '_t', (r * 0.24, th, r * 0.3), (math.cos(a) * r * 1.06, 0, math.sin(a) * r * 1.06), m, 0.1, e, rot=(0, -a + PI / 2, 0))
    cyl(name + '_hub', r * 0.28, th + 0.3, (0, 0, 0), mat('#5a4a3a', 0.4, metal=0.6), e, rot=(PI / 2, 0, 0))
    for i in range(4):
        a = i / 4 * 2 * PI + 0.4
        cyl(name + '_hole', r * 0.13, th + 0.1, (math.cos(a) * r * 0.6, 0, math.sin(a) * r * 0.6), mat('#3a2f28', 0.8), e, rot=(PI / 2, 0, 0))
    return e


def spin(o, f0, f1, speed):
    """Rotate a gear about its axle (Y) at `speed` rad/s."""
    a0 = o.rotation_euler[1]
    key(o, f0, rot=(0, a0, 0))
    key(o, f1, rot=(0, a0 + speed * (f1 - f0) / FPS, 0))


def room_box(cx, w, back, front, h, wm, fm):
    D = back - front
    box('floor', (w + 0.4, D + 0.4, 0.4), (cx, (back + front) / 2, -0.2), fm, 0)
    box('wall_back', (w, 0.4, h), (cx, back, h / 2), wm, 0)
    box('wall_l', (0.4, D, h), (cx - w / 2, (back + front) / 2, h / 2), wm, 0)
    box('wall_r', (0.4, D, h), (cx + w / 2, (back + front) / 2, h / 2), wm, 0)


def confetti(cx, cy, z0, f0, f1, rnd, n=130, spread=18, size=0.5):
    cols = ['#ff5a7a', '#ffd23f', '#4ad6ff', '#7ee06a', '#b98bff', '#ffffff']
    out = []
    for i in range(n):
        m = mat(cols[i % 6], 0.5, emit=0.3, key=('conf', i % 6))
        x = cx + rnd.uniform(-spread, spread); y = cy + rnd.uniform(-spread * 0.7, spread * 0.5); z = z0 + rnd.uniform(-z0 * 0.6, z0)
        o = box('conf', (size, size * 0.15, size * 0.7), (x, y, z), m, 0)
        r = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))
        key(o, f0, loc=(x, y, z), rot=r)
        key(o, f1, loc=(x + rnd.uniform(-2, 2), y, z - 2.6 * (f1 - f0) / FPS), rot=(r[0] + 7, r[1] + 5, r[2] + 4))
        out.append(o)
    return out


# ------------------------------------------------------------------ sets
SX, GX, QX, RX = -900.0, 900.0, 2100.0, 2500.0     # school, gym, gear room, tiny room
TY = 120.0                                          # bell tower front plane is y = TY - 9


def build():
    sc = new_scene(NF, samples=3)
    try:
        sc.cycles.use_light_tree = False
    except Exception:
        pass
    world('#9ad4ff', 1.05)
    sc.view_settings.exposure = 0.3
    rnd = random.Random(11)
    S = dict(sc=sc)
    sun_o, _ = sun(3.2, (0.82, 0.1, -0.55), '#fff0d8', 0.12)
    sun_o2, _ = sun(0.8, (1.2, 0.0, 0.7), '#d8e6ff', 0.3)
    # ---------------- town
    meadow(0, 60, rnd)
    box('road', (16, 300, 0.1), (0, 0, 0.05), mat('#e3bd86', 0.95, tex_bricks('cobble_s04', '#d9ae78', '#b98f62'), scale=0.14), 0)
    sky_dress(0, rnd)
    for i, (x, y, c, r, rz) in enumerate([(-34, 34, '#ffb59a', '#c4473c', 0.45), (33, 40, '#9fd0f5', '#3d5fa8', -0.45),
                                          (-35, 74, '#ffe28a', '#3f8f6a', 0.5), (34, 82, '#d9b3ff', '#7a3f8f', -0.5),
                                          (40, -6, '#a8e6b0', '#c4473c', -0.8)]):
        giant_house(x, y, c, r, rz)
    for i in range(34):
        side = -1 if i % 2 else 1
        x = side * rnd.uniform(58, 120); y = rnd.uniform(-20, 180)
        s_ = rnd.uniform(0.8, 1.3)
        if -100 < x < -40 and y < 45:
            continue
        tree(x, y, s_, rnd)
    mailbox(-15, 26, '#e0473f', 0.25); mailbox(15, 52, '#3f6fe0', -0.25); mailbox(-15, 66, '#f08a2e', 0.25)
    mailbox(16, 20, '#3fae6a', -0.3)
    for y in (44, 96):
        lamppost(-12, y); lamppost(12.5, y + 6)
    # home house with a crack under the door
    hx, hy = -68.0, 24.0
    pink = mat('#ffc7a8', 0.75)
    box('home_l', (10, 3, 34), (hx - 11, hy, 17), pink, 0.3)
    box('home_r', (10, 3, 34), (hx + 11, hy, 17), pink, 0.3)
    box('home_top', (12, 3, 10), (hx, hy, 29), pink, 0.3)
    box('home_door', (11.8, 1.2, 19.5), (hx, hy - 0.6, 4.6 + 9.75), mat('#4f8fd8', 0.55), 0.2)
    for dz in (9.5, 18.5):
        box('home_panel', (8, 0.3, 6.5), (hx, hy - 1.3, dz), mat('#6aa6e8', 0.55), 0.3)
    sphere('home_knob', 0.8, (hx + 4, hy - 1.8, 13.5), mat('#ffd24a', 0.3, metal=0.8))
    box('home_dark', (12, 0.4, 4.8), (hx, hy + 1.4, 2.4), mat('#241a14', 1.0), 0)
    box('home_step', (16, 4, 0.3), (hx, hy - 3, 0.15), mat('#b9c0c8', 0.8), 0.05)
    box('home_mat', (3.4, 2.0, 0.08), (hx, hy - 3.2, 0.34), mat('#c8503c', 0.9), 0.02)
    for k in range(5):
        box('home_roof', (36 - k * 6.4, 8, 3), (hx, hy, 35.5 + k * 3), mat('#c4473c', 0.7), 0.3)
    sign(tex_sign('home_sign', ['HOME'], '#fff6d8', '#7a3b2e', 512, 200, 120, '#7a3b2e'), 4.6, 1.8, (hx - 9.5, hy - 1.7, 6.5), 'homesign')
    area((hx + 3, hy - 16, 7), 1500, 6, '#fff0dc', (hx, hy, 3))
    # juice box
    jb = empty('juicebox', (1.9, 0.2, 0))
    box('jb_body', (1.7, 1.2, 2.9), (0, 0, 1.45), mat('#ff8a2a', 0.45), 0.08, jb)
    j = sign(tex_sign('juice', ['JUICE'], '#ffffff', '#ff6a00', 512, 300, 140, '#ffb000'), 1.45, 0.85, (0, -0.63, 1.4), 'juiceface')
    j.parent = jb
    cyl('jb_straw', 0.09, 1.4, (0.35, 0, 3.4), mat('#ffffff', 0.4), jb, rot=(0, 0.45, 0))
    S['juice'] = jb
    # bell tower
    stone = mat('#e8d9bd', 0.8, tex_bricks('tower_s04', '#e8d9bd', '#c9b595'), scale=0.1)
    box('tw_body', (22, 18, 52), (0, TY, 26), stone, 0.3)
    box('tw_ledge', (27, 23, 2.5), (0, TY, 53), mat('#8a5a36', 0.7), 0.3)
    for px in (-10.5, 10.5):
        box('tw_pillar', (3, 3, 18), (px, TY - 7, 63), stone, 0.3)
        box('tw_pillar2', (3, 3, 18), (px, TY + 7, 63), stone, 0.3)
    box('tw_beam', (26, 20, 2), (0, TY, 73), mat('#8a5a36', 0.7), 0.3)
    for k in range(5):
        box('tw_roof', (27 - k * 5.2, 22 - k * 4.2, 3.4), (0, TY, 75.7 + k * 3.4), mat('#c4473c', 0.7), 0.3)
    bell = empty('bell', (0, TY - 4, 72))
    gold = mat('#f2b82e', 0.28, metal=0.85)
    sphere('bell_dome', 5.2, (0, 0, -6), gold, bell, scale=(1, 1, 0.9))
    cyl('bell_body', 5.2, 6, (0, 0, -9), gold, bell, verts=40)
    cyl('bell_lip', 6.4, 1.4, (0, 0, -12.3), gold, bell, verts=40)
    cyl('bell_yoke', 0.6, 3, (0, 0, -0.8), mat('#4a3a2a', 0.6), bell)
    sphere('bell_clap', 1.3, (0, 0, -13.6), mat('#8a6a20', 0.4, metal=0.8), bell)
    S['bell'] = bell
    cyl('clockf', 7.5, 0.6, (0, TY - 9.3, 39), mat('#fffaf0', 0.5, emit=0.2, key=('clockface',)), rot=(PI / 2, 0, 0), verts=48)
    cyl('clockr', 8.4, 0.4, (0, TY - 9.1, 39), mat('#8a5a36', 0.6), rot=(PI / 2, 0, 0), verts=48)
    box('clock_h', (0.7, 0.2, 4.4), (0, TY - 9.75, 41), mat('#222222', 0.4), 0.05)
    box('clock_m', (5.6, 0.2, 0.6), (2.6, TY - 9.75, 39), mat('#222222', 0.4), 0.05)
    for i in range(12):
        a = i / 12 * 2 * PI
        box('tick', (0.6, 0.2, 0.6), (6.3 * math.sin(a), TY - 9.75, 39 + 6.3 * math.cos(a)), mat('#c4473c', 0.5), 0.05)
    # big door with a kid-sized keyhole
    box('tdoor', (14, 0.8, 25), (0, TY - 9.3, 12.5), mat('#8a4f2c', 0.6, tex_planks('tdoor_s04', '#8a4f2c', 10, 4), scale=0.12), 0.2)
    box('tdoor_plate', (7, 0.3, 9), (0, TY - 9.8, 4.6), mat('#f2b82e', 0.3, metal=0.8), 0.5)
    cyl('kh_round', 1.7, 0.3, (0, TY - 10.0, 4.6), mat('#0e0a08', 1.0), rot=(PI / 2, 0, 0))
    box('kh_slot', (2.3, 0.3, 3.8), (0, TY - 10.0, 2.3), mat('#0e0a08', 1.0), 0)
    S['door_tiny'] = None
    # Z letters
    zm = mat('#ffffff', 0.5, tex_glyph('zz_s04', 'Z', '#ffffff'), alpha_tex=True, emit=1.2, key=('zz',))
    S['zs'] = []
    for i, (x, y, z, s) in enumerate([(-8, 10, 8, 3.0), (-5, 10, 12.5, 4.0), (-1, 10, 17, 5.0), (8, 26, 9, 3.5), (11, 26, 15, 4.5), (6, 26, 20, 3.0)]):
        S['zs'].append((plane('zletter%d' % i, s, s, (x, y, z), zm), (x, y, z)))
    # BONG + sound rings
    bm = mat('#ffffff', 0.5, tex_glyph('bong_s04', 'BONG!', '#ffd23f'), alpha_tex=True, emit=1.0, key=('bong',))
    S['bongtxt'] = plane('bongtxt', 24, 24, (0, TY - 24, 80), bm)
    rings = []
    for i in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=8 + i * 4.5, minor_radius=0.45, location=(0, TY - 6, 60), rotation=(PI / 2, 0, 0))
        o = bpy.context.object; o.name = 'ring%d' % i
        o.data.materials.append(mat('#fff3a0', 0.4, emit=2.0, key=('ring',)))
        rings.append(o)
    S['rings'] = rings
    # dog
    S['dog'], S['dhead'], S['tongue'] = dog()
    S['drops'] = drops('drops', rnd)
    S['conf'] = confetti(0, 40, 26, F(C['cheer']), F(C['said']) + 20, rnd, 260, 24, 0.9)

    # ---------------- school (open-air classroom)
    meadow(SX, 60, rnd, tufts=110)
    sky_dress(SX, rnd)
    for i in range(10):
        tree(SX + (-1 if i % 2 else 1) * rnd.uniform(36, 75), rnd.uniform(20, 120), rnd.uniform(0.8, 1.2), rnd)
    wood = mat('#d99a52', 0.55, tex_planks('desk_s04', '#d99a52', 8, 2), scale=0.12)
    box('desk_top', (18, 10, 1.4), (SX, 6, 17.3), wood, 0.3)
    for dx in (-8, 8):
        for dy in (2, 10):
            box('desk_leg', (1.3, 1.3, 16.6), (SX + dx, dy, 8.3), mat('#6a6f78', 0.4, metal=0.5), 0.2)
    box('book_a', (5, 4, 1.2), (SX - 4, 7, 18.6), mat('#e0473f', 0.6), 0.2)
    box('book_b', (4.4, 3.6, 1.0), (SX - 4, 7, 19.7), mat('#3f6fe0', 0.6), 0.2)
    sphere('apple', 1.3, (SX + 5.5, 6, 19.3), mat('#d8343c', 0.3))
    # pencil ladder (front of the desk)
    for dx in (-1.6, 1.6):
        cyl('pl_rail', 0.42, 19.0, (SX + dx, 0.2, 9.5), mat('#ffcf2e', 0.45), verts=8)
        cyl('pl_eraser', 0.46, 0.9, (SX + dx, 0.2, 19.4), mat('#ff8aa0', 0.6), verts=16)
    for k in range(12):
        cyl('pl_rung', 0.2, 3.6, (SX, 0.2, 1.1 + k * 1.5), mat('#ff9a2e' if k % 2 else '#4ac06a', 0.45), rot=(0, PI / 2, 0), verts=8)
    box('board_frame', (36, 1, 24), (SX - 2, 42, 22), mat('#8a5a36', 0.6), 0.3)
    sign(tex_sign('board_s04', ['MATH', '2 + 2 = 4', 'GIANT CLASS'], '#24553f', '#f4fff4', 900, 580, 100), 33, 21.3, (SX - 2, 41.3, 22), 'board', emit=0.15)
    for dx in (-16, 12):
        box('board_leg', (1.4, 1.4, 12), (SX + dx, 42, 5), mat('#8a5a36', 0.6), 0.2)
    # ---------------- gym (outdoor court)
    meadow(GX, 60, rnd, tufts=80)
    sky_dress(GX, rnd)
    for i in range(10):
        tree(GX + (-1 if i % 2 else 1) * rnd.uniform(40, 80), rnd.uniform(30, 130), rnd.uniform(0.8, 1.2), rnd)
    box('court', (46, 70, 0.12), (GX, 6, 0.06), mat('#e8894a', 0.6), 0)
    for ly in (-18, 6, 30):
        box('courtline', (46, 0.6, 0.06), (GX, ly, 0.15), mat('#ffffff', 0.6), 0)
    cyl('hoop_pole', 0.9, 30, (GX, 27, 15), mat('#c8ccd4', 0.3, metal=0.8))
    box('backboard', (14, 0.8, 9), (GX, 26, 31), mat('#ffffff', 0.35), 0.3)
    for sx_, sz_, w_, h_ in ((0, 2.6, 6.4, 0.5), (0, -1.4, 6.4, 0.5), (-3, 0.6, 0.5, 4.4), (3, 0.6, 0.5, 4.4)):
        box('bb_sq', (w_, 0.2, h_), (GX + sx_, 25.5, 30 + sz_), mat('#e0473f', 0.5), 0.05)
    bpy.ops.mesh.primitive_torus_add(major_radius=3.4, minor_radius=0.35, location=(GX, 22.0, 27.5))
    o = bpy.context.object; o.data.materials.append(mat('#ff6a1a', 0.4))
    nm = mat('#ffffff', 0.7)
    for i in range(12):
        a = i / 12 * 2 * PI
        box('net', (0.18, 0.18, 4.0), (GX + 3.0 * math.cos(a), 22 + 3.0 * math.sin(a), 25.5), nm, 0, rot=(0.18 * math.sin(a), -0.18 * math.cos(a), 0))
    # ---------------- gear room (inside the tower)
    wm = mat('#a2765a', 0.85, tex_bricks('gearwall_s04', '#a2765a', '#7a5642'), scale=0.14)
    fm = mat('#8a6a48', 0.7, tex_planks('gearfloor_s04', '#8a6a48', 8, 5), scale=0.15)
    room_box(QX, 50, 7.0, -50, 60, wm, fm)
    g1 = gear('g1', 5.2, (QX - 5.6, 3.0, 7.5), '#d9a23a', 14)
    g2 = gear('g2', 4.4, (QX + 5.4, 3.0, 9.5), '#b8723a', 12)
    g3 = gear('g3', 3.6, (QX - 4.5, 4.6, 18.0), '#9aa3ad', 10)
    g4 = gear('g4', 6.0, (QX + 6.0, 5.4, 22.0), '#d9a23a', 16)
    g5 = gear('g5', 3.0, (QX + 2.0, 5.0, 1.0), '#9aa3ad', 9)
    big = gear('gbig', 5.0, (QX - 14.0, -0.3, 4.6), '#c8503c', 14, 1.4)
    gl = gear('gl', 1.4, (QX - 2.9, 1.9, 5.0), '#c9ced6', 10)
    gr = gear('gr', 1.4, (QX + 2.9, 1.9, 5.0), '#c9ced6', 10)
    S.update(gears=[g1, g2, g3, g4, g5, gl, gr], big=big)
    ac = empty('acorn', (QX, 1.0, 5.2))
    sphere('ac_body', 1.15, (0, 0, -0.25), mat('#c98a3c', 0.45), ac, scale=(1, 1, 1.15))
    sphere('ac_cap', 1.25, (0, 0, 0.6), mat('#6b4426', 0.9), ac, scale=(1, 1, 0.55))
    cyl('ac_stem', 0.16, 0.7, (0.1, 0, 1.45), mat('#6b4426', 0.9), ac, rot=(0, 0.35, 0))
    S['acorn'] = ac
    for px, pz, w_ in ((0, 3.4, 5.0), (-7, 1.6, 3.4), (7.4, 3.0, 3.4)):
        box('plank', (w_, 3.6, 0.5), (QX + px, 0.6, pz), fm, 0.1)
        box('post', (0.5, 0.5, pz), (QX + px, 1.6, pz / 2), mat('#5a3f28', 0.8), 0.05)
    for lx in (-13, 13):
        sphere('lantern', 0.8, (QX + lx, 5.8, 14), mat('#ffcf6a', 0.3, emit=5.0, key=('lantern',)))
        box('lantern_cap', (2, 2, 0.4), (QX + lx, 5.8, 15), mat('#3a2f28', 0.6), 0.1)
    area((QX + 4, -16, 22), 4200, 10, '#ffe2b8', (QX, 2, 6))
    area((QX - 10, -8, 6), 900, 5, '#9fc4ff', (QX, 3, 8))
    # ---------------- tiny room
    wall = mat('#bfe6d6', 0.8, tex_polka('tinywall_s04', '#bfe6d6', '#ffffff', 8, 0.14), scale=0.3)
    floor = mat('#c49a6c', 0.6, tex_planks('tinyfloor_s04', '#c49a6c'), scale=0.3)
    room_box(RX, 16, 4.6, -22, 14, wall, floor)
    bed(RX - 2.6, 1.6, 0.0, col='#e8577a')
    box('rug', (4.6, 3.6, 0.08), (RX + 0.8, -1.2, 0.05), mat('#ffd23f', 0.9), 0.03)
    chm = mat('#3f7fd0', 0.55)
    box('ch_seat', (1.4, 1.3, 0.22), (RX + 3.1, 1.2, 1.0), chm, 0.06)
    box('ch_back', (1.4, 0.22, 1.7), (RX + 3.1, 1.8, 1.9), chm, 0.06)
    for dx in (-0.55, 0.55):
        for dy in (-0.5, 0.5):
            box('ch_leg', (0.18, 0.18, 1.0), (RX + 3.1 + dx, 1.2 + dy, 0.5), chm, 0.03)
    box('t_top', (2.2, 1.6, 0.18), (RX + 0.9, -0.3, 1.4), mat('#e8d2a0', 0.5), 0.05)
    box('t_leg', (0.3, 0.3, 1.35), (RX + 0.9, -0.3, 0.68), mat('#8a5a36', 0.5), 0.03)
    cyl('ck_a', 0.62, 0.5, (RX + 0.9, -0.3, 1.75), mat('#f6c7d4', 0.7), verts=32)
    cyl('ck_b', 0.64, 0.12, (RX + 0.9, -0.3, 2.04), mat('#ffffff', 0.6), verts=32)
    cyl('ck_c', 0.04, 0.45, (RX + 0.9, -0.3, 2.3), mat('#5b8def', 0.5), verts=10)
    sphere('ck_f', 0.09, (RX + 0.9, -0.3, 2.62), mat('#ffa630', 0.3, emit=5.0, key=('flame',)), scale=(1, 1, 1.7))
    window(RX + 2.6, 4.35, 5.0, w=2.6, h=2.0, sky='#9fd8ff', emit=1.3)
    sign(tex_sign('tiny_sign', ['PIP\'S', 'ROOM'], '#fff6d8', '#e0457b', 400, 300, 100, '#e0457b'), 2.4, 1.8, (RX - 1.8, 4.33, 5.2), 'tinysign')
    lamp(RX - 6.0, 2.8, 0.0, power=120)
    for i, col in enumerate(['#e04848', '#3f6fe0', '#ffd23f', '#58b86a', '#a66be0', '#e04848', '#3f6fe0', '#ffd23f']):
        box('flag', (0.7, 0.08, 0.8), (RX - 5.6 + i * 1.6, 4.3, 7.6 - 0.35 * math.sin(i / 7 * PI)), mat(col, 0.6), 0.02, rot=(0, PI / 4, 0))
    area((RX + 3, -10, 9), 800, 6, '#fff0e0', (RX, 1, 2))
    # tiny door in the town (near the tower)
    td = empty('tinydoor', (0, 58, 0))
    box('td_frame', (4.0, 0.9, 5.4), (0, 0, 2.7), mat('#ffffff', 0.5), 0.2, td)
    box('td_panel', (3.1, 0.5, 4.7), (0, -0.4, 2.4), mat('#e8577a', 0.5), 0.15, td)
    sphere('td_knob', 0.18, (1.1, -0.75, 2.2), mat('#ffd24a', 0.3, metal=0.8), td)
    s_ = sign(tex_sign('pip_s04', ['PIP'], '#ffd23f', '#3a2a6a', 400, 200, 130, '#3a2a6a'), 2.2, 1.1, (0, -0.72, 3.6), 'pipsign', emit=0.5)
    s_.parent = td
    for k in range(3):
        box('td_roof', (5.0 - k * 1.5, 1.6, 0.6), (0, 0, 5.7 + k * 0.6), mat('#c4473c', 0.7), 0.1, td)
    S['tdoor'] = td

    # ---------------- characters (kid is normal size; everyone else is a giant)
    kid = Char('kid', 0, 0, 0.0, skin='#f4d2b0', shirt='#ffc21f', pants='#3b55b5', hair='spiky', hair_col='#8a4a1e', shoes='#e0473f')
    mom = Char('mom', -300, 0, 0.0, skin='#f4d2b0', shirt='#e0679a', pants='#5a4a8a', hair='long', hair_col='#6b3a1f', kid=False, scale=6.0)
    dad = Char('dad', -300, 30, 0.0, skin='#eec7a2', shirt='#3f7fd0', pants='#3a3f55', hair='short', hair_col='#3a2416', kid=False, scale=6.8, blush=False)
    mayor = Char('mayor', -300, 60, 0.0, skin='#c98e66', shirt='#8a3fb0', pants='#2a2a38', hair='short', hair_col='#e8e8ee', kid=False, scale=6.0)
    hm_ = mat('#1d1d26', 0.5)
    cyl('hat_brim', 0.68, 0.07, (0, 0.02, 1.1), hm_, mayor.head)
    cyl('hat_top', 0.46, 0.66, (0, 0.02, 1.45), hm_, mayor.head)
    cyl('hat_band', 0.47, 0.14, (0, 0.02, 1.2), mat('#ffd23f', 0.4), mayor.head)
    box('mayor_stache', (0.46, 0.08, 0.09), (0, -0.49, 0.3), mat('#f2f2f6', 0.8), 0.03, mayor.head)
    box('mayor_sash', (0.22, 0.06, 1.5), (0, -0.3, 0.68), mat('#ffd23f', 0.5), 0.02, mayor.torso, rot=(0, 0.68, 0))
    bea = Char('bea', -300, 90, 0.0, skin='#8a5a3c', shirt='#2fbf8a', pants='#35508a', hair='curly', hair_col='#1f140e', scale=5.0)
    max_ = Char('max', -300, 120, 0.0, skin='#f6d8bc', shirt='#e0473f', pants='#2f3555', hair='cap', hair_col='#2f5fd0', scale=5.2)
    S.update(kid=kid, mom=mom, dad=dad, mayor=mayor, bea=bea, max=max_, cam=Camera(30))
    S['cam'].data.clip_end = 1400
    return S


# ------------------------------------------------------------------ staging
def stage(S):
    cam, kid, mom, dad, mayor, bea, mx = (S[k] for k in ('cam', 'kid', 'mom', 'dad', 'mayor', 'bea', 'max'))
    dg, dhead, tongue, wet, juice, bell, td = S['dog'], S['dhead'], S['tongue'], S['drops'], S['juice'], S['bell'], S['tdoor']
    zs, rings, bong, conf, acorn, big = S['zs'], S['rings'], S['bongtxt'], S['conf'], S['acorn'], S['big']
    sh = cam.shot
    giants = (mom, dad, mayor, bea, mx)
    parked = {mom: (-300, 0), dad: (-300, 40), mayor: (-300, 80), bea: (-300, 120), mx: (-300, 160)}

    def shot(k, p0, t0, p1=None, t1=None, lens=30):
        sh(s0(k), s1(k), p0, t0, p1, t1, lens)

    def park(f, *cs):
        for c in (cs or giants):
            put(c, f, parked[c][0], parked[c][1], e='smile')

    def shake(k, t, amp, p, tg, n=8):
        """Stomp shake: jitter the camera and target for a few frames starting at time t."""
        f = F(t)
        for i in range(n):
            a = amp * (1 - i / n) * (1 if i % 2 else -1)
            cam.cam.location = (p[0], p[1], p[2] + a); cam.cam.keyframe_insert('location', frame=f + i)
            cam.tgt.location = (tg[0], tg[1], tg[2] + a); cam.tgt.keyframe_insert('location', frame=f + i)

    # ---- initial state
    visg([juice], 1, False); visg([wet], 1, False); visg([td], 1, False); visg(conf, 1, False)
    visg([o for o, _ in zs], 1, False); visg(rings, 1, False); visg([bong], 1, False)
    key(dg, 1, loc=(-300, -100, 0), rot=(0, 0, 0)); key(dhead, 1, rot=(0, 0, 0)); key(tongue, 1, scale=(1, 1, 1))
    key(bell, 1, rot=(0, 0, 0)); key(acorn, 1, loc=(QX, 1.0, 5.2), rot=(0, 0, 0)); key(big, 1, loc=(QX - 14, -0.3, 4.6))
    kid.hide(1, False)
    park(1)

    # ===== hook: a giant foot lands next to the tiny kid
    f = s0('hook')
    put(kid, f, -1.6, 0.0, e='neutral')
    put(dad, f, 5.2, 16.0, e='smile')
    dad.walk(f + 1, F(1.5), 5.2, 16.0, 5.2, -1.0, step=20, amp=0.55)
    shot('hook', (-3.5, -19, 3.0), (0.8, 0, 7.5), (-3.0, -17, 2.8), (0.6, 0, 8.5), lens=26)
    kid.expr(F(0.55), 'shock'); kid.pose(F(0.6), head=(-0.45, -0.2, 0), arm_l=(0.3, 0.7), arm_r=(0.3, 0.7))
    shake('hook', 0.45, 0.35, (-3.4, -18.5, 2.97), (0.77, 0, 7.7))
    shake('hook', 1.3, 0.45, (-3.1, -17.4, 2.85), (0.65, 0, 8.25))
    # short: close on the kid looking up, giant legs behind
    f = s0('short')
    put(kid, f, -1.6, 0.0, e='sad', head=(-0.25, 0, 0))
    put(dad, f, 4.0, 13.0, e='smile')
    shot('short', (-1.6, -11.5, 4.2), (-1.0, 0, 3.6), (-1.6, -9.0, 3.6), (-1.3, 0, 2.9), lens=40)
    kid.talk(f + 2, F(C['door']) - 3, 'sad'); kid.pose(F(W(0, 'super')), head=(0.1, 0, 0.12))

    # ===== the giant front door
    hx, hy = -68.0, 24.0
    f = s0('door')
    park(f, dad)
    put(kid, f, hx, hy - 8.0, fd=PI, e='neutral', head=(-0.55, 0, 0))
    shot('door', (hx + 4, hy - 42, 2.5), (hx, hy, 6), (hx + 3, hy - 42, 8), (hx, hy, 19), lens=28)
    f = s0('crack')
    put(kid, f, hx, hy - 8.0, fd=PI, e='smile')
    kid.walk(f + 6, s1('crack') - 4, hx, hy - 8.0, hx, hy + 0.4, step=8, amp=0.6)
    shot('crack', (hx + 4.5, hy - 19, 3.2), (hx, hy - 3, 2.6), (hx + 2.0, hy - 14, 2.4), (hx, hy, 2.2), lens=34)

    # ===== mailboxes and dogs
    f = s0('mail')
    put(kid, f, 0.0, 4.0, fd=PI, e='neutral', head=(-0.5, 0, 0))
    kid.walk(f + 2, s1('mail'), 0.0, 4.0, 0.0, 12.0, step=8, amp=0.55)
    shot('mail', (5.0, -15, 4.0), (-4, 22, 9), (3.0, -6, 6.0), (-7, 30, 21), lens=24)
    f = s0('dogs')
    put(kid, f, -1.5, 6.0, fd=PI, e='shock', head=(-0.5, 0, 0))
    key(dg, f - 1, loc=(-300, -100, 0)); key(dg, f, loc=(7.0, 58.0, 0))
    key(dg, s1('dogs'), loc=(2.0, 26.0, 0))
    for i in range(0, s1('dogs') - f, 6):
        key(dhead, f + i, rot=(0.0, 0.14 if (i // 6) % 2 else -0.14, 0))
    shot('dogs', (-6.0, -12, 4.0), (1.0, 30, 9), (-5.0, -9, 3.0), (1.0, 26, 10.5), lens=30)

    # ===== the lick
    f = s0('lick')
    put(kid, f, 0.0, 0.0, e='happy')
    key(dg, f - 1, loc=(2.0, 26.0, 0)); key(dg, f, loc=(0.0, 12.5, 0))
    key(dhead, f - 1, rot=(0, 0, 0)); key(dhead, f, rot=(0.0, 0, 0), loc=(0, -1.0, 11.0))
    t = F(W(3, 'licked'))
    key(tongue, f, scale=(1, 1, 1))
    key(dhead, t - 6, rot=(0, 0, 0), loc=(0, -1.0, 11.0))
    key(dhead, t, rot=(0.25, 0, 0), loc=(0, -4.5, 5.2)); key(tongue, t, scale=(1.3, 1, 1.0))
    key(dhead, t + 9, rot=(-0.35, 0, 0), loc=(0, -4.5, 7.5))
    key(dhead, t + 16, rot=(0, 0, 0), loc=(0, -1.0, 11.0))
    kid.expr(t - 5, 'shock'); kid.pose(t, head=(-0.3, 0, 0.2), torso=(-0.2, 0), arm_l=(0.2, 1.2), arm_r=(0.2, 1.2))
    kid.expr(t + 8, 'closed')
    shot('lick', (-9, -15, 4.5), (0, 1, 6.5), (-8, -14, 4.0), (0, 1, 5.5), lens=30)
    f = s0('wet')
    put(kid, f, 0.0, -1.0, e='sad', arm_l=(0, 0.5), arm_r=(0, 0.5), head=(0.2, 0, 0))
    visg([wet], f, True); key(wet, f - 1, loc=(0, -1.0, 0.0))
    key(wet, f, loc=(0, -1.0, 0.0)); key(wet, s1('wet'), loc=(0, -1.0, -0.45))
    kid.shiver(f + 2, s1('wet') - 2, 0.09)
    key(tongue, f, scale=(1, 1, 1))
    for i in range(0, s1('wet') - f, 7):
        key(tongue, f + i, scale=(1, 1, 1.25 if (i // 7) % 2 else 0.85))
    shot('wet', (1.8, -12, 3.2), (0, -1, 3.4), (1.2, -9.6, 3.0), (0, -1, 3.0), lens=38)

    # ===== school
    f = s0('school')
    visg([wet], f, False); key(dg, f - 1, loc=(0.0, 12.5, 0)); key(dg, f, loc=(-300, -100, 0))
    put(kid, f, SX, -0.7, z=0.3, fd=PI, e='neutral')
    put(bea, f, SX - 13.0, 16.0, z=0, fd=0.35, e='happy')
    hop(kid, f + 2, s1('school'), (SX, -0.7, 0.3), (SX, -0.7, 9.5), 0.0, fd=PI)
    for i, ff in enumerate(range(f + 2, s1('school'), 6)):
        a, b_ = (2.7, 1.6) if i % 2 else (1.6, 2.7)
        kid.pose(ff, arm_l=(a, 0.1), arm_r=(b_, 0.1), leg_l=0.9 if i % 2 else 0.1, leg_r=0.1 if i % 2 else 0.9)
    shot('school', (SX + 9, -30, 7), (SX - 2, 6, 10), (SX + 5, -21, 9), (SX - 0.5, 2, 9), lens=28)
    f = s0('desk')
    put(kid, f, SX, -0.7, z=10.5, fd=PI, e='neutral', arm_l=(2.7, 0.1), arm_r=(1.6, 0.1), leg_l=0.9, leg_r=0.1)
    hop(kid, f + 1, s1('desk') - 9, (SX, -0.7, 10.5), (SX, -0.7, 17.0), 0.0, fd=PI)
    for i, ff in enumerate(range(f + 2, s1('desk') - 9, 5)):
        a, b_ = (1.6, 2.7) if i % 2 else (2.7, 1.6)
        kid.pose(ff, arm_l=(a, 0.1), arm_r=(b_, 0.1), leg_l=0.1 if i % 2 else 0.9, leg_r=0.9 if i % 2 else 0.1)
    hop(kid, s1('desk') - 8, s1('desk') - 1, (SX, -0.7, 17.0), (SX, 3.0, 18.0), 2.0, fd=0.0)
    kid.pose(s1('desk') - 3, arm_l=(2.8, 0.5), arm_r=(2.8, 0.5), leg_l=0, leg_r=0); kid.expr(s1('desk') - 6, 'happy')
    shot('desk', (SX + 12, -18, 17), (SX, 1, 14), (SX + 9, -15, 23), (SX, 2, 19), lens=32)

    # ===== gym
    f = s0('gym')
    put(bea, f, GX - 11, 9, fd=0.5, e='happy', arm_r=(2.2, 0.2), arm_l=(2.2, 0.2))
    put(mx, f, GX + 11, 9, fd=-0.5, e='happy')
    put(kid, f, GX - 9.0, 2.0, z=17.0, e='shock', arm_l=(1.6, 0.9), arm_r=(1.6, 0.9), leg_l=0.6, leg_r=-0.4)
    hop(kid, f + 2, s1('gym'), (GX - 9.0, 2.0, 17.0), (GX + 9.0, 2.0, 17.0), 7.0, spin=2 * PI * 2)
    mx.pose(s1('gym') - 8, arm_l=(2.5, 0.2), arm_r=(2.5, 0.2))
    shot('gym', (GX, -42, 9), (GX, 6, 15), (GX, -35, 10), (GX, 6, 17), lens=31)
    f = s0('ball')
    put(kid, f, GX + 9.0, 4.0, z=22.0, e='scared', arm_l=(2.9, 0.3), arm_r=(2.9, 0.3))
    t_in = F(W(5, 'ball'))
    hop(kid, f, t_in, (GX + 9.0, 4.0, 22.0), (GX, 22.0, 29.0), 9.0, spin=2 * PI)
    hop(kid, t_in + 1, s1('ball'), (GX, 22.0, 29.0), (GX, 22.0, 21.5), 0.0, spin=0.0)
    mx.pose(f + 6, arm_r=(2.8, 0.3), arm_l=(0.6, 0.3)); mx.expr(t_in, 'happy'); bea.expr(t_in, 'happy')
    shot('ball', (GX + 14, -8, 24), (GX + 2, 14, 27), (GX + 7, 2, 26), (GX, 22, 26), lens=30)

    # ===== mom and dad
    f = s0('mom')
    put(mom, f, 5.0, 9.0, fd=-0.15, e='happy', head=(0.35, -0.2, 0))
    put(kid, f, -3.0, 0.0, fd=PI * 0.9, e='happy', head=(-0.55, 0, 0))
    mom.wave(f + 8, s1('mom') - 6, 'r'); park(f, bea, mx)
    shot('mom', (-7.0, -17, 1.8), (2, 4, 7), (-6.0, -19, 4.5), (4, 8, 16), lens=24)
    f = s0('dad')
    put(dad, f, -6.0, 15.0, fd=0.15, e='happy', head=(0.3, 0.2, 0))
    put(kid, f, 2.0, -1.0, fd=PI * 1.1, e='happy', head=(-0.6, 0, 0))
    dad.wave(f + 6, s1('dad') - 6, 'l')
    shot('dad', (7.0, -20, 2.0), (-3, 8, 12), (6.0, -23, 5.0), (-4, 14, 20), lens=24)
    f = s0('juice')
    park(f, mom, dad)
    visg([juice], f, True)
    put(kid, f, -0.4, 0.0, e='neutral', head=(0, -0.55, 0))
    kid.pose(F(W(7, 'juice')), head=(0.0, 0, 0.1), arm_l=(0.4, 0.9), arm_r=(0.4, 0.9)); kid.expr(F(W(7, 'juice')), 'sad')
    kid.talk(f + 2, F(W(7, 'juice')) - 2, 'neutral')
    shot('juice', (1.2, -13, 3.0), (0.8, 0, 2.4), (0.9, -10.0, 2.6), (0.7, 0, 2.1), lens=42)

    # ===== the bell is stuck
    f = s0('bellfar')
    visg([juice], f, False)
    put(kid, f, 0.0, 44.0, fd=PI, e='shock')
    key(bell, f, rot=(0, 0.55, 0))
    shot('bellfar', (9, 8, 8), (0, 110, 34), (5, 28, 9), (0, 112, 48), lens=30)
    f = s0('bellnear')
    for i in range(0, s1('bellnear') - f, 4):
        key(bell, f + i, rot=(0, 0.55 + (0.06 if (i // 4) % 2 else -0.06), 0))
    shot('bellnear', (14, 66, 46), (0, 116, 63), (9, 78, 56), (0, 116, 64), lens=36)

    # ===== wakes everybody up / asleep
    f = s0('wake')
    put(mom, f, -9.0, 16.0, fd=0.25, e='smile'); put(dad, f, 10.0, 24.0, fd=-0.25, e='smile'); put(bea, f, 2.0, 38.0, e='happy')
    put(kid, f, 0.0, -2.0, e='neutral')
    key(bell, f, rot=(0, 0.55, 0))
    kid.talk(f + 4, s1('wake') - 4, 'neutral')
    shot('wake', (0, -34, 7), (0, 20, 10), (0, -30, 7), (0, 20, 10.5), lens=28)
    f = s0('sleep')
    t_fall = F(W(9, 'falls'))
    for c, (x, y, fd) in ((mom, (-9.0, 16.0, 0.25)), (dad, (10.0, 24.0, -0.25)), (bea, (2.0, 38.0, 0.0))):
        c.expr(f, 'closed')
        c.pose(t_fall - 8, head=(0.55, 0, 0.15)); c.pose(t_fall + 8, head=(0.6, 0, 0.3), torso=(0.3, 0), arm_l=(0.25, 0.1), arm_r=(0.25, 0.1))
    visg([zs[i][0] for i in range(6)], t_fall, True)
    for o, (x, y, z) in zs:
        key(o, t_fall, loc=(x, y, z)); key(o, s1('forever'), loc=(x + 1.5, y, z + 5.5))
    kid.expr(t_fall, 'scared'); kid.pose(F(W(9, 'town')), head=(0, -0.55, 0)); kid.pose(F(W(9, 'asleep')), head=(0, 0.55, 0))
    shot('sleep', (0, -28, 6), (0, 18, 10), (0, -23, 5), (0, 18, 10), lens=28)
    f = s0('forever')
    put(kid, f, 0.0, -2.0, e='shock', arm_l=(2.6, 0.7), arm_r=(2.6, 0.7))
    shot('forever', (0.3, -12.5, 2.6), (-0.3, 0, 4.2), (0.3, -10.0, 2.4), (-0.2, 0, 3.9), lens=34)

    # ===== mayor and dad try
    door_y = TY - 9.6
    f = s0('mayor')
    visg([o for o, _ in zs], f, False)
    park(f, mom, bea)
    put(mayor, f, -10.0, door_y - 5.0, fd=PI / 2 + 0.3, e='angry', head=(0, -0.6, 0))
    put(dad, f, -300, 40, e='smile')
    put(kid, f, 3.0, door_y - 20.0, fd=PI, e='neutral', head=(-0.45, 0, 0))
    mayor.pose(f + 8, arm_r=(1.25, -0.1), arm_l=(1.25, -0.1), torso=(0.3, 0))
    mayor.pose(f + 20, arm_r=(1.05, -0.1), arm_l=(1.05, -0.1), torso=(0.45, 0)); mayor.pose(f + 28, arm_r=(1.45, -0.1), arm_l=(1.45, -0.1), torso=(0.5, 0))
    mayor.expr(F(W(10, 'Too')), 'sad')
    shot('mayor', (-7, door_y - 44, 8), (-4, door_y - 3, 11), (-6, door_y - 37, 7), (-4, door_y - 3, 11), lens=30)
    f = s0('dadtry')
    put(mayor, f, -300, 80, e='sad')
    put(dad, f, 9.0, door_y - 6.0, fd=-PI / 2 - 0.3, e='angry', head=(0, 0.6, 0))
    dad.pose(f + 6, arm_r=(1.1, 0.1), arm_l=(1.1, 0.1), torso=(0.45, 0))
    dad.pose(f + 16, arm_r=(1.45, -0.1), arm_l=(1.45, -0.1), torso=(0.55, 0))
    dad.pose(F(W(10, 'WAY')), arm_r=(0.3, 0.6), arm_l=(0.3, 0.6), torso=(0.0, 0), head=(0.0, 0.9, 0)); dad.expr(F(W(10, 'WAY')), 'sad')
    shot('dadtry', (5, door_y - 42, 6), (3, door_y - 3, 11), (4, door_y - 35, 5), (3, door_y - 3, 11), lens=30)

    # ===== the acorn
    f = s0('acorn')
    park(f, mayor, dad)
    put(kid, f, QX - 40, 0, e='neutral')
    for g, sp in zip(S['gears'], (0.5, -0.6, 0.7, -0.4, 0.8, 0.0, 0.0)):
        spin(g, f, f + 14, sp)
    shot('acorn', (QX + 5, -30, 11), (QX, 2, 9), (QX + 2.5, -21, 8), (QX, 1, 6.5), lens=34)
    f = s0('jam')
    for i in range(0, s1('jam') - f, 3):
        key(acorn, f + i, loc=(QX + (0.12 if (i // 3) % 2 else -0.12), 1.0, 5.2))
    key(acorn, s1('jam'), loc=(QX, 1.0, 5.2))
    shot('jam', (QX - 2.5, -12, 6.5), (QX, 1, 5.4), (QX - 1.0, -9, 5.8), (QX, 1, 5.2), lens=42)

    # ===== only one person small enough
    f = s0('only')
    put(kid, f, 0.0, 30.0, e='neutral')
    put(mom, f, -10.0, 37.0, fd=0.55, e='sad', head=(0.1, 0, 0)); put(dad, f, 10.0, 39.0, fd=-0.55, e='sad')
    put(mayor, f, 1.0, 48.0, e='sad'); put(bea, f, -12.5, 24.0, fd=1.1, e='sad')
    kid.pose(f + 8, head=(0, -0.6, 0)); kid.pose(f + 30, head=(0, 0.6, 0))
    shot('only', (6, -2, 20), (0, 36, 7), (4, 4, 16), (0, 34, 6), lens=28)
    f = s0('look')
    t = F(W(13, 'looked'))
    for c, turn in ((mom, -0.2), (dad, 0.2), (mayor, 0.0), (bea, -0.2)):
        c.pose(f + 1, head=(0.0, 0, 0)); c.pose(t + 4, head=(0.6, turn, 0), torso=(0.22, 0)); c.expr(t, 'shock')
    put(kid, f, 0.0, 30.0, e='neutral', head=(-0.4, 0, 0))
    shot('look', (0, 8, 2.0), (0, 40, 15), (0, 11, 1.8), (0, 40, 14), lens=22)
    f = s0('me')
    put(kid, f, 0.0, 30.0, e='shock', arm_r=(1.3, -0.75))
    shot('me', (0.2, 20.5, 3.3), (0, 30, 2.9), (0.1, 22.5, 3.0), (0, 30, 2.85), lens=42)

    # ===== through the keyhole
    f = s0('keyhole')
    park(f, mom, dad, mayor, bea)
    put(kid, f, 0.0, door_y - 12, fd=PI, e='smile')
    kid.walk(f + 2, s1('keyhole') - 2, 0.0, door_y - 12, 0.0, door_y + 0.3, step=6, amp=0.8, run=True)
    shot('keyhole', (6, door_y - 24, 4.0), (0, door_y - 3, 4.0), (2.5, door_y - 14, 3.5), (0, door_y, 3.6), lens=34)
    f = s0('gears')
    put(kid, f, QX - 7.0, 0.3, z=1.85, fd=0.9, e='scared')
    mid = (f + s1('gears')) // 2
    hop(kid, f + 3, mid, (QX - 7.0, 0.3, 1.85), (QX - 2.2, 0.0, 3.65), 4.5, fd=0.5)
    hop(kid, mid + 3, s1('gears') - 2, (QX - 2.2, 0.0, 3.65), (QX + 7.4, 0.3, 3.25), 7.0, fd=-0.6)
    kid.pose(f + 5, arm_l=(2.6, 0.6), arm_r=(2.6, 0.6), leg_l=1.0, leg_r=-0.6)
    for g, sp in zip(S['gears'], (0.25, -0.3, 0.35, -0.2, 0.4, 0.1, -0.1)):
        spin(g, f, s1('gears'), sp)
    shot('gears', (QX - 3, -27, 9), (QX - 1, 1, 6.5), (QX + 3, -26, 9), (QX + 1, 1, 6.5), lens=32)
    f = s0('pound')
    put(kid, f, QX - 1.6, -0.2, z=3.65, fd=0.15, e='scared', arm_l=(0.9, -0.2), arm_r=(0.9, -0.2))
    kid.shiver(f + 2, s1('pound') - 1, 0.06)
    shot('pound', (QX - 2.4, -9.5, 6.4), (QX - 1.6, -0.2, 6.0), (QX - 1.8, -6.8, 6.4), (QX - 1.6, -0.2, 6.1), lens=42)
    f = s0('budge')
    put(kid, f, QX - 1.9, 0.0, z=3.65, fd=PI * 0.42, e='angry', arm_l=(1.5, 0.0), arm_r=(1.5, 0.0), torso=(0.3, 0))
    for i in range(0, s1('budge') - f, 5):
        kid.pose(f + i, torso=(0.42 if (i // 5) % 2 else 0.2, 0))
        key(acorn, f + i, loc=(QX + (0.08 if (i // 5) % 2 else -0.04), 1.0, 5.2))
    shot('budge', (QX + 2.5, -14, 6.5), (QX - 0.8, 0.4, 5.5), (QX + 1.5, -12, 6.2), (QX - 0.8, 0.4, 5.4), lens=40)
    f = s0('squish')
    put(kid, f, QX - 1.9, 0.0, z=3.65, fd=-PI * 0.4, e='shock', arm_l=(1.8, 0.4), arm_r=(1.8, 0.4), torso=(-0.2, 0))
    key(big, f, loc=(QX - 12, -0.3, 6.0)); key(big, s1('squish'), loc=(QX - 8.4, -0.3, 6.0))
    key(big, f, rot=(0, 0, 0)); key(big, s1('squish'), rot=(0, 3.4, 0))
    shot('squish', (QX - 0.5, -20, 8), (QX - 4.0, 0, 6), (QX - 1.0, -18, 7), (QX - 4.0, 0, 6), lens=34)
    f = s0('kickup')
    key(big, f - 1, loc=(QX - 8.6, -0.3, 6.0)); key(big, f, loc=(QX - 9.4, -0.3, 6.0))
    put(kid, f, QX - 2.4, -0.4, z=3.65, fd=PI * 0.45, e='angry')
    kid.pose(F(W(16, 'kicked')), leg_r=-0.9, torso=(0.25, 0), arm_l=(1.2, 0.8), arm_r=(-0.6, 0.6))
    shot('kickup', (QX + 1.0, -13, 5.5), (QX - 1.2, 0, 5.2), (QX + 0.5, -11, 5.2), (QX - 1.2, 0, 5.2), lens=40)
    f = s0('kick')
    put(kid, f, QX - 2.4, -0.4, z=3.65, fd=PI * 0.45, e='angry', leg_r=-0.9, torso=(0.25, 0), arm_l=(1.2, 0.8), arm_r=(-0.6, 0.6))
    t = F(W(16, 'kick'))
    kid.pose(t - 5, leg_r=-1.0)
    kid.pose(t, leg_r=1.5, torso=(-0.3, 0), arm_l=(-0.5, 0.8), arm_r=(1.2, 0.8))
    key(acorn, t - 1, loc=(QX, 1.0, 5.2), rot=(0, 0, 0)); key(acorn, t + 10, loc=(QX + 9, -7, 11), rot=(4, 7, 2))
    key(acorn, t + 18, loc=(QX + 17, -12, 8), rot=(8, 12, 4))
    kid.expr(t + 5, 'happy')
    for g, sp in zip(S['gears'], (3.0, -3.4, 3.8, -2.6, 4.0, 4.5, -4.5)):
        spin(g, t, s1('kick'), sp)
    shot('kick', (QX + 3.0, -19, 7), (QX + 0.5, 0, 6.5), (QX + 4.0, -23, 9), (QX + 1.0, 0, 7.5), lens=32)

    # ===== BONG
    f = s0('bong')
    park(f, mom, dad, mayor, bea)
    visg([bong] + rings, f, True)
    put(kid, f, 8.5, TY - 11.0, z=54.3, fd=-0.35, e='shock')
    for i in range(0, s1('hair') - f, 8):
        key(bell, f + i, rot=(0, 0.5 if (i // 8) % 2 else -0.5, 0))
    for i, o in enumerate(rings):
        for k in range(f, s1('hair'), 14):
            key(o, k + i * 3, scale=(0.5, 0.5, 0.5)); key(o, k + i * 3 + 10, scale=(1.6, 1.6, 1.6))
    key(bong, f, scale=(0.2, 0.2, 0.2)); key(bong, f + 6, scale=(1.15, 1.15, 1.15)); key(bong, f + 10, scale=(1, 1, 1))
    shot('bong', (6, 40, 56), (0, TY - 6, 67), (8, 34, 56), (0, TY - 6, 67), lens=32)
    shake('bong', C['bong'] + 0.05, 1.6, (6, 40, 56), (0, TY - 6, 67), 12)
    f = s0('hair')
    visg([bong], f, False)
    put(kid, f, 8.5, TY - 13.0, z=54.3, fd=-0.2, e='happy', rx=-0.22, arm_l=(0.3, 1.4), arm_r=(0.3, 1.4), head=(-0.3, 0, 0))
    kid.shiver(f + 1, s1('hair') - 1, 0.1)
    shot('hair', (6.0, TY - 25, 57), (7.4, TY - 12, 57.5), (7.0, TY - 22.5, 57), (8.0, TY - 12, 57), lens=40)

    # ===== the town wakes up
    f = s0('cheer')
    visg(rings, f, False); visg(conf, f, True)
    key(bell, f, rot=(0, 0, 0))
    put(mom, f, -10.0, 30.0, fd=0.2, e='happy'); put(dad, f, 10.0, 36.0, fd=-0.2, e='happy')
    put(bea, f, -3.0, 46.0, e='happy'); put(mx, f, 8.0, 58.0, e='happy')
    put(kid, f, 0.0, 14.0, fd=PI, e='happy', arm_l=(2.9, 0.4), arm_r=(2.9, 0.4))
    for n, c in enumerate((mom, dad, bea, mx)):
        for i in range(0, s1('cheer') - f, 7):
            up = ((i // 7) + n) % 2
            c.pose(f + i + 1, arm_l=(2.9 if up else 2.2, 0.35), arm_r=(2.9 if up else 2.2, 0.35))
    hop(kid, f + 4, f + 16, (0.0, 14.0, 0), (0.0, 14.0, 0), 1.6, fd=PI)
    hop(kid, f + 18, f + 30, (0.0, 14.0, 0), (0.0, 14.0, 0), 1.6, fd=PI)
    shot('cheer', (3, -14, 6), (0, 36, 11), (2, -8, 10), (0, 36, 12), lens=26)
    # mayor lifts the kid on one finger
    MX, MY = -4.5, 26.0
    hand = (MX + 4.5, MY - 6.2, 16.5)
    f = s0('finger')
    park(f, mom, dad)
    put(mayor, f, MX, MY, e='happy', arm_r=(0.5, 0.02))
    put(kid, f, MX + 4.5, MY - 6.2 * math.sin(0.5), z=15.3 - 6.2 * math.cos(0.5), e='happy', arm_l=(0.3, 1.2), arm_r=(0.3, 1.2))
    t = F(W(18, 'lifted'))
    mayor.pose(t, arm_r=(0.5, 0.02)); mayor.pose(t + 26, arm_r=(PI / 2, 0.02), head=(0.05, 0.3, 0))
    # hand height follows the arm: shoulder z 15.2, reach 6.2
    for i in range(0, 27, 2):
        a = 0.5 + (PI / 2 - 0.5) * i / 26
        p = (MX + 4.5, MY - 6.2 * math.sin(a), 15.3 - 6.2 * math.cos(a) + 1.3 * (i / 26))
        kid._key_state(t + i, [p[0], p[1], p[2], 0.0, 0.0]); kid.state = [p[0], p[1], p[2], 0.0, 0.0]
    shot('finger', (16, MY - 40, 9), (-2, MY - 4, 12), (11, MY - 30, 15), (-1, MY - 5, 17), lens=32)
    f = s0('said')
    put(kid, f, hand[0], hand[1], z=hand[2], fd=PI * 0.85, e='neutral', head=(-0.2, 0, 0))
    put(mayor, f, MX, MY, e='smile', arm_r=(PI / 2, 0.02), head=(0.05, 0.35, 0))
    mayor.talk(f + 2, s1('said') - 2, 'smile', rate=4)
    shot('said', (7, MY - 30, 17), (-1.5, MY - 3, 17), (5, MY - 26, 17.5), (-1.5, MY - 3, 17.5), lens=34)
    f = s0('missing')
    put(kid, f, hand[0], hand[1], z=hand[2], fd=0.0, e='smile')
    mayor.talk(f + 2, F(W(19, 'size')), 'happy', rate=4)
    kid.expr(F(W(19, 'missing')), 'happy'); kid.blink(F(W(19, 'your')), 'happy')
    shot('missing', (1.5, MY - 19, 18.6), (0, MY - 5, 18.2), (0.5, MY - 15.5, 18.4), (0, MY - 6, 18.0), lens=40)

    # ===== the tiny door
    f = s0('mydoor')
    visg(conf, f, False)
    visg([td], f, True)
    park(f, mom, dad, bea, mx)
    put(mayor, f, -10.5, 66.0, fd=0.35, e='happy', arm_r=(0.7, -0.1), head=(0.35, 0.25, 0))
    put(kid, f, 4.5, 52.0, fd=PI * 0.75, e='shock')
    kid.expr(F(W(20, 'tiny')), 'happy')
    shot('mydoor', (7, 30, 9), (-2, 60, 8), (3, 40, 5), (0, 58, 4), lens=30)
    f = s0('name')
    put(kid, f, 2.5, 55.5, fd=PI * 0.72, e='happy', arm_l=(2.6, 0.5), arm_r=(2.6, 0.5))
    hop(kid, f + 2, f + 14, (2.5, 55.5, 0), (2.5, 55.5, 0), 1.5, fd=PI * 0.72)
    shot('name', (1.0, 42, 4.0), (0.8, 58, 3.5), (0.5, 45.5, 3.6), (0.6, 58, 3.3), lens=36)

    # ===== the tiny room
    f = s0('room')
    park(f, mayor); visg([td], f, False)
    put(kid, f, RX - 0.4, -2.2, fd=PI * 0.92, e='happy')
    kid.walk(f + 2, s1('room') - 2, RX - 0.4, -3.6, RX - 0.2, -1.0, step=8, amp=0.45)
    shot('room', (RX + 3.2, -18, 6.5), (RX - 0.3, 1, 2.6), (RX + 1.6, -15, 5.4), (RX, 1, 2.4), lens=34)
    f = s0('cake')
    put(kid, f, RX - 0.9, -0.2, fd=0.45, e='shock', arm_l=(0.8, -0.3), arm_r=(0.8, -0.3))
    kid.expr(F(W(21, 'cake')), 'happy')
    shot('cake', (RX + 1.8, -11, 4.0), (RX, -0.2, 2.5), (RX + 0.9, -8.6, 3.4), (RX + 0.1, -0.2, 2.4), lens=40)

    # ===== wake the giants
    f = s0('morning')
    put(dad, f, 0.0, 8.0, z=2.2, fd=PI / 2 * 0, rx=-PI / 2, e='closed')
    put(mom, f, -12.0, 20.0, z=2.0, rx=-PI / 2, e='closed')
    put(kid, f, 0.0, 8.0 + 3.33 * 6.8 - 1.6, z=2.2 + 0.48 * 6.8, fd=PI / 3, e='happy', arm_r=(2.5, 0.3))
    visg([zs[i][0] for i in range(3)], f, True)
    for i, (o, _) in enumerate(zs[:3]):
        y_ = 8.0 + 3.33 * 6.8 + 1.0 + i * 1.6
        key(o, f - 1, loc=(-3.0 - i * 0.6, y_, 8 + i * 3.2), rot=(0, 0, 1.04)); key(o, f, loc=(-3.0 - i * 0.6, y_, 8 + i * 3.2), rot=(0, 0, 1.04))
        key(o, s1('giants'), loc=(-3.6 - i * 0.6, y_, 10 + i * 3.2), rot=(0, 0, 1.04))
    KY = 8.0 + 3.33 * 6.8 - 1.6; KZ = 2.2 + 0.48 * 6.8
    for i in range(0, s1('morning') - f, 4):
        kid.pose(f + i + 1, arm_r=(2.9 if (i // 4) % 2 else 2.2, 0.3))
    shot('morning', (14, KY - 14, 30), (0, KY + 1, 6), (11.5, KY - 11, 26), (0, KY + 1, 6), lens=32)
    f = s0('giants')
    visg([o for o, _ in zs[:3]], f, False)
    put(kid, f, 0.0, KY, z=KZ, e='happy', arm_l=(2.9, 0.4), arm_r=(2.9, 0.4))
    dad.expr(f + 8, 'shock'); mom.expr(f + 8, 'shock')
    hop(kid, f + 8, f + 22, (0.0, KY, KZ), (0.0, KY, KZ), 3.0)
    shot('giants', (11, KY - 13, 27), (0, KY + 1, 7), (9, KY - 11, 24), (0, KY + 1, 7), lens=34)

    # ===== the dog again
    f = s0('dogback')
    park(f, mom, dad)
    put(kid, f, 0.0, 0.0, e='smile', arm_r=(2.6, 0.3))
    kid.wave(f + 2, s1('dogback') - 2, 'r')
    key(dg, f - 1, loc=(-300, -100, 0)); key(dg, f, loc=(0.0, 30.0, 0)); key(dg, s1('dogback'), loc=(0.0, 14.0, 0))
    key(dhead, f, rot=(0, 0, 0), loc=(0, -1.0, 11.0)); key(tongue, f, scale=(1, 1, 1))
    shot('dogback', (7, -17, 5), (-0.5, 4, 6), (6, -15, 4.6), (-0.3, 3, 6), lens=30)
    f = s0('lick2')
    put(kid, f, 0.0, 0.0, e='scared', arm_l=(1.2, 0.9), arm_r=(1.2, 0.9))
    key(dg, f - 1, loc=(0.0, 14.0, 0)); key(dg, f, loc=(0.0, 12.5, 0))
    t = f + 6
    key(dhead, f, rot=(0, 0, 0), loc=(0, -1.0, 11.0))
    key(dhead, t, rot=(0.25, 0, 0), loc=(0, -4.5, 5.2)); key(tongue, t, scale=(1.3, 1, 1.0))
    key(dhead, t + 9, rot=(-0.35, 0, 0), loc=(0, -4.5, 7.8))
    key(dhead, s1('lick2'), rot=(0, 0, 0), loc=(0, -2.0, 10.0))
    kid.expr(t, 'closed'); kid.pose(t + 2, head=(-0.3, 0, 0.2), torso=(-0.2, 0))
    shot('lick2', (-9, -15, 4.5), (0, 1, 6.0), (-8, -14, 4.0), (0, 1, 5.5), lens=30)
    f = s0('every')
    put(kid, f, 0.0, -1.0, e='neutral', arm_l=(0, 0.45), arm_r=(0, 0.45))
    visg([wet], f, True); key(wet, f - 1, loc=(0, -1.0, 0)); key(wet, f, loc=(0, -1.0, 0)); key(wet, NF, loc=(0, -1.0, -0.6))
    kid.expr(F(W(23, 'Single')), 'sad'); kid.expr(F(W(23, 'Day')), 'angry'); kid.pose(F(W(23, 'Single')), head=(0.18, 0, 0))
    key(dhead, f, rot=(0, 0, 0), loc=(0, -1.0, 11.0))
    for i in range(0, NF - f, 7):
        key(tongue, f + i, scale=(1, 1, 1.25 if (i // 7) % 2 else 0.85))
    shot('every', (1.6, -13, 3.4), (0, -1, 3.8), (1.0, -10, 3.1), (0, -1, 3.2), lens=38)
    finalize()


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'cuts'
    if mode == 'cuts':
        json.dump(CUTS, open(os.path.join(HERE, 'cuts.json'), 'w'))
        for n, t in CUTS:
            print(f'{n:9s} {t:6.2f} f{s0(n)}-{s1(n)}')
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
        for n, f in frames:
            bpy.context.scene.frame_set(f)
            bpy.context.scene.render.filepath = os.path.join(out, f'{n}.png')
            bpy.ops.render.render(write_still=True)
            print('STILL', n, f, flush=True)
