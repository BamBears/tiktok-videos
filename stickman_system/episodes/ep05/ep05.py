"""Episode 5: The Battle of Cannae, August 216 BC (77.6 s)."""
import json, math, os, random, sys
sys.path.insert(0, '/home/claude/ep')
import skia
from stick import *

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
DUR = TM['duration']


def wt(word, n=0):
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.,?').lower() == word.lower():
                if k == n:
                    return w['s']
                k += 1
    raise KeyError(word)


ROM = '#b3332b'        # Roman red tunic
ROM_SH = '#9c2a22'
GOLD = '#d9a441'
BRONZE = '#c8963e'
CAR = '#5d4a86'        # Carthage purple (Gauls/Spaniards)
AFR = '#c9b48a'        # African infantry tan
CAV = '#e0b13c'        # Carthaginian cavalry gold
DUST = '#d8c69a'
GROUND = 1180


# ------------------------------------------------------------------ figures and kit
def galea(cv, f, crest='#c0392b'):
    cx, cy = f.J['head']; r = 34 * f.s; d = f.face; a = f.alpha
    cv.save()
    if f.rot:
        px, py = f.pivot or (f.x, f.y)
        cv.translate(px, py); cv.rotate(math.degrees(f.rot)); cv.translate(-px, -py)
    pl = skia.Path(); pl.addOval(skia.Rect.MakeXYWH(cx - 0.95 * r, cy - 1.62 * r, 1.75 * r, 0.62 * r))
    cv.drawPath(pl, paint(crest, a)); cv.drawPath(pl, paint(INK, a, stroke=3.4 * f.s))
    for i in range(5):
        xx = cx - 0.8 * r + i * 0.36 * r
        cv.drawLine(xx, cy - 1.5 * r, xx + 0.1 * r, cy - 1.1 * r, paint(shade(crest, 0.3), a, stroke=2.4 * f.s))
    p = skia.Path()
    p.moveTo(cx + d * 1.08 * r, cy - 0.22 * r)
    p.cubicTo(cx + d * 1.05 * r, cy - 1.45 * r, cx - d * 1.1 * r, cy - 1.45 * r, cx - d * 1.08 * r, cy - 0.15 * r)
    p.lineTo(cx - d * 1.38 * r, cy + 0.12 * r)
    p.lineTo(cx - d * 1.2 * r, cy + 0.28 * r)
    p.lineTo(cx - d * 0.9 * r, cy + 0.05 * r)
    p.lineTo(cx + d * 1.15 * r, cy - 0.1 * r)
    p.close()
    cv.drawPath(p, paint(BRONZE, a)); cv.drawPath(p, paint(INK, a, stroke=3.6 * f.s))
    ck = skia.Path()
    ck.moveTo(cx - d * 0.42 * r, cy - 0.12 * r); ck.lineTo(cx - d * 0.02 * r, cy - 0.12 * r)
    ck.lineTo(cx - d * 0.1 * r, cy + 0.6 * r); ck.lineTo(cx - d * 0.38 * r, cy + 0.66 * r); ck.close()
    cv.drawPath(ck, paint(shade(BRONZE, 0.1), a)); cv.drawPath(ck, paint(INK, a, stroke=3 * f.s))
    cv.drawLine(cx - d * 0.4 * r, cy - 1.0 * r, cx + d * 0.5 * r, cy - 1.05 * r, paint('#ffffff', 0.25 * a, stroke=3 * f.s))
    cv.restore()


def cone_helm(cv, f, col=BRONZE):
    cx, cy = f.J['head']; r = 34 * f.s; a = f.alpha
    cv.save()
    if f.rot:
        px, py = f.pivot or (f.x, f.y)
        cv.translate(px, py); cv.rotate(math.degrees(f.rot)); cv.translate(-px, -py)
    p = skia.Path()
    p.moveTo(cx - 1.12 * r, cy - 0.28 * r); p.lineTo(cx - 0.1 * r, cy - 1.95 * r); p.lineTo(cx + 0.1 * r, cy - 1.95 * r)
    p.lineTo(cx + 1.12 * r, cy - 0.28 * r); p.close()
    cv.drawPath(p, paint(col, a)); cv.drawPath(p, paint(INK, a, stroke=3.6 * f.s))
    cv.drawLine(cx - 1.2 * r, cy - 0.3 * r, cx + 1.2 * r, cy - 0.3 * r, paint(INK, a, stroke=7 * f.s))
    cv.restore()


def scutum(cv, f, up=0.0):
    """Big curved Roman shield held in front."""
    s = f.s; d = f.face; a = f.alpha
    hx, hy = f.J['hip']
    cx = hx + d * 40 * s; cy = hy - 58 * s - up * 40 * s
    cv.save()
    if f.rot:
        px, py = f.pivot or (f.x, f.y)
        cv.translate(px, py); cv.rotate(math.degrees(f.rot)); cv.translate(-px, -py)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - 26 * s, cy - 70 * s, 52 * s, 132 * s), 14 * s, 14 * s)
    cv.drawRRect(rr, paint(ROM_SH, a)); cv.drawRRect(rr, paint(INK, a, stroke=4 * s))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - 18 * s, cy - 62 * s, 36 * s, 116 * s), 10 * s, 10 * s), paint(GOLD, 0.8 * a, stroke=3 * s))
    cv.drawCircle(cx, cy - 4 * s, 11 * s, paint(GOLD, a)); cv.drawCircle(cx, cy - 4 * s, 11 * s, paint(INK, a, stroke=3 * s))
    cv.restore()


def round_shield(cv, f, col='#8a6a3a'):
    s = f.s; d = f.face; a = f.alpha
    hx, hy = f.J['hip']
    cx = hx + d * 34 * s; cy = hy - 62 * s
    cv.save()
    if f.rot:
        px, py = f.pivot or (f.x, f.y)
        cv.translate(px, py); cv.rotate(math.degrees(f.rot)); cv.translate(-px, -py)
    cv.drawOval(skia.Rect.MakeXYWH(cx - 24 * s, cy - 50 * s, 48 * s, 100 * s), paint(col, a))
    cv.drawOval(skia.Rect.MakeXYWH(cx - 24 * s, cy - 50 * s, 48 * s, 100 * s), paint(INK, a, stroke=4 * s))
    cv.drawCircle(cx, cy, 8 * s, paint(BRONZE, a))
    cv.restore()


def spear(cv, f, thrust=0.0, ang=-0.12):
    s = f.s; d = f.face; a = f.alpha
    x0, y0 = f.joints()[0]['sh']
    bx = x0 - d * 60 * s + d * thrust * 70 * s; by = y0 + 12 * s
    L = 230 * s
    ex, ey = bx + d * L * math.cos(ang), by + L * math.sin(ang)
    cv.drawLine(bx, by, ex, ey, paint(INK, a, stroke=9 * s)); cv.drawLine(bx, by, ex, ey, paint(WOOD, a, stroke=5 * s))
    tip = skia.Path(); ux, uy = d * math.cos(ang), math.sin(ang)
    tip.moveTo(ex + ux * 30 * s, ey + uy * 30 * s); tip.lineTo(ex - uy * 8 * s, ey + ux * 8 * s); tip.lineTo(ex + uy * 8 * s, ey - ux * 8 * s); tip.close()
    cv.drawPath(tip, paint('#c9ced2', a)); cv.drawPath(tip, paint(INK, a, stroke=2.5 * s))
    f.hand_f = (bx + d * 120 * s * math.cos(ang), by + 120 * s * math.sin(ang))
    f.hand_b = (bx + d * 40 * s * math.cos(ang), by + 40 * s * math.sin(ang))


def roman(x, y, s, face=1, pose=None, eyes='open', mouth='flat', brow=0.0, alpha=1.0):
    return Fig(x, y, s, face, uniform=ROM, helmet=None, eyes=eyes, mouth=mouth, brow=brow, pose=pose, alpha=alpha)


def draw_roman(cv, f, shield=True, sword=True, crest='#c0392b'):
    f.draw(cv)
    galea(cv, f, crest)
    if shield:
        scutum(cv, f)


def punic(x, y, s, face=-1, pose=None, col=CAR, eyes='open', mouth='grit', brow=0.6, alpha=1.0):
    return Fig(x, y, s, face, uniform=col, helmet=None, eyes=eyes, mouth=mouth, brow=brow, pose=pose, alpha=alpha)


def draw_punic(cv, f, thrust=0.0, shield=True, ang=-0.12):
    spear(cv, f, thrust, ang)
    f.draw(cv)
    cone_helm(cv, f)
    if shield:
        round_shield(cv, f)


def plain(cv, horizon=900, col='#a99a62', far='#8c8f6a', sky_top='#e9b46a', sky_bot='#f6dca6'):
    sky(cv, [(0, sky_top, 1), (1, sky_bot, 1)])
    cv.drawRect(skia.Rect.MakeXYWH(0, horizon, W, H), paint(col))
    hill = skia.Path(); hill.moveTo(-50, horizon + 4)
    for i in range(9):
        hill.quadTo(-50 + i * 150 + 75, horizon - 70 - 30 * (i % 3), -50 + (i + 1) * 150, horizon - 10)
    hill.lineTo(W + 50, horizon + 4); hill.close()
    cv.drawPath(hill, paint(far))


def dust_haze(cv, t, y, a=0.5, seed=0):
    for i in range(6):
        billow(cv, 180 * i - 60 + 30 * math.sin(t * 0.4 + i), y, 520, 200, t, seed=seed + i, light='#e7d6aa', dark='#b69f6c', n=6, a=a, speed=0.6)


def icon(cv, x, y, s, col, a=1.0):
    cv.drawCircle(x, y - 34 * s, 13 * s, paint(col, a))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 14 * s, y - 18 * s, 28 * s, 40 * s), 11 * s, 11 * s), paint(col, a))


def flash(cv, t, t0, dur=0.3, col='#ffffff', k=1.0):
    if t0 <= t < t0 + dur:
        cv.drawRect(skia.Rect.MakeWH(W, H), paint(col, k * (1 - (t - t0) / dur)))


# ------------------------------------------------------------------ A: hook, a field of slaughter
def sA(cv, t):
    tb = wt('butchered')
    cam = Cam(W / 2, 1020, 1.3 + 0.08 * seg(t, 0, 5.4)); cam.shake(3 + 10 * seg(t, tb, tb + 0.3) * (1 - seg(t, tb + 0.3, tb + 1.4)), t, 2)
    sky(cv, [(0, '#5a1d12', 1), (0.6, '#c2542a', 1), (1, '#f0a35a', 1)])
    cv.drawCircle(780, 640, 150, paint('#ffd28a', 0.8))
    cv.save(); cam.apply(cv, 0.4)
    cv.drawRect(skia.Rect.MakeXYWH(-200, 860, W + 400, 300), paint('#6b4a2e'))
    r = random.Random(3)
    for i in range(46):  # far crowd silhouettes
        x = -150 + i * 30 + r.uniform(-8, 8)
        icon(cv, x, 880 + r.uniform(-6, 6), 0.9, '#3a2118' if i % 3 else '#2a1610')
    cv.restore()
    cv.save(); cam.apply(cv, 1.0)
    cv.drawRect(skia.Rect.MakeXYWH(-200, GROUND - 40, W + 400, H), paint('#8a6a3e'))
    # Romans hemmed in from both sides
    for i, x in enumerate([330, 470, 610, 750]):
        f = roman(x + 6 * math.sin(t * 5 + i), GROUND - 150, 1.0, 1 if i < 2 else -1, standing(),
                  eyes='wide', mouth='open', brow=0.8)
        f.pose['arm_f'] = (1.2 + 0.25 * math.sin(t * 4 + i), 0.6)
        f.pose['lean'] = -0.08
        draw_roman(cv, f, shield=i in (0, 3))
    for side in (-1, 1):
        for k in range(2):
            x = 540 + side * (390 + 120 * k)
            th = max(0.0, math.sin(t * 6 + k * 1.7 + side))
            f = punic(x, GROUND - 140 + k * 10, 1.0, -side, walk_pose(0.1, 0.3), col=CAR if k == 0 else AFR)
            draw_punic(cv, f, th, ang=-0.25)
    dust_haze(cv, t, GROUND + 30, 0.45, seed=4)
    for i, (x, y, fc) in enumerate([(150, 1520, 1), (560, 1560, -1), (900, 1500, 1), (330, 1700, -1), (760, 1720, 1)]):
        corpse(cv, x, y, 0.95, fc, i, ROM if i != 2 else CAR)
    cv.restore()
    stamp(cv, 'ONE DAY', t, wt('single') - 0.05, 300, 170, '#ffffff', x=540, rot=-3)
    stamp(cv, '50,000+ DEAD', t, wt('fifty') - 0.05, 470, 120, '#ffd84a', under=None, rot=-3)
    flash(cv, t, tb, 0.25, '#ffe2c0', 0.5)
    vignette(cv, 0.55)


# ------------------------------------------------------------------ B: the biggest Roman army ever
def sB(cv, t):
    t0 = 5.35
    pan = 60 * (t - t0)
    cam = Cam(W / 2 + pan, 900, 1.0)
    plain(cv, 880)
    cv.save(); cam.apply(cv, 0.15)
    cv.drawCircle(300, 380, 90, paint('#fff1c8', 0.9))
    cv.restore()
    rows = [(0.42, 930, 70, '#8e3a2c'), (0.6, 1010, 95, ROM), (0.8, 1100, 125, ROM), (1.0, 1215, 160, ROM)]
    for k, (sc, y, gap, col) in enumerate(rows):
        cv.save(); cam.apply(cv, 0.3 + 0.7 * sc)
        n = int((W + 1200) / gap)
        march = 70 * sc * (t - t0)
        for i in range(n):
            x = -500 + i * gap + march + (k % 2) * gap * 0.5
            f = roman(x, y - 130 * sc, sc, 1, walk_pose(t * 1.3 + i * 0.07, 0.7))
            f.uniform = col
            draw_roman(cv, f, shield=k >= 1)
            if k == 2 and i % 7 == 3:  # standard bearer eagle pole
                hx, hy = f.J['sh']
                cv.drawLine(hx, hy - 10, hx, hy - 260 * sc, paint(INK, 1, stroke=6))
                cv.drawRect(skia.Rect.MakeXYWH(hx - 26 * sc, hy - 230 * sc, 52 * sc, 60 * sc), paint('#a5281f'))
                cv.drawRect(skia.Rect.MakeXYWH(hx - 26 * sc, hy - 230 * sc, 52 * sc, 60 * sc), paint(GOLD, 1, stroke=3))
                cv.drawCircle(hx, hy - 268 * sc, 14 * sc, paint(GOLD))
        cv.restore()
        if k == 0:
            dust_haze(cv, t, 900, 0.25, seed=10)
    stamp(cv, 'AUGUST, 216 BC', t, wt('august') - 0.05, 300, 120, '#ffffff')
    stamp(cv, 'CANNAE, ITALY', t, wt('cannae') - 0.05, 430, 92, '#ffd84a', under=None)
    te = wt('eighty')
    if t > te - 0.1:
        n = int(80000 * e_out(seg(t, te - 0.05, te + 0.8)))
        a = seg(t, te - 0.1, te + 0.05)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(150, 520, 780, 230), 30, 30), paint('#140d0a', 0.75 * a))
        draw_text(cv, f'{n:,}', W / 2, 660, TF_TITLE, 150, '#ffffff', a, stroke=12)
        draw_text(cv, 'ROMAN SOLDIERS', W / 2, 730, TF_TITLE, 58, '#ffd84a', a, stroke=8)
    vignette(cv, 0.4)


# ------------------------------------------------------------------ C: Hannibal
def sC(cv, t):
    t0 = 14.15
    cam = Cam(W / 2, 900, 1.0 + 0.05 * seg(t, t0, 18.2))
    plain(cv, 880, col='#9c8c58', sky_top='#d7975a', sky_bot='#f3d29a')
    cv.save(); cam.apply(cv, 0.5)
    r = random.Random(5)
    for i in range(24):
        x = 40 + i * 44 + r.uniform(-6, 6)
        f = punic(x, 900, 0.42, -1, standing(), col=[CAR, AFR, '#7a5a3a'][i % 3])
        draw_punic(cv, f, 0.0, shield=False, ang=-1.2)
    cv.restore()
    cv.save(); cam.apply(cv, 1.0)
    cv.drawRect(skia.Rect.MakeXYWH(-200, GROUND - 30, W + 400, H), paint('#8f7f4e'))
    for i, (x, col) in enumerate([(130, AFR), (900, CAR), (1000, AFR)]):
        f = punic(x, GROUND - 120, 0.85, -1 if x > 540 else 1, standing(), col=col)
        draw_punic(cv, f, 0.0, ang=-1.25)
    # Hannibal: cloak, crested bronze helmet
    h = Fig(540, GROUND - 175, 1.35, -1, uniform='#3d2a5c', helmet=None, eyes='open', mouth='smile', brow=-0.5, pose=standing())
    h.pose['arm_f'] = (0.6, 0.9)
    cape = skia.Path()
    J, B = h.joints()
    nx, ny = J['neck']
    cape.moveTo(nx - 20, ny); cape.quadTo(nx + 80, ny + 120 + 10 * math.sin(t * 2), nx + 70 + 8 * math.sin(t * 2.4), ny + 230)
    cape.lineTo(nx + 10, ny + 230); cape.close()
    cv.drawPath(cape, paint('#6b2f7a')); cv.drawPath(cape, paint(INK, 1, stroke=5))
    h.draw(cv)
    galea(cv, h, '#f1e6c8')
    cv.restore()
    stamp(cv, 'HANNIBAL', t, wt('hannibal') - 0.05, 300, 150, '#ffffff')
    stamp(cv, 'OF CARTHAGE', t, wt('carthage') - 0.05, 410, 70, '#ffd84a', under=None)
    tf = wt('fifty', 1)
    if t > tf - 0.1:
        a = seg(t, tf - 0.1, tf + 0.05)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(120, 1460, 840, 330), 26, 26), paint('#0d0b0a', 0.8 * a))
        u1 = e_out(seg(t, tf, tf + 0.6)); u2 = e_out(seg(t, tf + 0.2, tf + 0.8))
        draw_text(cv, 'ROME', 160, 1530, TF_LABEL, 40, '#ffffff', a, align='left')
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(160, 1548, 560 * u1, 50), 25, 25), paint(ROM, a))
        draw_text(cv, '80,000', 160 + 560 * u1 + 24, 1590, TF_TITLE, 54, '#ffffff', a * u1, align='left')
        draw_text(cv, 'HANNIBAL', 160, 1660, TF_LABEL, 40, '#ffd84a', a, align='left')
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(160, 1678, 350 * u2, 50), 25, 25), paint('#8c6cc4', a))
        draw_text(cv, '50,000', 160 + 350 * u2 + 24, 1720, TF_TITLE, 54, '#ffd84a', a * u2, align='left')
    vignette(cv, 0.45)


# ------------------------------------------------------------------ D/E/F: the battle map
MAP_X0, MAP_X1 = 300, 780


def token(cv, x, y, col, sz=30, a=1.0, rot=0.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-sz / 2, -sz / 2, sz, sz), 7, 7)
    cv.drawRRect(rr, paint(col, a)); cv.drawRRect(rr, paint(INK, a, stroke=3))
    cv.restore()


def cav_token(cv, x, y, col, a=1.0):
    p = skia.Path(); p.moveTo(x, y - 20); p.lineTo(x + 18, y); p.lineTo(x, y + 20); p.lineTo(x - 18, y); p.close()
    cv.drawPath(p, paint(col, a)); cv.drawPath(p, paint(INK, a, stroke=3))


def map_bg(cv, t):
    cv.clear(C('#c9b27a'))
    r = random.Random(1)
    for i in range(90):
        x = r.uniform(0, W); y = r.uniform(0, H)
        cv.drawLine(x, y, x + 14, y - 10, paint('#a8924f', 0.6, stroke=4))
    riv = skia.Path(); riv.moveTo(W + 40, 120)
    riv.cubicTo(860, 200, 980, 330, 760, 210)
    riv.cubicTo(560, 100, 360, 160, -40, 120)
    cv.drawPath(riv, paint('#5f9fc2', 1, stroke=46)); cv.drawPath(riv, paint('#86c0dc', 0.7, stroke=16))
    for gx in range(0, W, 120):
        cv.drawLine(gx, 0, gx, H, paint('#b9a26a', 0.35, stroke=2))
    for gy in range(0, H, 120):
        cv.drawLine(0, gy, W, gy, paint('#b9a26a', 0.35, stroke=2))


def crescent_y(x, b, base):
    u = (x - 540) / 260
    return base - b * 150 * (1 - u * u)


def sMap(cv, t):
    map_bg(cv, t)
    tc = wt('crescent'); tsm = wt('smashed'); tbk = wt('backwards'); tpk = wt('pocket')
    taf = wt('african'); tcv = wt('cavalry'); tbh = wt('behind'); tsu = wt('surrounded')
    # crescent shape: 0 straight -> 1 bulging toward Rome -> -0.9 bent back into a pocket
    b = e_io(seg(t, tc - 0.2, tc + 0.8)) - 1.9 * e_io(seg(t, tbk - 0.2, tpk + 0.3))
    base = 960 + 30 * e_io(seg(t, tbk, tpk + 0.3))
    # Roman block advances
    adv = 250 * e_io(seg(t, tsm - 0.3, tpk + 0.2))
    squeeze = e_io(seg(t, tsu - 0.3, tsu + 0.8))
    shake = 4 * math.sin(t * 30) * seg(t, tsm, tsm + 0.4) * (1 - seg(t, tsm + 0.4, tsm + 0.8))
    cols, rows = 12, 6
    gapx = 40 * (1 - 0.18 * squeeze); gapy = 38 * (1 - 0.2 * squeeze)
    rx0 = 540 - (cols - 1) * gapx / 2
    ry0 = 430 + adv + 20 * squeeze
    for j in range(rows):
        for i in range(cols):
            x = rx0 + i * gapx + shake
            y = ry0 + j * gapy
            # front row bends into the pocket
            if j == rows - 1 or j == rows - 2:
                y += max(0.0, -b) * 60 * (1 - ((x - 540) / 260) ** 2) * (j - rows + 3) / 2
            token(cv, x, y, ROM, 30)
    # Roman cavalry on the wings: driven off by Hasdrubal's horsemen
    flee = e_in(seg(t, tcv - 1.5, tcv + 0.4))
    for side in (-1, 1):
        for k in range(3):
            x = 540 + side * (330 + 40 * k) + side * 220 * flee
            y = 470 + k * 40 - 300 * flee
            cav_token(cv, x, y, '#e0675a', 1 - flee)
    # Carthaginian center (Gauls and Spaniards)
    for i in range(14):
        x = MAP_X0 + i * (MAP_X1 - MAP_X0) / 13
        for k in range(2):
            token(cv, x, crescent_y(x, b, base) + k * 36, CAR, 30)
    # African infantry on both flanks: turn inward
    turn = e_io(seg(t, taf - 0.2, wt('sides') + 0.4))
    for side in (-1, 1):
        for k in range(2):
            for j in range(6):
                x0 = 540 + side * (310 + k * 40); y0 = 900 + j * 38
                x1 = 540 + side * (295 + k * 40); y1 = 600 + j * 44
                token(cv, lerp(x0, x1, turn), lerp(y0, y1, turn), '#8a6436', 30, rot=0.0)
    # Carthaginian cavalry: from the wings, around the back
    ride = e_io(seg(t, tcv - 1.6, tbh + 0.4))
    for side in (-1, 1):
        pts = [(540 + side * 430, 1060), (540 + side * 470, 700), (540 + side * 380, 370), (540 + side * 120, 330)]
        for k in range(4):
            u = clamp(ride - k * 0.04)
            _, (x, y), _ = poly_path(pts, u)
            cav_token(cv, x + side * 0 + k * 26 * (-side) * u, y + (k % 2) * 30, CAV)
        if 0.05 < ride < 0.999 or (tcv - 1.6 < t < tsu):
            arrow(cv, pts, ride, CAV, width=16, a=0.75 * (1 - seg(t, tsu, tsu + 0.4)), head=44)
    # movement arrows
    if tsm - 0.4 < t < tpk + 0.6:
        a = seg(t, tsm - 0.4, tsm - 0.2) * (1 - seg(t, tpk + 0.3, tpk + 0.6))
        arrow(cv, [(540, 300 + adv), (540, 360 + adv + 60 * seg(t, tsm - 0.3, tsm + 0.3))], 1.0, ROM, width=26, a=a, head=60)
    if taf - 0.3 < t < tsu:
        a = seg(t, taf - 0.3, taf) * (1 - seg(t, tsu - 0.3, tsu))
        for side in (-1, 1):
            arrow(cv, [(540 + side * 400, 760), (540 + side * 340, 760)], seg(t, taf, taf + 0.5), AFR, width=22, a=a, head=50)
    # ring of death
    if t > tsu - 0.1:
        u = e_out(seg(t, tsu - 0.1, tsu + 0.5))
        pul = 0.5 + 0.5 * math.sin(t * 7)
        cv.drawOval(skia.Rect.MakeXYWH(540 - 360, ry0 - 140, 720, 520), paint('#e02a1f', u * (0.55 + 0.35 * pul), stroke=14))
    # labels
    a = seg(t, 18.1, 18.4)
    if t < tsm:
        draw_text(cv, 'ROME', 540, 360, TF_TITLE, 64, '#ffffff', a, stroke=8)
    if t < tsm:
        draw_text(cv, 'HANNIBAL', 540, 1180, TF_TITLE, 64, '#ffd84a', a * (1 - seg(t, tsm - 0.4, tsm)), stroke=8)
    if tcv - 0.2 < t < tsu:
        draw_text(cv, 'CAVALRY', 540, 260, TF_TITLE, 60, CAV, seg(t, tcv, tcv + 0.3) * (1 - seg(t, tsu - 0.3, tsu)), stroke=8)
    if t < tsm - 0.2:
        stamp(cv, 'THE TRAP', t, wt('trap') - 0.05, 1560, 150, '#ffffff')
    elif t < tsu - 0.2:
        stamp(cv, 'DOUBLE ENVELOPMENT', t, taf - 0.05, 1560, 100, '#ffffff')
    if t > tsu - 0.1:
        stamp(cv, 'SURROUNDED', t, tsu - 0.05, 1580, 150, '#ffffff')
    vignette(cv, 0.3)


# ------------------------------------------------------------------ G: the crush
def sG(cv, t):
    t0 = 37.25
    cam = Cam(W / 2, 900, 1.08 + 0.05 * seg(t, t0, 42.4)); cam.shake(5, t, 6)
    sky(cv, [(0, '#8a3a1e', 1), (1, '#e09a58', 1)])
    cv.save(); cam.apply(cv, 1.0)
    cv.drawRect(skia.Rect.MakeXYWH(-200, GROUND - 40, W + 400, H), paint('#7a5a36'))
    r = random.Random(7)
    # back rows of packed Romans (shields up, no room)
    for row, (sc, y) in enumerate([(0.7, 1040), (0.85, 1110)]):
        for i in range(9):
            x = 170 + i * 92 + (row % 2) * 46 + 5 * math.sin(t * 4 + i)
            f = roman(x, y - 120 * sc, sc, 1 if i % 2 else -1, hands_up_pose(t * 0.5 + i, 0.25), eyes='wide', mouth='open', brow=0.8)
            f.pose['arm_f'] = (2.6 + 0.2 * math.sin(t * 3 + i), 0.3)
            draw_roman(cv, f, shield=False)
    for i in range(6):
        x = 210 + i * 132
        fall_t = t0 + 1.0 + i * 0.6
        f = roman(x, GROUND - 130, 1.0, 1 if i < 3 else -1, standing(), eyes='dead' if t > fall_t + 0.2 else 'wide', mouth='open', brow=0.9)
        f.pose['arm_f'] = (2.9, 0.2); f.pose['lean'] = 0.0
        if i in (0, 5):
            f.rot = (-1 if i == 0 else 1) * -1.2 * e_in(seg(t, fall_t, fall_t + 0.4)); f.pivot = (x, GROUND - 40)
        draw_roman(cv, f, shield=i in (2, 3))
    for side in (-1, 1):
        for k in range(2):
            x = 540 + side * (520 + 90 * k)
            th = max(0.0, math.sin(t * 7 + k * 1.3 + side))
            f = punic(x, GROUND - 125 - 30 * k, 1.0 - 0.15 * k, -side, walk_pose(0.2, 0.3), col=AFR if k else CAR)
            draw_punic(cv, f, th, ang=-0.2)
    dust_haze(cv, t, GROUND + 40, 0.5, seed=20)
    cv.restore()
    stamp(cv, 'NO ROOM TO FIGHT', t, wt('packed') - 0.05, 300, 110, '#ffffff')
    th = wt('hours')
    if t > th - 0.1:
        stamp(cv, 'FOR HOURS', t, th - 0.05, 460, 130, '#ffd84a', under=None)
    vignette(cv, 0.6)


# ------------------------------------------------------------------ H: the toll
def sH(cv, t):
    tf = wt('fifty', 2); ts = wt('six'); tc = wt('consul'); te = wt('eighty', 1)
    cv.clear(C('#120c0a'))
    cv.drawCircle(540, 800, 900, paint(shader=radial(540, 800, 900, [(0, '#3a1612', 0.7), (1, '#000000', 0)])))
    out = seg(t, tc - 0.4, tc - 0.1)
    if out < 1:
        a0 = 1 - out
        if t > tf - 0.1:
            u = seg(t, tf - 0.1, tf + 0.1)
            draw_text(cv, '50,000 - 70,000', W / 2, 330, TF_TITLE, 120, '#ffffff', u * a0, stroke=12)
            draw_text(cv, 'ROMANS DEAD', W / 2, 420, TF_TITLE, 66, '#e0675a', u * a0, stroke=8)
            for i in range(70):
                a = seg(t, tf + 0.02 * i, tf + 0.02 * i + 0.12) * a0
                icon(cv, 135 + (i % 10) * 90, 520 + (i // 10) * 88, 1.05, '#d9584a' if i < 50 else '#8a3a32', a)
            draw_text(cv, 'EACH FIGURE = 1,000 MEN', W / 2, 1150, TF_LABEL, 34, '#cfc3b0', seg(t, tf + 0.8, tf + 1.1) * a0)
        if t > ts - 0.1:
            u = seg(t, ts - 0.1, ts + 0.1)
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(140, 1480, 800, 300), 26, 26), paint('#000000', 0.6 * u * a0))
            draw_text(cv, 'HANNIBAL LOST ABOUT 6,000', W / 2, 1560, TF_TITLE, 56, '#ffd84a', u * a0, stroke=7)
            for i in range(6):
                icon(cv, 340 + i * 80, 1700, 1.05, '#8c6cc4', seg(t, ts + 0.08 * i, ts + 0.08 * i + 0.12) * a0)
    if t > tc - 0.2:
        u = seg(t, tc - 0.2, tc + 0.1)
        # the consul (Lucius Aemilius Paullus) falls
        fall = e_in(seg(t, wt('killed') - 0.1, wt('killed') + 0.4))
        f = roman(400, 760, 1.5, 1, standing(), eyes='dead' if fall > 0.5 else 'wide', mouth='open', brow=0.8, alpha=u)
        f.uniform = '#efe6d2'
        f.rot = 1.5 * fall; f.pivot = (400, 950)
        cv.drawLine(150, 958, 930, 958, paint('#5a3a2a', u, stroke=8))
        draw_roman(cv, f, shield=False, crest='#f2f2f2')
        stamp(cv, 'A CONSUL OF ROME', t, tc - 0.05, 330, 104, '#ffffff')
        if t > te - 0.1:
            stamp(cv, 'UP TO 80 SENATORS', t, te - 0.05, 1530, 96, '#ffd84a', under=None)
            for i in range(80):
                a = seg(t, te + 0.012 * i, te + 0.012 * i + 0.1)
                icon(cv, 105 + (i % 20) * 46, 1630 + (i // 20) * 62, 0.62, '#efe6d2', a)
    vignette(cv, 0.6)


# ------------------------------------------------------------------ I: the next morning
def crow(cv, x, y, s, t, i):
    fl = math.sin(t * 9 + i)
    p = skia.Path(); p.moveTo(x - 30 * s, y - 14 * s * fl); p.quadTo(x - 12 * s, y - 4 * s, x, y); p.quadTo(x + 12 * s, y - 4 * s, x + 30 * s, y - 14 * s * fl)
    cv.drawPath(p, paint('#1a1414', 1, stroke=7 * s))


def corpse(cv, x, y, s, face, seed, col=ROM, helm=True):
    f = roman(x, y, s, face, standing(), eyes='dead', mouth='open') if col == ROM else punic(x, y, s, face, standing(), col=col, eyes='dead', mouth='open')
    f.rot = face * math.pi / 2 * 0.98; f.pivot = (x, y + 20 * s)
    f.pose['arm_f'] = (1.6, 0.4); f.pose['leg_f'] = (0.3, 0.2)
    f.draw(cv)
    if helm and col == ROM:
        galea(cv, f)


def sI(cv, t):
    t0 = 52.25
    tb = wt('dug')
    G = 1010
    pan = e_io(seg(t, tb - 0.6, tb + 0.6))
    cam = Cam(W / 2 + 600 * pan, 900, 1.0)
    sky(cv, [(0, '#7d8fb3', 1), (0.55, '#e7a9a0', 1), (1, '#f6d6a8', 1)])
    cv.drawCircle(320, 760, 160, paint(shader=radial(320, 760, 160, [(0, '#fff1d0', 0.9), (1, '#ffd8a0', 0)])))
    cv.save(); cam.apply(cv, 0.3)
    cv.drawRect(skia.Rect.MakeXYWH(-300, 760, W + 1200, 400), paint('#8f8a6e'))
    cv.restore()
    for i in range(6):
        cx_ = (180 + i * 170 + 40 * t) % (W + 200) - 100
        crow(cv, cx_, 480 + 70 * math.sin(i * 1.7 + t * 0.5), 1.0, t, i)
    cv.save(); cam.apply(cv, 1.0)
    cv.drawRect(skia.Rect.MakeXYWH(-300, G - 60, W + 1500, H), paint('#7b6a45'))
    r = random.Random(12)
    for i in range(8):
        corpse(cv, -60 + i * 250 + r.uniform(-30, 30), G - 50 + r.uniform(-10, 20), 0.75, 1 if i % 2 else -1, i, ROM if i % 3 else AFR)
    for i, (x, y, fc) in enumerate([(120, 1560, 1), (620, 1640, -1), (980, 1530, 1), (1350, 1600, -1), (1700, 1560, 1)]):
        corpse(cv, x, y, 1.0, fc, i, ROM if i % 2 == 0 else CAR)
    for i in range(6):  # dropped spears
        x = 40 + i * 330
        cv.drawLine(x, 1720 - 30 * (i % 2), x + 200, 1690, paint(WOOD, 1, stroke=7))
    # wounded survivor: legs slashed, begging
    w = roman(330, 0, 1.5, 1, sit_pose(t, 2), eyes='tired', mouth='open', brow=-0.6)
    w.pose['arm_f'] = (1.75 + 0.12 * math.sin(t * 3), 0.5); w.pose['arm_b'] = (1.55, 0.6)
    w.pose['head'] = -0.3 * seg(t, wt('begging') - 0.3, wt('begging') + 0.4)
    J, B = w.joints()
    w.y = G + 10 - max(J['ankle_f'][1], J['ankle_b'][1], J['hip'][1] + 20 * w.s)
    w.draw(cv)
    galea(cv, w)
    sa = seg(t, wt('slashed') - 0.1, wt('slashed') + 0.2)
    for leg in ('knee_f', 'knee_b'):
        kx, ky = w.J[leg]
        hx_, hy_ = w.J['hip']
        mx, my = lerp(hx_, kx, 0.6), lerp(hy_, ky, 0.6)
        for k in range(2):
            cv.drawLine(mx - 12 + k * 14, my - 18, mx + k * 14, my + 14, paint('#7d1414', sa, stroke=7))
    # head buried in a hole
    bx = 1180
    hd = roman(bx, G - 100, 1.3, 1, standing(), eyes='closed', mouth='flat')
    hd.pose['arm_f'] = (0.4, 0.3); hd.pose['arm_b'] = (-0.3, 0.3)
    hd.rot = 2.6; hd.pivot = (bx, G - 100)
    hd.draw(cv)
    hx2, hy2 = hd.J['head']
    rr = math.radians(0)
    # rotate head point manually (J is in unrotated space)
    dx, dy = hx2 - bx, hy2 - (G - 100)
    hx2, hy2 = bx + dx * math.cos(2.6) - dy * math.sin(2.6), (G - 100) + dx * math.sin(2.6) + dy * math.cos(2.6)
    mound = skia.Path()
    mound.moveTo(hx2 - 140, G + 190); mound.quadTo(hx2 - 70, G - 70, hx2, G - 72); mound.quadTo(hx2 + 70, G - 70, hx2 + 140, G + 190); mound.close()
    cv.drawPath(mound, paint('#5e4a2b')); cv.drawPath(mound, paint(INK, 1, stroke=5))
    for k in range(6):
        cv.drawCircle(hx2 - 75 + k * 30, G - 20 - 16 * (k % 2), 7, paint('#43331d'))
    cv.restore()
    stamp(cv, 'THE NEXT MORNING', t, t0 + 0.1, 300, 110, '#ffffff')
    vignette(cv, 0.5)


# ------------------------------------------------------------------ J: Livy and the bitten soldier
def scroll(cv, x, y, w, h, a=1.0):
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint('#efe0bd', a))
    for i in range(6):
        cv.drawLine(x + 40, y + 120 + i * 34, x + w - 40 - 60 * (i % 3), y + 120 + i * 34, paint('#8a7550', 0.6 * a, stroke=5))
    for yy in (y - 20, y + h - 20):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 30, yy, w + 60, 40), 20, 20), paint('#c9ac78', a))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 30, yy, w + 60, 40), 20, 20), paint(INK, a, stroke=4))
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(INK, a, stroke=4))


def sJ(cv, t):
    t0 = 61.2
    tp = wt('pulled'); te = wt('ears')
    sky(cv, [(0, '#4a4f6e', 1), (1, '#b99a7a', 1)])
    ua = e_out(seg(t, t0, t0 + 0.4))
    scroll(cv, 190, 210 - 40 * (1 - ua), 700, 330, ua)
    draw_text(cv, 'LIVY', 540, 310 - 40 * (1 - ua), TF_TITLE, 90, '#5a2a1a', ua)
    draw_text(cv, 'ROMAN HISTORIAN', 540, 480 - 40 * (1 - ua), TF_LABEL, 34, '#5a2a1a', ua)
    cam = Cam(W / 2, 1000, 1.0 + 0.25 * e_io(seg(t, te - 0.4, te + 0.4)))
    cam.cy = 1000 - 0 * seg(t, te - 0.4, te + 0.4)
    cv.save(); cam.apply(cv, 1.0)
    cv.drawRect(skia.Rect.MakeXYWH(-300, GROUND - 60, W + 600, H), paint('#6e5c3c'))
    pull = e_io(seg(t, tp - 0.2, tp + 1.0))
    # the soldier underneath, pulled out to the right
    sx = 420 + 230 * pull
    under = punic(sx, GROUND - 30 - 40 * pull, 1.2, 1, standing(), col=AFR, eyes='wide' if pull > 0.3 else 'closed', mouth='open', brow=0.9)
    under.rot = -math.pi / 2 * (1 - 0.75 * pull); under.pivot = (sx, GROUND - 10)
    under.hand_f = None
    under.draw(cv)
    if pull > 0.3:
        hx, hy = under.J['head']
        # cartoon bite marks where ear and nose were
        ma = seg(t, te - 0.1, te + 0.2)
        for (ox, oy) in ((-22, -6), (34, 10)):
            p = skia.Path(); p.moveTo(hx + ox - 14, hy + oy - 10)
            for k in range(4):
                p.lineTo(hx + ox - 10 + k * 7, hy + oy + (6 if k % 2 == 0 else -6))
            cv.drawPath(p, paint('#7d1414', ma, stroke=4.5))
    # the dead Roman on top
    dead = roman(380 - 40 * pull, GROUND - 80 + 40 * pull, 1.2, -1, standing(), eyes='dead', mouth='grit')
    dead.rot = math.pi / 2 * 0.98; dead.pivot = (380 - 40 * pull, GROUND - 60 + 40 * pull)
    dead.pose['arm_f'] = (1.2, 0.3)
    dead.draw(cv); galea(cv, dead)
    # the Carthaginian pulling him out
    pr = punic(860 + 40 * pull, GROUND - 150, 1.2, -1, walk_pose(0.3, 0.6), col=CAR, mouth='grit', brow=0.7)
    pr.pose['lean'] = -0.25
    hx, hy = (under.J['sh'] if hasattr(under, 'J') else (sx, GROUND - 100))
    pr.hand_f = (hx + 20, hy - 20); pr.hand_b = (hx + 40, hy - 10)
    pr.draw(cv); cone_helm(cv, pr)
    cv.restore()
    stamp(cv, 'BITTEN OFF', t, wt('teeth') - 0.05, 1600, 130, '#ffd84a', under=None)
    vignette(cv, 0.55)


# ------------------------------------------------------------------ K: Rome holds + end card
def sK(cv, t):
    tr = wt('refused'); tf = wt('fourteen'); tw = wt('won')
    te = 76.55
    sky(cv, [(0, '#3e6fa6', 1), (1, '#e9cf9c', 1)])
    cv.drawRect(skia.Rect.MakeXYWH(0, 900, W, H), paint('#8c8a5a'))
    # Rome on its hills
    hill = skia.Path(); hill.moveTo(380, 960); hill.quadTo(720, 640, 1180, 700); hill.lineTo(1180, 960); hill.close()
    cv.drawPath(hill, paint('#7c7a4c'))
    cv.drawRect(skia.Rect.MakeXYWH(520, 700, 560, 180), paint('#d9cdb0'))
    for i in range(12):
        cv.drawRect(skia.Rect.MakeXYWH(520 + i * 48, 676, 30, 30), paint('#d9cdb0'))
    for i, (x, h) in enumerate([(600, 120), (720, 170), (860, 140), (980, 190)]):
        cv.drawRect(skia.Rect.MakeXYWH(x, 700 - h, 90, h), paint('#e8dfc6'))
        tri = skia.Path(); tri.moveTo(x - 10, 700 - h); tri.lineTo(x + 45, 700 - h - 40); tri.lineTo(x + 100, 700 - h); tri.close()
        cv.drawPath(tri, paint('#b0553a'))
        for k in range(3):
            cv.drawLine(x + 18 + k * 27, 700 - h + 12, x + 18 + k * 27, 700, paint('#bfb294', 1, stroke=6))
    gate = e_out(seg(t, tr - 0.1, tr + 0.4))
    cv.drawRect(skia.Rect.MakeXYWH(740, 760, 120, 120), paint('#2a2018'))
    cv.drawRect(skia.Rect.MakeXYWH(740, 760, 60 * gate, 120), paint(WOOD))
    cv.drawRect(skia.Rect.MakeXYWH(860 - 60 * gate, 760, 60 * gate, 120), paint(WOOD))
    cv.drawRect(skia.Rect.MakeXYWH(520, 700, 560, 180), paint(INK, 1, stroke=5))
    # Hannibal watches from afar
    h = Fig(220, GROUND - 175, 1.3, 1, uniform='#3d2a5c', helmet=None, eyes='open', mouth='frown', brow=0.7, pose=standing())
    h.draw(cv); galea(cv, h, '#f1e6c8')
    stamp(cv, 'NO SURRENDER', t, tr - 0.05, 330, 120, '#ffffff')
    if t > tf - 0.1:
        stamp(cv, '202 BC', t, tf - 0.05, 1560, 120, '#ffffff')
        stamp(cv, 'ROME WINS THE WAR', t, tw - 0.05, 1700, 84, '#ffd84a', under=None)
    if t > te:
        u = seg(t, te, te + 0.35)
        cv.drawRect(skia.Rect.MakeWH(W, H), paint('#140a08', 0.9 * u))
        draw_text(cv, 'CANNAE', W / 2, 820, TF_TITLE, 190, '#f3ede2', u, stroke=12)
        draw_text(cv, '216 BC', W / 2, 930, TF_TITLE, 90, '#e0675a', u, stroke=9)
        draw_text(cv, "HANNIBAL'S TRAP", W / 2, 1040, TF_TITLE, 70, '#f3ede2', u, stroke=8)
    vignette(cv, 0.45)


SCENES = [
    (0.00, 5.35, sA, None),
    (5.35, 14.15, sB, 'fade'),
    (14.15, 18.10, sC, 'fade'),
    (18.10, 23.75, sMap, 'fade'),
    (23.75, 29.50, sMap, 'fade'),
    (29.50, 37.25, sMap, 'fade'),
    (37.25, 42.40, sG, 'fade'),
    (42.40, 52.25, sH, 'fade'),
    (52.25, 61.20, sI, 'fade'),
    (61.20, 69.95, sJ, 'fade'),
    (69.95, DUR + 0.5, sK, 'fade'),
]
NO_CAPTIONS = [(76.55, DUR + 1)]
XF = 0.25


def frame(cv, t):
    cur = 0
    for i, sc in enumerate(SCENES):
        if sc[0] <= t:
            cur = i
    a, b, fn, kind = SCENES[cur]
    cv.save(); fn(cv, t); cv.restore()
    if cur > 0 and kind == 'fade' and t < a + XF and SCENES[cur - 1][2] is not fn:
        al = 1 - e_io((t - a) / XF)
        cv.saveLayerAlpha(None, int(al * 255)); SCENES[cur - 1][2](cv, t); cv.restore()
    if not any(s <= t < e for s, e in NO_CAPTIONS):
        captions(cv, t, TM['lines'])
