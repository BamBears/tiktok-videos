"""TEST t03: Thermopylae, black-silhouette heroic look (30 s). Sam, Dec 14 2026 (reference: outis.history Yi Sun-sin)."""
import json, math, os, random, sys
sys.path.insert(0, '/home/claude/ep')
import skia
from stick import *

HERE = os.path.dirname(os.path.abspath(__file__))
BLK = '#07070a'
GOLD = '#f0b84a'
RED = '#c8322a'
BAND = 1500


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


# ------------------------------------------------------------------ backdrop pieces
def gsky(cv, stops):
    cv.drawRect(skia.Rect.MakeWH(W, H), paint(shader=linear(0, 0, 0, 1500, [(p, c, 1) for p, c in stops])))


def sun(cv, x, y, r, col='#fff0c8', glow='#ffb060'):
    cv.drawCircle(x, y, r * 2.6, paint(shader=radial(x, y, r * 2.6, [(0, glow, 0.55), (1, glow, 0)])))
    cv.drawCircle(x, y, r, paint(col))


def hills(cv, base, amp, col, seed, n=16, x0=-80, x1=W + 80, a=1.0, bottom=H):
    r = random.Random(seed)
    pts = [(x0 + (x1 - x0) * i / n, base - amp * (0.25 + 0.75 * r.random())) for i in range(n + 1)]
    p = skia.Path(); p.moveTo(x0, bottom); p.lineTo(*pts[0])
    for i in range(1, len(pts)):
        mx = (pts[i - 1][0] + pts[i][0]) / 2
        p.quadTo(pts[i - 1][0], pts[i - 1][1], mx, (pts[i - 1][1] + pts[i][1]) / 2)
    p.lineTo(*pts[-1]); p.lineTo(x1, bottom); p.close()
    cv.drawPath(p, paint(col, a))


def cliff(cv, side, w, top, col=BLK, seed=1, jag=60):
    r = random.Random(seed)
    p = skia.Path()
    xs = 0 if side < 0 else W
    p.moveTo(xs, H)
    p.lineTo(xs, top)
    steps = 7
    for i in range(1, steps + 1):
        y = top + (BAND - top) * i / steps
        x = w * (1.0 - 0.15 * i / steps) + (r.random() - 0.5) * jag
        p.lineTo(xs - side * x, y)
    p.lineTo(xs - side * w * 0.85, H)
    p.close()
    cv.drawPath(p, paint(col))


def band(cv, col=BLK, y=BAND):
    p = skia.Path(); p.moveTo(0, H); p.lineTo(0, y + 20)
    p.quadTo(W * 0.25, y - 24, W * 0.5, y + 6); p.quadTo(W * 0.75, y + 30, W, y - 14); p.lineTo(W, H); p.close()
    cv.drawPath(p, paint(col))


def torch_glow(cv, x, y, r=90, a=0.6):
    cv.drawCircle(x, y, r, paint(shader=radial(x, y, r, [(0, '#ffb04a', a), (1, '#ff7a1a', 0)])))


def typed(cv, text, t, t0, x, y, size=44, col='#e9dfc9', cps=22):
    n = int(clamp((t - t0) * cps, 0, len(text)))
    if n <= 0:
        return
    draw_text(cv, text[:n], x, y, TF_LABEL, size, col, 1, stroke=6, align='left')


def counter(cv, val, y, label, t, t0, size=260, col=GOLD):
    u = e_back(seg(t, t0, t0 + 0.25), 2.0)
    cv.save(); cv.translate(W / 2, y); cv.scale(0.7 + 0.3 * u, 0.7 + 0.3 * u)
    draw_text(cv, str(val), 0, 0, TF_TITLE, size, col, min(1, u * 2), stroke=16, shadow=0.7)
    draw_text(cv, label, 0, size * 0.42, TF_TITLE, size * 0.3, '#ffffff', min(1, u * 2), stroke=9)
    cv.restore()


# ------------------------------------------------------------------ silhouettes
def hoplite(cv, x, y, s=1.0, face=1, t=0.0, ph=0.0, mode='stand', plume=RED, a=1.0, shield=True, spear=True):
    cv.save(); cv.translate(x, y); cv.scale(face * s, s)
    walk = math.sin((t * 5.5 + ph) * (1 if mode in ('walk', 'run') else 0.0)) if mode in ('walk', 'run') else 0.0
    bob = -4 * abs(walk)
    cv.translate(0, bob)
    c = paint(BLK, a)
    sw = 24 * walk
    cv.drawLine(-4, -98, -4 + sw, 0, paint(BLK, a, stroke=17)); cv.drawLine(6, -98, 6 - sw, 0, paint(BLK, a, stroke=17))
    cape = skia.Path(); fl = 14 * math.sin(t * 6 + ph)
    cape.moveTo(-10, -148); cape.lineTo(-62 - fl, -86); cape.lineTo(-48 - fl, -60); cape.lineTo(-8, -92); cape.close()
    cv.drawPath(cape, paint('#1a0b0c', a)); cv.drawPath(cape, paint(RED, 0.5 * a, stroke=3))
    tun = skia.Path(); tun.moveTo(-17, -104); tun.lineTo(17, -104); tun.lineTo(25, -66); tun.lineTo(-25, -66); tun.close(); cv.drawPath(tun, c)
    tor = skia.Path(); tor.moveTo(-22, -104); tor.lineTo(22, -104); tor.lineTo(20, -152); tor.lineTo(-20, -152); tor.close(); cv.drawPath(tor, c)
    cv.drawRect(skia.Rect.MakeXYWH(-23, -104, 46, 5), paint(RED, 0.9 * a))
    cv.drawRect(skia.Rect.MakeXYWH(-5, -164, 10, 14), c)
    cv.drawCircle(0, -176, 21, c)
    hl = skia.Path(); hl.moveTo(-22, -176); hl.quadTo(-22, -206, 4, -204); hl.quadTo(26, -200, 24, -170); hl.lineTo(18, -158); hl.lineTo(-14, -158); hl.close()
    cv.drawPath(hl, c)
    cr = skia.Path(); cr.moveTo(-14, -204); cr.quadTo(-12, -232, -46 - 4 * math.sin(t * 7 + ph), -196); cr.quadTo(-26, -204, -18, -194); cr.close()
    cv.drawPath(cr, paint(plume, a))
    if mode == 'raise':
        cv.drawLine(14, -142, 44, -214, paint(BLK, a, stroke=15))
        cv.drawLine(44, -214, 56, -330, paint('#2a2a30', a, stroke=5))
        tip = skia.Path(); tip.moveTo(56, -330); tip.lineTo(50, -352); tip.lineTo(62, -352); tip.close(); cv.drawPath(tip, paint('#c9c4b5', a))
        if shield:
            cv.drawCircle(-34, -112, 32, paint(BLK, a)); cv.drawCircle(-34, -112, 32, paint('#3a3a42', a, stroke=4))
    else:
        if shield:
            cx_ = 28 if mode != 'fight' else 38
            cv.drawCircle(cx_, -118, 46, paint(BLK, a)); cv.drawCircle(cx_, -118, 46, paint('#3d3d46', a, stroke=4))
            cv.drawCircle(cx_, -118, 30, paint('#24141a', a, stroke=3))
            lam = skia.Path(); lam.moveTo(cx_ - 12, -100); lam.lineTo(cx_, -136); lam.lineTo(cx_ + 12, -100)
            cv.drawPath(lam, paint(RED, 0.85 * a, stroke=5))
        if spear:
            if mode == 'fight':
                th = 10 * math.sin(t * 9 + ph)
                cv.drawLine(30, -126 + th, 150, -130 - th, paint('#2a2a30', a, stroke=5))
                tip = skia.Path(); tip.moveTo(150, -130 - th); tip.lineTo(176, -131 - th); tip.lineTo(150, -137 - th); tip.close(); cv.drawPath(tip, paint('#c9c4b5', a))
            else:
                cv.drawLine(44, -20, 54, -300, paint('#2a2a30', a, stroke=5))
                tip = skia.Path(); tip.moveTo(54, -300); tip.lineTo(49, -322); tip.lineTo(59, -322); tip.close(); cv.drawPath(tip, paint('#c9c4b5', a))
    cv.restore()


def persian(cv, x, y, s=0.5, face=-1, t=0.0, ph=0.0, a=1.0, col=BLK, bow=False):
    cv.save(); cv.translate(x, y); cv.scale(face * s, s)
    walk = math.sin(t * 6 + ph)
    c = paint(col, a)
    cv.drawLine(-3, -90, -3 + 16 * walk, 0, paint(col, a, stroke=15)); cv.drawLine(5, -90, 5 - 16 * walk, 0, paint(col, a, stroke=15))
    rb = skia.Path(); rb.moveTo(-16, -150); rb.lineTo(16, -150); rb.lineTo(24, -40); rb.lineTo(-24, -40); rb.close(); cv.drawPath(rb, c)
    cv.drawCircle(0, -170, 18, c)
    ct = skia.Path(); ct.moveTo(-16, -176); ct.lineTo(-8, -212); ct.lineTo(10, -208); ct.lineTo(16, -176); ct.close(); cv.drawPath(ct, c)
    if bow:
        bp = skia.Path(); bp.moveTo(34, -190); bp.quadTo(70, -130, 34, -70); cv.drawPath(bp, paint(col, a, stroke=6)); cv.drawLine(34, -190, 34, -70, paint(col, 0.6 * a, stroke=2))
    else:
        cv.drawLine(30, -50, 40, -260, paint(col, a, stroke=5))
        cv.drawCircle(18, -118, 26, c)
    cv.restore()


def horde(cv, t, x0, x1, y0, rows, dy, sc0, sc1, seed=1, face=-1, col=BLK, flags=True, move=0.0, density=62):
    r = random.Random(seed)
    for row in range(rows):
        k = row / max(1, rows - 1)
        sc = lerp(sc0, sc1, k)
        yy = y0 + row * dy
        step = density * sc / 0.5 * 0.9
        x = x0 + (row % 2) * step / 2
        while x < x1:
            j = r.random()
            persian(cv, x + move * (0.5 + k), yy + 6 * math.sin(t * 5 + x), sc, face, t, j * 6, 1.0, col, bow=(j > 0.8))
            x += step * (0.8 + 0.4 * r.random())
    if flags:
        for i in range(7):
            fx = x0 + (x1 - x0) * (i + 0.5) / 7
            cv.drawLine(fx, y0 - 200 * sc0 - 40, fx, y0 + 20, paint(BLK, 1, stroke=5))
            fl = skia.Path(); fy = y0 - 200 * sc0 - 40; w = 40 + 8 * math.sin(t * 5 + i)
            fl.moveTo(fx, fy); fl.lineTo(fx + w, fy + 12 + 4 * math.sin(t * 6 + i)); fl.lineTo(fx, fy + 38); fl.close()
            cv.drawPath(fl, paint(RED, 0.9))


def arrows(cv, t, n, x0, x1, ytop, ybot, seed=2, a=0.8, spd=1.4, slant=0.35):
    r = random.Random(seed)
    for i in range(n):
        ph = (t * spd * (0.7 + 0.6 * r.random()) + r.random()) % 1
        x = x0 + (x1 - x0) * r.random()
        y = lerp(ytop, ybot, ph)
        dx = slant * 60
        cv.drawLine(x - ph * 120 * slant, y, x - ph * 120 * slant + dx * 0.4, y + 56, paint('#0a0a0c', a, stroke=4))


def stars(cv, n=60, seed=5, ymax=800, a=0.8, t=0):
    r = random.Random(seed)
    for i in range(n):
        cv.drawCircle(r.random() * W, r.random() * ymax, 1.5 + r.random() * 2, paint('#fff4d8', a * (0.6 + 0.4 * math.sin(t * 2 + i))))


