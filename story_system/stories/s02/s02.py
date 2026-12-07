"""Story 2: The Extra Step (66 s). Blocky 3D, Cycles. Run: python3 s02.py render F0 F1 | still F,F,..."""
import json, math, os, sys
sys.path.insert(0, '/home/claude/stories/kit')
from kit import *

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
DUR = TM['duration']
NF = int(math.ceil(DUR * FPS))


def wt(word, n=0):
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.,?!:').lower() == word.lower():
                if k == n:
                    return w['s']
                k += 1
    raise KeyError(word)


def LS(i):
    return TM['lines'][i]['s']


def F(t):
    return int(round(t * FPS)) + 1


PI = math.pi
X0 = 40.0          # stair hall center x
T, R = 0.75, 0.42  # tread run, riser height
NS = 13
H = NS * R         # landing height
YL = NS * T        # landing starts at this y
YB = 14.6          # landing back wall (door wall)


def sp(k, dx=0.0):
    """Standing spot on step k (0 = hall floor, 14 = landing)."""
    if k <= 0:
        return (X0 + dx, -1.0, 0.0)
    if k > NS:
        return (X0 + dx, YL + 0.8, H)
    return (X0 + dx, (k - 0.5) * T, k * R)


def build():
    sc = new_scene(NF, samples=4)
    bg = world('#1e2540', 0.3)
    # ---------------- bedroom (origin)
    room(10, 9, 7.5, wall_tex=tex_polka('wall_teal', '#7cc6c0', '#a6dcd6', 8, 0.14), floor_tex=tex_planks('floor_s02', '#b98658'))
    fl = bpy.data.objects['floor']; fmat = fl.data.materials[0]
    bpy.data.objects.remove(fl, do_unlink=True)
    # floor with a hole next to the bed (x 0.6..2.2, y 3.3..5.9)
    for nm, x0, x1, y0, y1 in (('fl_s', -9, 9, -11.5, 3.3), ('fl_n', -9, 9, 5.9, 7.5), ('fl_w', -9, 0.6, 3.3, 5.9), ('fl_e', 2.2, 9, 3.3, 5.9)):
        box(nm, (x1 - x0, y1 - y0, 0.2), (0, 0, 0), fmat, 0, origin=((x0 + x1) / 2, (y0 + y1) / 2, -0.1))
    patch = box('fl_patch', (1.7, 2.7, 0.2), (0, 0, 0), fmat, 0, origin=(1.4, 4.6, -0.097))
    pit = mat('#1c1616', 0.95)
    box('pit_s', (1.8, 0.1, 4.38), (1.4, 3.25, -2.21), pit, 0)
    box('pit_w', (0.1, 3.8, 4.38), (0.55, 5.1, -2.21), pit, 0)
    box('pit_e', (0.1, 3.8, 4.38), (2.25, 5.1, -2.21), pit, 0)
    box('pit_n', (1.8, 0.1, 4.38), (1.4, 7.0, -2.21), pit, 0)
    box('pit_b', (1.8, 3.8, 0.1), (1.4, 5.1, -4.4), mat('#050404', 1.0), 0)
    tread = mat('#a8713f', 0.55, tex_planks('tread', '#a8713f', 4, 5), scale=0.5)
    for k in range(1, 6):
        box('pit_step%d' % k, (1.55, 0.44, 0.14), (1.4, 3.3 + (k - 0.5) * 0.42, -k * 0.42 - 0.07), tread, 0.02)
    em = mat('#ffffff', 0.3, emit=12.0, key=('eyes',))
    eyes = [sphere('pit_eye', 0.06, (x, 6.3, -3.0), em, scale=(1.0, 0.5, 0.7)) for x in (1.28, 1.52)]
    bed(3.7, 5.0, 0.0, col='#f0b84a')
    bd_door, bd_hinge = door(-3.3, 7.24, 0.0, col='#f1e4cf')
    win, win_glass = window(1.6, 7.33, 4.3, w=2.4, h=2.0, sky='#cfeaff', emit=2.2)
    lamp_e, lamp_l = lamp(-4.2, 6.0, 0, power=0)
    box('nightstand', (1.0, 0.9, 1.1), (5.9 - 1.3, 6.6, 0.55), mat('#e9e3d6', 0.6), 0.06)
    box('rug', (3.0, 2.2, 0.04), (-1.4, 2.4, 0.02), mat('#e88a7a', 0.9, tex_stripes('rug2', '#e88a7a', '#f0a898', 6, False), scale=0.6), 0.02)
    strip = plane('door_strip', 1.5, 0.07, (-3.3, 7.06, 0.05), mat('#ffd58a', 0.5, emit=8.0, key=('strip',)))
    feet = [box('door_feet', (0.36, 0.04, 0.09), (x, 7.04, 0.05), mat('#050405', 1.0), 0) for x in (-3.62, -2.98)]
    # ---------------- stair hall (x = X0)
    wall = mat('#9fb88c', 0.8, tex_stripes('wall_sage', '#9fb88c', '#b2c8a0', 12), scale=0.3)
    riser = mat('#efe6d6', 0.6)
    W = 3.0
    for k in range(1, NS + 1):
        box('st_block%d' % k, (W, T, k * R), (X0, (k - 0.5) * T, k * R / 2), riser, 0.01)
        box('st_tread%d' % k, (W + 0.04, T + 0.08, 0.08), (X0, (k - 0.5) * T - 0.04, k * R + 0.02), tread, 0.02)
    hfloor = mat('#8a5a36', 0.6, tex_planks('hall_floor', '#8a5a36', 6, 7), scale=0.3)
    box('hall_floor', (8.0, 8.0, 0.2), (X0 + 2.2, -3.5, -0.1), hfloor, 0)
    box('hall_floor2', (4.5, 10.0, 0.2), (X0 + 3.75, 4.75, -0.1), hfloor, 0)
    box('landing', (7.9, YB - YL, 0.3), (X0 + 2.2, (YL + YB) / 2, H - 0.15), hfloor, 0)
    box('st_wall_l', (0.2, 23.0, 12.0), (X0 - 1.6, 3.6, 6.0), wall, 0)
    box('st_wall_r', (0.2, 23.0, 12.0), (X0 + 6.1, 3.6, 6.0), wall, 0)
    box('st_wall_f', (8.0, 0.2, 12.0), (X0 + 2.25, -7.5, 6.0), wall, 0)
    box('st_ceiling', (8.0, 23.0, 0.2), (X0 + 2.25, 3.6, 11.5), mat('#f4f1ea', 0.9), 0)
    # back wall with a door opening at (X0, YB), z H..H+3.4
    dw, dh = 1.7, 3.4
    box('st_wall_b1', (X0 - dw / 2 - (X0 - 1.7), 0.2, 12.0), ((X0 - 1.7 + X0 - dw / 2) / 2, YB + 0.1, 6.0), wall, 0)
    box('st_wall_b2', (X0 + 6.2 - (X0 + dw / 2), 0.2, 12.0), ((X0 + dw / 2 + X0 + 6.2) / 2, YB + 0.1, 6.0), wall, 0)
    box('st_wall_b3', (dw, 0.2, H), (X0, YB + 0.1, H / 2), wall, 0)
    box('st_wall_b4', (dw, 0.2, 12 - H - dh), (X0, YB + 0.1, (H + dh + 12) / 2), wall, 0)
    box('st_dark', (2.4, 0.1, 4.0), (X0, YB + 0.9, H + 2.0), mat('#040406', 1.0), 0)
    st_door, st_hinge = door(X0, YB, 0.0, col='#7fa6d9', w=dw, h=dh)
    st_door.location.z = H
    # banister on the open side
    wood = mat('#6b4428', 0.5)
    for k in range(1, NS + 1):
        box('post', (0.12, 0.12, 2.0), (X0 + 1.4, (k - 0.5) * T, k * R + 1.0), mat('#f6f1e7', 0.5), 0.02)
    ang = math.atan2(R, T)
    rail = box('rail', (0.18, math.hypot(NS * T, NS * R) + 0.4, 0.14), (X0 + 1.4, NS * T / 2, NS * R / 2 + 2.05), wood, 0.03)
    rail.rotation_euler = (ang, 0, 0)
    box('newel', (0.3, 0.3, 2.6), (X0 + 1.4, -0.2, 1.3), wood, 0.04)
    for i in range(7):
        box('lpost', (0.12, 0.12, 2.0), (X0 + 1.7 + i * 0.7, YL + 0.06, H + 1.0), mat('#f6f1e7', 0.5), 0.02)
    box('lrail', (4.6, 0.18, 0.14), (X0 + 3.8, YL + 0.06, H + 2.05), wood, 0.03)
    # pictures on the left wall, a sconce, a hall window, a rug, a plant
    for i, (yy, zz, c) in enumerate([(1.5, 3.6, '#e07a5f'), (4.2, 5.0, '#81b29a'), (7.0, 6.3, '#f2cc8f')]):
        box('frame%d' % i, (0.08, 1.0, 1.2), (X0 - 1.46, yy, zz), mat('#3d2b1f', 0.5), 0.03)
        box('pic%d' % i, (0.04, 0.8, 1.0), (X0 - 1.41, yy, zz), mat(c, 0.7), 0.0)
    box('sconce', (0.16, 0.4, 0.5), (X0 - 1.45, 12.2, H + 3.2), mat('#ffd58a', 0.4, emit=4.0, key=('sconce',)), 0.04)
    hw, hw_glass = window(X0 - 1.48, -3.0, 4.2, w=2.0, h=2.4, sky='#9fb6ff', emit=0.6, rot=-PI / 2)
    box('hall_rug', (2.4, 3.0, 0.04), (X0 + 0.2, -3.2, 0.02), mat('#5b7bd6', 0.9, tex_stripes('rug3', '#5b7bd6', '#7a95e0', 6, False), scale=0.6), 0.02)
    cyl('pot', 0.4, 0.8, (X0 + 4.8, -5.5, 0.4), mat('#c46b4a', 0.6))
    sphere('plant', 0.75, (X0 + 4.8, -5.5, 1.4), mat('#4f9a5a', 0.8))
    # ---------------- characters
    kid = Char('kid', *sp(0)[:2], PI, skin='#c98e62', shirt='#f2b84b', pants='#5b6fd0', hair='curly', hair_col='#2d1f17')
    dad = Char('dad', X0 + 3, -4, 0.0, skin='#c98e62', shirt='#4f8f6a', pants='#3d3a52', hair='short', hair_col='#2d1f17', glasses=True, kid=False)
    thing = Char('thing', X0, -1.2, PI, skin='#0b0b10', shirt='#0b0b10', pants='#0b0b10', hair='none', hair_col='#0b0b10',
                 shoes='#0b0b10', eye='#050507', exprs=['neutral', 'creepy'], blush=False, kid=False, scale=1.05)
    for e, o in thing.faces.items():
        m = o.data.materials[0]; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        img = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
        nt.links.new(img.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 5.0
    # ---------------- lights
    sun_o, sun_l = sun(0.0, (0.95, 0.12, -0.55), '#fff1dc', 0.15)
    pl = bpy.data.lights.new('sconce_l', 'POINT'); pl.energy = 200; pl.color = hexcol('#ffcf8a')[:3]; pl.shadow_soft_size = 0.4
    po = bpy.data.objects.new('sconce_l', pl); sc.collection.objects.link(po); po.location = (X0 - 1.1, 12.2, H + 3.0)
    stf_o, stf = area((X0 + 5.0, 3.0, 10.0), 200, 6, '#aebfff', (X0, 6, 3))
    stl_o, stl = area((X0 + 4.5, -6.0, 6.0), 40, 5, '#fff3e0', (X0, -1, 1))
    stk_o, stk = area((X0 + 2.0, 11.5, 10.5), 80, 3, '#ffdca8', (X0, 10.5, H + 2))
    bdk_o, bdk = area((-2.5, -4.5, 7.5), 520, 7, '#fff6ea', (0, 3, 1.5))
    bdf_o, bdf = area((4.5, -2.0, 4.0), 160, 5, '#dfe9ff', (0, 3, 2))
    cam = Camera(32)
    cam.data.lens = 32; cam.data.keyframe_insert('lens', frame=1)

    def emit_inputs(o):
        b = o.data.materials[0].node_tree.nodes['Principled BSDF']
        return (b.inputs['Emission Color'], b.inputs['Emission Strength'])
    return dict(sc=sc, bg=bg, kid=kid, dad=dad, thing=thing, cam=cam, patch=patch, eyes=eyes, strip=strip, feet=feet,
                bd_hinge=bd_hinge, st_hinge=st_hinge, sun=sun_l, sconce=pl, stf=stf, stl=stl, stk=stk, bdk=bdk, bdf=bdf, lamp=lamp_l,
                bdwin=emit_inputs(win_glass), stwin=emit_inputs(hw_glass), stripin=emit_inputs(strip))


def vis(o, f, on):
    o.hide_render = not on; o.keyframe_insert('hide_render', frame=f)


MODES = {
    #          world col, str, sun, sconce, stfill(col), stlow, stkey, bdkey(col), bdfill, lamp, bdwin(col,e), stwin(col,e), strip
    'eve':     ('#1e2540', 0.30, 0.0, 260, (240, '#aebfff'), 150, 120, (60, '#9fb6ff'), 30, 0, ('#24346a', 0.9), ('#3a4f9a', 0.8), 0),
    'night':   ('#10162c', 0.14, 0.0, 130, (190, '#7f95ff'), 20, 60, (260, '#9fb6ff'), 110, 12, ('#24346a', 0.9), ('#24346a', 0.6), 7),
    'dad':     ('#2b2f45', 0.40, 0.0, 380, (360, '#ffe2c0'), 160, 160, (60, '#9fb6ff'), 30, 0, ('#24346a', 0.9), ('#3a4f9a', 0.8), 0),
    'morning': ('#ffe6c8', 0.90, 3.4, 0, (620, '#fff3e0'), 380, 200, (560, '#fff6ea'), 170, 0, ('#ffe9c2', 1.4), ('#ffe9c2', 2.4), 0),
}


def lights(S, f, mode):
    wc, ws, se, sce, (sfe, sfc), sle, ske, (bke, bkc), bfe, le, (bwc, bwe), (swc, swe), stre = MODES[mode]
    lds = (S['sun'], S['sconce'], S['stf'], S['stl'], S['stk'], S['bdk'], S['bdf'], S['lamp'])
    ins = list(S['bdwin']) + list(S['stwin']) + [S['stripin'][1], S['bg'].inputs[0], S['bg'].inputs[1]]
    if f > 1:
        for ld in lds:
            ld.keyframe_insert('energy', frame=f - 1); ld.keyframe_insert('color', frame=f - 1)
        for inp in ins:
            inp.keyframe_insert('default_value', frame=f - 1)
    key_world(f, wc, ws)
    key_light(S['sun'], f, se); key_light(S['sconce'], f, sce); key_light(S['stf'], f, sfe, sfc)
    key_light(S['stl'], f, sle); key_light(S['stk'], f, ske); key_light(S['bdk'], f, bke, bkc)
    key_light(S['bdf'], f, bfe); key_light(S['lamp'], f, le)
    for (ci, ei), c, e in ((S['bdwin'], bwc, bwe), (S['stwin'], swc, swe)):
        ci.default_value = hexcol(c); ci.keyframe_insert('default_value', frame=f)
        ei.default_value = e; ei.keyframe_insert('default_value', frame=f)
    S['stripin'][1].default_value = stre; S['stripin'][1].keyframe_insert('default_value', frame=f)


def go(c, pts, face=None, run=False, step=8, amp=0.5):
    """Walk through waypoints [(frame, (x, y, z)), ...] with leg swing; keys x, y and z at every waypoint."""
    f0 = pts[0][0]
    if c.last_root < f0 - 1:
        c._key_state(f0 - 1, c.state)
    for i, (f, (x, y, z)) in enumerate(pts):
        if face is not None:
            fd = face
        else:
            j = min(i + 1, len(pts) - 1); k = j - 1 if j == i else i
            (xa, ya, _), (xb, yb, _) = pts[k][1], pts[j][1]
            fd = math.atan2(-(xb - xa), (yb - ya)) + PI
        c._key_state(f, [x, y, z, 0.0, fd])
        c.state = [x, y, z, 0.0, fd]
    f1 = pts[-1][0]
    a = amp * (1.6 if run else 1.0)
    f = f0; ph = 0
    while f <= f1:
        s = math.sin(ph)
        c.pose(f, arm_l=(-a * s * 0.9, 0.06), arm_r=(a * s * 0.9, 0.06), leg_l=a * s, leg_r=-a * s, torso=((0.18 if run else 0.04), 0))
        f += step // 2; ph += PI / 2
    c.pose(f1 + 2, arm_l=(0, 0.06), arm_r=(0, 0.06), leg_l=0, leg_r=0, torso=(0, 0))


def climb(c, steps_times, dx=0.0, face=None, run=False):
    go(c, [(F(t), sp(k, dx)) for k, t in steps_times], face=face, run=run, step=6)


def stage(S):
    kid, dad, thing, cam = S['kid'], S['dad'], S['thing'], S['cam']
    lights(S, 1, 'eve')
    vis(S['patch'], 1, True); vis(S['strip'], 1, True)
    for o in S['eyes'] + S['feet']:
        vis(o, 1, False)
    for hg in (S['bd_hinge'], S['st_hinge']):
        hg.rotation_euler = (0, 0, 0); hg.keyframe_insert('rotation_euler', frame=1)
    thing.expr(1, 'creepy')
    dad.hide(1, True); thing.hide(1, True); kid.hide(1, False)
    for c in (kid, dad, thing):
        c.rest(1)

    def door_anim(hg, f_open, f_open_end, f_close=None, f_close_end=None, amt=-1.6):
        hg.rotation_euler = (0, 0, 0); hg.keyframe_insert('rotation_euler', frame=f_open)
        hg.rotation_euler = (0, 0, amt); hg.keyframe_insert('rotation_euler', frame=f_open_end)
        if f_close:
            hg.keyframe_insert('rotation_euler', frame=f_close)
            hg.rotation_euler = (0, 0, 0); hg.keyframe_insert('rotation_euler', frame=f_close_end)

    # cut times
    c = {}
    c['B1'] = LS(1) - 0.25
    c['B2'] = wt('three') + 0.35
    c['C'] = LS(2) - 0.25
    c['D'] = LS(3) - 0.2
    c['E1'] = LS(4) - 0.2
    c['E2'] = wt('thirteen', 2) - 0.2
    c['F'] = LS(5) - 0.2
    c['G1'] = LS(6) - 0.15
    c['G2'] = wt('something') - 0.15
    c['H'] = LS(7) - 0.2
    c['I'] = LS(8) - 0.2
    c['J1'] = LS(9) - 0.2
    c['J2'] = wt('thirteen', 3) - 0.2
    c['K'] = LS(10) - 0.15
    c['L1'] = LS(11) - 0.2
    c['L2'] = wt('someone') - 0.15
    c['M'] = LS(12) - 0.2
    c['N'] = LS(13) - 0.2
    c['O'] = LS(14) - 0.25
    c['P'] = LS(15) - 0.25
    c['Q'] = LS(16) - 0.2
    c['R1'] = LS(17) - 0.2
    c['R2'] = wt('going') - 0.15
    c['S'] = LS(18) - 0.25
    S['cuts'] = c

    def s0(k):
        return F(c[k]) + 1

    # A: hook, the staircase at night, kid at the bottom looking up (0 - B1)
    cam.shot(1, F(c['B1']), (X0 + 1.9, -6.6, 3.4), (X0 + 0.1, 5.0, 3.9), (X0 + 1.7, -5.7, 3.4), (X0 + 0.1, 5.0, 4.1), 30)
    kid.place(1, *sp(0)[:2], PI)
    kid.pose(F(1.0), head=(-0.25, 0, 0))
    # B1: one, two, three (side view)
    f = s0('B1'); kid.pose(f, head=(0, 0, 0))
    cam.shot(f, F(c['B2']), (X0 + 5.6, -2.2, 3.0), (X0, 1.0, 2.6), (X0 + 5.6, 0.6, 4.0), (X0, 2.8, 3.6), 32)
    climb(kid, [(0, wt('one') - 0.2), (1, wt('one')), (2, wt('two')), (3, wt('three')), (4, wt('three') + 0.35)])
    kid.talk(F(wt('one')), F(wt('three') + 0.3), 'smile')
    # B2: up to thirteen, into my room (from the right, over the banister)
    f = s0('B2')
    kid.place(f, *sp(8)[:2], PI, z=sp(8)[2])
    cam.shot(f, F(c['C']), (X0 + 5.2, 6.0, H + 2.4), (X0, 11.5, H + 1.6), (X0 + 5.0, 7.0, H + 2.3), (X0, 12.0, H + 1.6), 30)
    tt0 = c['B2'] + 0.05; tt1 = wt('thirteen', 1)
    pts = [(k, tt0 + (k - 8) * (tt1 - tt0) / 5) for k in range(8, 14)]
    climb(kid, pts)
    go(kid, [(F(tt1) + 1, sp(13)), (F(tt1) + 6, (X0, YL + 0.6, H)), (F(wt('safe')) + 4, (X0 + 0.3, YB - 0.5, H))], step=8)
    kid.expr(F(wt('then')), 'happy')
    door_anim(S['st_hinge'], F(wt('safe')) - 8, F(wt('safe')) + 2, F(wt('room')) + 2, F(wt('room')) + 9)
    kid.hide(F(wt('room')), True)
    # C: Monday, at the top, fourteen? (close, from the stairs)
    f = s0('C')
    kid.hide(f, False); kid.place(f, X0, YL + 0.75, 0.0, z=H); kid.rest(f); kid.expr(f, 'neutral')
    cam.shot(f, F(c['D']), (X0 + 0.7, YL - 2.9, H + 2.6), (X0, YL + 0.75, H + 2.85), (X0 + 0.6, YL - 2.4, H + 2.7), (X0, YL + 0.75, H + 2.9), 36)
    kid.talk(F(wt('counted')), F(wt('fourteen')), 'neutral')
    kid.expr(F(wt('fourteen')) + 2, 'shock')
    kid.pose(F(wt('fourteen')), head=(0.0, 0, 0.12), arm_l=(0.5, 0.2), arm_r=(0.5, 0.2))
    # D: looking back down, every step the same (over the shoulder)
    f = s0('D')
    kid.place(f, X0 + 0.6, YL + 0.75, 0.0, z=H); kid.rest(f); kid.expr(f, 'scared')
    cam.shot(f, F(c['E1']), (X0 - 0.8, YL + 3.6, H + 4.9), (X0 + 0.1, 0.0, 0.8), (X0 - 0.7, YL + 3.2, H + 4.7), (X0 + 0.1, 0.0, 0.6), 32)
    kid.pose(F(wt('every', 1)), head=(0.1, 0.25, 0)); kid.pose(F(wt('same')), head=(0.1, -0.2, 0))
    # E1: went down again (side view, quick steps)
    f = s0('E1')
    kid.rest(f); kid.expr(f, 'neutral')
    cam.shot(f, F(c['E2']), (X0 + 5.6, 8.0, 7.6), (X0, 7.0, 5.0), (X0 + 5.6, 0.4, 3.4), (X0, 0.0, 2.2), 30)
    t0 = c['E1'] + 0.1; t1 = c['E2'] - 0.25
    pts = [(sp(NS + 1), t0)] + [(sp(k), t0 + (NS + 1 - k) * (t1 - t0) / (NS + 1)) for k in range(NS, -1, -1)]
    go(kid, [(F(t), p) for p, t in pts], face=0.0, step=4)
    # E2: thirteen, just sleepy (front, at the bottom)
    f = s0('E2')
    kid.place(f, X0, -1.4, 0.0, z=0.0); kid.rest(f)
    cam.shot(f, F(c['F']), (X0 + 0.9, -5.6, 3.1), (X0, -1.4, 2.7), (X0 + 0.8, -5.2, 3.05), (X0, -1.4, 2.7), 36)
    kid.talk(F(wt('thirteen', 2)), F(wt('thirteen', 2) + 0.45), 'neutral')
    kid.expr(F(wt('figured')), 'smile')
    kid.expr(F(wt('sleepy')) - 2, 'closed'); kid.pose(F(wt('sleepy')) - 2, arm_r=(2.3, -0.35), head=(-0.15, 0, 0.1))
    kid.pose(F(c['F']) - 2, arm_r=(0, 0.06), head=(0, 0, 0))
    # F: Tuesday night, fifteen (from the landing, kid climbing towards camera)
    f = s0('F')
    lights(S, f, 'night')
    kid.place(f, *sp(8)[:2], PI, z=sp(8)[2]); kid.expr(f, 'neutral')
    cam.shot(f, F(c['G1']), (X0 + 0.8, YL + 2.2, H + 2.4), (X0, 8.0, H + 1.4), (X0 + 0.7, YL + 1.9, H + 2.3), (X0, 8.3, H + 1.6), 34)
    climb(kid, [(8, c['F'] + 0.1), (9, c['F'] + 0.55), (10, c['F'] + 1.0), (11, wt('fifteen') - 0.1)])
    kid.expr(F(wt('fifteen')), 'scared')
    # G1: whispering fifteen, looking back over the shoulder
    f = s0('G1')
    kid.place(f, *sp(11)[:2], PI, z=sp(11)[2]); kid.rest(f)
    cam.shot(f, F(c['G2']), (X0 + 0.7, 11.2, H + 2.3), (X0, sp(11)[1], sp(11)[2] + 2.9), (X0 + 0.6, 10.7, H + 2.2), (X0, sp(11)[1], sp(11)[2] + 2.9), 42)
    kid.pose(F(wt('whispered')), head=(0.05, 0.9, 0)); kid.expr(F(wt('whispered')), 'scared')
    kid.talk(F(wt('fifteen', 1)), F(wt('fifteen', 1) + 0.5), 'scared')
    # G2: something at the bottom whispered back (over the shoulder, down the stairs)
    f = s0('G2')
    kid.place(f, *sp(11)[:2], 0.0, z=sp(11)[2]); kid.rest(f); kid.expr(f, 'scared')
    cam.shot(f, F(c['H']), (X0 + 1.2, 10.4, 9.4), (X0, -1.2, 2.4), (X0 + 1.0, 9.6, 9.0), (X0, -1.2, 2.6), 34, 48)
    thing.hide(F(wt('something')) + 4, False); thing.place(F(wt('something')) + 4, X0, -1.2, PI); thing.expr(F(wt('something')) + 4, 'creepy')
    # H: Sixteen. (close on the thing)
    f = s0('H')
    cam.shot(f, F(c['I']), (X0 + 0.35, 2.1, 3.7), (X0, -1.2, 3.45), (X0 + 0.3, 1.5, 3.6), (X0, -1.2, 3.45), 40)
    thing.pose(F(wt('sixteen')), head=(0.05, 0, 0.25))
    thing.pose(F(wt('sixteen')) + 10, head=(0.05, 0, 0.3))
    # I: ran up, skipped half the steps (wide side view)
    f = s0('I')
    thing.hide(f, True)
    kid.place(f, *sp(5)[:2], PI, z=sp(5)[2]); kid.rest(f); kid.expr(f, 'scared')
    cam.shot(f, F(c['J1']), (X0 + 5.6, 4.0, 7.6), (X0, 9.8, 5.8), (X0 + 5.6, 4.6, 7.6), (X0, 10.2, 5.9), 24)
    tI = c['I'] + 0.15
    climb(kid, [(5, tI), (7, tI + 0.3), (9, tI + 0.6), (11, tI + 0.9), (13, tI + 1.2)], run=True)
    go(kid, [(F(tI + 1.2) + 1, sp(13, 0)), (F(tI + 1.45), (X0 + 0.3, YL + 0.8, H)), (F(tI + 1.95), (X0 + 0.3, YB - 0.4, H))], run=True, step=6)
    door_anim(S['st_hinge'], F(tI + 1.3), F(tI + 1.6), F(tI + 2.1), F(tI + 2.3))
    kid.hide(F(tI + 2.0), True)
    # J1: Wednesday, dad counts with me (side view, warm)
    f = s0('J1')
    lights(S, f, 'dad')
    kid.hide(f, False); dad.hide(f, False); kid.expr(f, 'neutral'); dad.expr(f, 'smile')
    kid.place(f, *sp(1, -0.6)[:2], PI, z=sp(1)[2]); dad.place(f, *sp(0, 0.55)[:2], PI, z=0.0)
    cam.shot(f, F(c['J2']), (X0 + 0.6, YL + 1.8, H + 3.0), (X0, 2.0, 2.8), (X0 + 0.5, YL + 1.4, H + 2.8), (X0, 4.5, 4.4), 30)
    tj0, tj1 = c['J1'] + 0.1, c['J2'] - 0.05
    climb(kid, [(k, tj0 + (k - 1) * (tj1 - tj0) / 6) for k in range(1, 8)], dx=-0.6)
    climb(dad, [(k, tj0 + k * (tj1 - tj0) / 7) for k in range(0, 7)], dx=0.55)
    dad.talk(F(wt('dad')), F(c['J2']), 'smile')
    # J2: thirteen, totally normal (at the top, from below)
    f = s0('J2')
    kid.place(f, X0 - 0.75, YL + 1.0, 0.0, z=H); dad.place(f, X0 + 0.85, YL + 1.3, -0.12, z=H)
    kid.rest(f); dad.rest(f); kid.expr(f, 'neutral'); dad.expr(f, 'happy')
    cam.shot(f, F(c['K']), (X0 + 0.35, 5.4, H + 1.8), (X0, YL + 1.1, H + 2.8), (X0 + 0.3, 5.9, H + 1.9), (X0, YL + 1.1, H + 2.85), 30)
    dad.talk(F(wt('thirteen', 3)), F(wt('thirteen', 3) + 0.45), 'happy')
    dad.pose(F(wt('totally')), arm_l=(0.4, -0.7), arm_r=(0.4, -0.7))
    dad.talk(F(wt('totally')), F(wt('normal') + 0.4), 'happy')
    kid.pose(F(wt('totally')), head=(0, -0.35, 0)); kid.expr(F(wt('normal')), 'sad')
    # K: he laughed (close on dad)
    f = s0('K')
    dad.pose(f, arm_l=(0, 0.06), arm_r=(0, 0.06))
    cam.shot(f, F(c['L1']), (X0 + 1.7, YL - 1.6, H + 3.0), (X0 + 0.65, YL + 1.3, H + 3.35), (X0 + 1.6, YL - 1.2, H + 3.05), (X0 + 0.65, YL + 1.3, H + 3.35), 40)
    dad.expr(f, 'happy'); dad.shiver(F(wt('laughed')), F(wt('said')), 0.12)
    dad.pose(F(wt('laughed')), head=(-0.2, 0, 0)); dad.pose(F(wt('said')), head=(0, 0.25, 0))
    dad.talk(F(wt('said')), F(wt('silly') + 0.4), 'smile')
    kid.expr(f, 'sad')
    # L1: that night I heard it (bedroom, kid in bed)
    f = s0('L1')
    lights(S, f, 'night')
    dad.hide(f, True)
    kid.place(f, 3.7, 3.0, 0.0, z=1.22, rx=-PI / 2); kid.pose(f, arm_l=(0, 0.06), arm_r=(0, 0.06), head=(0, 0, 0), torso=(0, 0)); kid.expr(f, 'neutral')
    cam.shot(f, F(c['L2']), (1.3, -1.2, 4.6), (3.2, 4.8, 1.3), (1.6, -0.4, 4.4), (3.3, 4.9, 1.3), 32)
    kid.expr(F(wt('heard')), 'scared')
    kid.pose(F(wt('heard')), head=(0, -0.45, 0))
    # L2: someone counting on the stairs, slowly, one step at a time (low side view)
    f = s0('L2')
    thing.hide(f, False); thing.place(f, *sp(0)[:2], PI, z=0.0); thing.rest(f)
    cam.shot(f, F(c['M']), (X0 + 4.6, -1.6, 2.4), (X0, 1.2, 3.4), (X0 + 4.6, -0.2, 3.0), (X0, 2.4, 4.0), 26)
    climb(thing, [(0, wt('counting')), (1, wt('stairs', 2)), (2, wt('slowly')), (3, wt('step', 1)), (4, wt('time'))])
    # M: fourteen, fifteen, sixteen (from the landing, jump cuts up the stairs)
    f = s0('M')
    thing.place(f, *sp(6)[:2], PI, z=sp(6)[2]); thing.rest(f)
    cam.shot(f, F(c['N']), (X0 + 0.9, YB - 1.3, H + 3.6), (X0, 5.0, 4.4), (X0 + 0.85, YB - 1.5, H + 3.5), (X0, 5.5, 4.6), 30)
    for k, wd in ((8, 'fourteen'), (10, 'fifteen'), (12, 'sixteen')):
        thing.place(F(wt(wd, 1 if wd == 'fourteen' else 2 if wd == 'fifteen' else 1)), *sp(k)[:2], PI, z=sp(k)[2])
    # N: it stopped right outside my door (bedroom door, light strip, feet)
    f = s0('N')
    thing.hide(f, True)
    cam.shot(f, F(c['O']), (-1.9, 2.6, 1.3), (-3.3, 7.2, 0.9), (-2.2, 3.4, 1.15), (-3.3, 7.2, 0.8), 32)
    for o in S['feet']:
        vis(o, F(wt('stopped')), True)
    # O: I didn't sleep at all (close on the kid in bed)
    f = s0('O')
    for o in S['feet']:
        vis(o, f, False)
    cam.shot(f, F(c['P']), (3.7, 4.6, 4.0), (3.7, 5.93, 1.3), (3.7, 4.85, 3.7), (3.7, 5.93, 1.3))
    kid.expr(f, 'shock'); kid.pose(f, head=(0, 0, 0)); kid.shiver(f + 2, F(c['P']) - 2, 0.03)
    # P: morning, thirteen again (wide from the bottom)
    f = s0('P')
    lights(S, f, 'morning')
    kid.place(f, X0, YL + 0.7, 0.0, z=H, rx=0.0); kid.rest(f); kid.expr(f, 'neutral')
    cam.shot(f, F(c['Q']), (X0 + 3.0, -4.6, 3.4), (X0, 6.5, 5.0), (X0 + 2.7, -3.8, 3.5), (X0, 6.5, 5.2), 30)
    kid.pose(F(wt('stairs', 3)), arm_r=(1.2, 0.1))
    kid.pose(F(wt('again', 1)), arm_r=(0, 0.06)); kid.expr(F(wt('again', 1)), 'happy')
    # Q: because the extra step wasn't on the stairs anymore (close)
    f = s0('Q')
    kid.rest(f); kid.expr(f, 'happy')
    cam.shot(f, F(c['R1']), (X0 + 0.6, YL - 2.6, H + 2.6), (X0, YL + 0.7, H + 2.85), (X0 + 0.55, YL - 2.1, H + 2.7), (X0, YL + 0.7, H + 2.85), 40)
    kid.expr(F(wt('extra')), 'neutral'); kid.expr(F(wt('anymore')), 'scared')
    kid.pose(F(wt('anymore')), head=(0, 0.7, 0))
    # R1: it was in my room, right next to my bed (wide bedroom, morning)
    f = s0('R1')
    vis(S['patch'], f, False)
    kid.place(f, 0.2, 1.5, 2.76, z=0.0); kid.rest(f); kid.expr(f, 'shock')
    cam.shot(f, F(c['R2']), (4.2, -3.2, 5.4), (0.9, 4.2, 0.6), (3.8, -2.6, 5.2), (0.9, 4.2, 0.5), 28)
    kid.pose(F(wt('bed')), arm_l=(0.6, 0.3), arm_r=(0.6, 0.3))
    # R2: going down (above the hole)
    f = s0('R2')
    cam.shot(f, F(c['S']), (1.4, 1.6, 4.8), (1.4, 5.0, -1.8), (1.4, 2.2, 3.9), (1.4, 5.3, -2.2), 32)
    # S: a tiny voice whispered: one (push in, eyes open)
    f = s0('S')
    cam.shot(f, NF, (1.4, 2.7, 3.3), (1.4, 5.9, -2.7), (1.4, 3.2, 2.4), (1.4, 6.1, -2.9), 34)
    te = wt('one', 2)
    for o in S['eyes']:
        vis(o, F(te), True)
        o.scale = (1.0, 0.5, 0.7); o.keyframe_insert('scale', frame=F(te) + 20)
        o.scale = (1.0, 0.5, 0.08); o.keyframe_insert('scale', frame=F(te) + 23)
        o.scale = (1.0, 0.5, 0.7); o.keyframe_insert('scale', frame=F(te) + 27)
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
        print(json.dumps({k: F(v) for k, v in S['cuts'].items()}))
    elif mode == 'blend':
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 's02.blend'))
