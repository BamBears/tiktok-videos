"""TEST episode t02: Hannibal and the war elephants (15 s). Energy test: fast, loud, lots on screen."""
import json, math, os, random, sys
sys.path.insert(0, '/home/claude/ep')
import skia
from stick import *

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
AUD = TM['duration']
TEND = AUD + 0.02
DUR = AUD + 1.6


def wt(word, n=0):
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.,?!').lower() == word.lower():
                if k == n:
                    return w['s']
                k += 1
    raise KeyError(word)


def push(cv, t, a, b, z0, z1, cx=W / 2, cy=H / 2, sh=0.0):
    u = e_io(seg(t, a, b))
    z = lerp(z0, z1, u)
    cv.translate(cx + sh * wobble(t, 3, 9), cy + sh * wobble(t, 9, 9))
    cv.scale(z, z)
    cv.translate(-cx, -cy)


def rays(cv, t, x, y, n=22, a=0.6, seed=1, length=900):
    r = random.Random(seed)
    for i in range(n):
        ang = r.random() * 6.283
        ph = (t * (1.2 + r.random()) + r.random()) % 1
        d0 = 40 + ph * length
        x0, y0 = x + math.cos(ang) * d0, y + math.sin(ang) * d0
        x1, y1 = x + math.cos(ang) * (d0 + 70), y + math.sin(ang) * (d0 + 70)
        cv.drawLine(x0, y0, x1, y1, paint(BLUE, a * (1 - ph), stroke=6))




BLUE = '#ffd9a0'
GREY = '#8a909b'
ROBE = '#b33a3a'


def hannibal(x, y, s=1.6, face=1, pose=None, eyes='open', mouth='flat', brow=0.0):
    return Fig(x, y, s, face, uniform=ROBE, helmet='hair', eyes=eyes, mouth=mouth, brow=brow, pose=pose or standing(), hat_col='#2b1c12')


def elephant(cv, x, y, s=1.0, face=1, t=0.0, mad=0.0, a=1.0, armor=True):
    cv.save(); cv.translate(x, y); cv.scale(face * s, s)
    sw = math.sin(t * 5)
    # tail
    tl = skia.Path(); tl.moveTo(-225, -60); tl.quadTo(-290, -20 + 20 * math.sin(t * 4), -270, 60)
    cv.drawPath(tl, paint(INK, a, stroke=18)); cv.drawPath(tl, paint(shade(GREY, 0.1), a, stroke=10))
    for i, lx in enumerate((-150, -90, 70, 130)):
        ph = sw if i % 2 == 0 else -sw
        cv.save(); cv.translate(lx, 0); cv.rotate(0.22 * ph)
        cv.drawRect(skia.Rect.MakeXYWH(-26, 0, 52, 190), paint(shade(GREY, 0.12 if i % 2 == 0 else 0.22), a))
        cv.drawRect(skia.Rect.MakeXYWH(-26, 0, 52, 190), paint(INK, a, stroke=6))
        for k in (60, 105, 150):
            cv.drawLine(-22, k, -4, k + 4, paint(INK, 0.45 * a, stroke=3))
        for tx in (-17, 0, 17):
            cv.drawOval(skia.Rect.MakeXYWH(tx - 7, 176, 14, 14), paint('#f4efe2', a)); cv.drawOval(skia.Rect.MakeXYWH(tx - 7, 176, 14, 14), paint(INK, a, stroke=3))
        cv.restore()
    body = skia.Rect.MakeXYWH(-230, -170, 440, 230)
    cv.drawOval(body, paint(shader=linear(0, -170, 0, 60, [(0, '#a7adb8', a), (1, '#6f7580', a)])))
    cv.drawOval(body, paint(INK, a, stroke=7))
    for wx, wy, wl in ((-150, -90, 60), (-60, -120, 50), (40, -100, 70), (-110, -20, 50), (0, -40, 60)):
        cv.drawLine(wx, wy, wx + wl, wy + 8, paint(INK, 0.28 * a, stroke=4))
    if armor:
        bl = skia.Path(); bl.moveTo(-150, -165); bl.lineTo(110, -165); bl.lineTo(125, -20); bl.lineTo(-165, -20); bl.close()
        cv.drawPath(bl, paint('#a52a2a', a)); cv.drawPath(bl, paint(INK, a, stroke=6))
        for k in range(6):
            cv.drawRect(skia.Rect.MakeXYWH(-150 + k * 45, -165, 22, 145), paint('#e8c14a', 0.55 * a))
        cv.drawRect(skia.Rect.MakeXYWH(-120, -235, 170, 75), paint('#6b4a33', a)); cv.drawRect(skia.Rect.MakeXYWH(-120, -235, 170, 75), paint(INK, a, stroke=6))
        for k in range(4):
            cv.drawRect(skia.Rect.MakeXYWH(-112 + k * 42, -255, 26, 22), paint('#6b4a33', a)); cv.drawRect(skia.Rect.MakeXYWH(-112 + k * 42, -255, 26, 22), paint(INK, a, stroke=4))
        cv.drawLine(-35, -255, -35, -350, paint(INK, a, stroke=7))
        fl = skia.Path(); fl.moveTo(-35, -350); fl.lineTo(40 + 12 * math.sin(t * 6), -332); fl.lineTo(-35, -312); fl.close()
        cv.drawPath(fl, paint('#d42f2f', a)); cv.drawPath(fl, paint(INK, a, stroke=4))
        cv.drawCircle(-25, -200, 22, paint('#e8c14a', a)); cv.drawCircle(-25, -200, 22, paint(INK, a, stroke=4))
    # head, trunk, ear, tusk
    hx, hy = 230, -90
    tr = skia.Path(); tr.moveTo(hx + 55, hy + 20)
    tr.quadTo(hx + 130, hy + 120 + 20 * math.sin(t * 4), hx + 90, hy + 220); tr.quadTo(hx + 70, hy + 250, hx + 120, hy + 240)
    cv.drawPath(tr, paint(INK, a, stroke=70)); cv.drawPath(tr, paint(GREY, a, stroke=56))
    for k in range(5):
        cv.drawLine(hx + 70 + k * 6, hy + 70 + k * 30, hx + 98 + k * 4, hy + 72 + k * 30, paint(INK, 0.3 * a, stroke=4))
    cv.drawCircle(hx, hy, 105, paint(shader=radial(hx - 30, hy - 40, 150, [(0, '#b3b9c4', a), (1, '#7a808b', a)])))
    cv.drawCircle(hx, hy, 105, paint(INK, a, stroke=7))
    ear = skia.Rect.MakeXYWH(hx - 120, hy - 70, 100, 140)
    cv.drawOval(ear, paint(shade(GREY, 0.18), a)); cv.drawOval(ear, paint(INK, a, stroke=6))
    cv.drawOval(skia.Rect.MakeXYWH(hx - 100, hy - 40, 60, 90), paint('#c98f9a', 0.55 * a))
    cap = skia.Path(); cap.moveTo(hx - 70, hy - 98); cap.quadTo(hx, hy - 135, hx + 70, hy - 98); cap.lineTo(hx + 50, hy - 60); cap.lineTo(hx - 50, hy - 60); cap.close()
    if armor:
        cv.drawPath(cap, paint('#a52a2a', a)); cv.drawPath(cap, paint(INK, a, stroke=5))
        cv.drawCircle(hx, hy - 84, 9, paint('#e8c14a', a))
    tk = skia.Path(); tk.moveTo(hx + 70, hy + 40); tk.quadTo(hx + 200, hy + 60, hx + 215, hy - 20)
    cv.drawPath(tk, paint(INK, a, stroke=24)); cv.drawPath(tk, paint('#f4efe2', a, stroke=14))
    cv.drawLine(hx + 120, hy + 38, hx + 128, hy + 62, paint('#e8c14a', a, stroke=10))
    cv.drawCircle(hx + 45, hy - 20, 13, paint('#ffffff', a)); cv.drawCircle(hx + 49, hy - 20, 7, paint(INK, a))
    cv.drawLine(hx + 20, hy - 52 + 14 * mad, hx + 78, hy - 36 - 12 * mad, paint(INK, a, stroke=9))
    if mad > 0:
        cv.drawLine(hx + 40, hy + 25, hx + 80, hy + 20, paint(INK, a, stroke=5))
    cv.restore()



def ridge(cv, base, amp, col, seed, step=90, snow=False, a=1.0, x0=-100, x1=W + 100):
    r = random.Random(seed); p = skia.Path(); p.moveTo(x0, 1920)
    pts = []; x = x0
    while x <= x1:
        pts.append((x, base - r.uniform(0.3, 1.0) * amp)); x += step
    for px, py in pts:
        p.lineTo(px, py)
    p.lineTo(x1, 1920); p.close()
    cv.drawPath(p, paint(col, a)); cv.drawPath(p, paint(INK, 0.5 * a, stroke=4))
    if snow:
        for px, py in pts:
            if py < base - amp * 0.7:
                sp = skia.Path(); sp.moveTo(px - 26, py + 34); sp.lineTo(px, py); sp.lineTo(px + 26, py + 34); sp.close()
                cv.drawPath(sp, paint('#f4f7ff', 0.9 * a))


def forest(cv, y, n, seed, s=0.5, col='#16301f', x0=0, x1=W, a=1.0):
    r = random.Random(seed)
    for i in range(n):
        x = r.uniform(x0, x1); k = s * r.uniform(0.7, 1.3)
        for j in range(3):
            w = (95 - 18 * j) * k; yy = y - 30 * k - j * 58 * k
            p = skia.Path(); p.moveTo(x - w / 2, yy); p.lineTo(x, yy - 90 * k); p.lineTo(x + w / 2, yy); p.close()
            cv.drawPath(p, paint(col, a))


def tent(cv, x, y, w, col='#d9c9a3', flag=True):
    p = skia.Path(); p.moveTo(x - w / 2, y); p.lineTo(x, y - w * 0.8); p.lineTo(x + w / 2, y); p.close()
    cv.drawPath(p, paint(col)); cv.drawPath(p, paint(INK, 1, stroke=5))
    d = skia.Path(); d.moveTo(x - w * 0.12, y); d.lineTo(x, y - w * 0.32); d.lineTo(x + w * 0.12, y); d.close()
    cv.drawPath(d, paint('#2a1c14'))
    if flag:
        cv.drawLine(x, y - w * 0.8, x, y - w * 1.05, paint(INK, 1, stroke=4))
        f = skia.Path(); f.moveTo(x, y - w * 1.05); f.lineTo(x + w * 0.3, y - w * 0.98); f.lineTo(x, y - w * 0.9); f.close()
        cv.drawPath(f, paint('#d42f2f'))


def army_sil(cv, y, n, seed, t=0.0, col='#2a0f12', s=0.5):
    r = random.Random(seed)
    for i in range(n):
        x = r.uniform(0, W); k = s * r.uniform(0.8, 1.2)
        cv.drawCircle(x, y - 150 * k, 14 * k, paint(col)); cv.drawRect(skia.Rect.MakeXYWH(x - 9 * k, y - 138 * k, 18 * k, 90 * k), paint(col))
        cv.drawRect(skia.Rect.MakeXYWH(x - 8 * k, y - 50 * k, 7 * k, 50 * k), paint(col)); cv.drawRect(skia.Rect.MakeXYWH(x + 2 * k, y - 50 * k, 7 * k, 50 * k), paint(col))
        cv.drawLine(x + 22 * k, y - 230 * k, x + 18 * k, y, paint(col, 1, stroke=4 * k))
        if i % 4 == 0:
            cv.drawLine(x - 40 * k, y - 250 * k, x - 40 * k, y, paint(col, 1, stroke=4 * k))
            f = skia.Path(); f.moveTo(x - 40 * k, y - 250 * k); f.lineTo(x - 5 * k + 8 * math.sin(t * 5 + i), y - 232 * k); f.lineTo(x - 40 * k, y - 214 * k); f.close()
            cv.drawPath(f, paint('#7a1c1c'))


def arches(cv, x0, x1, y, h, col='#8a6a55'):
    n = int((x1 - x0) / 110)
    cv.drawRect(skia.Rect.MakeXYWH(x0, y - h, x1 - x0, 40), paint(col)); cv.drawRect(skia.Rect.MakeXYWH(x0, y - h, x1 - x0, 40), paint(INK, 1, stroke=4))
    for i in range(n):
        ax = x0 + i * 110
        cv.drawRect(skia.Rect.MakeXYWH(ax, y - h + 40, 110, h - 40), paint(col))
        ar = skia.Path(); ar.moveTo(ax + 16, y); ar.lineTo(ax + 16, y - h * 0.5); ar.quadTo(ax + 55, y - h * 0.95, ax + 94, y - h * 0.5); ar.lineTo(ax + 94, y); ar.close()
        cv.drawPath(ar, paint('#241812')); cv.drawPath(ar, paint(INK, 1, stroke=3))


def ground_detail(cv, y, seed, col='#000000', n=40, a=0.2):
    r = random.Random(seed)
    for i in range(n):
        x = r.uniform(0, W); yy = r.uniform(y + 20, H - 10); w = r.uniform(20, 90)
        cv.drawLine(x, yy, x + w, yy + r.uniform(-4, 4), paint(col, a, stroke=3))
    for i in range(7):
        x = r.uniform(0, W); yy = r.uniform(y + 30, H - 60); w = r.uniform(30, 80)
        cv.drawOval(skia.Rect.MakeXYWH(x, yy, w, w * 0.45), paint('#7d7f86', 0.9)); cv.drawOval(skia.Rect.MakeXYWH(x, yy, w, w * 0.45), paint(INK, 1, stroke=3))


def pine(cv, x, y, s=1.0, a=1.0, snowy=True):
    cv.drawRect(skia.Rect.MakeXYWH(x - 9 * s, y - 40 * s, 18 * s, 40 * s), paint('#4a3426', a))
    for k in range(3):
        p = skia.Path(); w = (95 - 18 * k) * s; yy = y - 30 * s - k * 58 * s
        p.moveTo(x - w / 2, yy); p.lineTo(x, yy - 90 * s); p.lineTo(x + w / 2, yy); p.close()
        cv.drawPath(p, paint('#1f4a3a', a)); cv.drawPath(p, paint(INK, a, stroke=4))
        if snowy:
            sp = skia.Path(); sp.moveTo(x - w * 0.22, yy - 52 * s); sp.lineTo(x, yy - 90 * s); sp.lineTo(x + w * 0.22, yy - 52 * s); sp.close()
            cv.drawPath(sp, paint('#f4f7ff', a))


def spear_man(cv, x, y, t, i=0, s=1.1):
    Fig(x, y, s, 1, uniform='#b33a3a', helmet='hair', pose=walk_pose(t * 1.6 + i * 0.13, 0.7), hat_col='#2b1c12').draw(cv)
    cv.drawLine(x + 30 * s, y - 250 * s, x + 20 * s, y + 20 * s, paint(INK, 1, stroke=6))
    tip = skia.Path(); tip.moveTo(x + 30 * s, y - 285 * s); tip.lineTo(x + 18 * s, y - 245 * s); tip.lineTo(x + 42 * s, y - 245 * s); tip.close()
    cv.drawPath(tip, paint('#d9dde4', 1)); cv.drawPath(tip, paint(INK, 1, stroke=3))
    cv.drawCircle(x - 6 * s, y - 130 * s, 46 * s, paint('#8a2a2a')); cv.drawCircle(x - 6 * s, y - 130 * s, 46 * s, paint(INK, 1, stroke=5))
    cv.drawCircle(x - 6 * s, y - 130 * s, 12 * s, paint('#e8c14a'))


def mountains(cv, t=0.0, snow_a=1.0):
    sky(cv, [(0, '#16213b', 1), (1, '#6a7fa6', 1)])
    for i, (cx, h, w, col) in enumerate(((200, 900, 900, '#3b4a6b'), (760, 1100, 1000, '#2c3a58'), (1100, 800, 800, '#46587c'))):
        p = skia.Path(); p.moveTo(cx - w / 2, 1300); p.lineTo(cx, 1300 - h); p.lineTo(cx + w / 2, 1300); p.close()
        cv.drawPath(p, paint(col)); cv.drawPath(p, paint(INK, 1, stroke=6))
        cap = skia.Path(); cap.moveTo(cx - w * 0.14, 1300 - h * 0.74); cap.lineTo(cx, 1300 - h); cap.lineTo(cx + w * 0.14, 1300 - h * 0.74)
        cap.lineTo(cx + w * 0.05, 1300 - h * 0.8); cap.lineTo(cx - w * 0.03, 1300 - h * 0.72); cap.close()
        cv.drawPath(cap, paint('#f4f7ff', snow_a))
    for k in range(3):
        cx = 170 + k * 420 + 40 * math.sin(t * 0.3 + k)
        for dx, dy, r in ((0, 0, 70), (70, 10, 55), (-70, 12, 50)):
            cv.drawCircle(cx + dx, 240 + 90 * k + dy, r, paint('#ffffff', 0.22))
    cv.drawRect(skia.Rect.MakeXYWH(0, 1300, W, H - 1300), paint(shader=linear(0, 1300, 0, H, [(0, '#f4f7ff', 1), (1, '#c3cee3', 1)])))
    cv.drawLine(0, 1300, W, 1300, paint(INK, 1, stroke=6))
    for px, ps in ((70, 0.9), (210, 0.6), (900, 0.75), (1020, 1.0)):
        pine(cv, px, 1320 + 10 * ps, ps)
    for rx in (330, 640, 760):
        cv.drawOval(skia.Rect.MakeXYWH(rx, 1620, 130, 34), paint('#aab6cf')); cv.drawOval(skia.Rect.MakeXYWH(rx, 1620, 130, 34), paint(INK, 1, stroke=4))


def c1(cv, t):
    sky(cv, [(0, '#0b1020', 1), (1, '#2a3558', 1)])
    random.seed(4)
    for _ in range(60):
        cv.drawCircle(random.uniform(0, W), random.uniform(0, 1000), random.uniform(2, 5), paint('#ffffff', 0.5 + 0.5 * math.sin(t * 5 + _)))
    cv.drawCircle(820, 420, 120, paint('#fff3c8', 0.9)); cv.drawCircle(820, 420, 190, paint(shader=radial(820, 420, 200, [(0, '#fff3c8', 0.25), (1, '#fff3c8', 0)])))
    ridge(cv, 1050, 420, '#34406a', 11, 110, True)
    ridge(cv, 1170, 300, '#232c4c', 12, 80)
    forest(cv, 1260, 26, 5, 0.55, '#0f1f1c')
    for k in range(5):
        cv.drawCircle(150 + k * 220, 1180, 7, paint('#ffb347', 0.5 + 0.5 * math.sin(t * 7 + k)))   # distant camp fires
    cv.drawRect(skia.Rect.MakeXYWH(0, 1250, W, H - 1250), paint(shader=linear(0, 1250, 0, H, [(0, '#242838', 1), (1, '#10131c', 1)])))
    ground_detail(cv, 1250, 21)
    cv.drawLine(0, 1250, W, 1250, paint(INK, 1, stroke=6))
    cv.save(); push(cv, t, 0, 2.8, 1.0, 1.25, 540, 900, 6)
    elephant(cv, 640 + 60 * e_io(seg(t, 0, 2.8)), 1250, 0.8, 1, t)
    for i in range(4):
        spear_man(cv, -70 + i * 85 + 60 * e_io(seg(t, 0, 2.8)), 1250 + 8 * (i % 2), t, i, 0.9)
    hannibal(400 + 70 * e_io(seg(t, 0, 2.8)), 1250, 1.5, 1, walk_pose(t * 1.6)).draw(cv)
    for tx in (120, 960):
        cv.drawRect(skia.Rect.MakeXYWH(tx - 5, 1000, 10, 250), paint('#4a3426'))
        fire(cv, t, tx, 1000, 0.5, seed=tx)
    cv.restore()
    stamp(cv, '218 BC', t, wt('bc') - 0.05, 360, 170, '#ffd84a')
    vignette(cv, 0.5)


def c2(cv, t):
    sky(cv, [(0, '#3b1213', 1), (1, '#8a2a24', 1)])
    ridge(cv, 1000, 250, '#4a1a1a', 21, 120)
    army_sil(cv, 1130, 38, 3, t, '#2a0c0e', 0.55)
    ridge(cv, 1250, 120, '#2a0f10', 22, 70)
    smoke_column(cv, t, 150, 1200, 1.0, seed=5); smoke_column(cv, t, 930, 1200, 1.0, seed=6)
    cv.drawRect(skia.Rect.MakeXYWH(0, 1300, W, H - 1300), paint('#2a1210'))
    ground_detail(cv, 1300, 22, '#000000', 30, 0.3)
    cv.save(); push(cv, t, 2.75, 4.1, 1.0, 1.4, 540, 1000, 10)
    rays(cv, t, 540, 900, 26, 0.35)
    elephant(cv, 400, 1300, 1.7, 1, t, mad=1.0)
    cv.restore()
    stamp(cv, 'WAR ELEPHANTS', t, wt('war') - 0.05, 340, 130, '#ffffff')
    vignette(cv, 0.6)


def c3(cv, t):
    mountains(cv, t)
    cv.save(); push(cv, t, 4.05, 5.1, 1.0, 1.3, 540, 800, 8)
    elephant(cv, 300 + 300 * seg(t, 4.05, 5.1), 1300, 0.45, 1, t)
    cv.restore()
    snow(cv, t, 200, k=1.0)
    stamp(cv, 'THE ALPS', t, wt('alps') - 0.05, 330, 170, '#ffffff', under='#1f6fd1')
    draw_text(cv, 'HANNIBAL', W / 2, 560, TF_TITLE, 120, '#ff5a4a', seg(t, wt('hannibal'), wt('hannibal') + 0.15), stroke=10)
    vignette(cv, 0.5)


def c4(cv, t):
    sky(cv, [(0, '#0f0a14', 1), (1, '#5a1c1c', 1)])
    random.seed(9)
    for _ in range(40):
        cv.drawCircle(random.uniform(0, W), random.uniform(0, 700), 3, paint('#ffffff', 0.6))
    ridge(cv, 1000, 260, '#2a1424', 31, 100)
    for tx, tw in ((90, 260), (330, 200), (790, 220), (1000, 280)):
        tent(cv, tx, 1250, tw)
    for fx in (250, 880):
        fire(cv, t, fx, 1250, 1.0, seed=fx)
    cv.drawRect(skia.Rect.MakeXYWH(0, 1250, W, H - 1250), paint('#2a1a16')); cv.drawLine(0, 1250, W, 1250, paint(INK, 1, stroke=6))
    ground_detail(cv, 1250, 41, '#000000', 30, 0.3)
    cv.save(); push(cv, t, 5.0, 6.45, 1.0, 1.4, 540, 1000, 8)
    cape = skia.Path(); cape.moveTo(470, 740); cape.quadTo(300 + 20 * math.sin(t * 3), 1000, 330 + 30 * math.sin(t * 3 + 1), 1300); cape.lineTo(600, 1250); cape.lineTo(560, 760); cape.close()
    cv.drawPath(cape, paint('#7a1c1c')); cv.drawPath(cape, paint(INK, 1, stroke=6))
    cv.drawLine(860, 520, 860, 1250, paint(INK, 1, stroke=8))
    bn = skia.Path(); bn.moveTo(860, 540); bn.lineTo(1040 + 14 * math.sin(t * 5), 600); bn.lineTo(860, 700); bn.close()
    cv.drawPath(bn, paint('#d42f2f')); cv.drawPath(bn, paint(INK, 1, stroke=5))
    cv.drawCircle(930, 610, 16, paint('#e8c14a'))
    f = hannibal(540, 1250, 3.0, 1, standing(), eyes='open', mouth='flat', brow=0.6)
    f.draw(cv)
    cv.drawLine(640, 905, 668, 925, paint('#14151a', 1, stroke=10))
    cv.restore()
    stamp(cv, "ROME'S NIGHTMARE", t, wt('nightmare') - 0.05, 400, 110, '#ffffff')
    vignette(cv, 0.6)


def c5(cv, t):
    mountains(cv, t)
    snow(cv, t, 260, k=1.0)
    for i in range(5):
        elephant(cv, 120 + i * 240 + 40 * math.sin(t * 2 + i), 1300 + 20 * (i % 2), 0.42, 1, t + i * 0.3)
    n = int(37 * e_out(seg(t, 6.43, 7.3)))
    draw_text(cv, str(n), W / 2, 700, TF_TITLE, 330, '#ffd84a', 1, stroke=14, shadow=0.7)
    draw_text(cv, 'ELEPHANTS', W / 2, 820, TF_TITLE, 120, '#ffffff', seg(t, wt('elephants'), wt('elephants') + 0.15), stroke=10)
    vignette(cv, 0.5)


def c6(cv, t):
    mountains(cv, t)
    snow(cv, t, 380, wind=300, fall=260, k=1.4)
    cv.drawRect(skia.Rect.MakeXYWH(0, 1000, 520, 920), paint('#c9d3e6')); cv.drawLine(520, 1000, 520, H, paint(INK, 1, stroke=6))
    cv.drawRect(skia.Rect.MakeXYWH(520, 1000, 70, 920), paint(shader=linear(520, 0, 590, 0, [(0, '#6b6f7a', 1), (1, '#454955', 1)])))
    for k in range(9):
        cv.drawLine(522, 1060 + k * 95, 588, 1040 + k * 95, paint(INK, 0.5, stroke=4))
    ridge(cv, 1700, 200, '#8f9bb5', 61, 100, True, 1.0, 590, 1180)
    forest(cv, 1010, 10, 8, 0.5, '#1f4a3a', 0, 500)
    for k in range(10):
        rx = 560 + 20 * ((k * 37) % 5); ry = 1100 + (e_in(seg(t, 8.1 + 0.05 * k, 8.95)) * (500 + 20 * k))
        cv.drawCircle(rx + 8 * k, ry, 9 + k % 3 * 3, paint('#8c8f99', 0.9 if ry > 1100 else 0))
    fall = e_in(seg(t, 8.2, 8.95))
    el = elephant
    cv.save(); cv.translate(0, 0)
    cv.save(); cv.translate(380 + 300 * fall, 1000 + 700 * fall); cv.rotate(0.9 * fall)
    elephant(cv, 0, 0, 0.45, 1, t)
    cv.restore(); cv.restore()
    draw_text(cv, 'SNOW. CLIFFS.', W / 2, 480, TF_TITLE, 120, '#ffffff', seg(t, wt('snow'), wt('snow') + 0.15), stroke=10)
    stamp(cv, 'FREEZING', t, wt('freezing') - 0.05, 720, 190, '#7fd0ff', under='#1f6fd1')
    grade(cv, '#5aa0ff', 0.18)
    vignette(cv, 0.5)


def c7(cv, t):
    sky(cv, [(0, '#12141c', 1), (1, '#3a4258', 1)])
    ridge(cv, 1000, 380, '#3c4766', 71, 100, True)
    ridge(cv, 1150, 240, '#29324d', 72, 80)
    forest(cv, 1280, 22, 7, 0.6, '#10201f')
    cv.drawRect(skia.Rect.MakeXYWH(0, 1280, W, H - 1280), paint(shader=linear(0, 1280, 0, H, [(0, '#dfe6f3', 1), (1, '#9fabc4', 1)])))
    cv.drawLine(0, 1280, W, 1280, paint(INK, 1, stroke=6))
    snow(cv, t, 160, k=0.8)
    for k in range(6):                       # dropped shields, broken spears, footprints
        sx = 120 + k * 170
        cv.drawCircle(sx, 1420 + 30 * (k % 2), 38, paint('#8a2a2a')); cv.drawCircle(sx, 1420 + 30 * (k % 2), 38, paint(INK, 1, stroke=4))
        cv.drawLine(sx + 40, 1380, sx + 120, 1440 + 20 * (k % 2), paint(INK, 1, stroke=5))
        for f in range(4):
            cv.drawOval(skia.Rect.MakeXYWH(sx - 20 + f * 34, 1560 + 24 * (f % 2), 16, 8), paint('#6d778f', 0.6))
    u = e_io(seg(t, 9.3, 9.9))
    cv.drawRect(skia.Rect.MakeXYWH(100, 700, 880, 120), paint('#222733')); cv.drawRect(skia.Rect.MakeXYWH(100, 700, 880, 120), paint(INK, 1, stroke=6))
    cv.drawRect(skia.Rect.MakeXYWH(100, 700, 880 * lerp(1.0, 0.45, u), 120), paint('#e0483a'))
    draw_text(cv, 'HIS ARMY', W / 2, 650, TF_TITLE, 90, '#ffffff', 1, stroke=8)
    for i in range(8):
        alive = i < 4 or u < 0.5 + 0.06 * i
        if alive:
            Fig(150 + i * 110, 1250 - 18 * abs(math.sin(t * 6 + i)), 0.9, 1, uniform='#b33a3a', helmet='hair', pose=walk_pose(t * 1.5 + i * 0.1), hat_col='#2b1c12').draw(cv)
    stamp(cv, 'LOST HALF', t, wt('half') - 0.05, 430, 200, '#ff5a4a')
    vignette(cv, 0.55)


def roman(cv, bx, h, w=150, col='#d8cfbd'):
    cv.drawRect(skia.Rect.MakeXYWH(bx - w / 2, 1300 - h, w, h), paint(col)); cv.drawRect(skia.Rect.MakeXYWH(bx - w / 2, 1300 - h, w, h), paint(INK, 1, stroke=6))
    if h > 150:
        rf = skia.Path(); rf.moveTo(bx - w / 2 - 14, 1300 - h); rf.lineTo(bx, 1300 - h - 55); rf.lineTo(bx + w / 2 + 14, 1300 - h); rf.close()
        cv.drawPath(rf, paint('#b0583a')); cv.drawPath(rf, paint(INK, 1, stroke=5))
        for k in range(4):
            cv.drawRect(skia.Rect.MakeXYWH(bx - w / 2 + 14 + k * (w - 48) / 3, 1300 - h + 18, 12, h - 18), paint('#f4efe2')); cv.drawRect(skia.Rect.MakeXYWH(bx - w / 2 + 14 + k * (w - 48) / 3, 1300 - h + 18, 12, h - 18), paint(INK, 1, stroke=3))


def c8(cv, t):
    sky(cv, [(0, '#2a0f10', 1), (1, '#b04a1c', 1)])
    cv.drawCircle(300, 560, 90, paint('#ffd9a0', 0.55))
    ridge(cv, 1050, 230, '#6a2c1a', 81, 90)
    arches(cv, 0, 560, 1300, 170)
    smoke_column(cv, t, 860, 1290, 1.0, seed=3); smoke_column(cv, t, 300, 1130, 0.7, seed=4)
    fire(cv, t, 420, 1135, 0.5, seed=7)
    forest(cv, 1300, 8, 9, 0.7, '#2a1a12', 0, 560)
    cv.drawRect(skia.Rect.MakeXYWH(0, 1300, W, H - 1300), paint('#3a2a22')); cv.drawLine(0, 1300, W, 1300, paint(INK, 1, stroke=6))
    ground_detail(cv, 1300, 82, '#000000', 40, 0.3)
    crush = seg(t, 11.0, 11.5)
    roman(cv, 620, 300 - 220 * crush, 170); roman(cv, 800, 340 - 250 * crush, 170); roman(cv, 980, 260 - 120 * crush, 150)
    cv.drawLine(980, 1040, 980, 880, paint(INK, 1, stroke=6))
    fl = skia.Path(); fl.moveTo(980, 880); fl.lineTo(1050, 900 + 8 * math.sin(t * 6)); fl.lineTo(980, 925); fl.close()
    cv.drawPath(fl, paint('#d42f2f')); cv.drawPath(fl, paint(INK, 1, stroke=4))
    for i in range(3):
        px = 700 + i * 120 + 160 * seg(t, 11.2, 13.2)
        Fig(px, 1300 - 10 * abs(math.sin(t * 8 + i)), 0.8, 1, uniform='#e8e0cf', helmet='hair', eyes='wide', mouth='open', brow=0.5, pose=run_pose(t * 1.8 + i * 0.2, 0.8), hat_col='#3b2a1e').draw(cv)
    cv.save(); push(cv, t, 10.4, 12.6, 1.0, 1.25, 540, 1000, 14 if crush > 0 else 0)
    elephant(cv, 120 + 420 * e_io(seg(t, 10.4, 11.6)), 1300, 0.7, 1, t * 1.5, mad=1.0)
    cv.restore()
    explosion(cv, t, 11.1, 700, 1150, 1.0, seed=2)
    stamp(cv, 'CRUSHED ROME', t, wt('crushed') - 0.05, 460, 130, '#ffffff')
    vignette(cv, 0.55)


def cEnd(cv, t):
    sky(cv, [(0, '#0d0406', 1), (1, '#2a0a0e', 1)])
    ridge(cv, 1250, 450, '#3a1a24', 91, 110, True); ridge(cv, 1400, 260, '#12060a', 92, 80)
    forest(cv, 1420, 22, 3, 0.7, '#0a0508')
    elephant(cv, 300, 1500, 0.9, 1, t)
    u = seg(t, TEND, TEND + 0.3)
    draw_text(cv, 'HANNIBAL', W / 2, 560, TF_TITLE, 150, '#f3ede2', u, stroke=12)
    draw_text(cv, 'VS ROME, 218 BC', W / 2, 680, TF_TITLE, 80, '#ff6a4a', u, stroke=8)
    vignette(cv, 0.5)


SCENES = [
    (0.0, 2.76, c1, None), (2.76, 4.05, c2, None), (4.05, 5.0, c3, None), (5.0, 6.43, c4, None),
    (6.43, 7.79, c5, None), (7.79, 8.99, c6, None), (8.99, 10.42, c7, None), (10.42, TEND, c8, None),
    (TEND, DUR + 0.5, cEnd, 'fade'),
]
NO_CAPTIONS = [(TEND, DUR + 2)]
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
