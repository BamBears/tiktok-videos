"""Episode 13 (sm13): Hiroo Onoda, the soldier who kept fighting until 1974 (~78 s)."""
import json, math, os, random, sys
sys.path.insert(0, '/home/claude/ep')
import skia
from stick import *

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
TEND = TM['duration'] - 0.9
DUR = TM['duration'] + 1.0

def wt(word, n=0):
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.,?!:').lower() == word.lower():
                if k == n: return w['s']
                k += 1
    raise KeyError(word)

def ls(i): return TM['lines'][i]['s']

RED = '#b33a3a'
_t0 = 0.0

def rect(cv, x, y, w, h, col, a=1.0, ol=5):
    r = skia.Rect.MakeXYWH(x, y, w, h); cv.drawRect(r, paint(col, a))
    if ol: cv.drawRect(r, paint(INK, a, stroke=ol))
def oval(cv, x, y, w, h, col, a=1.0, ol=5):
    r = skia.Rect.MakeXYWH(x, y, w, h); cv.drawOval(r, paint(col, a))
    if ol: cv.drawOval(r, paint(INK, a, stroke=ol))
def circ(cv, x, y, r, col, a=1.0, ol=5):
    cv.drawCircle(x, y, r, paint(col, a))
    if ol: cv.drawCircle(x, y, r, paint(INK, a, stroke=ol))
def poly(cv, pts, col, a=1.0, ol=5):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); cv.drawPath(p, paint(col, a))
    if ol: cv.drawPath(p, paint(INK, a, stroke=ol))
def line(cv, x0, y0, x1, y1, col=INK, w=8, a=1.0):
    cv.drawLine(x0, y0, x1, y1, paint(col, a, stroke=w))
def txt(cv, s, x, y, size, col='#ffffff', a=1.0, st=10):
    draw_text(cv, s, x, y, TF_TITLE, size, col, a, stroke=st, shadow=0.6)
def pop(cv, t, t0, s, x, y, size, col='#ffffff', rot=-3):
    if t < t0: return
    k = e_back(seg(t, t0, t0 + 0.22))
    cv.save(); cv.translate(x, y); cv.scale(k, k); cv.rotate(rot); txt(cv, s, 0, 0, size, col, st=14); cv.restore()

def cam(cv, t, z0=1.0, z1=1.12, cx=540, cy=900, sh=0.0, d=2.4):
    z = lerp(z0, z1, e_out(seg(t, _t0, _t0 + d)))
    cv.translate(cx + sh * wobble(t, 3, 11), cy + sh * wobble(t, 9, 11)); cv.scale(z, z); cv.translate(-cx, -cy)

def man(cv, x, yg, s=1.6, face=1, col=RED, hat='hair', pose=None, hc='#2b1c12', **kw):
    f = Fig(x, yg - 122 * s, s, face, uniform=col, helmet=hat, pose=pose or standing(), hat_col=hc, **kw)
    f.draw(cv); return f

def bubble(cv, t, t0, s, x, y, size=70, tail=-1):
    if t < t0: return
    k = e_back(seg(t, t0, t0 + 0.2))
    w = text_w(s, TF_TITLE, size) + 70
    cv.save(); cv.translate(x, y); cv.scale(k, k)
    poly(cv, [(tail * 30, 40), (tail * 90, 40), (tail * 110, 115)], '#ffffff', 1, 5)
    r = skia.Rect.MakeXYWH(-w / 2, -size * 0.85, w, size * 1.4)
    cv.drawRoundRect(r, 34, 34, paint('#ffffff')); cv.drawRoundRect(r, 34, 34, paint(INK, stroke=6))
    draw_text(cv, s, 0, size * 0.22, TF_TITLE, size, INK)
    cv.restore()

def wa(i, word, n=0):
    k = 0
    for w in TM['lines'][i]['words']:
        if w['w'].strip('.,?!:').lower() == word.lower():
            if k == n: return w['s']
            k += 1
    raise KeyError((i, word))

BROWN = '#8d5a3b'
CLOTH = ('#e0503a', '#f2b134', '#3f8fd0', '#8a4fb0', '#2f9e6e', '#e87b2f')
GRASS = '#3f7f3a'

# ---------------------------------------------------------------- people, props
def v(cv, x, yg, s=1.6, face=1, col='#e0503a', pose=None, eyes='open', mouth='flat', brow=0.0, rot=0.0):
    f = Fig(x, yg - 122 * s, s, face, uniform=col, helmet='hair', pose=pose or standing(), hat_col='#17100c',
            eyes=eyes, mouth=mouth, brow=brow)
    f.skin = BROWN
    if eyes != 'wide':
        f.ink = INK
    if rot:
        f.rot = rot; f.pivot = (x, yg - 14 * s)
    f.draw(cv)
    if eyes in ('open', 'closed', 'dead') or mouth in ('flat', 'open', 'smile', 'frown'):
        pass
    return f

def lying(cv, x, yg, s=1.4, face=1, col='#3f8fd0', blanket=False):
    oval(cv, x - 190 * s, yg - 26 * s, 380 * s, 50 * s, '#000000', 0.25, 0)
    v(cv, x + face * 120 * s, yg - 6, s, face, col, eyes='closed', mouth='flat', rot=-face * 1.52)
    if blanket:
        r = skia.Rect.MakeXYWH(x - 120 * s, yg - 70 * s, 220 * s, 74 * s)
        cv.drawRoundRect(r, 30, 30, paint('#b9a98c')); cv.drawRoundRect(r, 30, 30, paint(INK, stroke=5))
        for k in range(1, 4): line(cv, x - 120 * s + k * 55 * s, yg - 68 * s, x - 120 * s + k * 55 * s, yg + 2 * s, '#8f8068', 6)

def palm(cv, x, y, s, t=0.0, col='#2f6b34'):
    p = skia.Path(); p.moveTo(x, y); p.quadTo(x + 34 * s, y - 130 * s, x + 14 * s, y - 250 * s)
    cv.drawPath(p, paint(INK, stroke=30 * s)); cv.drawPath(p, paint('#7a5a36', stroke=20 * s))
    hx, hy = x + 14 * s, y - 250 * s
    for i, a in enumerate((-3.0, -2.4, -1.7, -0.9, -0.2, 0.4)):
        sw = 0.05 * math.sin(t * 2 + i)
        ex, ey = hx + math.cos(a + sw) * 140 * s, hy + math.sin(a + sw) * 90 * s + 40 * s
        q = skia.Path(); q.moveTo(hx, hy); q.quadTo((hx + ex) / 2, hy - 80 * s, ex, ey); q.quadTo((hx + ex) / 2, hy - 30 * s, hx, hy)
        cv.drawPath(q, paint(col)); cv.drawPath(q, paint(INK, stroke=4))

def hut(cv, x, y, s=1.0, lit=False, wall='#b97a4a'):
    rect(cv, x - 90 * s, y - 120 * s, 180 * s, 120 * s, wall, 1, 5)
    poly(cv, [(x - 130 * s, y - 112 * s), (x, y - 240 * s), (x + 130 * s, y - 112 * s)], '#c9a14e', 1, 6)
    for k in range(-4, 5): line(cv, x, y - 232 * s, x + k * 28 * s, y - 118 * s, '#8a6a2c', 4)
    rect(cv, x - 28 * s, y - 82 * s, 56 * s, 82 * s, '#ffc65a' if lit else '#3a2416', 1, 4)
    if lit: cv.drawCircle(x, y - 40 * s, 80 * s, paint('#ffb040', 0.22, blur=34))
    rect(cv, x + 44 * s, y - 90 * s, 30 * s, 26 * s, '#ffc65a' if lit else '#3a2416', 1, 4)

def tree(cv, x, y, s, col='#2c5e2e'):
    rect(cv, x - 10 * s, y - 70 * s, 20 * s, 70 * s, '#5a3f26', 1, 3)
    for dx, dy, r in ((-40, -90, 46), (40, -92, 44), (0, -130, 56)):
        circ(cv, x + dx * s, y + dy * s, r * s, col, 1, 4)

def hills(cv, y, amp, col, seed, step=170):
    r = random.Random(seed); pts = [(-200, H)]; x = -200
    while x < W + 300:
        pts.append((x, y - r.uniform(0.2, 1.0) * amp)); x += step
    pts.append((x, H))
    c = catmull(pts[1:-1], 8)
    poly(cv, [(-200, H)] + c + [(x, H)], col, 1, 4)

def clouds(cv, t, y=260, a=0.8, col='#ffffff'):
    for k in range(4):
        cx = (k * 370 + 45 * t) % 1500 - 200
        for dx, dy, r in ((0, 0, 55), (62, 14, 40), (-62, 16, 38)):
            cv.drawCircle(cx + dx, y + 80 * (k % 2) + dy, r, paint(col, a))

def birds(cv, t, y=560, n=4):
    for i in range(n):
        x = (t * 130 + i * 110) % 1300 - 100; yy = y + 30 * math.sin(t * 2 + i) + i * 24
        f = 14 * math.sin(t * 11 + i)
        line(cv, x - 26, yy - f, x, yy, INK, 6); line(cv, x, yy, x + 26, yy - f, INK, 6)

def grass(cv, y, seed=5, col='#2a5a28'):
    r = random.Random(seed)
    for i in range(80):
        x = r.uniform(0, W); yy = r.uniform(y + 20, H - 40); s = 0.6 + (yy - y) / 600
        for dx in (-12, 0, 12): line(cv, x, yy, x + dx * s, yy - 26 * s, col, 5)
    for i in range(14):
        x = r.uniform(0, W); yy = r.uniform(y + 30, H - 80); w = r.uniform(24, 60)
        oval(cv, x, yy, w, w * 0.5, '#8a8578', 1, 3)

def water(cv, t, y0, y1, col, hi='#bfe8ff', x0=-200, x1=W + 200):
    r = skia.Rect.MakeLTRB(x0, y0, x1, y1)
    cv.drawOval(r, paint(col)); cv.drawOval(r, paint(INK, stroke=8))
    rr = random.Random(9)
    for i in range(36):
        x = rr.uniform(max(0, x0) + 120, min(W, x1) - 120); y = rr.uniform(y0 + 0.25 * (y1 - y0), y1 - 0.25 * (y1 - y0))
        x += 18 * math.sin(t * 1.7 + i)
        line(cv, x - 34, y, x + 34, y, hi, 5, 0.55)

def cow(cv, x, yg, s=1.0, down=False, col='#f4efe2', face=1):
    cv.save(); cv.translate(x, yg); cv.scale(face * s, s)
    if down: cv.translate(0, -60); cv.rotate(180)
    else: cv.translate(0, -120)
    for lx in (-80, -45, 45, 80): line(cv, lx, 30, lx, 120, INK, 28); line(cv, lx, 30, lx, 112, col, 16)
    oval(cv, -115, -55, 230, 115, col, 1, 7)
    oval(cv, -60, -40, 66, 46, '#6b4a33', 1, 0); oval(cv, 30, -5, 50, 40, '#6b4a33', 1, 0)
    circ(cv, 135, -48, 46, col, 1, 7)
    for sx in (-1, 1): line(cv, 135 + sx * 20, -88, 135 + sx * 42, -118, INK, 10)
    if down:
        for ex in (122, 155):
            line(cv, ex - 8, -62, ex + 8, -46, INK, 6); line(cv, ex - 8, -46, ex + 8, -62, INK, 6)
    else:
        circ(cv, 124, -56, 7, INK, 1, 0); circ(cv, 154, -56, 7, INK, 1, 0)
    oval(cv, 112, -36, 56, 30, '#e9b0b0', 1, 5)
    line(cv, -112, -30, -145, 30, INK, 9)
    cv.restore()

# ---------------------------------------------------------------- episode 13 helpers
OLIVE = '#6f7d3c'
TAN = '#b99a63'
YEL = '#ffd84a'
FARM = ('#d9573f', '#3f8fd0', '#e8a53a', '#8a4fb0')

def wa(i, word, n=0):
    k = 0
    for w in TM['lines'][i]['words']:
        if w['w'].strip(".,?!:'").lower() == word.lower():
            if k == n: return w['s']
            k += 1
    raise KeyError((i, word))

def T(cv, t, t0, s, y=300, size=130, col='#ffffff', x=540, rot=-3):
    pop(cv, t, t0, s, x, y, size, col, rot)

def stars(cv, t, n=110, h=800):
    r = random.Random(4)
    for i in range(n):
        cv.drawCircle(r.uniform(0, W), r.uniform(0, h), r.uniform(1.2, 4), paint('#ffffff', 0.35 + 0.6 * abs(math.sin(t * 2 + i))))

def vines(cv, t, col='#1f5a2a'):
    for i, x in enumerate((30, 120, 960, 1050)):
        p = skia.Path(); p.moveTo(x, -20)
        ln = 260 + 90 * (i % 3); sw = 22 * math.sin(t * 1.6 + i)
        p.quadTo(x + 40, ln * 0.5, x + sw, ln)
        cv.drawPath(p, paint(col, stroke=11))
        for k in range(1, 6):
            u = k / 6
            oval(cv, x + sw * u - 8 + (14 if k % 2 else -34), ln * u, 40, 20, col, 1, 3)

PAL = {
    'day':   ([(0, '#59b0e8', 1), (0.6, '#cfeeff', 1), (1, '#eaf7da', 1)], '#6f9d97', '#3f7f4a', '#2f6b34', '#4c7a38', '#2a5a28'),
    'dusk':  ([(0, '#3a2a5a', 1), (0.45, '#d8663f', 1), (0.75, '#ffb45a', 1), (1, '#ffd98a', 1)], '#6a4a62', '#3d4a35', '#263a26', '#4a4a2a', '#2c3018'),
    'night': ([(0, '#050a1e', 1), (0.55, '#172a52', 1), (1, '#2e3f66', 1)], '#1d2c48', '#173428', '#0f2519', '#1c3526', '#10281a'),
    'rain':  ([(0, '#2c3540', 1), (1, '#76858c', 1)], '#56686c', '#2f5240', '#20402c', '#3c5236', '#23381f'),
}

def jungle(cv, t, mode='day', gy=1000, palms=True):
    sk, far, mid, can, ground, blade = PAL[mode]
    sky(cv, sk)
    if mode == 'night':
        stars(cv, t)
        cv.drawCircle(860, 240, 110, paint('#cfe0ff', 0.35, blur=40)); circ(cv, 860, 240, 62, '#eef2ff', 1, 0)
    elif mode in ('day', 'dusk'):
        cv.drawCircle(880, 260, 120, paint('#fff2a8', 0.5, blur=40)); circ(cv, 880, 260, 66, '#ffe36b', 1, 0)
        clouds(cv, t, 300, 0.75)
    else:
        for k in range(6): billow(cv, 100 + 190 * k, 170, 380, 180, t, k, '#8b979e', '#4a545c', 12, 0.9)
    hills(cv, gy - 250, 260, far, 3, 190)
    hills(cv, gy - 120, 160, mid, 8, 150)
    r = random.Random(21)
    for i in range(46):
        x = r.uniform(-40, W + 40); y = gy - 120 + r.uniform(0, 130)
        tree(cv, x, y, r.uniform(0.6, 1.05), can if i % 3 else mid)
    rect(cv, -200, gy, W + 400, H, ground, 1, 5)
    if palms:
        palm(cv, 50, gy + 210, 1.45, t, can); palm(cv, 1035, gy + 160, 1.25, t + 1, can)
    grass(cv, gy + 30, 5, blade)
    if mode == 'rain':
        rr = random.Random(2)
        for i in range(170):
            x = rr.uniform(-100, W + 100); y = (rr.uniform(0, H) + t * 2100) % H
            line(cv, x, y, x - 12, y + 52, '#d8ecf5', 3, 0.45)
    if mode == 'night':
        for i in range(16):
            x = (i * 173 + 40 * math.sin(t + i)) % W; y = 700 + (i * 97) % 600 + 20 * math.sin(t * 2 + i)
            cv.drawCircle(x, y, 14, paint('#e8ff7a', 0.35 * abs(math.sin(t * 3 + i)), blur=10))
            cv.drawCircle(x, y, 4, paint('#f4ffb0', abs(math.sin(t * 3 + i))))
    vines(cv, t, '#14301f' if mode == 'night' else '#2a6a30')

def ono(cv, x, yg, s=2.0, face=1, pose=None, eyes='open', mouth='flat', brow=-0.4, beard=False, old=False, rifle=True, rot=0.0):
    cv.drawOval(skia.Rect.MakeXYWH(x - 60 * s, yg - 8 * s, 120 * s, 20 * s), paint('#000000', 0.28))
    f = Fig(x, yg - 122 * s, s, face, uniform=OLIVE, helmet='cap', weapon='rifle_slung' if rifle else None,
            pose=pose or standing(), hat_col='#8a8a48', eyes=eyes, mouth=mouth, brow=brow)
    if rot: f.rot = rot; f.pivot = (x, yg - 14 * s)
    f.draw(cv)
    if (beard or old) and not rot:
        hx, hy = f.J['head']; r = 34 * s
        rr = random.Random(7)
        for i in range(46):
            a = rr.uniform(0.15, 1.55); d = r * rr.uniform(0.72, 1.0)
            px, py = hx + face * math.cos(a) * d, hy + math.sin(a) * d
            line(cv, px, py, px, py + 5 * s, '#9a9a9a' if old else '#2b2118', 2.2 * s)
    return f

def farmer(cv, x, yg, s=1.5, face=1, k=0, pose=None, eyes='open', mouth='flat', brow=0.3):
    f = man(cv, x, yg, s, face, FARM[k % 4], None, pose, eyes=eyes, mouth=mouth, brow=brow)
    hx, hy = f.J['head']; r = 34 * s
    poly(cv, [(hx - 1.7 * r, hy - 0.55 * r), (hx, hy - 1.75 * r), (hx + 1.7 * r, hy - 0.55 * r)], '#d8b060', 1, 5)
    return f

def gi(cv, x, yg, s=1.5, face=1, pose=None, eyes='open', mouth='flat', brow=-0.4):
    f = Fig(x, yg - 122 * s, s, face, uniform='#6a7a62', helmet=None, weapon='rifle_slung', pose=pose or standing(),
            eyes=eyes, mouth=mouth, brow=brow)
    f.draw(cv)
    hx, hy = f.J['head']; r = 34 * s
    p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(hx - 1.2 * r, hy - 1.35 * r, 2.4 * r, 2.0 * r), 180, 180); p.close()
    cv.drawPath(p, paint('#4f5f45')); cv.drawPath(p, paint(INK, stroke=4 * s))
    return f

def leaflet(cv, x, y, s=1.0, rot=0.0, words=('WAR IS', 'OVER')):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    rect(cv, -110, -140, 220, 280, '#f4ecd2', 1, 7)
    for i, wd in enumerate(words): draw_text(cv, wd, 0, -55 + 75 * i, TF_TITLE, 64, '#b3261e')
    for k in range(3): line(cv, -76, 62 + 24 * k, 76, 62 + 24 * k, '#8a8270', 6)
    cv.restore()

def photo(cv, x, y, s=1.0, rot=0.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    rect(cv, -130, -150, 260, 300, '#fbf8ee', 1, 7); rect(cv, -108, -128, 216, 216, '#c9b08a', 1, 4)
    for dx, sc in ((-52, 0.62), (8, 0.7), (62, 0.45)):
        man(cv, dx, 82, sc, 1, '#7a5a48', 'hair', mouth='smile')
    cv.restore()

def plane(cv, x, y, s=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    oval(cv, -150, -30, 300, 60, '#aab4bc', 1, 6)
    poly(cv, [(-20, -10), (-80, 80), (-30, 80), (60, -5)], '#8f9aa4', 1, 5)
    poly(cv, [(-140, -15), (-175, -80), (-130, -80), (-95, -20)], '#8f9aa4', 1, 5)
    for k in range(4): circ(cv, 20 + 30 * k, -8, 8, '#4a6a8a', 1, 3)
    line(cv, 152, -46, 152, 46, INK, 10)
    cv.restore()

def banana(cv, x, y, s=1.0, rot=0.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    p = skia.Path(); p.moveTo(-60, -10); p.quadTo(0, 55, 62, -22); p.quadTo(0, 18, -60, -10); p.close()
    cv.drawPath(p, paint('#ffd83a')); cv.drawPath(p, paint(INK, stroke=6))
    cv.restore()

def calyear(cv, t, t0, year, x=540, y=600, s=1.0):
    k = e_back(seg(t, t0, t0 + 0.28))
    if t < t0: return
    cv.save(); cv.translate(x, y); cv.scale(k * s, k * s); cv.rotate(-3)
    rect(cv, -250, -170, 500, 340, '#f7f4ea', 1, 12); rect(cv, -250, -170, 500, 100, '#d8432f', 1, 12)
    for dx in (-150, 150): line(cv, dx, -205, dx, -140, INK, 24)
    draw_text(cv, str(year), 0, 115, TF_TITLE, 210, INK)
    cv.restore()

def room(cv, t, wall='#d9c8a0', floor='#8a5a38'):
    sky(cv, [(0, wall, 1), (1, '#f0e2be', 1)])
    for i in range(12): line(cv, i * 100 + 30, 0, i * 100 + 30, 1100, '#cbb88e', 14)
    rect(cv, 70, 330, 280, 330, '#9fd8ee', 1, 12); line(cv, 210, 330, 210, 660, INK, 8); line(cv, 70, 495, 350, 495, INK, 8)
    hills(cv, 660, 90, '#6f9d97', 5, 90) if False else poly(cv, [(78, 652), (170, 540), (250, 610), (300, 570), (342, 652)], '#5d9a55', 1, 4)
    rect(cv, -200, 1100, W + 400, H, floor, 1, 6)
    for i in range(9): line(cv, i * 140 - 60, 1100, (i * 140 - 600) * 2 + 540, H, '#6f4428', 6)

def flag_jp(cv, t, x, y, s=1.0):
    line(cv, x, y - 20 * s, x, y + 360 * s, INK, 16 * s)
    w = 14 * math.sin(t * 4)
    poly(cv, [(x, y), (x + 250 * s, y + w), (x + 250 * s, y + 165 * s + w), (x, y + 165 * s)], '#ffffff', 1, 6)
    circ(cv, x + 125 * s, y + 83 * s + w / 2, 45 * s, '#d8342a', 1, 0)

def sword(cv, x, y, s=1.0, rot=0.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    p = skia.Path(); p.moveTo(-190, 4); p.quadTo(60, -34, 250, -50); p.quadTo(60, 4, -190, 32); p.close()
    cv.drawPath(p, paint('#dfe6ee')); cv.drawPath(p, paint(INK, stroke=7))
    line(cv, -200, -20, -188, 58, INK, 26); line(cv, -200, -20, -188, 58, '#c9a14e', 14)
    line(cv, -200, 20, -300, 38, INK, 40); line(cv, -200, 20, -296, 37, '#3a2416', 26)
    cv.restore()

def dagger(cv, x, y, s=1.0, rot=0.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    poly(cv, [(-20, -30), (170, -14), (230, 6), (170, 24), (-20, 34)], '#dfe6ee', 1, 7)
    rect(cv, -48, -52, 34, 108, '#c9a14e', 1, 7); rect(cv, -200, -26, 152, 56, '#6b2a20', 1, 7)
    for k in range(4): line(cv, -185 + 36 * k, -26, -165 + 36 * k, 30, '#c9a14e', 6)
    cv.restore()

def bullet(cv, x, y, s=1.0, rot=0.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    rect(cv, -14, -10, 28, 60, '#d9a93a', 1, 5)
    p = skia.Path(); p.moveTo(-14, -10); p.quadTo(-12, -44, 0, -56); p.quadTo(12, -44, 14, -10); p.close()
    cv.drawPath(p, paint('#c46a3a')); cv.drawPath(p, paint(INK, stroke=5))
    cv.restore()

def panda(cv, x, yg, s=1.0):
    cv.save(); cv.translate(x, yg); cv.scale(s, s)
    for d in (-1, 1): circ(cv, d * 62, -240, 34, '#161616', 1, 4)
    oval(cv, -110, -130, 220, 150, '#161616', 1, 6); oval(cv, -70, -120, 140, 130, '#f6f3ea', 1, 5)
    circ(cv, 0, -175, 88, '#f6f3ea', 1, 7)
    for d in (-1, 1): oval(cv, d * 36 - 22, -205, 44, 52, '#161616', 1, 0); circ(cv, d * 34, -180, 9, '#ffffff', 1, 0)
    oval(cv, -14, -150, 28, 18, '#161616', 1, 0)
    cv.restore()

def yeti(cv, t, x, yg, s=1.0):
    cv.save(); cv.translate(x, yg + 8 * math.sin(t * 7)); cv.scale(s, s)
    for d in (-1, 1):
        line(cv, d * 70, -240, d * 165, -330 + 25 * math.sin(t * 9 + d), INK, 62); line(cv, d * 70, -240, d * 165, -330 + 25 * math.sin(t * 9 + d), '#eef3f8', 46)
        line(cv, d * 40, -90, d * 56, 0, INK, 70); line(cv, d * 40, -90, d * 56, 0, '#eef3f8', 52)
    oval(cv, -105, -330, 210, 260, '#eef3f8', 1, 7); circ(cv, 0, -360, 82, '#eef3f8', 1, 7)
    oval(cv, -52, -385, 104, 90, '#9fb6c8', 1, 5)
    for d in (-1, 1): circ(cv, d * 22, -358, 9, INK, 1, 0)
    oval(cv, -20, -335, 40, 30, INK, 1, 0)
    cv.restore()

def cabin_island(cv, t, zoom):
    """map: Japan -> Lubang"""
    sky(cv, [(0, '#12406a', 1), (1, '#1f6a9a', 1)])
    for i in range(34):
        y = 60 + i * 56; x = (i * 263 + t * 40) % 1200 - 80
        line(cv, x, y, x + 90, y, '#6fb8e0', 6, 0.5)
    poly(cv, [(560, 420), (650, 330), (760, 250), (850, 180), (900, 230), (830, 330), (760, 380), (680, 470), (590, 500)], '#e0c07a', 1, 7)
    poly(cv, [(880, 120), (960, 80), (1000, 140), (930, 180)], '#e0c07a', 1, 7)
    poly(cv, [(330, 900), (420, 870), (470, 940), (430, 1020), (500, 1070), (460, 1110), (370, 1040), (320, 960)], '#5d9a55', 1, 7)
    for x, y, w, h in ((430, 1140, 90, 60), (520, 1180, 130, 110), (360, 1150, 60, 90)):
        oval(cv, x, y, w, h, '#5d9a55', 1, 6)
    circ(cv, 300, 1030, 24, '#ffd84a', 1, 6)

def shade_bg(cv, a=0.35, col='#000000'):
    cv.drawRect(skia.Rect.MakeWH(W, H), paint(col, a))

def graves(cv, t, n):
    for i in range(30):
        if i >= n: break
        x = 140 + (i % 6) * 160; y = 700 + (i // 6) * 112
        oval(cv, x - 52, y - 6, 104, 24, '#000000', 0.3, 0)
        line(cv, x, y, x, y - 88, INK, 24); line(cv, x, y, x, y - 88, '#c9a878', 14)
        line(cv, x - 32, y - 60, x + 32, y - 60, INK, 24); line(cv, x - 32, y - 60, x + 32, y - 60, '#c9a878', 14)

# ---------------------------------------------------------------- scenes
def s01(cv, t):   # hook
    cam(cv, t, 1.3, 1.04, 540, 950, 8, 1.8); jungle(cv, t, 'dusk')
    ono(cv, 540, 1250, 2.1, 1, eyes='wide', mouth='grit', brow=-0.8, beard=True)
    T(cv, t, 0.02, 'THE WAR ENDED...', 310, 120)
    T(cv, t, wa(0, 'World') - 0.1, 'HE DIDN\'T STOP', 450, 120, YEL)

def s02(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900, 10, 1.4); jungle(cv, t, 'day')
    ono(cv, 540, 1250, 1.75, 1, run_pose(t * 2.2), eyes='wide', mouth='open', beard=True)
    n = int(round(29 * seg(t, _t0, wa(0, 'years'))))
    txt(cv, str(n), 540, 480, 300, '#ff5a4a', st=18)
    T(cv, t, wa(0, 'years') - 0.1, 'EXTRA YEARS', 620, 110)

def s03(cv, t):
    cam(cv, t, 1.0, 1.14, 540, 950); room(cv, t)
    flag_jp(cv, t, 640, 320, 1.2)
    ono(cv, 450, 1230, 2.5, 1, eyes='open', mouth='smile', brow=0.0, rifle=False)
    T(cv, t, wa(1, 'Hiroo') - 0.1, 'HIROO ONODA', 240, 140, YEL)
    T(cv, t, wa(1, '1944') - 0.1, '1944', 830, 150, '#ffffff', 830)

def s04(cv, t):
    cam(cv, t, 1.0, 1.12, 420, 950, 0, 2.4); cabin_island(cv, t, 0)
    u = e_io(seg(t, _t0 + 0.1, wa(1, 'island') + 0.3))
    pts = [(700, 440), (640, 700), (480, 900), (318, 1016)]
    arrow(cv, pts, u, '#ff5a4a', 34, head=80)
    T(cv, t, _t0, 'JAPAN', 620, 110, '#ffffff', 830)
    T(cv, t, wa(1, 'island') - 0.1, 'PHILIPPINES', 1170, 100, '#ffffff', 760)

def s05(cv, t):
    cam(cv, t, 1.35, 1.0, 540, 1000, 0, 1.2); jungle(cv, t, 'day', 1050, palms=False)
    water(cv, t, 1090, 1260, '#2f8fd0')
    oval(cv, 250, 960, 580, 190, '#e8d08a', 1, 7); oval(cv, 300, 920, 480, 160, '#3f7f3a', 1, 6)
    palm(cv, 420, 1010, 1.2, t); palm(cv, 620, 1000, 1.0, t + 1)
    T(cv, t, wa(1, 'Lubang') - 0.15, 'LUBANG', 420, 220, YEL)
    T(cv, t, wa(1, 'Lubang') + 0.15, 'ISLAND', 600, 130)

def s06(cv, t):
    cam(cv, t, 1.05, 1.18, 540, 950); room(cv, t, '#b8a878')
    flag_jp(cv, t, 80, 250, 0.9)
    man(cv, 800, 1230, 2.3, -1, '#4f5a2c', 'cap', hc='#3f4820', brow=-0.6, mouth='open')
    ono(cv, 300, 1230, 2.1, 1, eyes='wide', brow=0.0, rifle=False)
    bubble(cv, t, wa(2, 'never') - 0.1, 'NEVER SURRENDER!', 560, 500, 80, 1)

def s07(cv, t):
    cam(cv, t, 1.15, 1.3, 540, 850); jungle(cv, t, 'dusk')
    man(cv, 700, 1240, 2.1, -1, '#4f5a2c', 'cap', hc='#3f4820', mouth='smile', brow=0.2)
    ono(cv, 340, 1240, 2.0, 1, mouth='smile', brow=0.0)
    bubble(cv, t, wa(2, 'because') - 0.05, "WE'LL COME BACK!", 600, 480, 88, 1)

def s08(cv, t):
    sh = 22 if t > wa(3, 'took') else 3
    cam(cv, t, 1.0, 1.1, 540, 900, sh, 1.6); jungle(cv, t, 'day', 1050)
    for i, x in enumerate((140, 350, 930)):
        gi(cv, x + 140 * seg(t, _t0, _t0 + 1.8), 1220 + 30 * (i % 2), 1.5, 1, walk_pose(t * 2 + i))
    explosion(cv, t, wa(3, 'took') - 0.05, 700, 980, 1.3, 2)
    T(cv, t, wa(3, 'Americans') - 0.1, 'AMERICANS LAND', 330, 120, YEL)

def s09(cv, t):
    cam(cv, t, 1.0, 1.15, 540, 950, 6, 1.6); jungle(cv, t, 'dusk')
    u = seg(t, _t0, _t0 + 2.2)
    for i in range(4):
        x = 130 + 210 * i + 260 * u
        ono(cv, x, 1215 + 24 * (i % 2), 1.45 if i < 3 else 1.6, 1, run_pose(t * 2.4 + i * 0.3), eyes='wide', mouth='open', brow=0.5)
    T(cv, t, wa(3, 'ran') - 0.1, 'RUN!!', 320, 220, '#ff5a4a')
    T(cv, t, wa(3, 'three') - 0.1, '1 + 3 MEN', 500, 120)

def s10(cv, t):
    cam(cv, t, 1.05, 1.15, 540, 1000); jungle(cv, t, 'day')
    ono(cv, 420, 1230, 2.2, 1, sit_pose(t), eyes='closed', mouth='smile', brow=0.0, beard=True)
    banana(cv, 560, 1000 + 16 * math.sin(t * 9), 1.3, -20)
    for i in range(9):
        d = (t * 0.7 + i / 9) % 1
        banana(cv, 130 + i * 105, -80 + 900 * d, 0.9, t * 140 + i * 60)
    T(cv, t, wa(4, 'bananas') - 0.1, 'BANANAS. AGAIN.', 380, 125, YEL)

def s11(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 1000, 8, 1.2); jungle(cv, t, 'night')
    hut(cv, 990, 1120, 0.9, True, '#6f4a34')
    u = e_io(seg(t, _t0, _t0 + 1.5))
    ono(cv, 620 - 380 * u, 1225, 1.8, -1, run_pose(t * 2.6), mouth='grit', beard=True)
    rect(cv, 650 - 380 * u - 50, 930, 130, 120, '#d8c08a', 1, 7); txt(cv, 'RICE', 665 - 380 * u, 1015, 54, INK, st=0)
    farmer(cv, 780, 1235, 1.7, -1, 0, eyes='wide', mouth='open', brow=0.8)
    pop(cv, t, _t0 + 0.2, '!!', 880, 700, 130, YEL)
    T(cv, t, wa(4, 'rice') - 0.1, 'STOLEN RICE', 390, 130)

def s12(cv, t):
    cam(cv, t, 1.0, 1.14, 540, 1000, 14 if t > wa(4, 'cows') else 2, 1.2); jungle(cv, t, 'day')
    cow(cv, 640, 1230, 1.35, down=t > wa(4, 'cows') + 0.05, face=-1)
    ono(cv, 240, 1220, 1.7, 1, eyes='open', mouth='grit', brow=-0.8, beard=True)
    muzzle_flash(cv, t, wa(4, 'cows') - 0.06, 340, 940, 0.12, 1.6)
    T(cv, t, wa(4, 'killed') - 0.1, 'RIP, COW', 360, 160, '#ff5a4a')

def s13(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900); jungle(cv, t, 'day')
    plane(cv, -100 + 900 * seg(t, _t0, _t0 + 2), 330, 1.0)
    r = random.Random(14)
    for i in range(12):
        d = seg(t, _t0 + i * 0.07, _t0 + 2.4 + i * 0.07)
        leaflet(cv, 100 + i * 82 + 40 * math.sin(t * 4 + i), 300 + d * r.uniform(500, 900), 0.45, 25 * math.sin(t * 3 + i))
    ono(cv, 540, 1240, 1.8, 1, eyes='wide', brow=0.4, beard=True)
    T(cv, t, wa(5, 'war') - 0.1, 'THE WAR IS OVER!', 560, 120, YEL)

def s14(cv, t):
    cam(cv, t, 1.0, 1.15, 540, 900, 12 if t > wa(5, 'trick') - 0.1 else 2, 1.3); jungle(cv, t, 'dusk')
    ono(cv, 300, 1230, 2.3, 1, eyes='open', mouth='grit', brow=-1.0, beard=True)
    leaflet(cv, 720, 830, 1.6, 6 + 4 * math.sin(t * 8))
    T(cv, t, wa(5, 'trick') - 0.1, 'FAKE NEWS!', 360, 190, '#ff5a4a')

def s15(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 850); jungle(cv, t, 'day')
    for i, (x, y, rr) in enumerate(((250, 620, -10), (545, 560, 6), (840, 640, 12))):
        d = e_out(seg(t, _t0 + 0.12 * i, _t0 + 1.1 + 0.12 * i))
        line(cv, x, -100 + (y - 40) * d, x, y * d - 150, '#ffffff', 4)
        photo(cv, x, -200 + (y + 200) * d, 0.95, rr + 5 * math.sin(t * 3 + i))
    ono(cv, 540, 1250, 1.6, 1, eyes='wide', brow=0.5, beard=True)
    T(cv, t, wa(6, 'letters') - 0.1, 'FROM HOME', 300, 140, YEL)

def s16(cv, t):
    cam(cv, t, 1.35, 1.55, 540, 900, 6, 1.4); jungle(cv, t, 'dusk')
    ono(cv, 420, 1600, 3.0, 1, eyes='open', mouth='frown', brow=-0.9, beard=True)
    photo(cv, 790, 860, 0.85, -8)
    if t > wa(6, 'fake') - 0.1:
        line(cv, 690, 760, 890, 960, '#d8231a', 34); line(cv, 890, 760, 690, 960, '#d8231a', 34)
    T(cv, t, wa(6, 'fake') - 0.1, 'NOPE.', 540, 180, '#ff5a4a')

def s17(cv, t):
    cam(cv, t, 1.3, 1.0, 540, 950, 4, 1.6); jungle(cv, t, 'night')
    ono(cv, 540, 1240, 2.2, 1, eyes='open', mouth='flat', brow=-0.9, beard=True)
    shade_bg(cv, 0.45 * seg(t, _t0, _t0 + 0.6), '#3a0505')
    T(cv, t, wa(7, 'dark') - 0.1, 'THE DARK PART', 360, 150, '#ff5a4a')

def s18(cv, t):
    cam(cv, t, 1.0, 1.08, 540, 950); jungle(cv, t, 'rain', 620, palms=False)
    u = seg(t, _t0, wa(7, 'local') - 0.1)
    n = int(round(30 * u))
    graves(cv, t, n)
    txt(cv, f'~{n}', 540, 420, 240, '#ff5a4a', st=16)
    T(cv, t, wa(7, 'local') - 0.1, 'LOCALS KILLED', 540, 110)

def s19(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 950); jungle(cv, t, 'day')
    u = seg(t, _t0, _t0 + 1.8)
    ono(cv, 300, 1230, 1.8, 1, eyes='wide', brow=0.6, beard=True)
    ono(cv, 640 + 420 * u, 1215, 1.7, 1, walk_pose(t * 2), rifle=False, eyes='closed', mouth='smile')
    bubble(cv, t, wa(8, 'walked') - 0.05, "I'M OUT.", 720, 720, 90, -1)
    T(cv, t, wa(8, 'walked') - 0.1, '1 LEFT THE GROUP', 340, 110, YEL)

def s20(cv, t):
    sh = 24 if 0 < t - wa(8, 'shot') < 0.4 else 3
    cam(cv, t, 1.05, 1.15, 540, 950, sh, 1.6); jungle(cv, t, 'dusk')
    hit_ = wa(8, 'shot') + 0.05
    u = e_in(seg(t, hit_, hit_ + 0.35))
    ono(cv, 390, 1225, 1.9, -1, eyes='dead' if u > 0.3 else 'wide', mouth='open', rot=1.45 * u, rifle=u < 0.05)
    muzzle_flash(cv, t, wa(8, 'shot') - 0.02, 40, 930, 0.04, 2.2)
    if t > hit_:
        star(cv, 390, 940, 90 * (1 - seg(t, hit_, hit_ + 0.4)), YEL)
    T(cv, t, wa(8, '1954') - 0.1, '1954', 370, 230, '#ff5a4a')

def s21(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 900); room(cv, t, '#aab0b8', '#5a5a64')
    man(cv, 250, 1230, 1.9, 1, '#35405a', 'hair', mouth='flat', brow=0.3)
    rect(cv, 420, 560, 500, 640, '#f7f4ea', 1, 10)
    draw_text(cv, 'HIROO ONODA', 670, 680, TF_TITLE, 76, INK)
    for k in range(7): line(cv, 480, 770 + 55 * k, 860, 770 + 55 * k, '#9a958a', 9)
    stamp(cv, 'DEAD', t, wa(9, 'dead') - 0.08, 960, 230, '#c8231a', x=670, rot=-14, under=None)
    T(cv, t, wa(9, '1959') - 0.1, '1959', 340, 190, YEL, 670)

def s22(cv, t):
    cam(cv, t, 1.15, 1.0, 540, 1000, 0, 2.0); jungle(cv, t, 'night')
    fire(cv, t, 730, 1200, 0.9)
    ono(cv, 430, 1225, 2.2, 1, sit_pose(t), eyes='open', mouth='smile', brow=-0.3, beard=True)
    line(cv, 450, 1030, 700, 960, INK, 22); line(cv, 450, 1030, 700, 960, '#7a5432', 12)
    bubble(cv, t, wa(9, 'still') - 0.05, "I'M RIGHT HERE", 600, 580, 92, -1)
    T(cv, t, wa(9, 'rifle') - 0.2, 'STILL ARMED', 330, 140, '#ff5a4a')

def s23(cv, t):
    sh = 24 if 0 < t - wa(10, 'shot') < 0.4 else 3
    cam(cv, t, 1.0, 1.12, 540, 950, sh, 1.6); jungle(cv, t, 'rain')
    hit_ = wa(10, 'shot') + 0.05
    u = e_in(seg(t, hit_, hit_ + 0.35))
    ono(cv, 190, 1225, 1.7, 1, None, eyes='wide', mouth='open', brow=0.8, beard=True)
    ono(cv, 510, 1225, 1.75, -1, eyes='dead' if u > 0.3 else 'wide', rot=1.45 * u, rifle=u < 0.05)
    muzzle_flash(cv, t, wa(10, 'shot') - 0.02, 1050, 900, math.pi - 0.05, 2.2)
    T(cv, t, wa(10, '1972') - 0.1, '1972', 370, 230, '#ff5a4a')

def s24(cv, t):
    cam(cv, t, 2.1, 1.0, 540, 1100, 0, 2.2); jungle(cv, t, 'rain', 900, palms=False)
    ono(cv, 540, 1180, 1.2, 1, huddle_pose(t), eyes='tired', mouth='frown', brow=0.6, beard=True)
    T(cv, t, wa(10, 'alone') - 0.25, 'ALONE', 480, 260)

def s25(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 950, 0, 2.0); sky(cv, [(0, '#ff9a5a', 1), (1, '#ffe2a8', 1)])
    circ(cv, 830, 330, 90, '#fff2b0', 1, 0); clouds(cv, t, 260, 0.8)
    r = random.Random(3)
    x = -40
    while x < W + 60:
        hh = r.uniform(250, 480); ww = r.uniform(90, 170)
        rect(cv, x, 1000 - hh, ww, hh, '#6a5a7a', 1, 5)
        for a in range(int(hh // 70) - 1):
            rect(cv, x + 20, 1000 - hh + 30 + a * 68, 22, 30, '#ffe08a', 1, 0); rect(cv, x + ww - 44, 1000 - hh + 30 + a * 68, 22, 30, '#ffe08a', 1, 0)
        x += ww + 8
    rect(cv, -200, 1000, W + 400, H, '#8a7a6a', 1, 6)
    for i in range(9): line(cv, i * 150 - ((t * 200) % 150), 1420, i * 150 + 70 - ((t * 200) % 150), 1420, '#e8d8a8', 14)
    f = man(cv, 540, 1220, 2.3, 1, '#3f8fd0', 'hair', walk_pose(t * 1.8), eyes='wide', mouth='smile', brow=0.3)
    hx, hy = f.J['sh']; oval(cv, hx - 170, hy - 20, 130, 200, '#c8502f', 1, 7)
    T(cv, t, wa(11, 'traveler') - 0.2, 'NORIO SUZUKI', 340, 140)

def checklist(cv, t, n):
    rect(cv, 130, 430, 820, 140 + 0, '#f7f4ea', 1, 8) if False else None

def s26(cv, t):
    cam(cv, t, 1.0, 1.08, 540, 900); sky(cv, [(0, '#1f2a4a', 1), (1, '#4a5a80', 1)])
    stars(cv, t, 70, 500)
    hills(cv, 760, 260, '#dfe8f2', 11, 210); hills(cv, 900, 170, '#8fa4bc', 2, 170)
    rect(cv, -200, 1040, W + 400, H, '#eef3f8', 1, 5)
    for i in range(7): tree(cv, 60 + i * 170, 1060 + 20 * (i % 2), 0.7, '#2c5e4a')
    snow(cv, t, 140, 3, 90, 200)
    a, b = wa(11, 'panda'), wa(11, 'abominable')
    if t > wa(11, 'Onoda') - 0.1:
        ono(cv, 200, 1220, 1.6, 1, eyes='wide', beard=True)
        T(cv, t, wa(11, 'Onoda') - 0.1, '1. ONODA', 330, 100, YEL, 220, -4)
    if t > a - 0.1:
        panda(cv, 540, 1215, e_back(seg(t, a - 0.1, a + 0.15)))
        T(cv, t, a - 0.1, '2. PANDA', 500, 100, '#ffffff', 540, 3)
    if t > b - 0.1:
        yeti(cv, t, 870, 1225, 0.9 * e_back(seg(t, b - 0.1, b + 0.15)))
        T(cv, t, b - 0.1, '3. YETI', 670, 100, '#9fe0ff', 850, -3)

def s27(cv, t):
    cam(cv, t, 1.0, 1.14, 540, 1000, 8, 1.4); jungle(cv, t, 'day')
    ono(cv, 290, 1225, 2.0, 1, eyes='wide', mouth='open', brow=-0.6, beard=True)
    man(cv, 790, 1225, 2.0, -1, '#3f8fd0', 'hair', eyes='open', mouth='smile', brow=0.3)
    bubble(cv, t, wa(12, 'found') - 0.1, 'HI!', 760, 560, 120, 1)
    T(cv, t, wa(12, 'four') - 0.1, 'IN 4 DAYS', 340, 170, YEL)

def s28(cv, t):
    cam(cv, t, 1.45, 1.6, 540, 850, 10, 1.4); jungle(cv, t, 'dusk')
    ono(cv, 540, 1590, 2.9, 1, eyes='open', mouth='grit', brow=-1.0, beard=True)
    T(cv, t, _t0, 'NOPE.', 540, 200, '#ff5a4a')

def s29(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 950); jungle(cv, t, 'day')
    ono(cv, 300, 1225, 2.0, 1, eyes='open', mouth='open', brow=-0.6, beard=True)
    man(cv, 800, 1225, 1.9, -1, '#3f8fd0', 'hair', eyes='wide', mouth='flat', brow=0.6)
    bubble(cv, t, wa(13, 'only') - 0.1, 'ORDERS FIRST.', 480, 500, 92, -1)
    T(cv, t, wa(13, 'commander') - 0.1, 'ONLY HIS BOSS', 340, 140, YEL)

def bookshop(cv, t):
    room(cv, t, '#c8a878', '#7a4a2a')
    for row in range(4):
        y = 380 + row * 190
        rect(cv, 390, y, 660, 24, '#6b4024', 1, 5)
        r = random.Random(row + 5); x = 405
        while x < 1020:
            w = r.uniform(34, 62); h = r.uniform(100, 160)
            rect(cv, x, y - h, w, h, ('#c8432f', '#2f6f9e', '#2f8e5e', '#e0a03a', '#6a4a8a')[r.randrange(5)], 1, 4); x += w + 5

def s30(cv, t):
    cam(cv, t, 1.0, 1.14, 540, 950, 0, 2.0); bookshop(cv, t)
    man(cv, 420, 1240, 2.3, 1, '#7a6a58', 'hair', hc='#9a9a9a', eyes='wide' if t > wa(14, 'selling') else 'open', mouth='open', brow=0.6)
    rect(cv, 250, 1010, 620, 70, '#8a5a36', 1, 7); rect(cv, 280, 1080, 560, 160, '#a86a42', 1, 7)
    rect(cv, 650, 940, 140, 34, '#2f6f9e', 1, 5); rect(cv, 665, 974, 140, 34, '#c8432f', 1, 5)
    T(cv, t, wa(14, 'selling') - 0.1, 'NOW: BOOKSELLER', 1180, 100, YEL)

def s31(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 850, 8, 1.6); sky(cv, [(0, '#4aa3e8', 1), (1, '#dff4ff', 1)])
    for k in range(6): billow(cv, (k * 260 - t * 420) % 1500 - 200, 420 + 260 * (k % 3), 300, 130, t, k, '#ffffff', '#cfe0ee', 12, 0.95)
    water(cv, t, 1150, 1500, '#2f8fd0')
    u = seg(t, _t0, _t0 + 1.8)
    cv.save(); cv.translate(240 + 560 * u, 760 + 20 * math.sin(t * 5)); plane(cv, 0, 0, 2.0); cv.restore()
    T(cv, t, wa(14, 'flew') - 0.15, 'FLY HIM IN!', 320, 170, YEL)

def s32(cv, t):
    cam(cv, t, 1.05, 1.15, 540, 950); jungle(cv, t, 'dusk')
    man(cv, 760, 1225, 2.2, -1, '#7a6a58', 'hair', hc='#9a9a9a', mouth='open')
    ono(cv, 310, 1225, 2.2, 1, eyes='closed' if t > wa(15, 'surrendered') else 'open', mouth='flat', brow=0.3, beard=True)
    rect(cv, 560, 800, 130, 170, '#f7f4ea', 1, 6)
    for k in range(5): line(cv, 578, 832 + 28 * k, 672, 832 + 28 * k, '#9a958a', 6)
    T(cv, t, wa(15, '1974') - 0.1, '1974', 340, 230, YEL)
    T(cv, t, wa(15, 'surrendered') - 0.1, 'HE QUITS', 520, 150)

def s33(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 850, 0, 2.6); sky(cv, [(0, '#2a3048', 1), (1, '#5a627e', 1)])
    cv.drawCircle(540, 760, 520, paint('#ffe8a0', 0.18, blur=80))
    rect(cv, -100, 1130, W + 200, H, '#6b4a30', 1, 6)
    for k in range(6): line(cv, -100, 1160 + 110 * k, W + 100, 1160 + 110 * k, '#543820', 7)
    if True:
        sword(cv, 560, 560, 1.5 * (0.8 + 0.2 * e_back(seg(t, _t0, _t0 + 0.25))), -8)
        T(cv, t, _t0, 'SWORD', 360, 100, '#ffffff', 540)
    if t > wa(15, 'rifle') - 0.15:
        line(cv, 160, 800, 900, 740, INK, 46); line(cv, 160, 800, 560, 768, '#8a5a36', 32); line(cv, 560, 768, 900, 740, '#8a949e', 16)
        poly(cv, [(120, 790), (260, 780), (250, 870), (110, 880)], '#8a5a36', 1, 6)
        T(cv, t, wa(15, 'rifle') - 0.1, 'RIFLE', 660, 100, '#ffffff', 760)
    if t > wa(15, '500') - 0.15:
        u = seg(t, wa(15, '500') - 0.15, wa(15, 'bullets') + 0.3)
        r = random.Random(5)
        for i in range(int(60 * u)):
            bullet(cv, r.uniform(120, 960), r.uniform(940, 1180), 0.9, r.uniform(-80, 80))
        txt(cv, f'{int(500 * u)} BULLETS', 540, 1000, 130, YEL, st=14)

def s34(cv, t):
    cam(cv, t, 1.0, 1.16, 540, 800, 0, 2.2); sky(cv, [(0, '#2a1a2a', 1), (1, '#6a3a4a', 1)])
    cv.drawCircle(540, 720, 420, paint('#ffd9a0', 0.22, blur=70))
    for i in range(30):
        x = (i * 137) % W; y = (i * 263 + t * 50) % 1300
        cv.drawCircle(x, y, 4 + i % 4, paint('#ffe8b0', 0.6))
    rect(cv, -100, 1100, W + 200, H, '#4a2c22', 1, 6)
    dagger(cv, 530, 760, 2.1 * e_back(seg(t, _t0, _t0 + 0.3)), -24)
    T(cv, t, wa(16, 'mother') - 0.15, "MOM'S DAGGER", 340, 140, YEL)
    man(cv, 850, 1240, 1.7, -1, '#8a4a5a', 'hair', hc='#4a3a3a', mouth='frown', brow=0.6, eyes='closed')
    T(cv, t, wa(16, 'caught') - 0.3, '"IN CASE..."', 1130, 100, '#ffffff', 420)

def s35(cv, t):
    cam(cv, t, 1.15, 1.02, 540, 950); jungle(cv, t, 'day')
    ono(cv, 540, 1230, 2.6, 1, eyes='open', mouth='flat', brow=0.3, old=True, rifle=False)
    T(cv, t, wa(17, '52') - 0.15, 'AGE 52', 360, 210, YEL)

def s36(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 950); room(cv, t, '#d8d0c0', '#8a2a2a')
    man(cv, 760, 1230, 2.4, -1, '#2c3450', 'hair', mouth='smile', brow=0.0)
    ono(cv, 300, 1230, 2.1, 1, eyes='wide', mouth='open', brow=0.6, old=True, rifle=False)
    stamp(cv, 'PARDONED', t, wa(17, 'pardoned') - 0.08, 480, 190, '#2f9e4e', rot=-10, under=None)
    T(cv, t, wa(17, 'president') - 0.1, 'PRESIDENT MARCOS', 260, 110)
    if t > wa(17, 'pardoned'):
        r = random.Random(2)
        for i in range(50):
            x = r.uniform(0, W); y = (r.uniform(0, 1200) + (t - wa(17, 'pardoned')) * 500) % 1250
            rect(cv, x, y, 16, 26, FARM[i % 4], 1, 0)

def s37(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 950, 10, 1.4); jungle(cv, t, 'day')
    for i, (x, y, s_) in enumerate(((180, 960, 0.8), (520, 1060, 1.0), (850, 940, 0.8), (330, 1220, 1.1), (780, 1230, 1.15))):
        cow(cv, x, y, s_, face=1 if i % 2 else -1)
        if t > wa(18, 'stolen') - 0.1: pop(cv, t, wa(18, 'stolen') - 0.1 + 0.08 * i, '?!', x + 60, y - 260 * s_, 100, YEL)
    T(cv, t, wa(18, 'stolen') - 0.15, 'ALL THOSE COWS...', 330, 120)

def ranch(cv, t):
    sky(cv, [(0, '#58b8f0', 1), (1, '#fff0c0', 1)])
    cv.drawCircle(200, 300, 120, paint('#fff2a8', 0.5, blur=40)); circ(cv, 200, 300, 72, '#ffe36b', 1, 0)
    clouds(cv, t, 260, 0.85)
    hills(cv, 850, 200, '#8fbf6a', 13, 220); hills(cv, 960, 120, '#6fa84a', 4, 180)
    rect(cv, -200, 980, W + 400, H, '#8fbf4a', 1, 5)
    for x in range(-20, 1120, 130):
        rect(cv, x, 920, 22, 120, '#a8744a', 1, 4)
    for y in (945, 990): rect(cv, -40, y, W + 80, 18, '#a8744a', 1, 4)
    grass(cv, 1180, 9, '#4a7a28')

def s38(cv, t):
    cam(cv, t, 1.3, 1.0, 540, 1000, 0, 1.6); ranch(cv, t)
    ono(cv, 540, 1240, 2.3, 1, walk_pose(t * 1.6), eyes='closed', mouth='smile', brow=0.3, old=True, rifle=False)
    T(cv, t, wa(18, 'Brazil') - 0.15, 'BRAZIL!', 360, 220, YEL)

def s39(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 1000); ranch(cv, t)
    cow(cv, 720, 1240, 1.4, face=-1); cow(cv, 920, 1050, 0.7, face=-1)
    f = man(cv, 270, 1240, 2.1, 1, OLIVE, None, eyes='closed', mouth='smile', brow=0.3)
    hx, hy = f.J['head']
    oval(cv, hx - 65, hy - 140, 130, 110, '#a8743a', 1, 6); oval(cv, hx - 140, hy - 80, 280, 48, '#a8743a', 1, 6)
    T(cv, t, wa(18, 'cattle') - 0.15, 'COW FARMER', 340, 170, YEL)
    T(cv, t, wa(18, 'farmer') + 0.1, 'FOLLOW FOR MORE', 480, 90)

# ---------------------------------------------------------------- timeline
def _build():
    a = [(0.0, s01), (wa(0, '29') - 0.1, s02),
         (ls(1) - 0.1, s03), (wa(1, 'Japan') - 0.1, s04), (wa(1, 'called') - 0.1, s05),
         (ls(2) - 0.1, s06), (wa(2, 'because') - 0.15, s07),
         (ls(3) - 0.1, s08), (wa(3, 'so') - 0.1, s09),
         (ls(4) - 0.1, s10), (wa(4, 'stole') - 0.1, s11), (wa(4, 'the') - 0.05, s12),
         (ls(5) - 0.1, s13), (wa(5, 'he') - 0.1, s14),
         (ls(6) - 0.1, s15), (wa(6, 'looked') - 0.15, s16),
         (ls(7) - 0.1, s17), (wa(7, 'because') - 0.05, s18),
         (ls(8) - 0.1, s19), (wa(8, 'and') - 0.05, s20),
         (ls(9) - 0.1, s21), (wa(9, 'but') - 0.1, s22),
         (ls(10) - 0.1, s23), (wa(10, 'and') - 0.1, s24),
         (ls(11) - 0.1, s25), (wa(11, 'find') - 0.1, s26),
         (ls(12) - 0.1, s27),
         (ls(13) - 0.1, s28), (wa(13, 'only') - 0.2, s29),
         (ls(14) - 0.1, s30), (wa(14, 'and') - 0.1, s31),
         (ls(15) - 0.1, s32), (wa(15, 'his') - 0.1, s33),
         (ls(16) - 0.1, s34),
         (ls(17) - 0.1, s35), (wa(17, 'and') - 0.1, s36),
         (ls(18) - 0.1, s37), (wa(18, 'he') - 0.1, s38), (wa(18, 'and', 1) - 0.05, s39)]
    return a

_S = _build()
FADE = (s22, s25)
SCENES = [(a, (_S[i + 1][0] if i + 1 < len(_S) else DUR + 0.5), fn, 'fade' if fn in FADE else None) for i, (a, fn) in enumerate(_S)]
NO_CAPTIONS = []
XF = 0.25

def frame(cv, t):
    global _t0
    cur = 0
    for i, sc in enumerate(SCENES):
        if sc[0] <= t: cur = i
    a, b, fn, kind = SCENES[cur]
    _t0 = a
    cv.save(); fn(cv, t); cv.restore()
    if cur > 0 and kind == 'fade' and t < a + XF:
        _t0 = SCENES[cur - 1][0]
        cv.saveLayerAlpha(None, int((1 - e_io((t - a) / XF)) * 255)); SCENES[cur - 1][2](cv, t); cv.restore()
    vignette(cv, 0.3)
    if not any(s <= t < e for s, e in NO_CAPTIONS):
        captions(cv, t, TM['lines'])
