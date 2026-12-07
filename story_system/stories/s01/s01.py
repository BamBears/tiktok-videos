"""Story 1: My Reflection Is Late (67 s). Blocky 3D, Cycles. Run: python3 s01.py render F0 F1 | still F"""
import json, math, os, sys
sys.path.insert(0, '/home/claude/stories/kit')
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
DUR = TM['duration']
NF = int(math.ceil(DUR * FPS))


def wt(word, n=0):
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.,?!').lower() == word.lower():
                if k == n:
                    return w['s']
                k += 1
    raise KeyError(word)


def F(t):
    return int(round(t * FPS)) + 1


PI = math.pi
MY = 3.0           # mirror plane (y)
KX, KY = 0.35, 1.8  # kid's spot in front of the mirror


def mir(y):
    return 2 * MY - y


def fog_png():
    p = f'{TEX}/fog_your_turn.png'
    S = 1024; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 150)
    except Exception:
        f = ImageFont.load_default()
    for i, word in enumerate(['YOUR', 'TURN', 'NOW']):
        x = 170 + i * 20; y = 230 + i * 190
        for j, ch in enumerate(word):
            layer = Image.new('RGBA', (220, 220), (0, 0, 0, 0)); dl = ImageDraw.Draw(layer)
            dl.text((30, 10), ch, font=f, fill=(245, 250, 255, 235))
            layer = layer.rotate((j * 7) % 13 - 6, resample=Image.BICUBIC)
            im.alpha_composite(layer, (x + j * 150, y))
    im = im.filter(ImageFilter.GaussianBlur(3))
    # drips
    d = ImageDraw.Draw(im)
    for k in range(10):
        dx = 200 + k * 70; d.line((dx, 380 + (k % 3) * 190, dx, 440 + (k % 3) * 190 + (k * 13) % 50), fill=(240, 248, 255, 160), width=6)
    im.save(p)
    return p


def build():
    sc = new_scene(NF, samples=4)
    bg = world('#c3d3ec', 0.75)
    room(10, 9, 7.5, wall_tex=tex_stripes('wall_lav', '#b6a3df', '#c8b9ea', 10), floor_tex=tex_planks('floor_s01', '#b98658'))
    box('rug', (3.4, 2.6, 0.04), (0.2, 1.6, 0.02), mat('#e8c06a', 0.9, tex_stripes('rug', '#e8c06a', '#d9a94a', 6, False), scale=0.6), 0.02)
    bed(3.7, 5.0, 0.0, col='#5f9ee8')
    door_e, hinge = door(-3.3, 7.24, 0.0, col='#f1e4cf')
    win, win_glass = window(1.6, 7.33, 4.3, w=2.4, h=2.0, sky='#cfeaff', emit=2.2)
    lamp_e, lamp_l = lamp(-4.2, 6.2, 0, power=0)
    # mirror
    wood = mat('#5b3a24', 0.45)
    for x in (-1.32, 1.32):
        box('mir_post', (0.22, 0.3, 5.0), (x, MY, 2.5), wood, 0.05)
    box('mir_top', (2.86, 0.3, 0.24), (0, MY, 5.0), wood, 0.05)
    box('mir_bot', (2.86, 0.3, 0.24), (0, MY, 0.42), wood, 0.05)
    for x in (-1.32, 1.32):
        box('mir_foot', (0.3, 1.2, 0.14), (x, MY, 0.07), wood, 0.04)
    gm = bpy.data.materials.new('glass'); gm.use_nodes = True
    b = gm.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexcol('#d8ecff'); b.inputs['Roughness'].default_value = 0.04; b.inputs['Alpha'].default_value = 0.16
    plane('mir_glass', 2.42, 4.34, (0, MY - 0.02, 2.71), gm)
    tm = bpy.data.materials.new('trapped'); tm.use_nodes = True
    b2 = tm.node_tree.nodes['Principled BSDF']
    b2.inputs['Base Color'].default_value = hexcol('#5d8fd6'); b2.inputs['Roughness'].default_value = 0.1; b2.inputs['Alpha'].default_value = 0.3
    trap = plane('mir_trap', 2.42, 4.34, (0, MY - 0.035, 2.71), tm)
    for i in range(2):
        sm = mat('#ffffff', 0.1, key=('streak', i))
        sm.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.14
        st = plane('mir_streak', 0.16 + 0.1 * i, 3.4, (-0.5 + 0.35 * i, MY - 0.045, 2.9), sm)
        st.rotation_euler = (0, -0.5, 0)
    fogm = mat('#ffffff', 0.6, fog_png(), alpha_tex=True, key=('fog',))
    fog = plane('mir_fog', 2.2, 2.2, (0, MY - 0.05, 3.1), fogm)
    # blanket over the mirror, and the crumpled one on the floor
    blk = box('blanket', (3.1, 0.7, 5.3), (0, MY, 2.65), mat('#c8474f', 0.9, tex_stripes('quilt', '#c8474f', '#d96a5f', 8), scale=0.5), 0.25)
    blk_floor = box('blanket_floor', (2.6, 1.6, 0.32), (0.4, 1.1, 0.16), mat('#c8474f', 0.9, tex_stripes('quilt', '#c8474f', '#d96a5f', 8), scale=0.5), 0.15)
    blk_floor.rotation_euler = (0, 0, 0.35)
    # characters
    kid = Char('kid', KX, KY, PI, skin='#f2d2b1', shirt='#8cc4f2', pants='#4a6fa8', hair='short', hair_col='#6b4226')
    ref = Char('ref', KX, mir(KY), 0.0, skin='#f2d2b1', shirt='#8cc4f2', pants='#4a6fa8', hair='short', hair_col='#6b4226')
    mom = Char('mom', -3.3, 7.0, 0.0, skin='#efcfae', shirt='#c75a8c', pants='#3d3a52', hair='bun', hair_col='#3b2a20', kid=False)
    mref = Char('mref', -0.55, mir(KY), 0.0, skin='#efcfae', shirt='#c75a8c', pants='#3d3a52', hair='bun', hair_col='#3b2a20', kid=False)
    # lights
    sun_o, sun_l = sun(3.2, (0.95, 0.12, -0.55), '#fff1dc', 0.15)
    key_o, key_l = area((-2.5, -4.5, 7.5), 520, 7, '#fff6ea', (0, 3, 1.5))
    fill_o, fill_l = area((4.5, -2.0, 4.0), 160, 5, '#dfe9ff', (0, 3, 2))
    cam = Camera(32)
    cam.data.lens = 32; cam.data.keyframe_insert('lens', frame=1)
    wb = win_glass.data.materials[0].node_tree.nodes['Principled BSDF']
    win_inputs = (wb.inputs['Emission Color'], wb.inputs['Emission Strength'])
    return dict(win_inputs=win_inputs, sc=sc, bg=bg, kid=kid, ref=ref, mom=mom, mref=mref, hinge=hinge, blk=blk, blk_floor=blk_floor, fog=fog,
                trap=trap, sun=sun_l, key=key_l, fill=fill_l, lamp=lamp_l, win_glass=win_glass, cam=cam)


def vis(o, f, on):
    o.hide_render = not on; o.keyframe_insert('hide_render', frame=f)


def lights(S, f, mode):
    """day / night / morning, as a hard switch at frame f."""
    cfg = {'day': ('#c3d3ec', 0.75, 3.2, 520, 160, 0, '#cfeaff', 1.2),
           'dim': ('#aab8d0', 0.55, 1.8, 380, 120, 0, '#b8d4ee', 0.9),
           'night': ('#1d2747', 0.22, 0.25, 60, 40, 22, '#24346a', 0.9),
           'morning': ('#ffe6c8', 0.85, 3.6, 560, 170, 0, '#ffe9c2', 1.4)}[mode]
    wc, ws, se, ke, fe, le, skyc, skye = cfg
    for ff in (f - 1, f):
        if ff == f - 1 and f <= 1:
            continue
        if ff == f - 1:
            # hold the previous values
            for ld in (S['sun'], S['key'], S['fill'], S['lamp']):
                ld.keyframe_insert('energy', frame=ff); ld.keyframe_insert('color', frame=ff)
            for inp in S['win_inputs']:
                inp.keyframe_insert('default_value', frame=ff)
            S['bg'].inputs[0].keyframe_insert('default_value', frame=ff)
            S['bg'].inputs[1].keyframe_insert('default_value', frame=ff)
            continue
        key_world(ff, wc, ws)
        key_light(S['sun'], ff, se); key_light(S['key'], ff, ke, '#9fb6ff' if mode == 'night' else '#fff6ea')
        key_light(S['fill'], ff, fe); key_light(S['lamp'], ff, le)
        S['win_inputs'][0].default_value = hexcol(skyc); S['win_inputs'][0].keyframe_insert('default_value', frame=ff)
        S['win_inputs'][1].default_value = skye; S['win_inputs'][1].keyframe_insert('default_value', frame=ff)


def stage(S):
    kid, ref, mom, mref, cam = S['kid'], S['ref'], S['mom'], S['mref'], S['cam']
    hinge, blk, blk_floor, fog, trap = S['hinge'], S['blk'], S['blk_floor'], S['fog'], S['trap']
    lights(S, 1, 'day')
    vis(blk, 1, False); vis(blk_floor, 1, False); vis(fog, 1, False); vis(trap, 1, False)
    mom.hide(1, True); mref.hide(1, True); kid.hide(1, False); ref.hide(1, False)
    hinge.rotation_euler = (0, 0, 0); hinge.keyframe_insert('rotation_euler', frame=1)
    for c in (kid, ref, mom, mref):
        c.rest(1)
    ref.place(1, KX, mir(KY), 0.0)

    def mwave(f0, f1, kid_side='r', who=(kid, ref), delay=0):
        a, b = who
        a.wave(f0, f1, kid_side)
        b.wave(f0 + delay, f1 + delay, 'l' if kid_side == 'r' else 'r')

    # A: hook (0 - 3.0): over the shoulder, the reflection waves a second late
    cam.shot(1, F(3.0), (-2.1, -1.8, 3.7), (KX, 4.3, 2.7), (-1.7, -0.7, 3.5), (KX, 4.3, 2.8))
    kid.wave(F(0.4), F(1.5), 'l'); ref.wave(F(1.4), F(2.5), 'r')
    ref.expr(F(1.4), 'neutral')
    # B: Monday (3.0 - 8.9): from the right
    t1 = wt('waved')
    cam.shot(F(3.0) + 1, F(8.9), (2.5, -1.4, 3.7), (KX, 4.3, 2.6), (2.1, -0.6, 3.5), (KX, 4.3, 2.7))
    kid.expr(F(t1 - 0.2), 'happy'); kid.wave(F(t1), F(t1 + 1.3), 'r')
    ref.expr(F(t1 + 0.8), 'happy'); ref.wave(F(t1 + 1.0), F(t1 + 2.3), 'l')
    kid.expr(F(wt('one', 1)), 'neutral'); ref.expr(F(wt('one', 1) + 0.6), 'neutral')
    # C1: close on the kid (8.9 - 11.55)
    cam.shot(F(8.9) + 1, F(11.55), (0.6, 3.68, 3.1), (KX, 1.8, 2.85), (0.55, 3.6, 3.05), (KX, 1.8, 2.85), 40)
    kid.expr(F(wt('tired') - 0.3), 'closed'); kid.pose(F(wt('tired') - 0.3), arm_r=(2.2, -0.2))
    kid.pose(F(wt('again') - 0.2), arm_r=(0, 0.06)); kid.expr(F(wt('so')), 'neutral')
    # C2: Wave. Wait. Wave. (11.55 - 13.15)
    cam.shot(F(11.55) + 1, F(13.15), (-1.9, -1.3, 3.6), (KX, 4.3, 2.8), (-1.7, -0.9, 3.5), (KX, 4.3, 2.8), 32)
    kid.wave(F(wt('wave')), F(wt('wave') + 0.4), 'l')
    ref.wave(F(wt('wave', 1) - 0.05), F(wt('wave', 1) + 0.45), 'r')
    # D: run for mom (13.15 - 18.1): wide
    cam.shot(F(13.15) + 1, F(18.1), (-3.4, -3.6, 4.8), (-1.0, 4.2, 2.3), (-3.0, -3.0, 4.6), (-0.8, 4.0, 2.4))
    kid.expr(F(13.3), 'scared')
    kid.walk(F(13.3), F(13.75), KX, KY, -2.2, 1.5, step=6, run=True)
    kid.walk(F(13.75), F(14.3), -2.2, 1.5, -2.8, 6.3, step=6, run=True)
    kid.hide(F(14.35), True)
    ref.walk(F(13.3), F(13.75), KX, mir(KY), -2.2, mir(KY), step=6, run=True)
    ref.hide(F(13.8), True)
    hinge.keyframe_insert('rotation_euler', frame=F(13.9)); hinge.rotation_euler = (0, 0, -1.7); hinge.keyframe_insert('rotation_euler', frame=F(14.3))
    mom.hide(F(14.25), False); mom.place(F(14.25), -3.3, 6.9, 0.0)
    mom.walk(F(14.3), F(14.75), -3.3, 6.9, -2.4, 1.5, step=8)
    mom.walk(F(14.75), F(15.0), -2.4, 1.5, -0.55, KY, step=8)
    mom.place(F(15.05), -0.55, KY, PI)
    mref.hide(F(15.05), False); mref.place(F(15.05), -0.55, mir(KY), 0.0)
    mom.expr(F(14.9), 'smile'); mref.expr(F(14.9), 'smile')
    tw = wt('waved', 2)
    mwave(F(tw), F(tw + 1.2), 'r', (mom, mref))
    # E: next to her, mine is still late (18.1 - 21.0)
    cam.shot(F(18.1) + 1, F(21.0), (0.05, -0.7, 5.0), (0.0, 4.4, 2.7), (0.05, -0.3, 4.9), (0.0, 4.4, 2.7), 30)
    kid.hide(F(18.1) + 1, False); kid.place(F(18.1) + 1, 0.6, KY, PI); kid.rest(F(18.1) + 1)
    ref.hide(F(18.1) + 1, False); ref.place(F(18.1) + 1, 0.6, mir(KY), 0.0); ref.rest(F(18.1) + 1)
    kid.expr(F(18.1) + 1, 'neutral'); ref.expr(F(18.1) + 1, 'neutral')
    tn = wt('next')
    mwave(F(tn), F(tn + 1.0), 'r', (mom, mref))
    kid.wave(F(tn), F(tn + 1.0), 'r'); ref.wave(F(tn + 1.0), F(tn + 2.0), 'l')
    kid.expr(F(wt('still') - 0.1), 'scared')
    # F1: Tuesday, two seconds (21.0 - 24.2)
    mom.hide(F(21.0) + 1, True); mref.hide(F(21.0) + 1, True)
    kid.place(F(21.0) + 1, KX, KY, PI); ref.place(F(21.0) + 1, KX, mir(KY), 0.0)
    kid.expr(F(21.0) + 1, 'neutral')
    cam.shot(F(21.0) + 1, F(24.2), (2.0, -1.0, 3.6), (KX, 4.3, 2.75), (1.8, -0.4, 3.5), (KX, 4.3, 2.8), 32)
    lights(S, F(21.0) + 1, 'dim')
    kid.wave(F(21.4), F(22.4), 'r'); ref.wave(F(23.4), F(24.4), 'l')
    # F2: Wednesday: no wave, stares, smiles (24.2 - 28.2)
    cam.shot(F(24.2) + 1, F(28.2), (1.25, -0.7, 3.4), (KX, 4.3, 2.95), (1.15, 1.0, 3.25), (KX, 4.25, 3.0))
    kid.wave(F(wt('didn\'t')), F(wt('didn\'t') + 1.0), 'r')
    ref.pose(F(25.6), head=(0, 0, 0)); ref.pose(F(26.3), head=(0.05, 0, 0.18))
    ref.expr(F(wt('smiled') - 0.05), 'creepy')
    kid.expr(F(wt('stared')), 'scared')
    # G1: Thursday, the blink (28.2 - 30.4)
    cam.shot(F(28.2) + 1, F(30.4), (0.5, 2.6, 3.05), (KX, 4.2, 2.95), (0.48, 2.7, 3.05), (KX, 4.2, 2.95))
    ref.pose(F(28.2) + 1, head=(0, 0, 0)); ref.expr(F(28.2) + 1, 'neutral')
    ref.expr(F(wt('blinking')), 'closed'); ref.expr(F(wt('blinking')) + 4, 'neutral')
    # G2: my eyes were wide open (30.4 - 32.1)
    cam.shot(F(30.4) + 1, F(32.1), (0.6, 3.68, 3.1), (KX, 1.8, 2.85), (0.55, 3.5, 3.05), (KX, 1.8, 2.85), 40)
    kid.expr(F(30.4) + 1, 'shock')
    ref.expr(F(30.9), 'closed'); ref.expr(F(30.9) + 4, 'neutral')
    # H: night, the blanket (32.1 - 34.9)
    lights(S, F(32.1) + 1, 'night')
    cam.shot(F(32.1) + 1, F(34.9), (2.7, -2.8, 4.3), (0.0, 3.4, 2.6), (2.4, -2.2, 4.1), (0.0, 3.4, 2.6), 32)
    kid.place(F(32.1) + 1, KX, 1.4, PI); ref.place(F(32.1) + 1, KX, mir(1.4), 0.0)
    kid.expr(F(32.1) + 1, 'angry')
    tc = wt('covered')
    kid.pose(F(tc - 0.3), arm_l=(2.8, 0.1), arm_r=(2.8, 0.1)); kid.pose(F(tc + 0.4), arm_l=(0.3, 0.06), arm_r=(0.3, 0.06))
    vis(blk, F(tc), True)
    blk.location = (0, MY, 6.8); blk.keyframe_insert('location', frame=F(tc))
    blk.location = (0, MY, 2.65); blk.keyframe_insert('location', frame=F(tc + 0.45))
    ref.hide(F(tc + 0.5), True)
    # I: 3 A.M., tapping (34.9 - 38.5): kid in bed, the covered mirror
    kid.place(F(34.9) + 1, 3.7, 3.0, 0.0, z=1.22, rx=-PI / 2)
    kid.pose(F(34.9) + 1, arm_l=(0, 0.06), arm_r=(0, 0.06)); kid.expr(F(34.9) + 1, 'scared')
    cam.shot(F(34.9) + 1, F(38.5), (1.9, -1.6, 4.6), (1.6, 4.0, 1.4), (1.9, -1.0, 4.5), (1.6, 4.0, 1.4))
    for t in (wt('tapping'), wt('tapping') + 0.45, wt('from'), wt('glass'), wt('slow'), wt('patient'), wt('waiting'), wt('asleep')):
        f = F(t)
        blk.scale = (1, 1, 1); blk.keyframe_insert('scale', frame=f - 1)
        blk.scale = (1.0, 1.35, 1.0); blk.keyframe_insert('scale', frame=f + 1)
        blk.scale = (1, 1, 1); blk.keyframe_insert('scale', frame=f + 4)
    # J: slow, patient (38.5 - 42.3): close on the kid in bed
    cam.shot(F(38.5) + 1, F(42.3), (3.7, 4.7, 3.9), (3.7, 5.93, 1.3), (3.7, 4.95, 3.55), (3.7, 5.93, 1.3))
    kid.shiver(F(38.6), F(42.2), 0.03)
    kid.expr(F(wt('waiting')), 'shock')
    # K1: morning, blanket on the floor (42.3 - 44.8)
    lights(S, F(42.3) + 1, 'morning')
    vis(blk, F(42.3) + 1, False); vis(blk_floor, F(42.3) + 1, True)
    kid.place(F(42.3) + 1, 1.9, 0.7, PI + 0.5, z=0.0, rx=0.0)
    kid.rest(F(42.3) + 1); kid.expr(F(42.3) + 1, 'neutral')
    cam.shot(F(42.3) + 1, F(44.8), (-2.4, -2.8, 4.3), (1.0, 1.9, 1.5), (-2.1, -2.4, 4.2), (1.0, 1.9, 1.6), 30)
    # K2: words in the fog (44.8 - 48.2)
    kid.place(F(44.8) + 1, -0.95, 1.2, PI)
    cam.shot(F(44.8) + 1, F(48.2), (1.3, -0.9, 3.7), (0.1, MY, 3.1), (1.1, 0.2, 3.5), (0.1, MY, 3.1), 32)
    vis(fog, F(wt('someone')), True)
    kid.expr(F(wt('written')), 'scared')
    # L: YOUR TURN NOW (48.2 - 49.5)
    cam.shot(F(48.2) + 1, F(49.5), (0.15, -0.45, 3.3), (0.0, MY, 3.1), (0.1, -0.1, 3.25), (0.0, MY, 3.1), 32)
    # M: the handwriting was mine (49.5 - 51.2)
    cam.shot(F(49.5) + 1, F(51.2), (-0.75, 3.6, 3.1), (-0.95, 1.2, 2.85), (-0.8, 3.4, 3.05), (-0.95, 1.2, 2.85), 40)
    kid.expr(F(49.5) + 1, 'shock')
    # N: trapped inside the mirror (51.2 - 57.1)
    vis(fog, F(51.2) + 1, False); vis(trap, F(51.2) + 1, True)
    kid.place(F(51.2) + 1, 0.0, MY + 0.55, 0.0)
    kid.pose(F(51.2) + 1, arm_l=(1.45, 0.25), arm_r=(1.45, 0.25), head=(0, 0, 0))
    kid.expr(F(51.2) + 1, 'scared'); kid.expr(F(wt('scream')), 'shock')
    cam.shot(F(51.2) + 1, F(57.1), (0.0, -0.4, 3.1), (0.0, MY + 0.5, 2.9), (0.0, 0.7, 3.0), (0.0, MY + 0.5, 2.95), 32)
    th = wt('hit')
    kid.pose(F(th - 0.15), arm_r=(1.45, 0.25)); kid.pose(F(th), arm_r=(1.75, 0.2)); kid.pose(F(th + 0.2), arm_r=(1.45, 0.25))
    # O: I'm the one in the mirror now (57.1 - 59.4): pull back
    cam.shot(F(57.1) + 1, F(59.4), (0.0, 1.0, 3.0), (0.0, MY, 2.7), (0.0, -3.4, 3.7), (0.0, MY, 2.6))
    kid.expr(F(57.1) + 1, 'sad')
    # P: mom hasn't noticed (59.4 - 61.2)
    mom.hide(F(59.4) + 1, False); mom.place(F(59.4) + 1, -3.6, 5.2, 0.5); mom.rest(F(59.4) + 1); mom.expr(F(59.4) + 1, 'smile')
    ref.hide(F(59.4) + 1, False); ref.place(F(59.4) + 1, -2.5, 4.5, -0.75); ref.expr(F(59.4) + 1, 'smile')
    cam.shot(F(59.4) + 1, F(61.2), (-1.5, -1.4, 4.0), (-3.0, 4.9, 2.7), (-1.6, -0.8, 3.9), (-3.0, 4.9, 2.7), 32)
    # Q1: he waves one second early (61.2 - 65.3)
    cam.shot(F(61.2) + 1, F(65.3), (-1.9, 0.0, 3.8), (-3.0, 4.9, 2.8), (-2.0, 0.8, 3.7), (-3.0, 4.9, 2.8), 32)
    tw2 = wt('waves')
    ref.wave(F(tw2), F(tw2 + 1.1), 'r'); mom.wave(F(tw2 + 1.0), F(tw2 + 2.0), 'r')
    ref.expr(F(tw2 + 0.8), 'smirk')
    # Q2: he looks at us (65.3 - end)
    ref.place(F(65.3) + 1, -2.5, 4.5, -0.15)
    cam.shot(F(65.3) + 1, NF, (-2.25, 2.55, 3.2), (-2.5, 4.5, 3.0), (-2.3, 2.85, 3.15), (-2.5, 4.5, 3.0), 34)
    ref.expr(F(65.3) + 1, 'smirk'); ref.expr(F(65.8), 'creepy')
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
    elif mode == 'blend':
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 's01.blend'))
