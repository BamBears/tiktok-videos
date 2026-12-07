"""Episode 4: The Great Molasses Flood, Boston, 15 January 1919 (65 s)."""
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


MOL_D, MOL, MOL_M, MOL_L, MOL_H = '#170a04', '#36180a', '#57290f', '#8c4818', '#e3a152'
BRICK, BRICK_L, BRICK_D = '#8e3b2e', '#a8573f', '#5e231b'
COATS = ['#3b3a40', '#5a4a3a', '#2f3b4c', '#4b3f52', '#38473a', '#6a5a48']
STEEL_T, STEEL_D, STEEL_L = '#8b9399', '#5b6369', '#c3cacf'
GIRDER = '#34433b'
GROUND = 1200


# ------------------------------------------------------------------ world pieces
def winter_sky(cv, warm=0.0, night=0.0):
    top = mix(mix('#93a9bb', '#86b5de', warm), '#0b1224', night)
    bot = mix(mix('#dde3e6', '#f4ead2', warm), '#2a2440', night)
    sky(cv, [(0, top, 1), (1, bot, 1)])


def cobbles(cv, y, col='#8d877c', snow=0.0, x0=-400, x1=W + 400, seed=4, rows=18):
    cv.drawRect(skia.Rect.MakeXYWH(x0, y, x1 - x0, H * 2), paint(col))
    r = random.Random(seed)
    for row in range(rows):
        yy = y + 12 + row * 40
        for i in range(int((x1 - x0) / 64) + 2):
            xx = x0 + i * 64 + (row % 2) * 32 + r.uniform(-5, 5)
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(xx, yy, 56, 30), 9, 9), paint(shade(col, r.uniform(0.03, 0.16))))
    for i in range(int(16 * snow)):
        xx = r.uniform(x0, x1); yy = y + r.uniform(4, 300)
        cv.drawOval(skia.Rect.MakeXYWH(xx, yy, r.uniform(80, 220), r.uniform(10, 22)), paint('#f2f5f7', 0.9))


def building(cv, x, base, w, h, col=BRICK, seed=0, a=1.0, door=True):
    r = random.Random(seed)
    cv.drawRect(skia.Rect.MakeXYWH(x, base - h, w, h), paint(col, a))
    for yy in range(int(base - h + 14), int(base), 22):
        cv.drawLine(x, yy, x + w, yy, paint(shade(col, 0.2), 0.45 * a, stroke=2))
    cv.drawRect(skia.Rect.MakeXYWH(x - 10, base - h - 16, w + 20, 18), paint(shade(col, 0.35), a))
    rows = max(1, int((h - 130) / 110)); cols = max(1, int(w / 95))
    for i in range(rows):
        for j in range(cols):
            wx = x + (j + 0.5) * w / cols - 22; wy = base - h + 40 + i * 110
            lit = r.random() < 0.2
            cv.drawRect(skia.Rect.MakeXYWH(wx, wy, 44, 62), paint('#e8c97a' if lit else '#2a2b30', a))
            cv.drawRect(skia.Rect.MakeXYWH(wx, wy, 44, 62), paint('#d9d2c2', a, stroke=4))
            cv.drawLine(wx + 22, wy, wx + 22, wy + 62, paint('#d9d2c2', a, stroke=3))
    if door:
        dx = x + w * r.uniform(0.25, 0.6)
        cv.drawRect(skia.Rect.MakeXYWH(dx, base - 92, 46, 92), paint('#3a2a1f', a))
    cv.drawRect(skia.Rect.MakeXYWH(x, base - h, w, h), paint(INK, 0.55 * a, stroke=4))


def tank(cv, cx, base, w, h, t, a=1.0, cut=0.0, level=0.9, crack=0.0, seed=0):
    x = cx - w / 2
    body = skia.Rect.MakeXYWH(x, base - h, w, h)
    cv.drawRect(body, paint(shader=linear(x, 0, x + w, 0, [(0, STEEL_D, a), (0.3, STEEL_L, a), (0.62, STEEL_T, a), (1, STEEL_D, a)])))
    if cut > 0:
        cv.save(); cv.clipRect(body)
        cv.drawRect(body, paint('#1b1d20', cut * a))
        lvl = base - h * level
        sl = 7 * math.sin(t * 2.2)
        inner = skia.Path(); inner.moveTo(x, lvl + sl); inner.quadTo(cx, lvl - sl * 2, x + w, lvl + sl)
        inner.lineTo(x + w, base); inner.lineTo(x, base); inner.close()
        cv.drawPath(inner, paint(shader=linear(0, lvl, 0, base, [(0, MOL_L, cut * a), (0.18, MOL_M, cut * a), (1, MOL_D, cut * a)])))
        cv.drawLine(x, lvl + sl, x + w, lvl + sl, paint(MOL_H, 0.5 * cut * a, stroke=4))
        cv.restore()
    sa = a * (1 - 0.65 * cut)
    for i in range(1, 7):
        yy = base - h * i / 7
        cv.drawLine(x, yy, x + w, yy, paint(STEEL_D, sa, stroke=4))
        for j in range(int(w / 24)):
            cv.drawCircle(x + 12 + j * 24, yy + 7, 3.4, paint('#3f464b', sa))
    for j in range(1, 5):
        xx = x + w * j / 5
        cv.drawLine(xx, base - h, xx, base, paint(STEEL_D, sa * 0.6, stroke=3))
    roof = skia.Path(); roof.moveTo(x - 10, base - h); roof.lineTo(cx, base - h - h * 0.13); roof.lineTo(x + w + 10, base - h); roof.close()
    cv.drawPath(roof, paint(STEEL_D, a)); cv.drawPath(roof, paint(INK, a, stroke=5))
    cv.drawRect(body, paint(INK, a, stroke=6))
    if crack > 0:
        r = random.Random(seed)
        for k in range(3):
            p = skia.Path(); px, py = cx + (k - 1) * w * 0.22, base - 6
            p.moveTo(px, py)
            for i in range(9):
                px += r.uniform(-34, 34); py -= h * 0.1 * crack
                p.lineTo(px, py)
            cv.drawPath(p, paint('#0b0b0b', a, stroke=9))
            cv.drawPath(p, paint(MOL_M, a, stroke=4))


def elevated(cv, y, x0, x1, ground, a=1.0, sag=0.0, sag_x=540, col=GIRDER):
    def dy(xx):
        return sag * 170 * math.exp(-((xx - sag_x) / 240) ** 2)
    for cx in range(int(x0) - (int(x0) % 280), int(x1), 280):
        lean = sag * 0.5 * math.exp(-((cx - sag_x) / 260) ** 2) * (1 if cx > sag_x else -1)
        cv.save(); cv.translate(cx + 13, ground); cv.rotate(lean * 20)
        cv.drawRect(skia.Rect.MakeXYWH(-13, -(ground - y - dy(cx)), 26, ground - y - dy(cx)), paint(col, a))
        cv.drawRect(skia.Rect.MakeXYWH(-21, -14, 42, 14), paint(shade(col, 0.3), a))
        cv.restore()
    xs = [x0 + (x1 - x0) * i / 48 for i in range(49)]
    p = skia.Path(); p.moveTo(xs[0], y + dy(xs[0]))
    for xx in xs[1:]:
        p.lineTo(xx, y + dy(xx))
    for xx in reversed(xs):
        p.lineTo(xx, y + 64 + dy(xx))
    p.close()
    cv.drawPath(p, paint(col, a))
    for i in range(48):
        xa, xb = xs[i], xs[i + 1]
        cv.drawLine(xa, y + 8 + dy(xa), xb, y + 56 + dy(xb), paint(shade(col, -0.3), 0.75 * a, stroke=3))
        cv.drawLine(xa, y + 56 + dy(xa), xb, y + 8 + dy(xb), paint(shade(col, -0.3), 0.4 * a, stroke=2))
    cv.drawPath(p, paint(INK, a, stroke=4))
    rail = skia.Path(); rail.moveTo(xs[0], y - 6 + dy(xs[0]))
    for xx in xs[1:]:
        rail.lineTo(xx, y - 6 + dy(xx))
    cv.drawPath(rail, paint('#1d2420', a, stroke=8))
    return dy


def train_car(cv, x, y, w=300, h=118, rot=0.0, a=1.0):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    body = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h, w, h), 14, 14)
    cv.drawRRect(body, paint('#a8742f', a))
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2 - 8, -h - 14, w + 16, 16), paint('#5b3a1a', a))
    n = 5
    for i in range(n):
        wx = -w / 2 + 18 + i * (w - 36) / n
        cv.drawRect(skia.Rect.MakeXYWH(wx, -h + 22, (w - 36) / n - 12, 40), paint('#f3e6bd', a))
    cv.drawRRect(body, paint(INK, a, stroke=5))
    for wx in (-w * 0.32, w * 0.32):
        cv.drawCircle(wx, 4, 15, paint(INK, a))
    cv.restore()


def firehouse(cv, x, base, w, h, a=1.0):
    building(cv, x, base, w, h, col='#a2392b', seed=3, a=a, door=False)
    for i in range(2):
        dw = w * 0.32; dx = x + w * (0.12 + 0.44 * i)
        cv.drawOval(skia.Rect.MakeXYWH(dx, base - h * 0.36 - dw / 2, dw, dw), paint('#2d1712', a))
        cv.drawRect(skia.Rect.MakeXYWH(dx, base - h * 0.36, dw, h * 0.36), paint('#2d1712', a))
        cv.drawLine(dx + dw / 2, base - h * 0.36 - dw / 2, dx + dw / 2, base, paint('#4a2a20', a, stroke=4))
    cv.drawRect(skia.Rect.MakeXYWH(x + w * 0.14, base - h * 0.66, w * 0.72, 54), paint('#efe6d2', a))
    draw_text(cv, 'FIREHOUSE', x + w / 2, base - h * 0.66 + 42, TF_TITLE, 40, '#8e2a1f', a)
    cv.drawRect(skia.Rect.MakeXYWH(x + w * 0.14, base - h * 0.66, w * 0.72, 54), paint(INK, a, stroke=3))


def horse(cv, x, y, s=1.0, face=1, rot=0.0, phase=0.0, a=1.0, col='#6b4a2f', eyes='open'):
    cv.save(); cv.translate(x, y); cv.rotate(math.degrees(rot)); cv.scale(face * s, s)
    for i, (lx, ph) in enumerate([(-62, 0.0), (-38, 0.5), (50, 0.25), (72, 0.75)]):
        sw = 0.55 * math.sin((phase + ph) * 2 * math.pi)
        kx, ky = lx + 34 * math.sin(sw), -78 + 34 * math.cos(sw)
        fx, fy = kx + 10 * math.sin(sw * 1.6), ky + 52
        p = skia.Path(); p.moveTo(lx, -112); p.lineTo(kx, ky); p.lineTo(fx, fy)
        cv.drawPath(p, paint(INK, a, stroke=19)); cv.drawPath(p, paint(shade(col, 0.15 if i % 2 else 0), a, stroke=12))
    body = skia.Rect.MakeXYWH(-96, -160, 196, 82)
    cv.drawOval(body, paint(INK, a)); cv.drawOval(body.makeInset(4, 4), paint(col, a))
    neck = skia.Path(); neck.moveTo(66, -146); neck.lineTo(112, -214); neck.lineTo(132, -196); neck.lineTo(92, -118); neck.close()
    cv.drawPath(neck, paint(col, a)); cv.drawPath(neck, paint(INK, a, stroke=4))
    cv.save(); cv.translate(132, -212); cv.rotate(28)
    hr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-16, -18, 66, 32), 14, 14)
    cv.drawRRect(hr, paint(col, a)); cv.drawRRect(hr, paint(INK, a, stroke=4))
    if eyes == 'dead':
        cv.drawLine(2, -10, 12, 0, paint(INK, a, stroke=3)); cv.drawLine(2, 0, 12, -10, paint(INK, a, stroke=3))
    else:
        cv.drawCircle(8, -6, 4.5, paint(INK, a))
    cv.restore()
    for i in range(4):
        cv.drawLine(88 + i * 9, -150 - i * 15, 78 + i * 9, -140 - i * 15, paint('#2a1a10', a, stroke=7))
    tail = skia.Path(); tail.moveTo(-94, -136); tail.quadTo(-128, -120 + 10 * math.sin(phase * 6), -120, -70)
    cv.drawPath(tail, paint('#2a1a10', a, stroke=10))
    cv.restore()


def thermometer(cv, x, y, h, level, a=1.0):
    tube = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 22, y - h, 44, h + 10), 22, 22)
    cv.drawRRect(tube, paint('#f5f3ee', a)); cv.drawCircle(x, y + 16, 42, paint('#f5f3ee', a))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 10, y - h * level, 20, h * level + 16), 10, 10), paint('#d42f2f', a))
    cv.drawCircle(x, y + 16, 29, paint('#d42f2f', a))
    for i in range(1, 9):
        yy = y - h * i / 9
        cv.drawLine(x + 22, yy, x + 40, yy, paint(INK, a, stroke=4))
    cv.drawRRect(tube, paint(INK, a, stroke=5)); cv.drawCircle(x, y + 16, 42, paint(INK, a, stroke=5))


def wave_path(xf, by, h, t, seed=0, back=2600):
    """Molasses wave moving right: face at about x=xf, ground at by, height h (crest at by-h)."""
    p = skia.Path()
    xb = xf - back
    p.moveTo(xb, by + 80); p.lineTo(xb, by - h * 0.5)
    n = 10
    xc = xf - h * 0.28
    step = (xc - xb) / n
    for i in range(1, n + 1):
        x = xb + step * i
        u = i / n
        y = by - h * (0.5 + 0.5 * u ** 1.6) + 14 * math.sin(t * 3.1 + i * 1.7 + seed) * (1 - u * 0.5)
        p.quadTo(x - step * 0.5, y - 26, x, y)
    # crest rolls forward into a lip that points down
    p.cubicTo(xf - h * 0.04, by - h * 1.03, xf + h * 0.17, by - h * 0.86, xf + h * 0.13, by - h * 0.66)
    p.cubicTo(xf + h * 0.11, by - h * 0.58, xf + h * 0.03, by - h * 0.58, xf - h * 0.01, by - h * 0.63)
    # concave face down to a foot that spreads forward
    p.cubicTo(xf - h * 0.07, by - h * 0.42, xf - h * 0.04, by - h * 0.12, xf + h * 0.14, by + 4)
    p.lineTo(xf + h * 0.14, by + 80); p.close()
    return p


def draw_wave(cv, xf, by, h, t, a=1.0, seed=0, drips=True, back=2600, near=0):
    """near > 0: also flood the street in front of the wave base down to y=near (side view of a street)."""
    if near:
        q = skia.Path(); q.moveTo(xf - back, by - 10); q.lineTo(xf + h * 0.14, by - 10)
        q.cubicTo(xf + h * 0.2, by + 40, xf + h * 0.2 + 60, near - 200, xf + h * 0.22 + 120, near + 40)
        q.lineTo(xf - back, near + 40); q.close()
        cv.drawPath(q, paint(shader=linear(0, by, 0, near, [(0, MOL_M, a), (1, MOL_D, a)])))
        cv.drawPath(q, paint(MOL_D, a, stroke=6))
        r = random.Random(seed + 3)
        for i in range(10):
            gx = xf - r.uniform(0, 1400); gy = by + r.uniform(60, near - by - 80)
            cv.drawLine(gx, gy, gx + r.uniform(60, 160), gy, paint(MOL_H, 0.25 * a, stroke=5))
    p = wave_path(xf, by, h, t, seed, back)
    cv.drawPath(p, paint(shader=linear(0, by - h, 0, by, [(0, MOL_L, a), (0.32, MOL_M, a), (1, MOL_D, a)])))
    cv.save(); cv.clipPath(p, skia.ClipOp.kIntersect, True)
    for i in range(3):
        hp = skia.Path()
        x0 = xf - h * 1.6 + i * 120
        hp.moveTo(x0, by - h * (0.66 - 0.06 * i))
        hp.cubicTo(x0 + h * 0.6, by - h * (0.82 - 0.06 * i) + 14 * math.sin(t * 2 + i), xf - h * 0.35, by - h * (0.97 - 0.06 * i), xf + h * 0.1, by - h * (0.84 - 0.07 * i))
        cv.drawPath(hp, paint(MOL_H, (0.38 - 0.08 * i) * a, stroke=13 - 3 * i, blur=3))
    cv.drawCircle(xf + h * 0.03, by - h * 0.5, h * 0.14, paint(MOL_D, 0.75 * a, blur=h * 0.06))
    r = random.Random(seed)
    for i in range(14):
        sx = xf - r.uniform(h * 0.15, h * 2.2); sy = by - r.uniform(0.1, 0.6) * h
        sw = skia.Path(); sw.moveTo(sx - 70, sy); sw.quadTo(sx, sy - 24 + 12 * math.sin(t * 2.4 + i), sx + 70, sy)
        cv.drawPath(sw, paint(MOL_L, 0.3 * a, stroke=7))
    cv.restore()
    cv.drawPath(p, paint(MOL_D, a, stroke=7))
    if drips:
        for i in range(7):
            ph = (t * 1.25 + i / 7) % 1.0
            dx = xf + h * (0.02 + 0.016 * i)
            dy = by - h * 0.6 + ph * h * 0.5
            cv.drawOval(skia.Rect.MakeXYWH(dx - 8, dy - 16 - ph * 26, 16, 30 + ph * 26), paint(MOL_M, a * (1 - ph * 0.7)))


def flood(cv, y, t, a=1.0, stiff=0.0, x0=-200, x1=W + 200, seed=0, debris=0):
    amp = 14 * (1 - stiff)
    p = skia.Path(); p.moveTo(x0, H + 80); p.lineTo(x0, y)
    n = 30
    for i in range(1, n + 1):
        x = lerp(x0, x1, i / n)
        yy = y + amp * math.sin(x * 0.012 + t * 2.2 + seed) + amp * 0.5 * math.sin(x * 0.031 - t * 3.1)
        p.lineTo(x, yy)
    p.lineTo(x1, H + 80); p.close()
    top = mix(MOL_L, '#4b2c1a', stiff)
    cv.drawPath(p, paint(shader=linear(0, y - 20, 0, y + 650, [(0, top, a), (0.22, MOL, a), (1, MOL_D, a)])))
    r = random.Random(seed + 9)
    for i in range(14):
        gx = (r.uniform(x0, x1) + 70 * t * (1 - stiff)) % (x1 - x0) + x0
        gy = y + r.uniform(25, 260)
        cv.drawLine(gx, gy, gx + r.uniform(50, 150), gy, paint(MOL_H, a * (0.26 - 0.2 * stiff), stroke=4))
    if stiff > 0:
        for i in range(10):
            wx = r.uniform(x0, x1); wy = y + r.uniform(30, 300)
            q = skia.Path(); q.moveTo(wx - 50, wy); q.quadTo(wx, wy - 14, wx + 50, wy)
            cv.drawPath(q, paint('#24120a', 0.55 * stiff * a, stroke=4))
    for i in range(debris):
        dx = (r.uniform(x0, x1) + 40 * t) % (x1 - x0) + x0
        dy = y + 6 * math.sin(t * 2 + i) + r.uniform(-6, 20)
        cv.save(); cv.translate(dx, dy); cv.rotate(r.uniform(-25, 25) + 8 * math.sin(t + i))
        if i % 3 == 0:
            cv.drawRect(skia.Rect.MakeXYWH(-40, -9, 80, 18), paint('#8a6a45', a)); cv.drawRect(skia.Rect.MakeXYWH(-40, -9, 80, 18), paint(INK, a, stroke=3))
        elif i % 3 == 1:
            cv.drawOval(skia.Rect.MakeXYWH(-24, -30, 48, 54), paint('#7a5232', a)); cv.drawOval(skia.Rect.MakeXYWH(-24, -30, 48, 54), paint(INK, a, stroke=3))
            cv.drawLine(-22, -12, 22, -12, paint(INK, a, stroke=3)); cv.drawLine(-22, 8, 22, 8, paint(INK, a, stroke=3))
        else:
            cv.drawRect(skia.Rect.MakeXYWH(-60, -6, 120, 12), paint('#6d5236', a)); cv.drawRect(skia.Rect.MakeXYWH(-60, -6, 120, 12), paint(INK, a, stroke=3))
        cv.restore()
    cv.drawPath(p, paint(MOL_D, a, stroke=5))


def blob_burst(cv, t, t0, x, y, n=36, k=1.0, seed=0, a=1.0):
    dt = t - t0
    if dt < 0:
        return
    r = random.Random(seed)
    for i in range(n):
        ang = r.uniform(-math.pi * 0.95, -math.pi * 0.05)
        sp = r.uniform(500, 1500) * k
        bx = x + math.cos(ang) * sp * dt
        by = y + math.sin(ang) * sp * dt + 900 * dt * dt
        rad = r.uniform(14, 46) * k * (1 + 0.6 * dt)
        cv.drawOval(skia.Rect.MakeXYWH(bx - rad, by - rad * 1.15, rad * 2, rad * 2.3), paint(MOL_M if i % 2 else MOL_L, a))
        cv.drawOval(skia.Rect.MakeXYWH(bx - rad, by - rad * 1.15, rad * 2, rad * 2.3), paint(MOL_D, a, stroke=4))


def person(x, y, s, face, coat, pose, eyes='open', mouth='flat', brow=0.0, hat='cap', alpha=1.0, look=0.0):
    return Fig(x, y, s, face, uniform=coat, helmet=hat, eyes=eyes, mouth=mouth, brow=brow, pose=pose, alpha=alpha, look=look)


def icon(cv, x, y, s, col, a=1.0):
    cv.drawCircle(x, y - 34 * s, 13 * s, paint(col, a))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 14 * s, y - 18 * s, 28 * s, 40 * s), 11 * s, 11 * s), paint(col, a))


def flash(cv, t, t0, dur=0.35, col='#ffffff', k=1.0):
    if t0 <= t < t0 + dur:
        cv.drawRect(skia.Rect.MakeWH(W, H), paint(col, k * (1 - (t - t0) / dur)))


# ------------------------------------------------------------------ A: hook - a wave of syrup
def sA(cv, t):
    sh = 4 + 10 * seg(t, 2.5, 4.8)
    cam = Cam(W / 2, H / 2, 1.0 + 0.05 * seg(t, 0, 4.86)); cam.shake(sh, t, 2)
    winter_sky(cv)
    cv.save(); cam.apply(cv, 0.4)
    building(cv, -40, GROUND, 300, 760, BRICK_D, seed=1)
    building(cv, 780, GROUND, 360, 640, BRICK, seed=2)
    cv.restore()
    cv.save(); cam.apply(cv, 1.0)
    cobbles(cv, GROUND, snow=0.5)
    run = t > 3.3
    ph = t * 1.6
    fx = 770 + (260 * (t - 3.3) if run else 0)
    f = person(fx, GROUND - 130, 1.05, 1 if run else -1, COATS[2],
               run_pose(ph) if run else hands_up_pose(0.1, 0.0), eyes='wide', mouth='open', brow=0.8,
               look=-1 if not run else 0)
    if not run:
        f.pose['head'] = -0.35; f.pose['arm_f'] = (2.2, 0.6); f.pose['arm_b'] = (2.5, 0.4)
    f.draw(cv)
    xf = lerp(140, 390, e_out(seg(t, 0, 4.86) * 0.9))
    draw_wave(cv, xf, GROUND + 40, 1020, t, seed=1, near=H)
    blob_burst(cv, (t % 1.2), 0.0, xf - 40, GROUND - 960, n=10, k=0.7, seed=int(t / 1.2))
    cv.restore()
    stamp(cv, '1919', t, wt('1919') - 0.05, 300, 190, x=790, rot=-3)
    stamp(cv, 'BOSTON', t, wt('boston') - 0.05, 470, 118, '#ffd84a', under=None, x=790, rot=-3)
    vignette(cv, 0.5)


# ------------------------------------------------------------------ B: the tank
def sB(cv, t):
    t0 = 4.86
    cam = Cam(W / 2, 980, 1.0 + 0.06 * e_io(seg(t, t0, 12.0)))
    winter_sky(cv)
    cv.save(); cam.apply(cv, 0.3)
    cv.drawRect(skia.Rect.MakeXYWH(-300, 880, W + 600, 140), paint('#7f97a8'))
    for i in range(7):
        cv.drawLine(-300 + i * 230, 920 + 30 * (i % 2), -120 + i * 230, 920 + 30 * (i % 2), paint('#a9bccb', 0.7, stroke=4))
    cv.restore()
    cv.save(); cam.apply(cv, 0.7)
    building(cv, -120, GROUND, 300, 620, BRICK, seed=4)
    building(cv, 930, GROUND, 320, 700, BRICK_D, seed=5)
    elevated(cv, 860, -300, W + 300, GROUND)
    cv.restore()
    cv.save(); cam.apply(cv, 1.0)
    cobbles(cv, GROUND, snow=0.6)
    cut = e_io(seg(t, wt('held'), wt('held') + 0.5))
    tank(cv, 540, GROUND - 6, 680, 400, t, cut=cut, level=0.9)
    for i, (px, sp, c) in enumerate([(120, 60, 0), (330, -50, 1), (780, 45, 3), (980, -60, 4)]):
        x = px + sp * (t - t0)
        p = person(x, GROUND - 70, 0.55, 1 if sp > 0 else -1, COATS[c], walk_pose(t * 1.1 + i * 0.3, 0.8))
        p.draw(cv)
    # 50 FT measuring bar
    tf = wt('fifty')
    if t > tf - 0.1:
        u = e_out(seg(t, tf - 0.1, tf + 0.4))
        bx = 920; top = GROUND - 6 - 400 * u
        cv.drawLine(bx, GROUND - 6, bx, top, paint('#ffd84a', 1, stroke=8))
        cv.drawLine(bx - 24, GROUND - 6, bx + 24, GROUND - 6, paint('#ffd84a', 1, stroke=8))
        cv.drawLine(bx - 24, top, bx + 24, top, paint('#ffd84a', 1, stroke=8))
        if u > 0.9:
            draw_text(cv, '50 FT', bx + 4, top - 26, TF_TITLE, 64, '#ffd84a', seg(t, tf + 0.3, tf + 0.5), stroke=9)
    cv.restore()
    stamp(cv, 'JAN 15, 1919', t, t0 + 0.05, 290, 118)
    tc = wt('two')
    if t > tc - 0.05:
        n = int(2300000 * e_out(seg(t, tc, wt('gallons') + 0.1)))
        a = seg(t, tc - 0.05, tc + 0.1)
        draw_text(cv, f'{n:,}', W / 2, 520, TF_TITLE, 130, '#ffffff', a, stroke=12, shadow=0.6)
        draw_text(cv, 'GALLONS OF MOLASSES', W / 2, 600, TF_TITLE, 58, '#ffd84a', seg(t, wt('gallons'), wt('gallons') + 0.2), stroke=8)
    vignette(cv, 0.45)


# ------------------------------------------------------------------ C: three and a half Olympic pools
def pool(cv, x, y, w, h, f, t, a=1.0, seed=0):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 16, y - 16, w + 32, h + 32), 16, 16), paint('#f1ede4', a))
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(shader=linear(0, y, 0, y + h, [(0, '#5cc3ea', a), (1, '#2b8fc4', a)])))
    for i in range(1, 5):
        lx = x + w * i / 5
        for j in range(12):
            cv.drawLine(lx, y + 10 + j * h / 12, lx, y + 10 + j * h / 12 + h / 24, paint('#e9f7ff', 0.8 * a, stroke=4))
    for j in range(5):
        cv.drawLine(x + 12, y + h * (0.2 + 0.15 * j) + 8 * math.sin(t * 2 + j), x + w - 12, y + h * (0.2 + 0.15 * j) + 8 * math.sin(t * 2 + j + 1), paint('#ffffff', 0.12 * a, stroke=3))
    if f > 0:
        top = y + h * (1 - f)
        p = skia.Path(); p.moveTo(x, y + h); p.lineTo(x, top)
        for i in range(1, 9):
            p.lineTo(x + w * i / 8, top + 7 * math.sin(t * 5 + i * 1.3 + seed))
        p.lineTo(x + w, y + h); p.close()
        cv.drawPath(p, paint(shader=linear(0, top, 0, y + h, [(0, MOL_L, a), (0.15, MOL_M, a), (1, MOL_D, a)])))
        if f < 0.99:
            cv.drawLine(x + w * 0.5, y - 60, x + w * 0.5, top, paint(MOL_M, a, stroke=26))
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(INK, a, stroke=5))


def sC(cv, t):
    cv.clear(C('#dfe7ea'))
    for i in range(0, W, 90):
        cv.drawLine(i, 0, i, H, paint('#cbd6da', 1, stroke=3))
    for j in range(0, H, 90):
        cv.drawLine(0, j, W, j, paint('#cbd6da', 1, stroke=3))
    w, h, gap = 214, 500, 34
    x0 = (W - (4 * w + 3 * gap)) / 2
    tf = wt('fill') - 0.05
    for i in range(4):
        u = e_io(seg(t, tf + 0.27 * i, tf + 0.27 * i + 0.34))
        pool(cv, x0 + i * (w + gap), 600, w, h, u * (0.5 if i == 3 else 1.0), t, seed=i)
        draw_text(cv, '1/2' if i == 3 else str(i + 1), x0 + i * (w + gap) + w / 2, 1170, TF_TITLE, 64, INK, seg(t, tf + 0.27 * i + 0.2, tf + 0.27 * i + 0.4))
    stamp(cv, '3.5 OLYMPIC POOLS', t, wt('olympic') - 0.1, 400, 108)
    vignette(cv, 0.3)


# ------------------------------------------------------------------ D: a warm day, noon, the tank bursts
def sD(cv, t):
    tb = wt('burst')
    warm = e_io(seg(t, wt('unusually'), wt('day') + 0.2))
    sh = shake_from([(tb, 30)], t) + 6 * seg(t, tb - 0.6, tb) * (t < tb)
    cam = Cam(W / 2, 980, 1.02); cam.shake(sh, t, 5)
    winter_sky(cv, warm)
    cv.drawCircle(860, 330, 260, paint(shader=radial(860, 330, 260, [(0, '#fff3c4', 0.9 * warm), (1, '#ffd36b', 0)])))
    cv.drawCircle(860, 330, 70, paint('#fff6d6', warm))
    cv.save(); cam.apply(cv, 0.6)
    building(cv, -60, GROUND, 260, 560, BRICK, seed=6)
    building(cv, 910, GROUND, 280, 620, BRICK_D, seed=7)
    cv.restore()
    cv.save(); cam.apply(cv, 1.0)
    cobbles(cv, GROUND, snow=0.6 * (1 - warm))
    jit = 5 * math.sin(t * 70) * seg(t, tb - 0.7, tb) if t < tb + 0.1 else 0
    tank(cv, 600 + jit, GROUND - 6, 560, 330, t, crack=seg(t, tb - 0.5, tb), seed=3)
    if t > tb:
        u = e_out(seg(t, tb, tb + 0.9))
        billow(cv, 600, GROUND - 160, 700 + 900 * u, 380 + 360 * u, t, seed=12, light=MOL_L, dark=MOL_D, n=30, speed=1.2)
        blob_burst(cv, t, tb, 600, GROUND - 300, n=40, k=1.2, seed=4)
    for i, (px, c) in enumerate([(260, 1), (420, 5), (880, 3)]):
        scared = t > tb + 0.1
        p = person(px - (180 * (t - tb) if scared else 0), GROUND - 78, 0.6, -1 if scared else (1 if i % 2 else -1), COATS[c],
                   run_pose(t * 1.8 + i) if scared else walk_pose(0.2 * i, 0.15), eyes='wide' if scared else 'open',
                   mouth='open' if scared else 'flat')
        p.draw(cv)
    cv.restore()
    thermometer(cv, 110, 980, 440, 0.18 + 0.47 * warm)
    if warm > 0.5:
        draw_text(cv, '40°F', 110, 470, TF_TITLE, 76, '#ffd84a', seg(t, wt('warm'), wt('warm') + 0.25), stroke=10)
    stamp(cv, '12:30 PM', t, wt('noon') - 0.1, 300, 120)
    flash(cv, t, tb, 0.3, '#fff1d6', 0.8)
    vignette(cv, 0.45)


# ------------------------------------------------------------------ E: rivets pop like machine-gun fire
RIVETS = []
_r = random.Random(11)
for _row, _y in enumerate([260, 560, 860, 1160, 1460, 1760]):
    for _i in range(9):
        RIVETS.append((70 + _i * 118 + (_row % 2) * 30, _y))
_r.shuffle(RIVETS)


def sE(cv, t):
    tp = wt('popped'); tfree = wt('broke')
    pops = []
    for i, (x, y) in enumerate(RIVETS[:30]):
        pops.append(tp + 0.124 * i ** 0.86)
    sh = 0.0
    for p0 in pops:
        if t >= p0:
            sh += 7 * math.exp(-(t - p0) * 9)
    sh += shake_from([(tfree, 40)], t)
    cam = Cam(W / 2, H / 2, 1.0 + 0.04 * seg(t, 19.94, 26)); cam.shake(sh, t, 9)
    cv.save(); cam.apply(cv, 1.0)
    cv.drawRect(skia.Rect.MakeXYWH(-100, -100, W + 200, H + 200), paint(shader=linear(-100, 0, W + 100, 0, [(0, STEEL_D, 1), (0.4, STEEL_L, 1), (0.7, STEEL_T, 1), (1, STEEL_D, 1)])))
    for yy in (410, 710, 1010, 1310, 1610):
        cv.drawLine(-100, yy, W + 100, yy, paint(STEEL_D, 1, stroke=7))
        cv.drawLine(-100, yy + 4, W + 100, yy + 4, paint(STEEL_L, 0.5, stroke=2))
    for xx in (360, 760):
        cv.drawLine(xx, -100, xx, H + 100, paint(STEEL_D, 0.8, stroke=6))
    popped = {}
    for (x, y), p0 in zip(RIVETS[:30], pops):
        popped[(x, y)] = p0
    for (x, y) in RIVETS:
        p0 = popped.get((x, y))
        if p0 is None or t < p0:
            cv.drawCircle(x, y, 17, paint('#4a5156')); cv.drawCircle(x - 5, y - 5, 6, paint('#c9d0d4', 0.8))
            cv.drawCircle(x, y, 17, paint(INK, 0.7, stroke=3))
        else:
            dt = t - p0
            cv.drawCircle(x, y, 15, paint('#120804'))
            # molasses jet out of the hole, falling
            jl = min(1.0, dt * 2.2)
            jet = skia.Path(); jet.moveTo(x, y)
            jet.quadTo(x + 60 * jl, y + 10, x + 90 * jl, y + 240 * jl * jl + 20 * jl)
            cv.drawPath(jet, paint(MOL_M, 1, stroke=20)); cv.drawPath(jet, paint(MOL_H, 0.35, stroke=5))
            if dt < 0.5:
                s = 1 + dt * 9
                cv.drawCircle(x + 30 * dt * 20, y - 20 * dt * 20, 17 * s, paint('#4a5156', max(0.0, 1 - dt * 2)))
            muzzle_flash(cv, t, p0, x, y, -0.6, k=0.9, tracer=False)
    if t > tfree - 0.2:
        u = e_in(seg(t, tfree - 0.2, tfree + 0.7))
        tear = skia.Path()
        tear.moveTo(200, -100); tear.lineTo(420, 500); tear.lineTo(330, 900); tear.lineTo(560, 1400); tear.lineTo(470, H + 100)
        cv.drawPath(tear, paint('#0b0603', 1, stroke=20 + 1500 * u))
        cv.drawPath(tear, paint(MOL_M, 1, stroke=1400 * u))
        cv.drawPath(tear, paint(MOL_L, 0.5, stroke=40 + 300 * u, blur=30))
    cv.restore()
    stamp(cv, '12,000 TONS', t, wt('twelve') - 0.05, 420, 140, '#ffffff')
    vignette(cv, 0.55)


# ------------------------------------------------------------------ F: the wave tears through the streets
RUN_X = [170, 430, 690, 930]


def sF(cv, t):
    t0 = 26.02
    dt = t - t0
    pan = 100 * dt
    cam = Cam(W / 2 + pan, H / 2, 1.0); cam.shake(5 + 4 * seg(t, 33.5, 35.7), t, 3)
    winter_sky(cv)
    cv.save(); cam.apply(cv, 0.35)
    for i in range(10):
        building(cv, -400 + i * 300, GROUND - 60, 280, 520 + 90 * (i % 3), BRICK_D if i % 2 else BRICK, seed=20 + i)
    cv.restore()
    cv.save(); cam.apply(cv, 0.8)
    elevated(cv, 700, -600, 3200, GROUND)
    cv.restore()
    cv.save(); cam.apply(cv, 1.0)
    cobbles(cv, GROUND, snow=0.4, x0=-600, x1=4400)
    cv.restore()
    xf = -460 + 130 * dt  # screen space: the wave gains 130 px/s on the runners
    for i, rx in enumerate(RUN_X):
        caught = xf + 60 > rx
        p = person(rx + 14 * math.sin(t * 3 + i), GROUND - 96, 0.78, 1, COATS[i], run_pose(t * 1.9 + i * 0.27), eyes='wide', mouth='open', brow=0.7)
        if caught:
            tc_ = t0 + (rx + 400) / 130
            p.rot = -0.8 * seg(t, tc_, tc_ + 0.5); p.pivot = (rx, GROUND - 96)
            p.pose = hands_up_pose(t, 0.3)
        p.draw(cv)
    draw_wave(cv, xf, GROUND + 50, 1050, t, seed=2, back=3200, near=H)
    tb = wt('twenty-five')
    if tb - 0.1 < t < 31.4:
        u = e_out(seg(t, tb - 0.1, tb + 0.35))
        a = 1 - seg(t, 31.0, 31.4)
        bx = 1000; top = GROUND - 1000 * u
        cv.drawLine(bx, GROUND, bx, top, paint('#ffd84a', a, stroke=9))
        cv.drawLine(bx - 26, GROUND, bx + 26, GROUND, paint('#ffd84a', a, stroke=9))
        cv.drawLine(bx - 26, top, bx + 26, top, paint('#ffd84a', a, stroke=9))
        if u > 0.9:
            draw_text(cv, '25 FT', bx - 20, top + 80, TF_TITLE, 76, '#ffd84a', a * seg(t, tb + 0.25, tb + 0.45), stroke=10, align='right')
    if t < 31.4:
        stamp(cv, '35 MPH', t, wt('thirty-five') - 0.1, 330, 150, '#ffffff', x=760)
    tf = wt('faster')
    if t > tf - 0.1:
        a = seg(t, tf - 0.1, tf + 0.15)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(60, 1460, W - 120, 330), 26, 26), paint('#0d0b0a', 0.82 * a))
        u1 = e_out(seg(t, tf, tf + 0.6)); u2 = e_out(seg(t, tf + 0.25, tf + 0.85))
        draw_text(cv, 'FASTEST HUMAN', 100, 1530, TF_LABEL, 40, '#ffffff', a, align='left')
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(100, 1548, 700 * 0.8 * u1, 50), 25, 25), paint('#d9d2c2', a))
        draw_text(cv, '28 MPH', 100 + 700 * 0.8 * u1 + 24, 1590, TF_TITLE, 54, '#ffffff', a * u1, align='left')
        draw_text(cv, 'MOLASSES WAVE', 100, 1660, TF_LABEL, 40, '#ffd84a', a, align='left')
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(100, 1678, 700 * u2, 50), 25, 25), paint(MOL_L, a))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(100, 1678, 700 * u2, 50), 25, 25), paint(MOL_H, a, stroke=3))
        draw_text(cv, '35 MPH', 100 + 700 * u2 + 24, 1720, TF_TITLE, 54, '#ffd84a', a * u2, align='left')
    vignette(cv, 0.45)


# ------------------------------------------------------------------ G: buildings, the el, the firehouse
def sG(cv, t):
    tc = wt('crushed'); te = wt('elevated'); tk = wt('knocked')
    sh = shake_from([(tc, 18), (te + 0.3, 22), (tk, 20)], t) + 3
    cam = Cam(W / 2, H / 2, 1.0); cam.shake(sh, t, 8)
    winter_sky(cv)
    cv.drawRect(skia.Rect.MakeXYWH(0, 960, W, 200), paint('#7f97a8'))
    cv.save(); cam.apply(cv, 1.0)
    # left: buildings crushed
    u = e_in(seg(t, tc, tc + 0.9))
    for i, (bx, bw, bh, col) in enumerate([(-40, 220, 560, BRICK_D), (170, 200, 480, '#8a7a62')]):
        cv.save(); cv.translate(bx + bw, 1180); cv.rotate(-14 * u * (1 + 0.4 * i)); cv.scale(1, 1 - 0.5 * u)
        building(cv, -bw, 0, bw, bh, col, seed=30 + i)
        cv.restore()
    if u > 0:
        rubble(cv, 7, -40, 400, 1180, '#6e5a48', k=1.0, h=60 * u, bottom=1240)
        billow(cv, 200, 1040, 500 * u, 260 * u, t, seed=9, light='#cbbfae', dark='#6e6355', n=14, a=0.7 * (1 - seg(t, tc + 1.2, tc + 2.4)))
    # middle: the elevated railway sags, the car tips
    us = e_in(seg(t, te, te + 1.1))
    dy = elevated(cv, 570, -200, W + 200, 1200, sag=us, sag_x=430)
    train_car(cv, 430 + 40 * us, 564 + dy(430), 300, 118, rot=0.32 * us)
    # right: firehouse knocked off its foundation
    uf = e_out(seg(t, tk, tk + 0.8))
    cv.drawRect(skia.Rect.MakeXYWH(580, 1140, 360, 46), paint('#8d8577'))
    cv.drawRect(skia.Rect.MakeXYWH(580, 1140, 360, 46), paint(INK, 1, stroke=4))
    cv.save(); cv.translate(760 + 110 * uf, 1140); cv.rotate(9 * uf)
    firehouse(cv, -180, 0, 360, 380)
    cv.restore()
    flood(cv, 1170 - 40 * seg(t, 35.8, 41.6), t, seed=3, debris=8)
    cv.restore()
    vignette(cv, 0.45)


# ------------------------------------------------------------------ H: swept up and buried
def sH(cv, t):
    t0 = 41.63
    tb = wt('buried')
    cv.clear(C(MOL_D))
    for i in range(7):
        billow(cv, 540 + 300 * math.sin(i * 2.1 + t * 0.5), 300 + i * 230, 900, 360, t, seed=40 + i, light=MOL_M, dark=MOL_D, n=8, a=0.55, speed=1.4)
    sink = e_in(seg(t, tb, tb + 1.4))
    figs = [(320, 620, 1.25, 0), (730, 1000, 1.2, 1)]
    for i, (x, y, s, c) in enumerate(figs):
        ang = (t - t0) * (1.8 if i else -1.5) + i
        px = x + 90 * math.sin(t * 1.3 + i); py = y + 60 * math.cos(t * 1.1 + i) + 420 * sink
        f = person(px, py, s, 1, ['#c9b79c', '#7a95b3'][c], hands_up_pose(t * 2 + i, 0.8), eyes='dead' if sink > 0.4 else 'wide',
                   mouth='open', brow=0.6, hat=None, alpha=1 - 0.7 * sink)
        f.rim = '#f0c27a'
        f.rot = ang; f.pivot = (px, py)
        f.draw(cv)
    hx = 560 + 120 * math.sin(t * 0.9); hy = 360 + 80 * math.cos(t * 1.2) + 460 * sink
    horse(cv, hx, hy, 1.3, 1, rot=(t - t0) * 0.9, phase=t * 1.8, a=1 - 0.7 * sink, col='#a0764e', eyes='dead' if sink > 0.5 else 'open')
    r = random.Random(4)
    for i in range(40):
        ph = (t * (0.2 + 0.3 * r.random()) + r.random()) % 1.0
        bx = r.uniform(0, W); by = H - ph * H * 1.1
        cv.drawCircle(bx + 20 * math.sin(t * 2 + i), by, 4 + 10 * r.random(), paint(MOL_H, 0.3 * (1 - ph), stroke=2.5))
    cv.drawRect(skia.Rect.MakeWH(W, H), paint(MOL_D, 0.65 * sink))
    vignette(cv, 0.7)


# ------------------------------------------------------------------ I: night, the cold, trapped
def sI(cv, t):
    tn = wt('night'); tc = wt('cold'); tg = wt('thickened'); tr = wt('rescuers')
    night = e_io(seg(t, tn - 0.4, tn + 1.4))
    stiff = e_io(seg(t, tg - 0.1, tg + 1.0))
    winter_sky(cv, 0.0, night)
    r = random.Random(2)
    for i in range(70):
        cv.drawCircle(r.uniform(0, W), r.uniform(0, 800), r.uniform(1, 3), paint('#ffffff', night * (0.4 + 0.5 * r.random())))
    cv.drawCircle(820, 260, 70, paint('#f3efe0', night))
    cv.drawCircle(820, 260, 200, paint(shader=radial(820, 260, 200, [(0, '#dfe8ff', 0.35 * night), (1, '#dfe8ff', 0)])))
    for i, (bx, bw, bh) in enumerate([(-60, 300, 560), (260, 240, 420), (760, 380, 640)]):
        building(cv, bx, 1160, bw, bh, mix(BRICK_D, '#1d1420', night * 0.6), seed=50 + i)
    if night > 0:
        cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, 1180), paint('#0a1030', 0.35 * night))
    surface = 1190
    stuck = [(200, 0, 1.3), (520, 5, 1.35)]
    for i, (x, c, s) in enumerate(stuck):
        slow = 1 - 0.85 * stiff
        f = person(x, surface + 30, s, 1 if i == 0 else -1, COATS[c], hands_up_pose(t * 0.6 * slow + i * 0.4, 0.5 * slow + 0.1),
                   eyes='tired' if stiff > 0.5 else 'wide', mouth='open', brow=0.8, hat=None)
        f.draw(cv)
        if night > 0.3:
            ph = (t * 0.7 + i * 0.5) % 1.0
            J = f.J['head']
            cv.drawCircle(J[0] + (30 if i == 0 else -30) + 40 * ph * (1 if i == 0 else -1), J[1] + 10 - 30 * ph, 10 + 20 * ph, paint('#e8eef8', 0.35 * (1 - ph) * night))
    # rescuers wading in from the right with lanterns
    ur = seg(t, tr - 2.0, 53.8)
    for i in range(2):
        rx = 1220 - 300 * ur - i * 190
        step = 0.15 + 0.25 * (1 - stiff)
        f = person(rx, surface + 50, 1.25, -1, '#23324a', walk_pose(t * 0.35 + i * 0.5, step), eyes='open', mouth='grit', brow=0.4, hat='cap')
        f.hand_f = (rx - 90, surface - 150)
        f.draw(cv)
        lx, ly = rx - 90, surface - 150
        cv.drawCircle(lx, ly, 160, paint(shader=radial(lx, ly, 160, [(0, '#ffcf73', 0.55 * night), (1, '#ffcf73', 0)]), blend='add'))
        cv.drawRect(skia.Rect.MakeXYWH(lx - 14, ly, 28, 36), paint('#ffe6a3'))
        cv.drawRect(skia.Rect.MakeXYWH(lx - 14, ly, 28, 36), paint(INK, 1, stroke=4))
        for k in range(3):  # sticky strings from the legs
            sx = rx - 20 + k * 18
            q = skia.Path(); q.moveTo(sx, surface + 10); q.quadTo(sx + 30 * stiff, surface - 40 * stiff, sx + 10, surface - 70 * stiff)
            cv.drawPath(q, paint(MOL_L, 0.8 * stiff, stroke=5))
    flood(cv, surface, t, stiff=stiff, seed=5, debris=5)
    if night > 0.2:
        cv.drawRect(skia.Rect.MakeXYWH(0, surface - 20, W, H), paint('#05081a', 0.3 * night))
    thermometer(cv, 990, 560, 300, 0.6 - 0.45 * e_io(seg(t, tc - 0.2, tc + 1.0)), a=0.95)
    vignette(cv, 0.6)


# ------------------------------------------------------------------ J: the toll
def sJ(cv, t):
    td = wt('twenty-one', 1); ti = wt('one')
    cv.clear(C('#120c0a'))
    cv.drawCircle(540, 700, 900, paint(shader=radial(540, 700, 900, [(0, '#3a1d12', 0.6), (1, '#000000', 0)])))
    stamp(cv, '21 DEAD', t, td - 0.05, 330, 150, '#ffffff')
    for i in range(21):
        a = seg(t, td + 0.03 * i, td + 0.03 * i + 0.12)
        icon(cv, 240 + (i % 7) * 100, 520 + (i // 7) * 110, 1.25, '#e9e1d3', a)
    stamp(cv, '150 INJURED', t, ti - 0.05, 930, 92, '#ffd84a', under=None)
    for i in range(150):
        a = seg(t, ti + 0.006 * i, ti + 0.006 * i + 0.1)
        icon(cv, 60 + (i % 25) * 40, 1030 + (i // 25) * 40, 0.5, '#b39a7d', a)
    vignette(cv, 0.6)


# ------------------------------------------------------------------ K: the smell, decades later + end card
def sK(cv, t):
    t0 = 57.51
    te = 63.6
    sky(cv, [(0, '#5fa8e8', 1), (1, '#d9f0ff', 1)])
    cv.drawCircle(860, 300, 300, paint(shader=radial(860, 300, 300, [(0, '#fff6c8', 0.95), (1, '#ffd96b', 0)])))
    cv.drawCircle(860, 300, 90, paint('#fff8de'))
    building(cv, -60, GROUND, 330, 700, BRICK, seed=61)
    building(cv, 700, GROUND, 420, 640, BRICK_L, seed=62)
    for tx in (380, 560):
        cv.drawRect(skia.Rect.MakeXYWH(tx - 12, GROUND - 260, 24, 260), paint('#5a3d26'))
        cv.drawCircle(tx, GROUND - 300, 110, paint('#4f9a45')); cv.drawCircle(tx - 50, GROUND - 260, 80, paint('#5aa84f'))
        cv.drawCircle(tx + 55, GROUND - 250, 80, paint('#468c3d'))
    cobbles(cv, GROUND, col='#9a9284')
    ts = wt('smelled')
    walking = t < ts - 0.6
    px = 300 + 70 * min(t - t0, ts - 0.6 - t0)
    f = person(px, GROUND - 130, 1.05, 1, '#3f6e8f', walk_pose(t * 1.2, 0.8) if walking else standing(),
               eyes='closed' if not walking else 'open', mouth='smile' if not walking else 'flat', hat='hair')
    if not walking:
        f.pose['head'] = -0.25
    f.draw(cv)
    r = random.Random(8)
    amt = seg(t, wt('summer') - 0.4, wt('summer') + 0.6)
    for i in range(9):
        ph = (t * 0.35 + i / 9) % 1.0
        sx = r.uniform(80, 1000)
        q = skia.Path(); y0 = GROUND + 40 - ph * 520
        q.moveTo(sx, y0)
        for k in range(1, 6):
            q.lineTo(sx + 26 * math.sin(k * 1.7 + t * 2 + i), y0 - k * 34)
        cv.drawPath(q, paint(MOL_H, 0.8 * amt * math.sin(ph * math.pi), stroke=12))
        cv.drawPath(q, paint(MOL_M, 0.5 * amt * math.sin(ph * math.pi), stroke=4))
    stamp(cv, 'DECADES LATER', t, wt('decades') - 0.05, 330, 110, '#ffffff')
    if t > te:
        u = seg(t, te, te + 0.4)
        cv.drawRect(skia.Rect.MakeWH(W, H), paint('#120a05', 0.88 * u))
        draw_text(cv, 'THE GREAT', W / 2, 760, TF_TITLE, 120, '#f3ede2', u, stroke=10)
        draw_text(cv, 'MOLASSES FLOOD', W / 2, 900, TF_TITLE, 140, MOL_H, u, stroke=12)
        draw_text(cv, 'BOSTON, 1919', W / 2, 1010, TF_TITLE, 70, '#f3ede2', u, stroke=8)
    vignette(cv, 0.4)


SCENES = [
    (0.00, 4.86, sA, None),
    (4.86, 12.02, sB, 'fade'),
    (12.02, 15.21, sC, 'fade'),
    (15.21, 19.94, sD, 'fade'),
    (19.94, 26.02, sE, 'fade'),
    (26.02, 35.77, sF, 'fade'),
    (35.77, 41.63, sG, 'fade'),
    (41.63, 45.03, sH, 'fade'),
    (45.03, 53.83, sI, 'fade'),
    (53.83, 57.51, sJ, 'fade'),
    (57.51, DUR + 0.5, sK, 'fade'),
]
NO_CAPTIONS = [(63.6, DUR + 1)]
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
        captions(cv, t, TM['lines'])
