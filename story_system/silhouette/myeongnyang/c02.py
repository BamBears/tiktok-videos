"""c02: Yi Sun-sin at Myeongnyang, 1597. Black-silhouette heroic look."""
import json, math, os, random, sys
sys.path.insert(0, '/home/claude/ep')
import skia
from stick import *
from helpers import BLK, GOLD, RED, BAND, push, gsky, sun, hills, cliff, band, torch_glow, typed, stars

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
AUD = TM['duration']
TEND = AUD + 0.02
DUR = AUD + 1.8
BLUE = '#2f6fd0'
STEEL = '#3d3d46'
BLADE = '#e8e4d8'


def wt(word, n=0):
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.?!,').lower() == word.lower():
                if k == n:
                    return w['s']
                k += 1
    raise KeyError(word)


def poly(cv, pts, col, a=1.0, stroke=None):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close(); cv.drawPath(p, paint(col, a, stroke=stroke))


def rect(cv, x, y, w, h, col, a=1.0):
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(col, a))


def line(cv, x0, y0, x1, y1, col, w, a=1.0):
    cv.drawLine(x0, y0, x1, y1, paint(col, a, stroke=w))


# skies (bright)
CORAL = [(0, '#4a2350'), (0.4, '#d8504a'), (0.72, '#ff9d45'), (1, '#ffdc96')]
GOLDM = [(0, '#3b4a8c'), (0.4, '#c86a78'), (0.72, '#ffb457'), (1, '#ffeab0')]
DAY = [(0, '#1f5fb8'), (0.45, '#4f9fe0'), (0.75, '#a8dcf0'), (1, '#fff0c8')]
TEAL = [(0, '#0f4a68'), (0.45, '#23909a'), (0.75, '#8fd6b8'), (1, '#f8e6a8')]
FIRE = [(0, '#3a0e1c'), (0.4, '#b02a22'), (0.72, '#ff7a26'), (1, '#ffc062')]
MOON = [(0, '#0d1b48'), (0.45, '#23468c'), (0.75, '#4f82bc'), (1, '#9cc4e0')]


def moon(cv, x, y, r=80):
    cv.drawCircle(x, y, r * 3, paint(shader=radial(x, y, r * 3, [(0, '#dce8ff', 0.45), (1, '#dce8ff', 0)])))
    cv.drawCircle(x, y, r, paint('#f6f9ff'))


def clouds(cv, t, y, col='#ffffff', a=0.22, seed=3, n=6):
    r = random.Random(seed)
    for i in range(n):
        x = (r.random() * (W + 500) + t * (10 + 10 * r.random())) % (W + 500) - 250
        yy = y + r.random() * 240
        w = 160 + 200 * r.random()
        for dx, dy, k in ((0, 0, 1.0), (-0.3, 0.1, 0.7), (0.32, 0.12, 0.6)):
            cv.drawOval(skia.Rect.MakeXYWH(x + dx * w - w * k / 2, yy + dy * 60 - 24 * k, w * k, 50 * k), paint(col, a))


def pine(cv, x, y, s=1.0, col=BLK, lean=1):
    p = skia.Path(); p.moveTo(x, y); p.quadTo(x + 46 * s * lean, y - 90 * s, x + 6 * s * lean, y - 170 * s); p.quadTo(x - 18 * s * lean, y - 220 * s, x + 30 * s * lean, y - 270 * s)
    cv.drawPath(p, paint(col, stroke=20 * s))
    for dx, dy, w in ((20, -275, 190), (-60, -215, 150), (80, -160, 140), (30, -310, 120)):
        cx, cy = x + dx * s * lean, y + dy * s
        q = skia.Path(); q.moveTo(cx - w * s / 2, cy + 12 * s); q.quadTo(cx - w * s / 4, cy - 34 * s, cx, cy - 26 * s)
        q.quadTo(cx + w * s / 4, cy - 40 * s, cx + w * s / 2, cy + 12 * s); q.quadTo(cx, cy + 2 * s, cx - w * s / 2, cy + 12 * s); q.close()
        cv.drawPath(q, paint(col))


def sea(cv, t, y0, top, bot, flow=1.0, glint='#ffe2a8'):
    cv.drawRect(skia.Rect.MakeXYWH(-80, y0, W + 160, H - y0), paint(shader=linear(0, y0, 0, BAND + 60, [(0, top, 1), (1, bot, 1)])))
    for i in range(22):
        yy = y0 + 14 + i * ((BAND - y0 + 20) / 22)
        for k in range(4):
            xx = (k * 320 + i * 97 + flow * t * (60 + i * 6)) % (W + 280) - 140
            line(cv, xx, yy + 3 * math.sin(t * 3 + i + k), xx + 40 + i * 5, yy, glint, 3 + i * 0.12, 0.34)


def water_front(cv, t, y, col, amp=14, flow=1.0):
    p = skia.Path(); p.moveTo(-80, H); p.lineTo(-80, y)
    for i in range(0, 15):
        x = -80 + i * 90
        p.quadTo(x + 45, y + amp * math.sin(t * 2.4 * flow + i * 1.7), x + 90, y)
    p.lineTo(W + 190, H); p.close()
    cv.drawPath(p, paint(col))


def smoke(cv, t, x, y, k=1.0, seed=1, col='#1c1418'):
    r = random.Random(seed)
    for i in range(10):
        ph = (t * 0.22 + i / 10 + r.random() * 0.1) % 1
        px = x + 70 * ph * k + 30 * math.sin(t + i); py = y - ph * 420 * k
        cv.drawCircle(px, py, (22 + 70 * ph) * k, paint(col, 0.5 * (1 - ph)))


def flash(cv, t, x, y, period=0.9, ph=0.0, k=1.0):
    u = ((t + ph) % period) / period
    if u < 0.22:
        a = 1 - u / 0.22
        cv.drawCircle(x, y, 90 * k, paint(shader=radial(x, y, 90 * k, [(0, '#fff6c0', a), (1, '#ff8a20', 0)])))
        cv.drawCircle(x, y, 20 * k * a, paint('#ffffff', a))
    if u < 0.8:
        cv.drawCircle(x + 90 * u * k, y - 50 * u * k, (20 + 60 * u) * k, paint('#e8e0d8', 0.5 * (1 - u / 0.8)))


def splash(cv, t, t0, x, y, k=1.0):
    u = (t - t0) / 0.9
    if not 0 <= u < 1:
        return
    r = random.Random(int(x + y))
    for i in range(26):
        ang = -math.pi / 2 + (r.random() - 0.5) * 1.8
        v = (180 + 260 * r.random()) * k
        px = x + math.cos(ang) * v * u; py = y + math.sin(ang) * v * u + 380 * k * u * u
        cv.drawCircle(px, py, (10 - 7 * u) * k, paint('#f4fbff', 1 - u))


# ------------------------------------------------------------------ ships
def panok(cv, x, y, s=1.0, face=1, t=0.0, ph=0.0, a=1.0, flag=BLUE, crew=True):
    """Joseon panokseon: flat hull, high walled upper deck, roofed command post, two battened sails."""
    cv.save(); cv.translate(x, y + 5 * math.sin(t * 1.7 + ph)); cv.scale(face * s, s); cv.rotate(1.2 * math.sin(t * 1.3 + ph))
    for i in range(10):
        ox = -150 + i * 33; sw = 16 * math.sin(t * 4 + i * 0.4 + ph)
        line(cv, ox, -34, ox - 30 + sw, 30, BLK, 6, a)
    poly(cv, [(-190, -66), (196, -66), (162, 4), (-158, 4)], BLK, a)
    rect(cv, -205, -122, 410, 58, BLK, a)                      # upper wall
    for i in range(12):
        rect(cv, -200 + i * 34, -138, 20, 18, BLK, a)          # shield boards
        rect(cv, -192 + i * 34, -100, 9, 12, '#ffb648', 0.9 * a)
    line(cv, -205, -122, 205, -122, '#b8452f', 5, a)
    for mx, hgt, sw_ in ((-70, 340, 130), (105, 270, 100)):
        line(cv, mx, -122, mx, -122 - hgt, BLK, 10, a)
        bil = 8 * math.sin(t * 2 + ph + mx)
        poly(cv, [(mx - sw_ / 2, -122 - hgt + 34), (mx + sw_ / 2 + bil, -122 - hgt + 26), (mx + sw_ / 2 - 6, -172), (mx - sw_ / 2 - 6, -168)], '#efe0bc', a)
        for j in range(1, 6):
            yy = -122 - hgt + 34 + j * (hgt - 84) / 6
            line(cv, mx - sw_ / 2 - 6, yy, mx + sw_ / 2 + 6, yy - 3, '#6a5238', 4, a)
        poly(cv, [(mx, -122 - hgt), (mx + 74, -122 - hgt + 14 + 6 * math.sin(t * 6 + mx)), (mx, -122 - hgt + 30)], flag, a)
    rect(cv, -6, -180, 62, 60, BLK, a)                          # command post
    poly(cv, [(-30, -176), (8, -210), (44, -210), (84, -176)], BLK, a)
    if crew:
        for i in range(7):
            cx = -180 + i * 56
            if -30 < cx < 80:
                continue
            cv.drawCircle(cx, -154, 10, paint(BLK, a)); line(cv, cx - 18, -162, cx + 18, -162, BLK, 6, a); line(cv, cx, -150, cx, -134, BLK, 14, a)
    cv.restore()


def atake(cv, x, y, s=1.0, face=-1, t=0.0, ph=0.0, a=1.0, col=BLK, tilt=0.0, sail='#f4efe4'):
    """Japanese warship: boxy tower over a deep hull, one square sail with a round crest, banners."""
    cv.save(); cv.translate(x, y + 5 * math.sin(t * 1.9 + ph)); cv.scale(face * s, s); cv.rotate(tilt + 1.5 * math.sin(t * 1.5 + ph))
    poly(cv, [(-170, -80), (150, -80), (230, -128), (176, -8), (120, 6), (-140, 6)], col, a)
    rect(cv, -140, -140, 252, 62, col, a)
    poly(cv, [(-158, -138), (-110, -170), (84, -170), (130, -138)], col, a)
    for i in range(7):
        rect(cv, -126 + i * 36, -116, 11, 11, '#ff9a3c', 0.85 * a)
    line(cv, -10, -170, -10, -420, col, 11, a)
    bil = 10 * math.sin(t * 2.2 + ph)
    poly(cv, [(-100, -398), (80 + bil, -398), (92 + bil, -224), (-108, -224)], sail, a)
    cv.drawCircle(-10 + bil / 2, -312, 40, paint('#c8322a', a))
    for bx in (-130, 92, 122):
        line(cv, bx, -140, bx, -262, col, 5, a)
        rect(cv, bx + 2, -260, 24, 76, '#c8322a', a)
    cv.restore()


def fleet_far(cv, t, n, x0, x1, y0, y1, seed, fn=atake, s0=0.12, s1=0.26, face=-1, **kw):
    r = random.Random(seed)
    items = sorted((y0 + (y1 - y0) * r.random(), x0 + (x1 - x0) * (i + 0.6 * r.random()) / n, r.random() * 6) for i, _ in enumerate(range(n)))
    for y, x, ph in items:
        k = (y - y0) / max(1, y1 - y0)
        fn(cv, x, y, lerp(s0, s1, k), face, t, ph, **kw)


# ------------------------------------------------------------------ people
def legs(cv, t, ph, walk=False, w=17, spread=14):
    sw = 24 * math.sin(t * 6 + ph) if walk else 0
    line(cv, -6, -96, -spread + sw, 0, BLK, w); line(cv, 8, -96, spread - sw, 0, BLK, w)


def yi(cv, x, y, s=1.0, face=1, t=0.0, mode='stand', helmet=True, a=1.0):
    """Joseon admiral: long armored coat, spiked helmet with red tassel and neck guard, sword."""
    cv.save(); cv.translate(x, y); cv.scale(face * s, s)
    legs(cv, t, 0, spread=20)
    fl = 8 * math.sin(t * 4)
    poly(cv, [(-24, -160), (24, -160), (44 + fl * 0.3, -44), (10, -52), (0, -70), (-12, -52), (-46 - fl, -40)], BLK)
    poly(cv, [(-34, -162), (34, -162), (24, -108), (-24, -108)], BLK)
    for j in range(4):
        line(cv, -20, -146 + j * 12, 20, -146 + j * 12, STEEL, 3)
    line(cv, -25, -106, 25, -106, RED, 8)
    cv.drawCircle(2, -184, 20, paint(BLK))
    poly(cv, [(8, -172), (24, -170), (10, -148)], BLK)           # beard
    if helmet:
        p = skia.Path(); p.moveTo(-22, -188); p.quadTo(-18, -218, 2, -220); p.quadTo(22, -218, 25, -188); p.close(); cv.drawPath(p, paint(BLK))
        line(cv, -26, -189, 30, -189, BLK, 6); line(cv, -26, -191, 30, -191, '#d9a32a', 2)
        poly(cv, [(-20, -188), (-38, -150), (-10, -156)], BLK)
        line(cv, 2, -218, 2, -252, '#d9a32a', 4)
        for j in (-1, 0, 1):
            line(cv, 2, -248, 2 - 14 + 4 * j + 4 * math.sin(t * 7), -226 + 5 * j, RED, 5)
    else:
        cv.drawCircle(-2, -207, 9, paint(BLK))                    # topknot
    if mode == 'raise':
        line(cv, 20, -154, 56, -206, BLK, 17); line(cv, 56, -206, 58, -232, BLK, 13)
        p = skia.Path(); p.moveTo(58, -232); p.quadTo(70, -300, 104, -352); cv.drawPath(p, paint(BLADE, stroke=8))
        line(cv, 44, -228, 74, -236, '#d9a32a', 6)
        line(cv, -20, -150, -40, -104, BLK, 15)
    elif mode == 'point':
        line(cv, 18, -150, 86, -168, BLK, 16); line(cv, 86, -168, 108, -170, BLK, 9)
        line(cv, -18, -148, -34, -100, BLK, 15); line(cv, -34, -104, -86, -56, STEEL, 7)
    elif mode == 'bound':
        line(cv, -20, -150, 0, -96, BLK, 15); line(cv, 20, -150, 8, -96, BLK, 15)
        for j in range(5):
            cv.drawCircle(14 + j * 13, -92 + 10 * math.sin(j * 0.8 + t * 2), 8, paint('#8c8c98', stroke=4))
    elif mode != 'fallen':
        line(cv, -20, -150, -36, -100, BLK, 15); line(cv, 20, -150, 34, -102, BLK, 15)
        if helmet:
            p = skia.Path(); p.moveTo(-30, -108); p.quadTo(-62, -70, -92, -46); cv.drawPath(p, paint(STEEL, stroke=8))
    cv.restore()


def sailor(cv, x, y, s=1.0, face=1, t=0.0, ph=0.0, mode='spear'):
    """Joseon soldier with a wide brimmed hat."""
    cv.save(); cv.translate(x, y); cv.scale(face * s, s)
    walk = mode == 'walk'
    legs(cv, t, ph, walk, 15)
    poly(cv, [(-19, -154), (19, -154), (30, -60), (-30, -60)], BLK)
    line(cv, -20, -108, 20, -108, BLUE, 6)
    cv.drawCircle(0, -172, 18, paint(BLK))
    cv.drawOval(skia.Rect.MakeXYWH(-40, -192, 80, 14), paint(BLK))
    poly(cv, [(-17, -188), (-10, -212), (10, -212), (17, -188)], BLK)
    line(cv, 0, -212, -16, -200 + 3 * math.sin(t * 6 + ph), RED, 5)
    if mode == 'bow':
        p = skia.Path(); p.moveTo(42, -196); p.quadTo(84, -138, 42, -80); cv.drawPath(p, paint(BLK, stroke=7)); line(cv, 42, -196, 12, -140, '#c9c4b5', 2); line(cv, 42, -80, 12, -140, '#c9c4b5', 2)
        line(cv, 0, -144, 58, -140, BLK, 12)
    elif mode == 'bare':
        line(cv, -14, -146, -28, -92, BLK, 13); line(cv, 14, -146, 28, -92, BLK, 13)
    else:
        line(cv, 16, -144, 38, -112, BLK, 13); line(cv, 36, -30, 44, -276, STEEL, 6)
        poly(cv, [(44, -304), (37, -272), (51, -272)], BLADE)
    cv.restore()


def samurai(cv, x, y, s=1.0, face=-1, t=0.0, ph=0.0, lord=False):
    """Japanese warrior: crested kabuto, broad shoulder guards, two swords."""
    cv.save(); cv.translate(x, y); cv.scale(face * s, s)
    legs(cv, t, ph, False, 18, 24)
    poly(cv, [(-22, -154), (22, -154), (18, -102), (-18, -102)], BLK)
    poly(cv, [(-20, -104), (20, -104), (36, -56), (-36, -56)], BLK)
    for sx in (-1, 1):
        poly(cv, [(sx * 16, -156), (sx * 46, -146), (sx * 40, -112), (sx * 20, -122)], BLK)
    cv.drawCircle(0, -172, 18, paint(BLK))
    p = skia.Path(); p.moveTo(-24, -172); p.quadTo(-22, -206, 0, -206); p.quadTo(22, -206, 24, -172); p.close(); cv.drawPath(p, paint(BLK))
    poly(cv, [(-24, -176), (-42, -158), (-18, -160)], BLK); poly(cv, [(24, -176), (42, -158), (18, -160)], BLK)
    if lord:
        p = skia.Path(); p.moveTo(-38, -246); p.quadTo(-34, -196, 0, -200); p.quadTo(34, -196, 38, -246); p.quadTo(20, -214, 0, -214); p.quadTo(-20, -214, -38, -246); p.close()
        cv.drawPath(p, paint('#d9a32a'))
    else:
        line(cv, -12, -200, -28, -228, BLK, 6); line(cv, 12, -200, 28, -228, BLK, 6)
    sw = 0.35 * math.sin(t * 8 + ph)
    cv.save(); cv.translate(34, -128); cv.rotate(math.degrees(-1.0 + sw))
    p = skia.Path(); p.moveTo(0, 0); p.quadTo(70, -4, 128, -18); cv.drawPath(p, paint(BLADE, stroke=6)); cv.restore()
    line(cv, 16, -144, 36, -126, BLK, 14)
    cv.restore()


def deck(cv, col=BLK, y=BAND):
    """Foreground ship rail."""
    rect(cv, -80, y - 6, W + 160, H, col)
    for i in range(14):
        rect(cv, -40 + i * 90, y - 44, 34, 44, col)
    line(cv, -80, y - 44, W + 80, y - 44, col, 12)


def tag(cv, text, t, t0, y, size=120, col='#ffffff', under=RED):
    stamp(cv, text, t, t0, y, size, col, under=under)


def big(cv, val, label, t, t0, y=470, size=300):
    if t < t0:
        return
    u = e_back(seg(t, t0, t0 + 0.25), 2.0)
    cv.save(); cv.translate(W / 2, y); cv.scale(0.7 + 0.3 * u, 0.7 + 0.3 * u)
    draw_text(cv, str(val), 0, 0, TF_TITLE, size, GOLD, min(1, u * 2), stroke=16, shadow=0.7)
    draw_text(cv, label, 0, size * 0.42, TF_TITLE, size * 0.32, '#ffffff', min(1, u * 2), stroke=10)
    cv.restore()


def islands(cv, y, c1, c2, seed):
    hills(cv, y, 230, c1, seed, 9, bottom=y + 40)
    hills(cv, y + 30, 120, c2, seed + 1, 12, bottom=y + 60)


# ------------------------------------------------------------------ scenes (cv, t, a, b)
def s_hook(cv, t, a, b):  # 13 ships face the horizon full of enemies
    gsky(cv, CORAL)
    cv.save(); push(cv, t, a, b, 1.0, 1.1, 540, 1100)
    sun(cv, 540, 960, 190, glow='#ffd08a'); clouds(cv, t, 180)
    islands(cv, 990, '#7a2c48', '#4c1c34', 11)
    sea(cv, t, 1010, '#e0704a', '#3a1a3a')
    fleet_far(cv, t, 16, -20, 1100, 1030, 1070, 3, s0=0.14, s1=0.2)
    panok(cv, 190, 1350, 0.62, 1, t, 1); panok(cv, 880, 1370, 0.66, 1, t, 2); panok(cv, 540, 1480, 0.95, 1, t, 0)
    cv.restore()
    band(cv, '#140a14')
    typed(cv, 'Korea, 1597', t, 0.2, 54, 150, 52)
    big(cv, 13, 'KOREAN SHIPS', t, 0.05, 470)
    embers(cv, t, 0, W, 1500, 24, seed=2, k=0.7)
    vignette(cv, 0.4)


def s_hundred(cv, t, a, b):
    gsky(cv, FIRE)
    cv.save(); push(cv, t, a, b, 1.18, 1.0, 540, 1000)
    sun(cv, 800, 860, 130, glow='#ffc070')
    islands(cv, 900, '#7a2430', '#4a1420', 21)
    sea(cv, t, 920, '#d8582e', '#2c0e1c', -1)
    fleet_far(cv, t, 16, -40, 1120, 940, 990, 5, s0=0.12, s1=0.18)
    fleet_far(cv, t, 10, -40, 1120, 1070, 1180, 6, s0=0.28, s1=0.38)
    fleet_far(cv, t, 5, -20, 1140, 1330, 1470, 7, s0=0.55, s1=0.72)
    cv.restore()
    band(cv, '#140808')
    big(cv, '100+', 'ENEMY SHIPS', t, a + 0.05, 440, 270)
    vignette(cv, 0.4)


def s_yi(cv, t, a, b):
    gsky(cv, GOLDM)
    cv.save(); push(cv, t, a, b, 1.0, 1.16, 540, 1000)
    sun(cv, 540, 900, 270, glow='#ffe0a0'); clouds(cv, t, 200, seed=8)
    hills(cv, 1250, 240, '#8a4a56', 31, 9); hills(cv, 1380, 150, '#4e2838', 32, 11)
    pine(cv, 90, 1520, 1.3); pine(cv, 1000, 1540, 1.5, lean=-1)
    yi(cv, 540, 1530, 3.3, 1, t, 'stand')
    cv.restore()
    band(cv)
    stamp(cv, 'YI SUN-SIN', t, wt('yi') - 0.05, 420, 170, '#ffffff', under=RED, sub='KOREAN ADMIRAL', t1=wt('yi') + 0.5)
    embers(cv, t, 0, W, 1500, 30, seed=4, k=0.8)
    vignette(cv, 0.4)


def s_prison(cv, t, a, b):
    gsky(cv, [(0, '#1c2a5c'), (0.5, '#4a68a8'), (1, '#a8c4e0')])
    cv.save(); push(cv, t, a, b, 1.0, 1.14, 540, 1150, 4)
    p = skia.Path(); p.moveTo(540, 0); p.lineTo(120, 1500); p.lineTo(960, 1500); p.close()
    cv.drawPath(p, paint('#fff0c0', 0.3))
    yi(cv, 510, 1520, 3.0, 1, t, 'bound', helmet=False)
    for i in range(8):
        rect(cv, 20 + i * 150, -100, 28, H, '#0a0a12')
    rect(cv, -80, 660, W + 160, 30, '#0a0a12'); rect(cv, -80, 1180, W + 160, 30, '#0a0a12')
    cv.restore()
    band(cv)
    stamp(cv, 'ARRESTED', t, wt('arrested') - 0.05, 300, 150, '#ffffff', under=RED)
    stamp(cv, 'TORTURED', t, wt('tortured') - 0.05, 500, 150, '#ffffff', under=RED, rot=2)
    stamp(cv, 'STRIPPED OF RANK', t, wt('stripped') - 0.05, 700, 90, GOLD, under=RED)
    vignette(cv, 0.45)


def s_common(cv, t, a, b):  # a common soldier in the column
    gsky(cv, TEAL)
    cv.save(); push(cv, t, a, b, 1.14, 1.0, 540, 1100)
    sun(cv, 830, 700, 100, glow='#fff0b0'); clouds(cv, t, 160, seed=5)
    hills(cv, 1100, 330, '#2e6a68', 41, 8); hills(cv, 1280, 200, '#1b4448', 42, 10)
    pine(cv, 110, 1330, 1.0); pine(cv, 960, 1300, 0.9, lean=-1)
    for i in range(7):
        x = (i * 190 + (t - a) * 80) % 1330 - 120
        if abs(x - 540) > 150:
            sailor(cv, x, 1510, 1.35, 1, t, i, 'walk')
    cv.drawCircle(540, 1230, 260, paint(shader=radial(540, 1230, 260, [(0, '#fff6c8', 0.7), (1, '#fff6c8', 0)])))
    yi(cv, 540, 1515, 1.8, 1, t, 'walk', helmet=False)
    cv.restore()
    band(cv)
    stamp(cv, 'COMMON SOLDIER', t, wt('common') - 0.1, 460, 110, '#ffffff', under=RED)
    vignette(cv, 0.4)


def s_burn(cv, t, a, b):  # Chilcheollyang: the fleet is destroyed
    gsky(cv, FIRE)
    cv.save(); push(cv, t, a, b, 1.0, 1.2, 540, 1150, 8)
    islands(cv, 920, '#5a1a26', '#34101a', 51)
    sea(cv, t, 940, '#c8441e', '#220810')
    for i, (x, y, s, r) in enumerate([(200, 1080, 0.4, -9), (760, 1060, 0.36, 12), (460, 1180, 0.55, 15), (900, 1330, 0.7, -16), (240, 1420, 0.85, 18)]):
        sink = 60 * seg(t, a, b) * (1 + i % 2)
        smoke(cv, t, x, y - 160 * s, s * 1.5, i)
        panok(cv, x, y + sink * s, s, 1 if i % 2 else -1, t, i, crew=False)
        line(cv, x - 80 * s, y - 40 * s, x + 80 * s, y - 40 * s, BLK, 8)
        fire(cv, t, x - 50 * s, y - 130 * s + sink * s, 1.6 * s, seed=i)
        fire(cv, t, x + 80 * s, y - 120 * s + sink * s, 1.2 * s, seed=i + 7)
    cv.restore()
    band(cv, '#140606')
    stamp(cv, 'THE NAVY BURNS', t, a + 0.1, 440, 120, '#ffffff', under=RED)
    embers(cv, t, 0, W, 1500, 70, seed=5, k=1.2)
    vignette(cv, 0.45)


def s_twelve(cv, t, a, b):
    gsky(cv, GOLDM)
    cv.save(); push(cv, t, a, b, 1.0, 1.12, 540, 1150)
    sun(cv, 250, 1000, 140, glow='#ffe0a0'); clouds(cv, t, 200, seed=6)
    islands(cv, 1010, '#8a4e68', '#5a3050', 61)
    sea(cv, t, 1030, '#e89a60', '#3c2450')
    k = 0
    for row, (y, s, n) in enumerate([(1100, 0.3, 5), (1250, 0.42, 4), (1440, 0.55, 3)]):
        for i in range(n):
            panok(cv, (i + 0.5) * W / n + 70 * (t - a) * (0.4 + row * 0.2), y, s, 1, t, k); k += 1
    cv.restore()
    band(cv, '#180e1c')
    big(cv, 12, 'WARSHIPS LEFT', t, wt('dozen') - 0.15, 440)
    vignette(cv, 0.4)


def s_king(cv, t, a, b):  # the royal court
    gsky(cv, [(0, '#7a1c20'), (0.6, '#c4442c'), (1, '#f09a48')])
    cv.save(); push(cv, t, a, b, 1.0, 1.15, 540, 1000)
    # royal screen: sun, moon and five peaks
    rect(cv, 110, 560, 860, 700, '#14284a'); rect(cv, 130, 580, 820, 660, '#2a6a9a')
    cv.drawCircle(300, 700, 62, paint('#ff5a3c')); cv.drawCircle(780, 700, 62, paint('#f6f4e8'))
    for px, hh, col in ((220, 300, '#1b5a50'), (380, 380, '#154a48'), (540, 470, '#0f3c40'), (700, 380, '#154a48'), (860, 300, '#1b5a50')):
        p = skia.Path(); p.moveTo(px - 140, 1240); p.quadTo(px - 60, 1240 - hh, px, 1240 - hh); p.quadTo(px + 60, 1240 - hh, px + 140, 1240); p.close(); cv.drawPath(p, paint(col))
    for rx in (70, 1000):
        rect(cv, rx - 36, -100, 72, 1700, '#5a1014')
    # king on the throne, winged crown
    rect(cv, 420, 1180, 240, 240, BLK); rect(cv, 390, 1150, 30, 300, BLK); rect(cv, 660, 1150, 30, 300, BLK)
    poly(cv, [(490, 1000), (590, 1000), (690, 1330), (390, 1330)], BLK)
    cv.drawCircle(540, 955, 46, paint(BLK)); rect(cv, 500, 880, 80, 50, BLK)
    for sx in (-1, 1):
        cv.drawOval(skia.Rect.MakeXYWH(540 + sx * 62 - 26, 896, 52, 20), paint(BLK))
    cv.drawCircle(540, 1110, 34, paint('#d9a32a', stroke=6))
    # kneeling messenger
    cv.drawCircle(230, 1330, 36, paint(BLK)); cv.drawOval(skia.Rect.MakeXYWH(160, 1310, 140, 20), paint(BLK))
    poly(cv, [(190, 1360), (270, 1360), (350, 1500), (130, 1500)], BLK)
    rect(cv, 280, 1370, 100, 34, '#f4e8c8')
    cv.restore()
    band(cv)
    stamp(cv, 'CALLED BACK', t, wt('back') - 0.15, 330, 130, '#ffffff', under=RED)
    vignette(cv, 0.45)


def s_letter(cv, t, a, b):
    gsky(cv, CORAL)
    cv.save(); push(cv, t, a, b, 1.0, 1.18, 400, 1200)
    sun(cv, 720, 1000, 230, glow='#ffd08a'); clouds(cv, t, 160, seed=9)
    islands(cv, 1150, '#7a2c48', '#4c1c34', 71)
    sea(cv, t, 1170, '#e0704a', '#3a1a3a')
    panok(cv, 800, 1330, 0.55, 1, t, 3)
    yi(cv, 300, 1480, 3.0, 1, t, 'raise')
    cv.restore()
    deck(cv)
    stamp(cv, '"I STILL HAVE', t, wt('i') - 0.05, 350, 110, '#ffffff', under=None)
    stamp(cv, '12 SHIPS"', t, wt('twelve') - 0.05, 530, 180, GOLD, under=RED)
    vignette(cv, 0.4)


def s_thirteen(cv, t, a, b):
    gsky(cv, DAY)
    cv.save(); push(cv, t, a, b, 1.0, 1.1, 540, 1150)
    sun(cv, 840, 800, 100, col='#fff8dc', glow='#fff0b0'); clouds(cv, t, 620, a=0.5)
    islands(cv, 1010, '#3a8a7a', '#1f5c58', 81)
    sea(cv, t, 1030, '#3aa0b8', '#0d3a5c', glint='#eaffff')
    k = 0
    for row, (y, s, n) in enumerate([(1090, 0.26, 5), (1220, 0.36, 4), (1420, 0.55, 4)]):
        for i in range(n):
            panok(cv, (i + 0.5) * W / n, y, s, 1 if row != 1 else -1, t, k); k += 1
    cv.restore()
    band(cv, '#06141c')
    big(cv, 13, 'THE WHOLE FLEET', t, wt('thirteen', 1) - 0.1, 420)
    vignette(cv, 0.35)


def strait(cv, col1, col2):
    cliff(cv, -1, 300, 520, col1, seed=15, jag=110); cliff(cv, 1, 300, 440, col1, seed=16, jag=110)
    for x, y, s, l in ((60, 620, 0.9, 1), (190, 560, 0.7, 1), (1010, 520, 1.0, -1), (880, 500, 0.7, -1)):
        pine(cv, x, y + 40, s, col2, l)


def s_strait(cv, t, a, b):
    gsky(cv, TEAL)
    cv.save(); push(cv, t, a, b, 1.0, 1.22, 540, 1000)
    sun(cv, 540, 870, 130, glow='#fff0b0'); clouds(cv, t, 180, seed=12)
    islands(cv, 960, '#3a8a86', '#24646a', 91)
    sea(cv, t, 980, '#4ac0c0', '#0c3450', glint='#eaffff')
    strait(cv, '#0a2428', '#06181c')
    cv.restore()
    band(cv, '#04121a')
    stamp(cv, 'MYEONGNYANG', t, wt('myeongnyang') - 0.05, 370, 140, '#ffffff', under=RED)
    vignette(cv, 0.4)


def current(cv, t, direction, y0=1000, col='#ffffff'):
    for i in range(5):
        y = y0 + i * 110
        for k in range(3):
            u = (k / 3 + i * 0.13 + t * 0.55) % 1
            x = 120 + 840 * u if direction > 0 else 960 - 840 * u
            d = 46 * direction
            p = skia.Path(); p.moveTo(x - d, y - 30); p.lineTo(x, y); p.lineTo(x - d, y + 30)
            cv.drawPath(p, paint(col, 0.85 * math.sin(math.pi * u), stroke=13))


def whirl(cv, t, x, y, r, spin=1):
    for i in range(5):
        rr = r * (1 - i * 0.17)
        cv.drawArc(skia.Rect.MakeXYWH(x - rr, y - rr * 0.34, rr * 2, rr * 0.68), (spin * t * 190 + i * 70) % 360, 230, False, paint('#eaffff', 0.75, stroke=7))


def s_tide(cv, t, a, b):
    gsky(cv, DAY)
    cv.save(); push(cv, t, a, b, 1.2, 1.0, 540, 1100)
    islands(cv, 780, '#2f7a78', '#1c5258', 95)
    sea(cv, t * 3, 800, '#2f9ac0', '#06263e', glint='#eaffff')
    strait(cv, '#0a2028', '#06181c')
    current(cv, t, 1, 900)
    whirl(cv, t, 380, 1130, 130); whirl(cv, t, 720, 1370, 170, -1)
    cv.restore()
    band(cv, '#04121a')
    stamp(cv, 'A RIVER OF SEAWATER', t, a + 0.05, 420, 92, '#ffffff', under=RED)
    vignette(cv, 0.4)


def s_pour(cv, t, a, b):
    gsky(cv, FIRE)
    k = seg(t, a, b)
    cv.save(); push(cv, t, a, b, 1.0, 1.15, 540, 1000, 6)
    sun(cv, 540, 850, 180, glow='#ffc070')
    islands(cv, 920, '#6a1e2c', '#40121e', 101)
    sea(cv, t, 940, '#d8582e', '#260a18')
    fleet_far(cv, t, 9, 220, 860, 950, 1010, 8, s0=0.14, s1=0.2)
    for i, (x, y, s) in enumerate([(380, 1070, 0.3), (700, 1100, 0.34), (540, 1200, 0.5), (300, 1270, 0.52), (790, 1300, 0.58), (520, 1440, 0.82)]):
        atake(cv, x + (x - 540) * 0.2 * k, y + 70 * k, s * (1 + 0.22 * k), -1 if x > 500 else 1, t, i)
    cliff(cv, -1, 190, 560, '#1c0810', seed=15, jag=90); cliff(cv, 1, 190, 500, '#1c0810', seed=16, jag=90)
    cv.restore()
    band(cv, '#140606')
    stamp(cv, 'HERE THEY COME', t, a + 0.1, 400, 130, '#ffffff', under=RED)
    vignette(cv, 0.45)


def s_alone(cv, t, a, b):
    gsky(cv, GOLDM)
    cv.save(); push(cv, t, a, b, 1.25, 1.0, 420, 1300)
    sun(cv, 270, 830, 150, glow='#ffe0a0')
    islands(cv, 940, '#8a4a5c', '#5c2c44', 111)
    sea(cv, t, 960, '#e48c58', '#2c1a40')
    fleet_far(cv, t, 14, 300, 1180, 980, 1030, 12, s0=0.15, s1=0.2)
    fleet_far(cv, t, 7, 420, 1220, 1110, 1220, 13, s0=0.3, s1=0.42)
    panok(cv, 250, 1430, 0.95, 1, t, 0)
    cv.restore()
    band(cv, '#180e1c')
    stamp(cv, 'ALONE', t, wt('alone') - 0.45, 420, 230, '#ffffff', under=RED)
    vignette(cv, 0.45)


def s_cannon(cv, t, a, b):
    gsky(cv, FIRE)
    cv.save(); push(cv, t, a, b, 1.0, 1.2, 420, 1250, 12)
    islands(cv, 960, '#6a1e2c', '#40121e', 121)
    sea(cv, t, 980, '#d8582e', '#260a18')
    atake(cv, 900, 1180, 0.5, -1, t, 1); atake(cv, 960, 1400, 0.72, -1, t, 2)
    panok(cv, 300, 1400, 1.15, 1, t, 0)
    for i in range(4):
        flash(cv, t, 190 + i * 110, 1276, 0.8, i * 0.21, 1.1)
    for i in range(6):
        u = (t * 1.5 + i / 6) % 1
        cv.drawCircle(530 + 420 * u, 1270 - 260 * math.sin(math.pi * u) - 40 * (i % 2), 11, paint(BLK))
    splash(cv, t, a + 0.7, 700, 1420, 0.9); splash(cv, t, a + 1.8, 850, 1330, 0.8)
    cv.restore()
    band(cv, '#140606')
    stamp(cv, 'HE HOLDS', t, wt('held') - 0.05, 420, 170, '#ffffff', under=RED)
    vignette(cv, 0.45)


def s_join(cv, t, a, b):
    gsky(cv, DAY)
    k = e_out(seg(t, a, b))
    cv.save(); push(cv, t, a, b, 1.0, 1.1, 540, 1150)
    sun(cv, 860, 760, 90, col='#fff8dc', glow='#fff0b0'); clouds(cv, t, 500, a=0.5, seed=7)
    islands(cv, 960, '#3a8a7a', '#1f5c58', 131)
    sea(cv, t, 980, '#3aa0b8', '#0d3a5c', glint='#eaffff')
    atake(cv, 930, 1100, 0.36, -1, t, 4); atake(cv, 1010, 1220, 0.45, -1, t, 5)
    for i, (y, s) in enumerate([(1100, 0.36), (1240, 0.5), (1440, 0.72)]):
        panok(cv, lerp(-420, 300 + 130 * i, k), y, s, 1, t, i)
    panok(cv, 800, 1340, 0.6, 1, t, 9)
    flash(cv, t, 930, 1260, 0.7, 0.1, 0.9)
    cv.restore()
    band(cv, '#06141c')
    stamp(cv, 'THE FLEET CHARGES', t, wt('came') - 0.15, 420, 100, '#ffffff', under=RED)
    vignette(cv, 0.35)


def s_turn(cv, t, a, b):
    gsky(cv, TEAL)
    cv.save(); push(cv, t, a, b, 1.0, 1.18, 540, 1150)
    sun(cv, 540, 820, 140, glow='#fff0b0')
    islands(cv, 860, '#2f7a78', '#1c5258', 141)
    sea(cv, -t * 3, 880, '#38b0b8', '#062c44', glint='#eaffff')
    for i, (x, y, s) in enumerate([(360, 1050, 0.3), (720, 1120, 0.36), (500, 1300, 0.55)]):
        atake(cv, x, y, s, -1, t, i, tilt=6 * math.sin(t * 3 + i))
    current(cv, t, -1, 980)
    whirl(cv, t * 1.5, 540, 1420, 230, -1)
    strait(cv, '#0a2428', '#06181c')
    cv.restore()
    band(cv, '#04121a')
    stamp(cv, 'THE TIDE TURNS', t, wt('turned') - 0.15, 420, 130, GOLD, under=RED)
    vignette(cv, 0.4)


def s_crash(cv, t, a, b):
    gsky(cv, CORAL)
    k = e_in(seg(t, a, a + 0.9))
    cv.save(); push(cv, t, a, b, 1.0, 1.18, 540, 1200, 14 if t > a + 0.85 else 3)
    islands(cv, 930, '#6a2440', '#42162c', 151)
    sea(cv, -t * 3, 950, '#e0704a', '#2c1230')
    atake(cv, 250, 1100, 0.38, 1, t, 5, tilt=-10); atake(cv, 850, 1080, 0.34, -1, t, 6, tilt=12)
    atake(cv, lerp(40, 340, k), 1360, 0.82, 1, t, 1, tilt=-13 * k)
    atake(cv, lerp(1060, 750, k), 1390, 0.9, -1, t, 2, tilt=-16 * k)
    for i, dx in enumerate((-60, 40, 0)):
        splash(cv, t, a + 0.88 + i * 0.18, 545 + dx, 1330, 1.5)
    water_front(cv, t, 1430, '#3a1630', 20)
    cv.restore()
    band(cv, '#140a14')
    stamp(cv, 'SHIPS COLLIDE', t, a + 0.9, 420, 140, '#ffffff', under=RED)
    vignette(cv, 0.45)


def s_lord(cv, t, a, b):
    gsky(cv, FIRE)
    k = e_in(seg(t, wt('killed') - 0.05, wt('killed') + 0.8))
    cv.save(); push(cv, t, a, b, 1.0, 1.15, 540, 1100, 6)
    sun(cv, 540, 900, 250, glow='#ffc070')
    hills(cv, 1350, 160, '#3c1016', 161, 10)
    cv.save(); cv.translate(540, 1500); cv.rotate(52 * k); samurai(cv, 0, 0, 3.0, 1, t, 0, lord=True); cv.restore()
    for i, x in enumerate((110, 950)):
        samurai(cv, x, 1510, 1.3, 1 if i == 0 else -1, t, i + 1)
    cv.restore()
    deck(cv)
    stamp(cv, 'KURUSHIMA', t, wt('kurushima') - 0.05, 360, 150, '#ffffff', under=RED, sub='JAPANESE COMMANDER', t1=wt('kurushima') + 0.35)
    embers(cv, t, 0, W, 1500, 40, seed=8, k=1.0)
    vignette(cv, 0.45)


def s_wreck(cv, t, a, b):
    gsky(cv, CORAL)
    cv.save(); push(cv, t, a, b, 1.14, 1.0, 540, 1150)
    sun(cv, 820, 900, 120, glow='#ffd08a')
    islands(cv, 930, '#6a2440', '#42162c', 171)
    sea(cv, t, 950, '#e0704a', '#2c1230')
    for i, (x, y, s, tl) in enumerate([(160, 1060, 0.3, -20), (520, 1040, 0.28, 24), (860, 1120, 0.36, -28), (320, 1220, 0.5, 30), (760, 1340, 0.62, 34), (220, 1440, 0.72, -26)]):
        sink = 90 * seg(t, a, b)
        smoke(cv, t, x, y - 120 * s, s * 1.4, i + 3)
        atake(cv, x, y + sink * s, s, 1 if i % 2 else -1, t, i, tilt=tl, sail='#c8bca8')
        if i % 2:
            fire(cv, t, x, y - 120 * s, 1.4 * s, seed=i)
        water_front(cv, t, y + 14, '#4a1c38' if i < 3 else '#341430', 10) if i in (2, 3) else None
    water_front(cv, t, 1450, '#2c1230', 18)
    cv.restore()
    band(cv, '#140a14')
    big(cv, '~30', 'SHIPS SUNK OR WRECKED', t, wt('thirty') - 0.15, 420, 260)
    vignette(cv, 0.4)


def s_zero(cv, t, a, b):
    gsky(cv, GOLDM)
    cv.save(); push(cv, t, a, b, 1.0, 1.15, 540, 1150)
    sun(cv, 540, 940, 220, glow='#ffe0a0'); clouds(cv, t, 170, seed=2)
    islands(cv, 1010, '#8a4e68', '#5a3050', 181)
    sea(cv, t, 1030, '#eaa060', '#3c2450')
    panok(cv, 180, 1180, 0.4, 1, t, 1); panok(cv, 900, 1190, 0.4, -1, t, 2)
    panok(cv, 540, 1450, 1.0, 1, t, 0)
    yi(cv, 640, 1300, 0.85, 1, t, 'raise')
    cv.restore()
    band(cv, '#180e1c')
    big(cv, 0, 'KOREAN SHIPS LOST', t, wt('lose') - 0.15, 440)
    vignette(cv, 0.4)


def s_noryang(cv, t, a, b):
    gsky(cv, MOON); stars(cv, 60, 5, 700, 0.9, t)
    cv.save(); push(cv, t, a, b, 1.0, 1.15, 540, 1100, 4)
    moon(cv, 820, 420, 90)
    islands(cv, 940, '#1c3a68', '#12284c', 191)
    sea(cv, t, 960, '#3a6aa8', '#081430', glint='#dcecff')
    fleet_far(cv, t, 9, -40, 1120, 990, 1060, 14, s0=0.18, s1=0.26)
    panok(cv, 280, 1390, 0.85, 1, t, 0)
    atake(cv, 870, 1340, 0.66, -1, t, 3); fire(cv, t, 870, 1260, 1.3, seed=4)
    for i in range(3):
        flash(cv, t, 250 + i * 130, 1292, 0.9, i * 0.3)
    cv.restore()
    band(cv, '#050a18')
    stamp(cv, '1598', t, a + 0.1, 520, 200, GOLD, under=RED, sub='HIS FINAL BATTLE', t1=wt('final') - 0.1)
    vignette(cv, 0.45)


def s_struck(cv, t, a, b):
    gsky(cv, MOON); stars(cv, 70, 7, 800, 0.9, t)
    hit = wt('bullet') + 0.15
    k = e_out(seg(t, hit, hit + 1.0))
    cv.save(); push(cv, t, a, b, 1.0, 1.2, 540, 1100, 16 if hit < t < hit + 0.35 else 0)
    moon(cv, 540, 850, 240)
    hills(cv, 1350, 160, '#14305c', 201, 10)
    cv.save(); cv.translate(540, 1500); cv.rotate(-24 * k); yi(cv, 0, 0, 3.0, 1, t, 'stand'); cv.restore()
    cv.restore()
    deck(cv)
    if hit <= t < hit + 0.2:
        rect(cv, 0, 0, W, H, '#ffffff', 0.8 * (1 - (t - hit) / 0.2))
    embers(cv, t, 0, W, 1500, 26, seed=11, k=0.8)
    vignette(cv, 0.5)


def s_fallen(cv, t, a, b):
    gsky(cv, MOON); stars(cv, 60, 8, 700, 0.9, t)
    cv.save(); push(cv, t, a, b, 1.0, 1.12, 540, 1150)
    moon(cv, 540, 900, 230)
    sea(cv, t, 1000, '#3a6aa8', '#081430', glint='#dcecff')
    panok(cv, 900, 1050, 0.3, -1, t, 1)
    rect(cv, -80, 1225, W + 160, H, '#07070a')                    # flagship deck
    # the admiral lies down, his son and nephew kneel beside him
    rect(cv, 250, 1180, 580, 46, BLK)
    cv.save(); cv.translate(790, 1145); cv.rotate(-90); yi(cv, 0, 0, 2.2, 1, 0, 'fallen'); cv.restore()
    for x, f in ((150, 1), (940, -1)):
        cv.save(); cv.translate(x, 1230); cv.scale(f, 1)
        cv.drawCircle(20, -196, 38, paint(BLK)); cv.drawOval(skia.Rect.MakeXYWH(-50, -236, 140, 24), paint(BLK))
        poly(cv, [(-30, -170), (40, -170), (90, -20), (-60, 0)], BLK)
        line(cv, 20, -130, 110, -100, BLK, 26)
        cv.restore()
    cv.restore()
    stamp(cv, '"HIDE MY DEATH"', t, wt('hide') - 0.1, 520, 120, '#ffffff', under=RED)
    vignette(cv, 0.45)


def s_drum(cv, t, a, b):
    gsky(cv, MOON)
    beat = (t * 2.2) % 1
    cv.save(); push(cv, t, a, b, 1.0, 1.2, 540, 1100, 7 if beat < 0.15 else 0)
    moon(cv, 800, 520, 130)
    sea(cv, t, 1220, '#3a6aa8', '#081430', glint='#dcecff')
    for dx in (560, 860):
        line(cv, dx, 1500, 700, 1140, BLK, 22)
    cv.drawCircle(710, 1120, 190, paint(BLK)); cv.drawCircle(710, 1120, 150, paint('#c8442c')); cv.drawCircle(710, 1120, 66, paint('#f0b84a'))
    for i in range(16):
        ang = i / 16 * 2 * math.pi
        cv.drawCircle(710 + 171 * math.cos(ang), 1120 + 171 * math.sin(ang), 9, paint('#d9a32a'))
    if beat < 0.4:
        cv.drawCircle(710, 1120, 200 + 340 * beat, paint('#ffffff', 0.6 * (1 - beat / 0.4), stroke=8))
    sailor(cv, 290, 1500, 2.7, 1, t, 0, 'bare')
    sw = e_in(beat)
    for off in (0, 0.5):
        u = ((t * 2.2 + off) % 1)
        ex, ey = 500 + 80 * e_in(u), 960 + 170 * e_in(u)
        line(cv, 320, 1100, ex, ey, BLK, 36); line(cv, ex, ey, ex + 70, ey + 10, '#d9c9a0', 16)
    cv.restore()
    deck(cv)
    stamp(cv, 'KEEP FIGHTING', t, wt('keep') - 0.15, 420, 130, GOLD, under=RED)
    vignette(cv, 0.5)


def s_won(cv, t, a, b):
    gsky(cv, GOLDM)
    cv.save(); push(cv, t, a, b, 1.0, 1.15, 540, 1100)
    sun(cv, 540, 980, 230, glow='#ffe0a0'); clouds(cv, t, 170, seed=13)
    islands(cv, 1010, '#8a4e68', '#5a3050', 211)
    sea(cv, t, 1030, '#eaa060', '#3c2450')
    for i, (x, y, s) in enumerate([(200, 1120, 0.34), (600, 1100, 0.3), (930, 1150, 0.36), (330, 1300, 0.55), (820, 1340, 0.6), (540, 1480, 0.8)]):
        panok(cv, x, y, s, 1, t, i)
    cv.restore()
    band(cv, '#180e1c')
    stamp(cv, 'VICTORY', t, wt('won') - 0.05, 440, 220, GOLD, under=RED)
    embers(cv, t, 0, W, 1500, 40, seed=13, k=1.0)
    vignette(cv, 0.4)


def s_honor(cv, t, a, b):
    gsky(cv, CORAL)
    cv.save(); push(cv, t, a, b, 1.0, 1.14, 540, 1000)
    sun(cv, 540, 820, 340, glow='#ffe0a0'); clouds(cv, t, 180, seed=14)
    islands(cv, 1180, '#7a2c48', '#4c1c34', 221)
    sea(cv, t, 1200, '#e0704a', '#3a1a3a')
    panok(cv, 190, 1330, 0.4, 1, t, 2); panok(cv, 920, 1310, 0.36, -1, t, 3)
    p = skia.Path(); p.moveTo(180, H); p.lineTo(330, 1420); p.quadTo(540, 1360, 760, 1420); p.lineTo(930, H); p.close(); cv.drawPath(p, paint(BLK))
    pine(cv, 280, 1480, 1.1)
    yi(cv, 560, 1400, 3.0, 1, t, 'raise')
    cv.restore()
    band(cv)
    embers(cv, t, 0, W, 1500, 40, seed=14, k=1.0)
    vignette(cv, 0.4)


def cEnd(cv, t):
    gsky(cv, [(0, '#1c1030'), (1, '#5a2234')])
    sun(cv, 540, 760, 100, col='#ffb850', glow='#c8602a')
    islands(cv, 1350, '#2a1024', '#180814', 231)
    u = seg(t, TEND, TEND + 0.4)
    draw_text(cv, 'MYEONGNYANG', W / 2, 1020, TF_TITLE, 160, '#f8f2e6', u, stroke=12)
    draw_text(cv, '1597  |  THIRTEEN SHIPS', W / 2, 1130, TF_TITLE, 74, GOLD, u, stroke=8)
    vignette(cv, 0.45)


def L(i):
    return TM['lines'][i]['s'] - 0.05


def mk(fn, a, b):
    return (a, b, (lambda cv, t, fn=fn, a=a, b=b: fn(cv, t, a, b)), None)


_cuts = [
    (0.0, s_hook), (wt('to') - 0.05, s_hundred), (L(1), s_yi), (wt('arrested') - 0.15, s_prison),
    (L(2), s_common), (wt('lost') - 0.25, s_burn), (L(3), s_twelve), (L(4), s_king), (wt('i') - 0.2, s_letter),
    (L(5), s_thirteen), (wt('myeongnyang') - 0.15, s_strait), (wt('where') + 0.3, s_tide), (L(6), s_pour), (L(7), s_alone),
    (L(8), s_cannon), (wt('captains') - 0.2, s_join), (L(9), s_turn), (wt('drove') - 0.1, s_crash),
    (L(10), s_lord), (wt('about') - 0.1, s_wreck), (L(11), s_zero), (L(12), s_noryang), (wt('bullet') - 0.3, s_struck),
    (L(13), s_fallen), (wt('so') - 0.1, s_drum), (L(14), s_won), (wt('who') - 0.15, s_honor),
]
SC = [(a, _cuts[i + 1][0] if i + 1 < len(_cuts) else TEND, fn) for i, (a, fn) in enumerate(_cuts)]
SCENES = [mk(fn, a, b) for a, b, fn in SC] + [(TEND, DUR + 0.5, cEnd, 'fade')]
NO_CAPTIONS = [(TEND, DUR + 2)]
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
    if not any(s <= t < e for s, e in NO_CAPTIONS):
        captions(cv, t, TM['lines'], y=1340)
