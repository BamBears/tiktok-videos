"""Test story t01 (15 s), OPEN WORLD: the lighthouse text. Run: python3 t01.py render F0 F1 | still F,F,..."""
import json, math, os, random, sys
sys.path.insert(0, '/home/claude/stories/kit')
from kit import *
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
DUR = TM['duration']; NF = int(math.ceil(DUR * FPS)); PI = math.pi
FONT_B = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
LX, LY, LH, LR = 0.0, 70.0, 14.0, 4.0     # lighthouse centre, height, radius
FY = LY - LR                               # front surface y (66)


def wt(word, n=0):
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.,?!:').lower() == word.lower():
                if k == n:
                    return w['s']
                k += 1
    raise KeyError(word)


def F(t):
    return int(round(t * FPS)) + 1


def vis(o, f, on):
    o.hide_render = not on; o.keyframe_insert('hide_render', frame=f)


def keyloc(o, f, loc):
    o.location = loc; o.keyframe_insert('location', frame=f)


def tex_text(name, lines):
    p = f'{TEX}/{name}.png'
    W, H = 512, 800
    im = Image.new('RGB', (W, H), '#17172a'); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 90), fill='#ff4f8b')
    d.text((24, 22), 'Alex', font=ImageFont.truetype(FONT_B, 48), fill='#ffffff')
    fnt = ImageFont.truetype(FONT_B, 40); y = 190
    for ln in lines:
        d.rounded_rectangle((20, y - 8, W - 20, y + 74), 28, fill='#2d6df0')
        d.text((40, y), ln, font=fnt, fill='#ffffff'); y += 110
    im.save(p)
    return p


def build():
    sc = new_scene(NF, samples=2)
    try:
        sc.cycles.use_light_tree = False
    except Exception:
        pass
    bg = world('#141c3c', 0.5)
    rnd = random.Random(7)
    # ground, path, hills
    box('ground', (400, 400, 0.4), (0, 60, -0.2), mat('#2f7a4a', 0.9, tex_polka('grass_t01', '#2f7a4a', '#3a8c57', 40, 0.1), scale=0.5), 0)
    box('path', (4.0, 130, 0.06), (0, 40, 0.03), mat('#c9a56a', 0.9), 0.02)
    hm = mat('#1f3a52', 1.0)
    for i, (hx, hy, sx, sy, sz) in enumerate([(-70, 120, 60, 30, 22), (40, 135, 70, 30, 28), (95, 100, 40, 25, 18), (-130, 80, 50, 30, 20), (-30, 25, 22, 14, 6), (45, 30, 26, 14, 7), (-45, 52, 20, 12, 5)]):
        sphere(f'hill{i}', 1.0, (hx, hy, 0), hm, scale=(sx, sy, sz))
    # trees
    tr = mat('#6b4426', 0.9); lf = mat('#2c8a4e', 0.9, tex_polka('leaf_t01', '#2c8a4e', '#37a05c', 10, 0.1), scale=0.6)
    for i in range(46):
        side = -1 if i % 2 else 1
        x = side * rnd.uniform(5.5, 30); y = rnd.uniform(-8, 90)
        if abs(x) < 7 and 62 < y < 78:
            continue
        s = rnd.uniform(0.8, 1.5)
        box('trunk', (0.6 * s, 0.6 * s, 2.4 * s), (x, y, 1.2 * s), tr, 0.05)
        box('leaves', (2.6 * s, 2.6 * s, 2.6 * s), (x, y, 3.6 * s), lf, 0.2)
        if i % 3 == 0:
            box('leaves2', (1.7 * s, 1.7 * s, 1.7 * s), (x, y, 5.5 * s), lf, 0.15)
    # village behind the start
    for i, (hx, hy, c) in enumerate([(-14, -10, '#e8b7a0'), (13, -14, '#a9c9e8'), (-26, 6, '#f2d98a'), (24, 2, '#c9a9e8'), (-8, -28, '#e8a0a0')]):
        box(f'house{i}', (6, 5, 4), (hx, hy, 2), mat(c, 0.7), 0.1)
        box(f'roof{i}', (7, 6, 1.0), (hx, hy, 4.5), mat('#7a3b2e', 0.7), 0.1)
        box(f'hwin{i}', (1.2, 0.1, 1.2), (hx, hy - 2.55, 2.4), mat('#ffe9a8', 0.3, emit=1.5, key=('hw', i)), 0)
    # fence along the path start
    fm = mat('#eadfc8', 0.7)
    for k in range(10):
        box('post', (0.25, 0.25, 1.0), (-3 if k % 2 else 3, k * 3.2 - 2, 0.5), fm, 0.03)
    # lighthouse
    wm = mat('#f3efe6', 0.6); rm = mat('#d64545', 0.6)
    cyl('lh_base', LR, LH, (LX, LY, LH / 2), wm, verts=32)
    for z in (3.0, 7.5, 12.0):
        cyl('lh_band', LR + 0.04, 1.8, (LX, LY, z), rm, verts=32)
    cyl('lh_gallery', LR + 1.4, 0.5, (LX, LY, LH + 0.25), mat('#454a55', 0.6), verts=32)
    cyl('lh_lampbox', 2.0, 3.0, (LX, LY, LH + 2.0), mat('#fff1b0', 0.3, emit=6.0, key=('lamp',)), verts=24)
    cyl('lh_roof', 2.6, 0.6, (LX, LY, LH + 3.8), rm, verts=24)
    door_e, hinge = door(LX, FY - 0.2, 0.0, col='#7a4b2a', w=2.4, h=4.4)
    lamp_ld = bpy.data.lights.new('lh_light', 'POINT'); lamp_ld.energy = 9000; lamp_ld.color = (1.0, 0.9, 0.6); lamp_ld.shadow_soft_size = 1.0
    lo = bpy.data.objects.new('lh_light', lamp_ld); sc.collection.objects.link(lo); lo.location = (LX, LY - 1.0, LH + 2.0)
    # moon + stars
    sphere('moon', 7.0, (-45, -160, 75), mat('#fff6d8', 0.3, emit=5.0, key=('moon',)))
    sm = mat('#ffffff', 0.3, emit=6.0, key=('star',))
    for i in range(70):
        a = rnd.uniform(-1.0, 1.0); e = rnd.uniform(0.25, 1.1)
        sphere('star', 0.5, (150 * math.sin(a), 150 + 40 * math.cos(a), 30 + 90 * e), sm)
    # phone
    ph = box('phone', (0.7, 0.06, 1.2), (1.0, -1.0, 2.3), mat('#222230', 0.4), 0.08)
    scr1 = plane('scr1', 0.62, 1.05, (0, -0.05, 0), mat('#ffffff', 0.4, tex_text('scr1', ['Meet me at', 'the lighthouse']), emit=1.0, alpha_tex=True, key=('scr', 1)), ph, rot=(PI / 2, 0, 0))
    scr2 = plane('scr2', 0.62, 1.05, (0, -0.05, 0), mat('#ffffff', 0.4, tex_text('scr2', ["I'm home", 'in bed.', 'Who is that?']), emit=1.0, alpha_tex=True, key=('scr', 2)), ph, rot=(PI / 2, 0, 0))
    girl = Char('girl', 0.0, 0.0, 0.0, skin='#f2d2b1', shirt='#f2a1c2', pants='#6a6fa8', hair='long', hair_col='#3b2a20')
    boy = Char('boy', LX, FY - 1.2, 0.0, skin='#f2d2b1', shirt='#c94f6d', pants='#2f3555', hair='short', hair_col='#2b2118')
    shade = Char('shade', LX, FY - 1.2, 0.0, skin='#15151d', shirt='#15151d', pants='#15151d', hair='short', hair_col='#08080c', eye='#ffffff', scale=1.5, kid=False)
    sun_o, sun_l = sun(2.4, (0.8, 0.15, 0.5), '#b5c6ff', 0.2)
    a_o, a_l = area((2.0, -7.0, 6.0), 500, 5, '#ffd6e8', (0, 0, 2.5))
    b_o, b_l = area((3.0, 48.0, 9.0), 1800, 8, '#cfe0ff', (0, 62, 2.0))
    c_o, c_l = area((0.0, 54.0, 12.0), 1600, 5, '#fff0d8', (0, 65, 15))
    cam = Camera(32)
    return dict(sc=sc, ph=ph, scr1=scr1, scr2=scr2, girl=girl, boy=boy, shade=shade, hinge=hinge, cam=cam)


def stage(S):
    cam, girl, boy, shade, ph, hinge = S['cam'], S['girl'], S['boy'], S['shade'], S['ph'], S['hinge']
    scr1, scr2 = S['scr1'], S['scr2']
    for ch in (girl, boy, shade):
        ch.rest(1)
    ZB = LH + 0.5
    boy.place(1, LX, FY - 1.3, 0.0, z=ZB); boy.expr(1, 'smile'); boy.hide(1, False); shade.place(1, LX, FY - 1.3, 0.0, z=ZB)
    shade.hide(1, True); girl.hide(1, False)
    vis(scr2, 1, False)
    hinge.rotation_euler = (0, 0, 0); hinge.keyframe_insert('rotation_euler', frame=1)
    # A: the text, her yard (0 - 3.2)
    girl.place(1, 0.0, 0.0, 0.0); girl.expr(1, 'happy')
    girl.pose(1, arm_r=(1.5, 0.3))
    cam.shot(1, F(3.2), (1.5, -6.5, 3.0), (0.4, 0.0, 2.5), (1.0, -5.2, 2.9), (0.4, 0.0, 2.5), 40)
    # B: sprint across the hills (3.2 - 5.4)
    vis(S['ph'], 1, True); vis(S['ph'], F(3.2) + 1, False); vis(scr1, 1, True); vis(scr1, F(3.2) + 1, False)
    girl.expr(F(3.2) + 1, 'scared'); girl.pose(F(3.2) + 1, arm_r=(0, 0.06))
    girl.walk(F(3.2) + 1, F(5.4), 0.0, 4.0, 0.0, 58.5, step=5, amp=0.9, run=True)
    cam.shot(F(3.2) + 1, F(5.4), (3.6, -4.0, 3.2), (0.0, 14.0, 2.6), (3.4, 50.0, 3.2), (0.0, 66.0, 3.2), 30)
    # C: the door (5.4 - 7.49)
    girl.place(F(5.4) + 1, 1.2, 61.3, PI); girl.rest(F(5.4) + 1); girl.expr(F(5.4) + 1, 'scared')
    cam.shot(F(5.4) + 1, F(7.49), (3.4, 57.0, 2.5), (0.0, 66.0, 2.4), (2.9, 58.0, 2.5), (0.0, 66.0, 2.5), 30)
    hinge.keyframe_insert('rotation_euler', frame=F(wt('creaks')))
    hinge.rotation_euler = (0, 0, -1.7); hinge.keyframe_insert('rotation_euler', frame=F(wt('creaks') + 0.55))
    # D: he is at the top (7.49 - 10.7)
    girl.hide(F(7.49) + 1, True)
    cam.shot(F(7.49) + 1, F(10.7), (0.0, 57.0, 5.0), (0.0, 65.0, 15.2), (0.0, 60.0, 7.5), (0.0, 65.0, 15.6), 26)
    boy.wave(F(wt('top')), F(wt('top') + 1.2), 'r')
    boy.expr(F(wt('smiling')), 'smile'); boy.expr(F(wt('too')), 'creepy')
    # E: the text (10.7 - 13.1)
    vis(S['ph'], F(10.7) + 1, True); vis(scr2, F(10.7) + 1, True)
    keyloc(ph, F(10.7), (1.0, -1.0, 2.3)); keyloc(ph, F(10.7) + 1, (0.5, 58.6, 2.9))
    cam.shot(F(10.7) + 1, F(13.1), (0.5, 55.0, 3.0), (0.5, 58.6, 2.9), (0.5, 56.2, 3.0), (0.5, 58.6, 2.9), 34)
    for i in range(5):
        keyloc(ph, F(wt('buzzes')) + i * 2, (0.5 + (0.05 if i % 2 else -0.05), 58.6, 2.9))
    # F: WHO is that (13.1 - end)
    vis(S['ph'], F(13.1) + 1, False); vis(scr2, F(13.1) + 1, False)
    girl.hide(F(13.1) + 1, False); girl.place(F(13.1) + 1, 0.0, 61.0, PI); girl.rest(F(13.1) + 1); girl.expr(F(13.1) + 1, 'scared')
    cam.shot(F(13.1) + 1, NF, (1.2, 56.2, 2.6), (0.0, 66.0, 12.0), (1.0, 54.0, 3.4), (0.0, 66.0, 14.5), 24)
    tw = wt('who')
    boy.hide(F(tw), True); shade.hide(F(tw), False); shade.expr(F(tw), 'creepy')
    girl.shiver(F(tw), NF, 0.05)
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
