"""Episode 9: Hannibal crosses the Alps with war elephants, 218 BC (~69 s)."""
import json, math, os, random, sys
sys.path.insert(0, '/home/claude/ep')
import skia
from stick import *

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
TEND = TM['duration'] - 0.9
DUR = TM['duration'] + 1.0

# background + elephant helpers from the t02 reference episode
_src = open('/home/claude/tiktok-videos/stickman_system/episodes/t02_reference/t02.py').read()
GREY = '#8a909b'
exec(_src[_src.index('def elephant('):_src.index('def spear_man(')])

def wt(word, n=0):
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.,?!:').lower() == word.lower():
                if k == n: return w['s']
                k += 1
    raise KeyError(word)

def ls(i): return TM['lines'][i]['s']

RED = '#b33a3a'; ROMAN = '#c9502e'; TRIBE = '#5d7a4a'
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

def soldier(cv, x, yg, s=1.3, face=1, col=RED, pose=None, spear=True, helm='#c9a24a', **kw):
    f = man(cv, x, yg, s, face, col, 'sov' if False else 'hair', pose, helm, **kw)
    if spear:
        sx = x + face * 42 * s
        line(cv, sx, yg - 260 * s, sx - face * 8 * s, yg - 10, INK, 7)
        poly(cv, [(sx, yg - 295 * s), (sx - 11 * s, yg - 256 * s), (sx + 11 * s, yg - 256 * s)], '#d9dde4', 1, 3)
    return f

def hann(cv, x, yg, s=1.8, face=1, patch=False, **kw):
    kw.setdefault('brow', -0.4)
    f = man(cv, x, yg, s, face, RED, 'hair', **kw)
    hx, hy = f.J['head']; r = 34 * s
    rect(cv, hx - r * 0.95, hy - r * 0.95, r * 1.9, r * 0.28, '#e8c14a', 1, 3)
    poly(cv, [(hx - face * r * 0.2, hy - r * 0.95), (hx - face * r * 0.9, hy - r * 1.7), (hx - face * r * 1.3, hy - r * 0.8)], RED, 1, 4)
    if patch:
        line(cv, hx - r, hy - r * 0.45, hx + r, hy + r * 0.12, INK, 7 * s / 1.8)
        circ(cv, hx + face * r * 0.48, hy + r * 0.06, r * 0.23, '#14151a', 1, 0)
    return f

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
def sun(cv, t, x, y, r, col='#ffe9a8'):
    cv.drawCircle(x, y, r * 2.4, paint(col, 0.18, blur=40))
    circ(cv, x, y, r + 4 * math.sin(t * 3), col, 1, 0)

def clouds(cv, t, y=260, a=0.5, col='#ffffff'):
    for k in range(3):
        cx = (150 + k * 430 + 45 * t) % 1400 - 150
        for dx, dy, r in ((0, 0, 70), (75, 14, 52), (-75, 16, 50)):
            cv.drawCircle(cx + dx, y + 80 * (k % 2) + dy, r, paint(col, a))

def alps(cv, t, gy=1150, dusk=False, snowfall=True, ground=True):
    sky(cv, [(0, '#1b2a52' if dusk else '#5f8fd0', 1), (1, '#c98f8f' if dusk else '#dceaf8', 1)])
    sun(cv, t, 860, 260, 62, '#ffd9a0' if dusk else '#fff6cc'); clouds(cv, t, 330, 0.35)
    ridge(cv, gy - 260, 520, '#8296bd' if not dusk else '#5a5f8a', 5, 190, True)
    ridge(cv, gy - 90, 330, '#5d739c' if not dusk else '#3d4268', 9, 140, True)
    forest(cv, gy + 5, 34, 3, 0.55, '#23404a')
    if ground:
        rect(cv, -200, gy, W + 400, H, '#e8eef8', 1, 0); line(cv, -200, gy, W + 200, gy, INK, 6)
        ground_detail(cv, gy, 4, '#5a6c90', 40, 0.35)
    if snowfall:
        snow(cv, t, 120, 7, 90, 190)

def plain(cv, t, gy=1150, seed=2, sky0='#f0a65a', sky1='#ffe3b0', hill='#9a7a4a', gcol='#c9a96a', city=True):
    sky(cv, [(0, sky0, 1), (1, sky1, 1)]); sun(cv, t, 200, 300, 70); clouds(cv, t, 250, 0.45)
    ridge(cv, gy - 130, 260, shade(hill, -0.25), seed, 170)
    if city:
        for i, x in enumerate((60, 190, 800, 930)):
            h = 150 + (i % 2) * 70
            rect(cv, x, gy - 100 - h, 110, h, '#e7d2a8', 1, 4)
            for k in range(3): rect(cv, x + 8 + k * 36, gy - 122 - h, 22, 24, '#e7d2a8', 1, 3)
            rect(cv, x + 40, gy - 60 - h, 30, 48, '#5a3a28', 1, 0)
    ridge(cv, gy - 20, 120, hill, seed + 4, 120)
    rect(cv, -200, gy, W + 400, H, gcol, 1, 0); line(cv, -200, gy, W + 200, gy, INK, 6)
    ground_detail(cv, gy, seed, '#5a3f22', 40, 0.4)

def river(cv, t, gy=1000, bank=True):
    sky(cv, [(0, '#6aa6d8', 1), (1, '#d8eef5', 1)]); sun(cv, t, 880, 270, 60); clouds(cv, t, 280, 0.6)
    ridge(cv, gy - 120, 260, '#8aa3b8', 12, 170, True)
    forest(cv, gy - 5, 40, 8, 0.6, '#2f5a3a')
    rect(cv, -200, gy - 10, W + 400, H, '#3f7fb5', 1, 0); line(cv, -200, gy - 10, W + 200, gy - 10, INK, 6)
    water_lines(cv, t, gy + 30, 1900)

def water_lines(cv, t, y0, y1, col='#bfe2f5'):
    r = random.Random(21)
    for i in range(46):
        x = (r.uniform(0, W) + t * r.uniform(50, 130)) % (W + 200) - 100; y = r.uniform(y0, y1)
        line(cv, x, y, x + r.uniform(30, 90), y, col, 6, 0.5)

def splash(cv, t, t0, x, y, k=1.0, seed=2):
    d = t - t0
    if d < 0 or d > 1.1: return
    r = random.Random(seed)
    for i in range(34):
        a = -math.pi / 2 + r.uniform(-1.2, 1.2); sp = r.uniform(300, 800) * k
        px = x + math.cos(a) * sp * d; py = y + math.sin(a) * sp * d + 900 * k * d * d
        circ(cv, px, py, r.uniform(6, 18) * k * (1 - d / 1.2), '#e6f6ff', 1, 3)

def rock(cv, x, y, r, rot=0, col='#77706a'):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    poly(cv, [(r * math.cos(i * 0.9) * (1 + 0.15 * (i % 3 - 1)), r * math.sin(i * 0.9) * (1 - 0.1 * (i % 2))) for i in range(7)], col, 1, 6)
    line(cv, -r * 0.4, -r * 0.2, r * 0.1, r * 0.1, INK, 5, 0.6); line(cv, r * 0.1, r * 0.1, r * 0.3, r * 0.5, INK, 4, 0.5)
    cv.restore()

def cliff(cv, pts, col='#6d7390', cap='#eef3fb'):
    poly(cv, pts, col, 1, 7)
    for a, b in zip(pts, pts[1:]):
        if a[1] < 1700 and b[1] < 1700 and abs(b[0] - a[0]) > 60:
            line(cv, a[0], a[1] + 8, b[0], b[1] + 8, cap, 26)
            line(cv, a[0], a[1], b[0], b[1], INK, 5)

def fall_guy(cv, t, t0, x, y, vx, col=RED, s=1.2, seed=0):
    d = t - t0
    if d < 0: return
    px = x + vx * d; py = y - 300 * d + 800 * d * d
    f = Fig(px, py, s, 1 if vx > 0 else -1, uniform=col, helmet='hair', eyes='wide', mouth='open', pose=hands_up_pose(t * 3), hat_col='#c9a24a')
    f.rot = d * 2.4 * (1 if seed % 2 else -1); f.pivot = (px, py); f.draw(cv)

def mule(cv, x, y, s=1.0, rot=0.0, col='#8a6a4a'):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    for lx in (-60, -35, 35, 60): line(cv, lx, 20, lx + 4, 95, INK, 20); line(cv, lx, 20, lx + 4, 90, col, 11)
    oval(cv, -90, -45, 180, 90, col, 1, 6)
    poly(cv, [(60, -20), (105, -100), (135, -90), (100, 10)], col, 1, 6)
    oval(cv, 95, -125, 85, 48, col, 1, 6)
    poly(cv, [(108, -115), (100, -175), (126, -120)], col, 1, 5)
    circ(cv, 135, -108, 10, '#ffffff', 1, 3); circ(cv, 137, -108, 4, INK, 1, 0)
    rect(cv, -45, -85, 80, 48, '#c9a96a', 1, 5)
    cv.restore()

def eye(cv, x, y, r, look=0):
    circ(cv, x, y, r, '#ffffff', 1, 6); circ(cv, x + look, y, r * 0.45, INK, 1, 0)

def column(cv, t, pts, n=9, s=0.55, el=2, speed=0.05):
    """tiny marching column along a path"""
    for i in range(n):
        u = (i / n + t * speed) % 1.0
        _, (x, y), ang = poly_path(pts, u)
        if i % (n // max(1, el)) == 1:
            elephant(cv, x, y - 190 * s * 0.4, s * 0.4, 1 if math.cos(ang) >= 0 else -1, t)
        else:
            soldier(cv, x, y, s, 1 if math.cos(ang) >= 0 else -1, pose=walk_pose(t * 1.8 + i * 0.2, 0.8))

# ---------------------------------------------------------------- scenes
def s01(cv, t):
    cam(cv, t, 1.25, 1.02, 540, 800, 7, 1.0)
    alps(cv, t, 1350, True, True, False)
    cliff(cv, [(-200, 2000), (-200, 1170), (620, 1120), (760, 1180), (700, 2000)])
    cv.save(); cv.translate(560, 950); cv.rotate(7 * math.sin(t * 7)); elephant(cv, -80, 0, 1.05, 1, t, 1.0); cv.restore()
    hann(cv, 400, 765, 0.95, 1, eyes='wide', mouth='grit', pose=hands_up_pose(t * 3))
    for i in range(4): rock(cv, 760 + i * 60, 1050 + ((t * 500 + i * 140) % 700), 24, t * 200)
    pop(cv, t, 0.1, 'ELEPHANTS...', 540, 250, 120, '#ffd84a')
    pop(cv, t, wt('over') - 0.15, 'ON A MOUNTAIN?!', 540, 400, 112)

def s02(cv, t):
    cam(cv, t, 1.0, 1.25, 540, 750)
    alps(cv, t, 1200)
    path = [(-80, 1180), (300, 1100), (520, 900), (700, 960), (880, 720), (1100, 640)]
    cv.drawPath(poly_path(path)[0], paint('#7a6a5a', stroke=26))
    column(cv, t, path, 10, 0.5, 3)
    pop(cv, t, wt('biggest'), 'THE BIGGEST', 540, 260, 130)
    pop(cv, t, wt('mountains'), 'IN EUROPE', 540, 410, 130, '#ffd84a')

def s03(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 850, 6, 1.1)
    alps(cv, t, 1500, True, True, False)
    elephant(cv, 0, 940, 2.1, 1, t, 0.0)
    hann(cv, 880, 1240, 2.7, -1, eyes='wide', mouth='frown', brow=0.6)
    for i in range(3): oval(cv, 960 + 20 * i, 640 + (t * 200 + i * 90) % 260, 20, 30, '#9fd4ff', 1, 4)
    pop(cv, t, wt('gets') - 0.1, 'IT GETS WORSE', 540, 320, 130, '#ff5a4a')

def s04(cv, t):
    cam(cv, t, 1.15, 1.0, 540, 800)
    plain(cv, t, 1150, 2)
    army_sil(cv, 1140, 14, 3, t, '#5a2a1a', 0.7)
    for i, x in enumerate((150, 400, 660, 920)):
        soldier(cv, x, 1200 + 30 * (i % 2), 1.4, -1 if i > 1 else 1, pose=walk_pose(t * 1.5 + i * 0.3, 0.6))
    stamp(cv, '218 BC', t, wt('218') - 0.1, 450, 230, '#ffd84a')

def s05(cv, t):
    cam(cv, t, 1.0, 1.14, 540, 750)
    plain(cv, t, 1250, 5, '#7a2a3a', '#f09a5a', '#6a3a2a', '#8a5a3a')
    for i in range(3):
        tent(cv, 130 + i * 70 + (i == 2) * 660, 1240, 200)
    fire(cv, t, 190, 1280, 0.8, 3)
    hann(cv, 560, 1500, 3.4, 1, mouth='smile', look=0.6, brow=-0.8)
    pop(cv, t, wt('Hannibal'), 'HANNIBAL', 540, 300, 170, '#ffd84a')
    bubble(cv, t, wt('wants'), 'I HATE ROME', 790, 520, 70, -1)

def mapbase(cv, t):
    sky(cv, [(0, '#2a6d9a', 1), (1, '#1d4f78', 1)]); water_lines(cv, t, 200, 1800, '#8fc3e0')
    poly(cv, [(-60, 560), (180, 520), (330, 620), (520, 560), (620, 470), (760, 440), (1140, 380), (1140, 200), (-60, 200)], '#c9b47a')
    poly(cv, [(-60, 560), (180, 520), (330, 620), (300, 900), (60, 1000), (-60, 950)], '#c9b47a')
    poly(cv, [(540, 560), (800, 560), (870, 760), (1000, 960), (960, 1060), (860, 900), (720, 800), (640, 650)], '#c9b47a')
    poly(cv, [(-60, 1180), (300, 1130), (700, 1210), (1140, 1150), (1140, 2000), (-60, 2000)], '#b89a62')
    for i in range(7):
        x = 420 + i * 58; y = 540 - 8 * (i % 3) - i * 10
        poly(cv, [(x, y), (x + 38, y - 72), (x + 76, y)], '#8d93a8', 1, 4)
        poly(cv, [(x + 22, y - 44), (x + 38, y - 72), (x + 54, y - 44)], '#ffffff', 1, 0)
    r = random.Random(3)
    for i in range(26):
        x = r.uniform(20, 1050); y = r.uniform(220, 420); circ(cv, x, y, 7, '#8a8a4a', 0.8, 0)
    txt(cv, 'SPAIN', 170, 800, 70); txt(cv, 'ITALY', 640, 920, 70); txt(cv, 'AFRICA', 500, 1180, 60)
    circ(cv, 830, 780, 22 + 5 * math.sin(t * 8), '#ff4a3a'); txt(cv, 'ROME', 960, 790, 60, '#ffd84a')

def s06(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 750)
    mapbase(cv, t)
    arrow(cv, catmull([(170, 720), (300, 560), (480, 470), (640, 450), (660, 600), (790, 750)]), seg(t, _t0, _t0 + 1.6), '#d42f2f', 26, head=60)
    pop(cv, t, wt('one') - 0.1, 'THE BACK DOOR', 540, 260, 120, '#ffd84a')
    soldier(cv, 930, 690, 0.7, -1, ROMAN, spear=True, eyes='closed', pose=sit_pose(t))
    pop(cv, t, wt('nobody'), 'Zzz', 1000, 560, 60)

def s07(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900)
    plain(cv, t, 1150, 8)
    army_sil(cv, 1145, 24, 6, t, '#6a3420', 0.75)
    ex = -100 + 190 * (t - _t0)
    elephant(cv, ex, 1010, 0.85, 1, t * 1.3)
    for i in range(6):
        soldier(cv, (ex + 330 + i * 160) % 1250 - 80, 1215 + 25 * (i % 2), 1.25, 1, pose=walk_pose(t * 1.8 + i * 0.2, 0.9))
    pop(cv, t, wt('Spain') - 0.3, 'LEAVING SPAIN', 540, 300, 130)
    pop(cv, t, wt('huge'), 'HUGE ARMY', 540, 460, 120, '#ffd84a')

def s08(cv, t):
    cam(cv, t, 1.1, 1.0, 540, 800, 4)
    sky(cv, [(0, '#3a1a1a', 1), (1, '#b5582e', 1)])
    ridge(cv, 1180, 200, '#4a2418', 3, 150)
    rect(cv, -100, 1160, W + 200, 800, '#6a3a22', 1, 0); ground_detail(cv, 1160, 9, '#2a140a', 30, 0.5)
    u = seg(t, _t0, _t0 + 0.9); n = int(round(37 * u))
    for i in range(n):
        x = 115 + (i % 7) * 140; y = 540 + (i // 7) * 100
        elephant(cv, x, y, 0.2, 1, t + i * 0.3)
    txt(cv, str(n), 540, 380, 250, '#ffd84a', st=16)
    pop(cv, t, wt('war'), 'WAR ELEPHANTS', 540, 1185, 110)

def s09(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 900)
    river(cv, t, 1000)
    rect(cv, -200, 1180, W + 400, 800, '#9a7a4a', 1, 0); line(cv, -200, 1180, W + 200, 1180, INK, 7); ground_detail(cv, 1180, 6, '#4a321a', 30, 0.4)
    elephant(cv, 330, 990, 0.95, 1, t * 0.4)
    hann(cv, 800, 1210, 1.6, -1, mouth='frown', pose=standing())
    soldier(cv, 960, 1230, 1.3, -1, eyes='wide')
    bubble(cv, t, wt('wide') - 0.1, 'NOPE.', 500, 620, 90, 1)
    pop(cv, t, wt('river') - 0.1, 'A HUGE RIVER', 540, 300, 130)

def raft(cv, x, y, w, t, dirt=0.0):
    for i in range(int(w // 62)):
        oval(cv, x + i * 62, y + 4 * math.sin(t * 3 + i), 66, 70, '#8a5a32', 1, 5)
        circ(cv, x + i * 62 + 33, y + 35 + 4 * math.sin(t * 3 + i), 14, '#d9a96a', 1, 4)
    line(cv, x, y + 22, x + w, y + 22, '#d9c9a3', 8)
    if dirt > 0:
        rect(cv, x - 6, y - 40 * dirt, w + 12, 40 * dirt + 8, '#7a5a30', 1, 5)
        r = random.Random(7)
        for i in range(int(60 * dirt)):
            xx = x + r.uniform(10, w - 10); yy = y - r.uniform(2, 34) * dirt
            if i % 3 == 0: line(cv, xx, y - 40 * dirt, xx + 6, y - 40 * dirt - 20, '#5a8a3a', 6)
            else: circ(cv, xx, yy, 4, '#4a3418', 1, 0)

def s10(cv, t):
    cam(cv, t, 1.15, 1.0, 540, 950, 3)
    river(cv, t, 900)
    rect(cv, -200, 1130, W + 400, 800, '#9a7a4a', 1, 0); line(cv, -200, 1130, W + 200, 1130, INK, 7); ground_detail(cv, 1130, 2, '#4a321a', 30, 0.4)
    raft(cv, 200, 1090, 680, t)
    for i, (x, f) in enumerate(((170, 1), (480, 1), (880, -1))):
        a = 2.2 + 0.9 * math.sin(t * 11 + i * 2)
        p = standing(); p['arm_f'] = (a, 0.5); p['lean'] = 0.25
        g = man(cv, x, 1190, 1.5, f, '#8a6a3a', 'hair', p, mouth='grit')
        hx, hy = g.arm_points(*g.joints(), 'f')[1]
        line(cv, hx, hy, hx + f * 60, hy - 30, '#8a5a32', 14); rect(cv, hx + f * 60 - 30, hy - 62, 60, 40, '#8a909b', 1, 5)
    pop(cv, t, wt('build'), 'BUILD RAFTS', 540, 320, 130, '#ffd84a')

def s11(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900)
    river(cv, t, 950)
    raft(cv, 130, 1130, 820, t, seg(t, _t0, _t0 + 0.8))
    for i in range(26):
        ph = (t * 1.8 + i / 26) % 1
        circ(cv, 900 - 420 * ph, 800 - 260 * math.sin(ph * math.pi) + 320 * ph, 13, '#6a4a22', 1, 3)
    soldier(cv, 940, 1100, 1.2, -1, pose=walk_pose(t * 3), spear=False, mouth='smile')
    cv.save(); elephant(cv, 300, 870, 0.9, 1, t * 0.3); cv.restore()
    bubble(cv, t, wt('think') - 0.1, 'LAND?', 640, 480, 100, -1)
    pop(cv, t, wt('dirt') - 0.1, 'FAKE ISLAND', 540, 280, 130, '#ffd84a')

def s12(cv, t):
    cam(cv, t, 1.0, 1.08, 540, 900, 16 * math.exp(-max(0, t - _t0) * 2))
    river(cv, t, 950)
    d = t - _t0
    raft(cv, 40, 1120, 500, t, 1.0)
    cv.save(); cv.translate(650 + 90 * d, 800 - 260 * d + 340 * d * d); cv.rotate(30 * seg(d, 0, 1.4)); elephant(cv, 0, 0, 0.9, 1, t * 3, 1.0); cv.restore()
    fall_guy(cv, t, _t0, 650, 650, 190, RED, 1.2, 1)
    fall_guy(cv, t, _t0 + 0.2, 520, 700, -240, '#8a6a3a', 1.2, 0)
    splash(cv, t, _t0 + 0.75, 760, 1150, 1.2)
    water_lines(cv, t, 1180, 1400)
    pop(cv, t, wt('panic') - 0.05, 'PANIC!', 330, 330, 180, '#ff5a4a')

def s13(cv, t):
    cam(cv, t, 1.2, 1.0, 540, 900)
    river(cv, t, 760)
    elephant(cv, 800, 650, 0.45, 1, t)
    f = Fig(540, 1130 + 25 * math.sin(t * 9), 2.6, 1, uniform=RED, helmet=None, eyes='wide', mouth='open', brow=0.8, pose=hands_up_pose(t * 4, 1.0)); f.draw(cv)
    rect(cv, -200, 1130, W + 400, 800, '#2f6a9c', 0.92, 0); line(cv, -200, 1130, W + 200, 1130, '#bfe2f5', 10); water_lines(cv, t, 1160, 1850)
    splash(cv, t, _t0, 380, 1130, 0.9, 5); splash(cv, t, _t0 + 0.5, 700, 1130, 0.9, 8)
    for i in range(10):
        circ(cv, 620 + 40 * math.sin(i * 2 + t * 3), 1700 - (t * 300 + i * 70) % 560, 10 + i % 3 * 5, '#cfeeff', 0.8, 3)
    pop(cv, t, wt('drown') - 0.15, 'BLUB BLUB', 540, 330, 150)

def s14(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 900)
    sky(cv, [(0, '#8fc3e8', 1), (1, '#e3f3fa', 1)]); clouds(cv, t, 260, 0.8); ridge(cv, 700, 220, '#8aa3b8', 12, 170, True); forest(cv, 705, 30, 8, 0.5, '#2f5a3a')
    elephant(cv, 180 + 40 * (t - _t0), 850, 0.8, 1, t)
    elephant(cv, 660 + 40 * (t - _t0), 900, 0.8, 1, t + 1)
    rect(cv, -200, 730, W + 400, 1400, '#2a6a9a', 0.68, 0); line(cv, -200, 730, W + 200, 730, '#e6f6ff', 9); water_lines(cv, t, 770, 1800)
    for k, x0 in enumerate((180, 660)):
        x = x0 + 40 * (t - _t0) + 250
        line(cv, x, 850 + k * 50, x + 30, 640, INK, 52); line(cv, x, 850 + k * 50, x + 30, 640, GREY, 40)
        for i in range(3): circ(cv, x + 40 + 8 * i, 610 - (t * 150 + i * 40) % 110, 9, '#ffffff', 0.8, 3)
    for i in range(6):
        fx = (i * 210 - t * 110) % 1200 - 60; fy = 1500 + 60 * (i % 3)
        oval(cv, fx, fy, 80, 36, '#f09a3a', 1, 4); poly(cv, [(fx + 75, fy + 18), (fx + 112, fy - 4), (fx + 112, fy + 40)], '#f09a3a', 1, 4)
    pop(cv, t, wt('snorkels') - 0.25, 'FREE SNORKEL', 540, 420, 130, '#ffd84a')

def s15(cv, t):
    cam(cv, t, 1.35, 1.0, 540, 900)
    alps(cv, t, 1220)
    ridge(cv, 1190, 260, '#46597e', 31, 260, True)
    column(cv, t, [(-60, 1230), (400, 1180), (700, 1210), (1140, 1150)], 9, 0.6, 3)
    stamp(cv, 'THE ALPS', t, wt('Alps') - 0.15, 330, 210, '#ffffff')

def s16(cv, t):
    cam(cv, t, 1.0, 1.15, 540, 700)
    alps(cv, t, 1500, True)
    cliff(cv, [(-200, 2000), (-200, 820), (380, 790), (900, 860), (980, 2000)])
    for i, x in enumerate((180, 420, 660)):
        man(cv, x, 815 + i * 14 + 6 * math.sin(t * 6 + i), 1.6, 1, TRIBE, 'ushanka', huddle_pose(t, i) if i != 1 else hands_up_pose(t * 2), None, mouth='smile', brow=-0.9)
    rock(cv, 830, 780, 100, 10 * math.sin(t * 8))
    column(cv, t, [(-60, 1500), (400, 1480), (1140, 1520)], 7, 0.6, 2)
    pop(cv, t, wt('tribes') - 0.1, 'SURPRISE', 540, 260, 160, '#ff5a4a')
    bubble(cv, t, wt('waiting'), 'hehe', 250, 460, 80, -1)

def slope_bg(cv, t):
    alps(cv, t, 1500, False, True, False)
    cliff(cv, [(-200, 2000), (-200, 420), (260, 640), (620, 900), (1300, 1250), (1300, 2000)])

def s17(cv, t):
    cam(cv, t, 1.0, 1.08, 540, 900, 12)
    slope_bg(cv, t)
    for i, x in enumerate((640, 790, 930)):
        yg = 900 + (x - 620) * 0.51
        soldier(cv, x, yg, 1.0, -1, eyes='wide', mouth='open', pose=hands_up_pose(t * 4 + i) if i else run_pose(t * 3), spear=False)
    for i in range(4):
        d = t - _t0 - i * 0.28
        if d < 0: continue
        x = -80 + 560 * d + 160 * d * d; y = 480 + (x) * 0.55 - abs(math.sin(d * 7)) * 90
        rock(cv, x, y, 95 - i * 10, d * 500)
        for k in range(4): circ(cv, x - 90 - k * 45, y + 40, 28 - k * 5, '#ffffff', 0.6, 0)
    pop(cv, t, wt('rocks') - 0.1, 'ROCKS!', 700, 330, 200, '#ffd84a', 8)

def s18(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900, 10)
    alps(cv, t, 1700, True, True, False)
    cliff(cv, [(-200, 2000), (-200, 760), (440, 780), (380, 1000), (300, 2000)])
    soldier(cv, 140, 775, 1.2, 1, eyes='wide', mouth='open')
    rock(cv, 430 + 120 * (t - _t0), 690 + 500 * (t - _t0) ** 2, 100, t * 300)
    fall_guy(cv, t, wt('men') - 0.2, 480, 760, 180, RED, 1.3, 1)
    d = t - wt('horses') + 0.2
    if d > 0: mule(cv, 520 + 200 * d, 700 - 200 * d + 450 * d * d, 1.2, 80 * d, '#5a3a28')
    d = t - wt('mules') + 0.15
    if d > 0: mule(cv, 500 + 80 * d, 700 - 350 * d + 600 * d * d, 1.0, -120 * d)
    pop(cv, t, wt('flying') - 0.1, 'AAAAAH', 600, 320, 170, '#ff5a4a')

def s19(cv, t):
    cam(cv, t, 1.0, 1.18, 540, 850, 14)
    alps(cv, t, 1500, True)
    hann(cv, 540, 1620, 3.3, 1, eyes='wide', mouth='grit', brow=0.7)
    rock(cv, 820, 250 + 560 * seg(t, _t0, _t0 + 1.3) ** 2, 130, t * 260)
    mule(cv, 80 + 180 * (t - _t0), 780, 0.8, t * 200)
    pop(cv, t, _t0 + 0.1, 'OVER THE EDGE', 540, 380, 130)

def s20(cv, t):
    cam(cv, t, 1.0, 1.08, 540, 900)
    alps(cv, t, 1500, False, True, False)
    path = [(-100, 1500), (260, 1300), (480, 1200), (640, 1000), (1000, 760)]
    cliff(cv, [(-200, 2000)] + [(x, y + 20) for x, y in path] + [(1300, 700), (1300, 2000)])
    column(cv, t, path, 9, 0.8, 3, 0.09)
    d = 1 + int(8 * seg(t, _t0, wt('top') - 0.3))
    rect(cv, 330, 260, 420, 330, '#f4efe2', 1, 8); rect(cv, 330, 260, 420, 90, '#d42f2f', 1, 8)
    txt(cv, 'DAY', 540, 335, 80); txt(cv, str(d), 540, 560, 210, INK, st=0)

def s21(cv, t):
    cam(cv, t, 1.0, 1.15, 540, 900, 5)
    alps(cv, t, 1150, True)
    elephant(cv, 300, 940, 1.0, 1, 0.3 * math.sin(t * 20), 0.0)
    rect(cv, 160, 760, 320, 26, '#ffffff', 1, 4)
    for i, x in enumerate((660, 830, 990)):
        man(cv, x + 4 * math.sin(t * 40 + i), 1210, 1.6, -1, RED, 'hair', huddle_pose(t * 3, i), eyes='closed' if i == 1 else 'tired', mouth='grit')
    snow(cv, t, 200, 11, 700, 260, 1.4)
    pop(cv, t, wt('freezing') - 0.15, 'FREEZING', 540, 310, 180, '#bfe6ff')
    bubble(cv, t, wt('snow') - 0.2, 'BRRRR', 760, 640, 80, 1)

def italy_below(cv, t):
    sky(cv, [(0, '#f5a85a', 1), (1, '#fff0c0', 1)]); sun(cv, t, 760, 380, 100); clouds(cv, t, 250, 0.5)
    ridge(cv, 900, 140, '#8aa86a', 4, 200)
    for i, (y, c) in enumerate(((900, '#7fae55'), (1000, '#96bd5a'), (1120, '#b5c862'))):
        rect(cv, -100, y, W + 200, 900, c, 1, 0); line(cv, -100, y, W + 100, y, INK, 3, 0.4)
    line(cv, 500, 900, 800, 1300, '#5aa6d8', 26)
    for x, y in ((180, 940), (320, 1040), (850, 960), (960, 1080), (690, 920)):
        rect(cv, x, y, 60, 44, '#f4e3c0', 1, 4); poly(cv, [(x - 8, y), (x + 30, y - 36), (x + 68, y)], '#c9502e', 1, 4)
    forest(cv, 1150, 16, 5, 0.35, '#3a6a3a')

def s22(cv, t):
    cam(cv, t, 1.2, 1.0, 540, 800)
    italy_below(cv, t)
    cliff(cv, [(-200, 2000), (-200, 1150), (430, 1170), (620, 2000)])
    p = standing(); p['arm_f'] = (1.75, 0.05)
    hann(cv, 230, 1165, 2.0, 1, pose=p, mouth='smile')
    soldier(cv, 80, 1165, 1.3, 1, mouth='open')
    arrow(cv, [(480, 800), (640, 900), (760, 990)], seg(t, wt('points'), wt('points') + 0.4), '#d42f2f', 26, head=60)
    pop(cv, t, wt('points') + 0.1, 'LOOK!', 300, 420, 160)

def s23(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 950)
    italy_below(cv, t)
    rect(cv, -100, 1220, W + 200, 800, '#e8eef8', 1, 0); line(cv, -100, 1220, W + 100, 1220, INK, 7)
    for i, x in enumerate((180, 390)):
        man(cv, x, 1240 - 60 * abs(math.sin(t * 9 + i)), 1.6, 1, RED, 'hair', hands_up_pose(0, 0), '#c9a24a', mouth='smile')
    g = man(cv, 800, 1240, 1.8, -1, '#8a6a3a', 'hair', None, eyes='tired', mouth='flat', brow=0.3)
    line(cv, 700, 1100, 700, 830, '#8a5a32', 16); rect(cv, 560, 700, 300, 150, '#f4efe2', 1, 7); txt(cv, 'LIAR', 710, 815, 100, INK, st=0)
    stamp(cv, 'ITALY!', t, wt('Italy') - 0.1, 400, 220, '#ffffff', under='#3a8a4a')

def s24(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900, 4)
    alps(cv, t, 1600, True, True, False)
    cliff(cv, [(-200, 2000), (-200, 640), (1300, 1430), (1300, 2000)], '#9cc6e0', '#ffffff')
    for i, x in enumerate((230, 470, 720)):
        yg = 640 + (x + 200) * 0.527
        soldier(cv, x, yg, 1.2, 1, eyes='wide', mouth='grit', pose=walk_pose(t * 0.8 + i * 0.3, 0.5, 0.2 + 0.25 * math.sin(t * 7 + i)), spear=False)
    stamp(cv, 'GOING DOWN', t, _t0 + 0.05, 300, 150)
    pop(cv, t, wt('worse') - 0.2, 'IS WORSE', 540, 470, 150, '#ff5a4a')

def s25(cv, t):
    cam(cv, t, 1.0, 1.08, 540, 900)
    alps(cv, t, 1200, False, True, False)
    rect(cv, -100, 1000, W + 200, 900, '#4a4f6a', 1, 6)
    for i in range(14): rock(cv, 60 + i * 85, 1560 + 90 * (i % 3), 50, i * 30, '#5d6282')
    rect(cv, -100, 940, W + 200, 260, '#7ec4e8', 1, 8)
    for i in range(8): line(cv, 60 + i * 140, 980, 120 + i * 140, 1150, '#e6f8ff', 12, 0.8)
    rect(cv, -100, 840, W + 200, 110, '#ffffff', 1, 8)
    p = walk_pose(t * 1.0, 0.7)
    soldier(cv, 200 + 130 * (t - _t0), 842, 1.6, 1, pose=p, spear=False, mouth='smile')
    pop(cv, t, wt('snow') - 0.15, 'NEW SNOW', 780, 640, 90)
    pop(cv, t, wt('old') - 0.15, 'OLD ICE', 540, 1105, 130, '#14407a')
    pop(cv, t, _t0 + 0.05, 'THE TRAP', 540, 330, 160, '#ffd84a')

def s26(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900, 6)
    alps(cv, t, 1700, False, True, False)
    cliff(cv, [(-200, 2000), (-200, 600), (780, 1080), (800, 2000)], '#9cc6e0', '#ffffff')
    d = t - _t0
    u = 120 + 380 * d + 260 * d * d
    if u < 800:
        yg = 600 + (u + 200) * 0.49
        f = Fig(u, yg - 40, 1.6, 1, uniform=RED, helmet='hair', eyes='wide', mouth='open', pose=hands_up_pose(t * 4), hat_col='#c9a24a'); f.rot = -1.1; f.pivot = (u, yg - 40); f.draw(cv)
        for k in range(5): circ(cv, u - 60 - 40 * k, yg - 10 - 15 * k, 24 - k * 3, '#ffffff', 0.8, 0)
    else:
        fall_guy(cv, t, _t0 + 0.95, 800, 1040, 120, RED, 1.6, 1)
    soldier(cv, 130, 765, 1.3, 1, eyes='wide', mouth='open', spear=False, pose=hands_up_pose(t))
    pop(cv, t, wt('slide') - 0.2, 'WHEEEE', 620, 380, 180, '#ffd84a', 10)
    bubble(cv, t, wt('mountain') - 0.2, 'BYE', 330, 560, 90, -1)

def s27(cv, t):
    cam(cv, t, 1.0, 1.08, 540, 900, 26 * math.exp(-max(0, t - _t0) * 1.3))
    alps(cv, t, 1700, True, True, False)
    cliff(cv, [(-200, 2000), (-200, 1050), (400, 1060), (430, 2000)])
    cliff(cv, [(720, 2000), (690, 1070), (1300, 1050), (1300, 2000)])
    d = t - _t0
    for i in range(16):
        r = random.Random(i + 40)
        y = -200 - r.uniform(0, 700) + 1500 * d + 300 * d * d
        if y < 2100: rock(cv, 430 + r.uniform(-40, 320), y, r.uniform(40, 100), d * r.uniform(100, 400))
    billow(cv, 560, 1150, 420, 260 * seg(d, 0.3, 0.9) + 1, t, 3, '#ffffff', '#b8c4da', 18, 0.9 * seg(d, 0.3, 0.7))
    soldier(cv, 200, 1050, 1.4, 1, eyes='wide', mouth='open', spear=False)
    elephant(cv, 960, 870, 0.75, -1, t * 0.3, 1.0)
    pop(cv, t, wt('landslide') - 0.1, 'LANDSLIDE', 540, 300, 180, '#ff5a4a')
    pop(cv, t, wt('path') - 0.2, 'NO ROAD', 540, 480, 130)

def s28(cv, t):
    cam(cv, t, 1.1, 1.0, 540, 950)
    alps(cv, t, 1180)
    for i in range(9): rock(cv, 80 + i * 40, 1150 - 30 * (i % 3), 55, i * 40)
    elephant(cv, 750, 950, 0.95, -1, t * 0.2, 0.0)
    for k in range(4): line(cv, 690 + k * 35, 880, 700 + k * 35, 990, INK, 7, 0.7)
    for i, x in enumerate((330, 500)):
        p = standing(); p['lean'] = 0.5; p['arm_f'] = (1.3 + 0.8 * math.sin(t * 10 + i * 2), 0.4); p['arm_b'] = (1.0 + 0.8 * math.sin(t * 10 + i * 2), 0.5)
        f = man(cv, x, 1215 + 20 * i, 1.5, -1, RED, 'hair', p, eyes='tired', mouth='grit', hollow=1.0)
        hx, hy = f.arm_points(*f.joints(), 'f')[1]
        line(cv, hx + 30, hy - 40, hx - 60, hy + 60, '#8a5a32', 13); poly(cv, [(hx - 90, hy + 40), (hx - 30, hy + 60), (hx - 75, hy + 100)], '#8a909b', 1, 4)
    pop(cv, t, wt('build') - 0.1, 'BUILD A ROAD', 540, 290, 130, '#ffd84a')
    bubble(cv, t, wt('starving') - 0.2, 'GRRRR', 720, 640, 90, -1)

def s29(cv, t):
    cam(cv, t, 1.0, 1.14, 540, 900)
    sky(cv, [(0, '#2a1a14', 1), (1, '#5a3a28', 1)])
    for x in (60, 880):
        rect(cv, x, 200, 130, 1100, '#d9cdb8', 1, 6); rect(cv, x - 20, 180, 170, 50, '#d9cdb8', 1, 6)
        for k in range(3): line(cv, x + 30 + k * 35, 260, x + 30 + k * 35, 1270, '#a89a84', 8)
    rect(cv, 300, 330, 480, 300, '#1d2a52', 1, 12); circ(cv, 640, 420, 46, '#fff3c8', 1, 0)
    ridge(cv, 625, 120, '#0d1430', 8, 100, False, 1.0, 306, 774)
    rect(cv, -100, 1280, W + 200, 800, '#3a2418', 1, 0)
    for i in range(10): line(cv, i * 130, 1290, i * 160 - 200, 1900, '#1f130c', 6)
    man(cv, 420, 1280, 2.3, 1, '#e8e2d2', None, sit_pose(t), None, mouth='smile', look=0.5)
    rect(cv, 470, 1100, 420, 36, '#8a5a32', 1, 6); rect(cv, 520, 1136, 30, 150, '#8a5a32', 1, 5); rect(cv, 830, 1136, 30, 150, '#8a5a32', 1, 5)
    rect(cv, 560, 1050, 190, 50, '#f4e8c8', 1, 5)
    for k in range(5): line(cv, 580, 1060 + k * 8, 580 + 150 * seg(t, _t0 + k * 0.2, _t0 + k * 0.2 + 0.3) + 1, 1060 + k * 8, INK, 3)
    rect(cv, 800, 1020, 30, 80, '#f4efe2', 1, 4); fire(cv, t, 815, 1022, 0.3, 2)
    pop(cv, t, wt('Roman') - 0.1, 'ROMAN WRITER: LIVY', 540, 250, 90, '#ffd84a')

def bigrock(cv, crack=0.0, hot=0.0):
    pts = [(420, 1220), (400, 900), (520, 660), (760, 620), (930, 790), (960, 1220)]
    poly(cv, pts, mix('#77706a', '#e0602a', hot * 0.6), 1, 9)
    line(cv, 520, 660, 640, 860, INK, 5, 0.5); line(cv, 930, 790, 800, 900, INK, 5, 0.5)
    if crack > 0:
        for path in ([(720, 624), (660, 780), (740, 900), (650, 1060), (700, 1220)], [(740, 900), (850, 990), (830, 1100)], [(660, 780), (540, 880), (480, 1020)]):
            cv.drawPath(poly_path(path, crack)[0], paint(INK, stroke=16))

def cave_bg(cv, t):
    alps(cv, t, 1220, True)

def s30(cv, t):
    cam(cv, t, 1.0, 1.12, 540, 950, 3)
    cave_bg(cv, t)
    bigrock(cv, 0, seg(t, _t0, _t0 + 1.2))
    for i, x in enumerate((460, 580, 700, 830, 930)):
        line(cv, x - 40, 1225, x + 40, 1200, '#6a3a22', 26); fire(cv, t, x, 1225, 1.15, i * 7)
    embers(cv, t, 420, 960, 1150, 50, 3)
    p = standing(); p['arm_f'] = (1.6 + 0.3 * math.sin(t * 9), 0.3)
    man(cv, 180, 1230, 1.7, 1, RED, 'hair', p, mouth='smile')
    pop(cv, t, wt('fire') - 0.2, 'HEAT THE ROCK', 540, 320, 130, '#ffb15a')

def s31(cv, t):
    cam(cv, t, 1.0, 1.1, 700, 900, 18 * math.exp(-max(0, t - wt('crack')) * 3) if t > wt('crack') else 0)
    cave_bg(cv, t)
    c = seg(t, wt('crack') - 0.1, wt('crack') + 0.3)
    bigrock(cv, c, 0.8 - 0.6 * c)
    for i, x in enumerate((480, 900)): fire(cv, t, x, 1230, 0.7, i * 5)
    cliff(cv, [(-200, 2000), (-200, 800), (330, 810), (340, 2000)])
    p = standing(); p['arm_f'] = (2.0, 0.2); p['arm_b'] = (1.7, 0.4); p['lean'] = 0.2
    man(cv, 160, 815, 1.6, 1, RED, 'hair', p, mouth='grit')
    cv.save(); cv.translate(335, 600); cv.rotate(70)
    oval(cv, -55, -90, 110, 180, '#b5663a', 1, 6); rect(cv, -26, -125, 52, 45, '#b5663a', 1, 6); cv.restore()
    for i in range(34):
        ph = (t * 1.7 + i / 34) % 1
        circ(cv, 450 + 190 * ph, 570 + 30 * ph + 260 * ph * ph, 14, '#8a1f4a', 1, 0)
    if t > wt('them') - 0.5:
        for k in range(8):
            ph = (t * 1.3 + k / 8) % 1
            circ(cv, 460 + k * 60, 800 - 300 * ph, 30 + 60 * ph, '#ffffff', 0.7 * (1 - ph), 0)
    pop(cv, t, wt('poured') - 0.1, 'POUR WINE', 620, 300, 140, '#ff7aa8')
    pop(cv, t, wt('crack') - 0.05, 'CRACK!', 700, 480, 180, '#ffffff', 9)

def s32(cv, t):
    cam(cv, t, 1.15, 1.0, 540, 900)
    italy_below(cv, t)
    ridge(cv, 880, 420, '#7a8cb4', 5, 190, True)
    path = [(100, 870), (600, 1000), (300, 1100), (900, 1240), (1150, 1300)]
    cv.drawPath(poly_path(path)[0], paint('#8a6a4a', stroke=34))
    column(cv, t, path, 9, 0.75, 3, 0.06)
    stamp(cv, 'DAY 15', t, wt('fifteen') - 0.15, 340, 190, '#ffd84a')

def s33(cv, t):
    cam(cv, t, 1.0, 1.08, 540, 850, 5)
    plain(cv, t, 1180, 3, '#5a6c90', '#c8d4e8', '#5a7a4a', '#8a9a5a', False)
    u = e_out(seg(t, wt('only') - 0.1, wt('soldiers') - 0.1))
    n = int(round(lerp(46000, 26000, u) / 1000.0)) * 1000
    txt(cv, 'ARMY', 540, 270, 110)
    txt(cv, '{:,}'.format(n), 540, 500, 230, mix('#ffffff', '#ff5a4a', u), st=18)
    total = 46; alive = int(round(lerp(46, 26, u)))
    for i in range(total):
        x = 90 + (i % 10) * 100; y = 800 + (i // 10) * 100
        if i < alive: soldier(cv, x, y, 0.45, 1, spear=True, eyes='tired')
        else:
            line(cv, x - 25, y - 80, x + 25, y - 20, '#d42f2f', 10); line(cv, x + 25, y - 80, x - 25, y - 20, '#d42f2f', 10)
    pop(cv, t, wt('about') - 0.1, 'LEFT', 540, 630, 110, '#ffd84a')

def battlebg(cv, t, gy=1150):
    sky(cv, [(0, '#4a5670', 1), (1, '#b8c0d0', 1)]); clouds(cv, t, 280, 0.6, '#7a849a')
    ridge(cv, gy - 160, 280, '#6a7490', 15, 170, True); forest(cv, gy - 20, 28, 9, 0.5, '#2a3a40')
    army_sil(cv, gy, 18, 9, t, '#2a2a3a', 0.65)
    rect(cv, -200, gy, W + 400, H, '#d8deea', 1, 0); line(cv, -200, gy, W + 200, gy, INK, 6); ground_detail(cv, gy, 12, '#4a5470', 36, 0.4)
    snow(cv, t, 110, 13, 200, 220)

def s34(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 950, 14)
    battlebg(cv, t)
    d = t - _t0
    elephant(cv, 40 + 260 * d, 960, 1.05, 1, t * 3, 1.0)
    for i, x in enumerate((0, 170)):
        soldier(cv, x + 260 * d, 1260 + 30 * i, 1.3, 1, pose=run_pose(t * 2.6 + i * 0.4), mouth='open')
    for i, x in enumerate((760, 900, 1020)):
        hit = d > 0.75 + 0.1 * i
        if not hit: soldier(cv, x, 1215 + 25 * (i % 2), 1.3, -1, ROMAN, eyes='wide', mouth='open', helm='#8a1f1f')
        else: fall_guy(cv, t, _t0 + 0.75 + 0.1 * i, x, 1100, 250 + 60 * i, ROMAN, 1.3, i)
    if d > 0.75:
        star(cv, 730, 1000, 160 * e_back(seg(d, 0.75, 0.95)) * (1 - seg(d, 1.1, 1.3)), '#ffd84a')
    pop(cv, t, wt('somehow') - 0.1, 'CHARGE!', 540, 320, 200, '#ffd84a')

def s35(cv, t):
    cam(cv, t, 1.1, 1.0, 540, 900, 6)
    battlebg(cv, t, 1050)
    rect(cv, -200, 1120, W + 400, 800, '#4a7aa0', 1, 0); line(cv, -200, 1120, W + 200, 1120, INK, 7); water_lines(cv, t, 1150, 1850)
    d = t - _t0
    for i, x in enumerate((420, 620, 800)):
        soldier(cv, x + 190 * d, 1115 + 14 * (i % 2), 1.3, 1, ROMAN, pose=run_pose(t * 3 + i * 0.3), eyes='wide', mouth='open', spear=False, helm='#8a1f1f')
    soldier(cv, 120 + 120 * d, 1110, 1.4, 1, pose=run_pose(t * 2.4), mouth='smile')
    splash(cv, t, _t0 + 0.6, 960, 1130, 0.8)
    stamp(cv, 'ROME LOSES', t, _t0 + 0.1, 320, 170)
    pop(cv, t, wt('winter') - 0.25, 'SAME WINTER', 540, 480, 110, '#ffd84a')

def s36(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900, 4)
    alps(cv, t, 1180, True, False)
    for i, (x, y) in enumerate(((150, 1040), (520, 1010), (900, 1060))):
        u = seg(t, _t0 + 0.2 + 0.25 * i, _t0 + 0.8 + 0.25 * i)
        cv.save(); cv.translate(x, y + 90 * u); cv.scale(1, 1 - 0.45 * u); elephant(cv, 0, 0, 0.55, 1, 0.0 if u > 0.5 else t); cv.restore()
        if u > 0.9:
            billow(cv, x, y + 40, 260, 90, t, i + 5, '#ffffff', '#cfd8ea', 14, 0.95); txt(cv, 'brr', x + 20 * math.sin(t * 3 + i), y - 90, 70, '#bfe6ff')
    n = int(round(lerp(37, 1, e_out(seg(t, _t0 + 0.3, wt('one') + 0.1)))))
    txt(cv, 'ELEPHANTS', 540, 300, 110); txt(cv, str(n), 540, 560, 260, '#ff5a4a', st=18)
    snow(cv, t, 260, 17, 500, 300, 1.4)

def swamp(cv, t):
    sky(cv, [(0, '#3a4a3a', 1), (1, '#9aaa7a', 1)]); circ(cv, 850, 320, 70, '#e8e8b0', 0.9, 0)
    ridge(cv, 850, 180, '#54654a', 22, 160); forest(cv, 900, 30, 4, 0.55, '#2a3f2a')
    rect(cv, -200, 890, W + 400, 1100, '#5a6a3a', 1, 0); line(cv, -200, 890, W + 200, 890, INK, 6)
    water_lines(cv, t, 920, 1850, '#aabf7a')

def reeds(cv, t):
    r = random.Random(6)
    for i in range(34):
        x = r.uniform(0, W); y = r.uniform(1150, 1800) if i % 3 else r.uniform(940, 1050); h = r.uniform(70, 160)
        sw = 10 * math.sin(t * 2 + i)
        line(cv, x, y, x + sw, y - h, '#2f4a22', 8); oval(cv, x + sw - 9, y - h - 40, 18, 46, '#6a4a28', 1, 4)

def s37(cv, t):
    cam(cv, t, 1.0, 1.14, 560, 750)
    swamp(cv, t)
    bob = 12 * math.sin(t * 4)
    elephant(cv, 500, 990 + bob, 1.1, 1, t * 0.8)
    patch = t > wt('eye') - 0.15
    hann(cv, 450, 735 + bob, 1.15, 1, patch=patch, pose=sit_pose(t), mouth='frown')
    rect(cv, -200, 1100, W + 400, 900, '#4a5a2a', 0.8, 0); line(cv, -200, 1100, W + 200, 1100, '#aabf7a', 8)
    reeds(cv, t)
    for i in range(8):
        circ(cv, 200 + 100 * i + 30 * math.sin(t * 5 + i), 620 + 90 * math.sin(t * 7 + i * 2), 6, INK, 1, 0)
    pop(cv, t, wt('swamp') - 0.1, 'SWAMP', 540, 300, 180, '#c8e06a')

def s38(cv, t):
    cam(cv, t, 1.3, 1.0, 540, 800, 12 * math.exp(-max(0, t - _t0) * 3))
    swamp(cv, t); reeds(cv, t)
    hann(cv, 540, 1640, 3.6, 1, patch=True, mouth='frown' if t < wt('eye') + 0.2 else 'grit')
    pop(cv, t, _t0 + 0.1, 'ONE EYE', 540, 280, 190, '#ff5a4a')

def s39(cv, t):
    cam(cv, t, 1.0, 1.16, 540, 800)
    plain(cv, t, 1220, 6, '#8a1f2a', '#f09a4a', '#7a3a22', '#9a6a3a', False)
    army_sil(cv, 1210, 24, 2, t, '#3a140a', 0.8)
    for i in range(4): soldier(cv, 100 + i * 100 + (i > 1) * 580, 1250, 1.2, 1 if i < 2 else -1, pose=standing())
    hann(cv, 540, 1270, 2.8, 1, patch=True, mouth='smile', brow=-0.9)
    stamp(cv, '2 YEARS LATER', t, _t0 + 0.05, 340, 150, '#ffd84a')

def s40(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 800, 8)
    sky(cv, [(0, '#d9c08a', 1), (1, '#b9995a', 1)])
    r = random.Random(30)
    for i in range(90):
        x, y = r.uniform(0, W), r.uniform(180, 1800); line(cv, x, y, x + 14, y - 18, '#7a6a32', 5)
    line(cv, -50, 1190, 1130, 1120, '#5aa6d8', 34)
    u = e_io(seg(t, _t0, _t0 + 2.0))
    for i in range(48):
        x = 390 + (i % 8) * 43; y = 620 + (i // 8) * 58
        dead = ((i * 37) % 48) / 48 < u * 0.9
        if dead: line(cv, x - 13, y - 13, x + 13, y + 13, INK, 8); line(cv, x + 13, y - 13, x - 13, y + 13, INK, 8)
        else: rect(cv, x - 15, y - 15, 30, 30, ROMAN, 1, 4)
    for side in (-1, 1):
        arrow(cv, catmull([(540 + side * 150, 1060), (540 + side * 400, 900), (540 + side * 380, 600), (540 + side * 90, 490)]), seg(t, _t0, _t0 + 1.2), '#7a1f8a', 34, head=70)
    arrow(cv, [(540, 420), (540, 500)], seg(t, _t0 + 0.8, _t0 + 1.2), '#7a1f8a', 40, head=60)
    n = int(round(50000 * u / 500.0)) * 500
    txt(cv, '{:,}'.format(n), 540, 300, 210, '#ff5a4a', st=18)
    pop(cv, t, wt('single') - 0.1, 'IN ONE DAY', 540, 1140, 120, '#ffd84a')

def cEnd(cv, t):
    cam(cv, t, 1.0, 1.1, 540, 900, 0, 2.0)
    alps(cv, t, 1250, True)
    elephant(cv, 500, 1030, 1.15, 1, t)
    hann(cv, 450, 780, 1.2, 1, patch=True, mouth='smile', pose=sit_pose(t))
    stamp(cv, 'HANNIBAL', t, TEND + 0.05, 320, 230, '#ffd84a')
    pop(cv, t, TEND + 0.35, '218 BC', 540, 480, 130)

_S = [(0.0, s01), (wt('biggest'), s02), (wt('and') - 0.02, s03), (ls(1), s04), (wt('Hannibal'), s05), (wt('Rome'), s06),
      (ls(2), s07), (wt('37') - 0.05, s08), (ls(3), s09), (wt('his'), s10), (wt('cover'), s11),
      (ls(4), s12), (wt('their'), s13), (wt('elephants', 3) - 0.1, s14), (ls(5), s15), (wt('where'), s16),
      (ls(6), s17), (wt('and', 6) - 0.02, s18), (wt('go') - 0.02, s19), (ls(7), s20), (wt('top') - 0.1, s21),
      (ls(8), s22), (wt('that\'s'), s23), (ls(9), s24), (wt('because'), s25), (wt('people') - 0.05, s26),
      (ls(10), s27), (wt('so', 4) - 0.02, s28), (ls(11), s29), (wt('heated') - 0.1, s30), (wt('poured') - 0.15, s31),
      (ls(12), s32), (wt('reaches'), s33), (ls(13), s34), (wt('Romans') - 0.1, s35),
      (ls(14), s36), (wt('rides') - 0.1, s37), (wt('swamp') + 0.15, s38), (ls(15), s39), (wt('wipes', 1) - 0.05, s40), (TEND, cEnd)]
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
