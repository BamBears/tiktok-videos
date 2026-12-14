"""Episode 11: Lake Nyos, 1986 (~76 s)."""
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

def day(cv, t, lake=True, lcol='#2f8fd0', huts=True, gy=1150):
    sky(cv, [(0, '#4aa3e8', 1), (0.55, '#bfe6ff', 1), (1, '#e8f6e0', 1)])
    cv.drawCircle(880, 230, 120, paint('#fff2a8', 0.5, blur=40)); circ(cv, 880, 230, 70, '#ffe36b', 1, 0)
    clouds(cv, t)
    hills(cv, 820, 240, '#7fa8a0', 3, 200)
    hills(cv, 920, 170, '#5d9a55', 8, 160)
    for i, x in enumerate((70, 190, 330, 760, 900, 1030)): tree(cv, x, 915 + 25 * (i % 2), 0.55)
    rect(cv, -200, 940, W + 400, H, GRASS, 1, 0)
    if lake: water(cv, t, 920, 1100, lcol)
    if huts:
        hut(cv, 150, 1185, 0.85); hut(cv, 960, 1170, 0.7)
    palm(cv, 40, 1300, 1.3, t); palm(cv, 1050, 1270, 1.1, t + 1)
    grass(cv, gy)

def night(cv, t, lake=True, lcol='#1d3f66', huts=True, lit=True, gy=1150):
    sky(cv, [(0, '#050a1e', 1), (0.55, '#182a55', 1), (1, '#33406a', 1)])
    r = random.Random(4)
    for i in range(130):
        cv.drawCircle(r.uniform(0, W), r.uniform(0, 800), r.uniform(1.2, 4), paint('#ffffff', 0.4 + 0.6 * abs(math.sin(t * 2 + i))))
    cv.drawCircle(860, 240, 110, paint('#cfe0ff', 0.35, blur=40)); circ(cv, 860, 240, 64, '#eef2ff', 1, 0)
    for dx, dy, rr in ((-18, -12, 14), (20, 16, 10)): circ(cv, 860 + dx, 240 + dy, rr, '#c4cbe0', 1, 0)
    hills(cv, 820, 240, '#1f2f4c', 3, 200)
    hills(cv, 920, 170, '#1c3b34', 8, 160)
    for i, x in enumerate((70, 190, 330, 760, 900, 1030)): tree(cv, x, 915 + 25 * (i % 2), 0.55, '#12291f')
    rect(cv, -200, 940, W + 400, H, '#1f3a2c', 1, 0)
    if lake:
        water(cv, t, 920, 1100, lcol, '#8fb4e8')
        oval(cv, 760, 975, 190, 26, '#dfe8ff', 0.45, 0)
    if huts:
        hut(cv, 150, 1185, 0.85, lit, '#6f4a34'); hut(cv, 960, 1170, 0.7, lit, '#6f4a34')
    palm(cv, 40, 1300, 1.3, t, '#1c3f2a'); palm(cv, 1050, 1270, 1.1, t + 1, '#1c3f2a')
    grass(cv, gy, 5, '#14301f')

def mist(cv, t, x, y, w, h, n=30, seed=2, a=0.8):
    billow(cv, x, y, w, h, t, seed, '#f4f8f4', '#aebfba', n, a, 1.4)

def shade_bg(cv, a=0.35, col='#000000'):
    cv.drawRect(skia.Rect.MakeWH(W, H), paint(col, a))

def cutaway(cv, t, lcol='#2b7fc0', gas=1.0, leak=True, magma=True):
    sky(cv, [(0, '#5ab0ec', 1), (0.3, '#cfeeff', 1), (1, '#cfeeff', 1)])
    clouds(cv, t, 220, 0.8)
    hills(cv, 640, 150, '#6fa85f', 12, 190)
    rect(cv, -100, 640, W + 200, H, '#6b4f3a', 1, 0)
    rr = random.Random(31)
    for i in range(140):
        oval(cv, rr.uniform(0, W), rr.uniform(660, 1900), rr.uniform(20, 60), rr.uniform(10, 26), '#55402f', 1, 0)
    bowl = [(60, 640), (130, 900), (240, 1120), (420, 1230), (660, 1230), (850, 1110), (950, 900), (1020, 640)]
    p = skia.Path(); p.moveTo(*bowl[0])
    for q in bowl[1:]: p.lineTo(*q)
    p.close()
    cv.drawPath(p, paint(shader=linear(0, 660, 0, 1230, [(0, lcol, 1), (1, '#0d2444', 1)]))); cv.drawPath(p, paint(INK, stroke=10))
    cv.save(); cv.clipPath(p, doAntiAlias=True)
    for i in range(7):
        x = (i * 190 + t * 40) % 1300 - 100; line(cv, x, 668 + 6 * math.sin(t * 3 + i), x + 90, 668, '#d8f3ff', 7)
    if gas > 0:
        cv.drawRect(skia.Rect.MakeLTRB(0, 1230 - 250 * gas, W, 1240), paint('#d9e85a', 0.45))
        for i in range(int(60 * gas)):
            x = rr.uniform(220, 860); y = rr.uniform(1235 - 240 * gas, 1215)
            circ(cv, x + 7 * math.sin(t * 3 + i), y + 7 * math.cos(t * 2.6 + i), rr.uniform(9, 20), '#f2ffb0', 0.9, 3)
    for k, (fy, d) in enumerate(((780, 1), (900, -1))):
        fx = 540 + d * (260 * math.sin(t * 0.7 + k))
        oval(cv, fx - 40, fy - 20, 80, 40, '#f2a33a', 1, 4)
        poly(cv, [(fx - d * 36, fy), (fx - d * 72, fy - 24), (fx - d * 72, fy + 24)], '#f2a33a', 1, 4)
        circ(cv, fx + d * 20, fy - 5, 6, INK, 1, 0)
    cv.restore()
    if magma:
        cv.drawCircle(540, 1720, 340, paint('#ff7a2a', 0.45, blur=60))
        billow(cv, 540, 1730, 800, 300, t, 14, '#ffd25a', '#d8431f', 30, 1.0, 0.8)
    if leak:
        for i in range(22):
            d = (t * 0.55 + i / 22) % 1
            x = 540 + 140 * math.sin(i * 1.9) * (1 - d * 0.4) + 14 * math.sin(t * 5 + i); y = 1640 - 440 * d
            circ(cv, x, y, 10 + 8 * (i % 3), '#f2ffb0', 0.95, 3)

def bottle(cv, t, x, y, s=1.0, shake=0.0, spray=0.0):
    cv.save(); cv.translate(x + shake * 26 * math.sin(t * 46), y); cv.rotate(shake * 7 * math.sin(t * 39)); cv.scale(s, s)
    p = skia.Path()
    p.moveTo(-60, -520); p.lineTo(60, -520); p.lineTo(60, -430); p.cubicTo(70, -370, 180, -340, 180, -230)
    p.lineTo(180, 180); p.quadTo(180, 250, 110, 250); p.lineTo(-110, 250); p.quadTo(-180, 250, -180, 180)
    p.lineTo(-180, -230); p.cubicTo(-180, -340, -70, -370, -60, -430); p.close()
    cv.drawPath(p, paint('#bfeadb', 0.5))
    cv.save(); cv.clipPath(p, doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeLTRB(-200, -250, 200, 260), paint('#a8402a', 0.92))
    r = random.Random(12)
    for i in range(46):
        d = (t * r.uniform(0.2, 0.5) * (1 + 3 * shake) + r.random()) % 1
        circ(cv, r.uniform(-160, 160), 240 - 480 * d, r.uniform(7, 18), '#ffd9c8', 0.9, 0)
    cv.restore()
    cv.drawPath(p, paint(INK, stroke=12))
    rect(cv, -180, -90, 360, 170, '#ffffff', 1, 8); draw_text(cv, 'FIZZ', 0, 35, TF_TITLE, 120, '#d8432f')
    line(cv, -130, -200, -130, -120, '#ffffff', 18, 0.6)
    if spray <= 0:
        rect(cv, -72, -580, 144, 62, '#e0503a', 1, 9)
    else:
        rect(cv, -72 + 200 * spray, -580 - 330 * spray, 144, 62, '#e0503a', 1, 9)
        for i in range(40):
            d = (t * 2.2 + i / 40) % 1
            circ(cv, 190 * d * math.sin(i * 2.7), -530 - 420 * d * spray, 12 + 26 * d, '#fff0ea', 0.9 * (1 - d * 0.6), 0)
    cv.restore()

def africa(cv, t, zoom):
    sky(cv, [(0, '#12406a', 1), (1, '#1f6a9a', 1)])
    for i in range(34):
        y = 60 + i * 56; x = (i * 263 + t * 30) % 1200 - 80
        line(cv, x, y, x + 90, y, '#6fb8e0', 6, 0.5)
    pts = [(250, 470), (420, 400), (640, 420), (700, 520), (800, 540), (860, 700), (990, 720), (880, 900), (830, 1010), (850, 1150),
           (740, 1340), (650, 1500), (560, 1510), (500, 1350), (470, 1180), (480, 1040), (430, 930), (280, 920), (150, 800), (130, 650)]
    cv.save(); cx, cy = 470, 940
    z = 1 + 1.9 * zoom
    cv.translate(lerp(cx, 540, zoom), lerp(cy, 880, zoom)); cv.scale(z, z); cv.translate(-cx, -cy)
    poly(cv, pts, '#e0c07a', 1, 7)
    poly(cv, [(300, 520), (640, 500), (760, 640), (520, 700), (280, 660)], '#e8ca80', 1, 0)
    poly(cv, [(430, 1000), (640, 950), (760, 1100), (620, 1200), (500, 1150)], '#5d9a55', 1, 0)
    poly(cv, [(470, 850), (520, 870), (530, 930), (565, 990), (545, 1030), (470, 1010), (430, 985), (450, 930), (495, 900)], '#e0503a', 1, 4)
    circ(cv, 480, 940, 9, '#2f8fd0', 1, 3)
    cv.restore()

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

def fly(cv, x, y, s=1.0, down=True):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    for sx in (-1, 1): oval(cv, sx * 8 - 26 + sx * 24, -44, 52, 30, '#dfeaf5', 0.9, 4)
    oval(cv, -34, -24, 68, 50, '#22201f', 1, 5)
    for k in (-1, 0, 1): line(cv, k * 18, 22, k * 30, 48, INK, 5)
    circ(cv, 36, -2, 20, '#22201f', 1, 4)
    for d in (-1, 1): line(cv, 28, -10 + 8 * (d + 1) * 0, 44, 6, '#ff6a5a', 4) if False else None
    line(cv, 28, -10, 44, 6, '#ff6a5a', 5); line(cv, 28, 6, 44, -10, '#ff6a5a', 5)
    cv.restore()

def car(cv, t, x, yg, s=1.0):
    cv.save(); cv.translate(x, yg + 4 * math.sin(t * 30)); cv.scale(s, s)
    poly(cv, [(-200, -40), (-200, -110), (-110, -120), (-60, -190), (80, -190), (130, -120), (210, -105), (210, -40)], '#e0503a', 1, 8)
    poly(cv, [(-48, -175), (10, -175), (10, -122), (-90, -122)], '#bfe6ff', 1, 5); poly(cv, [(28, -175), (72, -175), (108, -122), (28, -122)], '#bfe6ff', 1, 5)
    circ(cv, 45, -145, 26, BROWN, 1, 4); circ(cv, 37, -150, 7, '#ffffff', 1, 2); circ(cv, 57, -150, 7, '#ffffff', 1, 2); oval(cv, 40, -138, 16, 14, INK, 1, 0)
    for wx in (-120, 120):
        circ(cv, wx, -36, 46, '#22201f', 1, 6); circ(cv, wx, -36, 18, '#cfd5df', 1, 4)
        line(cv, wx, -36, wx + 36 * math.cos(t * 25), -36 + 36 * math.sin(t * 25), '#cfd5df', 7)
    cv.restore()

def qmarks(cv, t, t0, pts, size=130):
    for i, (x, y) in enumerate(pts):
        pop(cv, t, t0 + 0.14 * i, '?', x, y + 12 * math.sin(t * 5 + i), size, '#ffd84a', (-12, 10, -6)[i % 3])

def title(cv, t, t0, s, y=260, size=120, col='#ffffff', rot=-3):
    pop(cv, t, t0, s, 540, y, size, col, rot)

# ---------------------------------------------------------------- scenes
def a01(cv, t):
    cam(cv, t, 1.25, 1.02, 540, 1000, 6, 1.5); night(cv, t)
    u = e_out(seg(t, 0, 3.0))
    mist(cv, t, 540, 980 + 90 * u, 500 + 700 * u, 230 + 100 * u, 34)
    title(cv, t, 0.05, 'A KILLER LAKE', 300, 140, '#ffd84a')
    n = int(1746 * seg(t, wa(0, 'killed'), wa(0, '1,746') + 1.0))
    if t > wa(0, 'killed'):
        txt(cv, f'{n:,}', 540, 540, 220, '#ff5a4a', st=16)
        title(cv, t, wa(0, '1,746'), 'PEOPLE', 660, 100)

def a02(cv, t):
    cam(cv, t, 1.0, 1.14, 540, 1050); night(cv, t, lake=False, lit=False)
    lying(cv, 330, 1130, 1.0, 1, CLOTH[2]); lying(cv, 760, 1190, 1.15, -1, CLOTH[1]); lying(cv, 450, 1270, 1.2, 1, CLOTH[0])
    mist(cv, t, 540, 1300, 1300, 220, 30, 4, 0.45)
    title(cv, t, wa(0, 'in', 0) - 0.1, 'IN ONE NIGHT', 420, 140)

def a03(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900); day(cv, t, huts=False)
    f = v(cv, 540, 1220 + 6 * math.sin(t * 5), 1.85, 1, CLOTH[1], eyes='wide', mouth='flat', brow=0.5)
    cx, cy = 540, 1220 - 130 * 1.85 + 6 * math.sin(t * 5)
    cv.drawOval(skia.Rect.MakeXYWH(cx - 130, cy - 34, 260, 100), paint('#e0503a', stroke=46)); cv.drawOval(skia.Rect.MakeXYWH(cx - 130, cy - 34, 260, 100), paint('#ffffff', stroke=14))
    title(cv, t, wa(0, 'not') - 0.1, 'NOBODY', 300, 170, '#ffd84a')
    title(cv, t, wa(0, 'drowned') - 0.1, 'DROWNED', 470, 170, '#ffffff')

def a04(cv, t):
    z = e_io(seg(t, _t0 + 0.2, _t0 + 1.4))
    africa(cv, t, z)
    title(cv, t, _t0, 'AFRICA', 260, 150)
    title(cv, t, wa(1, 'Nyos') - 0.1, 'LAKE NYOS', 420, 150, '#ffd84a')
    if t > wa(1, 'Cameroon') - 0.1:
        title(cv, t, wa(1, 'Cameroon') - 0.1, 'CAMEROON', 1140, 120)
        cv.drawCircle(540, 880, 60 + 40 * ((t * 1.6) % 1), paint('#ffd84a', 1 - (t * 1.6) % 1, stroke=10))

def a05(cv, t):
    cam(cv, t, 1.18, 1.0, 540, 950, 0, 2.4); day(cv, t)
    birds(cv, t, 500)
    v(cv, 430, 1200, 1.4, 1, CLOTH[2], sit_pose(t), eyes='closed', mouth='smile')
    line(cv, 500, 1020, 690, 900, '#6b4a2a', 9); line(cv, 690, 900, 690, 1020 + 10 * math.sin(t * 3), '#ffffff', 3)
    cow(cv, 790, 1260, 0.75, face=-1)
    title(cv, t, wa(1, 'peaceful') - 0.15, 'SO PEACEFUL...', 320, 130)

def a06(cv, t):
    cam(cv, t, 1.0, 1.16, 540, 820); day(cv, t, lake=False, huts=False)
    poly(cv, [(40, 1100), (330, 640), (430, 690), (540, 650), (660, 700), (760, 640), (1040, 1100)], '#7a6150', 1, 8)
    poly(cv, [(330, 640), (430, 690), (540, 650), (660, 700), (760, 640), (660, 790), (540, 760), (420, 800)], '#4f3d32', 1, 0)
    water(cv, t, 660, 750, '#2f8fd0', x0=360, x1=720)
    for i in range(7):
        d = (t * 0.45 + i / 7) % 1
        cv.drawCircle(540 + 60 * math.sin(i * 2), 650 - 260 * d, 24 + 50 * d, paint('#e8ecf0', 0.55 * (1 - d)))
    title(cv, t, wa(2, 'old') - 0.15, 'OLD VOLCANO', 300, 135, '#ffd84a')
    v(cv, 170, 1250, 1.3, 1, CLOTH[0], eyes='wide', mouth='flat', brow=0.6)
    qmarks(cv, t, wa(2, 'volcano'), [(250, 930)], 110)

def a07(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 1200); cutaway(cv, t, gas=0.15 + 0.5 * seg(t, _t0, _t0 + 2))
    title(cv, t, wa(2, 'gas') - 0.05, 'SNEAKY GAS', 330, 140, '#eaff6a')
    arrow(cv, [(330, 1600), (320, 1420), (400, 1270)], seg(t, wa(2, 'deep'), wa(2, 'deep') + 0.5), '#ffd84a', 34)

def a08(cv, t):
    cam(cv, t, 1.55, 1.7, 540, 1150, 0, 1.6); cutaway(cv, t, gas=0.65 + 0.2 * seg(t, _t0, _t0 + 1.5))
    title(cv, t, _t0, 'LEAKING IN...', 700, 90)

def a09(cv, t):
    cam(cv, t, 1.1, 1.18, 540, 1000); cutaway(cv, t, gas=0.85, leak=False, magma=False)
    for i, x in enumerate((330, 540, 750)):
        k = e_out(seg(t, wa(3, 'weight') - 0.1 + i * 0.12, wa(3, 'kept') + i * 0.12))
        arrow(cv, [(x, 640), (x, 920)], k, '#ffffff', 56, head=110)
    title(cv, t, wa(3, 'weight') - 0.1, 'WATER = A HEAVY LID', 330, 105)
    title(cv, t, wa(3, 'trapped') - 0.1, 'TRAPPED', 1370 - 900, 150, '#eaff6a')

def kitchen(cv, t, c='#f2c46a'):
    sky(cv, [(0, c, 1), (1, '#f8e2a8', 1)])
    for i in range(12): line(cv, i * 100, 0, i * 100, 1180, '#e8b358', 26)
    rect(cv, 80, 330, 250, 260, '#9fd8ee', 1, 10); line(cv, 205, 330, 205, 590, INK, 8); line(cv, 80, 460, 330, 460, INK, 8)
    circ(cv, 270, 390, 34, '#ffe36b', 1, 0)
    rect(cv, 760, 420, 280, 30, '#8a5a36', 1, 6)
    for i, col in enumerate(('#3f8fd0', '#2f9e6e', '#e0503a')): rect(cv, 780 + i * 85, 330, 55, 90, col, 1, 6)
    rect(cv, -200, 1180, W + 400, H, '#a86a42', 1, 6)
    for i in range(9): line(cv, i * 140 - 60, 1180, (i * 140 - 600) * 2 + 540, H, '#8f5636', 6)

def a10(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 900); kitchen(cv, t)
    bottle(cv, t, 620, 930, 1.0)
    v(cv, 200, 1250, 1.7, 1, CLOTH[2], eyes='wide', mouth='open', brow=0.4)
    title(cv, t, wa(3, 'fizz') - 0.1, 'LIKE SODA', 250, 150, '#e0503a')
    title(cv, t, wa(3, 'sealed') - 0.1, 'SEALED SHUT', 1140, 110)

def calendar(cv, t, x, y, s):
    cv.save(); cv.translate(x, y); cv.scale(s, s); cv.rotate(-3)
    rect(cv, -240, -200, 480, 460, '#f7f4ea', 1, 12); rect(cv, -240, -200, 480, 120, '#d8432f', 1, 12)
    draw_text(cv, 'AUGUST', 0, -112, TF_TITLE, 92, '#ffffff')
    draw_text(cv, '21', 0, 170, TF_TITLE, 270, INK)
    draw_text(cv, '1986', 0, 235, TF_TITLE, 60, '#d8432f')
    for dx in (-140, 140): line(cv, dx, -235, dx, -170, INK, 26)
    cv.restore()

def a11(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 850); night(cv, t)
    shade_bg(cv, 0.3)
    k = e_back(seg(t, _t0, _t0 + 0.3))
    calendar(cv, t, 540, 620, k)
    if t > wa(4, 'around') - 0.1:
        circ(cv, 540, 1060, 150, '#f4f1e8', 1, 12)
        for i in range(12):
            a = i * math.pi / 6; line(cv, 540 + math.cos(a) * 118, 1060 + math.sin(a) * 118, 540 + math.cos(a) * 138, 1060 + math.sin(a) * 138, INK, 7)
        u = e_out(seg(t, wa(4, 'around') - 0.1, wa(4, 'nine') + 0.3))
        a = -math.pi / 2 + u * 1.5 * math.pi
        line(cv, 540, 1060, 540 + math.cos(a) * 80, 1060 + math.sin(a) * 80, INK, 18); line(cv, 540, 1060, 540, 945, INK, 10); circ(cv, 540, 1060, 17, INK, 1, 0)
        title(cv, t, wa(4, 'nine') - 0.05, '9 PM', 270, 190, '#ffd84a')

def a12(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900, 18, 1.0); kitchen(cv, t, '#d88a5a')
    bottle(cv, t, 540, 920, 1.05, shake=1.0)
    title(cv, t, wa(4, 'shook') - 0.1, 'SHAKE!!', 330, 170, '#ff5a4a', 6)
    for sx in (-1, 1):
        for k in range(3):
            line(cv, 540 + sx * (270 + k * 40), 700 + k * 150, 540 + sx * (330 + k * 40), 680 + k * 150 + 30 * math.sin(t * 30), INK, 14)

def a13(cv, t):
    sh = 14 if t > wa(4, 'landslide') else 4
    cam(cv, t, 1.05, 1.15, 540, 900, sh, 1.6); night(cv, t, huts=False)
    poly(cv, [(-100, 1150), (-100, 420), (180, 520), (330, 760), (470, 1010), (520, 1150)], '#4a3a30', 1, 8)
    u = e_in(seg(t, _t0, wa(4, 'landslide') + 0.35))
    r = random.Random(6)
    for i in range(16):
        d = clamp(u * 1.6 - r.random() * 0.6)
        x = 90 + 480 * d + r.uniform(-60, 60); y = 500 + 520 * d * d + r.uniform(-50, 50) * (1 - d)
        cv.save(); cv.translate(x, y); cv.rotate(300 * d + i * 40); sz = r.uniform(34, 88)
        poly(cv, [(-sz / 2, -sz / 3), (0, -sz / 2), (sz / 2, -sz / 6), (sz / 3, sz / 2), (-sz / 3, sz / 3)], '#8a7a6a', 1, 6); cv.restore()
    if t > wa(4, 'landslide') + 0.1:
        for i in range(18):
            d = clamp((t - wa(4, 'landslide') - 0.1) * 1.6)
            circ(cv, 560 + 260 * math.cos(i) * d, 1010 - 300 * d * abs(math.sin(i * 1.7)) + 300 * d * d, 26 * (1 - d * 0.5), '#cfe8ff', 1, 4)
    title(cv, t, wa(4, 'landslide') - 0.1, 'LANDSLIDE?', 300, 160, '#ffd84a')

def a14(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 1050, 16 if t > wa(5, 'rumble') - 0.1 else 2, 1.2); night(cv, t)
    for i, x in enumerate((360, 540, 720)):
        v(cv, x, 1230, 1.45, 1 if x < 600 else -1, CLOTH[i + 1], eyes='wide', mouth='open', brow=0.8)
        pop(cv, t, wa(5, 'heard') + 0.1 * i, '!', x, 790, 130, '#ffd84a')
    title(cv, t, wa(5, 'rumble') - 0.1, 'RRRUMBLE', 420, 180, '#ffffff', -6 + 4 * math.sin(t * 40))

def a15(cv, t):
    cam(cv, t, 1.1, 1.22, 540, 850); night(cv, t, huts=False)
    shade_bg(cv, 0.3)
    v(cv, 300, 1300, 3.0, 1, CLOTH[3], eyes='wide', mouth='open', brow=0.8)
    for i in range(6):
        d = (t * 1.1 + i / 6) % 1
        cv.drawArc(skia.Rect.MakeXYWH(850 - 460 * d - 140, 760 - 260, 280, 520), 120, 120, False, paint('#bfe3ff', 1 - d * 0.6, stroke=16))
    for i, (x, y) in enumerate(((760, 560), (920, 760), (720, 980), (900, 1100))):
        circ(cv, x, y + 10 * math.sin(t * 8 + i), 54, '#dfe8ff', 0.75, 5)
        circ(cv, x - 18, y - 14 + 10 * math.sin(t * 8 + i), 8, INK, 1, 0); circ(cv, x + 18, y - 14 + 10 * math.sin(t * 8 + i), 8, INK, 1, 0)
        oval(cv, x - 14, y + 4 + 10 * math.sin(t * 8 + i), 28, 30 + 8 * math.sin(t * 12 + i), INK, 1, 0)
    title(cv, t, wa(5, 'voices') - 0.15, '"MANY VOICES"', 320, 125, '#ffd84a')

def eruption(cv, t, t0, big=1.0):
    u = e_out(seg(t, t0, t0 + 0.9))
    if u <= 0: return
    top = 990 - 620 * u * big
    for k in range(3):
        w = (190 - 55 * k) * big
        line(cv, 540, 1010, 540 + 8 * math.sin(t * 20 + k), top + 60 * k, INK if k == 0 else ('#bfe6ff' if k == 1 else '#ffffff'), w + (14 if k == 0 else 0))
        if k == 0: line(cv, 540, 1010, 540, top, '#7fc4ee', w - 4)
    r = random.Random(3)
    for i in range(70):
        d = (t * r.uniform(0.7, 1.4) + r.random()) % 1
        a = r.uniform(-1.3, 1.3)
        circ(cv, 540 + math.sin(a) * 430 * d * big, top - math.cos(a) * 140 * d + 500 * d * d, r.uniform(8, 24) * (1 - d * 0.4), '#e8f8ff', 0.95 * u, 0)

def a16(cv, t):
    cam(cv, t, 1.2, 1.0, 540, 900, 24, 0.8); night(cv, t, huts=True)
    eruption(cv, t, wa(6, 'exploded') - 0.35)
    if 0 <= t - (wa(6, 'exploded') - 0.3) < 0.18: shade_bg(cv, 0.6 * (1 - (t - wa(6, 'exploded') + 0.3) / 0.18), '#ffffff')
    title(cv, t, wa(6, 'exploded') - 0.15, 'BOOM!', 330, 240, '#ffd84a')

def a17(cv, t):
    cam(cv, t, 1.0, 1.15, 540, 800, 10, 1.6); night(cv, t)
    eruption(cv, t, _t0 - 2, 0.8)
    u = e_out(seg(t, _t0, _t0 + 1.8))
    mist(cv, t, 540, 720 - 100 * u, 300 + 720 * u, 260 + 380 * u, 46, 5, 0.95)
    title(cv, t, wa(6, 'carbon') - 0.1, 'CO2', 640, 250, '#1d2a2a', -4)

def a18(cv, t):
    cam(cv, t, 1.25, 1.0, 540, 900, 6, 2.0); night(cv, t)
    u = e_out(seg(t, _t0, _t0 + 0.9))
    mist(cv, t, 540, 620 + 300 * u, 800 + 700 * u, 700, 60, 8, 0.95)
    v(cv, 540, 1270, 1.3, 1, CLOTH[1], eyes='wide', mouth='open', brow=0.8)
    title(cv, t, _t0, 'GIANT CLOUD', 260, 150, '#ffffff')

def a19(cv, t):
    cam(cv, t, 1.35, 1.5, 540, 1180, 0, 1.4); night(cv, t, lake=False)
    u = seg(t, _t0, _t0 + 1.3)
    mist(cv, t, -250 + 640 * u, 1190, 720, 200, 40, 9, 0.9)
    v(cv, 780, 1240, 1.2, -1, CLOTH[4], eyes='wide', mouth='flat', brow=0.5)
    qmarks(cv, t, wa(7, 'mist') - 0.1, [(780, 900)], 120)
    title(cv, t, wa(7, 'white') - 0.1, 'JUST... MIST?', 830, 90)

def a20(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 850); sky(cv, [(0, '#22304e', 1), (1, '#4a5a7a', 1)])
    for i in range(14): line(cv, i * 90, 0, i * 90 - 300, H, '#2c3a5a', 20)
    rect(cv, -200, 1210, W + 400, H, '#3a3346', 1, 6)
    k = e_io(seg(t, _t0, wa(7, 'heavier') + 0.5))
    ang = 0.26 * k
    poly(cv, [(540, 780), (460, 1210), (620, 1210)], '#8a7a5a', 1, 8)
    lx, ly = 540 - 340 * math.cos(ang), 790 + 340 * math.sin(ang)
    rx, ry = 540 + 340 * math.cos(ang), 790 - 340 * math.sin(ang)
    line(cv, lx, ly, rx, ry, INK, 34); line(cv, lx, ly, rx, ry, '#e0b85a', 20); circ(cv, 540, 790, 34, '#e0b85a', 1, 7)
    mist(cv, t, lx, ly - 110, 280, 200, 26, 3, 1.0); txt(cv, 'CO2', lx, ly - 80, 110, '#1d2a2a', st=0)
    circ(cv, rx, ry - 110, 100, '#bfe6ff', 0.85, 7); txt(cv, 'AIR', rx, ry - 75, 100, '#1d3a5a', st=0)
    for px, py in ((lx, ly), (rx, ry)): line(cv, px - 130, py, px + 130, py, INK, 20)
    title(cv, t, wa(7, 'heavier') - 0.1, 'HEAVIER THAN AIR', 300, 120, '#ffd84a')
    title(cv, t, wa(7, "didn't") - 0.1, 'NO FLOATING AWAY', 1140, 92)

def slope(cv, t):
    sky(cv, [(0, '#0a1230', 1), (1, '#3a4a78', 1)])
    r = random.Random(4)
    for i in range(90):
        cv.drawCircle(r.uniform(0, W), r.uniform(0, 700), r.uniform(1.5, 4), paint('#ffffff', 0.7))
    circ(cv, 900, 220, 56, '#eef2ff', 1, 0)
    hills(cv, 800, 220, '#1f2f4c', 17, 210)
    poly(cv, [(-100, 560), (260, 620), (600, 930), (880, 1130), (1200, 1180), (1200, H), (-100, H)], '#2c5238', 1, 8)
    for i, (x, y) in enumerate(((150, 640), (420, 790), (600, 955))): tree(cv, x, y + 10, 0.6, '#173324')
    hut(cv, 880, 1140, 0.8, True, '#6f4a34'); hut(cv, 1030, 1180, 0.6, True, '#6f4a34')
    grass(cv, 1200, 8, '#17361f')

def a21(cv, t):
    cam(cv, t, 1.0, 1.14, 650, 950, 6, 2.0); slope(cv, t)
    u = e_in(seg(t, _t0, _t0 + 2.1)) * 0.6 + 0.4 * seg(t, _t0, _t0 + 2.1)
    pts = [(80, 530), (330, 650), (600, 890), (820, 1060)]
    for i in range(6):
        d = clamp(u - i * 0.11)
        p, (ex, ey), _ = poly_path(pts, d)
        mist(cv, t, ex, ey, 280, 180, 16, 20 + i, 0.85)
    arrow(cv, [(300, 480), (540, 640), (760, 850)], seg(t, wa(8, 'downhill') - 0.1, wa(8, 'downhill') + 0.5), '#ff5a4a', 46, head=100)
    title(cv, t, wa(8, 'downhill') - 0.1, 'DOWNHILL', 300, 160, '#ffd84a')

def a22(cv, t):
    cam(cv, t, 1.05, 1.0, 540, 950, 9, 1.0); night(cv, t, lake=False, huts=False)
    rect(cv, -200, 1130, W + 400, 160, '#5a4a3a', 1, 6)
    for i in range(10):
        x = 1200 - ((t * 1500 + i * 140) % 1400); line(cv, x, 1210, x + 70, 1210, '#e8d8a8', 12)
    mist(cv, t, 80 + 60 * math.sin(t * 3), 950, 600, 500, 40, 11, 0.95)
    car(cv, t, 720 + 40 * math.sin(t * 2), 1190, 1.35)
    for i in range(7):
        y = 620 + i * 75; x = 1200 - ((t * 1700 + i * 330) % 1500)
        line(cv, x, y, x + 180, y, '#ffffff', 9, 0.7)
    title(cv, t, wa(8, 'fast') - 0.15, 'AS FAST AS A CAR', 320, 120, '#ffd84a')

def a23(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900); sky(cv, [(0, '#1c2440', 1), (1, '#39445f', 1)])
    r = random.Random(8)
    for i in range(36): line(cv, i * 34, 0, i * 34, H, '#222b48', 6)
    rect(cv, -200, 1220, W + 400, H, '#2e2a3a', 1, 6)
    v(cv, 540, 1220, 2.5, 1, CLOTH[0], eyes='wide', mouth='open', brow=0.8)
    u = e_io(seg(t, _t0, wa(9, 'way') + 0.5))
    for i in range(26):
        a = i * 2.39; d = 180 + 30 * (i % 5) + 330 * u
        x, y = 540 + math.cos(a) * d, 800 + math.sin(a) * d * 1.05
        circ(cv, x, y, 40, '#7fd0ff', 1 - 0.3 * u, 4); draw_text(cv, 'O2', x, y + 16, TF_TITLE, 44, INK, 1 - 0.3 * u)
    for i in range(int(34 * u)):
        a = i * 2.39 + 1; d = 160 + 70 * (i % 4) + 7 * math.sin(t * 6 + i)
        circ(cv, 540 + math.cos(a) * d, 850 + math.sin(a) * d * 1.1, 42, '#cfd8cc', 0.9, 4)
    title(cv, t, wa(9, 'air') - 0.1, 'NO OXYGEN', 320, 180, '#ff5a4a')

def a24(cv, t):
    cam(cv, t, 1.15, 1.25, 540, 1100); night(cv, t, lake=False)
    u = e_in(seg(t, wa(9, 'dropped') - 0.15, wa(9, 'dropped') + 0.35))
    for k, (x, col) in enumerate(((640, CLOTH[1]), (450, CLOTH[2]))):
        fc = 1 if k == 0 else -1
        v(cv, x, 1150 + 70 * k, 1.45, fc, col, eyes='closed' if u > 0.2 else 'open', mouth='flat', rot=-fc * 1.45 * u)
    out = seg(t, _t0 + 0.2, wa(9, 'dropped'))
    for dx in (-30, 25): line(cv, 540 + dx - 40, 1250, 540 + dx + 40, 1275, '#5a3a22', 22)
    if out < 1: fire(cv, t, 540, 1250, 0.8 * (1 - out) + 0.05)
    else:
        for i in range(6):
            d = (t * 0.8 + i / 6) % 1
            circ(cv, 540 + 24 * math.sin(i + t), 1230 - 200 * d, 12 + 22 * d, '#aab0b8', 0.6 * (1 - d), 0)
    mist(cv, t, 540, 1300, 1300, 260, 34, 12, 0.55)
    title(cv, t, wa(9, 'dropped') - 0.1, 'THEY JUST DROPPED', 560, 100)

def a25(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 850); sky(cv, [(0, '#c9b98a', 1), (1, '#e8dcb0', 1)])
    for i in range(7): line(cv, i * 190, 0, i * 190 + 120, H, '#d8c89a', 8); line(cv, 0, i * 290, W, i * 290 + 80, '#d8c89a', 8)
    for x, y in ((180, 520), (850, 1080), (230, 1100), (900, 540), (640, 420)):
        poly(cv, [(x - 90, y + 50), (x, y - 70), (x + 90, y + 50)], '#8aa870', 1, 5)
    water(cv, t, 760, 860, '#2f8fd0', x0=450, x1=630)
    u = e_out(seg(t, _t0, wa(10, 'miles') + 0.3))
    rad = 70 + 420 * u
    cv.drawCircle(540, 810, rad, paint('#e0503a', 0.3)); cv.drawCircle(540, 810, rad, paint('#e0503a', stroke=12))
    arrow(cv, [(640, 830), (540 + rad * 0.93, 830 + rad * 0.15)], seg(t, wa(10, 'fifteen') - 0.1, wa(10, 'fifteen') + 0.4), INK, 16, head=50)
    title(cv, t, wa(10, 'fifteen') - 0.1, '15 MILES', 300, 180, '#ff5a4a')
    pop(cv, t, _t0, 'LAKE', 540, 740, 70)

def a26(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 1050); day(cv, t, lake=False)
    shade_bg(cv, 0.25, '#304050')
    for i, (x, y, s, c) in enumerate(((270, 1010, 0.8, '#f4efe2'), (760, 1060, 0.9, '#c9a06a'), (420, 1200, 1.15, '#f4efe2'), (820, 1260, 1.0, '#d8d0c0'))):
        cow(cv, x, y, s, True, c, 1 if i % 2 == 0 else -1)
    n = int(3500 * e_out(seg(t, wa(10, '3,500') - 0.1, wa(10, 'animals'))))
    if t > wa(10, '3,500') - 0.1:
        txt(cv, f'{n:,}', 540, 420, 230, '#ff5a4a', st=16)
        title(cv, t, wa(10, 'farm') - 0.1, 'FARM ANIMALS', 560, 100)

def a27(cv, t):
    cam(cv, t, 1.25, 1.1, 540, 1000, 0, 2.0); day(cv, t, lake=False)
    shade_bg(cv, 0.15, '#ff9a4a')
    u = e_io(seg(t, wa(11, 'woke') - 0.1, wa(11, 'up') + 0.5))
    v(cv, 640, 1210, 1.8, 1, CLOTH[2], sit_pose(t), eyes='tired' if u > 0.5 else 'closed', mouth='open' if u > 0.5 else 'flat', rot=-1.4 * (1 - u))
    for i in range(4):
        a = t * 4 + i * 1.57
        if u > 0.6: star(cv, 670 + 130 * math.cos(a), 800 + 34 * math.sin(a), 26, '#ffd84a')
    title(cv, t, wa(11, 'hours') - 0.1, 'HOURS LATER...', 320, 140)

def a28(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 850); day(cv, t, lake=False, huts=False)
    shade_bg(cv, 0.3, '#3a4050')
    f = v(cv, 540, 1330, 2.7, 1, CLOTH[2], eyes='wide', mouth='frown', brow=0.6)
    for x, y, r in ((482, 1068, 22), (606, 1085, 18), (556, 862, 14)):
        cv.drawCircle(x, y, r * (1 + 0.06 * math.sin(t * 6)), paint('#d8556a')); cv.drawCircle(x, y, r, paint('#8a2a3a', stroke=6))
    title(cv, t, wa(11, 'sores') - 0.1, 'SORES', 360, 180, '#ff8a7a')
    for x, y in ((340, 1070), (750, 1085)):
        arrow(cv, [(x, y - 90), (x + (90 if x < 500 else -90), y - 10)], seg(t, wa(11, 'sores'), wa(11, 'sores') + 0.4), '#ffd84a', 24, head=56)

def a29(cv, t):
    cam(cv, t, 1.15, 1.0, 540, 1000, 0, 2.2); day(cv, t, lake=False)
    shade_bg(cv, 0.45, '#20283a')
    v(cv, 230, 1210, 1.8, 1, CLOTH[2], sit_pose(t), eyes='closed', mouth='frown', brow=0.5)
    lying(cv, 690, 1110, 1.0, 1, CLOTH[3], True); lying(cv, 700, 1240, 1.15, -1, CLOTH[4], True)

def a30(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 900); day(cv, t, huts=True, lcol='#a8452f')
    shade_bg(cv, 0.12, '#40384a')
    v(cv, 360, 1250, 2.2, 1, CLOTH[4], eyes='wide', mouth='open' if int(t * 8) % 2 else 'flat', brow=0.5)
    bubble(cv, t, wa(12, 'flies') - 0.1, 'NO FLIES...', 720, 620, 100, -1)
    title(cv, t, _t0, 'ONE SURVIVOR:', 300, 110, '#ffd84a')

def a31(cv, t):
    cam(cv, t, 1.0, 1.18, 540, 900); sky(cv, [(0, '#7a5a3e', 1), (1, '#a8805a', 1)])
    r = random.Random(3)
    for i in range(220):
        oval(cv, r.uniform(0, W), r.uniform(0, H), r.uniform(10, 46), r.uniform(8, 24), '#8a6644', 1, 0)
    for i in range(9):
        x = r.uniform(80, 500); line(cv, x, r.uniform(200, 1700), x + 500, r.uniform(200, 1700), '#6a4c32', 7)
    for i, (x, y, s) in enumerate(((330, 820, 2.3), (740, 1000, 1.7), (400, 1140, 1.4), (780, 650, 1.3))):
        k = e_back(seg(t, _t0 + i * 0.12, _t0 + i * 0.12 + 0.25))
        cv.save(); cv.translate(x, y); cv.rotate(180 + (i * 37) % 50 - 25); fly(cv, 0, 0, s * k); cv.restore()
    title(cv, t, wa(12, 'dead') - 0.1, 'EVEN THE FLIES', 330, 130, '#ffffff')

def a32(cv, t):
    u = e_io(seg(t, wa(13, 'turned') - 0.3, wa(13, 'red') + 0.3))
    cam(cv, t, 1.0, 1.16, 540, 1000); day(cv, t, lake=False, huts=False)
    water(cv, t, 800, 1220, mix('#2f8fd0', '#9a3a26', u), mix('#bfe8ff', '#e8a070', u))
    birds(cv, t, 500, 2) if u < 0.5 else None
    title(cv, t, _t0, 'BLUE LAKE...' if t < wa(13, 'rusty') - 0.1 else '', 320, 130)
    title(cv, t, wa(13, 'rusty') - 0.1, 'TURNED RED', 340, 165, '#ff6a4a')

def a33(cv, t):
    cam(cv, t, 1.05, 1.15, 540, 1000); cutaway(cv, t, lcol='#a8452f', gas=0.0, leak=False, magma=False)
    r = random.Random(21)
    for i in range(70):
        d = (t * r.uniform(0.25, 0.55) + r.random()) % 1
        circ(cv, r.uniform(260, 820), 1200 - 500 * d, r.uniform(9, 20), '#e8803a', 1, 3)
    for x in (380, 700):
        arrow(cv, [(x, 1150), (x, 800)], seg(t, wa(13, 'dragged') - 0.1, wa(13, 'up') + 0.3), '#ffd84a', 40, head=86)
    title(cv, t, wa(13, 'iron') - 0.1, 'IRON = RUST', 340, 160, '#ffb070')

def lab(cv, t):
    sky(cv, [(0, '#2a3440', 1), (1, '#47566a', 1)])
    for i in range(7): line(cv, i * 180, 0, i * 180, 1200, '#222a35', 8)
    for y in (430, 760): line(cv, 0, y, W, y, '#222a35', 8)
    rect(cv, 250, 520, 580, 400, '#e8eef0', 1, 12)
    water(cv, t, 720, 860, '#2f8fd0', x0=340, x1=740)
    for i in range(3): line(cv, 290, 560 + i * 40, 600 - i * 70, 560 + i * 40, '#8a96a8', 9)
    rect(cv, -200, 1200, W + 400, H, '#5b6472', 1, 6)
    for i in range(9): line(cv, i * 150 - 80, 1200, (i * 150 - 620) * 2.4 + 540, H, '#454d59', 6)

def a34(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 900); lab(cv, t)
    for i, x in enumerate((220, 860)):
        f = Fig(x, 1220 - 122 * 1.9, 1.9, 1 if i == 0 else -1, uniform='#f4f6f8', helmet='hair', hat_col='#2b1c12' if i == 0 else '#8a5a2a', eyes='wide', mouth='frown', brow=-0.5)
        f.draw(cv)
    title(cv, t, wa(14, 'stop') - 0.15, 'HOW DO WE STOP IT?', 300, 110)
    qmarks(cv, t, wa(14, 'stop'), [(360, 480), (540, 450), (720, 480)], 120)

def pipe(cv, x, y0, y1, w=54):
    line(cv, x, y0, x, y1, INK, w + 16); line(cv, x, y0, x, y1, '#f2b134', w)
    for k in range(int((y1 - y0) / 90)):
        line(cv, x - w / 2, y0 + 45 + k * 90, x + w / 2, y0 + 45 + k * 90, '#e0503a', 18)

def a35(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 850, 8 if t > wa(14, 'lake') else 0, 1.6); day(cv, t, huts=False, lake=False)
    water(cv, t, 880, 1220, '#2f8fd0')
    u = e_in(seg(t, wa(14, 'stuck') - 0.15, wa(14, 'into') + 0.3))
    y = -900 + 1500 * u
    pipe(cv, 540, y, y + 450, 90)
    if u >= 0.98:
        for i in range(3): cv.drawOval(skia.Rect.MakeXYWH(540 - 90 - i * 60, 1030 - 20 - i * 12, 180 + i * 120, 40 + i * 24), paint('#dff4ff', 0.9 - i * 0.25, stroke=9))
    title(cv, t, wa(14, 'giant') - 0.1, 'A GIANT STRAW', 320, 130, '#ffd84a')

def fountain(cv, t, x, y, k):
    line(cv, x, y, x + 6 * math.sin(t * 25), y - 560 * k, '#dff4ff', 40)
    r = random.Random(5)
    for i in range(110):
        d = (t * r.uniform(0.6, 1.1) + r.random()) % 1
        sx = r.uniform(-1, 1)
        circ(cv, x + sx * 270 * d, y - 560 * k - 130 * d * k + 640 * d * d, r.uniform(8, 22) * (1 - 0.4 * d), '#eefaff', 0.95 * k, 0)

def a36(cv, t):
    cam(cv, t, 1.12, 1.0, 540, 850, 4, 1.6); day(cv, t, huts=True, lake=False)
    water(cv, t, 900, 1220, '#2f8fd0')
    rect(cv, 420, 1010, 240, 50, '#8a7a5a', 1, 7); pipe(cv, 540, 960, 1010, 60)
    fountain(cv, t, 540, 960, e_out(seg(t, wa(15, 'shoots') - 0.1, wa(15, 'sky'))))
    v(cv, 190, 1280, 1.3, 1, CLOTH[0], hands_up_pose(t * 2, 0.2), eyes='wide', mouth='smile')
    title(cv, t, wa(15, 'fountain') - 0.1, 'FWOOSH!', 260, 170, '#ffffff')

def a37(cv, t):
    cam(cv, t, 1.0, 1.08, 540, 1000); g = 0.85 - 0.6 * seg(t, _t0, _t0 + 2.2)
    cutaway(cv, t, gas=g, leak=False, magma=False)
    pipe(cv, 540, 520, 1180, 66)
    for i in range(14):
        d = (t * 0.9 + i / 14) % 1
        circ(cv, 540 + 10 * math.sin(i + t * 6), 1170 - 640 * d, 15, '#f2ffb0', 1, 3)
    fountain(cv, t, 540, 520, 0.45)
    cx, cy = 860, 440
    circ(cv, cx, cy, 130, '#f4f1e8', 1, 12)
    a = -0.25 * math.pi - (1 - (g - 0.25) / 0.6) * 0.5 * math.pi
    line(cv, cx, cy, cx + 90 * math.cos(a), cy + 90 * math.sin(a), '#d8432f', 16); circ(cv, cx, cy, 16, INK, 1, 0)
    draw_text(cv, 'PRESSURE', cx, cy + 76, TF_TITLE, 46, INK)
    title(cv, t, wa(15, 'lets') - 0.1, 'SLOWLY...', 280, 140, '#8ef09a')

def a38(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900); day(cv, t, lake=False, huts=False)
    water(cv, t, 760, 880, '#2f8fd0', x0=60, x1=330)
    pop(cv, t, _t0, 'NYOS', 195, 700, 90)
    k = e_back(seg(t, wa(16, 'Kivu') - 0.3, wa(16, 'Kivu') + 0.2))
    if k > 0:
        cv.save(); cv.translate(640, 1050); cv.scale(k, k); cv.translate(-640, -1050)
        water(cv, t, 850, 1270, '#1f6fb0', x0=250, x1=1150)
        cv.restore()
    title(cv, t, wa(16, "there's") - 0.1, "THERE'S ANOTHER", 270, 120)
    title(cv, t, wa(16, 'Kivu') - 0.1, 'LAKE KIVU', 440, 170, '#ffd84a')
    title(cv, t, wa(16, 'bigger') - 0.1, 'WAY BIGGER', 1070, 120)

def a39(cv, t):
    cam(cv, t, 1.3, 1.0, 540, 950, 6, 2.0); night(cv, t, lake=False, huts=False)
    water(cv, t, 800, 1120, '#1d4f80', '#8fb4e8')
    r = random.Random(15)
    for i in range(24): hut(cv, r.uniform(40, 1040), r.choice((800, 815)) + r.uniform(-20, 10), 0.3, True, '#6f4a34')
    for i in range(30):
        x = 40 + (i % 10) * 110 + 30 * (i // 10); y = 1080 + (i // 10) * 62
        if t > _t0 + i * 0.03: v(cv, x, y, 0.55, 1 if i % 2 else -1, CLOTH[i % 6], eyes='open', mouth='flat')
    for i in range(14):
        d = (t * 0.5 + i / 14) % 1
        circ(cv, 540 + 300 * math.sin(i * 2.1), 1060 - 190 * d, 9 + 8 * (i % 3), '#f2ffb0', 0.9 * (1 - d), 0)
    n = int(2000000 * e_out(seg(t, wa(16, 'two') - 0.2, wa(16, 'people'))))
    if t > wa(16, 'two') - 0.2:
        txt(cv, f'{n:,}', 540, 420, 180, '#ff5a4a', st=16)
        title(cv, t, wa(16, 'people') - 0.1, 'PEOPLE', 560, 110)

def cEnd(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900); night(cv, t)
    mist(cv, t, 540, 1070, 700 + 120 * (t - _t0), 240, 30, 13, 0.7)
    pop(cv, t, _t0, 'THE LAKE THAT', 540, 330, 120, '#ffffff')
    pop(cv, t, _t0 + 0.12, 'KILLED 1,746', 540, 500, 150, '#ff5a4a')
    pop(cv, t, _t0 + 0.35, 'WOULD YOU LIVE THERE?', 540, 680, 85, '#ffd84a')

_S = [(0, a01), (wa(0, 'people') - 0.05, a02), (wa(0, 'and') - 0.05, a03),
      (ls(1), a04), (wa(1, 'and') - 0.05, a05),
      (ls(2), a06), (wa(2, 'and') - 0.05, a07), (wa(2, 'leaking') - 0.05, a08),
      (ls(3), a09), (wa(3, 'like') - 0.05, a10),
      (ls(4), a11), (wa(4, 'something') - 0.05, a12), (wa(4, 'probably') - 0.05, a13),
      (ls(5), a14), (wa(5, 'and') - 0.05, a15),
      (ls(6), a16), (wa(6, 'and') - 0.05, a17), (wa(6, 'burst') - 0.05, a18),
      (ls(7), a19), (wa(7, 'but') - 0.05, a20),
      (ls(8), a21), (wa(8, 'about') - 0.05, a22),
      (ls(9), a23), (wa(9, 'and') - 0.05, a24),
      (ls(10), a25), (wa(10, 'and') - 0.05, a26),
      (ls(11), a27), (wa(11, 'with') - 0.05, a28), (wa(11, 'next') - 0.05, a29),
      (ls(12), a30), (wa(12, 'because') - 0.05, a31),
      (ls(13), a32), (wa(13, 'from') - 0.05, a33),
      (ls(14), a34), (wa(14, 'stuck') - 0.2, a35),
      (ls(15), a36), (wa(15, 'and') - 0.05, a37),
      (ls(16), a38), (wa(16, 'and') - 0.05, a39),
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
