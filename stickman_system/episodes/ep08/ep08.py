"""Episode 8: The Siege of Leningrad, 1941-44 (~67 s)."""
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

COAT = '#5b6b8c'; BROWN = '#8a6248'; DRESS = '#a8485a'; FUR = '#6d5a45'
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
def pop(cv, t, t0, s, x, y, size, col='#ffffff'):
    if t < t0: return
    k = e_back(seg(t, t0, t0 + 0.22))
    cv.save(); cv.translate(x, y); cv.scale(k, k); txt(cv, s, 0, 0, size, col); cv.restore()

def cam(cv, t, z0=1.0, z1=1.12, cx=540, cy=900, sh=0.0, d=2.6):
    z = lerp(z0, z1, e_out(seg(t, _t0, _t0 + d)))
    cv.translate(cx + sh * wobble(t, 3, 11), cy + sh * wobble(t, 9, 11)); cv.scale(z, z); cv.translate(-cx, -cy)

def man(cv, x, yg, s, face=1, col=COAT, hat='ushanka', pose=None, **kw):
    f = Fig(x, yg - 122 * s, s, face, uniform=col, helmet=hat, pose=pose or standing(), **kw)
    f.draw(cv); return f

# ---------------------------------------------------------------- backgrounds
def stars(cv, t, n=50, ymax=800, seed=4):
    r = random.Random(seed)
    for i in range(n):
        cv.drawCircle(r.uniform(0, W), r.uniform(0, ymax), r.uniform(2, 4), paint('#ffffff', 0.45 + 0.4 * math.sin(t * 4 + i)))

def clouds(cv, t, y=260, a=0.2, col='#ffffff'):
    for k in range(3):
        cx = 150 + k * 430 + 40 * math.sin(t * 0.4 + k)
        for dx, dy, r in ((0, 0, 75), (75, 12, 55), (-75, 14, 52)):
            cv.drawCircle(cx + dx, y + 70 * (k % 2) + dy, r, paint(col, a))

def city(cv, t, base, col='#3a4568', seed=1, win=True, domes=True, h=1.0):
    """Leningrad skyline: blocks with lit windows, gold dome and needle spire."""
    r = random.Random(seed); x = -40
    while x < W + 40:
        w = r.uniform(90, 170); hh = r.uniform(90, 230) * h
        rect(cv, x, base - hh, w, hh, col, 1, 4)
        rect(cv, x - 4, base - hh - 14, w + 8, 16, shade(col, 0.15), 1, 3)
        yy = base - hh + 22
        while yy < base - 30:
            xx = x + 14
            while xx < x + w - 24:
                lit = r.random() < 0.18
                if win: cv.drawRect(skia.Rect.MakeXYWH(xx, yy, 16, 24), paint('#ffd36b' if lit else '#141b30', 0.9))
                xx += 34
            yy += 46
        x += w + 6
    if domes:
        rect(cv, 150, base - 300 * h, 130, 130, shade(col, -0.1), 1, 4)
        oval(cv, 155, base - 370 * h, 120, 130, '#d9a93c'); rect(cv, 150, base - 305 * h, 130, 20, shade(col, -0.1), 1, 4)
        line(cv, 215, base - 370 * h, 215, base - 420 * h, '#d9a93c', 9)
        rect(cv, 830, base - 280 * h, 80, 160, shade(col, 0.1), 1, 4)
        poly(cv, [(845, base - 280 * h), (870, base - 560 * h), (895, base - 280 * h)], '#d9a93c', 1, 4)

def ground(cv, y, col='#dfe7f2', seed=5, a=0.25, debris=True):
    rect(cv, -200, y, W + 400, H - y + 200, col, 1, 0); line(cv, -200, y, W + 200, y, INK, 6)
    r = random.Random(seed)
    for i in range(34):
        x = r.uniform(0, W); yy = r.uniform(y + 20, H - 10)
        line(cv, x, yy, x + r.uniform(20, 90), yy + r.uniform(-4, 4), '#000000', 4, a)
    if debris:
        for i in range(8):
            x = r.uniform(0, W); yy = r.uniform(y + 40, H - 60); ww = r.uniform(30, 70)
            oval(cv, x, yy, ww, ww * 0.4, shade(col, -0.25), 1, 3)

def winter_city(cv, t, gy=1150, night=True):
    if night:
        sky(cv, [(0, '#0d1430', 1), (1, '#4a5c8a', 1)]); stars(cv, t)
        circ(cv, 860, 300, 70, '#fff3c8', 0.9, 0)
    else:
        sky(cv, [(0, '#8fa6c8', 1), (1, '#e3e9f3', 1)])
    clouds(cv, t, 420, 0.16)
    city(cv, t, gy - 170, '#56648c' if night else '#8b98b5', 7, night, True)
    city(cv, t, gy, '#2c3657' if night else '#66728f', 3, night, False, 0.8)
    for x in (90, 380, 720, 990):
        smoke_column(cv, t, x, gy - 190, 0.45, seed=x)
    ground(cv, gy)

def room(cv, t, wall='#5a4636', stripes='#6b5542', gy=1150, peel=False):
    sky(cv, [(0, shade(wall, -0.3), 1), (1, wall, 1)])
    for i in range(12):
        rect(cv, i * 100 + 20, 0, 36, gy, stripes, 0.8, 0)
    r = random.Random(11)
    for i in range(30):
        circ(cv, r.uniform(0, W), r.uniform(60, gy - 80), 9, '#8d7050', 0.6, 0)
    # window with snow outside
    rect(cv, 700, 330, 260, 330, '#1c2746', 1, 10)
    r = random.Random(3)
    for i in range(25):
        circ(cv, 705 + r.random() * 250, 335 + (r.random() * 320 + t * 90) % 320, 4, '#ffffff', 0.9, 0)
    line(cv, 830, 330, 830, 660, '#3a2a1e', 12); line(cv, 700, 495, 960, 495, '#3a2a1e', 12)
    rect(cv, 110, 420, 170, 210, '#8a6a42', 1, 10); oval(cv, 155, 465, 80, 100, '#c9b48a', 1, 4)
    rect(cv, -200, gy - 26, W + 400, 26, '#3a2a1e', 1, 0)
    rect(cv, -200, gy, W + 400, H - gy + 200, '#40301f', 1, 0); line(cv, -200, gy, W + 200, gy, INK, 6)
    for k in range(1, 10):
        line(cv, -200, gy + k * k * 9, W + 200, gy + k * k * 9, '#000000', 4, 0.35)

def stove(cv, t, x, gy, s=1.0):
    rect(cv, x - 90 * s, gy - 190 * s, 180 * s, 170 * s, '#33363d', 1, 6)
    rect(cv, x - 80 * s, gy - 20 * s, 24 * s, 20 * s, '#222429'); rect(cv, x + 56 * s, gy - 20 * s, 24 * s, 20 * s, '#222429')
    rect(cv, x - 55 * s, gy - 145 * s, 110 * s, 90 * s, '#160b08')
    fire(cv, t, x, gy - 62 * s, 0.38 * s, seed=4)
    rect(cv, x - 22 * s, gy - 520 * s, 44 * s, 330 * s, '#44474f', 1, 5)

def pot(cv, t, x, y, s=1.0, col='#cfc39a'):
    for k in range(3):
        u = (t * 0.9 + k / 3) % 1
        circ(cv, x - 40 * s + 40 * k * s + 14 * math.sin(t * 4 + k), y - 110 * s - 170 * u * s, (14 + 30 * u) * s, '#ffffff', 0.3 * (1 - u), 0)
    rect(cv, x - 80 * s, y - 100 * s, 160 * s, 100 * s, '#7c8490', 1, 6)
    oval(cv, x - 80 * s, y - 122 * s, 160 * s, 44 * s, col, 1, 6)
    for k in range(4):
        circ(cv, x - 45 * s + 30 * k * s, y - 100 * s - 8 * abs(math.sin(t * 7 + k)) * s, 8 * s, shade(col, 0.2), 1, 3)

def bread(cv, x, y, w, h, filler=None):
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), h * 0.3, h * 0.3)
    cv.drawRRect(r, paint('#6e4a2a')); cv.drawRRect(r, paint(INK, stroke=6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + 14, y + 16, w - 28, h - 28), h * 0.2, h * 0.2), paint('#a57c4c'))
    rr = random.Random(int(w))
    for i in range(int(w / 16)):
        circ(cv, x + 24 + rr.random() * (w - 48), y + 26 + rr.random() * (h - 48), rr.uniform(3, 9), '#6e4a2a', 0.8, 0)

def plane(cv, x, y, s=1.0, face=1, col='#3b4048'):
    cv.save(); cv.translate(x, y); cv.scale(face * s, s)
    oval(cv, -130, -28, 260, 56, col); poly(cv, [(-30, -10), (30, -10), (-40, 90), (-80, 90)], shade(col, -0.15))
    poly(cv, [(-120, -10), (-160, -80), (-120, -80), (-80, -15)], col)
    line(cv, 136, -46, 136, 46, INK, 8); circ(cv, -40, 2, 16, '#f3ede2'); line(cv, -52, 2, -28, 2, INK, 8); line(cv, -40, -10, -40, 14, INK, 8)
    cv.restore()

def truck(cv, t, x, gy, s=1.0, tilt=0.0):
    cv.save(); cv.translate(x, gy); cv.rotate(tilt); cv.scale(s, s)
    rect(cv, -150, -150, 190, 110, '#5c6b46'); rect(cv, -140, -200, 170, 55, '#c9b48a')
    for k in range(3): rect(cv, -130 + 55 * k, -196, 46, 46, '#a57c4c', 1, 4)
    rect(cv, 40, -135, 110, 95, '#4a5838'); rect(cv, 75, -122, 56, 40, '#bcd6e8')
    for wx in (-100, 90):
        circ(cv, wx, -30, 34, '#1d1f24'); circ(cv, wx, -30, 13, '#8a909b', 1, 3)
    for k in range(4):
        circ(cv, -175 - 34 * k, -20 - 8 * math.sin(t * 12 + k), 16 - 3 * k, '#ffffff', 0.7, 0)
    cv.restore()

def lake(cv, t, sky_top='#1a2547', horizon=880):
    sky(cv, [(0, sky_top, 1), (1, '#7b93bd', 1)]); stars(cv, t, 30, 500, 8); clouds(cv, t, 330, 0.18)
    city(cv, t, horizon, '#46557e', 9, True, True, 0.55)
    rect(cv, -200, horizon, W + 400, H - horizon + 200, '#c7dbef', 1, 0); line(cv, -200, horizon, W + 200, horizon, INK, 6)
    r = random.Random(6)
    for i in range(26):
        x = r.uniform(0, W); y = r.uniform(horizon + 30, H - 20)
        line(cv, x, y, x + r.uniform(-90, 90), y + r.uniform(10, 50), '#8fb0d4', 5)
    for k in range(9):
        x = 60 + k * 125
        line(cv, x, horizon + 130, x, horizon + 55, '#4a3426', 8); poly(cv, [(x, horizon + 55), (x + 34, horizon + 68), (x, horizon + 80)], '#d42f2f', 1, 3)

def soldier(cv, x, gy, s, face=1, pose=None, **kw):
    return man(cv, x, gy, s, face, GER, 'ger', pose, **kw)

def camp(cv, t, gy=1150):
    sky(cv, [(0, '#231a2e', 1), (1, '#8a5a4a', 1)]); stars(cv, t, 30, 500, 12); clouds(cv, t, 360, 0.14)
    city(cv, t, 860, '#3a3450', 5, True, True, 0.55)
    for x in (260, 640): smoke_column(cv, t, x, 800, 0.5, seed=x)
    rect(cv, -200, 860, W + 400, 400, '#4d3f46', 1, 0); line(cv, -200, 860, W + 200, 860, INK, 5)
    for tx in (110, 330, 800, 1000):
        poly(cv, [(tx - 110, 990), (tx, 870), (tx + 110, 990)], '#6d7256'); poly(cv, [(tx - 26, 990), (tx, 920), (tx + 26, 990)], '#22241a')
    ground(cv, gy, '#3d3236', 8)

def fin(cv): vignette(cv, 0.45)

# ---------------------------------------------------------------- scenes
def c01(cv, t):
    room(cv, t); cv.save(); cam(cv, t, 1.0, 1.15, 540, 900, 5, 1.6)
    stove(cv, t, 760, 1150)
    man(cv, 300, 1160, 2.15, 1, BROWN, 'ushanka', eyes='wide', mouth='open', brow=-0.6)
    pot(cv, t, 560, 940, 1.3)
    cv.restore()
    pop(cv, t, 0.0 - 0.15, 'THEY ATE', 540, 250, 170); pop(cv, t, 0.35, 'WALLPAPER GLUE', 540, 410, 135, '#ffd84a'); fin(cv)

def c02(cv, t):
    room(cv, t, '#4f5a48', '#657159'); cv.save(); cam(cv, t, 1.05, 1.2, 540, 850, 3, 1.8)
    # wallpaper strip being torn off
    u = e_io(seg(t, _t0, _t0 + 1.0))
    rect(cv, 130, 200, 230, 750, '#d8cdb0', 1, 0)
    poly(cv, [(130, 200), (360, 200), (360 + 200 * u, 260 + 420 * u), (240 + 200 * u, 420 + 420 * u)], '#b9a57c')
    rect(cv, 420, 1040, 420, 40, '#5b4030'); rect(cv, 450, 1080, 30, 80, '#5b4030'); rect(cv, 780, 1080, 30, 80, '#5b4030')
    pot(cv, t, 630, 1040, 2.2)
    cv.restore(); pop(cv, t, wt('glue') - 0.1, 'GLUE SOUP', 540, 1210, 150, '#ffd84a'); fin(cv)

def c03(cv, t):
    winter_city(cv, t, 1150, False); cv.save(); cam(cv, t, 1.15, 1.0, 540, 900, 0, 2.0); cv.restore()
    for i in range(3):
        plane(cv, -200 + (t - _t0) * 420 + i * 260, 300 + 70 * (i % 2), 0.55)
    for i, x in enumerate((200, 420, 650, 880)):
        man(cv, x, 1210, 1.2, 1 if i < 2 else -1, [COAT, DRESS, BROWN, COAT][i], 'ushanka', walk_pose(t * 1.3 + i * 0.3, 0.8))
    stamp(cv, '1941', t, wt('1941') - 0.1, 500, 260, '#ffd84a'); fin(cv)

def ringmap(cv, t, a):
    sky(cv, [(0, '#c9b890', 1), (1, '#a8946c', 1)])
    for k in range(1, 8):
        line(cv, 0, k * 240, W, k * 240 - 60, '#8d7a55', 3); line(cv, k * 160, 0, k * 160 + 80, H, '#8d7a55', 3)
    poly(cv, [(720, -20), (1100, -20), (1100, 700), (900, 760), (760, 560), (800, 300)], '#6f9fc4')
    pts = catmull([(800, 520), (640, 700), (480, 780), (320, 880), (-20, 920)])
    p = poly_path(pts, 1.0)[0]; cv.drawPath(p, paint('#6f9fc4', stroke=46))
    r = random.Random(2)
    for i in range(60):
        rect(cv, 440 + r.uniform(-130, 110), 700 + r.uniform(-150, 140), 30, 26, '#5b4636', 1, 3)
    txt(cv, 'LENINGRAD', 450, 960, 80)
    txt(cv, 'LAKE LADOGA', 900, 200, 52)
    u = e_io(seg(t, a, a + 1.1))
    if u > 0:
        path = skia.Path(); path.addArc(skia.Rect.MakeXYWH(140, 400, 620, 660), -90, 360 * u)
        cv.drawPath(path, paint('#c62828', stroke=34))
        for k in range(12):
            if k / 12 < u:
                ang = -math.pi / 2 + k / 12 * 2 * math.pi
                x, y = 450 + 390 * math.cos(ang), 730 + 410 * math.sin(ang)
                poly(cv, [(x - 34, y - 24), (x + 34, y - 24), (x + 34, y + 24), (x - 34, y + 24)], '#3f453c')
                line(cv, x - 34, y - 24, x + 34, y + 24, '#f3ede2', 5); line(cv, x + 34, y - 24, x - 34, y + 24, '#f3ede2', 5)

def c04(cv, t):
    cv.save(); cam(cv, t, 1.0, 1.1, 450, 730, 4, 1.4); ringmap(cv, t, _t0); cv.restore()
    pop(cv, t, wt('trapped') - 0.05, 'TRAPPED', 540, 1200, 190, '#ff5a4a'); fin(cv)

def c05(cv, t):
    winter_city(cv, t, 820)
    cv.save(); cam(cv, t, 1.0, 1.15, 540, 1050, 0, 1.6)
    r = random.Random(5)
    for row, (y, s) in enumerate(((960, 0.8), (1070, 0.95), (1200, 1.15))):
        for i in range(9 - row):
            x = 60 + i * (125 + row * 14) + r.uniform(-20, 20)
            man(cv, x, y, s, r.choice((-1, 1)), r.choice((COAT, BROWN, DRESS, '#4f6b52')), r.choice(('ushanka', 'hair')), eyes='wide', mouth='frown', hat_col='#4a3426')
    cv.restore()
    n = 2.5 * e_out(seg(t, wt('two') - 0.1, wt('two') + 0.6))
    txt(cv, f'{n:.1f} MILLION', 540, 420, 180, '#ffd84a'); pop(cv, t, wt('inside') - 0.1, 'STUCK INSIDE', 540, 560, 100); fin(cv)

def c06(cv, t):
    sky(cv, [(0, '#1b1512', 1), (1, '#4a2f28', 1)])
    for x in (80, 860):
        rect(cv, x, 0, 140, 900, '#8c1f1f'); line(cv, x + 40, 0, x + 40, 900, '#5e1414', 14); line(cv, x + 100, 0, x + 100, 900, '#5e1414', 14)
    rect(cv, 290, 300, 500, 380, '#c9b890', 1, 10); circ(cv, 640, 420, 60, '#6f9fc4'); txt(cv, 'LENINGRAD', 480, 560, 60)
    circ(cv, 540, 470, 26, '#c62828')
    ground(cv, 1150, '#2a1d18', 3, 0.4, False)
    cv.save(); cam(cv, t, 1.0, 1.12, 540, 900, 0, 2.0)
    u = seg(t, wt('surrender') - 0.3, wt('surrender'))
    soldier(cv, 170, 1190, 2.4, 1, eyes='open', mouth='grit', brow=0.9)
    rect(cv, 480, 1000, 500, 50, '#5b4030'); rect(cv, 520, 1050, 36, 140, '#5b4030'); rect(cv, 900, 1050, 36, 140, '#5b4030')
    rect(cv, 700, 955, 150, 45, '#f3ede2', 1, 4)
    cv.restore()
    stamp(cv, 'NO SURRENDER WANTED', t, wt('surrender') - 0.1, 210, 92, '#ffffff'); fin(cv)

def c07(cv, t):
    winter_city(cv, t, 1150)
    cv.save(); cam(cv, t, 1.0, 1.18, 540, 850, 9, 1.2)
    u = seg(t, wt('wiped') - 0.1, wt('wiped') + 0.25); v = seg(t, wt('wiped') + 0.2, wt('wiped') + 0.55)
    if u > 0: line(cv, 140, 450, lerp(140, 940, u), lerp(450, 1150, u), '#e02222', 60)
    if v > 0: line(cv, 940, 450, lerp(940, 140, v), lerp(450, 1150, v), '#e02222', 60)
    cv.restore(); pop(cv, t, wt('wiped') - 0.05, 'ERASE IT', 540, 330, 200, '#ffffff'); fin(cv)

def c08(cv, t):
    camp(cv, t); cv.save(); cam(cv, t, 1.12, 1.0, 540, 1000, 0, 2.0)
    fire(cv, t, 540, 1150, 1.3, seed=2)
    soldier(cv, 260, 1190, 1.9, 1, sit_pose(t, 1), mouth='smile', eyes='closed')
    soldier(cv, 830, 1190, 1.9, -1, sit_pose(t, 2), mouth='smile')
    cv.restore(); pop(cv, t, wt('sits') - 0.05, 'THEY JUST WAIT', 540, 320, 130); fin(cv)

def c09(cv, t):
    winter_city(cv, t, 1150)
    cv.save(); cam(cv, t, 1.0, 1.1, 540, 900, 10, 1.2)
    for i in range(3):
        x = -100 + (t - _t0) * 500 + i * 330
        plane(cv, x, 250 + 90 * (i % 2), 0.9)
        u = (t - _t0) * 1.6 - i * 0.15
        if 0 < u < 1:
            oval(cv, x - 16, 300 + 650 * u * u, 30, 60, '#22242a')
    for i, (x, y) in enumerate(((240, 940), (600, 1000), (880, 920))):
        explosion(cv, t, wt('bombs') - 0.15 + 0.18 * i, x, y, 1.3, seed=i)
    cv.restore(); fin(cv)

def c10(cv, t):
    room(cv, t, '#3b4256', '#465070')
    cv.save(); cam(cv, t, 1.0, 1.25, 540, 750, 0, 1.1)
    man(cv, 540, 1800, 4.6, 1, BROWN, 'ushanka', eyes='tired', mouth='frown', brow=-0.5, hollow=1.0)
    cv.restore(); pop(cv, t, wt('starve') - 0.1, 'STARVE', 540, 290, 210, '#ff5a4a'); fin(cv)

def c11(cv, t):
    winter_city(cv, t, 1150, False)
    cv.save(); cam(cv, t, 1.0, 1.1, 400, 1000, 0, 1.8)
    rect(cv, -20, 640, 300, 510, '#7a5a48'); rect(cv, 45, 690, 220, 80, '#f3ede2'); txt(cv, 'BREAD', 155, 752, 64, '#14151a', 1, 0); rect(cv, 90, 920, 130, 230, '#2b1c12')
    for i, x in enumerate((370, 500, 630, 760, 890, 1020)):
        man(cv, x, 1190 + 6 * math.sin(t * 8 + i), 1.35, -1, [COAT, DRESS, BROWN][i % 3], 'ushanka', huddle_pose(t, i), eyes='tired', mouth='frown')
    snow(cv, t, 160)
    cv.restore(); stamp(cv, 'NOVEMBER', t, wt('november') - 0.1, 350, 190, '#ffffff', under='#1f6fd1'); fin(cv)

def c12(cv, t):
    room(cv, t, '#5a4636', '#6b5542')
    cv.save(); cam(cv, t, 1.0, 1.1, 540, 900, 0, 1.8)
    rect(cv, -200, 1030, W + 400, 50, '#7a5638')
    rect(cv, 280, 990, 520, 40, '#aab0b8'); rect(cv, 480, 920, 120, 70, '#8a909b'); circ(cv, 540, 955, 24, '#f3ede2')
    bread(cv, 370, 800, 340, 190)
    cv.restore()
    n = int(125 * e_out(seg(t, wt('125') - 0.05, wt('125') + 0.7)))
    txt(cv, f'{n} g', 540, 470, 320, '#ffd84a'); pop(cv, t, wt('day') - 0.15, 'PER DAY', 540, 610, 120); fin(cv)

def c13(cv, t):
    room(cv, t, '#46382c', '#554434')
    cv.save(); cam(cv, t, 1.0, 1.12, 540, 1000, 0, 1.4)
    man(cv, 250, 1200, 2.0, 1, DRESS, 'hair', hat_col='#4a3426', eyes='wide', mouth='frown', brow=-0.7)
    man(cv, 850, 1200, 1.5, -1, COAT, 'hair', hat_col='#c98a3a', eyes='wide', mouth='open', brow=-0.6)
    rect(cv, 310, 1010, 470, 40, '#7a5638'); rect(cv, 340, 1050, 30, 130, '#5b4030'); rect(cv, 730, 1050, 30, 130, '#5b4030')
    oval(cv, 380, 975, 330, 56, '#e8e4da')
    for k in range(3):
        if t > wt('few') - 0.2 + 0.18 * k:
            bread(cv, 420 + 90 * k, 960, 66, 46)
    cv.restore(); pop(cv, t, wt('thin') - 0.1, 'THAT IS ALL.', 540, 330, 150); fin(cv)

def c14(cv, t):
    sky(cv, [(0, '#122033', 1), (1, '#2c4a68', 1)])
    for k in range(20):
        line(cv, 0, k * 100, W, k * 100, '#3c5f82', 2); line(cv, k * 100, 0, k * 100, H, '#3c5f82', 2)
    cv.save(); cam(cv, t, 1.0, 1.08, 540, 850, 0, 2.4)
    bread(cv, 130, 620, 820, 420)
    u = e_io(seg(t, wt('half') - 0.15, wt('half') + 0.5))
    if u > 0:
        rect(cv, 540, 620, 410 * u, 420, '#c9b48a', 0.93, 6)
        r = random.Random(8)
        for i in range(46):
            x = 555 + r.random() * 370; y = 640 + r.random() * 380
            if x < 540 + 410 * u - 10: line(cv, x, y, x + 24, y + r.uniform(-12, 12), '#7a5a30', 7)
        line(cv, 540, 560, 540, 1100, '#ff5a4a', 12)
    txt(cv, 'FLOUR', 335, 1160, 86); 
    if u > 0.6: txt(cv, 'FILLER', 745, 1160, 86, '#ffd84a')
    cv.restore(); pop(cv, t, wt('half') - 0.1, 'HALF IS FAKE', 540, 420, 160, '#ff5a4a'); fin(cv)

def c15(cv, t):
    sky(cv, [(0, '#9db4d0', 1), (1, '#e3e9f3', 1)]); clouds(cv, t, 300, 0.7)
    for i in range(9):
        x = 50 + i * 125
        for k in range(3):
            poly(cv, [(x - 80 + 14 * k, 930 - 110 * k), (x, 760 - 110 * k), (x + 80 - 14 * k, 930 - 110 * k)], '#2f5a48', 1, 4)
    ground(cv, 940, '#dfe7f2', 4)
    cv.save(); cam(cv, t, 1.0, 1.15, 540, 1000, 0, 1.0)
    rect(cv, 110, 1010, 330, 170, '#8a5a34'); oval(cv, 390, 1010, 100, 170, '#d9b07a'); oval(cv, 415, 1055, 50, 80, '#b98a58')
    k = e_back(seg(t, wt('cellulose') - 0.1, wt('cellulose') + 0.2))
    arrow(cv, [(520, 1090), (640, 1090)], k if k < 1 else 1, '#ffd84a', 36, head=70)
    bread(cv, 700, 1010, 300, 170)
    cv.restore(); pop(cv, t, wt('wood') - 0.2, 'MADE FROM WOOD', 540, 400, 125, '#ffd84a'); fin(cv)

def c16(cv, t):
    winter_city(cv, t, 1150)
    cv.save(); cam(cv, t, 1.2, 1.0, 540, 900, 8, 1.0)
    man(cv, 540 - 60 * seg(t, _t0, _t0 + 1), 1200, 2.3, -1, COAT, 'ushanka', huddle_pose(t, 3), eyes='closed', mouth='grit')
    cv.restore(); snow(cv, t, 500, wind=520, fall=300, k=1.6)
    stamp(cv, 'WINTER', t, _t0 + 0.05, 340, 240, '#ffffff', under='#1f6fd1'); fin(cv)

def c17(cv, t):
    winter_city(cv, t, 1150)
    cv.save(); cam(cv, t, 1.0, 1.08, 540, 800, 4, 1.0)
    rect(cv, 440, 230, 200, 830, '#f3ede2', 0.96, 10); circ(cv, 540, 1060, 140, '#f3ede2'); circ(cv, 540, 1060, 110, '#3b6fd8')
    u = e_io(seg(t, _t0, _t0 + 0.8)); h = lerp(640, 120, u)
    rect(cv, 505, 1000 - h, 70, h + 20, '#3b6fd8', 1, 0)
    for k in range(9):
        line(cv, 450, 320 + 75 * k, 495, 320 + 75 * k, INK, 6)
    cv.restore(); pop(cv, t, wt('forty') - 0.05, '-40', 260, 640, 250, '#8fd0ff'); snow(cv, t, 250, wind=200); fin(cv)

def c18(cv, t):
    room(cv, t, '#2a3350', '#333d5e')
    cv.save(); cam(cv, t, 1.0, 1.12, 540, 900, 3, 1.4)
    # frozen tap with icicle
    rect(cv, -20, 760, 230, 50, '#8a909b'); rect(cv, 170, 760, 50, 100, '#8a909b')
    poly(cv, [(175, 860), (215, 860), (196, 990)], '#cfeaff')
    line(cv, 540, 0, 540, 420, '#14151a', 8); oval(cv, 500, 410, 80, 100, '#6a6f80')
    man(cv, 620, 1190, 2.4, -1, DRESS, 'ushanka', huddle_pose(t, 5), eyes='closed', mouth='grit')
    cv.restore(); pop(cv, t, wt('heat') - 0.1, 'NO HEAT', 540, 270, 150, '#8fd0ff'); pop(cv, t, wt('water') - 0.1, 'NO WATER', 300, 440, 130, '#8fd0ff'); fin(cv)

def chair(cv, x, y, s, rot):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    rect(cv, -50, -110, 18, 110, '#9a6a3a'); rect(cv, -50, -20, 110, 18, '#9a6a3a'); rect(cv, -44, -2, 14, 80, '#9a6a3a'); rect(cv, 40, -2, 14, 80, '#9a6a3a'); rect(cv, -50, -80, 60, 14, '#9a6a3a')
    cv.restore()

def c19(cv, t):
    room(cv, t, '#4a2f24', '#5a3a2c')
    cv.save(); cam(cv, t, 1.0, 1.12, 600, 950, 3, 1.4)
    stove(cv, t, 760, 1170, 1.6)
    man(cv, 300, 1180, 2.2, 1, BROWN, 'ushanka', dict(standing(), arm_f=(1.3, 0.4), arm_b=(0.9, 0.5), lean=0.15), eyes='tired', mouth='grit')
    u = e_in(seg(t, wt('furniture') - 0.4, wt('furniture') + 0.4))
    chair(cv, lerp(430, 750, u), lerp(720, 1010, u) - 180 * math.sin(math.pi * u), 1.4 - 0.7 * u, 200 * u)
    for k in range(4):
        rect(cv, 60 + 14 * k, 1210 - 40 * k if False else 1180 + 14 * k, 130, 30, ['#a52a2a', '#2f5a8a', '#3d6b4a', '#c9973a'][k])
    cv.restore(); pop(cv, t, _t0 + 0.1, 'BURN EVERYTHING', 540, 260, 120, '#ffb347'); fin(cv)

def c20(cv, t):
    room(cv, t, '#3b3a48', '#474656')
    cv.save(); cam(cv, t, 1.05, 1.2, 540, 1050, 0, 1.0)
    oval(cv, 520, 1090, 380, 120, '#8a4a3a'); oval(cv, 560, 1100, 300, 66, '#c9a27a')
    circ(cv, 720, 1135, 40, '#14151a', 0.0, 0)
    cv.drawOval(skia.Rect.MakeXYWH(640, 1105, 140, 46), paint('#d42f2f', stroke=16)); circ(cv, 710, 1158, 16, '#ffd84a')
    man(cv, 290, 1200, 2.3, 1, COAT, 'hair', sit_pose(t, 2), hat_col='#4a3426', eyes='closed', mouth='frown', brow=-0.9)
    cv.restore(); pop(cv, t, _t0 + 0.05, 'PETS TOO', 540, 300, 170, '#ffffff'); fin(cv)

def c21(cv, t):
    room(cv, t, '#4a3b2a', '#5a4935')
    cv.save(); cam(cv, t, 1.0, 1.14, 600, 950, 3, 1.4)
    stove(cv, t, 660, 1180, 1.5)
    pot(cv, t, 660, 895, 1.9, '#7a5a30')
    u = e_io(seg(t, _t0, wt('leather') + 0.45))
    bx, by = lerp(400, 660, u), lerp(520, 640, u) - 80 * math.sin(math.pi * u)
    path = skia.Path(); path.moveTo(bx - 90, by - 60); path.quadTo(bx + 90, by - 20, bx - 20, by + 90)
    cv.drawPath(path, paint(INK, stroke=44)); cv.drawPath(path, paint('#5a3318', stroke=32)); rect(cv, bx - 116, by - 82, 52, 46, '#d9a93c')
    man(cv, 250, 1190, 2.2, 1, BROWN, 'ushanka', eyes='wide', mouth='flat', brow=-0.4)
    cv.restore(); pop(cv, t, wt('leather') - 0.1, 'BELT SOUP', 540, 280, 180, '#ffd84a'); fin(cv)

def wrapped(cv, x, y, s=1.0):
    oval(cv, x - 110 * s, y - 34 * s, 220 * s, 62 * s, '#cfc8b8')
    for k in (-50, 0, 50): line(cv, x + k * s, y - 30 * s, x + (k + 8) * s, y + 24 * s, '#7a6a50', 6)

def c22(cv, t):
    winter_city(cv, t, 1000, False)
    cv.save(); cam(cv, t, 1.0, 1.12, 540, 1100, 0, 2.0)
    for x, y in ((200, 1060), (850, 1090), (130, 1215)):
        wrapped(cv, x, y, 0.9); oval(cv, x - 80, y - 36, 150, 26, '#ffffff', 0.95, 0)
    x = 380 + 110 * seg(t, _t0, _t0 + 2)
    man(cv, x + 250, 1200, 1.8, 1, DRESS, 'ushanka', walk_pose(t * 0.7, 0.5, 0.3), eyes='tired', mouth='frown')
    line(cv, x + 230, 1040, x + 90, 1170, '#4a3426', 7)
    rect(cv, x - 150, 1180, 260, 22, '#7a4b2a'); line(cv, x - 170, 1212, x + 110, 1212, INK, 10); wrapped(cv, x - 20, 1158)
    snow(cv, t, 220)
    cv.restore(); pop(cv, t, wt('worst') - 0.1, 'THE WORST PART', 540, 330, 130); fin(cv)

def c23(cv, t):
    sky(cv, [(0, '#05070f', 1), (1, '#1d2540', 1)]); stars(cv, t, 40, 700, 20)
    city(cv, t, 1150, '#1b2238', 13, True, True)
    ground(cv, 1150, '#2b3352', 9)
    r = random.Random(14)
    for i in range(48):
        x = 70 + (i % 8) * 134; y = 1190 + (i // 8) * 0 + (i // 8) * 105
        t0 = _t0 + 0.028 * i
        a = seg(t, t0, t0 + 0.2)
        rect(cv, x - 16, y - 30, 32, 46, '#f3ede2', a, 0)
        poly(cv, [(x, y - 62), (x + 12, y - 40), (x, y - 30), (x - 12, y - 40)], '#ffb347', a * (0.8 + 0.2 * math.sin(t * 9 + i)), 0)
    pop(cv, t, wt('thousands') - 0.1, 'THOUSANDS', 540, 480, 210, '#ffffff'); pop(cv, t, wt('every') - 0.15, 'EVERY DAY', 540, 660, 150, '#ff5a4a'); fin(cv)

def police(cv, x, gy, s, face=1, pose=None, **kw):
    return man(cv, x, gy, s, face, '#2f4a6b', 'sov', pose, **kw)

def alley(cv, t):
    sky(cv, [(0, '#07090f', 1), (1, '#232838', 1)]); stars(cv, t, 20, 300, 30)
    for x, w, h in ((-60, 380, 900), (760, 400, 980)):
        rect(cv, x, 1150 - h, w, h, '#2e2a33')
        for k in range(20):
            for j in range(4):
                rect(cv, x + 20 + j * 92 + (k % 2) * 30, 1150 - h + 30 + k * 44, 60, 24, '#383340', 1, 2)
    rect(cv, 420, 600, 240, 550, '#14101a'); rect(cv, 470, 700, 140, 90, '#5a4a20')
    ground(cv, 1150, '#2b2a33', 15)

def c24(cv, t):
    alley(cv, t); cv.save(); cam(cv, t, 1.0, 1.18, 540, 900, 4, 1.8)
    man(cv, 790, 1180, 2.1, -1, '#2a2a30', 'hair', huddle_pose(t, 4), hat_col='#14151a', eyes='wide', mouth='grit', brow=0.8)
    poly(cv, [(330, 900), (1000, 820), (1000, 1250)], '#fff3c8', 0.2, 0)
    police(cv, 230, 1190, 2.2, 1, eyes='open', mouth='flat', brow=0.8)
    circ(cv, 330, 900, 22, '#fff3c8')
    cv.restore(); pop(cv, t, wt('darker') - 0.1, 'IT GETS DARKER', 540, 250, 130, '#ff5a4a'); fin(cv)

def c25(cv, t):
    sky(cv, [(0, '#1a1a22', 1), (1, '#3a3a46', 1)])
    for j in range(12):
        for i in range(7):
            rect(cv, i * 170 - 60 + (j % 2) * 85, j * 100, 160, 90, '#45434f', 1, 4)
    ground(cv, 1150, '#26242c', 16)
    cv.save(); cam(cv, t, 1.12, 1.0, 540, 900, 3, 1.6)
    for i, x in enumerate((230, 540, 850)):
        man(cv, x, 1180, 1.9, (-1) ** i, '#4a4a52', 'hair', huddle_pose(t, i), hat_col='#2b1c12', eyes='tired', mouth='frown')
    drop = e_out(seg(t, _t0, _t0 + 0.3))
    for x in range(30, W, 120):
        rect(cv, x, -1200 + 1200 * drop + 300, 26, 900, '#8a909b', 1, 4)
    cv.restore()
    n = int(round(2000 * e_out(seg(t, wt('arrested') - 0.3, wt('arrested') + 0.5)), -1))
    txt(cv, f'{n:,}', 540, 420, 260, '#ffd84a'); txt(cv, 'ARRESTED', 540, 600, 130); fin(cv)

def girl(cv, x, gy, s, face=1, **kw):
    return man(cv, x, gy, s, face, DRESS, 'hair', sit_pose(0.0, 1), hat_col='#b5652f', **kw)

def desk(cv, t, x=560, y=1030):
    rect(cv, x - 80, y, 520, 40, '#7a5638'); rect(cv, x - 50, y + 40, 30, 130, '#5b4030'); rect(cv, x + 380, y + 40, 30, 130, '#5b4030')
    rect(cv, x + 280, y - 90, 26, 90, '#f3ede2'); circ(cv, x + 293, y - 120, 90, '#ffb347', 0.18, 0)
    poly(cv, [(x + 293, y - 140), (x + 308, y - 108), (x + 293, y - 92), (x + 278, y - 108)], '#ffb347', 1, 3)

def c26(cv, t):
    room(cv, t, '#3a2c30', '#473639')
    cv.save(); cam(cv, t, 1.0, 1.14, 540, 950, 0, 2.6)
    girl(cv, 370, 1180, 2.4, 1, eyes='open', mouth='flat')
    desk(cv, t, 560, 1040); poly(cv, [(540, 1035), (680, 1020), (720, 1045), (575, 1060)], '#f3ede2')
    cv.restore(); pop(cv, t, wt('tanya') - 0.1, 'TANYA, 12', 540, 300, 170, '#ffd84a'); fin(cv)

def page(cv):
    sky(cv, [(0, '#2a1d16', 1), (1, '#4a3424', 1)])
    for k in range(14):
        line(cv, 0, k * 140, W, k * 140 + 30, '#3a281b', 8)
    cv.drawCircle(940, 180, 420, paint(shader=radial(940, 180, 430, [(0, '#ffb347', 0.35), (1, '#ffb347', 0)])))
    rect(cv, 140, 420, 800, 800, '#efe6cc', 1, 8)
    for k in range(10):
        line(cv, 190, 520 + k * 72, 890, 520 + k * 72, '#b9ac8a', 3)
    line(cv, 250, 430, 250, 1210, '#c46a6a', 4)

def c27(cv, t):
    cv.save(); cam(cv, t, 1.0, 1.1, 540, 800, 0, 2.0); page(cv)
    for i, (name, when) in enumerate((('ZHENYA', 'DEC 1941'), ('GRANDMA', 'JAN 1942'), ('LEKA', 'MAR 1942'), ('UNCLE VASYA', 'APR 1942'), ('UNCLE LESHA', 'MAY 1942'), ('MAMA', 'MAY 1942'))):
        a = seg(t, _t0 + 0.24 * i, _t0 + 0.24 * i + 0.15)
        draw_text(cv, name, 290, 585 + i * 100, TF_TITLE, 66, '#2b2420', a, align='left')
        draw_text(cv, when, 640, 585 + i * 100, TF_TITLE, 52, '#8a2a24', a, align='left')
    cv.restore(); pop(cv, t, wt('every') - 0.1 if False else _t0 + 0.1, 'EVERY DEATH', 540, 290, 140); fin(cv)

def c28(cv, t):
    cv.save(); cam(cv, t, 1.0, 1.2, 540, 820, 0, 2.2); page(cv)
    for i, (s, tt_) in enumerate((('ONLY', wt('only') - 0.05), ('TANYA', wt('tanya', 1) - 0.05), ('IS LEFT', wt('is') - 0.05))):
        a = seg(t, tt_, tt_ + 0.2)
        draw_text(cv, s, 540, 690 + i * 200, TF_TITLE, 190, '#2b2420', a)
    cv.restore(); fin(cv)

def c29(cv, t):
    cv.save(); cam(cv, t, 1.0, 1.08, 540, 850, 0, 1.8)
    sky(cv, [(0, '#c9b890', 1), (1, '#a8946c', 1)])
    poly(cv, [(180, 300), (520, 210), (900, 330), (960, 760), (800, 1150), (420, 1230), (160, 900)], '#cfe4f7')
    r = random.Random(17)
    for i in range(24):
        x = 300 + r.random() * 500; y = 400 + r.random() * 700
        line(cv, x, y, x + r.uniform(-60, 60), y + r.uniform(10, 40), '#9bbfe0', 5)
    for i in range(30):
        rect(cv, 30 + r.random() * 190, 990 + r.random() * 200, 34, 28, '#5b4636', 1, 3)
    pts = catmull([(900, 340), (700, 560), (560, 760), (380, 940), (200, 1040)])
    arrow(cv, pts, e_io(seg(t, _t0, _t0 + 1.2)), '#d42f2f', 26, head=60)
    txt(cv, 'LENINGRAD', 230, 1205, 70); txt(cv, 'FOOD', 870, 440, 90, '#ffd84a'); txt(cv, 'FROZEN LAKE', 560, 650, 80, '#1c3a5e', 1, 0)
    cv.restore(); pop(cv, t, _t0 + 0.1, 'ONE WAY IN', 540, 150, 120); fin(cv)

def c30(cv, t):
    lake(cv, t); cv.save(); cam(cv, t, 1.0, 1.08, 540, 1100, 6, 1.2)
    u = (t - _t0)
    truck(cv, t, 180 + 420 * u, 1190, 1.5); truck(cv, t + 1, -300 + 420 * u, 1210, 1.3); truck(cv, t + 2, 700 + 300 * u, 1040, 0.8)
    cv.restore(); snow(cv, t, 180, wind=-200); pop(cv, t, wt('race') - 0.1, 'THE ICE ROAD', 540, 330, 150, '#ffd84a'); fin(cv)

def c31(cv, t):
    lake(cv, t, '#2a1520'); cv.save(); cam(cv, t, 1.0, 1.12, 540, 1000, 14, 1.4)
    hole = wt('attack') - 0.1
    k = e_out(seg(t, hole, hole + 0.4))
    if k > 0:
        oval(cv, 760 - 190 * k, 1190 - 55 * k, 380 * k, 110 * k, '#1c3a5e')
    sink = e_in(seg(t, hole + 0.1, hole + 1.0))
    truck(cv, t, 760, 1190 + 70 * sink, 1.15, -28 * sink)
    truck(cv, t, 120 + 260 * (t - _t0), 1220, 1.2)
    for i in range(2):
        px = 1200 - (t - _t0) * 520 + i * 330
        plane(cv, px, 420 + 130 * i, 1.0, -1)
    explosion(cv, t, hole, 760, 1140, 1.2, seed=7)
    explosion(cv, t, hole - 0.6, 300, 1050, 0.8, seed=8)
    cv.restore(); fin(cv)

def shelves(cv, t):
    sky(cv, [(0, '#2a241c', 1), (1, '#4a3f30', 1)])
    cols = ('#e8c14a', '#c9772f', '#8a5a2a', '#d9d2a0', '#7aa05a', '#b33a3a')
    for j in range(4):
        y = 420 + j * 190
        for i in range(8):
            x = 25 + i * 132
            rect(cv, x, y - 130, 100, 130, '#cfe0e4', 0.55, 4)
            rr = random.Random(i * 10 + j)
            for k in range(22):
                circ(cv, x + 14 + rr.random() * 72, y - 70 + rr.random() * 58, 9, cols[(i + j) % 6], 1, 0)
            rect(cv, x + 8, y - 152, 84, 24, '#6b5a48', 1, 3)
        rect(cv, -20, y, W + 40, 24, '#6b4a2a')
    rect(cv, -200, 1160, W + 400, 900, '#3a3026', 1, 0)
    for k in range(1, 9): line(cv, 0, 1160 + k * k * 10, W, 1160 + k * k * 10, '#000000', 4, 0.3)

def c32(cv, t):
    shelves(cv, t); cv.save(); cam(cv, t, 1.0, 1.14, 540, 900, 0, 2.6)
    man(cv, 300, 1200, 2.2, 1, '#e8e8e2', None, eyes='tired', mouth='flat')
    man(cv, 790, 1200, 2.2, -1, '#e8e8e2', 'hair', hat_col='#8a8a8a', eyes='tired', mouth='frown', brow=-0.5)
    rect(cv, 440, 1090, 200, 130, '#b58a58'); 
    for k in range(5): oval(cv, 450 + k * 36, 1065 - 12 * (k % 2), 48, 40, '#c9a06a', 1, 4)
    cv.restore(); pop(cv, t, wt('seeds') - 0.2, 'SEED SCIENTISTS', 540, 200, 120); fin(cv)

def c33(cv, t):
    shelves(cv, t); cv.save(); cam(cv, t, 1.05, 1.22, 540, 1000, 0, 2.0)
    f = Fig(350, 1200 - 122 * 2.4, 2.4, 1, uniform='#e8e8e2', helmet='hair', hat_col='#8a8a8a', eyes='closed', mouth='flat', pose=dict(sit_pose(0, 1), lean=0.9, head=0.5))
    f.draw(cv)
    rect(cv, 420, 1040, 560, 40, '#7a5638'); rect(cv, 900, 1080, 30, 130, '#5b4030')
    rect(cv, 720, 970, 130, 70, '#d9b07a'); txt(cv, 'SEEDS', 785, 1022, 44, '#14151a', 1, 0)
    cv.restore(); pop(cv, t, wt('rather') - 0.15, 'NEVER ATE THEM', 540, 300, 130, '#ffd84a'); fin(cv)

def stage(cv, t):
    sky(cv, [(0, '#1a0f14', 1), (1, '#3a2028', 1)])
    for x in range(-20, W + 40, 90):
        poly(cv, [(x, 0), (x + 70, 0), (x + 90 + 8 * math.sin(t + x), 620), (x + 20, 620)], '#7a1c24', 1, 3)
    for x in (260, 540, 820):
        line(cv, x, 0, x, 160, '#14151a', 6); circ(cv, x, 190, 34, '#ffd36b'); circ(cv, x, 190, 110, '#ffd36b', 0.15, 0)
    rect(cv, -200, 1150, W + 400, 900, '#5a3a24', 1, 0); line(cv, 0, 1150, W, 1150, INK, 6)
    for k in range(1, 9): line(cv, 0, 1150 + k * k * 10, W, 1150 + k * k * 10, '#000000', 4, 0.3)

def note(cv, x, y, s, col='#ffd84a'):
    oval(cv, x - 22 * s, y, 34 * s, 26 * s, col, 1, 4); line(cv, x + 10 * s, y + 12 * s, x + 10 * s, y - 70 * s, col, 8 * s); line(cv, x + 10 * s, y - 70 * s, x + 40 * s, y - 45 * s, col, 10 * s)

def c34(cv, t):
    stage(cv, t); cv.save(); cam(cv, t, 1.0, 1.12, 540, 950, 0, 2.0)
    for i, x in enumerate((180, 430, 690)):
        f = man(cv, x, 1000, 1.4, 1, '#26262e', 'hair', sit_pose(t, i), hat_col='#4a3426', eyes='closed', hollow=1.0)
        oval(cv, x + 20, 870, 70, 110, '#a8642a'); line(cv, x + 55, 870, x + 75, 780, '#5a3318', 14)
        line(cv, x - 10, 920 + 26 * math.sin(t * 9 + i), x + 120, 880 - 26 * math.sin(t * 9 + i), '#f3ede2', 6)
    man(cv, 850, 1220, 2.1, -1, '#14151a', 'hair', dict(standing(), arm_f=(2.0 + 0.3 * math.sin(t * 7), 0.3), arm_b=(1.2, 0.5)), hat_col='#8a8a8a', eyes='closed', mouth='open', hollow=1.0)
    for k in range(6):
        u = (t * 0.7 + k / 6) % 1
        note(cv, 160 + k * 150, 760 - 330 * u, 0.9)
    cv.restore(); pop(cv, t, _t0 + 0.1, 'STARVING ORCHESTRA', 540, 300, 112); fin(cv)

def speaker(cv, t, x, y, face=1):
    line(cv, x, y, x, y + 560, '#4a3426', 26)
    cv.save(); cv.translate(x, y); cv.scale(face, 1)
    poly(cv, [(0, -34), (170, -120), (170, 120), (0, 34)], '#8a909b'); oval(cv, 145, -120, 56, 240, '#44474f')
    for k in range(4):
        u = (t * 1.8 + k / 4) % 1
        path = skia.Path(); path.addArc(skia.Rect.MakeXYWH(160 - 40 - 300 * u, -60 - 260 * u, 80 + 600 * u, 120 + 520 * u), -35, 70)
        cv.drawPath(path, paint('#ffd84a', 1 - u, stroke=14))
    cv.restore()

def c35(cv, t):
    winter_city(cv, t, 1150); cv.save(); cam(cv, t, 1.0, 1.1, 300, 700, 7, 2.0)
    speaker(cv, t, 180, 640, 1)
    for k in range(5):
        u = (t * 0.6 + k / 5) % 1
        note(cv, 420 + 620 * u, 520 + 90 * (k % 3) + 40 * math.sin(t * 4 + k), 1.3)
    cv.restore(); pop(cv, t, wt('loudspeakers') - 0.1, 'MAX VOLUME', 540, 300, 160, '#ffd84a'); fin(cv)

def c36(cv, t):
    camp(cv, t); cv.save(); cam(cv, t, 1.0, 1.14, 540, 1000, 3, 1.6)
    for i, x in enumerate((230, 540, 850)):
        soldier(cv, x, 1200, 2.0, -1, eyes='wide', mouth='open', brow=-0.8)
    for k in range(4):
        note(cv, 1000 - ((t * 260 + k * 260) % 1100), 700 - 60 * (k % 2), 1.2)
    cv.restore(); pop(cv, t, _t0 + 0.15, '"STILL ALIVE?!"', 540, 360, 140); fin(cv)

def fireworks(cv, t, t0):
    for i, (x, y, col) in enumerate(((240, 380, '#ff5a4a'), (800, 300, '#ffd84a'), (540, 560, '#6fd0ff'), (900, 640, '#7ce07c'), (160, 700, '#ffffff'))):
        u = ((t - t0) * 0.9 - i * 0.17)
        if u <= 0: continue
        u %= 1
        for k in range(18):
            a = k / 18 * 6.283
            r = 40 + 240 * e_out(u)
            line(cv, x + math.cos(a) * r * 0.7, y + math.sin(a) * r * 0.7 + 80 * u * u, x + math.cos(a) * r, y + math.sin(a) * r + 80 * u * u, col, 9, 1 - u)

def c37(cv, t):
    winter_city(cv, t, 1100); fireworks(cv, t, _t0 - 0.2)
    cv.save(); cam(cv, t, 1.0, 1.1, 540, 1100, 4, 2.0)
    for i, x in enumerate((150, 370, 620, 880)):
        hop = 40 * abs(math.sin(t * 7 + i))
        man(cv, x, 1210 - hop, 1.7, 1 if i < 2 else -1, [COAT, DRESS, BROWN, '#8a7d4f'][i], 'ushanka' if i != 3 else 'sov', dict(standing(), arm_f=(2.3 + 0.2 * math.sin(t * 9 + i), 0.2), arm_b=(-2.3, -0.2)), eyes='closed', mouth='smile')
    cv.restore(); stamp(cv, 'JANUARY 1944', t, wt('1944') - 0.3, 270, 150, '#ffffff', under='#1f9d55'); fin(cv)

def c38(cv, t):
    sky(cv, [(0, '#101a36', 1), (1, '#3b4f80', 1)]); stars(cv, t, 60, 500, 40)
    for j in range(5):
        for i in range(8):
            x = 110 + i * 110; y = 640 + j * 110
            rect(cv, x, y, 90, 90, '#f3ede2', 1, 4); rect(cv, x, y, 90, 22, '#d42f2f', 1, 3)
            if t > _t0 + 0.03 * (j * 8 + i):
                line(cv, x + 16, y + 34, x + 74, y + 80, INK, 9); line(cv, x + 74, y + 34, x + 16, y + 80, INK, 9)
    city(cv, t, 1500, '#202a48', 21, True, False, 0.7); ground(cv, 1500, '#dfe7f2', 22)
    n = int(872 * e_out(seg(t, wt('872') - 0.05, wt('872') + 0.9)))
    txt(cv, f'{n} DAYS', 540, 450, 230, '#ffd84a'); fin(cv)

def c39(cv, t):
    sky(cv, [(0, '#05060c', 1), (1, '#171c30', 1)]); stars(cv, t, 40, 600, 41)
    city(cv, t, 1000, '#141a2c', 23, False, True)
    ground(cv, 1000, '#232a44', 24, 0.3, False)
    cv.save(); cam(cv, t, 1.0, 1.1, 540, 1200, 0, 2.0)
    for j in range(7):
        s = 0.5 + j * 0.18
        for i in range(11):
            x = 40 + i * 100 + (j % 2) * 50; y = 1040 + j * 120
            rect(cv, x - 10 * s, y - 24 * s, 20 * s, 34 * s, '#f3ede2', 1, 0)
            circ(cv, x, y - 40 * s, 30 * s, '#ffb347', 0.18, 0)
            poly(cv, [(x, y - 56 * s), (x + 9 * s, y - 36 * s), (x, y - 26 * s), (x - 9 * s, y - 36 * s)], '#ffb347', 0.85 + 0.15 * math.sin(t * 9 + i + j), 0)
    cv.restore()
    n = int(round(800000 * e_out(seg(t, wt('800,000') - 0.05, wt('800,000') + 0.8)), -3))
    txt(cv, f'{n:,}+', 540, 440, 220, '#ffffff'); txt(cv, 'PEOPLE DIED', 540, 600, 120, '#ff5a4a'); fin(cv)

def day_city(cv, t):
    sky(cv, [(0, '#4a90d9', 1), (1, '#bfe0f5', 1)]); circ(cv, 880, 260, 80, '#ffe680', 1, 0); clouds(cv, t, 330, 0.85)
    city(cv, t, 920, '#d9a56b', 31, True, True)
    city(cv, t, 1080, '#c4785a', 33, True, False, 0.6)
    rect(cv, -200, 1080, W + 400, 140, '#3f7fb5', 1, 0)
    for k in range(10):
        x = (k * 140 + t * 40) % 1200 - 60; line(cv, x, 1120 + 30 * (k % 3), x + 60, 1120 + 30 * (k % 3), '#ffffff', 5, 0.7)
    ground(cv, 1210, '#8a8f99', 34)

def c40(cv, t):
    day_city(cv, t); cv.save(); cam(cv, t, 1.18, 1.0, 540, 800, 0, 1.8)
    for i, x in enumerate((180, 420, 800)):
        man(cv, x + 60 * seg(t, _t0, _t0 + 2), 1250, 1.2, 1, [DRESS, '#3d8a5a', '#2f5a8a'][i], 'hair', walk_pose(t * 1.4 + i * 0.3, 0.8), hat_col='#4a3426', mouth='smile')
    cv.restore(); pop(cv, t, wt('still') - 0.1, 'STILL STANDING', 540, 330, 150); fin(cv)

def c41(cv, t):
    day_city(cv, t); fireworks(cv, t, _t0 - 0.2)
    cv.save(); cam(cv, t, 1.0, 1.15, 540, 700, 0, 1.6); cv.restore()
    stamp(cv, 'SAINT PETERSBURG', t, wt('saint') - 0.1, 620, 140, '#ffd84a'); fin(cv)

def cEnd(cv, t):
    winter_city(cv, t, 1150); snow(cv, t, 200)
    u = seg(t, TEND, TEND + 0.3)
    txt(cv, 'THE SIEGE OF', 540, 370, 120, '#f3ede2', u, 12); txt(cv, 'LENINGRAD', 540, 540, 180, '#f3ede2', u, 12)
    txt(cv, '1941 - 1944', 540, 650, 90, '#ffd84a', u)
    txt(cv, 'WOULD YOU HAVE MADE IT?', 540, 1400, 76, '#ffffff', u); fin(cv)

_S = [
    (0.0, c01), (wt('wallpaper') - 0.3, c02), (ls(1) - 0.05, c03), (wt('trapped') - 0.1, c04), (wt('inside') - 0.5, c05),
    (ls(2) - 0.05, c06), (wt('city', 1) - 0.1, c07), (ls(3) - 0.05, c08), (wt('drops') - 0.08, c09), (wt('starve') - 0.4, c10),
    (ls(4) - 0.05, c11), (wt('125') - 0.1, c12), (wt('which') - 0.05, c13), (ls(5) - 0.05, c14), (wt('cellulose') - 0.15, c15),
    (ls(6) - 0.05, c16), (wt('forty') - 0.4, c17), (wt('heat') - 0.2, c18), (ls(7) - 0.05, c19), (wt('eat') - 0.08, c20),
    (wt('leather') - 0.08, c21), (ls(8) - 0.05, c22), (wt('thousands') - 0.15, c23), (ls(9) - 0.05, c24), (wt('arrested') - 0.4, c25),
    (ls(10) - 0.05, c26), (wt('writes') - 0.05, c27), (wt('last') - 0.1, c28), (ls(11) - 0.05, c29), (wt('food') - 0.1, c30),
    (wt('while') - 0.05, c31), (ls(12) - 0.05, c32), (wt('some') - 0.1, c33), (ls(13) - 0.05, c34), (wt('blasts') - 0.08, c35),
    (wt('right') - 0.08, c36), (ls(14) - 0.05, c37), (wt('after') - 0.05, c38), (wt('about', 2) - 0.08, c39), (ls(15) - 0.05, c40),
    (wt('we') - 0.08, c41), (TEND, cEnd),
]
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
    if not any(s <= t < e for s, e in NO_CAPTIONS):
        captions(cv, t, TM['lines'])
