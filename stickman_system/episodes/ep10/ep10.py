"""Episode 10: What happens to your body in space without a suit (~70 s)."""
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

# ---------------------------------------------------------------- backgrounds
def stars(cv, t, n=170, seed=4, sp=8):
    r = random.Random(seed)
    for i in range(n):
        x = (r.uniform(0, W) + t * sp * r.random()) % W; y = r.uniform(0, H)
        cv.drawCircle(x, y, r.uniform(1.2, 4.5), paint('#ffffff', 0.45 + 0.55 * abs(math.sin(t * 2 + i))))

def earth(cv, t, cx=540, cy=2250, R=1050):
    cv.drawCircle(cx, cy, R + 45, paint('#6fd0ff', 0.55, blur=40))
    circ(cv, cx, cy, R, '#2b6fc4', 1, 6)
    cv.save(); p = skia.Path(); p.addCircle(cx, cy, R - 4); cv.clipPath(p, doAntiAlias=True)
    r = random.Random(8)
    for i in range(16):
        a = r.uniform(-2.6, -0.5) + t * 0.012; d = R * r.uniform(0.55, 0.97)
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
        for k in range(4):
            oval(cv, x + k * 45 - 90, y + r.uniform(-30, 30), r.uniform(90, 200), r.uniform(50, 100), '#4f9a58', 1, 0)
    for i in range(14):
        a = r.uniform(-2.7, -0.4) + t * 0.03; d = R * r.uniform(0.6, 1.0)
        oval(cv, cx + math.cos(a) * d - 110, cy + math.sin(a) * d, 230, 42, '#ffffff', 0.55, 0)
    cv.restore()

def station(cv, t, x, y, s=1.0):
    cv.save(); cv.translate(x, y + 8 * math.sin(t * 1.3)); cv.scale(s, s); cv.rotate(-8 + t * 0.4)
    line(cv, -230, 0, 230, 0, '#8d96a8', 14)
    for sx in (-230, -160, 110, 180):
        rect(cv, sx, -110, 55, 220, '#31508f', 1, 4)
        for k in range(5): line(cv, sx, -88 + 44 * k, sx + 55, -88 + 44 * k, '#8fb2ee', 3)
    rect(cv, -70, -42, 140, 84, '#cfd5df', 1, 5); oval(cv, -20, -20, 40, 40, '#ffd86b', 1, 4)
    cv.restore()

def space(cv, t, ey=2300, st=True, nebula='#5a2f8a'):
    sky(cv, [(0, '#04061a', 1), (0.6, '#101538', 1), (1, '#1c2458', 1)])
    cv.drawCircle(180, 600, 380, paint(nebula, 0.22, blur=120)); cv.drawCircle(930, 1150, 300, paint('#1f6a8a', 0.2, blur=110))
    stars(cv, t)
    circ(cv, 930, 190, 62, '#e9e6da', 1, 0)
    for dx, dy, r in ((-15, -10, 14), (20, 14, 10), (-5, 28, 7)): circ(cv, 930 + dx, 190 + dy, r, '#bdb9ac', 1, 0)
    if st: station(cv, t, 190, 320, 0.75)
    if ey: earth(cv, t, 540, ey)

def floater(cv, t, x, y, s=3.0, rot=0.0, face=1, col='#e8713a', eyes='wide', mouth='open', brow=0.6, flail=1.0, skin=None):
    p = standing()
    a = math.sin(t * 5) * 0.5 * flail
    p['arm_f'] = (1.9 + a, 0.4); p['arm_b'] = (-1.7 - a, -0.4)
    p['leg_f'] = (0.55 + a * 0.6, 0.6); p['leg_b'] = (-0.5 - a * 0.6, 0.5); p['lean'] = 0.05
    f = Fig(x, y, s, face, uniform=col, helmet='hair', eyes=eyes, mouth=mouth, brow=brow, pose=p, hat_col='#2b1c12')
    if skin: f.skin = skin
    f.rot = rot; f.pivot = (x, y - 60 * s); f.draw(cv); return f

def puffy(cv, t, x, y, k=0.0, s=1.0, face_col='#f3ede2', col='#e8713a', mood='wide'):
    """inflating stick person; (x,y)=belly, k 0..1"""
    w = 1 + 1.6 * k
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    def limb(x0, y0, x1, y1, th, c):
        line(cv, x0, y0, x1, y1, INK, th * w + 14); line(cv, x0, y0, x1, y1, c, th * w)
    j = 8 * math.sin(t * 6)
    limb(-30, 90, -130, 300 + j, 34, col); limb(30, 90, 130, 300 - j, 34, col)
    limb(-60, -70, -230, -20 - j, 30, col); limb(60, -70, 230, -20 + j, 30, col)
    oval(cv, -80 * w, -130 * (1 + .25 * k), 160 * w, 260 * (1 + .25 * k), col, 1, 7)
    for hx, hy in ((-245, -18 - j), (245, -18 + j), (-132, 306 + j), (132, 306 - j)):
        circ(cv, hx, hy, 24 * w, face_col, 1, 6)
    hr = 82 * (1 + 0.55 * k); hy = -130 * (1 + .25 * k) - hr * 0.85
    circ(cv, 0, hy, hr, face_col, 1, 7)
    for sx in (-1, 1):
        if k > 0.55:
            line(cv, sx * hr * 0.55, hy - 8, sx * hr * 0.2, hy - 2, INK, 9)
        else:
            circ(cv, sx * hr * 0.35, hy - 10, 20, '#ffffff', 1, 5); circ(cv, sx * hr * 0.35, hy - 10, 8, INK, 1, 0)
        line(cv, sx * hr * 0.55, hy - 48, sx * hr * 0.15, hy - 36, INK, 8)
        if k > 0.3: circ(cv, sx * hr * 0.58, hy + 24, 17 * w * 0.6, '#f0a0a0', 0.75, 0)
    oval(cv, -20, hy + 30, 40, 36 if k < 0.55 else 20, INK, 1, 0)
    cv.restore()

def lab(cv, t, gy=1200, alarm=False):
    sky(cv, [(0, '#2a3440', 1), (1, '#47566a', 1)])
    for i in range(7): line(cv, i * 180, 0, i * 180, gy, '#222a35', 8)
    for y in (430, 760): line(cv, 0, y, W, y, '#222a35', 8)
    for i in range(28): circ(cv, 40 + (i % 7) * 180, 130 + (i // 7) * 270, 7, '#8b98ab', 1, 0)
    line(cv, 0, 120, W, 120, INK, 44); line(cv, 0, 120, W, 120, '#7c8798', 30)
    for x in (170, 880):
        line(cv, x, 120, x, 330, INK, 30); line(cv, x, 120, x, 330, '#7c8798', 18); circ(cv, x, 350, 34, '#e5e9ef', 1, 6)
        line(cv, x, 350, x + 22 * math.cos(t * 3 + x), 350 + 22 * math.sin(t * 3 + x), '#c23b3b', 6)
    rect(cv, 350, 260, 380, 230, '#9fd8ee', 1, 12)
    for i in range(3):
        cx = 420 + i * 120
        circ(cv, cx, 390 + 4 * math.sin(t * 4 + i), 34, '#f3ede2', 1, 5)
        rect(cv, cx - 36, 428, 72, 60, '#e8e8f0', 1, 4)
        circ(cv, cx - 10, 385, 5, INK, 1, 0); circ(cv, cx + 12, 385, 5, INK, 1, 0)
    rect(cv, -200, gy, W + 400, H, '#5b6472', 1, 0); line(cv, -200, gy, W + 200, gy, INK, 7)
    for i in range(9):
        line(cv, i * 150 - 80, gy, (i * 150 - 80 - 540) * 2.4 + 540, H, '#454d59', 6)
    if alarm:
        a = 0.16 + 0.14 * math.sin(t * 14)
        cv.drawRect(skia.Rect.MakeWH(W, H), paint('#ff2a2a', max(0, a)))
        circ(cv, 540, 180, 40, '#ff3a3a', 1, 6)

def suit(cv, t, x, yg, s=2.0, hose=True, eyes='open', mouth='flat', brow=0.0, rot=0.0, snapped=False, pose=None):
    if hose:
        pts = [(x - 40 * s, yg - 200 * s), (x - 190, yg - 160 * s), (x - 330, yg - 40), (-40, yg - 20)]
        if snapped: pts = [(x - 150, yg - 40), (x - 250, yg - 110 + 25 * math.sin(t * 17)), (x - 360, yg - 30), (-40, yg - 20)]
        p = poly_path(catmull(pts))[0]
        cv.drawPath(p, paint(INK, 1, stroke=34)); cv.drawPath(p, paint('#e0a832', 1, stroke=20))
    f = Fig(x, yg - 122 * s, s, 1, uniform='#dfe3ea', helmet=None, eyes=eyes, mouth=mouth, brow=brow, pose=pose or standing())
    f.rot = rot; f.pivot = (x, yg - 20)
    f.draw(cv)
    cv.save(); cv.translate(x, yg - 20); cv.rotate(math.degrees(rot)); cv.translate(-x, -(yg - 20))
    hx, hy = f.J['head']
    cv.drawCircle(hx, hy, 58 * s, paint('#bfe6ff', 0.25)); cv.drawCircle(hx, hy, 58 * s, paint('#e8f6ff', 1, stroke=9))
    cv.drawCircle(hx - 22 * s, hy - 24 * s, 9 * s, paint('#ffffff', 0.8))
    cv.restore()
    return f

def head_close(cv, t, x, y, r, col='#f3ede2', eyes='wide', mouth='tongue', sweat=False):
    oval(cv, x - r * 0.75, y + r * 0.8, r * 1.5, r * 1.6, '#e8713a', 1, 9)
    circ(cv, x, y, r, col, 1, 10)
    for sx in (-1, 1):
        ex = x + sx * r * 0.38; ey = y - r * 0.18
        if eyes == 'wide':
            circ(cv, ex, ey, r * 0.2, '#ffffff', 1, 8); circ(cv, ex + 6 * math.sin(t * 9), ey, r * 0.075, INK, 1, 0)
        elif eyes == 'x':
            for d in (-1, 1): line(cv, ex - r * .14, ey - r * .14 * d, ex + r * .14, ey + r * .14 * d, INK, 16)
        else:
            line(cv, ex - r * .16, ey, ex + r * .16, ey, INK, 14)
        line(cv, ex - r * 0.2, ey - r * 0.36 - (10 if sx < 0 else -10) * 0, ex + r * 0.2, ey - r * 0.36 + sx * 18, INK, 14)
    my = y + r * 0.42
    if mouth == 'tongue':
        oval(cv, x - r * .36, my - r * .2, r * .72, r * .5, INK, 1, 0)
        oval(cv, x - r * .25, my + r * .02, r * .5, r * .34, '#ef7d8c', 1, 6)
    elif mouth == 'hold':
        circ(cv, x - r * .55, my - 10, r * .3, col, 1, 7); circ(cv, x + r * .55, my - 10, r * .3, col, 1, 7)
        line(cv, x - r * .18, my, x + r * .18, my, INK, 16)
    elif mouth == 'smile':
        p = skia.Path(); p.moveTo(x - r * .3, my - 20); p.quadTo(x, my + r * .25, x + r * .3, my - 20)
        cv.drawPath(p, paint(INK, stroke=16))
    else:
        oval(cv, x - r * .18, my - r * .12, r * .36, r * .34, INK, 1, 0)

def bubbles(cv, t, x, y, w=200, n=16, seed=3, rise=260):
    r = random.Random(seed)
    for i in range(n):
        ph = (t * r.uniform(0.9, 1.8) + r.random()) % 1.0
        px = x + r.uniform(-w / 2, w / 2) + 12 * math.sin(ph * 12 + i); py = y - ph * rise
        rr = r.uniform(9, 26) * (1 - ph * 0.5)
        cv.drawCircle(px, py, rr, paint('#d8f3ff', 0.85)); cv.drawCircle(px, py, rr, paint(INK, 0.9, stroke=4))

def lungs(cv, t, x, y, k=1.0, tear=0.0):
    line(cv, x, y - 250 * k, x, y - 90 * k, INK, 46); line(cv, x, y - 250 * k, x, y - 90 * k, '#e9b0b0', 30)
    for sx in (-1, 1):
        p = skia.Path()
        p.moveTo(x + sx * 30 * k, y - 110 * k)
        p.cubicTo(x + sx * 330 * k, y - 250 * k, x + sx * 340 * k, y + 250 * k, x + sx * 170 * k, y + 220 * k)
        p.cubicTo(x + sx * 40 * k, y + 190 * k, x + sx * 20 * k, y + 80 * k, x + sx * 30 * k, y - 110 * k)
        cv.drawPath(p, paint('#f0838f')); cv.drawPath(p, paint(INK, stroke=10))
        line(cv, x, y - 90 * k, x + sx * 150 * k, y + 40 * k, '#a8485a', 14)
        line(cv, x + sx * 90 * k, y - 20 * k, x + sx * 190 * k, y - 60 * k, '#a8485a', 9)
    if tear > 0:
        for sx, ty in ((-1, 60), (1, -20)):
            pts = [(x + sx * 110, y + ty), (x + sx * 160, y + ty + 30), (x + sx * 140, y + ty + 70), (x + sx * 215, y + ty + 100)]
            for a, b in zip(pts, pts[1:]): line(cv, a[0], a[1], b[0], b[1], INK, 4 + 14 * tear)
            d = 60 + 160 * ((t * 1.7) % 1)
            for k2 in range(3): circ(cv, x + sx * (220 + d + k2 * 25), y + ty + 60 - k2 * 40, 16, '#dff4ff', 0.9, 4)

def clock(cv, t, x, y, r, frac):
    circ(cv, x, y, r, '#f4f1e8', 1, 12)
    p = skia.Path(); p.moveTo(x, y); p.arcTo(skia.Rect.MakeXYWH(x - r * .86, y - r * .86, r * 1.72, r * 1.72), -90, 360 * clamp(frac), False); p.close()
    cv.drawPath(p, paint('#ff5a4a', 0.75))
    for i in range(12):
        a = i * math.pi / 6; line(cv, x + math.cos(a) * r * .8, y + math.sin(a) * r * .8, x + math.cos(a) * r * .92, y + math.sin(a) * r * .92, INK, 8)
    a = -math.pi / 2 + 2 * math.pi * clamp(frac); line(cv, x, y, x + math.cos(a) * r * .75, y + math.sin(a) * r * .75, INK, 16); circ(cv, x, y, 20, INK, 1, 0)

def high_sky(cv, t, climb=0.0):
    sky(cv, [(0, mix('#3a6fc0', '#03041a', climb), 1), (0.65, mix('#8fc4ee', '#152a66', climb), 1), (1, mix('#dff0fb', '#8fc9f2', climb), 1)])
    if climb > 0.4: stars(cv, t, 90, 9, 3)
    earth(cv, t, 540, 2750, 1350)
    for k in range(5):
        cx = (k * 310 + 40 * t) % 1400 - 150
        for dx, dy, r in ((0, 0, 50), (60, 10, 36), (-60, 12, 34)):
            cv.drawCircle(cx + dx, 1360 + 90 * (k % 3) + dy, r, paint('#ffffff', 0.85))

def balloon(cv, t, x, y, s=1.0, man_in=True):
    cv.save(); cv.translate(x, y + 10 * math.sin(t * 1.5)); cv.scale(s, s)
    for lx in (-150, -60, 60, 150): line(cv, lx, -250, lx * 0.35, 60, INK, 5)
    p = skia.Path(); p.moveTo(0, -760); p.cubicTo(330, -760, 300, -380, 0, -200); p.cubicTo(-300, -380, -330, -760, 0, -760)
    cv.drawPath(p, paint('#e9edf2')); cv.drawPath(p, paint(INK, stroke=8))
    for dx in (-130, 0, 130):
        q = skia.Path(); q.moveTo(0, -760); q.quadTo(dx * 1.6, -520, 0, -200); cv.drawPath(q, paint('#aeb7c4', stroke=6))
    rect(cv, -80, 60, 160, 140, '#b9bfc9', 1, 7)
    if man_in:
        circ(cv, 0, 45, 38, '#f3ede2', 1, 6); cv.drawCircle(0, 45, 48, paint('#e8f6ff', 1, stroke=7))
        circ(cv, -12, 42, 5, INK, 1, 0); circ(cv, 14, 42, 5, INK, 1, 0)
    cv.restore()

def glove_hand(cv, t, x, y, k):
    line(cv, x - 520, y + 260, x - 100, y + 40, INK, 190); line(cv, x - 520, y + 260, x - 100, y + 40, '#d98a3d', 165)
    w = 1 + 1.1 * k
    for i, (dx, dy) in enumerate(((120, -190), (190, -110), (215, -10), (195, 90))):
        line(cv, x, y, x + dx, y + dy, INK, 58 * w + 16); line(cv, x, y, x + dx, y + dy, mix('#f3ede2', '#e8807a', k), 58 * w)
    line(cv, x - 20, y, x - 10, y - 190, INK, 62 * w + 16); line(cv, x - 20, y, x - 10, y - 190, mix('#f3ede2', '#e8807a', k), 62 * w)
    circ(cv, x, y, 105 * (1 + 0.5 * k), mix('#f3ede2', '#e8807a', k), 1, 8)
    rect(cv, x - 175, y + 15, 80, 150, '#c9ced8', 1, 8)

def cabin(cv, t, warn=False):
    sky(cv, [(0, '#242a33', 1), (1, '#3a424f', 1)])
    for k in range(3):
        cv.drawRoundRect(skia.Rect.MakeXYWH(40 + 25 * k, 120 + 25 * k, W - 80 - 50 * k, 1500 - 50 * k), 260, 260, paint('#525c6b', stroke=14))
    circ(cv, 540, 430, 190, '#0a1030', 1, 26)
    cv.save(); p = skia.Path(); p.addCircle(540, 430, 172); cv.clipPath(p, doAntiAlias=True); stars(cv, t, 160, 5, 20); earth(cv, t, 560, 900, 390); cv.restore()
    for i in range(24):
        x = 90 + (i % 2) * 820 + ((i // 2) % 2) * 60; y = 700 + (i // 4) * 80
        circ(cv, x, y, 16, ('#ff5a4a', '#62d26f', '#ffd84a')[i % 3] if math.sin(t * 5 + i) > -0.3 else '#2a2f38', 1, 4)
    rect(cv, -100, 1210, W + 200, 800, '#2b313b', 1, 6)
    if warn:
        cv.drawRect(skia.Rect.MakeWH(W, H), paint('#ff2a2a', max(0, 0.14 + 0.14 * math.sin(t * 13))))

def cosmo(cv, t, x, yg, s=1.7, face=1, eyes='open', mouth='flat', slump=0.0):
    rect(cv, x - 75 * s - 10 * face, yg - 250 * s, 46 * s, 250 * s, '#6b5138', 1, 6)
    p = sit_pose(t)
    if slump: p['head'] = 0.7; p['lean'] = 0.35
    f = Fig(x, yg - 120 * s, s, face, uniform='#8a9a6a', helmet='hair', eyes=eyes, mouth=mouth, pose=p, hat_col='#2b1c12')
    f.draw(cv); return f

def steppe(cv, t, gy=1150):
    sky(cv, [(0, '#e8965a', 1), (1, '#ffe1a8', 1)]); circ(cv, 870, 320, 80, '#fff0b8', 1, 0)
    for k in range(3):
        cx = (k * 430 + 40 * t) % 1400 - 150
        for dx, dy, r in ((0, 0, 60), (70, 12, 44), (-70, 14, 42)): cv.drawCircle(cx + dx, 260 + 90 * (k % 2) + dy, r, paint('#ffffff', 0.55))
    ridge_(cv, gy - 110, 150, '#b98758', 3)
    ridge_(cv, gy - 30, 90, '#a8834c', 11)
    rect(cv, -200, gy, W + 400, H, '#c2a05c', 1, 0); line(cv, -200, gy, W + 200, gy, INK, 6)
    r = random.Random(5)
    for i in range(70):
        x = r.uniform(0, W); y = r.uniform(gy + 20, H - 100); s = 0.5 + (y - gy) / 500
        for dx in (-14, 0, 14): line(cv, x, y, x + dx * s + 5 * math.sin(t * 2 + i), y - 30 * s, '#7a5f2c', 5)

def ridge_(cv, y, amp, col, seed):
    r = random.Random(seed); pts = [(-100, H)]
    for i in range(10): pts.append((-100 + i * 145, y - r.uniform(0, amp)))
    pts.append((W + 200, H)); poly(cv, pts, col, 1, 0)

def capsule(cv, t, x, yg, s=1.0, hatch=0.0):
    cv.save(); cv.translate(x, yg); cv.scale(s, s)
    oval(cv, -230, -25, 460, 55, '#000000', 0.25, 0)
    p = skia.Path(); p.moveTo(-210, 0); p.cubicTo(-190, -260, -110, -390, 0, -390); p.cubicTo(110, -390, 190, -260, 210, 0); p.close()
    cv.drawPath(p, paint('#6c655c')); cv.drawPath(p, paint(INK, stroke=10))
    line(cv, -175, -110, 175, -110, '#4a443d', 16); circ(cv, -90, -220, 34, '#9fd0e8', 1, 8)
    circ(cv, 60, -230, 70, '#15120f' if hatch > 0 else '#7d766c', 1, 10)
    if hatch > 0: oval(cv, 60 + 60 * hatch, -300, 140 * (1 - 0.65 * hatch), 140, '#8a8378', 1, 9)
    cv.restore()

def chute(cv, t, x, y, s=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(5 * math.sin(t * 2)); cv.scale(s, s)
    for lx in (-200, -70, 70, 200): line(cv, lx, -150, 0, 150, INK, 5)
    p = skia.Path(); p.moveTo(-230, -140); p.cubicTo(-200, -420, 200, -420, 230, -140); p.quadTo(115, -200, 0, -140); p.quadTo(-115, -200, -230, -140)
    cv.drawPath(p, paint('#e8713a')); cv.drawPath(p, paint(INK, stroke=9))
    capsule(cv, t, 0, 300, 0.45)
    cv.restore()

def title(cv, t, t0, s, y=260, size=120, col='#ffffff', rot=-3):
    pop(cv, t, t0, s, 540, y, size, col, rot)

# ---------------------------------------------------------------- scenes
def a01(cv, t):
    cam(cv, t, 1.3, 1.0, 540, 800, 6, 1.0); space(cv, t)
    floater(cv, t, 540 + 20 * math.sin(t * 2), 930, 3.0, 0.25 + 0.2 * math.sin(t * 1.5))
    title(cv, t, 0.05, 'NO SPACESUIT.', 330, 135, '#ffd84a')

def a02(cv, t):
    cam(cv, t, 1.0, 1.15, 540, 850, 8, 0.6); space(cv, t, 2500, False)
    k = e_out(seg(t, _t0, _t0 + 0.6))
    head_close(cv, t, 540, 800, 250 + 40 * k, eyes='wide', mouth='o')
    r = random.Random(2)
    for i in range(14):
        a = i * 0.45; d = 420 + 40 * math.sin(t * 10 + i)
        line(cv, 540 + math.cos(a) * d, 800 + math.sin(a) * d, 540 + math.cos(a) * (d + 90), 800 + math.sin(a) * (d + 90), '#ffd84a', 14)
    title(cv, t, wt('explode') - 0.1, 'NO BOOM', 320, 150, '#ffffff')
    if t > wt('explode') + 0.15: line(cv, 250, 275, 830, 275, '#ff4a3a', 24)

def a03(cv, t):
    cam(cv, t, 1.0, 1.2, 540, 850); space(cv, t, 1900, False, '#8a2f4a')
    floater(cv, t, 740, 1100, 1.9, -0.5, -1)
    pop(cv, t, _t0, 'BUT WHAT', 380, 300, 120); pop(cv, t, wt('really'), 'REALLY HAPPENS', 540, 440, 110)
    pop(cv, t, wt('worse') - 0.1, 'IS WORSE', 430, 600, 160, '#ff5a4a')

def a04(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 800); space(cv, t, 2350)
    head_close(cv, t, 540, 800, 280, eyes='wide', mouth='hold')
    title(cv, t, wt('hold') - 0.1, 'HOLD YOUR BREATH?', 330, 105, '#ffd84a')

def a05(cv, t):
    cam(cv, t, 1.15, 1.0, 540, 800, 10, 0.8); space(cv, t, 2350, False)
    head_close(cv, t, 540, 820, 300, col=mix('#f3ede2', '#e8807a', seg(t, _t0, _t0 + 1.4)), eyes='wide', mouth='hold')
    stamp(cv, 'WORST IDEA', t, wt('worst') - 0.1, 330, 160, '#ff5a4a')

def a06(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 800); space(cv, t, 0, False, '#8a2f4a')
    cv.drawRect(skia.Rect.MakeWH(W, H), paint('#2a0f1a', 0.5))
    oval(cv, 130, 420, 820, 900, '#e8713a', 0.28, 8)
    lungs(cv, t, 540, 840, 0.8 + 0.45 * e_out(seg(t, _t0, wt('back') + 0.3)) + 0.02 * math.sin(t * 20))
    title(cv, t, wt('expands') - 0.05, 'AIR EXPANDS', 300, 135)
    for i, sx in enumerate((-1, 1)):
        if t > wt('nothing'):
            arrow(cv, [(540 + sx * 330, 850), (540 + sx * 470, 850)], seg(t, wt('nothing'), wt('nothing') + 0.4), '#ffd84a', 40)

def a07(cv, t):
    cam(cv, t, 1.3, 1.1, 540, 850, 14, 0.5); space(cv, t, 0, False, '#8a2f4a')
    cv.drawRect(skia.Rect.MakeWH(W, H), paint('#3a0f16', 0.65))
    lungs(cv, t, 540, 860, 1.25, seg(t, wt('tear') - 0.15, wt('tear') + 0.3))
    stamp(cv, 'RIP!', t, wt('tear') - 0.05, 400, 220, '#ff5a4a')

def a08(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 800); space(cv, t, 2350)
    clock(cv, t, 540, 790, 300, seg(t, wt('fifteen') - 0.1, wt('out') + 0.3))
    n = int(15 - 15 * seg(t, wt('fifteen') - 0.1, wt('out') + 0.3))
    title(cv, t, wt('fifteen') - 0.15, f'{n} SECONDS', 340, 150, '#ffd84a', 0)

def a09(cv, t):
    cam(cv, t, 1.0, 1.15, 540, 850); space(cv, t, 2350)
    floater(cv, t, 540, 940, 3.0, 0.9 * seg(t, _t0, _t0 + 1), eyes='closed', mouth='flat', brow=0, flail=0.1)
    for i, s in enumerate('ZZZ'):
        txt(cv, s, 720 + i * 70, 560 - i * 80 + 12 * math.sin(t * 5 + i), 80 + i * 20, '#9fd4ff')
    cv.drawRect(skia.Rect.MakeWH(W, H), paint('#000000', 0.85 * seg(t, wt('black'), wt('out') + 0.45)))
    title(cv, t, wt('black') - 0.05, 'LIGHTS OUT', 320, 150)

def a10(cv, t):
    cam(cv, t, 1.15, 1.0, 540, 850); lab(cv, t)
    suit(cv, t, 620, 1230, 2.0)
    stamp(cv, '1966', t, wt('1966') - 0.15, 500, 180, '#ffd84a')
    pop(cv, t, _t0, 'HOW DO WE KNOW?', 540, 230, 100)

def a11(cv, t):
    cam(cv, t, 1.0, 1.15, 540, 850); lab(cv, t)
    suit(cv, t, 540, 1240, 2.1, mouth='smile')
    line(cv, 840, 1220, 840, 960, INK, 10); rect(cv, 720, 860, 240, 120, '#f4f1e8', 1, 7)
    draw_text(cv, 'JIM', 840, 945, TF_TITLE, 70, INK)
    title(cv, t, wt('Jim') - 0.1, 'JIM LeBLANC', 470, 120, '#ffd84a')
    pop(cv, t, wt('NASA') - 0.1, 'NASA', 250, 300, 120)

def a12(cv, t):
    cam(cv, t, 1.25, 1.1, 540, 900, 16, 0.6); lab(cv, t, 1200, alarm=t > wt('lost'))
    suit(cv, t, 640, 1240, 2.0, eyes='wide', mouth='open', brow=0.7, snapped=t > wt('lost'))
    if t > wt('lost'):
        for i in range(8):
            d = (t * 3 + i / 8) % 1
            circ(cv, 470 - d * 220, 1140 - d * 90 + 30 * math.sin(i), 20 + 30 * d, '#ffffff', 0.7 * (1 - d), 0)
    title(cv, t, wt('lost') - 0.05, 'PSSSHH!', 430, 150, '#ffffff', 6)
    title(cv, t, wt('vacuum') - 0.1, 'VACUUM CHAMBER', 230, 105, '#ffd84a')

def a13(cv, t):
    cam(cv, t, 1.0, 1.15, 540, 850); lab(cv, t, 1200, alarm=True)
    head_close(cv, t, 540, 850, 270, eyes='wide', mouth='tongue')
    pop(cv, t, _t0 + 0.2, 'LAST THING HE FELT...', 540, 290, 90)

def a14(cv, t):
    cam(cv, t, 1.5, 1.65, 540, 960, 5, 1.2); lab(cv, t, 1200, alarm=True)
    head_close(cv, t, 540, 850, 270, eyes='wide', mouth='tongue')
    bubbles(cv, t, 540, 1010, 190, 20, 3, 250)
    title(cv, t, wt('boiling') - 0.1, 'BOILING SPIT', 560, 105, '#ff5a4a')

def a15(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900); lab(cv, t, 1200, alarm=True)
    u = e_in(seg(t, wt('lights') - 0.1, wt('out') + 0.1))
    suit(cv, t, 400, 1220, 2.0, hose=True, snapped=True, eyes='closed', mouth='flat', rot=1.35 * u)
    cv.drawRect(skia.Rect.MakeWH(W, H), paint('#000000', 0.55 * seg(t, wt('went'), wt('out') + 0.4)))
    title(cv, t, wt('lights') - 0.05, 'THUD.', 360, 180)

def a16(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 850, 5, 1.2); lab(cv, t)
    u = e_out(seg(t, _t0, _t0 + 1.0))
    suit(cv, t, 360, 1240, 1.8, hose=False, eyes='closed', rot=1.45)
    for i, x in enumerate((-100 + 330 * u, 1180 - 330 * u)):
        man(cv, x, 1230, 1.9, 1 if i == 0 else -1, '#3f6fb0', 'hair', run_pose(t * 2.6 + i * .4), eyes='wide', mouth='open')
    for i in range(9):
        y = 380 + i * 70; x = (t * 900 + i * 240) % 1400 - 200
        line(cv, x, y, x + 170, y, '#ffffff', 9, 0.7)
    title(cv, t, wt('air') - 0.1, 'AIR BACK ON!', 280, 130, '#ffd84a')

def a17(cv, t):
    cam(cv, t, 1.2, 1.0, 540, 850); lab(cv, t)
    suit(cv, t, 540, 1240, 2.4, hose=False, mouth='smile')
    bubble(cv, t, wt('somehow'), 'IM GOOD.', 840, 540, 85, -1)
    stamp(cv, 'TOTALLY FINE', t, wt('fine') - 0.15, 330, 140, '#8ef09a', under='#2a8a3a')

def a18(cv, t):
    cam(cv, t, 1.0, 1.2, 540, 850); space(cv, t, 2300)
    k = 0.25 * seg(t, wt('water'), wt('gas') + 0.3)
    puffy(cv, t, 540, 900, k, 1.1)
    bubbles(cv, t, 540, 1080, 150, int(22 * seg(t, wt('water'), wt('gas'))), 6, 380)
    title(cv, t, wt('real') - 0.1, 'IN REAL SPACE', 300, 120)
    title(cv, t, wt('gas') - 0.1, 'WATER > GAS', 440, 110, '#ffd84a')

def a19(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 850, 6, 1.0); space(cv, t, 2300, False)
    k = e_io(seg(t, _t0, wt('size') + 0.2))
    puffy(cv, t, 540, 870, 0.25 + 0.75 * k, 1.0)
    title(cv, t, wt('twice') - 0.1, '2x SIZE!', 320, 180, '#ffd84a')

def a20(cv, t):
    cam(cv, t, 1.15, 1.05, 540, 800, 7, 1.0); space(cv, t, 2350, False, '#8a2f4a')
    puffy(cv, t, 540, 930, 1.0, 0.92)
    title(cv, t, wt('only') - 0.05, 'ONLY YOUR SKIN', 260, 105)
    title(cv, t, wt('holding') - 0.05, 'IS HOLDING YOU', 390, 105, '#ffd84a')

def a21(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 850); high_sky(cv, t, 0.3 * seg(t, _t0, _t0 + 2.5))
    balloon(cv, t, 540, 1180 - 230 * seg(t, _t0, _t0 + 2.5), 0.85)
    stamp(cv, '1960', t, wt('1960') - 0.15, 260, 200, '#ffd84a')
    title(cv, t, wt('Joe') - 0.05, 'JOE KITTINGER', 440, 105)

def a22(cv, t):
    cam(cv, t, 1.2, 1.0, 540, 800); high_sky(cv, t, 0.55 + 0.45 * seg(t, _t0, wt('space')))
    balloon(cv, t, 540, 1150 - 150 * seg(t, _t0, wt('failed')), 0.7)
    title(cv, t, wt('edge') - 0.1, 'EDGE OF SPACE', 260, 115)

def a23(cv, t):
    cam(cv, t, 1.0, 1.15, 540, 900, 14 if t > wt('failed') else 3, 0.8); high_sky(cv, t, 1.0)
    glove_hand(cv, t, 520, 900, 0.1 * seg(t, wt('failed'), wt('failed') + 0.4))
    for i in range(5):
        d = (t * 3 + i / 5) % 1
        circ(cv, 420 - d * 190, 960 + d * 80 + 20 * i - 40, 14 + 20 * d, '#ffffff', 0.8 * (1 - d), 0)
    title(cv, t, wt('gloves') - 0.1, 'GLOVE FAIL', 330, 160, '#ff5a4a')

def a24(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900); high_sky(cv, t, 1.0)
    k = e_out(seg(t, _t0, wt('balloon') + 0.2))
    glove_hand(cv, t, 500, 900, 0.1 + 0.9 * k + 0.03 * math.sin(t * 14))
    title(cv, t, wt('puffed') - 0.05, 'PUFFED UP', 320, 150, '#ffd84a')
    title(cv, t, wt('working') - 0.15, 'USELESS', 510, 130, '#ff5a4a')

def a25(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 850, 5, 1.0); high_sky(cv, t, 0.9)
    balloon(cv, t, 250, 900, 0.65, False)
    u = seg(t, wt('jumped') - 0.15, wt('jumped') + 1.2)
    floater(cv, t, 420 + 330 * u, 700 + 500 * u * u, 1.7, 0.3 + 3.2 * u, col='#c9ced8', eyes='open', mouth='grit', brow=-0.6, flail=0.5)
    title(cv, t, wt('jumped') - 0.05, 'JUMPED ANYWAY', 250, 115, '#ffd84a')

def a26(cv, t):
    cam(cv, t, 1.2, 1.0, 540, 800); space(cv, t, 2350)
    floater(cv, t, 680, 1010, 2.2, 0.7 + 0.15 * math.sin(t), eyes='closed', mouth='flat', brow=0.3, flail=0.1, skin='#b9c4e8')
    man(cv, 120, 1130 + 10 * math.sin(t * 2), 1.0, 1, '#dfe3ea', 'hair', eyes='wide', mouth='open')
    pop(cv, t, _t0 + 0.3, 'NOBODY COMING?', 540, 520, 100)
    title(cv, t, wt('minute') - 0.3, '1 MINUTE:', 260, 130)
    title(cv, t, wt('stops') - 0.1, 'BLOOD STOPS', 390, 100, '#ff5a4a')

def a27(cv, t):
    cam(cv, t, 1.0, 1.15, 540, 850); space(cv, t, 2350, False, '#3a3a4a')
    clock(cv, t, 540, 800, 280, seg(t, _t0, wt('dead') + 0.2))
    title(cv, t, wt('two') - 0.1, '2 MINUTES', 330, 160, '#ffd84a')
    stamp(cv, 'GAME OVER', t, wt('dead') - 0.1, 830, 180, '#ffffff')

def a28(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 850); cabin(cv, t)
    for i, x in enumerate((240, 540, 830)):
        cosmo(cv, t + i, x, 1210, 1.5, 1, mouth='smile')
    stamp(cv, '1971', t, wt('1971') - 0.15, 760, 170, '#ffd84a')
    title(cv, t, wt('three') - 0.1, '3 COSMONAUTS', 205, 110)

def a29(cv, t):
    cam(cv, t, 1.4, 1.5, 540, 850); cabin(cv, t, warn=t > wt('popped'))
    u = seg(t, wt('popped') - 0.1, wt('popped') + 0.1)
    rect(cv, 370, 790, 340, 90, '#8d96a8', 1, 9); circ(cv, 540, 835, 70, '#b9bfc9', 1, 9)
    cv.save(); cv.translate(540, 835 - 160 * u); cv.rotate(400 * max(0, t - wt('popped'))); circ(cv, 0, 0, 62, '#c23b3b', 1, 8); line(cv, -50, 0, 50, 0, INK, 14); line(cv, 0, -50, 0, 50, INK, 14); cv.restore()
    if u > 0:
        for i in range(12):
            d = (t * 3 + i / 12) % 1
            circ(cv, 540 + 260 * d * math.sin(i * 2.3), 830 - 280 * d, 16 + 34 * d, '#ffffff', 0.85 * (1 - d), 0)
    title(cv, t, wt('valve') - 0.1, 'THE VALVE', 650, 100)
    title(cv, t, wt('popped') - 0.05, 'POP!', 1100, 180, '#ff5a4a')

def a30(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 800); steppe(cv, t)
    u = e_out(seg(t, _t0, wt('perfectly') + 0.1))
    chute(cv, t, 540, 200 + 620 * u, 1.0)
    title(cv, t, wt('perfectly') - 0.1, 'PERFECT LANDING', 250, 105, '#8ef09a')

def a31(cv, t):
    cam(cv, t, 1.0, 1.15, 560, 900); steppe(cv, t)
    capsule(cv, t, 640, 1210, 1.5, e_out(seg(t, wt('opened'), wt('opened') + 0.5)))
    man(cv, 180 + 90 * e_out(seg(t, _t0, wt('hatch'))), 1220, 1.7, 1, '#3f6fb0', 'hair', walk_pose(t * 1.6), mouth='smile')
    man(cv, 960 - 40 * e_out(seg(t, _t0, wt('hatch'))), 1240, 1.5, -1, '#3f6fb0', 'hair', walk_pose(t * 1.6 + .5), mouth='flat')
    title(cv, t, wt('hatch') - 0.2, 'OPEN THE HATCH...', 300, 100)

def a32(cv, t):
    cam(cv, t, 1.25, 1.05, 540, 950); cabin(cv, t)
    cv.drawRect(skia.Rect.MakeWH(W, H), paint('#05070d', 0.45))
    for i, x in enumerate((240, 540, 830)):
        cosmo(cv, 0, x, 1210, 1.5, 1, eyes='closed', slump=1)
    title(cv, t, wt('seats') - 0.2, 'STILL IN THEIR SEATS', 700, 88)
    stamp(cv, 'DEAD', t, wt('dead') - 0.1, 260, 200, '#ff5a4a')

def a33(cv, t):
    cam(cv, t, 1.0, 1.18, 540, 800, 2, 3.0); space(cv, t, 2150, False)
    for i, x in enumerate((300, 540, 780)):
        y = 800 + 18 * math.sin(t * 1.5 + i)
        star(cv, x, y, 85 * e_back(seg(t, _t0 + i * 0.2, _t0 + i * 0.2 + 0.3)), '#ffd84a')
    title(cv, t, wt('only') - 0.1, 'THE ONLY PEOPLE', 330, 110)
    title(cv, t, wt('died') - 0.1, 'TO DIE IN SPACE', 480, 110, '#ff5a4a')

def a34(cv, t):
    cam(cv, t, 1.15, 1.0, 540, 850); cabin(cv, t)
    for i, x in enumerate((240, 540, 830)):
        suit(cv, t + i, x, 1220, 1.6, hose=False, mouth='smile')
    title(cv, t, wt('crews') - 0.1, 'NOW: SUITS ON', 700, 120, '#8ef09a')

def cEnd(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 800); space(cv, t, 2150)
    floater(cv, t, 540, 1000, 2.6, 0.3 * math.sin(t * 2), eyes='wide', mouth='open')
    pop(cv, t, _t0, 'NO SUIT = 15 SECONDS', 540, 330, 92, '#ffd84a')
    pop(cv, t, _t0 + 0.2, 'WOULD YOU GO?', 540, 480, 110)

def mid(a, b, f=0.5): return a + (b - a) * f
_S = [(0, a01), (wt('you', 1) - 0.1, a02), (wt('but') - 0.05, a03),
      (ls(1), a04), (wt('and', 0) - 0.05, a05),
      (ls(2), a06), (wt('and', 1) - 0.05, a07),
      (ls(3), a08), (wt('before') - 0.1, a09),
      (ls(4), a10), (wt('NASA') - 0.15, a11), (wt('lost') - 0.3, a12),
      (ls(5), a13), (wt('spit') - 0.1, a14), (wt('and', 3) - 0.05, a15),
      (ls(6), a16), (wt('and', 4) - 0.05, a17),
      (ls(7), a18), (ls(8), a19), (wt('and', 5) - 0.05, a20),
      (ls(9), a21), (wt('to', 2) - 0.1, a22), (wt('and', 6) - 0.05, a23),
      (ls(10), a24), (wt('and', 8) - 0.05, a25),
      (ls(11), a26), (wt('and', 9) - 0.05, a27),
      (ls(12), a28), (wt('when') - 0.1, a29),
      (ls(13), a30), (wt('but', 2) - 0.05, a31), (wt('all') - 0.05, a32),
      (ls(14), a33), (wt('crews') - 0.6, a34),
      (TEND, cEnd)]
SCENES = [(a, (_S[i + 1][0] if i + 1 < len(_S) else DUR + 0.5), fn, 'fade' if fn is cEnd else None) for i, (a, fn) in enumerate(_S)]
NO_CAPTIONS = [(TEND, DUR + 1)]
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
