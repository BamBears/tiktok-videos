"""Story 3: The Lunch Swap (80 s). Blocky 3D, Cycles. Run: python3 s03.py render F0 F1 | still F,F,... | cuts"""
import json, math, os, sys
sys.path.insert(0, '/home/claude/stories/kit')
from kit import *
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
DUR = TM['duration']
NF = int(math.ceil(DUR * FPS))
PI = math.pi
FONT_B = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FONT_H = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'

# shot start times (seconds); the shared list is also used by audio.py
CUTS = [('A', 0.0), ('B', 3.3), ('C', 6.0), ('D', 7.9), ('E', 9.9), ('F', 13.6), ('G', 15.6), ('H', 17.4), ('I', 19.45),
        ('J', 21.0), ('K', 22.6), ('L', 25.4), ('M', 27.0), ('N', 29.4), ('O', 32.4), ('P', 34.0), ('Q', 36.95),
        ('R', 37.7), ('S', 40.1), ('T', 42.5), ('U', 43.55), ('V', 46.1), ('W', 48.4), ('X', 50.35), ('Y', 52.1),
        ('Z', 55.1), ('AA', 58.25), ('AB', 59.6), ('AC', 60.75), ('AD', 62.5), ('AE', 64.55), ('AF', 66.7),
        ('AG', 68.6), ('AH', 71.75), ('AI', 74.15), ('AJ', 76.55), ('AK', 77.95)]
C = dict(CUTS)


def F(t):
    return int(round(t * FPS)) + 1


def s0(k):
    return 1 if k == 'A' else F(C[k]) + 1


def s1(k):
    names = [n for n, _ in CUTS]
    i = names.index(k)
    return NF if i == len(names) - 1 else F(CUTS[i + 1][1])


# ------------------------------------------------------------------ textures
def tex_checker(name, a, b, n=8):
    p = f'{TEX}/{name}.png'
    if not os.path.exists(p):
        S = 512; im = Image.new('RGB', (S, S), a); d = ImageDraw.Draw(im); w = S / n
        for i in range(n):
            for j in range(n):
                if (i + j) % 2:
                    d.rectangle((i * w, j * w, (i + 1) * w, (j + 1) * w), fill=b)
        im.save(p)
    return p


def tex_text(name, lines, bg='#ffffff', fg='#222222', W=512, H=256, font=FONT_B, size=60, border=None):
    p = f'{TEX}/{name}.png'
    im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im)
    if border:
        d.rectangle((6, 6, W - 7, H - 7), outline=border, width=12)
    fnt = ImageFont.truetype(font, size)
    tot = len(lines) * size * 1.15; y = (H - tot) / 2
    for ln in lines:
        col = fg
        if isinstance(ln, tuple):
            ln, col = ln
        w = d.textlength(ln, font=fnt)
        d.text(((W - w) / 2, y), ln, font=fnt, fill=col); y += size * 1.15
    im.save(p)
    return p


def tex_note():
    p = f'{TEX}/note_bday.png'
    W, H = 720, 520
    im = Image.new('RGB', (W, H), '#fff6d8'); d = ImageDraw.Draw(im)
    for y in range(120, H, 90):
        d.line((30, y, W - 30, y), fill='#a9c6e8', width=4)
    d.line((90, 0, 90, H), fill='#e8a0a0', width=4)
    f1 = ImageFont.truetype(FONT_H, 92)
    for i, (txt, y) in enumerate((('Happy', 40), ('birthday,', 160), ('buddy!', 280))):
        w = d.textlength(txt, font=f1); d.text(((W - w) / 2 + 20, y), txt, font=f1, fill='#c0392b' if i < 2 else '#1d3f8a')
    # heart + Mom
    hx, hy = 250, 440
    d.ellipse((hx - 34, hy - 30, hx, hy + 4), fill='#e74c6f'); d.ellipse((hx - 4, hy - 30, hx + 30, hy + 4), fill='#e74c6f')
    d.polygon([(hx - 33, hy - 6), (hx + 29, hy - 6), (hx - 2, hy + 34)], fill='#e74c6f')
    f2 = ImageFont.truetype(FONT_H, 70); d.text((hx + 50, hy - 50), 'Mom', font=f2, fill='#1d3f8a')
    im.save(p)
    return p


def tex_calendar():
    p = f'{TEX}/calendar.png'
    S = 1024; im = Image.new('RGB', (S, S), '#fbfaf5'); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, S, 200), fill='#3a6fd8')
    fh = ImageFont.truetype(FONT_B, 120); w = d.textlength('DECEMBER', font=fh); d.text(((S - w) / 2, 20), 'DECEMBER', font=fh, fill='white')
    fd = ImageFont.truetype(FONT_B, 44)
    for i, dn in enumerate('MTWTFSS'):
        w = d.textlength(dn, font=fd); d.text((10 + 146 * i + 73 - w / 2, 208), dn, font=fd, fill='#555555')
    fn = ImageFont.truetype(FONT_B, 46); cw, ch = 146, 146.8
    for k in range(35):
        r, c = divmod(k, 7); x0 = 10 + c * cw; y0 = 270 + r * ch
        d.rectangle((x0, y0, x0 + cw, y0 + ch), outline='#9a9a9a', width=3)
        day = k  # Dec 1 is a Tuesday -> index 1
        if 1 <= day <= 31:
            d.text((x0 + 10, y0 + 4), str(day), font=fn, fill='#333333')
            if day < 18:
                d.line((x0 + 22, y0 + 22, x0 + cw - 22, y0 + ch - 22), fill='#d0021b', width=16)
                d.line((x0 + cw - 22, y0 + 22, x0 + 22, y0 + ch - 22), fill='#d0021b', width=16)
            if day == 18:
                d.ellipse((x0 + 6, y0 + 6, x0 + cw - 6, y0 + ch - 6), outline='#d0021b', width=12)
                fs = ImageFont.truetype(FONT_B, 26); tw = d.textlength('B-DAY', font=fs); d.text((x0 + (cw - tw) / 2, y0 + 82), 'B-DAY', font=fs, fill='#d0021b')
    im.save(p)
    return p


def tex_dino():
    p = f'{TEX}/dino.png'
    W, H = 512, 300
    im = Image.new('RGB', (W, H), '#58b86a'); d = ImageDraw.Draw(im)
    g = '#2e7d3e'
    d.ellipse((150, 120, 360, 240), fill=g)                       # body
    d.polygon([(340, 160), (480, 210), (340, 215)], fill=g)        # tail
    d.polygon([(170, 170), (120, 70), (160, 60), (215, 150)], fill=g)  # neck
    d.ellipse((80, 40, 175, 105), fill=g)                         # head
    d.ellipse((110, 55, 128, 73), fill='white'); d.ellipse((115, 60, 125, 70), fill='black')
    for x in (190, 300):
        d.rectangle((x, 220, x + 30, 270), fill=g)
    for i in range(5):
        x = 200 + i * 32; d.polygon([(x, 128), (x + 16, 98), (x + 32, 128)], fill='#f2a33a')
    im.save(p)
    return p


# ------------------------------------------------------------------ helpers
def room_at(cx, w, d, h, wm, fm, front_y=-6.5, back_y=None):
    back_y = back_y if back_y is not None else d - 1.5
    D = back_y - front_y
    box('floor', (w + 0.4, D + 0.4, 0.2), (cx, (back_y + front_y) / 2, -0.1), fm, 0)
    box('wall_back', (w, 0.2, h), (cx, back_y, h / 2), wm, 0)
    box('wall_front', (w, 0.2, h), (cx, front_y, h / 2), wm, 0)
    box('wall_l', (0.2, D, h), (cx - w / 2, (back_y + front_y) / 2, h / 2), wm, 0)
    box('wall_r', (0.2, D, h), (cx + w / 2, (back_y + front_y) / 2, h / 2), wm, 0)
    box('skirting', (w, 0.26, 0.3), (cx, back_y - 0.12, 0.15), mat('#f3efe6', 0.5), 0.02)


def imgmat(path, key):
    return mat('#ffffff', 0.6, path, alpha_tex=True, key=('img', key))


def vis(o, f, on):
    o.hide_render = not on; o.keyframe_insert('hide_render', frame=f)


def visg(objs, f, on):
    for o in objs:
        for oo in [o] + list(o.children_recursive):
            if oo.type == 'MESH':
                vis(oo, f, on)


def keyloc(o, f, loc):
    o.location = loc; o.keyframe_insert('location', frame=f)


def snap(c, f, **kw):
    """Pose change that happens as a hard cut at frame f (holds the old pose through f-1)."""
    for o in (c.sh_l, c.sh_r, c.leg_l, c.leg_r, c.head, c.torso):
        lf, lv = c.last_pose.get(o.name, (1, (0.0, 0.0, 0.0)))
        if lf < f - 1:
            o.rotation_euler = lv; o.keyframe_insert('rotation_euler', frame=f - 1)
            c.last_pose[o.name] = (f - 1, lv)
    full = dict(arm_l=(0, 0.06), arm_r=(0, 0.06), leg_l=0, leg_r=0, head=(0, 0, 0), torso=(0, 0))
    full.update(kw)
    c.pose(f, **full)


SEAT_Z = -0.3
SEAT = dict(leg_l=PI / 2, leg_r=PI / 2, arm_l=(1.15, 0.08), arm_r=(1.15, 0.08))


def sit(c, f, x, y=0.5, **kw):
    c.place(f, x, y, 0.0, z=SEAT_Z)
    p = dict(SEAT); p.update(kw); snap(c, f, **p)


def stand(c, f, x, y, fd, **kw):
    c.place(f, x, y, fd, z=0.0)
    snap(c, f, **kw)


def go(c, pts, step=8, amp=0.5):
    """Walk through waypoints [(frame, x, y)], z=0, facing the direction of travel."""
    f0 = pts[0][0]
    if c.last_root < f0 - 1:
        c._key_state(f0 - 1, c.state)
    for i, (f, x, y) in enumerate(pts):
        j = min(i + 1, len(pts) - 1); k = j - 1 if j == i else i
        (_, xa, ya), (_, xb, yb) = pts[k], pts[j]
        fd = math.atan2(-(xb - xa), (yb - ya)) + PI
        c._key_state(f, [x, y, 0.0, 0.0, fd]); c.state = [x, y, 0.0, 0.0, fd]
    f1 = pts[-1][0]; f = f0; ph = 0
    while f <= f1:
        s = math.sin(ph)
        c.pose(f, arm_l=(-amp * s * 0.9, 0.06), arm_r=(amp * s * 0.9, 0.06), leg_l=amp * s, leg_r=-amp * s, torso=(0.04, 0))
        f += step // 2; ph += PI / 2
    c.pose(f1 + 2, arm_l=(0, 0.06), arm_r=(0, 0.06), leg_l=0, leg_r=0, torso=(0, 0))


def star_mesh(name, ro, ri, h, loc, m, rot=0.0):
    v = []
    for z in (0, h):
        for i in range(10):
            a = rot + i * PI / 5; r = ro if i % 2 == 0 else ri
            v.append((r * math.sin(a), r * math.cos(a), z))
    f = [tuple(range(9, -1, -1)), tuple(range(10, 20))]
    for i in range(10):
        j = (i + 1) % 10; f.append((i, j, j + 10, i + 10))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc
    me.materials.append(m)
    return o


# ------------------------------------------------------------------ sets
CX, KX, HX, QX = 0.0, 30.0, 60.0, 90.0   # cafeteria, kitchen, hallway, closet
TZ = 1.68                                # cafeteria table top surface
PL = (-1.05, -0.55)                      # kid's plate


def build():
    sc = new_scene(NF, samples=2)
    try:
        sc.cycles.use_light_tree = False   # 2 spp + OIDN, no light tree: ~5 s/frame on 2 cores, same look
    except Exception:
        pass
    bg = world('#cfe0ff', 0.7)
    S = dict(sc=sc, bg=bg)
    # ---------------- cafeteria
    cw = mat('#f3dfa6', 0.8, tex_stripes('caf_wall', '#f3dfa6', '#f7e8bd', 10), scale=0.3)
    cf = mat('#e9e4da', 0.5, tex_checker('caf_floor', '#e9e4da', '#c8505a', 8), scale=0.25)
    room_at(CX, 14, 10, 10, cw, cf)
    for wx in (-3.5, 3.5):
        window(wx, 8.38, 4.4, w=3.0, h=2.2, sky='#bfe3ff', emit=2.0)
    box('lunch_counter', (8.0, 1.2, 1.7), (CX, 7.5, 0.85), mat('#b9c3cc', 0.35, metal=0.4), 0.04)
    box('lunch_glass', (7.6, 0.1, 0.6), (CX, 7.2, 2.05), mat('#d8f0ff', 0.1), 0.01)
    menu = plane('menu', 3.2, 1.0, (CX, 8.37, 6.3), imgmat(tex_text('menu', ['LUNCH MENU'], '#2f6f4f', '#ffffff', 640, 200, size=96), 'menu'))
    poster = plane('poster', 1.4, 1.8, (-6.88, 3.0, 3.6), imgmat(tex_text('poster_veg', ['EAT', 'YOUR', 'VEGGIES!'], '#ffcf4a', '#d64545', 400, 512, size=90, border='#d64545'), 'veg'), rot=(0, 0, -PI / 2))
    poster2 = plane('poster2', 1.4, 1.8, (6.88, 3.0, 3.6), imgmat(tex_text('poster_read', ['READ', 'EVERY', 'DAY!'], '#8fd0f0', '#1d3f8a', 400, 512, size=90, border='#1d3f8a'), 'read'), rot=(0, 0, PI / 2))
    cyl('clock', 0.55, 0.1, (CX, 8.33, 5.0), mat('#ffffff', 0.4), rot=(PI / 2, 0, 0))
    box('clock_h', (0.06, 0.02, 0.35), (CX, 8.25, 5.12), mat('#222222', 0.4), 0)
    box('clock_m', (0.3, 0.02, 0.05), (CX + 0.14, 8.25, 5.0), mat('#222222', 0.4), 0)
    tab = mat('#f2a65a', 0.5); leg = mat('#5a5f66', 0.4)
    bench = mat('#3f7fd0', 0.5)

    def table_set(y, w=6.0):
        box('ctable', (w, 1.6, 0.12), (CX, y, TZ - 0.06), tab, 0.03)
        for lx in (-w / 2 + 0.4, w / 2 - 0.4):
            box('ctleg', (0.14, 0.14, TZ - 0.12), (CX + lx, y, (TZ - 0.12) / 2), leg, 0)
        box('cbench', (w, 0.8, 0.12), (CX, y + 1.35, 0.69), bench, 0.03)
        for lx in (-w / 2 + 0.4, w / 2 - 0.4):
            box('cbleg', (0.12, 0.12, 0.63), (CX + lx, y + 1.35, 0.32), leg, 0)
    table_set(-0.75)
    table_set(4.2)
    box('cbench_f', (6.0, 0.8, 0.12), (CX, 2.95, 0.69), bench, 0.03)
    # lunch boxes: blue (Owen) and red (kid)
    S['box_blue'] = box('box_blue', (0.8, 0.5, 0.42), (1.05, -1.25, TZ + 0.21), mat('#3f6fe0', 0.5), 0.06)
    box('box_blue_h', (0.4, 0.08, 0.14), (0, 0, 0.27), mat('#22346b', 0.5), 0.03, S['box_blue'])
    S['box_red'] = box('box_red', (0.8, 0.5, 0.42), (-1.05, -1.25, TZ + 0.21), mat('#e04848', 0.5), 0.06)
    box('box_red_h', (0.4, 0.08, 0.14), (0, 0, 0.27), mat('#7a1f1f', 0.5), 0.03, S['box_red'])
    dino = box('box_dino', (0.9, 0.55, 0.45), (-2.0, -1.05, TZ + 0.225), mat('#58b86a', 0.5), 0.06)
    for i in range(4):
        box('dspike', (0.14, 0.14, 0.14), (-0.27 + i * 0.18, 0.0, 0.25), mat('#f2a33a', 0.5), 0.02, dino, rot=(0, PI / 4, 0))
    plane('dino_art', 0.8, 0.42, (0, -0.282, 0.0), imgmat(tex_dino(), 'dino'), dino)
    S['box_dino'] = dino
    pm = mat('#ffffff', 0.35)
    cyl('plate', 0.45, 0.05, (PL[0], PL[1], TZ + 0.025), pm, verts=32)
    # Monday: star sandwiches
    bread, pb = mat('#e8c07a', 0.8), mat('#9b5a2a', 0.7)
    stars = []
    for i, (sx, sy, r) in enumerate([(-0.17, -0.08, 0.3), (0.16, 0.0, -0.4), (0.0, 0.2, 0.9)]):
        e = empty('star%d' % i, (PL[0] + sx, PL[1] + sy, TZ + 0.05))
        for k, (z, h, m) in enumerate(((0, 0.06, bread), (0.06, 0.03, pb), (0.09, 0.06, bread))):
            o = star_mesh('star%d_%d' % (i, k), 0.17, 0.08, h, (0, 0, z), m, r); o.parent = e
        stars.append(e)
    S['stars'] = stars
    # Tuesday: spaghetti bowl
    sp = empty('spag', (PL[0], PL[1], TZ + 0.05))
    cyl('bowl', 0.34, 0.18, (0, 0, 0.09), mat('#ffffff', 0.3), sp, verts=32)
    sphere('noodles', 0.3, (0, 0, 0.17), mat('#f0cf6a', 0.6), sp, scale=(1, 1, 0.35))
    sphere('sauce', 0.18, (0, 0, 0.24), mat('#c8321e', 0.5), sp, scale=(1, 1, 0.4))
    for i in range(3):
        a = i * 2.1; sphere('mball', 0.07, (0.14 * math.cos(a), 0.14 * math.sin(a), 0.27), mat('#6b3a22', 0.6), sp)
    S['spag'] = sp
    # Wednesday: meatloaf + note
    note_m = imgmat(tex_note(), 'note')

    def meatloaf(name, x, y, z, with_note=True):
        e = empty(name, (x, y, z))
        box(name + '_loaf', (0.62, 0.34, 0.24), (0, 0, 0.12), mat('#7a4a2c', 0.7), 0.06, e)
        box(name + '_ketchup', (0.56, 0.3, 0.04), (0, 0, 0.25), mat('#c8321e', 0.4), 0.02, e)
        if with_note:
            n = plane(name + '_note', 0.4, 0.29, (0, -0.06, 0.4), note_m, e); n.rotation_euler = (-0.3, 0, 0)
            cyl(name + '_pick', 0.008, 0.2, (0.0, 0.0, 0.3), mat('#e8d2a0', 0.6), e)
        return e
    S['loaf'] = meatloaf('loaf', PL[0], PL[1], TZ + 0.05)
    # Friday: cake slice with 10 candles
    ck = empty('cake', (PL[0], PL[1], TZ + 0.05))
    box('cake_body', (0.5, 0.42, 0.3), (0, 0, 0.15), mat('#f6c7d4', 0.7), 0.04, ck)
    box('cake_top', (0.52, 0.44, 0.06), (0, 0, 0.32), mat('#ffffff', 0.6), 0.03, ck)
    box('cake_mid', (0.51, 0.43, 0.04), (0, 0, 0.15), mat('#c8321e', 0.5), 0.0, ck)
    fl = mat('#ffa630', 0.3, emit=3.5, key=('flame',))
    cols = ['#5b8def', '#f2b84b', '#58b86a', '#e04848', '#a66be0']
    for i in range(10):
        r, c = divmod(i, 5)
        x = -0.18 + c * 0.09; y = -0.08 + r * 0.16
        cyl('candle', 0.016, 0.16, (x, y, 0.43), mat(cols[c], 0.5), ck, verts=10)
        sphere('flame', 0.018, (x, y, 0.53), fl, ck, scale=(1, 1, 1.7))
    S['cake'] = ck
    area((CX, -4.5, 8.0), 900, 8, '#fff6ea', (CX, 1.0, 1.5))
    area((CX + 5.5, -2.0, 5.0), 220, 5, '#e6efff', (CX, 0.5, 2.0))
    area((CX - 5.5, -1.0, 4.0), 120, 4, '#fff0e0', (CX, 0.5, 2.0))
    # ---------------- kitchen (night)
    kw = mat('#bfe6d6', 0.8, tex_stripes('kit_wall', '#bfe6d6', '#e8f6ef', 10), scale=0.3)
    kf = mat('#c49a6c', 0.6, tex_planks('kit_floor', '#c49a6c'), scale=0.3)
    room_at(KX, 12, 9, 10, kw, kf)
    box('k_counter', (8.0, 1.1, 1.8), (KX - 1.0, 6.85, 0.9), mat('#f3efe6', 0.5), 0.04)
    box('k_top', (8.1, 1.2, 0.1), (KX - 1.0, 6.85, 1.85), mat('#7a8796', 0.3), 0.02)
    box('k_oven', (1.4, 0.06, 1.1), (KX + 1.0, 6.28, 0.9), mat('#2a2a30', 0.3), 0.02)
    box('k_ovenwin', (1.0, 0.04, 0.5), (KX + 1.0, 6.24, 0.95), mat('#ffb060', 0.3, emit=1.5, key=('ovenwin',)), 0.0)
    for bx in (-0.35, 0.35):
        for by in (-0.25, 0.25):
            cyl('burner', 0.18, 0.04, (KX + 1.0 + bx, 6.85 + by, 1.92), mat('#222226', 0.4))
    box('k_fridge', (1.8, 1.4, 4.6), (KX + 4.2, 6.6, 2.3), mat('#f4f6f8', 0.3), 0.08)
    box('k_fridge_h', (0.08, 0.1, 1.2), (KX + 3.5, 5.85, 3.0), mat('#9aa3ad', 0.3), 0.02)
    window(KX - 2.0, 7.38, 4.4, w=2.6, h=1.8, sky='#2b3f80', emit=0.9)
    box('k_dtable', (3.2, 1.8, 0.12), (KX - 1.4, 2.2, 1.64), mat('#e8d2a0', 0.5), 0.03)
    for lx in (-1.3, 1.3):
        for ly in (-0.7, 0.7):
            box('k_dleg', (0.14, 0.14, 1.58), (KX - 1.4 + lx, 2.2 + ly, 0.79), mat('#8a5a36', 0.5), 0)
    box('k_cloth', (1.2, 1.9, 0.02), (KX - 1.4, 2.2, 1.71), mat('#e05555', 0.8, tex_checker('cloth', '#e05555', '#ffffff', 6), scale=0.8), 0)
    cyl('k_plate', 0.45, 0.05, (KX - 1.4, 1.9, 1.745), pm, verts=32)
    S['loaf2'] = meatloaf('loaf2', KX - 1.4, 1.9, 1.77)
    cyl('k_cord', 0.02, 1.6, (KX - 1.4, 2.2, 6.2), mat('#222222', 0.5))
    cyl('k_shade', 0.45, 0.35, (KX - 1.4, 2.2, 5.3), mat('#ffd27a', 0.5, emit=2.5, key=('kshade',)))
    pl = bpy.data.lights.new('k_pend', 'POINT'); pl.energy = 380; pl.color = hexcol('#ffd8a0')[:3]; pl.shadow_soft_size = 0.4
    po = bpy.data.objects.new('k_pend', pl); sc.collection.objects.link(po); po.location = (KX - 1.4, 2.2, 4.9)
    area((KX + 1.0, -4.0, 6.5), 260, 7, '#c8d4ff', (KX, 3.0, 2.0))
    area((KX + 4.0, 0.0, 5.0), 90, 4, '#ffe0c0', (KX, 4.0, 2.5))
    # birthday decorations (only at the end)
    ban = plane('banner', 4.6, 0.9, (KX + 1.0, 7.37, 5.9), imgmat(tex_text('banner', ['HAPPY BIRTHDAY!'], '#ffd23f', '#e0457b', 920, 180, size=110), 'banner'))
    deco = [ban]
    for i, (bx, by, bz, col) in enumerate([(-4.6, 5.5, 4.6, '#e04848'), (-4.1, 6.0, 5.2, '#3f6fe0'), (-5.0, 6.3, 5.0, '#f2b84b'),
                                          (3.0, 5.4, 5.6, '#58b86a'), (2.5, 5.8, 5.1, '#a66be0')]):
        b = sphere('balloon', 0.45, (KX + bx, by, bz), mat(col, 0.3), scale=(1, 1, 1.2))
        s = cyl('string', 0.01, 2.0, (KX + bx, by, bz - 1.5), mat('#dddddd', 0.5)); deco += [b, s]
    S['deco'] = deco
    # ---------------- hallway (day)
    hw = mat('#a9d0f0', 0.8, tex_stripes('hall_wall', '#a9d0f0', '#c4def5', 14), scale=0.3)
    hf = mat('#e9e4da', 0.5, tex_checker('hall_floor', '#e9e4da', '#5a8fd8', 8), scale=0.25)
    room_at(HX, 14, 8, 10, hw, hf)
    for i in range(10):
        lx = HX - 6.4 + i * 0.8
        box('locker', (0.76, 0.6, 3.6), (lx, 6.08, 1.8), mat('#e85d5d' if i % 2 else '#f08a5d', 0.45), 0.03)
        for vz in (3.0, 3.15, 3.3):
            box('vent', (0.4, 0.02, 0.04), (lx, 5.77, vz), mat('#5a2a2a', 0.6), 0)
        box('lhandle', (0.06, 0.06, 0.3), (lx + 0.22, 5.76, 1.8), mat('#c0c0c8', 0.3, metal=0.7), 0.01)
    h_door, h_hinge = door(HX + 3.5, 6.25, 0.0, col='#9aa3ad')
    S['h_hinge'] = h_hinge
    plane('janitor', 1.6, 0.4, (HX + 3.5, 6.38, 4.05), imgmat(tex_text('janitor', ['JANITOR'], '#fdfdfd', '#222222', 512, 128, size=88, border='#222222'), 'jan'))
    plane('hposter', 1.2, 1.6, (HX + 5.8, 6.38, 3.2), imgmat(tex_text('poster_kind', ['BE', 'KIND!'], '#b8e986', '#2e7d3e', 400, 512, size=120, border='#2e7d3e'), 'kind'))
    cyl('trash', 0.4, 1.0, (HX + 5.6, 5.6, 0.5), mat('#5a8f5a', 0.5))
    area((HX, -4.0, 8.0), 850, 9, '#fff8ee', (HX, 2.5, 1.5))
    area((HX + 6.0, 0.0, 5.0), 180, 5, '#e6efff', (HX, 3.0, 2.0))
    # ---------------- closet (dim)
    qw = mat('#8a8f7a', 0.9, tex_bricks('closet_bricks', '#8a8f7a', '#6e7262'), scale=0.4)
    qf = mat('#6b6b70', 0.8)
    room_at(QX, 6, 5, 6.5, qw, qf, front_y=-3.5, back_y=3.5)
    box('q_ceiling', (6.4, 7.4, 0.2), (QX, 0.0, 6.6), mat('#4a4a50', 0.9), 0)
    plane('calendar', 1.8, 1.8, (QX, 3.38, 3.4), imgmat(tex_calendar(), 'cal'))
    box('cal_nail', (0.06, 0.06, 0.06), (QX, 3.37, 4.34), mat('#444444', 0.4), 0)
    for sz in (1.2, 2.4, 3.6):
        box('shelf', (0.8, 3.0, 0.08), (QX - 2.55, 1.0, sz), mat('#8a5a36', 0.6), 0.02)
    for i, (sy, sz, col) in enumerate([(0.0, 1.2, '#d64545'), (0.7, 1.2, '#3f6fe0'), (1.6, 2.4, '#f2b84b'), (0.3, 2.4, '#58b86a'), (1.2, 3.6, '#ffffff')]):
        cyl('can', 0.22, 0.45, (QX - 2.55, sy, sz + 0.27), mat(col, 0.5))
    cyl('bucket', 0.45, 0.8, (QX + 1.9, 1.6, 0.4), mat('#f2c94c', 0.5))
    cyl('mop', 0.04, 3.6, (QX + 2.1, 2.2, 2.0), mat('#c49a6c', 0.6), rot=(0.25, -0.2, 0))
    sphere('bulb', 0.18, (QX, 0.8, 5.4), mat('#fff1c0', 0.3, emit=8.0, key=('bulb',)))
    cyl('qcord', 0.015, 1.0, (QX, 0.8, 6.0), mat('#222222', 0.5))
    ql = bpy.data.lights.new('q_bulb', 'POINT'); ql.energy = 260; ql.color = hexcol('#ffe0a8')[:3]; ql.shadow_soft_size = 0.2
    qo = bpy.data.objects.new('q_bulb', ql); sc.collection.objects.link(qo); qo.location = (QX, 0.8, 5.1)
    area((QX, -2.5, 4.0), 60, 3, '#c8d4ff', (QX, 3.4, 3.4))
    # ---------------- characters
    look = dict(skin='#f1d3b3', hair='short', hair_col='#c8501e')
    kid = Char('kid', -1.05, 0.5, 0.0, shirt='#f2b84b', pants='#5b6fd0', **look)
    owen = Char('owen', 1.05, 0.5, 0.0, shirt='#8a8f9c', pants='#3d4a6b', **look)
    capm = mat('#2f5fd0', 0.55)
    cap = box('owen_cap', (1.08, 1.06, 0.42), (0, 0.02, 0.98), capm, 0.1, owen.head)
    box('owen_brim', (0.94, 0.56, 0.08), (0, -0.64, 0.82), capm, 0.03, cap, origin=(0, 0, 0)).location = (0, -0.64, -0.16)
    hcap = box('owen_hcap', (0.9, 0.9, 0.34), (0.0, -0.05, -1.2), capm, 0.1, owen.sh_r, rot=(0.0, PI / 2, 0))
    box('owen_hbrim', (0.48, 0.8, 0.07), (0, 0, 0), capm, 0.03, hcap).location = (-0.15, -0.2, -0.55)
    mom = Char('mom', KX + 1.2, 3.8, -1.19, skin='#f1d3b3', shirt='#e07a9a', pants='#4a3f63', hair='long', hair_col='#6b3a1f', kid=False)
    box('mom_apron', (0.84, 0.06, 1.1), (0, -0.3, 0.55), mat('#ffffff', 0.7), 0.03, mom.torso)
    S.update(kid=kid, owen=owen, mom=mom, cap=cap, hcap=hcap, cam=Camera(32))
    return S


def setworld(S, f, night):
    col, st = ('#1a2140', 0.18) if night else ('#cfe0ff', 0.7)
    if f > 1:
        bgn = S['bg']
        bgn.inputs[0].keyframe_insert('default_value', frame=f - 1); bgn.inputs[1].keyframe_insert('default_value', frame=f - 1)
    key_world(f, col, st)


def stage(S):
    kid, owen, mom, cam = S['kid'], S['owen'], S['mom'], S['cam']
    sh = cam.shot
    # ---- initial state
    setworld(S, 1, False)
    sit(kid, 1, -1.05); sit(owen, 1, 1.05); owen.hide(1, False); kid.hide(1, False)
    kid.expr(1, 'neutral'); owen.expr(1, 'smile'); mom.expr(1, 'neutral'); mom.rest(1)
    vis_cap = [S['cap']] + list(S['cap'].children_recursive)
    vis_hcap = [S['hcap']] + list(S['hcap'].children_recursive)
    visg([S['cap']], 1, True); visg([S['hcap']], 1, False)
    visg(S['stars'], 1, True); visg([S['spag'], S['loaf'], S['cake'], S['box_dino']], 1, False)
    visg(S['deco'] + [S['loaf2']], 1, False); visg([S['box_blue']], 1, True)
    hg = S['h_hinge']; hg.rotation_euler = (0, 0, 0); hg.keyframe_insert('rotation_euler', frame=1)
    bb, br = S['box_blue'], S['box_red']
    keyloc(bb, 1, (1.05, -1.25, TZ + 0.21)); keyloc(br, 1, (-1.05, -1.25, TZ + 0.21))

    def door_key(f, a):
        hg.rotation_euler = (0, 0, a); hg.keyframe_insert('rotation_euler', frame=f)

    # A: wide cafeteria, the swap
    sh(1, s1('A'), (2.4, -5.6, 3.7), (0.0, 0.3, 2.0), (1.8, -4.8, 3.5), (0.0, 0.3, 2.1), 26)
    t = F(1.5)
    owen.pose(t, arm_l=(1.35, -0.25), head=(0.15, -0.3, 0)); kid.pose(t, head=(0.15, 0.3, 0))
    keyloc(bb, t, (1.05, -1.25, TZ + 0.21)); keyloc(br, t, (-1.05, -1.25, TZ + 0.21))
    keyloc(bb, t + 6, (-0.5, -1.3, TZ + 0.75)); keyloc(br, t + 6, (0.5, -1.2, TZ + 0.21))
    keyloc(bb, t + 12, (-2.1, -1.0, TZ + 0.21)); keyloc(br, t + 12, (2.1, -1.0, TZ + 0.21))
    owen.pose(t + 14, arm_l=SEAT['arm_l'], head=(0, 0, 0)); owen.expr(t + 10, 'happy')
    kid.pose(F(2.6), head=(0.1, 0, 0)); kid.talk(F(2.4), F(3.1), 'smile')
    # B: kid looks at the lunch -> made by my mom
    f = s0('B')
    sh(f, s1('B'), (-1.9, -3.6, 3.3), (-0.6, -0.1, 2.25), (-1.7, -3.1, 3.2), (-0.6, -0.1, 2.3), 30)
    snap(kid, f, **dict(SEAT, head=(0.1, 0, 0))); kid.expr(f, 'neutral'); owen.expr(f, 'smile')
    kid.pose(F(4.3), head=(0.4, 0, 0))
    kid.pose(F(5.55), head=(-0.05, 0, 0)); kid.expr(F(5.6), 'shock')
    # C: His name was Owen (medium on Owen)
    f = s0('C')
    sh(f, s1('C'), (1.75, -2.7, 2.95), (1.05, 0.3, 2.45), (1.6, -2.4, 2.95), (1.05, 0.3, 2.5), 34)
    snap(owen, f, **SEAT); owen.expr(f, 'smile')
    owen.wave(F(6.75), F(7.7), 'r'); owen.expr(F(6.8), 'happy')
    # D: big blue cap, never took it off
    f = s0('D')
    sh(f, s1('D'), (1.35, -2.1, 3.1), (1.05, 0.3, 2.85), (1.3, -1.8, 3.05), (1.05, 0.3, 2.85), 40)
    snap(owen, f, **SEAT); owen.expr(f, 'smirk')
    owen.pose(F(8.95), arm_r=(2.5, -0.35), head=(0.12, 0, 0)); owen.pose(F(9.75), arm_r=(2.5, -0.35))
    # E: Monday, star sandwiches (overhead)
    f = s0('E')
    sh(f, s1('E'), (-1.05, -1.75, 3.55), (-1.05, -0.5, 1.7), (-1.05, -1.4, 3.15), (-1.05, -0.5, 1.7), 36)
    snap(kid, f, **dict(SEAT, head=(0.35, 0, 0))); snap(owen, f, **SEAT)
    # F: exactly how my mom makes them (kid close)
    f = s0('F')
    sh(f, s1('F'), (-1.35, -1.95, 2.95), (-1.05, 0.3, 2.62), (-1.3, -1.6, 2.9), (-1.05, 0.3, 2.62), 40)
    snap(kid, f, **SEAT); kid.expr(f, 'neutral')
    kid.expr(F(13.8), 'scared'); kid.pose(F(13.8), head=(0, 0, 0.15))
    # G: Tuesday spaghetti
    f = s0('G')
    visg(S['stars'], f, False); visg([S['spag'], S['box_dino']], f, True); visg([bb], f, False)
    sh(f, s1('G'), (-0.85, -1.75, 3.4), (-1.05, -0.55, 1.75), (-0.9, -1.5, 3.2), (-1.05, -0.55, 1.75), 40)
    snap(kid, f, **dict(SEAT, head=(0.35, 0, 0))); kid.expr(f, 'neutral')
    # H: my old dinosaur lunch box (low, front)
    f = s0('H')
    sh(f, s1('H'), (-1.6, -3.3, 2.25), (-2.0, -1.05, 1.9), (-1.75, -2.75, 2.15), (-2.0, -1.05, 1.9), 40)
    # I: the one I lost last summer (two-shot, kid looks at Owen)
    f = s0('I')
    sh(f, s1('I'), (0.0, -3.4, 3.05), (0.0, 0.3, 2.45), (0.0, -3.0, 3.0), (0.0, 0.3, 2.5), 32)
    snap(kid, f, **SEAT); snap(owen, f, **SEAT); kid.expr(f, 'neutral'); owen.expr(f, 'smile')
    kid.pose(F(19.7), head=(0, 0.55, 0)); kid.expr(F(20.0), 'sad')
    owen.pose(F(20.3), head=(0, -0.4, 0)); owen.expr(F(20.3), 'happy')
    # J: Wednesday, meatloaf
    f = s0('J')
    visg([S['spag'], S['box_dino']], f, False); visg([S['loaf'], bb], f, True)
    sh(f, s1('J'), (-1.3, -2.05, 2.75), (-1.05, -0.55, 1.9), (-1.25, -1.75, 2.65), (-1.05, -0.55, 1.9), 40)
    snap(kid, f, **dict(SEAT, head=(0.35, 0, 0))); snap(owen, f, **SEAT); kid.expr(f, 'neutral')
    # K: a note on top (push in)
    f = s0('K')
    sh(f, s1('K'), (-1.05, -1.75, 2.35), (-1.05, -0.55, 2.0), (-1.05, -1.5, 2.2), (-1.05, -0.58, 2.03), 45)
    # L: the note, readable
    f = s0('L')
    sh(f, s1('L'), (-1.05, -1.5, 2.2), (-1.05, -0.6, 2.06), (-1.05, -1.42, 2.19), (-1.05, -0.6, 2.06), 44)
    # M: my birthday isn't until next Friday (two-shot from the right)
    f = s0('M')
    sh(f, s1('M'), (0.0, -3.2, 3.1), (0.0, 0.3, 2.55), (0.0, -2.9, 3.05), (0.0, 0.3, 2.58), 32)
    snap(kid, f, **dict(SEAT, head=(0, 0.5, 0.1))); snap(owen, f, **dict(SEAT, head=(0, -0.45, 0)))
    kid.expr(f, 'sad'); owen.expr(f, 'smirk')
    kid.talk(F(27.3), F(28.9), 'sad')
    # N: kitchen at night, asking Mom
    f = s0('N')
    setworld(S, f, True)
    stand(kid, f, KX - 1.8, 3.5, 1.19); stand(mom, f, KX + 1.2, 3.8, -1.19)
    kid.expr(f, 'neutral'); mom.expr(f, 'smile')
    sh(f, s1('N'), (KX - 0.3, -3.3, 3.7), (KX - 0.3, 3.6, 2.6), (KX - 0.3, -2.6, 3.6), (KX - 0.3, 3.6, 2.65), 28)
    kid.talk(F(30.3), F(32.2), 'neutral')
    mom.pose(F(31.4), head=(0, 0, 0.15))
    # O: never heard of him (mom close)
    f = s0('O')
    sh(f, s1('O'), (KX - 0.4, 0.5, 3.6), (KX + 1.1, 3.8, 3.35), (KX - 0.3, 0.8, 3.58), (KX + 1.1, 3.8, 3.35), 38)
    snap(mom, f); mom.expr(f, 'neutral')
    for i, tt_ in enumerate((32.9, 33.2, 33.5, 33.8)):
        mom.pose(F(tt_), head=(0, 0.25 if i % 2 else -0.25, 0))
    mom.pose(F(34.0) - 1, head=(0, 0, 0))
    mom.talk(F(32.55), F(33.95), 'neutral')
    # P: smiled... guess what I'm making (push in)
    f = s0('P')
    sh(f, s1('P'), (KX - 0.2, 0.6, 3.55), (KX + 1.15, 3.8, 3.35), (KX + 0.15, 1.5, 3.48), (KX + 1.15, 3.8, 3.37), 40)
    snap(mom, f); mom.expr(f, 'smile')
    mom.talk(F(35.0), F(36.9), 'happy'); mom.pose(F(35.4), head=(0, 0, 0.18)); mom.pose(F(36.6), arm_l=(0.9, 0.2), arm_r=(0.9, 0.2))
    # Q: Meatloaf. (kid shock)
    f = s0('Q')
    sh(f, s1('Q'), (KX - 0.15, 1.3, 3.05), (KX - 1.8, 3.5, 2.95), (KX - 0.25, 1.5, 3.0), (KX - 1.8, 3.5, 2.95), 42)
    snap(kid, f, arm_l=(0.5, 0.2), arm_r=(0.5, 0.2)); kid.expr(f, 'shock')
    # R: Thursday, following Owen down the hall
    f = s0('R')
    setworld(S, f, False)
    stand(owen, f, HX - 4.0, 3.0, 0.0); stand(kid, f, HX - 6.2, 2.4, 0.0)
    owen.expr(f, 'neutral'); kid.expr(f, 'neutral')
    sh(f, s1('R'), (HX - 4.0, -4.6, 4.2), (HX - 3.6, 3.4, 2.3), (HX - 1.4, -4.2, 4.1), (HX - 0.9, 3.4, 2.3), 22)
    fe = s1('R')
    go(owen, [(f, HX - 4.0, 3.0), (fe, HX + 1.0, 3.6)])
    go(kid, [(f, HX - 6.2, 2.4), (fe, HX - 2.6, 2.6)], step=10)
    kid.expr(F(38.8), 'smirk')
    # S: he went straight into the janitor's closet (behind the kid)
    f = s0('S')
    stand(kid, f, HX - 0.6, 1.8, PI - 0.5); kid.expr(f, 'neutral')
    stand(owen, f, HX + 6.0, 3.4, 0.0)
    sh(f, s1('S'), (HX + 0.7, -1.7, 4.4), (HX + 3.9, 5.3, 2.0), (HX + 0.9, -1.3, 4.3), (HX + 3.9, 5.3, 2.0), 30)
    go(owen, [(f, HX + 6.0, 3.4), (F(40.9), HX + 4.9, 5.1)])
    snap(owen, F(40.9) + 3, arm_l=(1.3, 0.1)); owen.place(F(40.9) + 3, face_dir=PI)
    door_key(F(40.95), 0.0); door_key(F(41.35), -1.6)
    go(owen, [(F(41.45), HX + 4.9, 5.1), (F(41.85), HX + 3.55, 5.95)])
    owen.hide(F(41.85), True)
    door_key(F(42.0), -1.6); door_key(F(42.35), 0.0)
    # T: I opened the door
    f = s0('T')
    stand(kid, f, HX + 4.9, 5.1, PI, arm_l=(1.3, 0.1)); kid.expr(f, 'scared')
    sh(f, s1('T'), (HX + 6.6, 1.4, 4.0), (HX + 3.9, 5.8, 2.6), (HX + 6.4, 1.7, 3.95), (HX + 3.9, 5.8, 2.6), 26)
    door_key(F(42.75), 0.0); door_key(F(43.3), -1.6)
    # U: he was gone, a calendar on the wall (closet)
    f = s0('U')
    setworld(S, f, True)
    sh(f, s1('U'), (QX, -2.9, 3.4), (QX, 3.4, 2.9), (QX, -0.2, 3.4), (QX, 3.4, 3.35), 24, 30)
    # V: every day crossed out (pan across the calendar)
    f = s0('V')
    sh(f, s1('V'), (QX - 0.45, 2.35, 3.48), (QX - 0.45, 3.4, 3.42), (QX + 0.15, 2.35, 3.34), (QX + 0.15, 3.4, 3.28), 40)
    # W: next Friday, my birthday (push into the circle)
    f = s0('W')
    sh(f, s1('W'), (QX + 0.27, 2.0, 3.2), (QX + 0.27, 3.4, 3.19), (QX + 0.27, 2.55, 3.19), (QX + 0.27, 3.4, 3.18), 40)
    # X: Friday, Owen sits down
    f = s0('X')
    setworld(S, f, False)
    sit(kid, f, -1.05); kid.expr(f, 'neutral')
    owen.hide(f, False); visg([S['cap']], f, True); visg([S['hcap']], f, False); stand(owen, f, 1.05, 1.5, 0.0); owen.expr(f, 'neutral')
    visg([S['loaf']], f, False)
    keyloc(bb, f - 1, (-2.1, -1.0, TZ + 0.21)); keyloc(br, f - 1, (2.1, -1.0, TZ + 0.21))
    keyloc(bb, f, (1.05, -1.25, TZ + 0.21)); keyloc(br, f, (-2.1, -1.0, TZ + 0.21))
    sh(f, s1('X'), (0.6, -4.5, 2.75), (0.3, 0.5, 2.35), (0.5, -4.1, 2.75), (0.3, 0.5, 2.4), 30)
    t = F(51.45)
    owen._key_state(t, owen.state); owen.state = [1.05, 0.5, SEAT_Z, 0.0, 0.0]; owen._key_state(t + 6, owen.state)
    owen.pose(t + 6, **SEAT)
    kid.pose(F(51.0), head=(0, 0.45, 0))
    # Y: pushed his lunch box over (table close)
    f = s0('Y')
    sh(f, s1('Y'), (0.0, -2.9, 3.5), (0.0, -0.8, 1.95), (0.0, -2.6, 3.4), (0.0, -0.8, 1.95), 34)
    snap(owen, f, **SEAT); snap(kid, f, **dict(SEAT, head=(0.2, 0.3, 0)))
    t = F(52.25)
    owen.pose(t, arm_l=(1.35, -0.3)); keyloc(bb, t, (1.05, -1.25, TZ + 0.21)); keyloc(bb, t + 14, (-0.05, -1.15, TZ + 0.21))
    owen.pose(t + 16, arm_l=SEAT['arm_l'])
    owen.pose(F(53.9), head=(0, -0.2, 0)); owen.pose(F(54.15), head=(0, 0.2, 0)); owen.pose(F(54.4), head=(0, -0.2, 0)); owen.pose(F(54.7), head=(0, 0, 0))
    # Z: birthday cake with ten candles
    f = s0('Z')
    visg([S['cake']], f, True)
    sh(f, s1('Z'), (-1.0, -1.95, 2.8), (-1.05, -0.55, 2.0), (-1.0, -1.65, 2.65), (-1.05, -0.55, 2.0), 40)
    # AA: who are you? (kid close, turned to Owen)
    f = s0('AA')
    sh(f, s1('AA'), (-0.15, -1.95, 2.9), (-1.05, 0.3, 2.62), (-0.2, -1.75, 2.88), (-1.05, 0.3, 2.62), 40)
    snap(kid, f, **dict(SEAT, head=(0, 0.5, 0))); kid.expr(f, 'scared'); kid.talk(F(58.45), F(59.55), 'scared')
    # AB: he took off his cap
    f = s0('AB')
    sh(f, s1('AB'), (0.55, -1.95, 2.95), (1.05, 0.3, 2.8), (0.6, -1.75, 2.93), (1.05, 0.3, 2.8), 38)
    snap(owen, f, **dict(SEAT, head=(0, -0.2, 0))); owen.expr(f, 'neutral')
    owen.pose(F(59.85), arm_r=(2.9, -0.25))
    tc = F(60.3)
    visg([S['cap']], tc, False); visg([S['hcap']], tc, True)
    owen.pose(F(60.6), arm_r=(0.3, 0.12))
    # AC: he had my face, my red hair (push in)
    f = s0('AC')
    sh(f, s1('AC'), (0.9, -1.7, 2.85), (1.05, 0.3, 2.75), (0.95, -1.25, 2.8), (1.05, 0.3, 2.75), 42)
    snap(owen, f, **dict(SEAT, arm_r=(0.3, 0.12))); owen.expr(f, 'neutral')
    owen.pose(F(62.0), head=(0.1, 0, 0)); owen.pose(F(62.3), head=(0, 0, 0))
    # AD: he was me, one week older (symmetric two-shot)
    f = s0('AD')
    sh(f, s1('AD'), (0.0, -3.6, 3.5), (0.0, 0.3, 2.6), (0.0, -3.3, 3.45), (0.0, 0.3, 2.62), 23)
    snap(owen, f, **dict(SEAT, arm_r=(0.3, 0.12))); snap(kid, f, **SEAT)
    kid.expr(f, 'neutral'); owen.expr(f, 'neutral')
    kid.expr(F(62.9), 'shock'); owen.expr(F(63.6), 'smirk')
    # AE: he leaned in and whispered (side angle)
    f = s0('AE')
    sh(f, s1('AE'), (-2.9, -2.4, 3.1), (0.0, 0.4, 2.6), (-2.6, -2.1, 3.05), (0.0, 0.4, 2.6), 34)
    snap(owen, f, **dict(SEAT, arm_r=(0.3, 0.12))); snap(kid, f, **SEAT); kid.expr(f, 'shock'); owen.expr(f, 'neutral')
    t = F(64.8)
    owen.pose(t, torso=(0.2, -0.35), head=(0, -0.45, 0)); kid.pose(F(65.2), head=(0, 0.35, 0)); kid.expr(F(65.4), 'scared')
    owen.talk(F(65.85), F(66.65), 'neutral')
    # AF: don't eat the birthday meatloaf (Owen close)
    f = s0('AF')
    sh(f, s1('AF'), (-0.7, -1.5, 3.0), (0.85, 0.35, 2.7), (-0.6, -1.35, 2.97), (0.85, 0.35, 2.7), 32)
    owen.talk(F(66.75), F(68.3), 'neutral')
    # AG: back into the closet, the door clicked shut
    f = s0('AG')
    setworld(S, f, False)
    door_key(f - 1, -1.6); door_key(f, 0.0)
    owen.hide(f, False); visg([S['cap']], f, False); visg([S['hcap']], f, True); stand(owen, f, HX + 1.6, 2.2, 0.0, arm_r=(0.3, 0.12)); owen.expr(f, 'neutral')
    stand(kid, f, HX - 2.0, 1.2, PI - 0.6); kid.expr(f, 'scared')
    sh(f, s1('AG'), (HX - 3.6, -2.4, 4.1), (HX + 1.8, 4.6, 2.3), (HX - 3.3, -2.0, 4.0), (HX + 2.0, 4.6, 2.3), 26)
    go(owen, [(f, HX + 1.6, 2.2), (F(69.4), HX + 4.9, 5.1)])
    door_key(F(69.45), 0.0); door_key(F(69.85), -1.6)
    go(owen, [(F(69.9), HX + 4.9, 5.1), (F(70.3), HX + 3.55, 5.95)])
    owen.hide(F(70.3), True)
    door_key(F(70.6), -1.6); door_key(F(70.95), 0.0)
    # AH: a week later, my birthday (kitchen, decorations)
    f = s0('AH')
    setworld(S, f, True)
    visg(S['deco'] + [S['loaf2']], f, True)
    stand(kid, f, KX - 1.6, 3.6, 0.3); kid.expr(f, 'neutral')
    stand(mom, f, KX + 2.2, 5.5, 0.0); mom.expr(f, 'happy')
    sh(f, s1('AH'), (KX - 0.6, -3.0, 3.8), (KX - 0.6, 3.8, 2.9), (KX - 0.7, -2.2, 3.65), (KX - 0.7, 3.8, 2.95), 28)
    kid.expr(F(73.5), 'sad')
    # AI: Mom calls me down for dinner
    f = s0('AI')
    sh(f, s1('AI'), (KX + 1.6, 1.4, 3.6), (KX + 2.2, 5.5, 3.25), (KX + 1.7, 1.9, 3.55), (KX + 2.2, 5.5, 3.27), 34)
    snap(mom, f, arm_r=(2.0, -0.35)); mom.expr(f, 'happy'); mom.talk(F(74.35), F(76.3), 'happy')
    # AJ: it smells like... (kid close)
    f = s0('AJ')
    sh(f, s1('AJ'), (KX - 0.85, 1.25, 3.05), (KX - 1.6, 3.6, 2.93), (KX - 0.9, 1.45, 3.02), (KX - 1.6, 3.6, 2.93), 42)
    snap(kid, f); kid.expr(f, 'closed'); kid.pose(F(76.8), head=(-0.15, 0, 0))
    kid.expr(F(77.35), 'shock'); kid.pose(F(77.35), head=(0.05, 0, 0), arm_l=(0.5, 0.2), arm_r=(0.5, 0.2))
    # AK: the meatloaf with the note
    f = s0('AK')
    sh(f, NF, (KX - 1.4, 0.55, 2.95), (KX - 1.4, 1.95, 2.0), (KX - 1.4, 0.95, 2.65), (KX - 1.4, 1.95, 2.02), 40)
    finalize()


if __name__ == '__main__':
    S = build(); stage(S)
    mode = sys.argv[1] if len(sys.argv) > 1 else 'still'
    if mode == 'render':
        bpy.context.scene.render.use_overwrite = False
        bpy.context.scene.render.use_placeholder = True
        render(os.path.join(HERE, 'frames'), int(sys.argv[2]), int(sys.argv[3]))
    elif mode == 'still':
        out = os.path.join(HERE, 'stills'); os.makedirs(out, exist_ok=True)
        for f in [int(x) for x in sys.argv[2].split(',')]:
            bpy.context.scene.frame_set(f)
            bpy.context.scene.render.filepath = os.path.join(out, f's_{f:04d}.png')
            bpy.ops.render.render(write_still=True)
    elif mode == 'cuts':
        print(json.dumps({k: s0(k) for k, _ in CUTS}))
