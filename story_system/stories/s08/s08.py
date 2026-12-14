"""Story 8: The Map in My Cereal Box. Blocky 3D open world, Cycles.
Run: python3 s08.py cuts | mids [NAMES] | still F,F,... | render F0 F1"""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from helpers import *
from PIL import Image, ImageDraw, ImageFont

TM = json.load(open(os.path.join(HERE, 'timings.json')))
DUR = TM['duration']
NF = int(math.ceil(DUR * FPS))
FONTB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'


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
    ('pour', 0.0), ('xmove', L(1)), ('letters', L(2)), ('face', W(2, 'before')), ('pack', L(3)), ('ran', W(3, 'and')),
    ('town', L(4)), ('chase', W(4, 'town')), ('beach', L(5)), ('point', W(5, 'across')), ('boat', L(6)),
    ('loop', W(6, 'with')), ('first', L(7)), ('eat', L(8)), ('row', L(9)), ('follow', W(9, 'Something')),
    ('shark', L(10)), ('big', W(10, 'REALLY')), ('throw', L(11)), ('loved', W(11, 'It', 1)), ('dave', L(12)),
    ('jungle', L(13)), ('loops', W(13, 'trail')), ('bridge', L(14)), ('halfway', L(15)), ('snap', W(15, 'SNAP') - 0.25),
    ('jump', L(16)), ('scream', L(17)), ('lastx', L(18)), ('volcano', L(19)), ('sunset', L(20)), ('climb', L(21)),
    ('noodle', W(21, 'legs')), ('gaveup', L(22)), ('glow', L(23)), ('notgold', L(24)), ('notdia', W(24, 'Not', 1)),
    ('table', L(25)), ('gpa', L(26)), ('pj', L(27)), ('long', L(28)), ('milk', W(28, 'The')), ('boxes', L(29)),
    ('stack', W(29, 'cereal')), ('alone', L(30)), ('sad', W(30, 'eat')), ('sat', L(31)), ('xagain', W(31, 'the')),
    ('run', L(32)), ('end', W(32, 'running'))]
C = dict(CUTS)
NAMES = [n for n, _ in CUTS]


def F(t):
    return int(round(t * FPS)) + 1


def s0(k):
    return 1 if k == NAMES[0] else F(C[k])


def s1(k):
    i = NAMES.index(k)
    return NF if i == len(NAMES) - 1 else F(CUTS[i + 1][1]) - 1


KX, TX, BX, JX, VX, SX, GX, HX = -600.0, 0.0, 600.0, 1200.0, 1800.0, 2400.0, 3000.0, -1200.0


# ------------------------------------------------------------------ small builders
def M(c, r=0.7, **kw):
    return mat(c, r, **kw)


def bx(name, size, loc, col, parent=None, bev=0.08, rough=0.7, rot=(0, 0, 0), origin=(0, 0, 0)):
    return box(name, size, loc, M(col, rough) if isinstance(col, str) else col, bev, parent, origin, rot)


_TOR = {}


def torus(name, R, r, col, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    k = (R, r)
    if k not in _TOR:
        bm = bmesh.new()
        nu, nv = 20, 10
        vs = [[bm.verts.new(((R + r * math.cos(2 * PI * j / nv)) * math.cos(2 * PI * i / nu),
                             (R + r * math.cos(2 * PI * j / nv)) * math.sin(2 * PI * i / nu),
                             r * math.sin(2 * PI * j / nv))) for j in range(nv)] for i in range(nu)]
        for i in range(nu):
            for j in range(nv):
                bm.faces.new((vs[i][j], vs[(i + 1) % nu][j], vs[(i + 1) % nu][(j + 1) % nv], vs[i][(j + 1) % nv]))
        me = bpy.data.meshes.new('torus'); bm.to_mesh(me); bm.free(); me.shade_smooth()
        _TOR[k] = me
    me = _TOR[k].copy(); me.materials.append(M(col, 0.45))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    o.location = loc; o.rotation_euler = rot
    return o


LOOPC = ['#ff4f5e', '#ffb12e', '#ffe23f', '#5fd36a', '#4fb4ff', '#b47cff']


def cone(name, r1, r2, h, loc, col, parent=None, verts=40, rot=(0, 0, 0), rough=0.85):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r1, radius2=r2, depth=h)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=0.7)
    me.materials.append(M(col, rough) if isinstance(col, str) else col)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    o.location = loc; o.rotation_euler = rot
    return o


def house(x, y, col, roof, w=8.0, h=5.5):
    bx('hbody', (w, 5, h), (x, y, h / 2), col, bev=0.2)
    for k in range(5):
        bx('hroof', (w + 1 - k * (w / 5.0), 6, 0.7), (x, y, h + 0.35 + k * 0.7), roof, bev=0.12)
    bx('hchim', (0.9, 0.9, 2.2), (x + w * 0.28, y, h + 2.0), '#a0503a')
    bx('hdoor', (1.9, 0.2, 3.8), (x - w * 0.2, y - 2.55, 1.9), '#8a4f2c', bev=0.1)
    sphere('hknob', 0.14, (x - w * 0.2 + 0.6, y - 2.75, 1.8), M('#ffd24a', 0.3, metal=0.8))
    win = M('#bfe8ff', 0.2, emit=0.6, key=('gwin',))
    for wx, wz in ((w * 0.24, 2.3), (w * 0.24, 4.4), (-w * 0.2, 4.7)):
        bx('hwin', (1.6, 0.15, 1.4), (x + wx, y - 2.52, wz), win, bev=0.05)
        bx('hwh', (1.8, 0.2, 0.14), (x + wx, y - 2.56, wz), '#ffffff', bev=0.03)
        bx('hwv', (0.14, 0.2, 1.6), (x + wx, y - 2.56, wz), '#ffffff', bev=0.03)
        bx('hsill', (2.0, 0.45, 0.18), (x + wx, y - 2.65, wz - 0.8), '#ffffff', bev=0.05)


def tree(x, y, s=1.0, col='#3faa52', z=0.0):
    bx('trunk', (0.9 * s, 0.9 * s, 3.4 * s), (x, y, z + 1.7 * s), '#7a4a28', bev=0.15)
    bx('leaves', (3.8 * s, 3.8 * s, 3.0 * s), (x, y, z + 4.4 * s), col, bev=0.6 * s)
    bx('leaves2', (2.4 * s, 2.4 * s, 1.8 * s), (x + 0.3 * s, y - 0.2 * s, z + 6.3 * s), col, bev=0.45 * s)


def flower(x, y, col, h=0.6, z=0.0):
    cyl('fstem', 0.04, h, (x, y, z + h / 2), M('#3f8a2a', 0.8), verts=6)
    sphere('fhead', 0.16, (x, y, z + h), M(col, 0.6), scale=(1, 1, 0.6))
    sphere('fmid', 0.07, (x, y - 0.03, z + h + 0.08), M('#ffd423', 0.6))


def tuft(x, y, rnd, z=0.0, s=1.0):
    for k in range(5):
        h = rnd.uniform(0.3, 0.9) * s
        bx('grass', (0.12, 0.08, h), (x + rnd.uniform(-0.35, 0.35), y + rnd.uniform(-0.2, 0.2), z + h / 2),
           ['#4aa83c', '#63bd48', '#3a9438'][k % 3], bev=0.03, rot=(0, rnd.uniform(-0.3, 0.3), 0))


def palm(x, y, s=1.0, lean=0.12, z=0.0, rnd=None):
    e = empty('palm', (x, y, z)); e.scale = (s, s, s)
    px = 0.0
    for i in range(8):
        px = math.sin(lean) * i * 0.9 * (1 + i * 0.08)
        cyl('ptrunk', 0.36 - i * 0.015, 0.98, (px, 0, 0.48 + i * 0.9), M('#9a6a38' if i % 2 else '#b07d46', 0.85), e, rot=(0, lean * (1 + i * 0.12), 0), verts=10)
    top = (px + 0.1, 0, 7.5)
    for i in range(7):
        a = i / 7 * 2 * PI + 0.3
        leaf_e = empty('pl', top, e); leaf_e.rotation_euler = (0, 0, a)
        sphere('pleaf', 1.0, (1.6, 0, 0.15), M('#35a04a' if i % 2 else '#4cb455', 0.6), leaf_e, scale=(1.9, 0.55, 0.14))
        sphere('pleaf2', 1.0, (3.1, 0, -0.45), M('#35a04a' if i % 2 else '#4cb455', 0.6), leaf_e, scale=(1.0, 0.38, 0.11)).rotation_euler = (0, 0.55, 0)
    for k in (-0.3, 0.25):
        sphere('coco', 0.32, (top[0] + k, -0.3, 7.1), M('#6a4020', 0.8), e)
    return e


def clouds_and_hills(cx, rnd, far=150, hills=True, hc=('#5aa878', '#74b890')):
    for x, z, s in ((-70, 62, 8), (35, 45, 5), (90, 75, 9), (-12, 90, 8), (-110, 40, 6), (62, 28, 4), (-40, 34, 3.5), (18, 66, 5)):
        cloud(cx + x, far + 40, z, s)
    if hills:
        for i, (x, a, h) in enumerate([(-105, 60, 20), (-25, 75, 14), (60, 55, 24), (140, 50, 17)]):
            sphere('hill', 1.0, (cx + x, far + 20, 0), M(hc[i % 2], 1.0), scale=(a, 18, h))


def text_png(name, lines, size, bg, fg, W_=768, H_=512, font=FONTB):
    p = os.path.join(HERE, name + '.png')
    im = Image.new('RGBA', (W_, H_), bg); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(font, size)
    n = len(lines)
    for i, t in enumerate(lines):
        tw = d.textlength(t, font=f)
        y = H_ / 2 - n * size * 0.62 + i * size * 1.24
        d.text(((W_ - tw) / 2, y), t, font=f, fill=fg)
    im.save(p)
    return p


def label(name, path, w, h, loc, parent=None, rz=0.0):
    fm = mat('#ffffff', 0.75, path, alpha_tex=True, key=('label', name))
    o = plane(name, w, h, loc, fm, parent)
    o.rotation_euler = (0, 0, rz)
    return o


# ------------------------------------------------------------------ the map
MW, MH = 3.4, 2.7


def map_png():
    p = os.path.join(HERE, 'map.png')
    S_ = (1020, 810)
    im = Image.new('RGBA', S_, (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = random.Random(4)
    d.rounded_rectangle((6, 6, S_[0] - 6, S_[1] - 6), 40, fill=(238, 214, 160, 255), outline=(140, 98, 50, 255), width=16)
    for _ in range(260):
        x, y = r.uniform(30, 990), r.uniform(30, 780); k = r.uniform(3, 12)
        d.ellipse((x, y, x + k, y + k * 0.6), fill=(222, 195, 138, 255))
    d.rectangle((40, 40, 980, 640), fill=(120, 196, 226, 255))
    for _ in range(60):
        x, y = r.uniform(60, 930), r.uniform(60, 610)
        d.arc((x, y, x + 34, y + 18), 200, 340, fill=(235, 250, 255, 255), width=4)
    d.ellipse((60, 330, 390, 630), fill=(226, 196, 128, 255))              # home island
    d.ellipse((85, 350, 360, 600), fill=(150, 200, 90, 255))
    for hx_, hy_ in ((140, 430), (215, 490), (260, 400)):                    # houses
        d.rectangle((hx_, hy_, hx_ + 54, hy_ + 40), fill=(250, 240, 220, 255), outline=(90, 60, 40, 255), width=4)
        d.polygon([(hx_ - 8, hy_), (hx_ + 27, hy_ - 32), (hx_ + 62, hy_)], fill=(208, 72, 60, 255))
    d.ellipse((500, 90, 950, 430), fill=(226, 196, 128, 255))               # jungle island
    d.ellipse((525, 110, 925, 405), fill=(62, 150, 80, 255))
    for tx_, ty_ in ((570, 300), (610, 200), (680, 320), (860, 300), (640, 260), (850, 210)):
        d.rectangle((tx_ - 6, ty_, tx_ + 6, ty_ + 36), fill=(120, 80, 40, 255))
        d.ellipse((tx_ - 30, ty_ - 34, tx_ + 30, ty_ + 14), fill=(38, 112, 62, 255))
    d.polygon([(680, 300), (750, 150), (795, 150), (865, 300)], fill=(130, 92, 76, 255))   # volcano
    d.polygon([(750, 150), (795, 150), (808, 185), (785, 170), (772, 196), (757, 168), (735, 182)], fill=(255, 110, 30, 255))
    for k, (sx_, sy_) in enumerate(((766, 122), (786, 96), (772, 70))):
        d.ellipse((sx_ - 18 - k * 4, sy_ - 14, sx_ + 18 + k * 4, sy_ + 14), fill=(245, 245, 245, 255))
    pts = [(230, 470), (330, 450), (420, 500), (500, 470), (540, 390), (600, 350), (650, 370)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for i in range(0, 4, 2):
            a, b = i / 4, (i + 1.2) / 4
            d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill=(90, 50, 30, 255), width=12)
    f = ImageFont.truetype(FONTB, 62)
    t = 'find me before sunset'
    d.text(((S_[0] - d.textlength(t, font=f)) / 2, 672), t, font=f, fill=(150, 40, 30, 255))
    im.save(p)
    return p


def mpos(u, v, dy=-0.05):
    """texture pixel (u, v) on the 1020x810 map -> local position."""
    return ((u / 1020 - 0.5) * MW, dy, (0.5 - v / 810) * MH)


def make_map(name):
    e = empty(name, (0, 0, -80))
    fm = mat('#ffffff', 0.9, map_png(), alpha_tex=True, key=('map',))
    plane(name + '_p', MW, MH, (0, 0, 0), fm, e)
    x = empty(name + '_x', mpos(230, 470), e)
    red = M('#e8202a', 0.5, emit=0.6, key=('xred',))
    for a in (0.78, -0.78):
        bx(name + '_xb', (0.5, 0.06, 0.12), (0, 0, 0), red, x, bev=0.02, rot=(0, a, 0))
    return e, x


# ------------------------------------------------------------------ creatures and props
def make_dog():
    e = empty('dog', (-300, 0, 0))
    c = '#d99a52'
    bx('d_body', (0.8, 1.5, 0.75), (0, 0.1, 0.85), c, e, 0.2)
    head = empty('d_head', (0, -0.7, 1.3), e)
    bx('d_hd', (0.85, 0.75, 0.75), (0, 0, 0.1), c, head, 0.2)
    bx('d_snout', (0.45, 0.35, 0.32), (0, -0.5, -0.02), '#f4d8b0', head, 0.1)
    sphere('d_nose', 0.11, (0, -0.7, 0.07), M('#1a1210', 0.4), head)
    for s in (-1, 1):
        sphere('d_eye', 0.085, (s * 0.21, -0.39, 0.24), M('#140e0c', 0.3), head)
        bx('d_ear', (0.2, 0.3, 0.55), (s * 0.5, 0.05, 0.22), '#8a5630', head, 0.08)
    bx('d_tongue', (0.2, 0.08, 0.3), (0, -0.62, -0.28), '#ff6f86', head, 0.04)
    legs = []
    for sx, sy in ((-0.27, -0.4), (0.27, -0.4), (-0.27, 0.62), (0.27, 0.62)):
        lg = empty('d_leg', (sx, sy, 0.6), e)
        bx('d_l', (0.24, 0.24, 0.62), (0, 0, -0.3), c, lg, 0.08)
        legs.append(lg)
    tail = empty('d_tail', (0, 0.85, 1.1), e)
    bx('d_t', (0.18, 0.18, 0.7), (0, 0.15, 0.3), c, tail, 0.07, rot=(-0.6, 0, 0))
    return e, legs, tail


def dog_run(dog, f0, f1, p0, p1):
    e, legs, tail = dog
    fd = heading(p0, p1)
    n = f1 - f0
    for i in range(0, n + 1, 2):
        u = i / n
        key(e, f0 + i, loc=(p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, 0.25 * abs(math.sin(i * 0.45))), rot=(0, 0, fd))
        for k, lg in enumerate(legs):
            key(lg, f0 + i, rot=(0.7 * math.sin(i * 0.9 + (0 if k in (0, 3) else PI)), 0, 0))
        key(tail, f0 + i, rot=(0, 0.5 * math.sin(i * 0.8), 0))


def make_boat(name):
    e = empty(name, (-300, 0, 0))
    wood = '#b5702f'; dk = '#8a4f1f'
    bx(name + '_floor', (2.8, 4.2, 0.25), (0, 0, 0.15), wood, e)
    for s in (-1, 1):
        bx(name + '_side', (0.3, 4.2, 0.95), (s * 1.45, 0, 0.6), wood, e, 0.1)
        bx(name + '_rim', (0.42, 4.4, 0.2), (s * 1.48, 0, 1.12), '#e8e0d0', e, 0.08)
    bx(name + '_stern', (3.2, 0.35, 1.05), (0, 2.15, 0.6), dk, e, 0.1)
    bx(name + '_bow', (2.2, 0.5, 1.0), (0, -2.3, 0.6), dk, e, 0.2)
    bx(name + '_stripe', (3.22, 0.1, 0.25), (0, -2.56 + 0.0, 0.7), '#e8473a', e, 0.03)
    bx(name + '_seat', (2.7, 0.7, 0.18), (0, 0.55, 0.7), dk, e, 0.05)
    oars = []
    for s in (-1, 1):
        o = empty(name + '_oar', (s * 1.55, 0.1, 1.2), e)
        cyl(name + '_shaft', 0.08, 3.0, (s * 1.0, 0, -0.35), M('#d9b071', 0.7), o, rot=(0, s * 1.9, 0), verts=8)
        bx(name + '_blade', (0.7, 0.12, 0.4), (s * 2.5, 0, -0.85), '#d9b071', o, 0.08, rot=(0, s * 0.35, 0))
        oars.append(o)
    return e, oars


def heart(name, s=1.0):
    e = empty(name, (-300, 0, 0))
    m = M('#ff3f6e', 0.35, emit=0.5, key=('heart',))
    sphere(name + '_a', 0.32 * s, (-0.22 * s, 0, 0.18 * s), m, e)
    sphere(name + '_b', 0.32 * s, (0.22 * s, 0, 0.18 * s), m, e)
    bx(name + '_c', (0.55 * s, 0.45 * s, 0.55 * s), (0, 0, -0.08 * s), m, e, 0.1 * s, rot=(0, PI / 4, 0))
    return e


def make_shark():
    e = empty('shark', (-300, 0, -20))
    gry = M('#5f86a8', 0.4); white = M('#eef4f8', 0.5); dk = M('#3f5f80', 0.5); tooth = M('#ffffff', 0.3, emit=0.2, key=('tooth',))
    body = empty('sh_body', (0, 0, 0), e)
    # nose points to -X
    sphere('sh_main', 1.0, (1.2, 0, 0.2), gry, body, scale=(3.4, 1.55, 1.55))
    sphere('sh_belly', 1.0, (1.0, 0, -0.45), white, body, scale=(3.0, 1.42, 1.0))
    sphere('sh_snout', 1.0, (-1.5, 0, 0.55), gry, body, scale=(1.7, 1.25, 0.8))
    cone('sh_fin', 0.95, 0.04, 2.2, (1.5, 0, 2.3), dk, body, verts=16, rot=(0, 0.5, 0)).scale = (1.1, 0.28, 1)
    for s in (-1, 1):
        cone('sh_side', 0.7, 0.04, 2.0, (1.0, s * 1.7, -0.3), dk, body, verts=16, rot=(-s * 1.9, 0, 0)).scale = (1, 0.3, 1)
    tail = empty('sh_tail', (4.2, 0, 0.3), body)
    cone('sh_tv', 0.8, 0.04, 2.4, (0.6, 0, 0.9), dk, tail, verts=16, rot=(0, 0.6, 0)).scale = (1, 0.25, 1)
    cone('sh_tv2', 0.6, 0.04, 1.6, (0.5, 0, -0.55), dk, tail, verts=16, rot=(0, 2.5, 0)).scale = (1, 0.25, 1)
    jaw = empty('sh_jaw', (-0.2, 0, -0.35), body)
    sphere('sh_jawm', 1.0, (-1.25, 0, -0.3), white, jaw, scale=(1.6, 1.15, 0.45))
    sphere('sh_mouth', 1.0, (-1.2, 0, -0.02), M('#8a1f30', 0.8), jaw, scale=(1.45, 1.0, 0.22))
    for i in range(8):
        for s in (-1, 1):
            x = -2.55 + i * 0.28
            w = 0.55 + min(i, 5) * 0.1
            cone('sh_tu', 0.11, 0.0, 0.3, (x, s * w, 0.02), tooth, body, verts=8, rot=(PI, 0, 0))
            cone('sh_tl', 0.09, 0.0, 0.25, (x + 0.34, s * w * 0.95, 0.16), tooth, jaw, verts=8)
    eyes_o, eyes_h = [], []
    for s in (-1, 1):
        a = sphere('sh_ew', 0.36, (-1.55, s * 1.06, 1.05), M('#ffffff', 0.3, emit=0.2, key=('tooth2',)), body)
        b = sphere('sh_ep', 0.19, (-1.66, s * 1.36, 1.05), M('#10151c', 0.2), body)
        g = sphere('sh_eg', 0.06, (-1.73, s * 1.53, 1.12), M('#ffffff', 0.2, emit=2.0, key=('glint',)), body)
        eyes_o += [a, b, g]
        for k, dz in ((-1, 0.62), (1, -0.62)):
            eyes_h.append(bx('sh_happy', (0.12, 0.12, 0.5), (-1.6 + k * 0.17, s * 1.34, 1.05), '#10151c', body, 0.04, rot=(0, k * -0.8, 0)))
    tagp = text_png('tag_dave', ['HELLO my name is', 'DAVE'], 92, (255, 255, 255, 255), (30, 40, 60, 255), 900, 420)
    tag = empty('sh_tag', (0.25, -1.75, 0.45), body)
    bx('sh_tagbg', (2.9, 0.06, 1.45), (0, 0.04, 0), '#e8473a', tag, 0.1)
    label('davetag', tagp, 2.7, 1.26, (0, -0.02, 0), tag)
    return dict(e=e, body=body, jaw=jaw, tail=tail, open_eyes=eyes_o, happy=eyes_h, tag=tag)


def cereal_box(name, parent=None, loc=(0, 0, 0), col='#ff8a1f', words=('CRUNCHY', 'LOOPS')):
    e = empty(name, loc, parent)
    bx(name + '_b', (1.5, 0.6, 2.2), (0, 0, 1.1), col, e, 0.05, 0.5)
    p = text_png(name + '_lbl', list(words), 112, (0, 0, 0, 0), (255, 255, 255, 255), 640, 420)
    label(name + '_l', p, 1.45, 0.95, (0, -0.32, 1.65), e)
    sphere(name + '_bowl', 0.45, (0, -0.3, 0.5), M('#3f8fe0', 0.4), e, scale=(1, 0.2, 0.6))
    for i in range(7):
        torus(name + '_lp', 0.13, 0.06, LOOPC[i % 6], (-0.45 + (i % 4) * 0.3, -0.36 - 0.01 * i, 0.72 + (i // 4) * 0.22), e, rot=(PI / 2, 0, 0))
    return e


def bowl(name, loc, col='#3f8fe0', parent=None, rnd=None, n=12):
    rnd = rnd or random.Random(3)
    e = empty(name, loc, parent)
    cone(name + '_c', 0.45, 0.8, 0.55, (0, 0, 0.28), col, e, verts=32, rough=0.4)
    cyl(name + '_milk', 0.73, 0.06, (0, 0, 0.55), M('#fbf7ee', 0.4), e, verts=32)
    for i in range(n):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 0.55)
        torus(name + '_lp', 0.11, 0.05, LOOPC[rnd.randrange(6)], (r * math.cos(a), r * math.sin(a), 0.6 + rnd.uniform(0, 0.06)), e, rot=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 0))
    return e


def table(x, y, z_top=1.7, w=4.6, d=2.6, col='#c98a4a'):
    bx('t_top', (w, d, 0.22), (x, y, z_top - 0.11), col, bev=0.08, rough=0.45)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx('t_leg', (0.25, 0.25, z_top - 0.2), (x + sx * (w / 2 - 0.3), y + sy * (d / 2 - 0.3), (z_top - 0.2) / 2), '#8a5a2c', bev=0.06)


def chair(x, y, rz=0.0, col='#e8473a', seat=0.9):
    e = empty('chair', (x, y, 0)); e.rotation_euler = (0, 0, rz)
    bx('c_seat', (1.4, 1.2, 0.18), (0, 0, seat), col, e)
    bx('c_back', (1.4, 0.18, 1.8), (0, 0.6, seat + 0.95), col, e)
    for sx in (-0.55, 0.55):
        for sy in (-0.45, 0.45):
            bx('c_leg', (0.16, 0.16, seat), (sx, sy, seat / 2), '#8a5a2c', e, 0.04)
    return e


def milk(x, y, z, parent=None):
    e = empty('milk', (x, y, z), parent)
    bx('mk_b', (0.75, 0.75, 1.3), (0, 0, 0.65), '#ffffff', e, 0.06, 0.4)
    bx('mk_t', (0.75, 0.45, 0.45), (0, 0, 1.45), '#4f9cf0', e, 0.14)
    bx('mk_s', (0.77, 0.77, 0.35), (0, 0, 0.5), '#4f9cf0', e, 0.05)
    p = text_png('milk_lbl', ['MILK'], 150, (0, 0, 0, 0), (30, 90, 180, 255), 512, 220)
    label('mk_l', p, 0.72, 0.31, (0, -0.39, 0.95), e)
    return e


# ------------------------------------------------------------------ build
def kitchen(x, wall_a, wall_b, rnd, name):
    floor = mat('#c8935a', 0.55, tex_planks('floor_s08', '#c8935a', 7, 3), scale=0.22)
    wall = mat(wall_a, 0.85, tex_stripes(name + '_wall', wall_a, wall_b, 10), scale=0.3)
    bx('kfloor', (18, 20, 0.2), (x, -3, -0.1), floor, bev=0)
    bx('kwall', (18, 0.3, 11), (x, 6, 5.5), wall, bev=0)
    for s in (-1, 1):
        bx('kside', (0.3, 14, 11), (x + s * 8, -1, 5.5), wall, bev=0)
    bx('kskirt', (16, 0.4, 0.4), (x, 5.75, 0.2), '#f6f1e7', bev=0.02)
    # window with a view
    bx('kwin', (3.6, 0.1, 2.8), (x + 2.6, 5.82, 4.9), M('#aee0ff', 0.2, emit=1.1, key=('kview',)), bev=0)
    sphere('kbush', 1.0, (x + 1.8, 5.78, 3.8), M('#4cb455', 0.8), scale=(1.1, 0.05, 0.8))
    sphere('kbush2', 1.0, (x + 3.5, 5.77, 3.7), M('#35a04a', 0.8), scale=(0.9, 0.05, 1.0))
    for dx, dz, w, h in ((0, 1.45, 3.9, 0.18), (0, -1.45, 3.9, 0.3), (-1.85, 0, 0.18, 3.0), (1.85, 0, 0.18, 3.0), (0, 0, 0.12, 2.9)):
        bx('kframe', (w, 0.3, h), (x + 2.6 + dx, 5.72, 4.9 + dz), '#ffffff', bev=0.04)
    for s in (-1, 1):
        bx('kcurtain', (0.8, 0.25, 3.3), (x + 2.6 + s * 2.2, 5.6, 4.9), '#ff7a59', bev=0.2)
    # fridge, shelf, pictures, clock, plant, rug
    bx('fridge', (2.2, 1.4, 5.4), (x - 5.6, 5.0, 2.7), '#8fd0c8', bev=0.25, rough=0.35)
    bx('fr_line', (2.22, 0.05, 0.08), (x - 5.6, 4.28, 3.6), '#4f9890', bev=0)
    for hz in (4.4, 2.7):
        bx('fr_h', (0.15, 0.15, 0.9), (x - 4.8, 4.2, hz), '#f4f4f4', bev=0.05)
    for i, c in enumerate(('#ff4f5e', '#ffe23f', '#4fb4ff')):
        bx('magnet', (0.35, 0.06, 0.35), (x - 6.1 + i * 0.45, 4.27, 4.6 - (i % 2) * 0.35), c, bev=0.08)
    bx('shelf', (3.4, 0.8, 0.18), (x - 2.4, 5.55, 5.6), '#8a5a2c')
    for i, c in enumerate(('#ff8a1f', '#5fd36a', '#b47cff', '#ffd23f')):
        cyl('jar', 0.3, 0.75 - (i % 2) * 0.2, (x - 3.6 + i * 0.8, 5.5, 6.05 - (i % 2) * 0.1), M(c, 0.3), verts=16)
    for px_, pz_, c in ((-0.6, 4.2, '#4fb4ff'), (5.9, 5.4, '#ffd23f'), (-2.0, 7.4, '#5fd36a'), (1.0, 7.7, '#ff6f86')):
        bx('pic', (1.3, 0.12, 1.1), (x + px_, 5.8, pz_), '#7a4a28', bev=0.05)
        bx('pic_in', (1.0, 0.05, 0.8), (x + px_, 5.72, pz_), c, bev=0)
        sphere('pic_sun', 0.18, (x + px_ + 0.2, 5.68, pz_ + 0.1), M('#ffffff', 0.5), scale=(1, 0.2, 1))
    cyl('clock', 0.75, 0.12, (x - 5.4, 5.75, 7.0), M('#ffffff', 0.4), rot=(PI / 2, 0, 0))
    bx('hand', (0.08, 0.05, 0.5), (x - 5.4, 5.66, 7.2), '#222222', bev=0)
    bx('hand2', (0.4, 0.05, 0.08), (x - 5.22, 5.66, 7.0), '#222222', bev=0)
    bx('counter', (4.0, 1.4, 1.8), (x + 5.6, 5.0, 0.9), '#f2e6d0', bev=0.1)
    bx('countertop', (4.2, 1.6, 0.2), (x + 5.6, 5.0, 1.9), '#7a5a48', bev=0.05)
    cone('pot', 0.35, 0.5, 0.7, (x + 6.6, 5.0, 2.35), '#d8603c')
    for i in range(6):
        sphere('pl', 0.38, (x + 6.6 + math.cos(i) * 0.35, 5.0 + math.sin(i) * 0.3, 3.0 + (i % 3) * 0.25), M('#3faa52', 0.7), scale=(1, 0.6, 1.2))
    cyl('rug', 3.6, 0.03, (x, 1.0, 0.02), M('#4f7fd0', 0.95), verts=48)
    cyl('rug2', 2.8, 0.035, (x, 1.0, 0.03), M('#ffd27a', 0.95), verts=48)


def build():
    sc = new_scene(NF, samples=4)
    try:
        sc.cycles.use_light_tree = False
    except Exception:
        pass
    bg = world('#8fd0ff', 1.0)
    sc.view_settings.exposure = 0.02
    rnd = random.Random(88)
    S = dict(sc=sc)
    sun_o, sun_l = sun(2.8, (0.85, 0.15, -0.6), '#fff0d8', 0.12)
    sun2_o, sun2_l = sun(0.7, (1.2, 0.0, 0.8), '#d8e6ff', 0.3)
    S.update(sun=sun_l, sun2=sun2_l)

    # ================= kitchen (hero) and grandpa's kitchen (flashback)
    kitchen(KX, '#ffd98a', '#ffcd6c', rnd, 'kit')
    table(KX, 0.2)
    S['box'] = cereal_box('cbox', loc=(KX - 1.5, 0.3, 1.7))
    bowl('kbowl', (KX + 1.2, -0.1, 1.7), rnd=rnd)
    milk(KX + 2.0, 0.8, 1.7)
    bx('spoon', (0.12, 1.0, 0.06), (KX + 0.2, -0.6, 1.74), '#d8dde4', bev=0.02, rough=0.2, rot=(0, 0, 0.5))
    for i in range(16):
        torus('spill', 0.13, 0.06, LOOPC[i % 6], (KX + rnd.uniform(-1.4, 0.4), rnd.uniform(-0.9, 0.3), 1.76), rot=(0, 0, rnd.uniform(0, 3)))
    area((KX + 2, -8, 8), 700, 6, '#fff2e0', (KX, 1, 2.5))
    area((KX - 6, -2, 6), 180, 4, '#ffd9a0', (KX, 2, 2.5))
    S['flyloops'] = [torus('fly%d' % i, 0.16, 0.08, LOOPC[i % 6], (-300, 0, 0)) for i in range(16)]
    gl = bpy.data.lights.new('mapglow', 'POINT'); gl.energy = 0; gl.color = (1.0, 0.75, 0.25); gl.shadow_soft_size = 0.5
    glo = bpy.data.objects.new('mapglow', gl); sc.collection.objects.link(glo); glo.location = (KX, -0.4, 3.6)
    S['mapglow'] = gl

    kitchen(HX, '#b9a8d8', '#a896c8', rnd, 'gp')
    table(HX, 0.2)
    chair(HX - 3.0, 0.2, -PI / 2, '#8a6ac0'); chair(HX + 3.0, 0.2, PI / 2, '#e8473a')
    S['stackbox'] = [cereal_box('sb%d' % i, loc=(HX + px_, py_, pz_), col=c) for i, (px_, py_, pz_, c) in enumerate((
        (3.9, 3.6, 0.0, '#ff8a1f'), (5.5, 3.6, 0.0, '#e8473a'), (4.7, 3.6, 2.2, '#3f8fe0'), (7.0, 3.4, 0.0, '#5fb04a'),
        (-4.0, 3.8, 0.0, '#7a4fd0'), (-2.5, 3.8, 0.0, '#ff8a1f'), (-3.3, 3.8, 2.2, '#e8473a'), (6.2, 3.6, 2.2, '#7a4fd0')))]
    S['gbox'] = cereal_box('gbox', loc=(HX + 1.7, 0.2, 1.7))
    S['gbowls'] = [bowl('gb1', (HX - 1.6, 0.0, 1.7), '#e8473a', rnd=rnd), bowl('gb2', (HX + 1.6, 0.0, 1.7), '#3f8fe0', rnd=rnd)]
    S['gmilk'] = milk(HX - 0.3, 0.7, 1.7)
    area((HX + 2, -8, 8), 620, 6, '#f0e8ff', (HX, 1, 2.5))

    # ================= town
    ground = mat('#69bc50', 0.95, tex_polka('grass_s08', '#69bc50', '#7cca60', 14, 0.18), scale=0.12)
    bx('tground', (360, 340, 0.4), (TX, 80, -0.2), ground, bev=0)
    bx('road', (9, 220, 0.1), (TX, 60, 0.02), '#6b6e78', bev=0, rough=0.9)
    for i in range(30):
        bx('lane', (0.3, 2.4, 0.04), (TX, -30 + i * 6, 0.09), '#ffd23f', bev=0)
    for s in (-1, 1):
        bx('walk', (3, 220, 0.14), (TX + s * 6.1, 60, 0.05), '#d8d0c4', bev=0.04)
    cols = [('#ffb59a', '#c4473c'), ('#9fd0f5', '#3d5fa8'), ('#ffe28a', '#3f8f6a'), ('#d9b3ff', '#7a3f8f'), ('#a8e6b0', '#c4473c'), ('#ffc0d8', '#8a5a36')]
    k = 0
    for y in (16, 34, 54, 76):
        for s in (-1, 1):
            c = cols[k % 6]; k += 1
            house(TX + s * (13.5 + (y > 40) * 1.5), y + (s > 0) * 4, c[0], c[1])
    house(TX - 3.0, 8.0 + 90, '#ffe28a', '#c4473c', 10, 7)
    # kid's home, door facing the camera
    house(TX - 12.0, -2.0, '#9fd0f5', '#c4473c', 9, 6)
    for s in (-1, 1):
        for y in range(-22, 90, 9):
            if s < 0 and y < 0:
                continue
            if y % 18 == 5 or y > 40:
                tree(TX + s * rnd.uniform(9.2, 10.5), y + 4, rnd.uniform(0.75, 1.05), ['#3faa52', '#57b545', '#2f9a50'][rnd.randrange(3)])
    for i in range(80):
        x = TX + rnd.choice((-1, 1)) * rnd.uniform(8, 17); y = rnd.uniform(-25, 12)
        if x < TX - 7 and -5 < y < 1:
            continue
        flower(x, y, ['#ff5a7a', '#ffffff', '#b47cff', '#ff9f1c'][rnd.randrange(4)])
    for i in range(110):
        tuft(TX + rnd.choice((-1, 1)) * rnd.uniform(8, 24), rnd.uniform(-30, 60), rnd)
    for i in range(14):
        bx('picket', (0.35, 0.15, 1.3), (TX + 8.2, -20 + i * 0.75, 0.65), '#f6f3ec', bev=0.1)
    bx('prail', (0.12, 10.4, 0.2), (TX + 8.2, -15, 0.95), '#f6f3ec', bev=0.04)
    bx('mbpost', (0.25, 0.25, 1.4), (TX + 5.6, -3, 0.7), '#7a4a28')
    bx('mbox', (0.8, 1.2, 0.7), (TX + 5.6, -3, 1.7), '#e8473a', bev=0.3)
    cyl('hydrant', 0.35, 1.0, (TX - 5.6, 6, 0.5), M('#e8473a', 0.4))
    sphere('hyd_t', 0.36, (TX - 5.6, 6, 1.05), M('#e8473a', 0.4))
    # clock tower landmark
    bx('tower', (6, 6, 20), (TX + 7, 105, 10), '#e8d8b8', bev=0.3)
    cone('troof', 5.2, 0.1, 6, (TX + 7, 105, 23), '#c4473c', verts=4, rot=(0, 0, PI / 4))
    cyl('tface', 1.8, 0.2, (TX + 7, 101.9, 16), M('#ffffff', 0.4), rot=(PI / 2, 0, 0))
    bx('thand', (0.2, 0.1, 1.4), (TX + 7, 101.7, 16.5), '#222222', bev=0)
    clouds_and_hills(TX, rnd, 170)
    area((TX + 12, -22, 20), 3000, 12, '#fff0e0', (TX, 6, 2))

    # ================= beach and ocean
    sand = mat('#f2d491', 0.95, tex_polka('sand_s08', '#f2d491', '#e8c67e', 22, 0.14), scale=0.14)
    bx('sand', (320, 82, 1.0), (BX, -31, -0.5), sand, bev=0)
    sea = mat('#1f9fd8', 0.12, emit=0.08, key=('sea',))
    bx('sea', (700, 420, 0.5), (BX, 220, -0.45), sea, bev=0)
    foam = M('#f2fcff', 0.4, emit=0.35, key=('foam',))
    for i in range(70):
        sphere('foam', rnd.uniform(0.3, 0.8), (BX - 40 + i * 1.15, 10.2 + math.sin(i * 0.7) * 0.6, -0.12), foam, scale=(1.4, 0.8, 0.3))
    S['waves'] = empty('waves', (BX, 0, 0))
    for i in range(240):
        bx('wave', (rnd.uniform(1.2, 3.5), 0.18, 0.08), (rnd.uniform(-50, 50), rnd.uniform(13, 120), -0.17), foam, S['waves'], 0.03)
    palm(BX - 9, 6, 1.0, -0.12); palm(BX + 10, 2, 0.9, 0.16); palm(BX + 13, 8, 1.15, 0.1); palm(BX - 15, -2, 0.85, -0.18)
    cyl('um_pole', 0.1, 3.6, (BX + 5.8, 3.0, 1.8), M('#ffffff', 0.4))
    for i in range(8):
        a = i / 8 * 2 * PI
        bx('um', (1.9, 1.0, 0.16), (BX + 5.8 + math.cos(a) * 0.95, 3.0 + math.sin(a) * 0.95, 3.45), '#ff4f5e' if i % 2 else '#ffffff', bev=0.06, rot=(0, 0.3, a))
    sphere('um_top', 0.22, (BX + 5.8, 3.0, 3.75), M('#ffd23f', 0.5))
    bx('towel', (2.4, 3.2, 0.06), (BX + 6.0, 0.4, 0.04), '#4fd0c0', bev=0.02)
    sphere('ball', 0.65, (BX + 3.9, 1.0, 0.65), M('#ff4f5e', 0.35))
    torus('ball_s', 0.62, 0.09, '#ffffff', (BX + 3.9, 1.0, 0.65), rot=(0.7, 0.3, 0))
    for dx, dy, hh in ((-6.0, -2.0, 1.3), (-6.9, -2.3, 0.9), (-5.2, -2.4, 0.9)):
        cyl('castle', 0.45, hh, (BX + dx, dy, hh / 2), M('#e0b86a', 0.95), verts=16)
        cone('ctop', 0.5, 0.0, 0.55, (BX + dx, dy, hh + 0.27), '#d8a858', verts=16)
    for i in range(70):
        x = BX + rnd.uniform(-24, 24); y = rnd.uniform(-28, 8)
        if i % 3 == 0:
            sphere('shell', rnd.uniform(0.1, 0.22), (x, y, 0.05), M(['#ffffff', '#ffb0a0', '#ffd8f0'][i % 9 // 3], 0.5), scale=(1.2, 1, 0.45))
        else:
            pebble(x, y, rnd.uniform(0.06, 0.18), '#c9a86c')
    for s in range(5):
        a = s / 5 * 2 * PI
        bx('star', (0.75, 0.24, 0.12), (BX - 3.0 + math.cos(a) * 0.3, -3.5 + math.sin(a) * 0.3, 0.08), '#ff7a3c', bev=0.06, rot=(0, 0, a))
    crab = empty('crab', (BX + 2.5, -3.0, 0))
    sphere('crb', 0.4, (0, 0, 0.32), M('#e8473a', 0.5), crab, scale=(1.3, 1, 0.65))
    for s in (-1, 1):
        sphere('claw', 0.2, (s * 0.7, -0.25, 0.45), M('#e8473a', 0.5), crab)
        sphere('creye', 0.09, (s * 0.16, -0.3, 0.62), M('#111111', 0.3), crab)
    S['crab'] = crab
    # jungle island and far volcano across the water
    for x, y, a, h in ((8, 150, 40, 13), (-18, 156, 22, 9), (34, 158, 20, 8)):
        sphere('isle', 1.0, (BX + x, y, -0.5), M('#3f9a58', 1.0), scale=(a, 14, h))
    for x in (-32, -14, 2, 18, 40):
        palm(BX + x, 136, 1.4, rnd.uniform(-0.2, 0.2))
    cone('fvol', 30, 5, 36, (BX + 10, 185, 17), '#8a6258')
    cone('flava', 5.4, 4.6, 1.4, (BX + 10, 185, 35.4), M('#ff7a1f', 0.6, emit=3.0, key=('lava',)))
    for i in range(5):
        sphere('fsmoke', 3 + i * 0.9, (BX + 10 + i * 1.8, 185, 39 + i * 4.5), M('#f4f0f0', 1.0, emit=0.25, key=('smk',)))
    clouds_and_hills(BX, rnd, 210, hills=False)
    area((BX + 12, -22, 20), 2600, 12, '#fff0e0', (BX, 4, 2))
    boat, oars = make_boat('boat'); boat.location = (BX - 1.0, 5.2, 0.0); S['boat'] = boat
    bloop = torus('bigloop', 0.48, 0.21, '#ffb12e', (0.0, -0.6, 0.52), boat, rot=(0.25, 0, 0))
    for i in range(10):
        sphere('sug', 0.04, (math.cos(i * 0.63) * 0.48, math.sin(i * 0.63) * 0.48, 0.2), M('#ffffff', 0.4, emit=0.4, key=('sug',)), bloop)
    S['bigloop'] = bloop
    S['prints'] = empty('prints', (BX, 0, 0))
    for i in range(14):
        bx('print', (0.34, 0.6, 0.05), (-9.0 + i * 0.52, -1.5 + i * 0.36 + (0.28 if i % 2 else -0.28), 0.02), '#a8844c', S['prints'], 0.02, rot=(0, 0, -0.95))
    ob, ooars = make_boat('oboat'); S['oboat'], S['oars'] = ob, ooars
    shk = make_shark(); S['shark'] = shk
    sw = empty('sandwich', (-300, 0, 0))
    bx('sw1', (1.1, 0.8, 0.22), (0, 0, 0.28), '#e8b870', sw, 0.1)
    bx('sw2', (1.2, 0.9, 0.1), (0, 0, 0.12), '#5fd36a', sw, 0.04)
    bx('sw3', (1.14, 0.84, 0.12), (0, 0, 0.0), '#e8473a', sw, 0.04)
    bx('sw4', (1.2, 0.9, 0.08), (0, 0, -0.1), '#ffd23f', sw, 0.03)
    bx('sw5', (1.1, 0.8, 0.22), (0, 0, -0.26), '#e8b870', sw, 0.1)
    S['sandwich'] = sw
    S['hearts'] = [heart('heart%d' % i, 1.0 + 0.3 * (i % 2)) for i in range(5)]
    S['fin'] = cone('lonefin', 0.9, 0.04, 2.0, (-300, 0, 0), '#3f5f80', verts=16)
    S['fin'].scale = (1.1, 0.25, 1)
    S['wake'] = [sphere('wake%d' % i, 0.35, (-300, 0, 0), foam, scale=(1.3, 1.3, 0.3)) for i in range(10)]

    # ================= jungle with a canyon and a rope bridge
    jg = mat('#4a9a44', 0.95, tex_polka('jground_s08', '#4a9a44', '#5cb050', 12, 0.2), scale=0.1)
    cliff = mat('#a06a44', 0.95, tex_bricks('cliff_s08', '#9a6440', '#6e4530'), scale=0.09)
    bx('far_top', (320, 150, 0.8), (JX, 89, -0.4), jg, bev=0)
    bx('far_face', (320, 2.0, 24), (JX, 15.2, -12.6), cliff, bev=0.1)
    bx('near_top', (320, 60, 0.8), (JX, -44, -0.4), jg, bev=0)
    bx('near_face', (320, 2.0, 24), (JX, -15.2, -12.6), cliff, bev=0.1)
    river = mat('#24a8d8', 0.1, emit=0.15, key=('river',))
    bx('river', (320, 30, 0.5), (JX, 0, -15.0), river, bev=0)
    S['rfoam'] = empty('rfoam', (JX, 0, -14.7))
    for i in range(90):
        bx('rf', (rnd.uniform(1.0, 3.4), rnd.uniform(0.2, 0.5), 0.1), (rnd.uniform(-60, 40), rnd.uniform(-13, 13), 0), foam, S['rfoam'], 0.04)
    for i in range(16):
        x = JX + rnd.choice((-1, 1)) * rnd.uniform(5, 26); y = rnd.uniform(-11, 11)
        sphere('rrock', rnd.uniform(0.8, 2.0), (x, y, -14.6), M('#8a8f98', 0.9), scale=(1.2, 1, 0.8))
    for s, yy in ((1, 15.6), (-1, -15.6)):
        for i in range(46):
            x = JX + rnd.uniform(-34, 34)
            if abs(x - JX) < 3:
                continue
            sphere('ledgebush', rnd.uniform(0.6, 1.5), (x, yy - s * 1.0, rnd.uniform(-3.5, 0.1)), M(['#3faa52', '#2f8a40', '#57b545'][i % 3], 0.8), scale=(1.2, 0.8, 0.9))
    for i in range(150):
        x = JX + rnd.uniform(-60, 60); y = rnd.uniform(19, 90)
        if abs(x - JX) < 6 and y < 50:
            continue
        if i % 3 == 0:
            palm(x, y, rnd.uniform(0.7, 1.4), rnd.uniform(-0.2, 0.2))
        else:
            tree(x, y, rnd.uniform(0.8, 1.6), ['#2f9a50', '#3faa52', '#1f7a44', '#57b545'][rnd.randrange(4)])
    for x, y in ((-11, -23), (12, -24), (-16, -30), (17, -19), (-20, -20)):
        palm(JX + x, y, rnd.uniform(0.9, 1.2), rnd.uniform(-0.15, 0.15))
    for i in range(130):
        x = JX + rnd.uniform(-22, 22)
        y = rnd.uniform(16, 46) if i % 4 else rnd.uniform(-30, -16)
        if abs(x - JX) < 2.5:
            continue
        if i % 3:
            tuft(x, y, rnd, s=1.6)
        else:
            flower(x, y, ['#ff3f8e', '#ffd423', '#ff7a1f', '#b47cff'][rnd.randrange(4)], rnd.uniform(0.7, 1.6))
    for i in range(26):
        x = JX + rnd.uniform(-24, 24); y = rnd.uniform(20, 40)
        if abs(x - JX) < 4:
            continue
        for a in range(5):
            sphere('bigleaf', 1.0, (x + math.cos(a * 1.25) * 0.9, y + math.sin(a * 1.25) * 0.9, 0.7), M('#2f9a50' if a % 2 else '#4cb455', 0.6), scale=(1.0, 0.45, 0.5))
    parrot = empty('parrot', (JX - 4.0, 24, 5.6))
    sphere('pbody', 0.55, (0, 0, 0), M('#e8303a', 0.5), parrot, scale=(0.9, 0.9, 1.35))
    sphere('phead', 0.42, (0, -0.1, 0.85), M('#e8303a', 0.5), parrot)
    cone('pbeak', 0.2, 0.0, 0.45, (0, -0.55, 0.8), '#ffd23f', parrot, verts=12, rot=(PI / 2, 0, 0))
    for s in (-1, 1):
        sphere('peye', 0.08, (s * 0.2, -0.45, 0.98), M('#111111', 0.3), parrot)
        sphere('pwing', 0.4, (s * 0.55, 0.1, -0.05), M('#2f6fe0', 0.5), parrot, scale=(0.4, 0.8, 1.3))
    bx('ptail', (0.3, 0.15, 1.1), (0, 0.2, -1.0), '#ffd23f', parrot)
    bx('pbranch', (4.0, 0.35, 0.35), (-0.5, 0, -0.85), '#7a4a28', parrot)
    bx('ptrunk', (0.6, 0.6, 9), (-2.4, 0.3, -2.0), '#7a4a28', parrot)
    S['parrot'] = parrot
    for i in range(26):
        x = JX + rnd.choice((-1, 1)) * rnd.uniform(3.5, 16); y = rnd.uniform(20, 44); h = rnd.uniform(2, 6)
        cyl('hvine', 0.07, h, (x, y, 11 - h / 2), M('#2f7a34', 0.8), verts=6)
        for k in range(int(h)):
            sphere('vl', 0.28, (x + (0.2 if k % 2 else -0.2), y, 11 - k - 0.5), M('#4cb455', 0.6), scale=(1, 0.4, 0.6))
    S['trail'] = empty('trail', (JX, 0, 0))
    for i in range(46):
        y = 46 - i * 0.7
        torus('tr', 0.3, 0.13, LOOPC[i % 6], (math.sin(i * 0.33) * 1.1 * min(1, (y - 14) / 8), y, 0.16), S['trail'], rot=(0, 0, 0))
    # bridge
    S['planks'] = []
    wood = ['#c28a4a', '#b07a3c', '#d09a58']

    def bz(y):
        return -1.5 * max(0.0, 1 - (y / 14.5) ** 2)
    S['bz'] = bz
    n = 34
    for i in range(n):
        y = -14.0 + i * 28.0 / (n - 1)
        pe = empty('plank%d' % i, (JX, y, bz(y)))
        bx('pk', (3.4, 0.68, 0.22), (0, 0, -0.11), wood[i % 3], pe, 0.06)
        for s in (-1.75, 1.75):
            bx('rail', (0.13, 0.9, 0.13), (s, 0, 1.7), '#e0c080', pe, 0.04, rot=(math.atan((bz(y + 0.4) - bz(y - 0.4)) / 0.8), 0, 0))
            bx('under', (0.14, 0.9, 0.14), (s * 0.95, 0, -0.18), '#a8844c', pe, 0.04)
            if i % 2 == 0:
                bx('drop', (0.08, 0.08, 1.7), (s, 0, 0.85), '#e0c080', pe, 0.02)
        S['planks'].append((pe, y))
    for s in (-1.75, 1.75):
        for y in (-14.6, 14.6):
            bx('bpost', (0.5, 0.5, 3.0), (JX + s * 1.1, y, 1.5), '#7a4a28')
    vine = empty('vine', (JX, -7.0, 11.5))
    cyl('vn', 0.16, 11.0, (0, 0, -5.5), M('#3f8a34', 0.8), vine, verts=8)
    for i in range(14):
        sphere('vnl', 0.3, (0.3 if i % 2 else -0.3, 0, -0.8 - i * 0.55), M('#4cb455', 0.6), vine, scale=(1, 0.4, 0.55))
    vine.rotation_euler = (0.0, 0, 0)
    S['vine'] = vine
    bx('vbranch', (26, 0.9, 0.9), (JX + 10, -7.0, 11.8), '#7a4a28', bev=0.3)
    bx('vtrunk', (1.6, 1.6, 30), (JX + 22, -7.0, -2), '#7a4a28', bev=0.4)
    for i in range(20):
        sphere('vbl', rnd.uniform(1.0, 2.0), (JX + rnd.uniform(-2, 24), -7.0 + rnd.uniform(-1, 1), 12.8 + rnd.uniform(0, 1.2)), M(['#3faa52', '#2f8a40'][i % 2], 0.8))
    clouds_and_hills(JX, rnd, 140, hc=('#3f8a60', '#549a70'))
    area((JX + 14, -30, 24), 4200, 12, '#fff0e0', (JX, 0, 0))
    area((JX - 8, 14, 16), 1200, 8, '#fff0e0', (JX, 28, 0))

    # ================= volcano
    bx('vground', (500, 400, 0.8), (VX, 90, -0.4), ground, bev=0)
    VY, R0, R1, VH = 70.0, 46.0, 10.0, 48.0
    S['vol'] = (VY, R0, R1, VH)
    cone('volc', R0, R1, VH, (VX, VY, VH / 2), mat('#8a5a4a', 0.95, tex_bricks('rock_s08', '#8a5a4a', '#6a4238'), scale=0.08), verts=56)
    lava = M('#ff6a14', 0.6, emit=3.5, key=('lava2',))
    cone('rim', R1 + 0.4, R1 - 0.2, 2.0, (VX, VY, VH + 0.4), lava)
    for a, ln_ in ((-0.55, 22), (0.15, 12), (0.75, 26), (-1.0, 16)):
        for i in range(int(ln_ / 1.2)):
            z = VH - i * 1.2; r = R0 - (R0 - R1) * z / VH + 0.1
            aa = a + math.sin(i * 0.5) * 0.03
            sphere('drip', max(0.35, 1.2 - i * 0.05), (VX + r * math.sin(aa), VY - r * math.cos(aa), z), lava, scale=(1, 0.6, 1.4))
    S['smoke'] = [sphere('smoke%d' % i, 1.0, (-300, 0, 0), M('#efe8ea', 1.0, emit=0.2, key=('smk2',))) for i in range(9)]
    for i in range(80):
        x = VX + rnd.uniform(-90, 90); y = rnd.uniform(-10, 40)
        if abs(x - VX) < 15 and y > -12:
            continue
        if math.hypot(x - VX, y - VY) < R0 + 3:
            continue
        palm(x, y, rnd.uniform(0.8, 1.5), rnd.uniform(-0.2, 0.2))
    for i in range(60):
        pebble(VX + rnd.uniform(-30, 30), rnd.uniform(-20, 20), rnd.uniform(0.3, 1.2), '#7a5a50')
    for i in range(80):
        x = VX + rnd.uniform(-22, 22); y = rnd.uniform(-30, 8)
        if abs(x - VX) < 3:
            continue
        tuft(x, y, rnd, s=1.5)
    # climbing path on the front face
    path = []

    def surf_y(x, z):
        r = R0 - (R0 - R1) * z / VH
        return VY - math.sqrt(max(1.0, r * r - (x - VX) ** 2))
    S['surf_y'] = surf_y
    for i in range(40):
        u = i / 39
        x = VX - 8 + 16 * u; z = 9.0 + 10.0 * u
        y = surf_y(x, z - 0.6) - 1.1
        S.setdefault('ledges', []).append(bx('ledge', (1.6, 3.2, 1.0), (x, y + 0.6, z - 0.5), ['#d8b48c', '#c8a078'][i % 2], bev=0.25))
        if i % 5 == 2:
            sphere('lrock', 0.5, (x, y + 1.6, z + 0.3), M('#8a5a4a', 0.95))
        path.append((x, y, z))
    S['path'] = path
    for i in range(150):
        x = VX + rnd.uniform(-16, 16); z = rnd.uniform(2.0, 30.0)
        zp = 9.0 + 10.0 * min(1.0, max(0.0, (x - VX + 8) / 16))
        if zp - 1.8 < z < zp + 4.0:
            continue
        y = surf_y(x, z)
        if i % 3 == 0:
            for k in range(3):
                sphere('sbush', rnd.uniform(0.35, 0.8), (x + rnd.uniform(-0.7, 0.7), y - 0.2, z + rnd.uniform(-0.3, 0.4)), M(['#3f9a3a', '#5fae44', '#2f7a34'][k], 0.85))
        else:
            sphere('srk', rnd.uniform(0.3, 1.1), (x, y, z), M(['#6a4238', '#9a6a58', '#54342c'][i % 3], 0.95), scale=(1.2, 0.9, 0.85))
    for x0, z0, n_ in ((-3.5, 27.0, 11), (5.5, 31.0, 12), (-7.0, 7.0, 7), (6.0, 11.0, 8)):
        for i in range(n_):
            z = z0 - i * 0.75; x = VX + x0 + math.sin(i * 0.8) * 0.5
            sphere('crack', 0.45, (x, surf_y(x, z) - 0.15, z), lava, scale=(0.8, 0.6, 1.3))
    sunm = M('#ffb03a', 0.6, emit=4.0, key=('sundisc',))
    S['sundisc'] = sphere('sundisc', 9.0, (-300, 0, -50), sunm)
    clouds_and_hills(VX, rnd, 250, hills=False)
    area((VX + 18, -30, 34), 6000, 14, '#fff0e0', (VX, 20, 12))
    area((VX - 20, -6, 30), 2500, 8, '#ffd0a0', (VX, 34, 16))

    # ================= summit
    rock = mat('#a8745c', 0.95, tex_polka('srock_s08', '#a8745c', '#96644e', 12, 0.3), scale=0.14)
    cyl('plat', 20.0, 3.0, (SX, 0, -1.5), rock, verts=56)
    cone('under', 70, 19, 40, (SX, 0, -23), '#7a4e40', verts=56)
    bx('ssea', (900, 600, 0.4), (SX, 150, -42), sea, bev=0)
    for x, y, a in ((-45, 110, 18), (30, 150, 26), (75, 90, 14), (-90, 170, 22)):
        sphere('sisle', 1.0, (SX + x, y, -42), M('#3f8a58', 1.0), scale=(a, a * 0.5, a * 0.35))
    for i in range(40):
        a = -0.2 + i / 39 * (PI + 0.4)
        r = 17.5 + rnd.uniform(-1, 1)
        x, y = r * math.cos(a), r * math.sin(a) * 0.75
        if abs(x) < 6 and y > 5:
            h = rnd.uniform(0.6, 1.2)
        else:
            h = rnd.uniform(1.0, 2.8)
        sphere('srock', h, (SX + x, y, h * 0.3), M(['#8a5a48', '#9a6852', '#7a4c3e'][i % 3], 0.95), scale=(1.1, 1, 1.0))
    crater_y = 9.0
    cyl('crater', 4.0, 0.12, (SX, crater_y, 0.05), lava, verts=40)
    for i in range(22):
        a = i / 22 * 2 * PI
        sphere('crim', rnd.uniform(0.6, 1.0), (SX + 4.4 * math.cos(a), crater_y + 3.2 * math.sin(a), 0.2), M('#6a3e32', 0.95))
    for i in range(24):
        sphere('ember', rnd.uniform(0.05, 0.12), (SX + rnd.uniform(-4, 4), crater_y + rnd.uniform(-2, 2), rnd.uniform(0.6, 6)), lava)
    for i in range(60):
        x = rnd.uniform(-15, 15); y = rnd.uniform(-15, 5)
        if math.hypot(x, y) < 4:
            continue
        pebble(SX + x, y, rnd.uniform(0.1, 0.4), '#8a6254')
    for x, y in ((-10, 2), (9, 4), (-7, -7), (11, -5), (-13, -4)):
        tuft(SX + x, y, rnd, s=1.6)
        flower(SX + x + 0.8, y - 0.4, '#ffd423', 0.7)
    table(SX, 0.0, 1.7, 3.8, 2.2)
    bowl('sb_a', (SX - 1.0, -0.1, 1.7), '#e8473a', rnd=rnd)
    bowl('sb_b', (SX + 1.0, -0.1, 1.7), '#3f8fe0', rnd=rnd)
    lant = empty('lantern', (SX, 0.55, 1.7))
    cyl('ln_base', 0.3, 0.12, (0, 0, 0.06), M('#3a3a40', 0.4), lant)
    cyl('ln_glass', 0.24, 0.6, (0, 0, 0.42), M('#ffd36a', 0.3, emit=5.0, key=('lanternm',)), lant)
    cone('ln_top', 0.34, 0.08, 0.25, (0, 0, 0.84), '#3a3a40', lant, verts=20)
    torus('ln_ring', 0.14, 0.03, '#3a3a40', (0, 0, 1.08), lant, rot=(PI / 2, 0, 0))
    S['smilk'] = milk(SX + 0.0, -0.5, 1.7)
    S['sbox'] = cereal_box('sbox', loc=(SX + 2.6, 1.4, 0.0))
    ld = bpy.data.lights.new('lanternl', 'POINT'); ld.energy = 120; ld.color = (1.0, 0.7, 0.3); ld.shadow_soft_size = 0.4
    lo = bpy.data.objects.new('lanternl', ld); sc.collection.objects.link(lo); lo.location = (SX, -0.3, 3.0)
    S['lantern_l'] = ld
    chair(SX - 2.6, 0.0, -PI / 2, '#3f8fe0'); chair(SX + 2.6, 0.0, PI / 2, '#8a6ac0')
    cloud(SX - 45, 140, 14, 6); cloud(SX + 38, 170, 26, 8); cloud(SX + 10, 200, 6, 5); cloud(SX - 20, 180, 38, 5)
    S['sundisc2'] = sphere('sundisc2', 9.0, (SX + 13, 240, -4), sunm)
    area((SX + 9, -16, 12), 1700, 8, '#ffe6c8', (SX, 0, 2))
    area((SX - 12, -4, 7), 400, 5, '#ffb070', (SX, 0, 2))

    # ================= "not gold, not diamonds" stage
    bx('gfloor', (80, 80, 0.4), (GX, 10, -0.2), '#3a2c6a', bev=0, rough=0.9)
    bx('gback', (80, 0.5, 50), (GX, 12, 20), mat('#4a3a86', 0.9, tex_stripes('gstripe', '#4a3a86', '#54429a', 14), scale=0.12), bev=0)
    gold = M('#ffc62e', 0.22, metal=0.9)
    S['gold'] = empty('goldpile', (GX, 0, 0))
    for i in range(260):
        r = rnd.uniform(0, 2.6); a = rnd.uniform(0, 6.28)
        z = max(0.08, (2.6 - r) * 0.75 * rnd.uniform(0.4, 1.0))
        cyl('coin', 0.34, 0.09, (r * math.cos(a), r * math.sin(a) * 0.7, z), gold, S['gold'], rot=(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 0), verts=16)
    S['dia'] = empty('diamond', (GX, 0, -40))
    dm = M('#7ff0ff', 0.04, metal=0.6, emit=0.35, key=('dia',))
    cone('dbot', 0.05, 2.0, 2.0, (0, 0, 1.0), dm, S['dia'], verts=8)
    cone('dtop', 2.0, 1.1, 0.8, (0, 0, 2.4), dm, S['dia'], verts=8)
    for o in S['dia'].children:
        o.data.shade_flat()
    S['cross'] = empty('cross', (GX, -3.0, 2.2))
    red = M('#ff2a35', 0.4, emit=1.2, key=('crossred',))
    for a in (0.78, -0.78):
        bx('crs', (5.2, 0.35, 0.6), (0, 0, 0), red, S['cross'], 0.15, rot=(0, a, 0))
    S['sparks'] = [sphere('spark%d' % i, 0.12, (GX + rnd.uniform(-3, 3), rnd.uniform(-1.5, 0.5), rnd.uniform(0.5, 5)), M('#ffffff', 0.2, emit=4.0, key=('spark',))) for i in range(16)]
    area((GX + 6, -12, 10), 1100, 6, '#fff2e0', (GX, 0, 1.5))

    # ================= characters
    kid = Char('kid', -300, 0, 0.0, skin='#d9986c', shirt='#e8473a', pants='#2f5fb0', hair='spiky', hair_col='#3f2414', shoes='#ffffff')
    pk = empty('backpack', (0, 0, 0), kid.torso)
    bx('bp_bag', (0.86, 0.46, 0.92), (0, 0.5, 0.62), '#35a86a', pk, 0.18)
    bx('bp_pocket', (0.6, 0.18, 0.4), (0, 0.78, 0.42), '#ffd23f', pk, 0.07)
    for s in (-0.3, 0.3):
        bx('bp_strap', (0.14, 0.06, 0.95), (s, -0.29, 0.7), '#2a8a55', pk, 0.02)
        bx('bp_top', (0.14, 0.6, 0.08), (s, 0.02, 1.22), '#2a8a55', pk, 0.02)
    S['pack'] = pk
    gpa = Char('gpa', -300, 40, 0.0, skin='#d9986c', shirt='#8fc0f0', pants='#8fc0f0', hair='short', hair_col='#f2f2f6', shoes='#8a5ac8', glasses=False, kid=False, blush=True)
    for s in (-1, 1):
        torus('gpa_rim', 0.15, 0.022, '#4a3420', (s * 0.2, -0.5, 0.5), gpa.head, rot=(PI / 2, 0, 0))
    bx('gpa_bridge', (0.12, 0.03, 0.03), (0, -0.5, 0.52), '#4a3420', gpa.head, 0)
    pj = mat('#9fd0ff', 0.8, tex_stripes('pj', '#bfe2ff', '#4f7fd8', 8), scale=1.0)
    for o in gpa.root.children_recursive:
        if o.type == 'MESH' and any(t in o.name for t in ('_body', '_sleeve', '_leg')):
            o.data.materials[0] = pj
    for s in (-1, 1):
        bx('gpa_must', (0.3, 0.1, 0.13), (s * 0.15, -0.5, 0.26), '#ffffff', gpa.head, 0.05, rot=(0, s * 0.25, 0))
        bx('gpa_brow', (0.24, 0.08, 0.07), (s * 0.2, -0.49, 0.66), '#ffffff', gpa.head, 0.02)
    for i, lg in enumerate((gpa.leg_l, gpa.leg_r)):
        sphere('gpa_slip', 0.27, (0, -0.16, -1.34), M('#ff8ac0', 0.95), lg, scale=(0.95, 1.25, 0.7))
        for s in (-0.13, 0.13):
            sphere('gpa_bear', 0.055, (s * 0.8, -0.49, -1.27), M('#2a1a20', 0.4), lg)
    nb = Char('nb', -300, 80, 0.0, skin='#8a5a3c', shirt='#ffd23f', pants='#7a3f8f', hair='bun', hair_col='#1f140e', kid=False, glasses=True)
    can = empty('can', (0, -0.15, -1.15), nb.sh_r)
    cyl('can_b', 0.28, 0.5, (0, 0, 0), M('#3fb0a0', 0.3), can)
    cyl('can_s', 0.07, 0.6, (0, -0.35, 0.1), M('#3fb0a0', 0.3), can, rot=(1.1, 0, 0))
    S.update(kid=kid, gpa=gpa, nb=nb, cam=Camera(32))
    S['cam'].data.clip_end = 1500
    S['dog'] = make_dog()
    S['map'], S['mapx'] = make_map('mapA')
    S['bg'] = bg
    return S


# ------------------------------------------------------------------ sky
SKY = {'day': ('#8fd0ff', 1.0, 2.8, '#fff0d8'), 'room': ('#cfe6ff', 0.85, 2.0, '#fff0d8'),
       'memory': ('#c4c8f0', 0.8, 1.6, '#e8e0ff'), 'gold': ('#ffd09a', 0.95, 2.8, '#ffc478'),
       'sunset': ('#ff9a68', 0.85, 2.4, '#ffa050'), 'gem': ('#a890e8', 0.7, 1.4, '#ffffff'),
       'summit': ('#ff9e7a', 0.85, 1.9, '#ffb060')}


def sky_track(S):
    plan = dict(pour='room', town='day', beach='day', boat='day', jungle='day', lastx='day', volcano='gold', sunset='sunset',
                glow='summit', notgold='gem', table='summit', boxes='memory', sat='summit', run='gold', end='summit')
    cur = None
    prev = None
    for n in NAMES:
        if n in plan:
            cur = plan[n]
        col, st, e, sc_ = SKY[cur]
        for f in (s0(n), s1(n)):
            key_world(f, col, st)
            key_light(S['sun'], f, e, sc_)


# ------------------------------------------------------------------ stage
def stage(S):
    kid, gpa, nb, cam = S['kid'], S['gpa'], S['nb'], S['cam']
    mp, mx = S['map'], S['mapx']
    ob, oars = S['oboat'], S['oars']
    shk = S['shark']
    rnd = random.Random(5)

    def shot(name, pos, tgt, pos1=None, tgt1=None, lens=32, lens1=None):
        cam.shot(s0(name), s1(name), pos, tgt, pos1, tgt1, lens, lens1)

    def shake(f, pos, amp=0.5, n=10):
        for i in range(n):
            a = amp * (1 - i / n) * (1 if i % 2 else -1)
            cam.cam.location = (pos[0] + a * 0.6, pos[1], pos[2] + a); cam.cam.keyframe_insert('location', frame=f + i)
        cam.cam.location = pos; cam.cam.keyframe_insert('location', frame=f + n)

    def mapat(f, pos, s=1.0, rz=0.0, rx=0.0, ry=0.0):
        tele(mp, f, pos, (rx, ry, rz), (s, s, s))

    def xat(f, u, v):
        tele(mx, f, mpos(u, v), (0, 0, 0), (1, 1, 1))

    def xslide(f0, f1, a, b):
        xat(f0, *a)
        for i in range(0, f1 - f0 + 1, 2):
            u = i / max(1, f1 - f0); u = u * u * (3 - 2 * u)
            key(mx, f0 + i, loc=mpos(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - 60 * math.sin(PI * u)))
        key(mx, f1, loc=mpos(*b))

    def xpulse(f0, f1):
        for f in range(f0, f1, 10):
            key(mx, f, scale=(1, 1, 1)); key(mx, f + 5, scale=(1.55, 1, 1.55))
        key(mx, f1, scale=(1, 1, 1))

    # hidden-by-default objects
    for o in (S['prints'],):
        vis(o, 1, True)
    vis(S['shark']['tag'], 1, False)
    for o in S['shark']['happy']:
        vis(o, 1, False)
    for o in S['shark']['open_eyes']:
        vis(o, 1, True)
    vis(S['cross'], 1, False)
    mapat(1, (KX - 1.3, 0.1, 3.6), 0.35)
    xat(1, 230, 470)

    # ---------- 'pour': the map bursts out of the box
    a, b = s0('pour'), s1('pour')
    put(kid, a, KX + 0.4, 2.1, 0.0, 0.0, 'shock', arm_l=(0.9, 0.6), arm_r=(0.9, 0.6), torso=(-0.12, 0))
    mapat(a, (KX - 0.9, -0.4, 4.3), 0.42, 0.0, 0.0, -0.9)
    key(mp, a + 9, loc=(KX - 0.2, -0.6, 5.4), rot=(0, 0, 0.35), scale=(0.75, 0.75, 0.75))
    key(mp, a + 26, loc=(KX + 0.2, -0.8, 5.35), rot=(0, 0, 0), scale=(0.95, 0.95, 0.95))
    key(mp, b, loc=(KX + 0.3, -0.9, 5.3), rot=(0, 0.04, 0), scale=(1.0, 1.0, 1.0))
    tele(S['box'], a, (KX - 1.5, 0.3, 1.7), (0, 0.45, 0))
    key(S['box'], a + 8, rot=(0, -0.15, 0)); key(S['box'], a + 14, rot=(0, 0.2, 0)); key(S['box'], a + 20, rot=(0, 0, 0))
    for i, o in enumerate(S['flyloops']):
        ang = i / 16 * 2 * PI
        vx, vz = math.cos(ang) * rnd.uniform(1.2, 2.8), rnd.uniform(1.0, 2.6)
        for k in range(0, b - a + 1, 3):
            t = k / FPS
            key(o, a + k, loc=(KX - 1.0 + vx * (0.35 + t), -0.6 - 0.3 * (i % 3), 4.2 + vz * (0.3 + t) - 2.4 * t * t), rot=(t * 5 + i, t * 3, i))
        tele(o, b + 1, (-300, 0, 0))
    key_light(S['mapglow'], a, 260); key_light(S['mapglow'], b, 90)
    key_light(S['mapglow'], b + 1, 0)
    kid.expr(a + 24, 'happy')
    shot('pour', (KX + 0.2, -12.0, 4.8), (KX, 0.4, 3.75), (KX + 0.1, -10.4, 4.6), (KX + 0.1, 0.4, 3.75), lens=33)

    # ---------- 'xmove': the X slides across the map
    a, b = s0('xmove'), s1('xmove')
    mapat(a, (KX, -2.0, 3.9), 1.0)
    put(kid, a, KX + 0.6, 2.1, 0.0, 0.0, 'shock', arm_l=(1.2, 0.2), arm_r=(1.2, 0.2))
    xslide(F(W(1, 'started')), b - 3, (230, 470), (610, 340))
    xpulse(a, F(W(1, 'started')) - 2)
    shot('xmove', (KX, -10.0, 3.5), (KX, -2.0, 3.0), (KX + 0.1, -8.8, 3.5), (KX + 0.1, -2.0, 3.0), lens=40)

    # ---------- 'letters'
    a, b = s0('letters'), s1('letters')
    xpulse(a, b)
    shot('letters', (KX - 0.1, -9.4, 3.3), (KX - 0.1, -2.0, 2.8), (KX + 0.05, -8.6, 2.9), (KX + 0.05, -2.0, 2.5), lens=44)

    # ---------- 'face'
    a, b = s0('face'), s1('face')
    mapat(a, (KX - 300, 0, -40))
    put(kid, a, KX + 0.2, 1.9, 0.0, 0.0, 'scared', arm_l=(2.0, 0.5), arm_r=(2.0, 0.5), head=(0, 0, 0.1))
    kid.expr(a + 9, 'shock')
    shot('face', (KX + 0.2, -4.6, 3.7), (KX + 0.2, 1.9, 2.85), (KX + 0.2, -3.6, 3.55), (KX + 0.2, 1.9, 2.95), lens=44)

    # ---------- 'pack': grab the backpack
    a, b = s0('pack'), s1('pack')
    grab = F(W(3, 'backpack'))
    vis(S['pack'], 1, False)
    put(kid, a, KX + 3.8, -0.4, 0.0, -0.45, 'smile', arm_l=(1.4, 0.1), arm_r=(1.4, 0.1), torso=(0.35, 0))
    sp = empty('spare_pack', (KX + 3.3, -1.5, 1.5))
    bx('sp_bag', (0.86, 0.46, 0.92), (0, 0, 0), '#35a86a', sp, 0.18)
    bx('sp_pocket', (0.6, 0.18, 0.4), (0, -0.28, -0.2), '#ffd23f', sp, 0.07)
    vis(sp, 1, False); vis(sp, a, True); vis(sp, grab, False)
    bx('stool', (1.4, 1.1, 1.0), (KX + 3.3, -1.5, 0.5), '#8a5a2c')
    vis(S['pack'], grab, True)
    kid.pose(grab - 4, arm_l=(1.4, 0.1), arm_r=(1.4, 0.1), torso=(0.35, 0))
    kid.pose(grab + 4, arm_l=(0.2, 0.25), arm_r=(0.2, 0.25), torso=(0, -0.5))
    kid.expr(grab, 'happy')
    shot('pack', (KX + 1.2, -8.5, 3.6), (KX + 3.6, -0.6, 2.2), (KX + 2.0, -7.4, 3.3), (KX + 3.6, -0.6, 2.3), lens=36)

    # ---------- 'ran': burst out the front door
    a, b = s0('ran'), s1('ran')
    vis(S['pack'], a, True)
    hx_ = TX - 12.0 - 9 * 0.2
    go(kid, a, b, (hx_, -4.8, 0), (TX - 9.0, -16.0, 0), run=True, step=8)
    kid.expr(a, 'happy')
    dog_run(S['dog'], a, b, (hx_ - 3.0, -5.5), (TX - 12.0, -15.0))
    shot('ran', (TX - 6.0, -24.0, 3.4), (hx_, -5.0, 2.6), (TX - 6.5, -25.0, 3.4), (TX - 10.0, -11.0, 2.2), lens=36)

    # ---------- 'town': high wide, crossing the town
    a, b = s0('town'), s1('town')
    go(kid, a, b, (TX + 1.0, -2.0, 0), (TX - 0.5, 20.0, 0), run=True, step=8)
    dog_run(S['dog'], a, b, (TX - 1.6, -5.0), (TX - 2.0, 17.0))
    put(nb, a, TX - 6.6, 15.0, 0.1, 1.1, 'happy', arm_r=(1.0, 0.1), arm_l=(2.6, 0.3))
    shot('town', (TX + 9, -22, 17), (TX, 14, 1.5), (TX + 5, -15, 13), (TX - 0.5, 20, 1.5), lens=30)

    # ---------- 'chase': low, running toward camera
    a, b = s0('chase'), s1('chase')
    go(kid, a, b, (TX + 0.6, 17.0, 0), (TX + 0.6, 3.0, 0), run=True, step=8)
    kid.expr(a, 'happy')
    dog_run(S['dog'], a, b, (TX - 1.6, 21.0), (TX - 1.6, 7.0))
    put(nb, a, TX + 6.0, 3.0, 0.1, -0.8, 'shock', arm_r=(1.3, 0.1))
    nb.wave(a, b, 'l')
    shot('chase', (TX + 1.6, -9.0, 2.2), (TX + 0.3, 12, 2.6), (TX + 1.4, -12.0, 2.6), (TX + 0.5, 6, 2.4), lens=36)

    # ---------- 'beach'
    a, b = s0('beach'), s1('beach')
    vis(S['prints'], a, True)
    go(kid, a, b - 8, (BX + 1.0, -16.0, 0), (BX + 0.5, -5.0, 0), run=True, step=8)
    snap(kid, b - 7, arm_l=(0, 0.1), arm_r=(1.3, 0.05))
    shot('beach', (BX - 2.0, -30, 9.0), (BX, 6, 3.0), (BX - 0.5, -24, 6.5), (BX + 1.0, 30, 4.0), lens=30)

    # ---------- 'point': map in hand, jungle island across the water
    a, b = s0('point'), s1('point')
    put(kid, a, BX - 1.2, 1.0, 0.0, PI - 0.5, 'smile', arm_r=(1.55, 0.1), arm_l=(1.1, 0.1), head=(0, -0.2, 0))
    mapat(a, (BX - 2.2, 0.2, 2.9), 0.55, 0.25)
    xat(a, 640, 330); xpulse(a, b)
    shot('point', (BX - 3.6, -7.2, 4.2), (BX - 0.6, 6, 3.2), (BX - 2.8, -6.2, 4.6), (BX + 2.0, 20, 4.2), lens=34)

    # ---------- 'boat'
    a, b = s0('boat'), s1('boat')
    mapat(a, (-300, 0, -40))
    go(kid, a, b - 6, (BX - 5.6, 3.2, 0), (BX - 3.0, 3.8, 0), run=False, step=10)
    snap(kid, b - 5, torso=(0.5, 0), head=(0.35, 0, 0), arm_l=(0.5, 0.1), arm_r=(0.5, 0.1))
    shot('boat', (BX + 0.4, -10.5, 7.2), (BX - 2.0, 4.6, 1.4), (BX - 0.6, -7.0, 6.2), (BX - 1.7, 4.6, 1.2), lens=36)

    # ---------- 'loop': the single cereal loop
    a, b = s0('loop'), s1('loop')
    put(kid, a, BX - 3.3, 4.5, 0.0, 0.7, 'shock', torso=(0.45, 0), head=(0.35, 0.3, 0))
    bl = S['bigloop']
    for f in range(a, b, 12):
        key(bl, f, scale=(1, 1, 1)); key(bl, f + 6, scale=(1.18, 1.18, 1.18))
    shot('loop', (BX - 0.6, 0.6, 4.4), (BX - 1.1, 4.6, 0.8), (BX - 0.85, 2.0, 3.4), (BX - 1.0, 4.6, 0.6), lens=44)

    # ---------- 'first': footprints
    a, b = s0('first'), s1('first')
    put(kid, a, BX - 2.0, 2.6, 0.0, -0.9, 'scared', head=(0.3, -0.3, 0), torso=(0.15, 0))
    shot('first', (BX - 5.8, -8.5, 8.5), (BX - 5.0, 1.0, 0.3), (BX - 3.0, -5.0, 6.5), (BX - 2.6, 3.0, 0.8), lens=34)

    # ---------- 'eat': close-up, suspicious
    a, b = s0('eat'), s1('eat')
    put(kid, a, BX - 2.0, 0.6, 0.0, 0.0, 'smirk', arm_r=(1.5, -0.3), head=(0.05, 0, 0.12))
    eat_loop = torus('handloop', 0.3, 0.13, '#ffb12e', (BX - 1.35, -0.5, 2.7), rot=(PI / 2 - 0.2, 0, 0))
    vis(eat_loop, 1, False); vis(eat_loop, a, True); vis(eat_loop, b + 1, False)
    kid.expr(F(W(8, 'same')), 'angry')
    shot('eat', (BX - 2.0, -6.4, 3.3), (BX - 1.8, 0.6, 2.7), (BX - 2.0, -5.0, 3.2), (BX - 1.85, 0.6, 2.8), lens=44)

    # ---------- rowing: kid faces the camera, boat moves away
    def ride(f0, f1, y0, y1, x=BX, rowing=True, face=0.0):
        for i in range(0, f1 - f0 + 1, 2):
            u = i / max(1, f1 - f0); f = f0 + i
            y = y0 + (y1 - y0) * u; bob = 0.12 * math.sin(f * 0.22)
            key(ob, f, loc=(x, y, -0.35 + bob), rot=(0.04 * math.sin(f * 0.17), 0.03 * math.sin(f * 0.13), 0))
            st = [x, y + 0.55, -0.35 + bob, 0.0, face]
            kid._key_state(f, st); kid.state = st
            if rowing:
                ph = math.sin(f * 0.38)
                kid.pose(f, arm_l=(1.15 + 0.45 * ph, 0.45), arm_r=(1.15 + 0.45 * ph, 0.45), leg_l=1.45, leg_r=1.45, torso=(0.05 - 0.2 * ph, 0))
                for k, o in enumerate(oars):
                    s = -1 if k == 0 else 1
                    key(o, f, rot=(0, s * 0.18 * math.cos(f * 0.38), s * 0.45 * ph))

    a, b = s0('row'), s1('row')
    tele(ob, a, (BX, 26, -0.35), (0, 0, 0))
    put(kid, a, BX, 26.55, -0.35, 0.0, 'happy', leg_l=1.45, leg_r=1.45)
    ride(a, b, 26, 33)
    shot('row', (BX - 9, 12, 5.0), (BX, 32, 2.6), (BX - 6, 17, 4.0), (BX, 36, 2.8), lens=34)

    # ---------- 'follow': a fin appears behind him
    a, b = s0('follow'), s1('follow')
    ride(a, b, 33, 38)
    fin = S['fin']
    tele(fin, a, (BX - 4.0, 28.0, 0.35))
    for o in S['wake']:
        tele(o, a, (BX - 4.0, 28.0, -0.15))
    for i in range(0, b - a + 1, 2):
        u = i / (b - a)
        fx = BX - 4.0 + 4.4 * u; fy = 28.0 + 6.5 * u
        key(fin, a + i, loc=(fx, fy, 0.35), rot=(0, 0.45, 0.45))
    for k, o in enumerate(S['wake']):
        for i in range(0, b - a + 1, 2):
            u = max(0.0, i / (b - a) - k * 0.055)
            key(o, a + i, loc=(BX - 4.0 + 4.4 * u - k * 0.12, 28.0 + 6.5 * u - (k % 3) * 0.4, -0.15))
        tele(o, b + 1, (-300, 0, 0))
    tele(fin, b + 1, (-300, 0, 0))
    kid.expr(a, 'neutral'); kid.expr(a + int((b - a) * 0.45), 'shock')
    shot('follow', (BX + 1.0, 18.0, 6.0), (BX - 1.0, 36, 1.2), (BX + 0.5, 22.0, 4.8), (BX, 38, 1.6), lens=34)

    # ---------- 'shark': breaches beside the boat
    def jaw(f, v):
        key(shk['jaw'], f, rot=(0, -v, 0))

    a, b = s0('shark'), s1('shark')
    ride(a, b, 40, 40, x=BX - 2.4, rowing=False)
    kid.pose(a, arm_l=(2.2, 0.6), arm_r=(2.2, 0.6), leg_l=1.45, leg_r=1.45, torso=(-0.2, 0))
    kid.expr(a, 'scared'); kid.expr(a + 10, 'shock')
    tele(shk['e'], a, (BX + 4.6, 40.0, -5.0), (0, 0.55, 0), (1, 1, 1))
    key(shk['e'], a + 12, loc=(BX + 3.9, 40.0, 1.3), rot=(0, 0.15, 0))
    key(shk['e'], b, loc=(BX + 3.4, 40.0, 1.0), rot=(0, 0.08, 0))
    jaw(a, 0.05); jaw(a + 14, 0.75); jaw(b, 0.65)
    for o in S['wake']:
        tele(o, a, (BX + 3.0 + rnd.uniform(-2.5, 2.5), 39 + rnd.uniform(-1.5, 1.0), -0.2))
    for i, o in enumerate(S['wake']):
        vx = math.cos(i * 0.63) * 3.0
        for k in range(0, 19, 3):
            u = k / 18
            key(o, a + 4 + k, loc=(BX + 2.6 + vx * u, 39 - 1.2 * u + (i % 3) * 0.4, -0.2 + 14 * u * (1 - u)))
    shot('shark', (BX - 0.6, 24.0, 4.6), (BX + 0.1, 40, 1.6), (BX - 0.4, 26.5, 4.1), (BX + 0.4, 40, 1.8), lens=36)

    # ---------- 'big': pull back, it is enormous
    a, b = s0('big'), s1('big')
    ride(a, b, 40, 40, x=BX - 3.2, rowing=False)
    kid.expr(a, 'scared')
    tele(shk['e'], a, (BX + 6.4, 41.5, 3.4), (0, 0.22, 0), (2.1, 2.1, 2.1))
    key(shk['e'], b, loc=(BX + 5.6, 41.5, 3.9), rot=(0, 0.1, 0))
    jaw(a, 0.7); jaw(b, 0.85)
    for o in S['wake']:
        tele(o, a, (-300, 0, 0))
    kid.shiver(a + 2, b, 0.09)
    shot('big', (BX - 0.5, 16.0, 6.0), (BX + 0.6, 40, 3.8), (BX - 0.2, 8.0, 7.5), (BX + 0.8, 40, 4.2), lens=34)

    # ---------- 'throw': the sandwich
    a, b = s0('throw'), s1('throw')
    ride(a, b, 40, 40, x=BX - 2.4, rowing=False)
    tele(shk['e'], a, (BX + 3.8, 40.0, 0.9), (0, 0.1, 0), (1, 1, 1))
    jaw(a, 0.8); jaw(b - 8, 0.8); jaw(b - 1, 0.0)
    thr = F(W(11, 'threw'))
    kid.expr(a, 'angry')
    kid.pose(a, arm_r=(2.9, 0.1), arm_l=(1.0, 0.3), torso=(-0.25, -0.3), leg_l=1.45, leg_r=1.45)
    kid.pose(thr + 5, arm_r=(1.2, 0.1), torso=(0.3, 0.3))
    sw = S['sandwich']
    tele(sw, a, (BX - 1.7, 39.8, 3.3), (0, 0, 0))
    p0, p1 = (BX - 1.7, 39.8, 3.3), (BX + 1.4, 39.6, 1.0)
    n = max(1, b - 6 - thr)
    for i in range(n + 1):
        u = i / n
        key(sw, thr + i, loc=(p0[0] + (p1[0] - p0[0]) * u, p0[1], p0[2] + (p1[2] - p0[2]) * u + 6.0 * u * (1 - u)), rot=(u * 7, u * 5, 0))
    vis(sw, 1, False); vis(sw, a, True); vis(sw, b - 4, False)
    shot('throw', (BX - 0.4, 26.0, 4.4), (BX + 0.2, 40, 2.0), (BX, 28.0, 4.0), (BX + 0.4, 40, 1.8), lens=36)

    # ---------- 'loved': happy shark, hearts
    a, b = s0('loved'), s1('loved')
    ride(a, b, 40, 40, x=BX - 2.4, rowing=False)
    kid.pose(a, arm_l=(0.4, 0.2), arm_r=(0.4, 0.2), leg_l=1.45, leg_r=1.45, torso=(0, 0))
    kid.expr(a, 'happy')
    for o in shk['open_eyes']:
        vis(o, a, False)
    for o in shk['happy']:
        vis(o, a, True)
    for f in range(a, b, 8):
        jaw(f, 0.35); jaw(f + 4, 0.0)
        key(shk['e'], f, loc=(BX + 3.6, 40, 1.0), rot=(0, 0.06, 0)); key(shk['e'], f + 4, loc=(BX + 3.6, 40, 1.35), rot=(0, -0.04, 0))
    for i, o in enumerate(S['hearts']):
        tele(o, a, (BX + 0.8 + i * 1.0, 38.0, 1.8 + (i % 2)))
        key(o, b, loc=(BX + 0.4 + i * 1.2, 38.0, 5.0 + (i % 3) * 0.8))
        tele(o, b + 1, (-300, 0, 0))
    shot('loved', (BX - 0.2, 24.0, 4.0), (BX + 0.4, 40, 2.4), (BX + 0.3, 26.0, 3.8), (BX + 0.8, 40, 2.5), lens=36)

    # ---------- 'dave': name tag, kid pats him
    a, b = s0('dave'), s1('dave')
    ride(a, b, 40, 45, x=BX - 2.4)
    tele(shk['e'], a, (BX + 1.9, 38.6, 0.8), (0, 0, 0))
    key(shk['e'], b, loc=(BX + 1.9, 43.6, 1.0), rot=(0, 0, 0))
    jaw(a, 0.25); jaw(b, 0.25)
    tagf = F(W(12, 'name'))
    vis(shk['tag'], tagf, True)
    tele(shk['tag'], tagf, scale=(0.2, 0.2, 0.2))
    key(shk['tag'], tagf + 5, scale=(0.95, 0.95, 0.95)); key(shk['tag'], tagf + 8, scale=(0.82, 0.82, 0.82))
    kid.expr(a, 'happy')
    shot('dave', (BX - 0.2, 23.0, 4.4), (BX + 0.3, 40, 1.9), (BX + 0.4, 28.0, 3.6), (BX + 0.7, 42, 1.7), lens=36)
    for o in shk['open_eyes']:
        vis(o, b + 1, True)

    # ---------- 'jungle': arrive, the trail of loops
    a, b = s0('jungle'), s1('jungle')
    tele(shk['e'], a, (-300, 0, -30))
    go(kid, a, b, (JX + 0.3, 37.0, 0), (JX + 0.3, 29.0, 0), step=10)
    kid.expr(a, 'smile'); kid.expr(F(W(13, 'found')), 'shock')
    shot('jungle', (JX - 3.5, 15.5, 7.0), (JX, 34, 3.0), (JX - 1.5, 18.0, 5.0), (JX, 30, 2.4), lens=32)

    # ---------- 'loops': follow them
    a, b = s0('loops'), s1('loops')
    go(kid, a, b, (JX + 0.2, 27.0, 0), (JX + 0.2, 19.5, 0), step=10)
    kid.expr(a, 'happy')
    shot('loops', (JX + 1.1, 15.8, 1.6), (JX, 25, 1.4), (JX + 0.9, 15.2, 2.3), (JX, 21, 1.6), lens=30)

    # ---------- 'bridge': wide reveal of the canyon
    bz = S['bz']

    def on_bridge(f0, f1, y0, y1, run=False):
        go(kid, f0, f1, (JX, y0, bz(y0)), (JX, y1, bz(y1)), step=10, fd=0.0, run=run)
        for i in range(f1 - f0 + 1):
            y = y0 + (y1 - y0) * i / max(1, f1 - f0)
            st = [JX, y, bz(y), 0.0, 0.0]
            kid._key_state(f0 + i, st); kid.state = st

    for pe, y in S['planks']:
        tele(pe, 1, (JX, y, bz(y)), (0, 0, 0))
    a, b = s0('bridge'), s1('bridge')
    on_bridge(a, b, 14.0, 9.0)
    kid.expr(a, 'scared')
    shot('bridge', (JX - 4.5, -38, 18.0), (JX, 2, -4.0), (JX - 3.0, -29, 11.5), (JX, 4, -2.0), lens=30)

    a, b = s0('halfway'), s1('halfway')
    on_bridge(a, b, 8.0, 1.0)
    kid.expr(a, 'scared')
    for i, f in enumerate(range(a, b, 9)):
        key(S['vine'], f, rot=(0.0, 0, 0))
    shot('halfway', (JX + 4.0, -13.0, 5.5), (JX, 6, 0.4), (JX + 2.6, -9.0, 3.8), (JX, 1, 0.6), lens=34)

    # ---------- 'snap'
    a, b = s0('snap'), s1('snap')
    on_bridge(a, b, 1.0, 1.0)
    sn = F(W(15, 'SNAP'))
    kid.pose(a, leg_l=0, leg_r=0, arm_l=(0.3, 0.5), arm_r=(0.3, 0.5), torso=(0, 0))
    kid.expr(a, 'neutral'); kid.expr(sn, 'shock')
    kid.pose(sn + 4, arm_l=(2.5, 0.8), arm_r=(2.5, 0.8), torso=(0.2, 0))
    for pe, y in S['planks']:
        if y > 3.0:
            d0 = sn + int((14 - y) * 0.45)
            key(pe, d0, loc=(JX, y, bz(y)), rot=(0, 0, 0))
            for k in (6, 12, 20, 30, 42):
                t = k / FPS
                key(pe, d0 + k, loc=(JX + rnd.uniform(-1.2, 1.2) * t, y + rnd.uniform(-0.5, 0.5), bz(y) - 9.0 * t * t), rot=(rnd.uniform(-3, 3) * t, rnd.uniform(-2, 2) * t, rnd.uniform(-1, 1) * t))
    pos = (JX + 5.0, -10.0, 5.0)
    shot('snap', pos, (JX, 4, -1.0), pos, (JX, 3, -1.8), lens=32)
    shake(sn, pos, 0.8, 16)

    # ---------- 'jump': leap to the vine and swing
    vine = S['vine']

    def swing(f0, f1, th0, th1, lead=0.0):
        for i in range(f1 - f0 + 1):
            u = i / max(1, f1 - f0); u2 = u * u * (3 - 2 * u)
            th = th0 + (th1 - th0) * u2
            hand = (JX, -7.0 + 11.0 * math.sin(th), 11.5 - 11.0 * math.cos(th))
            st = [JX, hand[1], hand[2] - 3.05, 0.0, 0.0]
            key(vine, f0 + i, rot=(th, 0, 0))
            kid._key_state(f0 + i, st); kid.state = st

    a, b = s0('jump'), s1('jump')
    mid = a + 11
    tele(vine, a, rot=(0.62, 0, 0))
    hand0 = (JX, -7.0 + 11.0 * math.sin(0.62), 11.5 - 11.0 * math.cos(0.62))
    hop(kid, a, mid, (JX, 1.0, bz(1.0)), (JX, hand0[1], hand0[2] - 3.05), 1.6)
    snap(kid, a + 1, arm_l=(2.9, 0.15), arm_r=(2.9, 0.15), leg_l=0.6, leg_r=-0.3)
    swing(mid + 1, b, 0.62, 0.05)
    kid.expr(a, 'angry')
    shot('jump', (JX + 12, -20.0, 5.0), (JX, -2, 2.0), (JX + 9, -23.0, 4.0), (JX, -6, 1.5), lens=32)

    a, b = s0('scream'), s1('scream')
    swing(a, b, 0.05, -0.68)
    kid.pose(a, arm_l=(2.9, 0.15), arm_r=(2.9, 0.15), leg_l=0.9, leg_r=0.3, head=(-0.2, 0, 0.15))
    kid.pose(b, leg_l=-0.3, leg_r=0.7, head=(0.1, 0, -0.15))
    kid.expr(a, 'shock')
    for i, f in enumerate(range(a, b, 6)):
        kid.expr(f, 'shock' if i % 2 else 'scared')
    shot('scream', (JX - 0.7, -17.5, 2.6), (JX, -7, 2.7), (JX - 0.5, -23.5, 3.4), (JX, -13, 2.7), lens=42)

    # ---------- 'lastx': the X jumps to the volcano
    a, b = s0('lastx'), s1('lastx')
    put(kid, a, JX + 0.3, -18.5, 0.0, 0.0, 'shock', arm_l=(1.3, 0.3), arm_r=(1.3, 0.3))
    mapat(a, (JX + 0.1, -20.0, 1.9), 0.75)
    xat(a, 640, 330)
    xslide(F(W(18, 'moved')), b - 4, (640, 330), (772, 170))
    xpulse(a, F(W(18, 'moved')) - 2)
    shot('lastx', (JX, -28.0, 3.0), (JX + 0.1, -20.0, 2.2), (JX + 0.3, -25.8, 2.4), (JX + 0.3, -20.0, 2.0), lens=40)

    # ---------- smoke over the volcano
    VY, R0, R1, VH = S['vol']
    for i, o in enumerate(S['smoke']):
        for f in range(F(C['volcano']), F(C['glow']), 6):
            ph = ((f / FPS) * 0.11 + i / 9) % 1.0
            sc_ = 2.0 + ph * 7.0
            key(o, f, loc=(VX + ph * 14 + math.sin(i * 2.0) * 3, VY + math.cos(i) * 2, VH + 3 + ph * 28), scale=(sc_, sc_, sc_ * 0.8))

    # ---------- 'volcano': tilt up
    a, b = s0('volcano'), s1('volcano')
    mapat(a, (-300, 0, -40))
    go(kid, a, b, (VX + 0.5, -20.0, 0), (VX + 0.5, -15.0, 0), step=10, fd=PI)
    shot('volcano', (VX + 3.0, -62, 8.0), (VX, 30, 8.0), (VX + 1.0, -86, 14.0), (VX, 50, 36.0), lens=30, lens1=30)

    # ---------- 'sunset': the sun sinks, kid sprints
    a, b = s0('sunset'), s1('sunset')
    sd = S['sundisc']
    tele(sd, a, (VX - 66, 200, 84))
    key(sd, b, loc=(VX - 62, 200, 50))
    go(kid, a, b, (VX - 12.0, -30.0, 0), (VX + 1.0, -24.0, 0), run=True, step=8)
    kid.expr(a, 'scared')
    shot('sunset', (VX - 2.0, -52, 4.0), (VX - 7.0, 30, 15.0), (VX - 2.0, -48, 3.6), (VX - 6.0, 30, 13.0), lens=30)

    # ---------- climbing
    for o in S['ledges']:
        vis(o, 1, False); vis(o, F(C['climb']), True)
    path = S['path']

    def pat(u):
        k = max(0.0, min(0.999, u)) * (len(path) - 1)
        i = int(k); t = k - i
        return tuple(path[i][j] * (1 - t) + path[i + 1][j] * t for j in range(3))

    def climb(f0, f1, u0, u1, noodle=False):
        fd = 0.9
        for i in range(f1 - f0 + 1):
            f = f0 + i
            p = pat(u0 + (u1 - u0) * i / max(1, f1 - f0))
            st = [p[0], p[1], p[2], 0.0, fd]
            kid._key_state(f, st); kid.state = st
        for f in range(f0, f1 + 1, 4):
            ph = (f - f0) / 4 * PI / 2
            s = math.sin(ph)
            if noodle:
                kid.pose(f, arm_l=(0.5 + 0.2 * s, 0.35), arm_r=(0.5 - 0.2 * s, 0.35), leg_l=0.6 * s, leg_r=-0.6 * s,
                         torso=(0.55, 0.25 * math.sin(ph * 0.7)), head=(0.25, 0, 0.3 * math.sin(ph * 0.5)))
            else:
                kid.pose(f, arm_l=(1.6 + 0.9 * s, 0.2), arm_r=(1.6 - 0.9 * s, 0.2), leg_l=0.7 * s, leg_r=-0.7 * s, torso=(0.35, 0), head=(-0.15, 0, 0))

    a, b = s0('climb'), s1('climb')
    put(kid, a, *pat(0.08), fd=0.9)
    climb(a, b, 0.08, 0.30)
    kid.expr(a, 'angry')
    p = pat(0.2)
    shot('climb', (p[0] + 9, p[1] - 19, p[2] + 2.0), (p[0], p[1], p[2] + 2.0), (p[0] + 8, p[1] - 17, p[2] + 3.5), (p[0] + 0.8, p[1], p[2] + 2.8), lens=34)

    a, b = s0('noodle'), s1('noodle')
    climb(a, b, 0.38, 0.52, noodle=True)
    kid.expr(a, 'sad')
    p = pat(0.45)
    shot('noodle', (p[0] + 5, p[1] - 11, p[2] + 1.6), (p[0], p[1], p[2] + 1.8), (p[0] + 4, p[1] - 9, p[2] + 2.2), (p[0] + 0.3, p[1], p[2] + 2.0), lens=34)

    a, b = s0('gaveup'), s1('gaveup')
    p = pat(0.62)
    up = F(W(22, 'and'))
    put(kid, a, p[0], p[1] - 0.2, p[2] - 0.95, 0.15, 'sad', leg_l=1.45, leg_r=1.45, head=(0.35, 0, 0.1), torso=(0.3, 0), arm_l=(0.5, 0.1), arm_r=(0.5, 0.1))
    kid.expr(up, 'closed')
    kid.pose(b - 2, head=(0.45, 0, -0.1), torso=(0.4, 0), arm_l=(0.6, 0.1), arm_r=(0.6, 0.1), leg_l=1.45, leg_r=1.45)
    shot('gaveup', (p[0] - 1.0, p[1] - 13, p[2] + 1.6), (p[0], p[1], p[2] + 1.4), (p[0] - 0.4, p[1] - 9.5, p[2] + 1.8), (p[0], p[1], p[2] + 1.5), lens=36)

    # ---------- 'glow': over the shoulder at the summit
    a, b = s0('glow'), s1('glow')
    put(gpa, a, SX, 60.0, -30.0, 0.0, 'smile')
    go(kid, a, b, (SX - 3.3, -10.5, 0), (SX - 2.4, -7.0, 0), step=12, fd=PI - 0.35)
    kid.expr(a, 'shock')
    key_light(S['lantern_l'], a, 600)
    shot('glow', (SX - 3.6, -19.0, 5.2), (SX - 0.9, 0.0, 2.2), (SX - 2.0, -13.5, 4.4), (SX - 0.3, 0.0, 2.2), lens=42)

    # ---------- gag: not gold, not diamonds
    a, b = s0('notgold'), s1('notgold')
    cr = F(W(24, 'gold'))
    vis(S['cross'], cr, True)
    tele(S['cross'], cr, (GX + 1.3, -3.0, 3.3), (0, 0, 0), (1.2, 1.2, 1.2))
    key(S['cross'], cr + 5, scale=(0.48, 0.48, 0.48))
    tele(S['dia'], a, (GX, 0, -40))
    for i, o in enumerate(S['sparks']):
        for f in range(a, F(C['table']), 8):
            key(o, f + (i % 4), scale=(1, 1, 1)); key(o, f + 4 + (i % 4), scale=(0.1, 0.1, 0.1))
    shot('notgold', (GX, -15, 6.0), (GX, 0, 1.4), (GX, -12.5, 5.2), (GX, 0, 1.4), lens=38)
    a, b = s0('notdia'), s1('notdia')
    tele(S['gold'], a, (GX, 0, -40))
    tele(S['dia'], a, (GX, 0, 0.6), (0, 0, 0))
    key(S['dia'], b, rot=(0, 0, 1.6))
    vis(S['cross'], a, False)
    cr = F(W(24, 'diamonds'))
    vis(S['cross'], cr, True)
    tele(S['cross'], cr, (GX + 1.3, -3.0, 3.3), (0, 0, 0), (1.2, 1.2, 1.2))
    key(S['cross'], cr + 5, scale=(0.48, 0.48, 0.48))
    shot('notdia', (GX, -16, 4.5), (GX, 0, 2.0), (GX, -14, 4.2), (GX, 0, 2.0), lens=38)

    # ---------- 'table': two bowls of cereal
    a, b = s0('table'), s1('table')
    put(kid, a, SX - 8.0, -6.0, 0.0, -0.3 + PI, 'neutral')
    put(gpa, a, SX, 60.0, -30.0, 0.0, 'smile')
    key_light(S['lantern_l'], a, 150)
    vis(S['smilk'], a, False)
    shot('table', (SX + 0.3, -10.5, 7.0), (SX, 0.0, 1.9), (SX, -6.6, 4.8), (SX, 0.0, 2.0), lens=40)

    # ---------- 'gpa': the reveal
    a, b = s0('gpa'), s1('gpa')
    put(gpa, a, SX + 2.6, 0.0, -0.45, -0.45, 'happy', leg_l=1.5, leg_r=1.5, arm_l=(0.8, 0.1), head=(0, 0, 0.1))
    gpa.wave(a + 2, b, 'r')
    shot('gpa', (SX + 2.0, -9.0, 2.6), (SX + 2.4, 0.0, 2.1), (SX + 3.6, -6.4, 3.4), (SX + 2.6, 0.0, 2.95), lens=42)

    # ---------- 'pj': stands up, full pajamas
    a, b = s0('pj'), s1('pj')
    put(gpa, a, SX + 3.0, -2.8, 0.0, -0.15, 'happy', arm_l=(0.2, 0.9), arm_r=(0.2, 0.9))
    gpa.pose(a + 8, arm_l=(0.3, 1.3), arm_r=(0.3, 1.3), head=(0, 0, -0.18))
    shot('pj', (SX + 2.4, -14.0, 3.4), (SX + 3.0, -2.8, 2.3), (SX + 2.6, -12.0, 3.0), (SX + 3.0, -2.8, 2.2), lens=42)

    # ---------- 'long': "you took long enough"
    a, b = s0('long'), s1('long')
    vis(S['smilk'], a, True)
    put(gpa, a, SX + 2.6, 0.0, -0.45, -PI / 2 + 0.75, 'smirk', leg_l=1.5, leg_r=1.5, arm_l=(1.5, 0.1), arm_r=(0.7, 0.1))
    gpa.talk(a, b, 'smirk')
    put(kid, a, SX - 2.6, -1.6, 0.0, 0.7, 'closed', torso=(0.55, 0), head=(-0.2, 0, 0), arm_l=(0.6, 0.15), arm_r=(0.6, 0.15))
    for i, f in enumerate(range(a, b, 9)):
        kid.pose(f, torso=(0.62 if i % 2 else 0.45, 0))
    shot('long', (SX - 0.4, -13.5, 5.0), (SX, -0.4, 2.0), (SX - 0.2, -11.8, 4.4), (SX + 0.2, -0.4, 2.1), lens=36)

    a, b = s0('milk'), s1('milk')
    gpa.pose(a, arm_r=(1.45, -0.25), arm_l=(0.7, 0.1), head=(0.1, 0, 0), leg_l=1.5, leg_r=1.5)
    gpa.talk(a, b - 6, 'smile')
    mk = S['smilk']
    for f in range(a, b, 10):
        key(mk, f, scale=(1, 1, 1)); key(mk, f + 5, scale=(1.08, 1.08, 1.08))
    shot('milk', (SX - 2.4, -7.0, 3.8), (SX + 0.9, -0.2, 2.5), (SX - 1.8, -6.2, 3.6), (SX + 1.2, -0.2, 2.7), lens=40)

    # ---------- flashback: hiding maps in boxes
    a, b = s0('boxes'), s1('boxes')
    put(gpa, a, HX - 0.6, 2.0, 0.0, 0.15, 'smirk', arm_l=(1.2, 0.1), arm_r=(1.7, -0.2), torso=(0.15, 0))
    vis(S['gmilk'], a, False)
    for o in S['gbowls']:
        vis(o, a, False)
    mapat(a, (HX + 1.5, -0.1, 5.3), 0.55)
    key(mp, b - 4, loc=(HX + 1.7, 0.25, 3.2), scale=(0.3, 0.3, 0.3))
    xat(a, 230, 470)
    gpa.expr(a + 14, 'happy')
    shot('boxes', (HX + 0.6, -9.5, 4.8), (HX + 0.3, 0.6, 3.1), (HX + 0.6, -8.2, 4.6), (HX + 0.4, 0.6, 3.1), lens=36)

    a, b = s0('stack'), s1('stack')
    mapat(a, (-300, 0, -40))
    put(gpa, a, HX + 2.2, 1.6, 0.0, -0.35, 'happy', arm_r=(2.7, 0.3), arm_l=(1.0, 0.2))
    for i, o in enumerate(S['stackbox']):
        f = a + 3 + i * 3
        base = tuple(o.location)
        key(o, a, loc=(base[0], base[1], base[2]), scale=(1, 1, 1))
        key(o, f, scale=(1, 1, 1)); key(o, f + 3, scale=(1.2, 1.2, 1.2)); key(o, f + 6, scale=(1, 1, 1))
    shot('stack', (HX + 1.0, -13.5, 6.0), (HX + 2.6, 2.6, 2.8), (HX + 2.0, -12.0, 5.4), (HX + 2.8, 2.6, 2.6), lens=34)

    # ---------- eating alone
    a, b = s0('alone'), s1('alone')
    vis(S['gmilk'], a, True)
    for o in S['gbowls']:
        vis(o, a, True)
    tele(S['gbox'], a, (HX + 0.4, 0.9, 1.7))
    put(gpa, a, HX - 3.0, 0.2, -0.45, PI / 2 - 0.55, 'sad', leg_l=1.5, leg_r=1.5, arm_l=(0.8, 0.1), arm_r=(0.8, 0.1), head=(0.3, 0, 0))
    shot('alone', (HX, -16.5, 6.5), (HX, 0.2, 2.2), (HX - 0.3, -13.5, 5.4), (HX - 0.3, 0.2, 2.2), lens=36)

    a, b = s0('sad'), s1('sad')
    put(gpa, a, HX - 3.0, 0.2, -0.45, 0.25, 'sad', leg_l=1.5, leg_r=1.5, arm_l=(0.9, 0.1), arm_r=(0.9, 0.1), head=(0.2, 0, 0.14))
    shot('sad', (HX - 1.8, -7.2, 3.6), (HX - 3.0, 0.2, 2.6), (HX - 2.2, -6.0, 3.4), (HX - 3.0, 0.2, 2.7), lens=44)

    # ---------- breakfast together
    a, b = s0('sat'), s1('sat')
    put(gpa, a, SX + 2.6, 0.0, -0.45, -PI / 2 + 0.75, 'happy', leg_l=1.5, leg_r=1.5, arm_l=(0.9, 0.1), arm_r=(0.9, 0.1))
    put(kid, a, SX - 2.6, 0.0, -0.25, PI / 2 - 0.75, 'happy', leg_l=1.5, leg_r=1.5, arm_l=(0.9, 0.1), arm_r=(0.9, 0.1))
    for i, f in enumerate(range(a, b, 9)):
        kid.pose(f, arm_r=(2.0 if i % 2 else 0.9, -0.15 if i % 2 else 0.1))
        gpa.pose(f + 4, arm_r=(1.8 if i % 2 == 0 else 0.9, -0.15))
    shot('sat', (SX + 1.0, -16.0, 6.2), (SX, 0.0, 2.3), (SX - 0.4, -12.5, 4.8), (SX, 0.0, 2.3), lens=36)

    a, b = s0('xagain'), s1('xagain')
    mapat(a, (SX, -3.6, 3.9), 0.85)
    xat(a, 772, 170)
    xslide(F(W(31, 'moves')), b - 3, (772, 170), (230, 470))
    put(kid, a, SX - 2.6, 0.0, -0.25, 0.3, 'shock', leg_l=1.5, leg_r=1.5, arm_l=(1.2, 0.2), arm_r=(1.2, 0.2))
    put(gpa, a, SX + 2.6, 0.0, -0.45, -0.3, 'smirk', leg_l=1.5, leg_r=1.5, arm_l=(0.9, 0.1), arm_r=(0.9, 0.1))
    shot('xagain', (SX, -11.6, 4.3), (SX, -3.6, 3.55), (SX, -10.2, 4.2), (SX, -3.6, 3.65), lens=42)

    # ---------- running again
    a, b = s0('run'), s1('run')
    mapat(a, (-300, 0, -40))
    go(kid, a, b, (TX + 0.5, 22.0, 0), (TX + 0.5, 3.0, 0), run=True, step=8)
    kid.expr(a, 'happy')
    dog_run(S['dog'], a, b, (TX - 1.8, 27.0), (TX - 1.8, 7.0))
    put(nb, a, TX - 6.2, 8.0, 0.1, 0.9, 'happy')
    nb.wave(a, b, 'r')
    shot('run', (TX + 2.0, -10.0, 3.6), (TX + 0.3, 14, 2.6), (TX + 1.6, -12.0, 4.0), (TX + 0.4, 7, 2.4), lens=36)

    # ---------- end: the two of them, sunset
    a, b = s0('end'), s1('end')
    put(gpa, a, SX + 2.6, 0.0, -0.45, -0.55, 'happy', leg_l=1.5, leg_r=1.5, arm_l=(0.9, 0.1))
    put(kid, a, SX - 2.6, 0.0, -0.25, 0.55, 'happy', leg_l=1.5, leg_r=1.5, arm_r=(0.9, 0.1))
    gpa.wave(a, b - 4, 'r')
    kid.wave(a, b - 4, 'l')
    shot('end', (SX, -13.0, 4.6), (SX, 0.0, 2.4), (SX + 0.3, -26.0, 11.0), (SX, 4.0, 2.6), lens=36)


# ------------------------------------------------------------------ main
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'cuts':
        print(json.dumps({n: round(t, 2) for n, t in CUTS}))
        for n in NAMES:
            print(n, s0(n), s1(n))
        print('NF', NF)
        json.dump({n: round(t, 3) for n, t in CUTS}, open(os.path.join(HERE, 'cuts.json'), 'w'))
        sys.exit()
    S = build()
    stage(S)
    sky_track(S)
    finalize()
    out = os.path.join(HERE, 'frames')
    if cmd in ('still', 'mids'):
        sc = S['sc']
        if cmd == 'mids':
            names = sys.argv[2].split(',') if len(sys.argv) > 2 else NAMES
            frs = [(n, (s0(n) + s1(n)) // 2) for n in names]
        else:
            frs = [('f', int(x)) for x in sys.argv[2].split(',')]
        os.makedirs(os.path.join(HERE, 'stills'), exist_ok=True)
        for n, f in frs:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(HERE, 'stills', '%s_%04d.png' % (n, f))
            bpy.ops.render.render(write_still=True)
            print('still', n, f, flush=True)
    elif cmd == 'render':
        f0, f1 = int(sys.argv[2]), int(sys.argv[3])
        os.makedirs(out, exist_ok=True)
        sc = S['sc']
        import time
        t0 = time.time(); done = 0
        for f in range(f0, f1 + 1):
            fp = os.path.join(out, 'f_%04d.png' % f)
            if os.path.exists(fp) and os.path.getsize(fp) > 1000:
                continue
            sc.frame_set(f)
            sc.render.filepath = fp[:-4] + '_tmp.png'
            bpy.ops.render.render(write_still=True)
            os.replace(fp[:-4] + '_tmp.png', fp)
            done += 1
            if done % 25 == 0:
                print('frame', f, 'avg %.2fs' % ((time.time() - t0) / done), flush=True)
