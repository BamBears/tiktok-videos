"""Episode 6: The Demon Core, Los Alamos 1945-46 (~81 s)."""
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


COAT = '#dfe6ee'       # lab coat
WALL = '#27344a'
WALL2 = '#1b2536'
FLOOR = '#3a3f4a'
TABLE = '#6b4a33'
BLUE = '#6fb6ff'
METAL = '#b8bec8'
TEND = 79.75           # end card


# ------------------------------------------------------------------ helpers
def push(cv, t, a, b, z0, z1, cx=W / 2, cy=H / 2, sh=0.0):
    u = e_io(seg(t, a, b))
    z = lerp(z0, z1, u)
    cv.translate(cx + sh * wobble(t, 3, 9), cy + sh * wobble(t, 9, 9))
    cv.scale(z, z)
    cv.translate(-cx, -cy)


def lab(cv, night=False, floor_y=1180):
    top = '#141c2b' if night else WALL
    bot = '#22304a' if night else '#34465f'
    sky(cv, [(0, top, 1), (1, bot, 1)])
    # wall panels
    for i in range(7):
        cv.drawLine(i * 180, 0, i * 180, floor_y, paint('#000000', 0.15, stroke=4))
    cv.drawRect(skia.Rect.MakeXYWH(0, floor_y, W, H - floor_y), paint(FLOOR))
    cv.drawLine(0, floor_y, W, floor_y, paint(INK, 1, stroke=6))
    for i in range(-4, 12):
        cv.drawLine(540 + (i - 4) * 90, floor_y, 540 + (i - 4) * 260, H, paint('#000000', 0.18, stroke=3))


def table(cv, x, y, w=520):
    cv.drawRect(skia.Rect.MakeXYWH(x - w / 2, y, w, 34), paint(TABLE))
    cv.drawRect(skia.Rect.MakeXYWH(x - w / 2, y, w, 34), paint(INK, 1, stroke=5))
    for lx in (x - w / 2 + 30, x + w / 2 - 54):
        cv.drawRect(skia.Rect.MakeXYWH(lx, y + 34, 24, 240), paint(shade(TABLE, 0.25)))
        cv.drawRect(skia.Rect.MakeXYWH(lx, y + 34, 24, 240), paint(INK, 1, stroke=4))


def core(cv, x, y, r, t=0.0, glow=0.0, evil=0.0, a=1.0):
    if glow > 0:
        cv.drawCircle(x, y, r * (2.2 + 0.3 * math.sin(t * 9)), paint(shader=radial(x, y, r * 2.6, [(0, BLUE, 0.6 * glow), (1, BLUE, 0)])))
    cv.drawCircle(x, y, r + 5, paint(INK, a))
    cv.drawCircle(x, y, r, paint(shader=radial(x - r * 0.35, y - r * 0.4, r * 1.6,
                                                [(0, '#ffffff', a), (0.25, '#d5dae2', a), (0.7, '#8b93a1', a), (1, '#4c5260', a)])))
    cv.drawOval(skia.Rect.MakeXYWH(x - r * 0.55, y - r * 0.7, r * 0.45, r * 0.3), paint('#ffffff', 0.8 * a))
    if evil > 0:
        e = evil
        for sg in (-1, 1):
            hp = skia.Path()
            hp.moveTo(x + sg * r * 0.35, y - r * 0.85); hp.quadTo(x + sg * r * 0.75, y - r * 1.5, x + sg * r * 0.85, y - r * 1.65)
            hp.quadTo(x + sg * r * 0.8, y - r * 1.15, x + sg * r * 0.7, y - r * 0.65); hp.close()
            cv.drawPath(hp, paint('#c62828', e)); cv.drawPath(hp, paint(INK, e, stroke=5))
            ex, ey = x + sg * r * 0.32, y - r * 0.05
            cv.drawCircle(ex, ey, r * 0.13, paint('#ff3b30', e))
            cv.drawLine(ex - sg * r * 0.25, ey - r * 0.3, ex + sg * r * 0.05, ey - r * 0.15, paint(INK, e, stroke=r * 0.08))
        m = skia.Path(); m.moveTo(x - r * 0.4, y + r * 0.35); m.quadTo(x, y + r * 0.6, x + r * 0.4, y + r * 0.35)
        cv.drawPath(m, paint(INK, e, stroke=r * 0.08))


def blue_flash(cv, t, t0, dur=0.9, k=1.0):
    dt = t - t0
    if dt < 0 or dt > dur:
        return
    u = dt / dur
    a = (1 - u) ** 1.5 * k
    cv.drawRect(skia.Rect.MakeWH(W, H), paint('#9fd0ff', 0.85 * a))
    cv.drawRect(skia.Rect.MakeWH(W, H), paint('#ffffff', 0.6 * a * (1 - u)))


def rays(cv, t, x, y, n=22, a=0.6, seed=1, length=900):
    r = random.Random(seed)
    for i in range(n):
        ang = r.random() * 6.283
        ph = (t * (1.2 + r.random()) + r.random()) % 1
        d0 = 40 + ph * length
        x0, y0 = x + math.cos(ang) * d0, y + math.sin(ang) * d0
        x1, y1 = x + math.cos(ang) * (d0 + 70), y + math.sin(ang) * (d0 + 70)
        cv.drawLine(x0, y0, x1, y1, paint(BLUE, a * (1 - ph), stroke=6))


def sci(x, y, s, face=1, pose=None, eyes='open', mouth='flat', brow=0.0, col=COAT, look=0.0, hollow=0.0):
    return Fig(x, y, s, face, uniform=col, helmet='hair', eyes=eyes, mouth=mouth, brow=brow, pose=pose or standing(),
               look=look, hollow=hollow, hat_col='#3b2a1e')


def grave(cv, x, y, name, sub, u, w=380):
    if u <= 0:
        return
    yy = y + (1 - e_back(u)) * 260
    h = 420
    p = skia.Path()
    p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2, yy - h, w, h + 40), w / 2, w / 2))
    cv.drawRect(skia.Rect.MakeXYWH(x - w / 2, yy - h + w / 2, w, h - w / 2 + 40), paint('#8f949c'))
    cv.drawCircle(x, yy - h + w / 2, w / 2, paint('#8f949c'))
    cv.drawRect(skia.Rect.MakeXYWH(x - w / 2, yy - h + w / 2, w, h - w / 2 + 40), paint(INK, 1, stroke=6))
    cv.drawRect(skia.Rect.MakeXYWH(x - w / 2 + 3, yy - h + w / 2 - 6, w - 6, 14), paint('#8f949c'))
    arc = skia.Path(); arc.addArc(skia.Rect.MakeXYWH(x - w / 2, yy - h, w, w), 180, 180)
    cv.drawPath(arc, paint(INK, 1, stroke=6))
    draw_text(cv, 'R.I.P.', x, yy - h + 140, TF_TITLE, 70, '#e8e8e8', 1, stroke=6)
    draw_text(cv, name, x, yy - h + 250, TF_TITLE, 52 if len(name) < 12 else 44, '#f3ede2', 1, stroke=6)
    draw_text(cv, sub, x, yy - h + 330, TF_TITLE, 56, '#ffd84a', 1, stroke=6)


def calendar(cv, t, t0, t1, n, x=540, y=760):
    u = seg(t, t0, t1)
    day = 1 + int(round(e_io(u) * (n - 1)))
    cv.drawRect(skia.Rect.MakeXYWH(x - 230, y - 240, 460, 480), paint('#f5f1e8'))
    cv.drawRect(skia.Rect.MakeXYWH(x - 230, y - 240, 460, 120), paint('#c62828'))
    cv.drawRect(skia.Rect.MakeXYWH(x - 230, y - 240, 460, 480), paint(INK, 1, stroke=7))
    draw_text(cv, 'DAY', x, y - 155, TF_TITLE, 70, '#ffffff', 1)
    draw_text(cv, str(day), x, y + 150, TF_TITLE, 260, INK, 1)
    # flying pages
    fr = (t - t0) * 14
    if u < 1:
        k = fr % 1
        cv.save(); cv.translate(x + k * 500, y - 60 - k * 400); cv.rotate(k * 70)
        cv.drawRect(skia.Rect.MakeXYWH(-200, -120, 400, 300), paint('#f5f1e8', 1 - k))
        cv.drawRect(skia.Rect.MakeXYWH(-200, -120, 400, 300), paint(INK, 1 - k, stroke=5))
        cv.restore()


def brick(cv, x, y, w=150, h=80, rot=0.0, a=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), paint('#5b6068', a))
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h * 0.3), paint('#7c828b', a))
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), paint(INK, a, stroke=5))
    cv.restore()


def shell(cv, x, y, r, lift, top=True, bottom=True, tilt=0.0):
    """Beryllium half-shells around a core at (x, y). lift = gap of the top shell in px."""
    R = r * 1.9
    if bottom:
        p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(x - R, y - R, 2 * R, 2 * R), 0, 180); p.close()
        cv.drawPath(p, paint('#9aa3ad')); cv.drawPath(p, paint(INK, 1, stroke=6))
        cv.drawRect(skia.Rect.MakeXYWH(x - R * 0.6, y + R - 10, R * 1.2, 40), paint('#4d535c'))
    if top:
        cv.save(); cv.translate(x, y - lift); cv.rotate(tilt)
        p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(-R, -R, 2 * R, 2 * R), 180, 180); p.close()
        cv.drawPath(p, paint('#aab3bd')); cv.drawPath(p, paint(INK, 1, stroke=6))
        cv.drawOval(skia.Rect.MakeXYWH(-R * 0.6, -R * 0.85, R * 0.5, R * 0.25), paint('#ffffff', 0.5))
        cv.drawRect(skia.Rect.MakeXYWH(-14, -R - 40, 28, 44), paint('#4d535c'))
        cv.drawRect(skia.Rect.MakeXYWH(-14, -R - 40, 28, 44), paint(INK, 1, stroke=4))
        cv.restore()


def screwdriver(cv, x, y, ang=0.0, s=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(math.degrees(ang)); cv.scale(s, s)
    cv.drawRect(skia.Rect.MakeXYWH(0, -6, 150, 12), paint('#c9ced2'))
    cv.drawRect(skia.Rect.MakeXYWH(0, -6, 150, 12), paint(INK, 1, stroke=3))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(150, -20, 150, 40), 16, 16)
    cv.drawRRect(rr, paint('#e2b23a')); cv.drawRRect(rr, paint(INK, 1, stroke=4))
    for i in range(4):
        cv.drawLine(170 + i * 30, -12, 170 + i * 30, 12, paint(INK, 0.4, stroke=3))
    cv.restore()


def date_card(cv, t, t0, big, small, night):
    sky(cv, [(0, '#0e1420' if night else '#3e7cc0', 1), (1, '#25324a' if night else '#f0d9a6', 1)])
    # mesa silhouettes
    p = skia.Path(); p.moveTo(0, 1180)
    for x, y in [(0, 1000), (160, 980), (240, 900), (520, 890), (600, 960), (820, 950), (900, 870), (1080, 880), (1080, 1180)]:
        p.lineTo(x, y)
    p.close(); cv.drawPath(p, paint('#1a1f2a' if night else '#b0623e'))
    cv.drawRect(skia.Rect.MakeXYWH(0, 1180, W, H), paint('#141821' if night else '#c98a58'))
    if night:
        cv.drawCircle(820, 330, 70, paint('#f3ede2'))
        cv.drawCircle(850, 310, 66, paint('#0e1420'))
        r = random.Random(4)
        for i in range(40):
            cv.drawCircle(r.random() * W, r.random() * 700, 2 + r.random() * 2, paint('#ffffff', 0.4 + 0.4 * math.sin(t * 3 + i)))
    else:
        cv.drawCircle(820, 330, 90, paint('#ffe08a'))
    # hut with a lit window
    cv.drawRect(skia.Rect.MakeXYWH(300, 1010, 480, 170), paint('#d8cfbf' if not night else '#4a4f5c'))
    cv.drawRect(skia.Rect.MakeXYWH(300, 1010, 480, 170), paint(INK, 1, stroke=5))
    cv.drawRect(skia.Rect.MakeXYWH(380, 1050, 90, 70), paint('#ffd27a' if night else '#7fa7c9'))
    cv.drawRect(skia.Rect.MakeXYWH(380, 1050, 90, 70), paint(INK, 1, stroke=4))
    u = e_back(seg(t, t0, t0 + 0.35))
    cv.save(); cv.translate(540, 620); cv.scale(0.6 + 0.4 * u, 0.6 + 0.4 * u)
    draw_text(cv, big, 0, 0, TF_TITLE, 170, '#f3ede2', min(1, u * 2), stroke=12, shadow=0.6)
    draw_text(cv, small, 0, 150, TF_TITLE, 130, '#ffd84a', min(1, u * 2), stroke=10, shadow=0.6)
    cv.restore()


def counter_dial(cv, t, v, x=540, y=760, label='NEUTRONS'):
    cv.drawCircle(x, y, 300, paint('#e9e4d8')); cv.drawCircle(x, y, 300, paint(INK, 1, stroke=10))
    arc = skia.Path(); arc.addArc(skia.Rect.MakeXYWH(x - 250, y - 250, 500, 500), 290, 60)
    cv.drawPath(arc, paint('#d42f2f', 1, stroke=40, cap='butt'))
    for i in range(11):
        a = math.radians(210 + i * 12 * 1.0)
        a = math.radians(-210 + i * 24)
        cv.drawLine(x + math.cos(a) * 230, y + math.sin(a) * 230, x + math.cos(a) * 280, y + math.sin(a) * 280, paint(INK, 1, stroke=6))
    ang = math.radians(-210 + 240 * clamp(v) + 3 * wobble(t, 2, 6))
    cv.drawLine(x, y, x + math.cos(ang) * 240, y + math.sin(ang) * 240, paint('#c62828', 1, stroke=14))
    cv.drawCircle(x, y, 26, paint(INK))
    draw_text(cv, label, x, y + 170, TF_TITLE, 64, INK, 1)


# ------------------------------------------------------------------ clips
# 1 hook: the ball
def c01(cv, t):
    lab(cv)
    cv.save(); push(cv, t, 0, 1.7, 1.0, 1.35, 540, 800)
    table(cv, 540, 900, 600)
    core(cv, 540, 790, 110, t, glow=0.5 + 0.3 * math.sin(t * 4))
    cv.restore()
    stamp(cv, 'KILLED 2 SCIENTISTS', t, wt('killed') - 0.05, 400, 100, '#ffffff')
    vignette(cv, 0.6)


def c02(cv, t):
    lab(cv)
    a = wt('scientists')
    table(cv, 540, 980, 360)
    core(cv, 540, 920, 55, t, glow=0.3)
    for i, x in enumerate((250, 830)):
        f = sci(x, 980, 1.55, 1 if i == 0 else -1, standing(), eyes='wide', mouth='open' if t > 3.0 else 'flat', brow=0.4)
        f.look = -1 if t > 2.4 else 0
        f.draw(cv)
    if t > 2.4:
        draw_text(cv, '?!', 540, 520, TF_TITLE, 160, '#ffd84a', seg(t, 2.4, 2.6), stroke=10)
    vignette(cv, 0.55)


def c03(cv, t):
    sky(cv, [(0, '#22283a', 1), (1, '#4c5068', 1)])
    cv.drawRect(skia.Rect.MakeXYWH(0, 1150, W, H), paint('#2e3b2c'))
    grave(cv, 300, 1150, 'SCIENTIST #1', '1945', seg(t, 2.95, 3.3), w=360)
    grave(cv, 780, 1150, 'SCIENTIST #2', '1946', seg(t, 3.35, 3.7), w=360)
    stamp(cv, 'SAME WAY', t, wt('same') - 0.05, 360, 110, '#ffd84a')
    vignette(cv, 0.6)


# 2 what it was
def c04(cv, t):
    sky(cv, [(0, '#0d1424', 1), (1, '#1d2c48', 1)])
    cv.save(); push(cv, t, 4.4, 6.6, 1.15, 1.0, 540, 760)
    rays(cv, t, 540, 760, 30, 0.5)
    core(cv, 540, 760, 230, t, glow=0.6)
    cv.restore()
    stamp(cv, 'PLUTONIUM', t, wt('plutonium') - 0.05, 300, 140, '#9fd0ff', under='#1f6fd1')
    vignette(cv, 0.5)


def c05(cv, t):
    lab(cv)
    t0 = 6.45
    # scale
    cv.drawRect(skia.Rect.MakeXYWH(290, 960, 500, 220), paint('#c7ccd3')); cv.drawRect(skia.Rect.MakeXYWH(290, 960, 500, 220), paint(INK, 1, stroke=6))
    cv.drawRect(skia.Rect.MakeXYWH(360, 1010, 360, 120), paint('#1b2a1d')); cv.drawRect(skia.Rect.MakeXYWH(360, 1010, 360, 120), paint(INK, 1, stroke=5))
    v = 6.2 * e_out(seg(t, wt('6.2') - 0.1, wt('6.2') + 0.6))
    draw_text(cv, f'{v:.1f} KG', 540, 1105, TF_TITLE, 100, '#5cff7a', 1)
    drop = e_in(seg(t, t0 - 0.1, t0 + 0.25))
    core(cv, 540, lerp(400, 860, drop), 100, t)
    cv.drawRect(skia.Rect.MakeXYWH(330, 950, 420, 16), paint('#9aa3ad'))
    stamp(cv, '14 POUNDS', t, wt('kilograms') + 0.1, 380, 110, '#ffffff')
    vignette(cv, 0.5)


def softball(cv, x, y, r):
    cv.drawCircle(x, y, r + 5, paint(INK)); cv.drawCircle(x, y, r, paint('#f2e14a'))
    for sg in (-1, 1):
        p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(x + sg * r * 0.55 - r * 0.8, y - r * 0.8, r * 1.6, r * 1.6), 90 + sg * 90 - 60, 120)
        cv.drawPath(p, paint('#c62828', 1, stroke=6))


def c06(cv, t):
    lab(cv)
    table(cv, 540, 1000, 700)
    sl = e_out(seg(t, wt('softball') - 0.3, wt('softball')))
    core(cv, 360, 880, 115, t)
    softball(cv, lerp(1300, 730, sl), 885, 118)
    draw_text(cv, '=', 545, 920, TF_TITLE, 160, '#ffffff', sl, stroke=10)
    stamp(cv, 'SOFTBALL SIZE', t, wt('softball') + 0.05, 420, 110, '#ffd84a')
    vignette(cv, 0.5)


# 3 the third bomb
def bomb(cv, x, y, s, a=1.0, xray=0.0, t=0.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    cv.drawOval(skia.Rect.MakeXYWH(-330, -200, 660, 400), paint('#e0bf3a', a))
    cv.drawOval(skia.Rect.MakeXYWH(-330, -200, 660, 400), paint(INK, a, stroke=10))
    fin = skia.Path(); fin.moveTo(260, -90); fin.lineTo(460, -230); fin.lineTo(460, 230); fin.lineTo(260, 90); fin.close()
    cv.drawPath(fin, paint('#b38f22', a)); cv.drawPath(fin, paint(INK, a, stroke=10))
    if xray > 0:
        cv.drawCircle(-20, 0, 150, paint('#0d1424', xray)); cv.drawCircle(-20, 0, 150, paint(INK, xray, stroke=6))
        cv.restore()
        core(cv, x - 20 * s, y, 70 * s, t, glow=0.6 * xray, a=xray)
        return
    cv.restore()


def c07(cv, t):
    sky(cv, [(0, '#2a2f3c', 1), (1, '#4c5466', 1)])
    cv.save(); push(cv, t, 9.3, 11.2, 1.0, 1.1, 540, 760)
    bomb(cv, 500, 760, 1.05, xray=seg(t, wt('third') - 0.1, wt('third') + 0.3), t=t)
    cv.restore()
    stamp(cv, 'BOMB #3', t, wt('third') - 0.05, 400, 140, '#ffffff')
    vignette(cv, 0.55)


def plane(cv, x, y, s):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    body = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-260, -38, 520, 76), 38, 38)
    cv.drawRRect(body, paint('#b9c0c8')); cv.drawRRect(body, paint(INK, 1, stroke=7))
    w = skia.Path(); w.moveTo(-40, 0); w.lineTo(60, 0); w.lineTo(-20, 210); w.lineTo(-90, 210); w.close()
    cv.drawPath(w, paint('#9aa3ad')); cv.drawPath(w, paint(INK, 1, stroke=7))
    w2 = skia.Path(); w2.moveTo(-200, -20); w2.lineTo(-250, -130); w2.lineTo(-200, -130); w2.lineTo(-150, -20); w2.close()
    cv.drawPath(w2, paint('#9aa3ad')); cv.drawPath(w2, paint(INK, 1, stroke=6))
    for i in range(5):
        cv.drawCircle(160 - i * 40, -8, 10, paint('#2a3646'))
    cv.restore()


def c08(cv, t):
    sky(cv, [(0, '#5b8fc9', 1), (1, '#d8e8f2', 1)])
    r = random.Random(2)
    for i in range(6):
        cx = (r.random() * 1400 - (t - 11.2) * 600 * (0.5 + r.random())) % 1500 - 200
        cv.drawOval(skia.Rect.MakeXYWH(cx, 300 + r.random() * 900, 260, 80), paint('#ffffff', 0.7))
    x = lerp(-300, 620, e_out(seg(t, 11.15, 12.4)))
    plane(cv, x, 640 + 20 * math.sin(t * 3), 1.15)
    stamp(cv, 'TARGET: JAPAN', t, wt('japan') - 0.05, 1050, 110, '#ffffff')
    vignette(cv, 0.4)


def c09(cv, t):
    sky(cv, [(0, '#6d9bd0', 1), (1, '#f3e7c9', 1)])
    cv.drawRect(skia.Rect.MakeXYWH(0, 1180, W, H), paint('#9b8a6a'))
    # white flag
    cv.drawLine(300, 1180, 300, 560, paint(INK, 1, stroke=14)); cv.drawLine(300, 1180, 300, 560, paint(WOOD, 1, stroke=8))
    fl = skia.Path(); fl.moveTo(300, 570)
    for i in range(9):
        xx = 300 + i * 50
        fl.lineTo(xx, 570 + 22 * math.sin(t * 8 - i * 0.8))
    for i in range(8, -1, -1):
        xx = 300 + i * 50
        fl.lineTo(xx, 830 + 22 * math.sin(t * 8 - i * 0.8))
    fl.close()
    cv.drawPath(fl, paint('#ffffff')); cv.drawPath(fl, paint(INK, 1, stroke=6))
    # scientist holding core in a box, shrug
    f = sci(800, 1050, 1.5, -1, standing(), eyes='open', mouth='flat', brow=-0.3)
    sh = seg(t, 13.5, 13.8)
    f.pose['arm_f'] = (lerp(0.2, 2.2, sh), 1.6); f.pose['arm_b'] = (lerp(-0.1, 2.0, sh), 1.6)
    f.draw(cv)
    stamp(cv, 'JAPAN SURRENDERS', t, wt('surrendered') - 0.05, 420, 100, '#ffffff')
    draw_text(cv, 'NOW WHAT?', 820, 610, TF_TITLE, 70, '#ffd84a', sh, stroke=8)
    vignette(cv, 0.4)


# 4 Los Alamos
def c10(cv, t):
    sky(cv, [(0, '#4a86c5', 1), (1, '#f6d9a2', 1)])
    cv.save(); push(cv, t, 14.4, 16.3, 1.0, 1.12, 540, 1000)
    p = skia.Path(); p.moveTo(0, 1180)
    for x, y in [(0, 860), (300, 840), (380, 760), (760, 750), (840, 840), (1080, 850), (1080, 1180)]:
        p.lineTo(x, y)
    p.close(); cv.drawPath(p, paint('#b0623e'))
    cv.drawRect(skia.Rect.MakeXYWH(0, 1180, W, H), paint('#d19a62'))
    for i, (x, w, h) in enumerate([(120, 260, 140), (420, 320, 180), (780, 220, 120)]):
        cv.drawRect(skia.Rect.MakeXYWH(x, 1180 - h, w, h), paint('#e7dcc6')); cv.drawRect(skia.Rect.MakeXYWH(x, 1180 - h, w, h), paint(INK, 1, stroke=5))
        for k in range(w // 70):
            cv.drawRect(skia.Rect.MakeXYWH(x + 20 + k * 70, 1180 - h + 30, 40, 40), paint('#6d8fb0'))
    # fence
    for i in range(14):
        cv.drawLine(i * 80, 1450, i * 80, 1560, paint(INK, 1, stroke=6))
    for yy in (1470, 1510, 1550):
        cv.drawLine(0, yy, W, yy, paint(INK, 0.8, stroke=3))
    cv.restore()
    stamp(cv, 'LOS ALAMOS', t, wt('los') - 0.05, 420, 150, '#ffffff')
    draw_text(cv, 'TOP SECRET LAB, NEW MEXICO', 540, 560, TF_TITLE, 60, '#ffd84a', seg(t, wt('alamos') + 0.1, wt('alamos') + 0.3), stroke=7)
    vignette(cv, 0.4)


def c11(cv, t):
    lab(cv)
    table(cv, 540, 1000, 560)
    # case
    cv.drawRect(skia.Rect.MakeXYWH(420, 860, 240, 140), paint('#3c4350')); cv.drawRect(skia.Rect.MakeXYWH(420, 860, 240, 140), paint(INK, 1, stroke=6))
    core(cv, 540, 840, 60, t, glow=0.3)
    a = sci(220, 1010, 1.5, 1, standing(), eyes='open', mouth='smile', brow=-0.2)
    a.pose['arm_f'] = (2.0, 1.8); a.draw(cv)
    b = sci(860, 1010, 1.5, -1, standing(), eyes='open', mouth='smile', brow=-0.2)
    b.pose['arm_f'] = (2.4 + 0.3 * math.sin(t * 10), 0.6); b.draw(cv)
    draw_text(cv, 'KEEP IT!', 540, 520, TF_TITLE, 140, '#ffd84a', seg(t, wt('kept') - 0.05, wt('kept') + 0.15), stroke=10)
    vignette(cv, 0.5)


def c12(cv, t):
    sky(cv, [(0, '#1a2233', 1), (1, '#2e3c55', 1)])
    v = e_io(seg(t, 17.0, 19.2)) * 0.9
    counter_dial(cv, t, v, label='CHAIN REACTION')
    draw_text(cv, 'HOW CLOSE?', 540, 330, TF_TITLE, 120, '#ffffff', 1, stroke=10)
    if v > 0.7:
        draw_text(cv, 'DANGER', 540, 1560, TF_TITLE, 110, '#ff4a3a', 0.6 + 0.4 * math.sin(t * 20), stroke=6)
    vignette(cv, 0.55)


# 5-6 Daghlian
def c13(cv, t):
    date_card(cv, t, 19.6, 'AUG 21', '1945', True)
    vignette(cv, 0.5)


def wall_clock(cv, x, y, r, t):
    cv.drawCircle(x, y, r, paint('#f3ede2')); cv.drawCircle(x, y, r, paint(INK, 1, stroke=7))
    a1 = math.radians(-90 + 330); a2 = math.radians(-90 + t * 360 * 0.8)
    cv.drawLine(x, y, x + math.cos(a1) * r * 0.5, y + math.sin(a1) * r * 0.5, paint(INK, 1, stroke=9))
    cv.drawLine(x, y, x + math.cos(a2) * r * 0.8, y + math.sin(a2) * r * 0.8, paint(INK, 1, stroke=5))


def c14(cv, t):
    lab(cv, night=True)
    wall_clock(cv, 880, 400, 90, t)
    draw_text(cv, 'NIGHT', 880, 560, TF_TITLE, 50, '#ffd84a', 1, stroke=5)
    # lamp cone
    cone = skia.Path(); cone.moveTo(500, 200); cone.lineTo(260, 1000); cone.lineTo(760, 1000); cone.close()
    cv.drawPath(cone, paint('#ffe9a8', 0.12))
    cv.drawLine(500, 0, 500, 200, paint(INK, 1, stroke=6)); cv.drawCircle(500, 210, 30, paint('#ffe9a8'))
    table(cv, 510, 1000, 460)
    core(cv, 560, 940, 50, t, glow=0.2)
    for i in range(3):
        brick(cv, 470 - i * 10, 960 - i * 0, 70, 40)
    h = sci(250, 1010, 1.55, 1, walk_pose(0.0, 0.2), eyes='open', mouth='flat', brow=0.2)
    h.hand_f = (440, 930); h.draw(cv)
    # guard far away
    g = Fig(980, 1150, 0.8, -1, uniform='#6b6f4e', helmet='cap', eyes='closed', mouth='flat', pose=standing())
    g.draw(cv)
    draw_text(cv, 'ALONE', 250, 520, TF_TITLE, 100, '#ffffff', seg(t, wt('alone') - 0.05, wt('alone') + 0.1), stroke=9)
    draw_text(cv, 'zzz', 1010, 900, TF_TITLE, 50, '#ffffff', 0.5 + 0.4 * math.sin(t * 3), stroke=4)
    vignette(cv, 0.6)


def c15(cv, t):
    lab(cv, night=True)
    cv.save(); push(cv, t, 23.4, 25.2, 1.1, 1.25, 540, 900)
    table(cv, 540, 1060, 900)
    core(cv, 540, 900, 110, t, glow=0.25)
    n = int(clamp((t - 23.6) / 0.28, 0, 6))
    pos = [(310, 990), (770, 990), (310, 900), (770, 900), (310, 810), (770, 810)]
    for i in range(n):
        brick(cv, *pos[i], 160, 86)
    if n < 6:
        k = ((t - 23.6) / 0.28) % 1
        x, y = pos[n]
        brick(cv, x, lerp(400, y, e_out(k)), 160, 86)
    cv.restore()
    stamp(cv, 'TUNGSTEN CARBIDE', t, wt('tungsten') - 0.05, 400, 100, '#ffffff')
    draw_text(cv, '4.4 KG EACH', 540, 520, TF_TITLE, 70, '#ffd84a', seg(t, wt('bricks'), wt('bricks') + 0.2), stroke=7)
    vignette(cv, 0.6)


def c16(cv, t):
    sky(cv, [(0, '#121a28', 1), (1, '#22304a', 1)])
    v = 0.35 + 0.35 * e_io(seg(t, 25.1, 26.8))
    counter_dial(cv, t, v, y=820, label='NEUTRONS')
    f = sci(180, 1580, 1.3, 1, standing(), eyes='wide', mouth='flat', brow=0.5)
    f.draw(cv)
    draw_text(cv, 'CLICK  CLICK  CLICK', 540, 380, TF_TITLE, 80, '#9fd0ff', 0.6 + 0.4 * math.sin(t * 25), stroke=7)
    vignette(cv, 0.55)


# 7 the slip
def hand(cv, x, y, s=1.0, swell=0.0, col=SKIN):
    k = 1 + swell
    cv.drawCircle(x, y, 70 * s * k + 6, paint(INK))
    cv.drawCircle(x, y, 70 * s * k, paint(col))
    for i in range(4):
        fx = x - 60 * s * k + i * 40 * s * k
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(fx - 16 * s * k, y - 140 * s * k, 32 * s * k, 90 * s * k), 16 * s * k, 16 * s * k)
        cv.drawRRect(rr, paint(INK, 1, stroke=10)); cv.drawRRect(rr, paint(col))
    cv.drawRect(skia.Rect.MakeXYWH(x - 50 * s * k, y + 50 * s * k, 100 * s * k, 220), paint(COAT))
    cv.drawRect(skia.Rect.MakeXYWH(x - 50 * s * k, y + 50 * s * k, 100 * s * k, 220), paint(INK, 1, stroke=6))


def c17(cv, t):
    lab(cv, night=True)
    t0 = wt('slips')
    u = e_in(seg(t, t0, t0 + 0.4))
    cv.save(); cv.translate(30 * math.sin(t * 40) * seg(t, t0, t0 + 0.2) * (1 - seg(t, t0 + 0.2, t0 + 0.5)), 0)
    hand(cv, 540, 760, 1.6)
    brick(cv, 540, lerp(560, 1100, u), 300, 160, rot=u * 25)
    cv.restore()
    stamp(cv, 'SLIP!', t, t0 - 0.03, 360, 170, '#ff4a3a', under=None)
    vignette(cv, 0.6)


def c18(cv, t):
    lab(cv, night=True)
    t0 = wt('drops')
    cv.save(); push(cv, t, 28.3, 29.8, 1.0, 1.35, 540, 900)
    table(cv, 540, 1060, 900)
    core(cv, 540, 900, 110, t, glow=0.3)
    for p in [(310, 990), (770, 990), (310, 900), (770, 900)]:
        brick(cv, *p, 160, 86)
    u = e_in(seg(t, t0, t0 + 0.9))
    brick(cv, lerp(560, 680, u), lerp(500, 820, u), 170, 90, rot=lerp(10, 35, u))
    cv.restore()
    draw_text(cv, 'NO NO NO', 540, 420, TF_TITLE, 120, '#ffffff', seg(t, 28.9, 29.1), stroke=10)
    vignette(cv, 0.6)


def c19(cv, t):
    lab(cv, night=True)
    t0 = wt('flash') - 0.2
    cv.save(); push(cv, t, 29.7, 31.7, 1.0, 1.08, 540, 900, sh=18 * shake_from([(t0, 1.0)], t))
    table(cv, 540, 1000, 460)
    core(cv, 620, 940, 50, t, glow=1.0)
    brick(cv, 640, 890, 80, 44, rot=20)
    h = sci(330, 1010, 1.55, 1, standing(), eyes='wide', mouth='open', brow=0.8)
    h.pose['lean'] = -0.15; h.pose['arm_f'] = (2.4, 1.4)
    h.draw(cv)
    rays(cv, t, 620, 940, 30, 0.7, length=700)
    cv.restore()
    blue_flash(cv, t, t0, 1.2)
    stamp(cv, 'BLUE FLASH', t, wt('blue') - 0.05, 400, 150, '#9fd0ff', under='#1f6fd1')
    vignette(cv, 0.5)


# 8 too late
def c20(cv, t):
    lab(cv, night=True)
    t0 = wt('knocks')
    u = e_out(seg(t, t0, t0 + 0.35))
    table(cv, 540, 1000, 600)
    core(cv, 540, 930, 70, t, glow=0.6 * (1 - u) + 0.2)
    brick(cv, lerp(560, 1250, u), lerp(860, 600, u), 120, 64, rot=u * 400)
    f = sci(260, 1010, 1.6, 1, standing(), eyes='wide', mouth='grit', brow=0.8)
    f.hand_f = (lerp(400, 620, u), lerp(860, 840, u)); f.pose['lean'] = 0.2
    f.draw(cv)
    draw_text(cv, 'SWAT!', 760, 560, TF_TITLE, 130, '#ffd84a', seg(t, t0, t0 + 0.1), stroke=10)
    vignette(cv, 0.55)


def xray_fig(cv, t, x, y, s):
    f = sci(x, y, s, 1, standing(), eyes='closed', mouth='frown', brow=0.6, col='#3a6fa8')
    f.draw(cv)
    # glowing x-ray bones
    J = f.J
    for a_, b_ in [('hip', 'neck')]:
        cv.drawLine(*J[a_], *J[b_], paint('#ffffff', 0.7, stroke=8 * s))


def c21(cv, t):
    sky(cv, [(0, '#0c1324', 1), (1, '#18264a', 1)])
    cv.save(); push(cv, t, 33.2, 34.8, 1.0, 1.1, 540, 800)
    core(cv, 860, 820, 60, t, glow=1.0)
    rays(cv, t, 860, 820, 40, 0.8, length=900)
    xray_fig(cv, t, 400, 950, 1.9)
    cv.restore()
    stamp(cv, 'TOO LATE', t, wt('too') - 0.05, 400, 170, '#ff4a3a', under=None)
    vignette(cv, 0.5)


# 9 death of Daghlian
def bed(cv, x, y):
    cv.drawRect(skia.Rect.MakeXYWH(x - 380, y, 760, 60), paint('#e8eef2')); cv.drawRect(skia.Rect.MakeXYWH(x - 380, y, 760, 60), paint(INK, 1, stroke=6))
    cv.drawRect(skia.Rect.MakeXYWH(x - 380, y + 60, 20, 200), paint('#9aa3ad')); cv.drawRect(skia.Rect.MakeXYWH(x + 360, y + 60, 20, 200), paint('#9aa3ad'))
    cv.drawRect(skia.Rect.MakeXYWH(x - 380, y - 120, 20, 180), paint('#9aa3ad'))


def hospital(cv):
    sky(cv, [(0, '#cfe0dc', 1), (1, '#e9f0ee', 1)])
    cv.drawRect(skia.Rect.MakeXYWH(0, 1180, W, H), paint('#9fb4b0'))
    cv.drawLine(0, 1180, W, 1180, paint(INK, 1, stroke=5))
    # red cross sign
    cv.drawRect(skia.Rect.MakeXYWH(820, 240, 160, 160), paint('#ffffff')); cv.drawRect(skia.Rect.MakeXYWH(820, 240, 160, 160), paint(INK, 1, stroke=5))
    cv.drawRect(skia.Rect.MakeXYWH(880, 260, 40, 120), paint('#d42f2f')); cv.drawRect(skia.Rect.MakeXYWH(840, 300, 120, 40), paint('#d42f2f'))


def c22(cv, t):
    hospital(cv)
    sw = e_out(seg(t, wt('swelled') - 0.1, wt('swelled') + 0.6))
    cv.save(); push(cv, t, 34.9, 37.0, 1.0, 1.15, 540, 800)
    hand(cv, 540, 900, 1.3, swell=0.45 * sw, col=mix(SKIN, '#e58b8b', sw))
    pe = seg(t, wt('peeled') - 0.05, wt('peeled') + 0.4)
    r = random.Random(5)
    for i in range(10):
        x = 460 + r.random() * 160; y = 820 + r.random() * 140
        cv.drawCircle(x, y + pe * 400 * r.random(), 14 + 10 * r.random(), paint('#f6d0c0', pe * (1 - pe * 0.5)))
        cv.drawCircle(x, y, 10 + 8 * r.random(), paint('#c85a5a', pe))
    cv.restore()
    stamp(cv, 'SWOLLEN', t, wt('swelled') - 0.05, 380, 130, '#ffffff')
    stamp(cv, 'SKIN PEELED AWAY', t, wt('peeled') - 0.05, 560, 90, '#ffd84a', under=None)
    vignette(cv, 0.45)


def c23(cv, t):
    hospital(cv)
    calendar(cv, t, 37.0, 38.6, 25)
    stamp(cv, '25 DAYS', t, wt('days') - 0.05, 1120, 120, '#ffffff')
    vignette(cv, 0.45)


def c24(cv, t):
    sky(cv, [(0, '#22283a', 1), (1, '#4c5068', 1)])
    cv.drawRect(skia.Rect.MakeXYWH(0, 1150, W, H), paint('#2e3b2c'))
    cv.save(); push(cv, t, 38.7, 40.6, 1.0, 1.1, 540, 900)
    grave(cv, 540, 1150, 'HARRY DAGHLIAN', 'AGE 24', seg(t, 38.75, 39.2), w=460)
    cv.restore()
    for i in range(6):
        ph = (t * 0.3 + i * 0.17) % 1
        cv.drawCircle(100 + i * 170, 300 + ph * 900, 6, paint('#ffffff', 0.3))
    vignette(cv, 0.6)


# 10 they did not stop
def c25(cv, t):
    lab(cv)
    table(cv, 540, 1000, 500)
    core(cv, 540, 930, 60, t, glow=0.3)
    f1 = sci(240, 1010, 1.5, 1, standing(), eyes='open', mouth='smile', brow=-0.3)
    f1.pose['arm_f'] = (2.3, 0.6); f1.draw(cv)
    f2 = sci(840, 1010, 1.5, -1, standing(), eyes='open', mouth='smile', brow=-0.3)
    f2.pose['arm_f'] = (2.0 + 0.4 * math.sin(t * 12), 0.4); f2.draw(cv)
    stamp(cv, 'STOP?', t, wt('stop') - 0.05, 380, 150, '#ffffff', under=None)
    stamp(cv, 'NOPE.', t, wt('not') - 0.05, 600, 170, '#ff4a3a', under=None)
    vignette(cv, 0.5)


def c26(cv, t):
    date_card(cv, t, 42.6, 'MAY 21', '1946', False)
    vignette(cv, 0.4)


# 12 Slotin shows off
def crowd(cv, t, xs, y, s, eyes='open', mouth='flat', brow=0.0, face=-1, flinch=0.0):
    for i, x in enumerate(xs):
        p = standing()
        p['lean'] = -0.2 * flinch * face
        if flinch > 0:
            p['arm_f'] = (2.3, 1.6)
        f = sci(x, y + 6 * math.sin(t * 2 + i), s, face, p, eyes=eyes, mouth=mouth, brow=brow)
        f.draw(cv)


def c27(cv, t):
    lab(cv)
    table(cv, 400, 1000, 460)
    core(cv, 400, 930, 55, t, glow=0.2)
    crowd(cv, t, [700, 820, 940], 1060, 1.15, eyes='open', mouth='open', brow=0.2)
    s = sci(200, 1010, 1.55, 1, standing(), eyes='open', mouth='smile', brow=-0.4)
    s.pose['arm_b'] = (2.6, 0.3); s.pose['arm_f'] = (1.4, 0.3)
    s.draw(cv)
    draw_text(cv, 'WATCH THIS', 300, 500, TF_TITLE, 90, '#ffd84a', seg(t, wt('shows') - 0.05, wt('shows') + 0.1), stroke=9)
    vignette(cv, 0.5)


def c28(cv, t):
    sky(cv, [(0, '#1b1020', 1), (1, '#3c1f2a', 1)])
    # a cartoon dragon tail curling out of the core
    cv.save(); push(cv, t, 46.6, 48.7, 1.0, 1.12, 540, 800)
    pts = []
    for i in range(30):
        u = i / 29
        pts.append((540 + 380 * u, 820 - 260 * u + 70 * math.sin(u * 7 + t * 5)))
    tail = skia.Path(); tail.moveTo(*pts[0])
    for p in pts[1:]:
        tail.lineTo(*p)
    cv.drawPath(tail, paint(INK, 1, stroke=62)); cv.drawPath(tail, paint('#3aa35a', 1, stroke=48))
    ex, ey = pts[-1]
    sp = skia.Path(); sp.moveTo(ex, ey - 50); sp.lineTo(ex + 90, ey); sp.lineTo(ex, ey + 50); sp.close()
    cv.drawPath(sp, paint('#c62828')); cv.drawPath(sp, paint(INK, 1, stroke=6))
    core(cv, 540, 820, 140, t, glow=0.5)
    # feather tickling the tail
    fx, fy = 820 + 30 * math.sin(t * 20), 470
    cv.save(); cv.translate(fx, fy); cv.rotate(-30 + 15 * math.sin(t * 20))
    cv.drawOval(skia.Rect.MakeXYWH(-30, -120, 60, 200), paint('#f3ede2')); cv.drawOval(skia.Rect.MakeXYWH(-30, -120, 60, 200), paint(INK, 1, stroke=5))
    cv.drawLine(0, -110, 0, 140, paint(INK, 1, stroke=5))
    cv.restore()
    cv.restore()
    stamp(cv, "TICKLING THE", t, wt('tickling') - 0.05, 1580, 100, '#ffffff', under=None)
    stamp(cv, "DRAGON'S TAIL", t, wt("dragon's") - 0.05, 1710, 100, '#ff6a4a', under=None)
    vignette(cv, 0.5)


# 13 the shell + screwdriver
def c29(cv, t):
    lab(cv)
    cv.save(); push(cv, t, 48.8, 51.0, 1.0, 1.15, 540, 820)
    table(cv, 540, 1080, 800)
    lift = lerp(420, 40, e_io(seg(t, wt('lowers') - 0.1, wt('over'))))
    shell(cv, 540, 860, 110, lift)
    core(cv, 540, 860, 110, t, glow=0.3)
    shell(cv, 540, 860, 110, lift, bottom=False)
    cv.restore()
    stamp(cv, 'BERYLLIUM SHELL', t, wt('shell') - 0.05, 330, 100, '#ffffff')
    vignette(cv, 0.5)


def c30(cv, t):
    lab(cv)
    cv.save(); push(cv, t, 51.0, 53.6, 1.1, 1.3, 600, 860)
    table(cv, 540, 1080, 800)
    shell(cv, 540, 860, 110, 22)
    core(cv, 540, 860, 110, t, glow=0.4)
    shell(cv, 540, 860, 110, 22, bottom=False)
    u = e_out(seg(t, wt('screwdriver') - 0.5, wt('screwdriver')))
    screwdriver(cv, lerp(1300, 700, u), 850, 0.0, 1.0)
    cv.restore()
    stamp(cv, 'A SCREWDRIVER', t, wt('screwdriver') - 0.05, 400, 130, '#ffd84a')
    draw_text(cv, 'TINY GAP', 540, 1580, TF_TITLE, 90, '#ffffff', seg(t, wt('gap'), wt('gap') + 0.2), stroke=7)
    vignette(cv, 0.5)


# 14 Fermi's warning
def c31(cv, t):
    lab(cv)
    f = sci(300, 1010, 1.6, 1, standing(), eyes='open', mouth='frown', brow=0.7, col='#c8b48a')
    f.pose['arm_f'] = (2.6 + 0.25 * math.sin(t * 14), 0.2)
    f.draw(cv)
    # speech bubble
    u = e_back(seg(t, wt('warned') - 0.1, wt('warned') + 0.25))
    if u > 0:
        cv.save(); cv.translate(640, 560); cv.scale(u, u)
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-330, -150, 660, 260), 60, 60)
        cv.drawRRect(rr, paint('#ffffff')); cv.drawRRect(rr, paint(INK, 1, stroke=8))
        tl = skia.Path(); tl.moveTo(-200, 100); tl.lineTo(-300, 230); tl.lineTo(-110, 108); tl.close()
        cv.drawPath(tl, paint('#ffffff')); cv.drawPath(tl, paint(INK, 1, stroke=8))
        cv.drawRect(skia.Rect.MakeXYWH(-210, 96, 120, 18), paint('#ffffff'))
        draw_text(cv, "YOU'LL BE DEAD", 0, -30, TF_TITLE, 76, '#c62828', 1)
        draw_text(cv, 'WITHIN A YEAR!', 0, 70, TF_TITLE, 76, '#c62828', 1)
        cv.restore()
    draw_text(cv, 'ENRICO FERMI', 300, 1520, TF_TITLE, 80, '#ffffff', 1, stroke=8)
    draw_text(cv, '(NOBEL PRIZE WINNER)', 300, 1600, TF_TITLE, 46, '#ffd84a', 1, stroke=5)
    vignette(cv, 0.5)


def c32(cv, t):
    lab(cv)
    s = sci(540, 1010, 1.9, 1, standing(), eyes='open', mouth='smile', brow=-0.4)
    s.look = 1.5
    sh = 0.5 + 0.5 * math.sin(t * 6)
    s.pose['arm_f'] = (2.0 + 0.2 * sh, 1.6); s.pose['arm_b'] = (1.9 + 0.2 * sh, 1.6)
    s.draw(cv)
    draw_text(cv, '"EH, I\'LL BE FINE"', 540, 470, TF_TITLE, 90, '#ffffff', seg(t, 55.35, 55.55), stroke=9)
    vignette(cv, 0.5)


# 15 the slip
def c33(cv, t):
    lab(cv)
    t0 = wt('slips', 1)
    cv.save(); push(cv, t, 57.2, 58.4, 1.4, 1.6, 640, 820, sh=25 * shake_from([(t0 + 0.15, 1.0)], t))
    table(cv, 540, 1080, 800)
    gap = lerp(22, 0, e_in(seg(t, t0, t0 + 0.15)))
    shell(cv, 540, 860, 110, gap)
    core(cv, 540, 860, 110, t, glow=0.4)
    shell(cv, 540, 860, 110, gap, bottom=False)
    u = e_in(seg(t, t0, t0 + 0.4))
    screwdriver(cv, 700 + u * 120, 850 + u * 260, u * 0.9)
    cv.restore()
    stamp(cv, 'SLIP!', t, t0 - 0.03, 400, 180, '#ff4a3a', under=None)
    vignette(cv, 0.5)


def c34(cv, t):
    lab(cv)
    t0 = wt('blue', 1) - 0.1
    cv.save(); push(cv, t, 58.3, 59.9, 1.0, 1.1, 540, 900, sh=20 * shake_from([(t0, 1.0)], t))
    table(cv, 400, 1000, 460)
    shell(cv, 400, 900, 45, 0)
    core(cv, 400, 900, 45, t, glow=1.0)
    shell(cv, 400, 900, 45, 0, bottom=False)
    crowd(cv, t, [720, 840, 960], 1060, 1.15, eyes='wide', mouth='open', brow=0.8, flinch=1.0)
    rays(cv, t, 400, 900, 30, 0.8)
    # heat wave lines
    hw = seg(t, wt('wave') - 0.05, wt('wave') + 0.6)
    if hw > 0:
        for i in range(4):
            r = 120 + hw * 900 - i * 120
            if r > 0:
                cv.drawCircle(400, 900, r, paint('#ff9a4a', (1 - hw) * 0.7, stroke=16))
    cv.restore()
    blue_flash(cv, t, t0, 1.0)
    stamp(cv, 'HEAT WAVE', t, wt('wave') - 0.05, 400, 140, '#ff9a4a', under=None)
    vignette(cv, 0.5)


# 16 he flips it off and shields the room
def c35(cv, t):
    lab(cv)
    t0 = wt('flips')
    u = e_out(seg(t, t0, t0 + 0.45))
    table(cv, 540, 1000, 600)
    shell(cv, 540, 900, 50, 0, top=False)
    core(cv, 540, 900, 50, t, glow=0.8 * (1 - u))
    cv.save(); cv.translate(lerp(0, 380, u), lerp(0, -500, u))
    shell(cv, 540, 900, 50, 0, bottom=False, tilt=u * 300)
    cv.restore()
    s = sci(260, 1010, 1.6, 1, standing(), eyes='wide', mouth='grit', brow=0.8)
    s.hand_f = (lerp(500, 700, u), lerp(820, 720, u)); s.pose['lean'] = 0.25
    s.draw(cv)
    draw_text(cv, 'FLICK!', 780, 520, TF_TITLE, 130, '#ffd84a', seg(t, t0, t0 + 0.1), stroke=10)
    vignette(cv, 0.5)


def c36(cv, t):
    sky(cv, [(0, '#0c1324', 1), (1, '#18264a', 1)])
    cv.drawRect(skia.Rect.MakeXYWH(0, 1180, W, H), paint('#20283a'))
    core(cv, 140, 900, 45, t, glow=0.9)
    # rays stopping at Slotin
    r = random.Random(3)
    for i in range(26):
        y = 520 + r.random() * 640
        ph = (t * 1.6 + r.random()) % 1
        x0 = 200 + ph * 200
        cv.drawLine(x0, 900 + (y - 900) * ph * 0.4, x0 + 60, 900 + (y - 900) * (ph * 0.4 + 0.05), paint(BLUE, 0.8 * (1 - ph * 0.5), stroke=7))
    s = sci(420, 1010, 1.7, -1, standing(), eyes='closed', mouth='grit', brow=0.7, col='#9fc9ff')
    s.pose['arm_f'] = (1.6, 0.1); s.pose['arm_b'] = (1.6, 0.1)
    s.draw(cv)
    crowd(cv, t, [700, 820, 940], 1060, 1.1, eyes='wide', mouth='open', brow=0.5, face=-1)
    stamp(cv, 'HUMAN SHIELD', t, wt('blocks') - 0.05, 400, 130, '#ffffff')
    vignette(cv, 0.5)


# 17 the symptoms
def c37(cv, t):
    lab(cv)
    cv.save(); push(cv, t, 64.3, 66.3, 1.0, 1.15, 540, 700)
    f = sci(540, 1060, 2.6, 1, standing(), eyes='closed', mouth='grit', brow=0.9)
    sour = seg(t, wt('sour') - 0.1, wt('sour') + 0.2)
    f.draw(cv)
    hx, hy = f.J['head']
    cv.drawCircle(hx, hy, 88, paint('#7ec850', 0.45 * sour))
    cv.restore()
    stamp(cv, 'SOUR TASTE', t, wt('sour') - 0.05, 340, 130, '#b6ff6a')
    vignette(cv, 0.5)


def car(cv, x, y, t):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 260, y - 150, 520, 150), 30, 30), paint('#f0f0f0'))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 260, y - 150, 520, 150), 30, 30), paint(INK, 1, stroke=7))
    cv.drawRect(skia.Rect.MakeXYWH(x - 150, y - 240, 300, 100), paint('#f0f0f0')); cv.drawRect(skia.Rect.MakeXYWH(x - 150, y - 240, 300, 100), paint(INK, 1, stroke=7))
    cv.drawRect(skia.Rect.MakeXYWH(x - 20, y - 130, 40, 100), paint('#d42f2f')); cv.drawRect(skia.Rect.MakeXYWH(x - 50, y - 100, 100, 40), paint('#d42f2f'))
    cv.drawRect(skia.Rect.MakeXYWH(x - 30, y - 270, 60, 30), paint('#ff3030' if int(t * 8) % 2 else '#3060ff'))
    for wx in (x - 160, x + 160):
        cv.drawCircle(wx, y, 50, paint(INK)); cv.drawCircle(wx, y, 22, paint('#9aa3ad'))


def c38(cv, t):
    sky(cv, [(0, '#4a86c5', 1), (1, '#f6d9a2', 1)])
    cv.drawRect(skia.Rect.MakeXYWH(0, 1100, W, H), paint('#5a5a5a'))
    for i in range(8):
        x = (i * 220 - (t * 900) % 220)
        cv.drawRect(skia.Rect.MakeXYWH(x, 1180, 120, 14), paint('#f3e27a'))
    x = 540 + 20 * math.sin(t * 7)
    car(cv, x, 1080, t)
    # speed lines
    for i in range(6):
        y = 880 + i * 40
        cv.drawLine(x - 300 - (t * 2000 + i * 70) % 300, y, x - 280, y, paint('#ffffff', 0.7, stroke=5))
    # head out of the window, being sick (cartoon)
    hx, hy = x + 70, 840
    cv.drawCircle(hx, hy, 46, paint(INK)); cv.drawCircle(hx, hy, 42, paint('#d6e7b0'))
    cv.drawCircle(hx + 10, hy - 8, 5, paint(INK)); cv.drawCircle(hx + 26, hy - 8, 5, paint(INK))
    if t > wt('threw'):
        k = seg(t, wt('threw'), wt('threw') + 0.6)
        sp = skia.Path(); sp.moveTo(hx + 30, hy + 20); sp.quadTo(hx + 200, hy + 20, hx + 260 + 80 * k, hy + 240)
        cv.drawPath(sp, paint('#8bc34a', 0.9, stroke=34))
    stamp(cv, 'HOSPITAL', t, wt('hospital') - 0.05, 400, 140, '#ffffff')
    vignette(cv, 0.4)


def c39(cv, t):
    hospital(cv)
    sw = e_out(seg(t, wt('swelled', 1) - 0.1, wt('swelled', 1) + 0.5))
    gg = seg(t, wt('gangrene') - 0.1, wt('gangrene') + 0.4)
    col = mix(mix(SKIN, '#e58b8b', sw), '#5a4a6a', gg * 0.7)
    hand(cv, 330, 860, 1.0, swell=0.5 * sw, col=col)
    hand(cv, 760, 860, 1.0, swell=0.5 * sw, col=col)
    r = random.Random(8)
    bl = seg(t, wt('blistered') - 0.05, wt('blistered') + 0.3)
    for i in range(14):
        hx = 330 if i % 2 else 760
        cv.drawCircle(hx - 60 + r.random() * 120, 780 + r.random() * 170, 14 + 8 * r.random(), paint('#fbe3b8', bl))
        cv.drawCircle(hx - 60 + r.random() * 120, 780 + r.random() * 170, 3, paint(INK, 0))
    stamp(cv, 'BLISTERS', t, wt('blistered') - 0.05, 400, 120, '#ffffff')
    stamp(cv, 'GANGRENE', t, wt('gangrene') - 0.05, 560, 140, '#b98cff', under=None)
    vignette(cv, 0.45)


# 18 death of Slotin
def c40(cv, t):
    hospital(cv)
    calendar(cv, t, 70.5, 71.6, 9)
    stamp(cv, '9 DAYS', t, wt('days', 1) - 0.05, 1120, 120, '#ffffff')
    vignette(cv, 0.45)


def c41(cv, t):
    sky(cv, [(0, '#22283a', 1), (1, '#4c5068', 1)])
    cv.drawRect(skia.Rect.MakeXYWH(0, 1150, W, H), paint('#2e3b2c'))
    grave(cv, 360, 1150, 'LOUIS SLOTIN', 'AGE 35', seg(t, 72.0, 72.4), w=420)
    if t > wt('everyone') - 0.1:
        u = e_out(seg(t, wt('everyone') - 0.1, wt('everyone') + 0.3))
        for i, x in enumerate([720, 830, 940]):
            f = sci(x, lerp(1700, 1050, u), 0.95, -1, standing(), eyes='closed', mouth='frown', brow=-0.5)
            f.draw(cv)
    stamp(cv, 'THE OTHERS SURVIVED', t, wt('survived') - 0.05, 360, 90, '#ffd84a')
    vignette(cv, 0.6)


# 19 never again + demon core
def c42(cv, t):
    lab(cv)
    # thick wall with a window, scientists behind it, machine arm by the core
    cv.drawRect(skia.Rect.MakeXYWH(600, 380, 90, 800), paint('#7d838c')); cv.drawRect(skia.Rect.MakeXYWH(600, 380, 90, 800), paint(INK, 1, stroke=6))
    cv.drawRect(skia.Rect.MakeXYWH(600, 600, 90, 120), paint('#9fd0ff', 0.7))
    table(cv, 300, 1000, 360)
    core(cv, 300, 930, 50, t, glow=0.3)
    arm_x = 300 + 60 * math.sin(t * 2)
    cv.drawLine(560, 450, arm_x + 40, 820, paint(INK, 1, stroke=30)); cv.drawLine(560, 450, arm_x + 40, 820, paint('#e0a43a', 1, stroke=20))
    cv.drawLine(arm_x + 40, 820, arm_x + 20, 870, paint(INK, 1, stroke=14))
    cv.drawLine(arm_x + 60, 820, arm_x + 80, 870, paint(INK, 1, stroke=14))
    crowd(cv, t, [820, 950], 1060, 1.1, eyes='open', mouth='smile', brow=-0.2, face=-1)
    stamp(cv, 'NO MORE HANDS', t, wt('nobody') - 0.05, 340, 110, '#ffffff')
    draw_text(cv, 'REMOTE CONTROL ONLY', 540, 1560, TF_TITLE, 70, '#ffd84a', seg(t, wt('hand', 2), wt('hand', 2) + 0.2), stroke=7)
    vignette(cv, 0.5)


def c43(cv, t):
    sky(cv, [(0, '#1a0608', 1), (1, '#4a0f14', 1)])
    cv.save(); push(cv, t, 77.9, 79.7, 1.0, 1.25, 540, 760, sh=8 * shake_from([(wt('demon'), 1.0)], t))
    rays(cv, t, 540, 760, 30, 0.4, seed=5)
    ev = e_out(seg(t, wt('demon') - 0.1, wt('demon') + 0.3))
    core(cv, 540, 780, 220, t, glow=0.7, evil=ev)
    cv.restore()
    stamp(cv, 'THE DEMON CORE', t, wt('demon') - 0.05, 320, 140, '#ff4a3a', under=None)
    vignette(cv, 0.6)


def cEnd(cv, t):
    sky(cv, [(0, '#0d0406', 1), (1, '#2a0a0e', 1)])
    core(cv, 540, 560, 150, t, glow=0.6, evil=1.0)
    u = seg(t, TEND, TEND + 0.3)
    draw_text(cv, 'THE DEMON CORE', W / 2, 960, TF_TITLE, 128, '#f3ede2', u, stroke=12)
    draw_text(cv, 'LOS ALAMOS 1945-46', W / 2, 1080, TF_TITLE, 80, '#ff6a4a', u, stroke=8)
    draw_text(cv, '2 ACCIDENTS. 2 DEAD.', W / 2, 1520, TF_TITLE, 70, '#f3ede2', u, stroke=8)
    vignette(cv, 0.5)


SCENES = [
    (0.00, 1.70, c01, None),
    (1.70, 2.95, c02, None),
    (2.95, 4.50, c03, None),
    (4.50, 6.45, c04, None),
    (6.45, 7.70, c05, None),
    (7.70, 9.33, c06, None),
    (9.33, 11.15, c07, None),
    (11.15, 12.65, c08, None),
    (12.65, 14.45, c09, None),
    (14.45, 16.20, c10, None),
    (16.20, 17.15, c11, None),
    (17.15, 19.55, c12, None),
    (19.55, 21.78, c13, 'fade'),
    (21.78, 23.85, c14, None),
    (23.85, 25.40, c15, None),
    (25.40, 26.85, c16, None),
    (26.85, 27.85, c17, None),
    (27.85, 29.95, c18, None),
    (29.95, 31.72, c19, None),
    (31.72, 33.35, c20, None),
    (33.35, 34.87, c21, None),
    (34.87, 37.40, c22, None),
    (37.40, 38.85, c23, None),
    (38.85, 40.60, c24, None),
    (40.60, 42.60, c25, None),
    (42.60, 44.72, c26, 'fade'),
    (44.72, 47.25, c27, None),
    (47.25, 48.80, c28, None),
    (48.80, 50.90, c29, None),
    (50.90, 53.60, c30, None),
    (53.60, 55.30, c31, None),
    (55.30, 57.18, c32, None),
    (57.18, 58.30, c33, None),
    (58.30, 59.90, c34, None),
    (59.90, 61.45, c35, None),
    (61.45, 64.30, c36, None),
    (64.30, 66.20, c37, None),
    (66.20, 67.85, c38, None),
    (67.85, 70.48, c39, None),
    (70.48, 71.95, c40, None),
    (71.95, 75.40, c41, None),
    (75.40, 77.95, c42, None),
    (77.95, TEND, c43, None),
    (TEND, DUR + 0.5, cEnd, 'fade'),
]
NO_CAPTIONS = [(TEND, DUR + 1)]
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
