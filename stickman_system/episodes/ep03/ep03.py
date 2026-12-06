"""Episode 3: Falling into a black hole (65 s)."""
import json, math, random, sys
sys.path.insert(0, '/home/claude/ep')
import skia
from stick import *

TM = json.load(open('/home/claude/ep3/timings.json'))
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


SUIT = '#e6eaef'
_SR = random.Random(5)
STARS = [(_SR.uniform(-800, 1900), _SR.uniform(-800, 2700), _SR.uniform(0.6, 3.2), _SR.random()) for _ in range(520)]


def space(cv, t, cam=None, depth=0.25, tint='#1a1430'):
    cv.clear(C('#04040a'))
    cv.drawCircle(300, 600, 900, paint(shader=radial(300, 600, 900, [(0, tint, 0.55), (1, tint, 0)])))
    cv.drawCircle(900, 1500, 800, paint(shader=radial(900, 1500, 800, [(0, '#0f2440', 0.5), (1, '#0f2440', 0)])))
    cv.save()
    if cam:
        cam.apply(cv, depth)
    for x, y, r, p in STARS:
        tw = 0.55 + 0.45 * math.sin(t * (1 + 2 * p) + p * 40)
        cv.drawCircle(x, y, r, paint('#ffffff', 0.35 + 0.6 * tw * p))
    cv.restore()


def black_hole(cv, x, y, R, t, disk=1.0, a=1.0):
    """Black hole with glowing accretion disk and lensed ring."""
    cv.drawCircle(x, y, R * 3.2, paint(shader=radial(x, y, R * 3.2, [(0, '#ff9a3c', 0.35 * a * disk), (0.5, '#a3361a', 0.12 * a * disk), (1, '#000000', 0)])))
    # lensed back of the disk, arching over the top
    if disk > 0:
        for i in range(4):
            rr = R * (1.25 + 0.12 * i)
            arc = skia.Path(); arc.addArc(skia.Rect.MakeXYWH(x - rr, y - rr, rr * 2, rr * 2), 180, 180)
            cv.drawPath(arc, paint(mix('#fff1c4', '#ff7a1f', i / 3), 0.85 * a * disk, stroke=R * 0.12, blur=R * 0.03))
        # back half of the flat disk
        for i in range(5):
            w_ = R * (3.2 - 0.35 * i); h_ = R * (0.55 - 0.06 * i)
            back = skia.Path(); back.addArc(skia.Rect.MakeXYWH(x - w_, y - h_, w_ * 2, h_ * 2), 180, 180)
            cv.drawPath(back, paint(mix('#ffd27a', '#c2401a', i / 4), 0.8 * a * disk, stroke=R * 0.16))
    cv.drawCircle(x, y, R, paint('#000000', a))
    cv.drawCircle(x, y, R * 1.03, paint('#ffe7b0', 0.9 * a * max(disk, 0.3), stroke=R * 0.035))
    if disk > 0:
        for i in range(5):
            w_ = R * (3.2 - 0.35 * i); h_ = R * (0.55 - 0.06 * i)
            front = skia.Path(); front.addArc(skia.Rect.MakeXYWH(x - w_, y - h_, w_ * 2, h_ * 2), 0, 180)
            cv.drawPath(front, paint(mix('#fff4d0', '#d2501f', i / 4), 0.95 * a * disk, stroke=R * 0.18))
        r = random.Random(3)
        for i in range(40):  # streaks orbiting in the disk
            ang = (r.random() * 6.283 + t * (0.6 + 1.6 * r.random()))
            w_ = R * r.uniform(1.6, 3.1); h_ = w_ * 0.17
            px, py = x + math.cos(ang) * w_, y + math.sin(ang) * h_
            if math.sin(ang) < 0 and abs(px - x) < R:
                continue
            cv.drawCircle(px, py, R * 0.025, paint('#fffbe8', 0.8 * a * disk, blend='add'))


def astronaut(x, y, s, face=1, eyes='open', mouth='flat', brow=0.0, pose=None, alpha=1.0, red=0.0):
    col = mix(SUIT, '#b3261e', red)
    f = Fig(x, y, s, face, col, None, None, eyes=eyes, mouth=mouth, brow=brow, pose=pose, alpha=alpha)
    if red > 0:
        f.skin = mix(SKIN, '#e0705a', red); f.ink = mix(INK, '#3a0a08', red)
    return f


def draw_astro(cv, f, red=0.0):
    f.draw(cv)
    hx, hy = f.J['head']
    r = 34 * f.s
    cv.drawCircle(hx, hy, r * 1.45, paint(mix('#9fd3ff', '#ff8a7a', red), 0.18 * f.alpha))
    cv.drawCircle(hx, hy, r * 1.45, paint(mix('#d8ecff', '#ffb0a0', red), 0.9 * f.alpha, stroke=4 * f.s))
    cv.drawLine(hx - r * 0.7, hy - r * 1.0, hx - r * 0.2, hy - r * 1.3, paint('#ffffff', 0.7 * f.alpha, stroke=5 * f.s))
    nx, ny = f.J['neck']
    hip = f.J['hip']
    bx, by = lerp(nx, hip[0], 0.35) - f.face * 26 * f.s, lerp(ny, hip[1], 0.35)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx - 18 * f.s, by - 30 * f.s, 36 * f.s, 60 * f.s), 8 * f.s, 8 * f.s), paint(shade(f.uniform, 0.15), f.alpha))


def float_pose(t, k=1.0):
    p = standing()
    p['arm_f'] = (1.3 + 0.2 * math.sin(t * 1.3) * k, 0.6); p['arm_b'] = (1.0 + 0.2 * math.sin(t * 1.1 + 1) * k, 0.7)
    p['leg_f'] = (0.25 + 0.1 * math.sin(t), 0.35); p['leg_b'] = (-0.15, 0.4)
    return p


def stretched(cv, cx, cy, k, fn):
    """Draw fn() stretched vertically by k around (cx, cy) (spaghettification)."""
    cv.save(); cv.translate(cx, cy); cv.scale(1 / math.sqrt(k), k); cv.translate(-cx, -cy)
    fn(); cv.restore()


# ------------------------------------------------------------------ A: hook
def sA(cv, t):
    cam = Cam(540, 960, 1.0 + 0.08 * t)
    space(cv, t, cam)
    cv.save(); cam.apply(cv)
    black_hole(cv, 540, 1450, 210, t)
    k = 1 + 2.4 * e_in(seg(t, wt('stretched') - 0.2, 4.85))
    f = astronaut(540, 820, 1.4, 1, eyes='wide', mouth='open', brow=-0.6, pose=float_pose(t))
    if t > wt('crushed') - 0.1 and t < wt('stretched') - 0.2:
        f.eyes, f.mouth = 'open', 'grit'
    stretched(cv, 540, 900, k, lambda: draw_astro(cv, f))
    cv.restore()
    if wt('crushed') - 0.1 < t < wt("You'd") + 0.1:
        u = seg(t, wt('crushed') - 0.1, wt('crushed') + 0.1)
        draw_text(cv, 'CRUSHED?', W / 2, 420, TF_TITLE, 140, '#ffffff', u, stroke=12)
        cv.drawLine(W / 2 - 260, 380, W / 2 + 260, 330, paint('#d42f2f', u, stroke=18))
    vignette(cv, 0.6)


# ------------------------------------------------------------------ B: event horizon
def sB(cv, t):
    cam = Cam(540, 960, 1.0 + 0.06 * seg(t, 4.85, 12.45))
    space(cv, t, cam)
    cv.save(); cam.apply(cv)
    x, y, R = 540, 1000, 260
    black_hole(cv, x, y, R, t)
    th = wt('event')
    if t > th - 0.2:
        u = e_out(seg(t, th - 0.2, th + 0.5))
        dash = paint('#7fd3ff', u, stroke=7)
        dash.setPathEffect(skia.DashPathEffect.Make([26, 18], (t * 40) % 44))
        cv.drawCircle(x, y, R * 1.55 * (1.2 - 0.2 * u), dash)
    # beams of light bending in and vanishing
    tl = wt('light')
    for i in range(6):
        t0 = tl - 0.9 + i * 0.18
        u = seg(t, t0, t0 + 1.1)
        if 0 < u < 1:
            ang = -2.6 + i * 0.35
            sx_, sy_ = x + math.cos(ang) * 1100, y + math.sin(ang) * 1100
            pts = []
            for j in range(30):
                v = j / 29 * u
                rr = 1100 * (1 - v) + R * 0.9 * v
                aa = ang + 1.6 * v * v
                pts.append((x + math.cos(aa) * rr, y + math.sin(aa) * rr))
            p, _, _ = poly_path(pts)
            cv.drawPath(p, paint('#fff6cf', 0.9 * (1 - u * 0.3), stroke=8, blend='add'))
    cv.restore()
    if t > th - 0.2:
        stamp(cv, 'EVENT HORIZON', t, th - 0.2, 470, 120, '#7fd3ff', under='#1d6aa8')
    vignette(cv, 0.6)


# ------------------------------------------------------------------ C: feet first
def arrow_down(cv, x, y, L, w, col, a=1.0):
    cv.drawLine(x, y, x, y + L, paint(INK, a, stroke=w + 8))
    cv.drawLine(x, y, x, y + L, paint(col, a, stroke=w))
    p = skia.Path(); p.moveTo(x - w * 1.6, y + L); p.lineTo(x + w * 1.6, y + L); p.lineTo(x, y + L + w * 2.2); p.close()
    cv.drawPath(p, paint(INK, a, stroke=6)); cv.drawPath(p, paint(col, a))


def sC(cv, t):
    cam = Cam(540, 960, 1.0)
    space(cv, t, cam)
    cv.save(); cam.apply(cv)
    black_hole(cv, 540, 1850, 330, t)
    y = 780 + 60 * seg(t, 12.45, 17.15)
    f = astronaut(540, y, 1.55, 1, eyes='wide', mouth='flat', brow=-0.3, pose=float_pose(t, 0.5))
    draw_astro(cv, f)
    tf = wt('feet', 1)
    if t > tf - 0.3:
        u = e_out(seg(t, tf - 0.3, tf + 0.3))
        arrow_down(cv, 760, y + 120, 360 * u, 30, '#ff5a3a')
        draw_text(cv, 'FEET', 900, y + 330, TF_TITLE, 90, '#ff8a6a', u, stroke=10)
    th = wt('head')
    if t > th - 0.3:
        u = e_out(seg(t, th - 0.3, th + 0.2))
        arrow_down(cv, 320, y - 260, 120 * u, 18, '#ffd84a')
        draw_text(cv, 'HEAD', 190, y - 290, TF_TITLE, 80, '#ffd84a', u, stroke=10)
    cv.restore()
    vignette(cv, 0.6)


# ------------------------------------------------------------------ D: spaghettification
def sD(cv, t):
    cam = Cam(540, 960, 1.0)
    space(cv, t, cam)
    cv.save(); cam.apply(cv)
    black_hole(cv, 540, 1900, 360, t)
    k = 1 + 0.9 * e_io(seg(t, wt('Longer'), wt('longer') + 0.4)) + 1.6 * e_io(seg(t, wt('Thinner'), wt('thinner') + 0.5)) + 1.2 * seg(t, 21.2, 24.2)
    f = astronaut(540, 700, 1.5, 1, eyes='wide', mouth='open', brow=-0.8, pose=float_pose(t, 0.3))
    stretched(cv, 540, 760, k, lambda: draw_astro(cv, f))
    cv.restore()
    if t > wt('spaghettification') - 0.1:
        stamp(cv, 'SPAGHETTIFICATION', t, wt('spaghettification') - 0.1, 360, 112, '#ffd84a', under='#d42f2f')
    vignette(cv, 0.6)


# ------------------------------------------------------------------ E: small black hole — torn apart
def sE(cv, t):
    cam = Cam(540, 960, 1.0 + 0.1 * seg(t, 24.2, 29.45))
    space(cv, t, cam, tint='#2a1020')
    cv.save(); cam.apply(cv)
    bx, by = 540, 1150
    black_hole(cv, bx, by, 70, t, disk=0.8)
    draw_text(cv, 'SMALL BLACK HOLE', bx, by + 300, TF_LABEL, 46, '#ffffff', seg(t, 24.4, 24.8), stroke=8)
    ta = wt('torn')
    if t < ta:
        y = lerp(450, 880, seg(t, 24.2, ta))
        k = 1 + 3.0 * e_in(seg(t, 25.5, ta))
        f = astronaut(bx, y, 1.2, 1, eyes='wide', mouth='open', brow=-0.8, pose=float_pose(t, 0.3))
        stretched(cv, bx, y + 60, k, lambda: draw_astro(cv, f))
    else:
        dt = t - ta
        r = random.Random(7)
        for i in range(60):
            a0 = r.uniform(0, 6.283)
            rad = lerp(r.uniform(150, 420), 60, seg(dt, 0, 2.5 + r.random()))
            ang = a0 + dt * (1.5 + 3 * (1 - rad / 420))
            px, py = bx + math.cos(ang) * rad, by + math.sin(ang) * rad * 0.35 - 40
            col = [SUIT, '#9fd3ff', SKIN, '#b3261e'][i % 4]
            cv.drawCircle(px, py, r.uniform(4, 11), paint(col, 1 - seg(dt, 2.0, 3.0)))
    cv.restore()
    if t > ta - 0.05:
        stamp(cv, 'TORN APART', t, ta - 0.05, 420, 140, '#ff8a6a', under='#d42f2f')
    vignette(cv, 0.65)


# ------------------------------------------------------------------ F: stars ripped into streams
def sF(cv, t):
    cam = Cam(540, 960, 1.0)
    space(cv, t, cam, tint='#2a1a10')
    cv.save(); cam.apply(cv)
    bx, by = 600, 1050
    black_hole(cv, bx, by, 150, t)
    u = seg(t, 29.45, 35.1)
    def P(v):
        ang = -2.4 + 5.2 * v + t * 0.15
        rad = lerp(950, 210, v)
        return bx + math.cos(ang) * rad, by + math.sin(ang) * rad * 0.55
    us = 0.92 * e_io(u)
    tail0 = max(0.0, us - 0.55 * seg(u, 0.1, 0.6) - 0.02)
    pts = [P(lerp(tail0, us, j / 49)) for j in range(50)]
    if us - tail0 > 0.03:
        p, _, _ = poly_path(pts)
        cv.drawPath(p, paint('#ffb347', 0.35, stroke=80, blur=22, blend='add'))
        cv.drawPath(p, paint('#fff1c4', 0.95, stroke=20 * (1 - 0.4 * u)))
    sx_, sy_ = P(us)
    srad = 100 * (1 - 0.75 * u)
    cv.drawCircle(sx_, sy_, srad * 2.4, paint(shader=radial(sx_, sy_, srad * 2.4, [(0, '#fff6d8', 0.9), (1, '#ffb347', 0)]), blend='add'))
    cv.drawCircle(sx_, sy_, srad, paint('#fff3c8'))
    cv.restore()
    draw_text(cv, 'A STAR, SHREDDED', W / 2, 400, TF_TITLE, 110, '#ffffff', seg(t, wt('stars') - 0.1, wt('stars') + 0.2), stroke=12)
    vignette(cv, 0.6)


# ------------------------------------------------------------------ G: bigger = gentler; Sagittarius A*
def meter(cv, x, y, val, label, col):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 40, y - 400, 80, 400), 40, 40), paint('#1d1d26'))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 40, y - 400 * val, 80, 400 * val), 40, 40), paint(col))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 40, y - 400, 80, 400), 40, 40), paint('#ffffff', stroke=5))
    draw_text(cv, label, x, y + 70, TF_LABEL, 40, '#ffffff', 1, stroke=7)


def sG(cv, t):
    tg = wt('galaxy')
    cam = Cam(540, 960, 1.0)
    space(cv, t, cam)
    if t < tg - 0.5:
        u = seg(t, 35.1, 36.0)
        black_hole(cv, 290, 760, 55, t, a=u)
        black_hole(cv, 790, 760, 190, t, a=u)
        tb = wt('gentler')
        meter(cv, 290, 1450, lerp(0.15, 0.95, seg(t, 36.3, 37.3)), 'STRETCH', '#ff5a3a')
        meter(cv, 790, 1450, lerp(0.15, 0.12, seg(t, 36.3, 37.3)), 'STRETCH', '#7fd3ff')
        draw_text(cv, 'SMALL', 290, 1000, TF_TITLE, 80, '#ff8a6a', u, stroke=10)
        draw_text(cv, 'GIANT', 790, 1060, TF_TITLE, 80, '#7fd3ff', u, stroke=10)
    else:
        u = e_out(seg(t, tg - 0.5, tg + 0.6))
        cv.save(); cv.translate(540, 980); cv.rotate(t * 4); cv.scale(1, 0.55)
        for arm in range(4):
            pts = [(math.cos(arm * math.pi / 2 + v * 4) * (30 + 560 * v), math.sin(arm * math.pi / 2 + v * 4) * (30 + 560 * v)) for v in [i / 60 for i in range(61)]]
            p, _, _ = poly_path(pts)
            cv.drawPath(p, paint('#b9c8ff', 0.35 * u, stroke=90, blur=30, blend='add'))
            cv.drawPath(p, paint('#e8eeff', 0.5 * u, stroke=16, blur=4, blend='add'))
        cv.restore()
        cv.drawCircle(540, 980, 200 * u, paint(shader=radial(540, 980, 200 * u + 1, [(0, '#fff2c8', 0.9), (1, '#ffb347', 0)]), blend='add'))
        z = e_in(seg(t, tg + 0.8, 43.3))
        if z > 0:
            black_hole(cv, 540, 980, 20 + 300 * z, t, a=z)
        draw_text(cv, 'SAGITTARIUS A*', W / 2, 420, TF_TITLE, 110, '#ffffff', seg(t, tg - 0.3, tg), stroke=12)
        if t > wt('four') - 0.15:
            n = int(4_000_000 * e_out(seg(t, wt('four') - 0.15, wt('suns') + 0.2)))
            stamp(cv, f'{n:,} SUNS', t, wt('four') - 0.15, 1580, 120, '#ffd84a', under='#d42f2f')
    vignette(cv, 0.6)


# ------------------------------------------------------------------ H: crossing a giant one, calmly
def sH(cv, t):
    tc = wt('cross'); tf = wt('first')
    cam = Cam(540, 960, 1.0 + 0.5 * e_in(seg(t, tf - 0.2, 48.7)))
    space(cv, t, cam)
    cv.save(); cam.apply(cv)
    black_hole(cv, 540, 2400, 1400, t)
    y = lerp(700, 1000, seg(t, 43.3, 48.7))
    f = astronaut(540, y, 1.4, 1, eyes='open', mouth='flat', pose=float_pose(t, 0.6))
    draw_astro(cv, f)
    if t > tc:
        u = seg(t, tc, tc + 0.6)
        dash = paint('#7fd3ff', u, stroke=6); dash.setPathEffect(skia.DashPathEffect.Make([26, 18], (t * 40) % 44))
        cv.drawCircle(540, 2400, 1400 * 1.25 - 300 * seg(t, tc, tf), dash)
    cv.restore()
    if t > wt('nothing') - 0.1:
        draw_text(cv, 'NO RETURN', W / 2, 420, TF_TITLE, 120, '#7fd3ff', seg(t, wt('nothing') - 0.1, wt('nothing') + 0.2), stroke=12)
    if t > tf - 0.1:
        cv.drawRect(skia.Rect.MakeWH(W, H), paint('#000000', 0.5 * seg(t, tf - 0.1, 48.6)))
    vignette(cv, 0.7)


# ------------------------------------------------------------------ I: the watcher's view
def clock(cv, x, y, r, ang, a=1.0, red=0.0):
    cv.drawCircle(x, y, r, paint('#f3ede2', a)); cv.drawCircle(x, y, r, paint(INK, a, stroke=8))
    for i in range(12):
        aa = i / 12 * 6.283
        cv.drawLine(x + math.cos(aa) * r * 0.8, y + math.sin(aa) * r * 0.8, x + math.cos(aa) * r * 0.92, y + math.sin(aa) * r * 0.92, paint(INK, a, stroke=6))
    cv.drawLine(x, y, x + math.cos(ang - math.pi / 2) * r * 0.75, y + math.sin(ang - math.pi / 2) * r * 0.75, paint(mix('#d42f2f', '#7a1010', red), a, stroke=10))
    cv.drawCircle(x, y, 10, paint(INK, a))


def sI(cv, t):
    cam = Cam(540, 960, 1.0)
    space(cv, t, cam)
    cv.save(); cam.apply(cv)
    black_hole(cv, 700, 1150, 330, t)
    red = e_io(seg(t, wt('fade') - 0.1, wt('red') + 0.4))
    slow = e_io(seg(t, wt('clock') - 0.3, wt('freeze') + 0.3))
    # astronaut approaches the edge and freezes
    pos = 1 - math.exp(-(t - 48.7) * 1.2 * (1 - 0.9 * slow))
    ax, ay = lerp(1000, 980, pos), lerp(500, 820, pos)
    f = astronaut(ax, ay, 0.8 * (1 - 0.25 * pos), -1, eyes='open', mouth='flat', pose=float_pose(t * (1 - slow), 0.5), red=red, alpha=1 - 0.35 * red)
    f.rot = -0.35; f.pivot = (ax, ay)
    draw_astro(cv, f, red)
    # the watcher's ship, far away
    sx_, sy_ = 230, 520
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(sx_ - 150, sy_ - 70, 300, 140), 70, 70), paint('#c9d1db'))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(sx_ - 150, sy_ - 70, 300, 140), 70, 70), paint(INK, stroke=6))
    cv.drawCircle(sx_ + 60, sy_, 42, paint('#8fd0ff')); cv.drawCircle(sx_ + 60, sy_, 42, paint(INK, stroke=5))
    cv.drawCircle(sx_ + 60, sy_ - 4, 22, paint(SKIN)); cv.drawCircle(sx_ + 60, sy_ - 4, 22, paint(INK, stroke=3))
    cv.drawCircle(sx_ + 68, sy_ - 6, 3.5, paint(INK)); cv.drawCircle(sx_ + 78, sy_ - 6, 3.5, paint(INK))
    flame = 30 + 10 * math.sin(t * 30)
    cv.drawCircle(sx_ - 170, sy_, flame, paint('#7fd3ff', 0.7, blend='add', blur=8))
    cv.restore()
    # the clock as the watcher sees it
    ang = (t - 48.7) * 6.0 * (1 - slow) + 6.0 * 0.3 * slow * 2
    clock(cv, 250, 1560, 130, ang, red=red)
    draw_text(cv, 'THEIR CLOCK', 250, 1760, TF_LABEL, 40, '#ffffff', 1, stroke=7)
    vignette(cv, 0.6)


# ------------------------------------------------------------------ J: no one knows
def sJ(cv, t):
    cv.clear(C('#000000'))
    u = seg(t, 57.0, 58.2)
    space(cv, t, Cam(540, 960, 1.0))
    cv.drawRect(skia.Rect.MakeWH(W, H), paint('#000000', 0.85 * (1 - seg(t, wt('Whatever') - 0.3, wt('Whatever') + 0.6))))
    q = seg(t, wt('knows') - 0.2, wt('knows') + 0.2)
    if t < wt('Whatever'):
        draw_text(cv, '?', W / 2, 1100, TF_TITLE, 520, '#ffffff', q * (0.85 + 0.15 * math.sin(t * 3)), stroke=0)
    else:
        z = e_out(seg(t, wt('Whatever') - 0.3, 64.0))
        black_hole(cv, 540, 980, 120 + 160 * z, t, a=z)
    if t > wt('Forever') - 0.1:
        stamp(cv, 'FOREVER.', t, wt('Forever') - 0.1, 1500, 140, '#ffffff', under='#d42f2f')
    if t > 64.4:
        uu = seg(t, 64.4, 65.1)
        cv.drawRect(skia.Rect.MakeWH(W, H), paint('#000000', 0.85 * uu))
        draw_text(cv, 'BLACK HOLES', W / 2, 980, TF_TITLE, 160, '#f3ede2', uu)
    vignette(cv, 0.5)


# ------------------------------------------------------------------ assembly
SCENES = [
    (0.00, 4.85, sA, None),
    (4.85, 12.45, sB, 'fade'),
    (12.45, 17.15, sC, 'fade'),
    (17.15, 24.20, sD, 'fade'),
    (24.20, 29.45, sE, 'fade'),
    (29.45, 35.10, sF, 'fade'),
    (35.10, 43.30, sG, 'fade'),
    (43.30, 48.65, sH, 'fade'),
    (48.65, 57.00, sI, 'fade'),
    (57.00, DUR + 0.5, sJ, 'fade'),
]
NO_CAPTIONS = []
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
