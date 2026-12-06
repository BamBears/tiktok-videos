"""Episode 2: Pompeii (66 s). Scenes are pure functions of global time t."""
import json, math, random, sys
sys.path.insert(0, '/home/claude/ep')
import skia
from stick import *

TM = json.load(open('/home/claude/ep2/timings.json'))
DUR = TM['duration']


def wt(word, n=0):
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.,').lower() == word.lower():
                if k == n:
                    return w['s']
                k += 1
    raise KeyError(word)


PLASTER = '#d9d2c4'
ASH_D, ASH_M, ASH_L = '#4d4843', '#7f786f', '#b3ab9f'
TUNICS = ['#b5523b', '#e6dcc4', '#3f6e8f', '#a07a3a', '#6d8a4a']


# ------------------------------------------------------------------ Roman town art
def column(cv, x, base, h, w=46, col='#e9e0cc', a=1.0, rot=0.0):
    cv.save(); cv.translate(x, base); cv.rotate(rot)
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2 - 10, -18, w + 20, 18), paint(shade(col, 0.1), a))
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h, w, h - 18), paint(col, a))
    for i in range(1, 4):
        fx = -w / 2 + i * w / 4
        cv.drawLine(fx, -h + 10, fx, -24, paint(shade(col, 0.18), a, stroke=3))
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2 - 14, -h - 22, w + 28, 22), paint(shade(col, 0.06), a))
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2 - 20, -h - 34, w + 40, 12), paint(shade(col, 0.12), a))
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h, w, h - 18), paint(INK, a * 0.5, stroke=3))
    cv.restore()


def house(cv, x, base, w, h, wall, roof=True, a=1.0, seed=0, crack=0.0):
    cv.drawRect(skia.Rect.MakeXYWH(x, base - h, w, h), paint(wall, a))
    cv.drawRect(skia.Rect.MakeXYWH(x, base - h * 0.28, w, h * 0.28), paint(shade(wall, 0.12), a))
    r = random.Random(seed)
    dx = x + w * r.uniform(0.2, 0.6)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(dx, base - h * 0.55, w * 0.18, h * 0.55), w * 0.09, w * 0.09), paint('#3a2a1f', a))
    for i in range(2):
        wx = x + w * (0.12 + 0.55 * i) + r.uniform(0, 10)
        cv.drawRect(skia.Rect.MakeXYWH(wx, base - h * 0.85, w * 0.12, h * 0.16), paint('#2f241c', a))
    if roof:
        p = skia.Path(); p.moveTo(x - 18, base - h); p.lineTo(x + w * 0.5, base - h - h * 0.32); p.lineTo(x + w + 18, base - h); p.close()
        cv.drawPath(p, paint('#b5502f', a))
        for i in range(1, 7):
            u = i / 7
            cv.drawLine(x - 18 + u * (w + 36), base - h, x + w * 0.5, base - h - h * 0.32, paint('#8e3a22', a, stroke=3))
        cv.drawPath(p, paint(INK, 0.5 * a, stroke=3))
    cv.drawRect(skia.Rect.MakeXYWH(x, base - h, w, h), paint(INK, 0.45 * a, stroke=3))
    if crack > 0:
        p = skia.Path(); p.moveTo(x + w * 0.5, base - h)
        cx_, cy_ = x + w * 0.5, base - h
        for i in range(6):
            cx_ += r.uniform(-30, 30); cy_ += h * 0.12 * crack
            p.lineTo(cx_, cy_)
        cv.drawPath(p, paint('#20160f', a, stroke=4))


def street(cv, y, col='#a89e8c', x0=-400, x1=1500):
    cv.drawRect(skia.Rect.MakeXYWH(x0, y, x1 - x0, 1200), paint(col))
    r = random.Random(5)
    for row in range(6):
        yy = y + 20 + row * 44
        for i in range(30):
            xx = x0 + i * 70 + (row % 2) * 35 + r.uniform(-6, 6)
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(xx, yy, 62, 36), 10, 10), paint(shade(col, r.uniform(0.02, 0.15))))


def vesuvius(cv, x, base, w, h, t, blown=0.0, col='#6f7f4a', glow=0.0):
    """Mountain with an optional blown-off top and crater glow."""
    top = base - h * (1 - 0.18 * blown)
    p = skia.Path()
    p.moveTo(x - w / 2, base)
    p.cubicTo(x - w * 0.28, base - h * 0.35, x - w * 0.12, top + h * 0.05, x - w * (0.04 + 0.08 * blown), top)
    p.lineTo(x + w * (0.04 + 0.08 * blown), top)
    p.cubicTo(x + w * 0.12, top + h * 0.05, x + w * 0.28, base - h * 0.35, x + w / 2, base)
    p.close()
    cv.drawPath(p, paint(shader=linear(x - w / 2, top, x + w / 2, base, [(0, shade(col, -0.18), 1), (1, shade(col, 0.35), 1)])))
    for i in range(5):
        u = (i + 1) / 6
        cv.drawLine(x - w * 0.05 * (1 - u), top + 8, x - w * 0.4 * u, base, paint(shade(col, 0.25), 0.35, stroke=5))
    if glow > 0:
        cv.drawCircle(x, top, w * 0.12, paint(shader=radial(x, top, w * 0.18, [(0, '#ffcf6a', glow), (0.5, '#ff5a1a', glow * 0.6), (1, '#ff3a00', 0)]), blend='add'))
    return top


def ash_column(cv, x, y_top, y_base, t, w0=360, umbrella=0.0, seed=0, a=1.0):
    """Eruption column from crater (y_base) up to y_top, with an umbrella cloud."""
    H_ = y_base - y_top
    if H_ <= 10:
        return
    n = max(3, int(H_ / 110))
    for i in range(n):
        u = i / max(1, n - 1)
        cy = y_base - u * H_
        ww = w0 * (1 + 1.8 * u)
        billow(cv, x + 60 * math.sin(u * 3 + t * 0.4), cy, ww, ww * 0.75, t, seed=seed + i, light='#cfc6b8', dark='#36302c', n=12, a=a, speed=0.8, grow=1.5)
    if umbrella > 0:
        uw = 500 + 2600 * umbrella
        billow(cv, x + 200 * umbrella, y_top, uw, 420 + 260 * umbrella, t, seed=seed + 99, light='#c3b9ab', dark='#38322e', n=40, a=a, speed=0.5, grow=1.3)


def falling_stones(cv, t, n=90, seed=1, k=1.0, a=1.0, area=(0, 0, W, H), speed=1400, col='#d8d0c2'):
    r = random.Random(seed)
    x0, y0, w, h = area
    for i in range(n):
        depth = r.random()
        sp = speed * (0.5 + depth)
        px = (r.random() * w + 120 * t * (0.3 + depth)) % w + x0
        py = (r.random() * h + sp * t) % h + y0
        rad = (3 + 9 * depth) * k
        cv.drawLine(px - 6 * k, py - sp * 0.03, px, py, paint(col, a * 0.35 * depth, stroke=rad * 0.9))
        cv.drawCircle(px, py, rad, paint(col, a * (0.4 + 0.6 * depth)))
        cv.drawCircle(px, py, rad, paint('#2a2622', a * 0.5 * depth, stroke=1.5))


def dust(cv, t, n=60, seed=2, a=0.5, col='#f2e6cf'):
    r = random.Random(seed)
    for i in range(n):
        px = (r.random() * W + 18 * t * (0.5 + r.random())) % W
        py = (r.random() * H - 10 * t * r.random()) % H
        tw = 0.5 + 0.5 * math.sin(t * (1 + r.random()) + i)
        cv.drawCircle(px, py, 1.5 + 3 * r.random(), paint(col, a * tw))


def cast(cv, x, y, s, kind, t=0.0, a=1.0, col=PLASTER, void=False):
    """A plaster cast / body in a final pose. kind: curl, crouch, prone. void=True draws the hollow."""
    f = Fig(x, y, s, 1, eyes='closed', mouth='open', helmet=None, mono=('#1b1816' if void else col), alpha=a)
    if kind == 'curl':
        f.pose = sit_pose(0, 1); f.pose['lean'] = 0.75; f.pose['head'] = 0.5
        f.rot = -math.pi / 2 * 0.95; f.pivot = (x, y)
    elif kind == 'crouch':
        f.pose = huddle_pose(0, 2); f.pose['lean'] = 0.95; f.pose['head'] = 0.7
        J, B = f.joints()
        f.hand_f = (J['head'][0] + 20 * s, J['head'][1] + 10 * s); f.hand_b = (J['head'][0] - 4 * s, J['head'][1] + 18 * s)
    else:  # prone, arm over head
        f.pose = standing(); f.pose['arm_f'] = (2.6, 0.6); f.pose['arm_b'] = (0.4, 0.3); f.pose['leg_f'] = (0.25, 0.4)
        f.rot = math.pi / 2 * 0.97; f.pivot = (x, y)
    f.draw(cv)
    if not void:
        r = random.Random(int(x))
        J = f.J
        for i in range(20):  # plaster texture
            jx, jy = J['head'] if i % 3 == 0 else J['hip']
            cv.drawCircle(jx + r.uniform(-40, 40) * s, jy + r.uniform(-40, 40) * s, r.uniform(1, 3) * s, paint('#a39a8b', 0.5 * a))
    return f


# ------------------------------------------------------------------ A: hook — the casts
def sA(cv, t):
    sky(cv, [(0, '#1a1816', 1), (0.55, '#2e2a26', 1), (1, '#4a443e', 1)])
    cam = Cam(560, 1180, 1.0 + 0.2 * e_io(seg(t, 0, 5.3)))
    cv.save(); cam.apply(cv)
    cv.drawRect(skia.Rect.MakeXYWH(-300, 1180, 1700, 900), paint(ASH_M))
    for i, yy in enumerate((1300, 1420, 1560, 1700)):
        cv.drawRect(skia.Rect.MakeXYWH(-300, yy, 1700, 30 + 10 * i), paint(shade(ASH_M, 0.08 * (i + 1)), 0.6))
    cv.drawRect(skia.Rect.MakeXYWH(-300, 1170, 1700, 14), paint(ASH_L))
    cast(cv, 210, 1300, 1.3, 'curl')
    cast(cv, 560, 1250, 1.6, 'crouch')
    cast(cv, 690, 1330, 1.25, 'prone')
    cv.drawRect(skia.Rect.MakeXYWH(-300, 1340, 1700, 900), paint(ASH_M, 0.92))
    for i, yy in enumerate((1420, 1540, 1680)):
        cv.drawRect(skia.Rect.MakeXYWH(-300, yy, 1700, 34 + 10 * i), paint(shade(ASH_M, 0.1 * (i + 1)), 0.6))
    cv.restore()
    # god-ray from above
    cv.drawRect(skia.Rect.MakeWH(W, H), paint(shader=linear(540, 0, 540, 1400, [(0, '#fff2d6', 0.28), (1, '#fff2d6', 0)]), blend='add'))
    dust(cv, t, 70, a=0.55)
    vignette(cv, 0.75)


# ------------------------------------------------------------------ B: map — Pompeii, 79 AD
COAST = catmull([(-40, 700), (240, 760), (430, 880), (540, 980), (575, 1080), (620, 1210), (700, 1350), (770, 1470), (720, 1590), (560, 1690), (380, 1760), (180, 1800), (-40, 1830)], 16)


def bay_map(cv, t, t0):
    cv.drawRect(skia.Rect.MakeXYWH(-600, -600, W + 1200, H + 1200), paint('#d9ccA4'.lower()))
    sea = skia.Path(); sea.moveTo(-600, 700)
    for q in COAST:
        sea.lineTo(*q)
    sea.lineTo(-600, 1830); sea.lineTo(-600, 2600); sea.lineTo(-600, 700); sea.close()
    sea2 = skia.Path(); sea2.moveTo(-600, -600); sea2.lineTo(-40, -600); sea2.lineTo(-40, 700); sea2.lineTo(-600, 700); sea2.close()
    sea3 = skia.Path(); sea3.moveTo(-40, 1830); sea3.lineTo(1700, 1830); sea3.lineTo(1700, 2600); sea3.lineTo(-600, 2600); sea3.close()
    for p in (sea, sea3):
        cv.drawPath(p, paint('#5d8fb8'))
    cp, _, _ = poly_path(COAST)
    cv.drawPath(cp, paint('#2f4f6e', stroke=8))
    for gx in range(-600, W + 600, 120):
        cv.drawLine(gx, -600, gx, H + 600, paint('#000000', 0.05, stroke=2))
    for gy in range(-600, H + 600, 120):
        cv.drawLine(-600, gy, W + 600, gy, paint('#000000', 0.05, stroke=2))
    draw_text(cv, 'BAY OF NAPLES', 230, 1310, TF_LABEL, 40, '#e8f1f8', 0.9)
    vx, vy = 800, 1060
    u = e_back(seg(t, t0, t0 + 0.35))
    m = skia.Path(); m.moveTo(vx - 120 * u, vy + 60); m.lineTo(vx - 18 * u, vy - 70 * u); m.lineTo(vx + 18 * u, vy - 70 * u); m.lineTo(vx + 120 * u, vy + 60); m.close()
    cv.drawPath(m, paint('#7d6b55')); cv.drawPath(m, paint(INK, stroke=5))
    if u > 0.5:
        draw_text(cv, 'VESUVIUS', vx, vy + 120, TF_LABEL, 38, '#3a2a1a', seg(t, t0 + 0.1, t0 + 0.3), stroke=7, stroke_col='#efe6cf')
    for (px, py, lab, tt0) in ((735, 1355, 'POMPEII', wt('Pompeii')), (590, 1035, 'HERCULANEUM', wt('Pompeii') + 0.35), (440, 860, 'NEAPOLIS', wt('Pompeii') + 0.55)):
        if t < tt0:
            continue
        uu = e_back(seg(t, tt0, tt0 + 0.3))
        big = lab == 'POMPEII'
        rr = (24 if big else 16) * uu
        cv.drawCircle(px, py, rr + 5, paint('#ffffff'))
        cv.drawCircle(px, py, rr, paint('#d42f2f' if big else '#3a2a1a'))
        if big:
            ring = (t - tt0) % 1.2 / 1.2
            cv.drawCircle(px, py, 30 + 60 * ring, paint('#d42f2f', 0.6 * (1 - ring), stroke=6))
            draw_text(cv, lab, px + 40, py + 30, TF_TITLE, 84, '#1a1a1a', seg(t, tt0, tt0 + 0.25), stroke=12, stroke_col='#f3ede2', align='left')
        else:
            draw_text(cv, lab, px - 26, py + 12, TF_LABEL, 34, '#2b2b2b', seg(t, tt0, tt0 + 0.25), stroke=7, stroke_col='#efe6cf', align='right')


def sB(cv, t):
    cv.clear(C('#141a20'))
    cam = Cam(lerp(560, 700, e_in(seg(t, 6.6, 7.4))), lerp(1150, 1300, e_in(seg(t, 6.6, 7.4))), 1.0 + 0.1 * seg(t, 5.2, 6.6) + 1.2 * e_in(seg(t, 6.6, 7.4)))
    cam.shake(shake_from([(wt('79'), 12)], t), t)
    cv.save(); cam.apply(cv)
    bay_map(cv, t, 5.25)
    cv.restore()
    vignette(cv, 0.6)
    stamp(cv, '79 AD', t, wt('79') - 0.05, 430, 190, '#f3ede2')


# ------------------------------------------------------------------ C: the warning earthquake, 62 AD
def town(cv, t, quake=0.0, fallen=0.0, rebuilt=0.0, dark=0.0):
    sky(cv, [(0, mix('#6fb2e3', '#3a3433', dark), 1), (0.6, mix('#d6ecf7', '#7a6a60', dark), 1), (1, '#e9e0cc', 1)])
    cam = Cam(540, 1060 - 520 * e_io(dark), 1.0)
    cam.shake(26 * quake, t, 3)
    cv.save(); cam.apply(cv, 0.35)
    vesuvius(cv, 640, 1150, 1500, 720, t)
    if dark > 0:
        smoke_column(cv, t, 640, 440, 0.6, seed=4, col='#5a524c', a=0.55 * dark, drift=30)
    cv.restore()
    cv.save(); cam.apply(cv, 1.0)
    house(cv, -80, 1380, 300, 300, '#e3cfa3', seed=1, crack=quake)
    house(cv, 760, 1390, 320, 330, '#d8b98a', seed=2, crack=quake)
    for i, x in enumerate((300, 420, 540, 660)):
        rot = 0.0
        if i == 2:
            rot = 78 * e_in(fallen) * (1 - rebuilt)
        column(cv, x, 1400, 380, rot=rot)
    cv.drawRect(skia.Rect.MakeXYWH(250, 1000 - 24, 460, 24), paint('#efe6d2'))
    p = skia.Path(); p.moveTo(250, 976); p.lineTo(480, 880); p.lineTo(710, 976); p.close()
    cv.drawPath(p, paint('#efe6d2')); cv.drawPath(p, paint(INK, 0.4, stroke=3))
    street(cv, 1400)
    cv.restore()
    return cam


def sC(cv, t):
    tq = wt('earthquake'); tr = wt('rebuilt'); tw = wt('Nobody')
    quake = seg(t, tq - 0.1, tq + 0.1) * (1 - seg(t, tq + 1.1, tq + 1.5))
    fallen = seg(t, tq + 0.1, tq + 0.9)
    rebuilt = e_io(seg(t, tr - 0.1, tr + 0.5))
    dark = e_io(seg(t, tw, tw + 1.6))
    cam = town(cv, t, quake, fallen, rebuilt, dark)
    cv.save(); cam.apply(cv, 1.0)
    for i, (x0, col) in enumerate(((120, TUNICS[0]), (420, TUNICS[2]), (820, TUNICS[3]))):
        f = Fig(x0 + 30 * math.sin(t * 0.5 + i), 1490, 1.15, 1 if i % 2 == 0 else -1, col, 'hair' if i != 1 else None, None,
                eyes='open', mouth='flat', pose=walk_pose(t * 0.8 + i * 0.3, 0.6))
        if quake > 0.05 or (fallen > 0 and rebuilt < 1 and t < tr):
            f.eyes, f.mouth, f.brow = 'wide', 'open', -0.6
            f.rot = (0.25 if i % 2 else -0.25) * seg(t, tq + 0.1, tq + 0.5) * (1 - rebuilt); f.pivot = (f.x, 1620)
        f.draw(cv)
    if t > tq and t < tr + 0.4:
        explosion(cv, t, tq + 0.65, 560, 1390, 0.6, seed=8, smoke_col='#cfc3ad')
    if rebuilt > 0 and rebuilt < 1:
        cv.drawRect(skia.Rect.MakeXYWH(520, 990, 40, 410), paint('#8a6a45', 0.8 * (1 - rebuilt), stroke=6))
    cv.restore()
    if t < tr:
        stamp(cv, '62 AD', t, wt('Seventeen') - 0.05, 420, 170, '#f3ede2')
    if dark > 0:
        grade(cv, '#401a10', 0.35 * dark, 'multiply')
    vignette(cv, 0.5 + 0.3 * dark)


# ------------------------------------------------------------------ D: the eruption, 33 km
def sD(cv, t):
    te = wt('exploded'); tcol = wt('column'); t33 = wt('33'); tev = wt('Nearly')
    zo = e_io(seg(t, tcol, t33 + 0.8))
    zoom = 1.0 - 0.58 * zo
    cam = Cam(560 + 260 * zo, 1100 - 1700 * zo, zoom)
    cam.shake(shake_from([(te, 40)], t, 0.6), t)
    dk = seg(t, te, te + 3)
    sky(cv, [(0, mix('#78a9cf', '#1b1716', dk), 1), (0.6, mix('#cfe3ee', '#5a4a40', dk), 1), (1, mix('#efe7d6', '#8a7660', dk), 1)])
    cv.save(); cam.apply(cv, 1.0)
    base = 1300
    top = vesuvius(cv, 560, base, 1500, 720, t, blown=seg(t, te, te + 0.2), glow=seg(t, te, te + 0.3), col=mix('#6f7f4a', '#4d4536', dk))
    rise = e_out(seg(t, te + 0.1, t33 + 0.2))
    col_top = top - 3300 * rise
    ash_column(cv, 560, col_top, top, t, umbrella=seg(t, t33 - 0.3, tev + 1.5), seed=3)
    explosion(cv, t, te, 560, top, 2.2, seed=12, smoke_col='#3a332e')
    for k, tl in enumerate((te + 1.2, te + 2.3, tcol + 1.9, t33 + 0.8, tev + 0.4)):
        lightning(cv, t, tl, 560 + (k - 2) * 120, col_top + 500 + 300 * k, 900, seed=k, k=2.0)
    for i, x in enumerate((-300, 0, 980, 1250)):
        house(cv, x, base + 120, 280, 260, '#d8c49c', seed=10 + i)
    cv.drawRect(skia.Rect.MakeXYWH(-3000, base + 120, 7000, 4000), paint(mix('#b8ab90', '#5a5148', dk)))
    cv.restore()
    if te <= t < te + 0.3:
        cv.drawRect(skia.Rect.MakeWH(W, H), paint('#fff6e0', 0.8 * (1 - (t - te) / 0.3)))
    vignette(cv, 0.6)
    # measuring bars in screen space, to scale with the column
    def scr(wx, wy):
        return W / 2 + (wx - cam.cx) * zoom + cam.sx, H / 2 + (wy - cam.cy) * zoom + cam.sy
    if t > t33 - 0.1:
        u = e_out(seg(t, t33 - 0.1, t33 + 0.6))
        _, y0 = scr(0, top)
        _, y1 = scr(0, top - 3300)
        bx = 840
        cv.drawLine(bx, y0, bx, lerp(y0, y1, u), paint('#000000', 0.5, stroke=26))
        cv.drawLine(bx, y0, bx, lerp(y0, y1, u), paint('#ffd84a', stroke=16))
        for k in range(0, 34, 5):
            if k / 33 <= u:
                yy = lerp(y0, y1, k / 33)
                cv.drawLine(bx - 18, yy, bx + 18, yy, paint('#ffd84a', stroke=6))
        draw_text(cv, '33 KM', bx - 40, lerp(y0, y1, u) + 40, TF_TITLE, 110, '#ffd84a', u, stroke=12, align='right')
        if t > tev:
            ue = e_out(seg(t, tev, tev + 0.6))
            ye = lerp(y0, y1, 8.85 / 33 * ue)
            ex = 970
            m = skia.Path(); m.moveTo(ex - 95, y0); m.lineTo(ex - 10, ye); m.lineTo(ex + 14, ye + (y0 - ye) * 0.08); m.lineTo(ex + 95, y0); m.close()
            cv.drawPath(m, paint('#e9eef2', ue)); cv.drawPath(m, paint(INK, ue, stroke=4))
            draw_text(cv, 'EVEREST', ex, ye - 64, TF_TITLE, 54, '#ffffff', seg(t, tev + 0.2, tev + 0.5), stroke=8)
            draw_text(cv, '8.8 KM', ex, ye - 14, TF_TITLE, 46, '#ffffff', seg(t, tev + 0.3, tev + 0.6), stroke=7)


# ------------------------------------------------------------------ E: stones from the sky
def sE(cv, t):
    tp = wt('People'); troof = wt('Roofs'); trock = wt('cracked')
    sky(cv, [(0, '#121010', 1), (0.6, '#3a332e', 1), (1, '#5a524a', 1)])
    cam = Cam(540, 1080, 1.05)
    cam.shake(shake_from([(troof + 0.25, 22), (trock, 18)], t), t)
    cv.save(); cam.apply(cv, 0.5)
    for i, x in enumerate((-200, 200, 640, 1000)):
        house(cv, x, 1300, 300, 330, mix('#d8c49c', '#4a443f', 0.55), seed=20 + i)
    cv.restore()
    cv.save(); cam.apply(cv, 1.0)
    # the house whose roof caves in
    hx, hb, hw, hh = 560, 1420, 420, 360
    cv.drawRect(skia.Rect.MakeXYWH(hx, hb - hh, hw, hh), paint(mix('#e3cfa3', '#4a443f', 0.45)))
    cv.drawRect(skia.Rect.MakeXYWH(hx, hb - hh, hw, hh), paint(INK, 0.5, stroke=4))
    ur = e_in(seg(t, troof, troof + 0.45))
    cv.save(); cv.translate(hx + hw / 2, hb - hh + 260 * ur); cv.rotate(18 * ur)
    p = skia.Path(); p.moveTo(-hw / 2 - 20, 0); p.lineTo(0, -hh * 0.32); p.lineTo(hw / 2 + 20, 0); p.close()
    cv.drawPath(p, paint('#8a4a32')); cv.drawPath(p, paint(INK, 0.6, stroke=4))
    cv.drawPath(p, paint('#b8afa2', 0.9))  # pumice piled on the roof
    cv.restore()
    explosion(cv, t, troof + 0.42, hx + hw / 2, hb - 120, 0.8, seed=31, smoke_col='#b0a796')
    cv.drawRect(skia.Rect.MakeXYWH(-400, 1420, 1900, 900), paint('#6b645b'))
    cv.drawRect(skia.Rect.MakeXYWH(-400, 1420, 1900, 30 + 40 * seg(t, 24.3, 34)), paint('#b8afa2'))
    # people with pillows tied on their heads, running
    for i in range(4):
        x = lerp(-200 - i * 220, 1300, seg(t, 24.3 + i * 0.5, 30.5 + i * 0.5))
        pil = t > tp - 0.4
        f = Fig(x, 1540 + (i % 2) * 40, 1.3 - 0.1 * (i % 2), 1, TUNICS[i % 5], 'pillow' if pil else 'hair', None,
                eyes='wide', mouth='open', brow=-0.6, pose=run_pose(t * 1.7 + i * 0.4))
        f.draw(cv)
    # the man hit by a falling rock
    vx = lerp(1150, 520, seg(t, 31.0, trock))
    v = Fig(vx, 1530, 1.4, -1, TUNICS[2], 'hair', None, eyes='wide', mouth='open', brow=-0.6, pose=run_pose(t * 1.8))
    if t > trock:
        v.pose = standing(); v.eyes = 'dead'
        v.rot = -v.face * e_in(seg(t, trock, trock + 0.4)) * math.pi / 2 * 0.96; J, _ = v.joints(); v.pivot = J['ankle_f']
    v.draw(cv)
    if t < trock + 0.05:
        uu = seg(t, trock - 0.5, trock)
        J = v.J
        rx, ry = J['head'][0], lerp(J['head'][1] - 900, J['head'][1] - 40, uu * uu)
        if uu > 0:
            cv.drawCircle(rx, ry, 46, paint('#2b2724')); cv.drawCircle(rx - 10, ry - 12, 14, paint('#4a443f'))
    if t > trock:
        dt = t - trock
        r = random.Random(4)
        for i in range(14):
            vx_, vy_ = r.uniform(-500, 500), r.uniform(-500, -100)
            hx_, hy_ = v.J['head']
            if dt < 0.7:
                cv.drawCircle(hx_ + vx_ * dt, hy_ + vy_ * dt + 900 * dt * dt, r.uniform(3, 8), paint('#8e1414' if i % 2 else '#3a3430', 1 - dt / 0.7))
    cv.restore()
    falling_stones(cv, t, 110, seed=6, k=1.2, a=0.95)
    vignette(cv, 0.7)


# ------------------------------------------------------------------ F: the surge
def sF(cv, t):
    tc = wt('cloud'); tr = wt('raced'); trun = wt('faster')
    sky(cv, [(0, '#0d0b0b', 1), (0.6, '#2a2320', 1), (1, '#3e3530', 1)])
    cam = Cam(540, 1000, 1.0 + 0.12 * seg(t, 34, 41))
    cam.shake(4 + 10 * seg(t, tr, 41), t, 5)
    cv.save(); cam.apply(cv, 0.4)
    top = vesuvius(cv, 540, 1150, 1500, 700, t, blown=1, glow=0.7, col='#3f372f')
    ash_column(cv, 540, -900, top, t, umbrella=1.0, seed=7, a=0.9)
    cv.restore()
    # the surge rolls down the slope toward the camera
    u = e_in(seg(t, tc - 0.3, trun + 1.3))
    cv.save(); cam.apply(cv, 0.4 + 0.6 * u)
    sx, sy = 540, lerp(450, 1500, u)
    sw = lerp(420, 2600, u); sh = lerp(260, 1800, u)
    billow(cv, sx, sy, sw, sh, t, seed=11, light='#cdb79f', dark='#3a2b22', n=34, speed=1.6)
    cv.drawCircle(sx, sy + sh * 0.35, sw * 0.5, paint(shader=radial(sx, sy + sh * 0.35, sw * 0.55, [(0, '#ff8a3a', 0.55), (1, '#ff3a00', 0)]), blend='add'))
    cv.restore()
    cv.save(); cam.apply(cv, 1.0)
    cv.drawRect(skia.Rect.MakeXYWH(-400, 1450, 1900, 900), paint('#4f4740'))
    for i in range(3):
        x = lerp(700 + i * 160, -400 - i * 120, seg(t, trun - 0.6 + i * 0.15, trun + 1.4 + i * 0.15))
        f = Fig(x, 1560 + i * 30, 1.5, -1, TUNICS[i], 'hair' if i != 1 else None, None, eyes='wide', mouth='open', brow=-0.7, pose=run_pose(t * 2.0 + i * 0.33), rim='#ff9a50')
        f.draw(cv)
    cv.restore()
    if t > trun + 0.9:
        cv.drawRect(skia.Rect.MakeWH(W, H), paint('#a8907a', e_in(seg(t, trun + 0.9, 41.1))))
    vignette(cv, 0.7)


# ------------------------------------------------------------------ G: Herculaneum — a brain turned to glass
def skull(cv, x, y, k, glass, t):
    cv.save(); cv.translate(x, y); cv.scale(k, k)
    p = skia.Path()
    p.moveTo(-150, 40); p.cubicTo(-190, -160, 120, -230, 175, -40); p.cubicTo(190, 20, 175, 70, 150, 95)
    p.lineTo(165, 150); p.lineTo(120, 160); p.lineTo(110, 200); p.lineTo(-30, 205); p.cubicTo(-90, 200, -120, 140, -150, 40); p.close()
    cv.drawPath(p, paint('#efe7d6')); cv.drawPath(p, paint('#2a2622', stroke=8))
    cv.drawOval(skia.Rect.MakeXYWH(70, -10, 70, 60), paint('#2a2622'))
    nose = skia.Path(); nose.moveTo(160, 60); nose.lineTo(140, 105); nose.lineTo(172, 100); nose.close(); cv.drawPath(nose, paint('#2a2622'))
    # teeth: a grid inside the jaw, clipped to the skull so nothing floats outside it
    cv.save(); cv.clipPath(p, skia.ClipOp.kIntersect, True)
    cv.drawLine(-20, 176, 130, 174, paint('#2a2622', stroke=5))
    for i in range(8):
        xx = -12 + i * 18
        cv.drawLine(xx, 146, xx, 204, paint('#2a2622', stroke=3.5))
    cv.restore()
    # brain
    bp = skia.Path()
    bp.moveTo(-120, 20); bp.cubicTo(-150, -130, 100, -190, 140, -50); bp.cubicTo(150, 0, 60, 30, -120, 20); bp.close()
    brain = mix('#e8a3a8', '#15171c', glass)
    cv.drawPath(bp, paint(brain))
    r = random.Random(3)
    if glass < 0.5:
        for i in range(9):
            sx_ = r.uniform(-100, 100); sy_ = r.uniform(-110, 0)
            q = skia.Path(); q.moveTo(sx_ - 30, sy_); q.cubicTo(sx_ - 10, sy_ - 25, sx_ + 10, sy_ + 25, sx_ + 30, sy_)
            cv.drawPath(q, paint('#b86a72', 1 - glass * 2, stroke=5))
    else:
        g = (glass - 0.5) * 2
        for i in range(12):
            cx_ = r.uniform(-100, 110); cy_ = r.uniform(-120, 5)
            q = skia.Path(); q.moveTo(cx_, cy_ - 30); q.lineTo(cx_ + 24, cy_); q.lineTo(cx_, cy_ + 26); q.lineTo(cx_ - 22, cy_ + 2); q.close()
            cv.drawPath(q, paint('#2c3440', g)); cv.drawPath(q, paint('#8fb3d9', 0.7 * g, stroke=2.5))
        sweep = ((t * 0.9) % 1.4) - 0.2
        sx_ = lerp(-140, 150, sweep)
        cv.save(); cv.clipPath(bp, skia.ClipOp.kIntersect, True)
        cv.drawRect(skia.Rect.MakeXYWH(sx_, -200, 40, 260), paint('#ffffff', 0.5 * g, blur=8))
        cv.restore()
    cv.drawPath(bp, paint('#2a2622', stroke=6))
    cv.restore()


def sG(cv, t):
    th = wt('hot'); tb = wt('brain'); tg = wt('glass')
    cv.clear(C('#0b0a0a'))
    cv.drawCircle(540, 900, 900, paint(shader=radial(540, 900, 900, [(0, '#5a2414', 0.55 + 0.3 * seg(t, th, th + 0.5)), (1, '#000000', 0)])))
    embers(cv, t, 0, 1080, 1900, n=50, seed=3, k=1.3)
    k = 1.55 + 0.25 * e_io(seg(t, 41.1, 47.0))
    skull(cv, 520, 960, k, e_io(seg(t, tb, tg + 0.3)), t)
    draw_text(cv, 'HERCULANEUM', W / 2, 330, TF_TITLE, 110, '#f3ede2', seg(t, 41.5, 41.8), stroke=12)
    if t > th - 0.1:
        stamp(cv, '510°C+', t, th - 0.1, 520, 150, '#ffb24a', under='#d42f2f')
    if t > tg - 0.15:
        draw_text(cv, 'BRAIN  →  GLASS', W / 2, 1600, TF_TITLE, 110, '#cfe3ff', seg(t, tg - 0.15, tg + 0.1), stroke=12)
    vignette(cv, 0.6)


# ------------------------------------------------------------------ H: buried, rotted, hollow
FIGS_H = [(250, 1250, 'crouch'), (560, 1300, 'curl'), (850, 1260, 'prone')]


def sH(cv, t):
    tb = wt('buried'); tr = wt('rotted'); tl = wt('leaving')
    cv.clear(C('#2a2622'))
    cam = Cam(540, 1150, 1.05 + 0.1 * seg(t, 47, 56))
    cv.save(); cam.apply(cv)
    sky(cv, [(0, '#3a3430', 1), (1, '#6b645b', 1)])
    fill = e_io(seg(t, tb - 0.2, tb + 1.4))
    ground = 1480
    level = lerp(ground, 700, fill)
    decay = e_io(seg(t, tr - 0.6, tl))
    # bodies (fade as they rot) and the hollows they leave
    for x, y, kind in FIGS_H:
        if decay > 0:
            cast(cv, x, y, 1.25, kind, void=True, a=0.95 * decay)
        cast(cv, x, y, 1.25, kind, col='#b9a58a', a=1 - decay)
    # ash layers covering
    strata = skia.Path(); strata.addRect(skia.Rect.MakeXYWH(-400, level, 1900, ground + 900 - level))
    cv.save(); cv.clipPath(strata, skia.ClipOp.kIntersect, True)
    for i in range(14):
        yy = ground - i * 60
        cv.drawRect(skia.Rect.MakeXYWH(-400, yy - 60, 1900, 60), paint(ASH_M if i % 2 else shade(ASH_M, 0.12), 0.9))
    # the hollows show through as dark shapes once the ash is over them
    for x, y, kind in FIGS_H:
        if decay > 0:
            cast(cv, x, y, 1.25, kind, void=True, a=0.9 * decay)
    cv.restore()
    if decay > 0.6:
        glow = seg(t, tl, tl + 0.8)
        for x, y, kind in FIGS_H:
            cv.drawCircle(x, y - 60, 220, paint(shader=radial(x, y - 60, 220, [(0, '#ffe6b0', 0.22 * glow), (1, '#ffe6b0', 0)]), blend='add'))
    cv.drawRect(skia.Rect.MakeXYWH(-400, ground, 1900, 900), paint('#3e3833'))
    if 0 < fill < 1:
        falling_stones(cv, t, 70, seed=9, k=0.9, a=0.8, col='#b3ab9f')
    cv.restore()
    # centuries counter
    if t > wt('centuries') - 0.2:
        yr = int(lerp(79, 1863, e_io(seg(t, wt('centuries') - 0.2, 56.6))))
        draw_text(cv, f'{yr} AD', W / 2, 420, TF_TITLE, 160, '#f3ede2', seg(t, wt('centuries') - 0.2, wt('centuries')), stroke=12)
    vignette(cv, 0.7)


# ------------------------------------------------------------------ I: 1863 — plaster into the holes
def sI(cv, t):
    tp = wt('poured'); th = wt('holes')
    cv.clear(C('#2a2622'))
    sky(cv, [(0, '#c9b48d', 1), (0.6, '#e8dcc2', 1), (1, '#b3a58c', 1)])
    cam = Cam(540, 1120, 1.12)
    cv.save(); cam.apply(cv)
    cv.drawRect(skia.Rect.MakeXYWH(-400, 1180, 1900, 1200), paint(ASH_M))
    for i in range(8):
        cv.drawRect(skia.Rect.MakeXYWH(-400, 1220 + i * 70, 1900, 34), paint(shade(ASH_M, 0.1), 0.6))
    fillv = e_io(seg(t, tp + 0.2, th + 0.6))
    hx, hy = 620, 1430
    cast(cv, hx, hy, 1.35, 'curl', void=True)
    if fillv > 0:
        cast(cv, hx, hy, 1.35, 'curl', a=fillv)
    cv.drawOval(skia.Rect.MakeXYWH(hx - 70, 1180 - 14, 140, 28), paint('#1b1816'))
    # the archaeologist
    a = Fig(300, 1060, 1.5, 1, '#2b2b33', 'tophat', None, eyes='open', mouth='flat', brow=0.3)
    a.pose = standing(); a.pose['lean'] = 0.35; a.pose['head'] = 0.25
    J, B = a.joints()
    tilt = e_io(seg(t, tp - 0.4, tp))
    bx, by = J['sh'][0] + 120 * a.s, J['sh'][1] + 40 * a.s
    a.hand_f = (bx, by); a.hand_b = (bx - 40 * a.s, by + 40 * a.s * tilt)
    a.draw(cv)
    cv.save(); cv.translate(bx + 30, by + 20); cv.rotate(70 * tilt)
    cv.drawRect(skia.Rect.MakeXYWH(-40, -50, 80, 100), paint('#8a8f96')); cv.drawRect(skia.Rect.MakeXYWH(-40, -50, 80, 100), paint(INK, stroke=6))
    cv.restore()
    if tp - 0.05 < t < th + 0.5:
        ss = skia.Path(); sx0, sy0 = bx + 90, by + 40
        ss.moveTo(sx0, sy0)
        ss.cubicTo(sx0 + 60, sy0 + 40, hx + 20 * math.sin(t * 9), 1100, hx, 1180)
        cv.drawPath(ss, paint('#f4efe4', stroke=18 + 4 * math.sin(t * 20)))
    cv.restore()
    stamp(cv, '1863', t, wt('1863') - 0.05, 420, 200, '#f3ede2')
    vignette(cv, 0.55)


# ------------------------------------------------------------------ J: they came back
def sJ(cv, t):
    tb = wt('back'); tf = wt('Frozen')
    cv.clear(C('#1a1816'))
    sky(cv, [(0, '#1f1c1a', 1), (1, '#4a443e', 1)])
    cam = Cam(560, 1200, 1.15 + 0.25 * e_io(seg(t, 61.0, 65.5)))
    cv.save(); cam.apply(cv)
    cv.drawRect(skia.Rect.MakeXYWH(-400, 1250, 1900, 900), paint(ASH_M))
    cast(cv, 560, 1330, 1.6, 'curl')
    # ash chunks breaking away to reveal the cast
    r = random.Random(12)
    chip = seg(t, 61.15, tb + 0.4)
    for i in range(26):
        x0 = 330 + (i % 6) * 85 + r.uniform(-10, 10); y0 = 1130 + (i // 6) * 60 + r.uniform(-8, 8)
        tt0 = 61.15 + r.random() * (tb + 0.2 - 61.15)
        if t < tt0:
            cv.drawRect(skia.Rect.MakeXYWH(x0, y0, 90, 66), paint(shade(ASH_M, r.uniform(0, 0.15))))
            cv.drawRect(skia.Rect.MakeXYWH(x0, y0, 90, 66), paint(shade(ASH_M, 0.3), stroke=2))
        else:
            dt = t - tt0
            if dt < 1.0:
                cv.save(); cv.translate(x0 + 45 + r.uniform(-200, 200) * dt, y0 + 33 + 1200 * dt * dt); cv.rotate(dt * 300)
                cv.drawRect(skia.Rect.MakeXYWH(-45, -33, 90, 66), paint(shade(ASH_M, 0.05), 1 - dt))
                cv.restore()
    cv.restore()
    cv.drawRect(skia.Rect.MakeWH(W, H), paint(shader=linear(540, 0, 540, 1500, [(0, '#fff2d6', 0.25 * seg(t, tb, tb + 0.6)), (1, '#fff2d6', 0)]), blend='add'))
    dust(cv, t, 60, a=0.5)
    vignette(cv, 0.75)
    if t > 65.05:
        u = seg(t, 65.05, 65.7)
        cv.drawRect(skia.Rect.MakeWH(W, H), paint('#000000', 0.8 * u))
        draw_text(cv, 'POMPEII', W / 2, 930, TF_TITLE, 170, '#f3ede2', u)
        draw_text(cv, '79 AD', W / 2, 1030, TF_LABEL, 60, '#d42f2f', u)


# ------------------------------------------------------------------ assembly
SCENES = [
    (0.00, 5.20, sA, None),
    (5.20, 7.30, sB, 'fade'),
    (7.30, 13.98, sC, 'fade'),
    (13.98, 24.35, sD, 'fade'),
    (24.35, 34.00, sE, 'fade'),
    (34.00, 41.10, sF, 'fade'),
    (41.10, 47.00, sG, 'white'),
    (47.00, 55.95, sH, 'fade'),
    (55.95, 61.05, sI, 'fade'),
    (61.05, DUR + 0.5, sJ, 'fade'),
]
NO_CAPTIONS = [(5.2, 7.3)]
XF = 0.25


def frame(cv, t):
    cur = 0
    for i, sc in enumerate(SCENES):
        if sc[0] <= t:
            cur = i
    a, b, fn, kind = SCENES[cur]
    cv.save(); fn(cv, t); cv.restore()
    if cur > 0 and kind == 'fade' and t < a + XF:
        al = 1 - e_io((t - a) / XF)
        cv.saveLayerAlpha(None, int(al * 255)); SCENES[cur - 1][2](cv, t); cv.restore()
    if cur > 0 and kind == 'white' and t < a + 0.55:
        u = (t - a) / 0.55
        if u < 0.35:
            SCENES[cur - 1][2](cv, t)
            cv.drawRect(skia.Rect.MakeWH(W, H), paint('#fff4e8', e_in(u / 0.35)))
        else:
            cv.drawRect(skia.Rect.MakeWH(W, H), paint('#fff4e8', 1 - e_out((u - 0.35) / 0.65)))
    if not any(s <= t < e for s, e in NO_CAPTIONS):
        captions(cv, t, TM['lines'])
