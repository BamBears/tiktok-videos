"""TEST t03: Thermopylae, black-silhouette heroic look (30 s). Sam, Dec 14 2026 (reference: outis.history Yi Sun-sin)."""
import json, math, os, random, sys
sys.path.insert(0, '/home/claude/ep')
import skia
from stick import *

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
AUD = TM['duration']
TEND = AUD + 0.02
DUR = AUD + 1.8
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


# ------------------------------------------------------------------ scenes
T_BC = wt('bc'); T_THREE = wt('three'); T_THOU = wt('thousands'); T_PASS = wt('pass')
T_AG = wt('against'); T_GIANT = wt('giant'); T_XERX = wt('xerxes')
T_TWO = wt('two'); T_WAVE0 = wt('wave', 0); T_WAVE1 = wt('wave', 1)
T_THEN = wt('then'); T_EPH = wt('ephialtes'); T_SECRET = wt('secret'); T_BEH = wt('behind')
T_LEO = wt('leonidas', 1); T_HOME = wt('home'); T_STAYED = wt('stayed'); T_REF = wt('refused')
T_DIED = wt('died'); T_BOUGHT = wt('bought'); T_SURV = wt('survive')


def sA(cv, t):  # 0 - 3.2 establishing sunset over the Persian plain
    gsky(cv, [(0, '#22101e'), (0.4, '#7c2a2c'), (0.7, '#d9702c'), (0.9, '#f4b266')])
    cv.save(); push(cv, t, 0, 3.4, 1.0, 1.12, 700, 900)
    sun(cv, 700, 900, 120)
    hills(cv, 1010, 160, '#3d1a22', 11, 12); hills(cv, 1120, 120, '#24101a', 12, 14)
    horde(cv, t, 560, 1160, 1130, 4, 22, 0.16, 0.2, seed=3, flags=True, density=40)
    hills(cv, 1240, 80, '#14090f', 13, 12)
    cv.restore()
    cliff(cv, -1, 130, 900, seed=2); cliff(cv, 1, 110, 1000, seed=3)
    for i in range(5):
        hoplite(cv, 120 + i * 70, 1480 + 6 * (i % 2), 0.72, 1, t, i, 'stand')
    band(cv)
    typed(cv, 'Thermopylae, 480 BC', t, 0.25, 54, 150)
    embers(cv, t, 0, W, 1500, 30, seed=2, k=0.8)
    vignette(cv, 0.6)


def sB(cv, t):  # 3.2 - 5.6 Leonidas, 300 counter
    gsky(cv, [(0, '#220f1c'), (0.45, '#8a2e2a'), (0.75, '#e07a30'), (1, '#f6bd72')])
    cv.save(); push(cv, t, 3.2, 5.8, 1.0, 1.18, 540, 1000)
    sun(cv, 540, 980, 150)
    hills(cv, 1180, 220, '#4a1d24', 21, 10); hills(cv, 1290, 140, '#240f18', 22, 12)
    for i in range(9):
        hoplite(cv, 130 + i * 106, 1470, 0.78, 1, t, i, 'stand', a=0.95)
    hoplite(cv, 540, 1500, 2.5, 1, t, 0, 'raise')
    cv.restore()
    band(cv)
    counter(cv, int(300 * e_out(seg(t, T_THREE, T_THREE + 0.9))), 520, 'SPARTANS', t, T_THREE - 0.1, 260)
    if t > T_THOU - 0.05:
        stamp(cv, '+ ~7,000 GREEKS', t, T_THOU - 0.05, 790, 64, '#ffffff', under=RED)
    vignette(cv, 0.6)


def sC(cv, t):  # 5.6 - 7.27 narrow pass
    gsky(cv, [(0, '#1b0e1c'), (0.4, '#6e2a30'), (0.7, '#d8742e'), (1, '#f2b068')])
    cv.save(); push(cv, t, 5.6, 7.4, 1.0, 1.25, 540, 1000)
    sun(cv, 540, 1050, 130)
    hills(cv, 1220, 200, '#35171f', 31, 10)
    cliff(cv, -1, 420, 380, seed=5, jag=90); cliff(cv, 1, 420, 440, seed=6, jag=90)
    for i in range(6):
        hoplite(cv, 410 + i * 50, 1500 - 6 * (i % 2), 0.8, 1, t, i, 'stand')
    cv.restore()
    band(cv)
    typed(cv, 'The narrow pass', t, T_PASS - 0.7, 54, 150)
    stamp(cv, 'ONLY A FEW CAN FIGHT AT ONCE', t, T_PASS + 0.05, 560, 54, '#ffffff', under=RED) if False else None
    vignette(cv, 0.6)


def sD(cv, t):  # 7.27 - 10.53 the giant Persian army
    gsky(cv, [(0, '#18101c'), (0.35, '#5c2430'), (0.65, '#b95a2c'), (1, '#e9a35c')])
    cv.save(); push(cv, t, 7.2, 10.6, 1.0, 1.2, 540, 1100, 0)
    sun(cv, 300, 900, 90, glow='#ff9a50')
    hills(cv, 1000, 150, '#4a1d26', 41, 14)
    horde(cv, t, -60, W + 80, 1020, 3, 30, 0.2, 0.26, seed=7, density=36, move=-30 * seg(t, 7.2, 10.5))
    horde(cv, t, -40, W + 60, 1140, 4, 52, 0.34, 0.5, seed=8, density=50, move=-50 * seg(t, 7.2, 10.5), flags=False)
    horde(cv, t, -30, W + 40, 1360, 3, 70, 0.7, 0.9, seed=9, density=70, move=-80 * seg(t, 7.2, 10.5), flags=False)
    cv.restore()
    band(cv)
    stamp(cv, "XERXES' ARMY", t, T_XERX - 0.1, 520, 130, '#ffffff', under=RED)
    embers(cv, t, 0, W, 1500, 20, seed=4, k=0.7)
    vignette(cv, 0.6)


def sE(cv, t):  # 10.53 - 12.45 the clash, wave after wave
    gsky(cv, [(0, '#1c1020'), (0.45, '#5a2630'), (0.75, '#c35a2a'), (1, '#e69a58')])
    cv.save(); push(cv, t, 10.5, 12.5, 1.0, 1.15, 400, 1200, 8)
    sun(cv, 820, 950, 100)
    hills(cv, 1100, 160, '#3a1a22', 51, 12)
    wv = (t - 10.53) * 1.9
    for k in range(3):
        for i in range(5):
            px = 1200 - ((wv * 280 + k * 330 + i * 54) % 1100)
            persian(cv, px, 1500 - 8 * (i % 2), 0.7, -1, t, i + k)
    for i in range(4):
        hoplite(cv, 150 + i * 105, 1500 - 5 * (i % 2), 1.0, 1, t, i, 'fight')
    explosion_sparks = [(0.6, 1.3), (0.9, 1.6)]
    cv.restore()
    band(cv)
    arrows(cv, t, 22, 0, W, 300, 1400, seed=6, a=0.6)
    lab = '1' if t < wt('wave', 0) + 0.4 else ('2' if t < wt('wave', 1) + 0.4 else '3')
    stamp(cv, 'WAVE ' + lab, t, 10.55, 520, 150, '#ffffff', under=RED, rot=-3)
    vignette(cv, 0.6)


def sF(cv, t):  # 12.45 - 14.62 shield wall holds, arrows
    gsky(cv, [(0, '#150b18'), (0.4, '#4c1f2a'), (0.75, '#b0502a'), (1, '#dd8a50')])
    cv.save(); push(cv, t, 12.4, 14.7, 1.0, 1.3, 330, 1250, 10)
    hills(cv, 1130, 150, '#33161e', 61, 12)
    for i in range(6):
        hoplite(cv, 120 + i * 100, 1500, 1.25, 1, t, i, 'fight')
    for i in range(4):
        persian(cv, 880 + (i % 2) * 90 + 20 * math.sin(t * 8 + i), 1500 - 20 * (i // 2), 0.95, -1, t, i * 2)
    cv.restore()
    band(cv)
    arrows(cv, t, 46, 0, W, 100, 1450, seed=8, a=0.85, spd=1.8)
    stamp(cv, 'DAY 2', t, wt('days') - 0.05 if False else T_TWO + 1.9, 520, 150, GOLD, under=RED, rot=-3)
    vignette(cv, 0.65)


def sG(cv, t):  # 14.62 - 17.5 night, the traitor on the mountain path
    gsky(cv, [(0, '#07080f'), (0.5, '#141a2a'), (1, '#2a3048')])
    stars(cv, 70, 5, 800, 0.9, t)
    cv.drawCircle(820, 330, 90, paint(shader=radial(820, 330, 240, [(0, '#c8d4ff', 0.35), (1, '#c8d4ff', 0)])))
    cv.drawCircle(820, 330, 70, paint('#eef2ff'))
    cv.save(); push(cv, t, 14.6, 17.6, 1.0, 1.2, 540, 1100)
    hills(cv, 900, 260, '#0d1220', 71, 10); hills(cv, 1100, 240, '#070a12', 72, 9)
    pth = skia.Path(); pth.moveTo(60, 1500); pth.quadTo(500, 1350, 380, 1220); pth.quadTo(250, 1100, 700, 1000); pth.quadTo(900, 950, 960, 800)
    cv.drawPath(pth, paint('#1a2236', 0.9, stroke=18))
    prog = e_io(seg(t, 14.7, 19.0))
    for i in range(8):
        u = clamp(prog * 1.15 - i * 0.07, 0, 1)
        if u <= 0:
            continue
        # sample the path positions along a bezier approximation
        px = lerp(120, 940, u) + 60 * math.sin(u * 6 + i); py = lerp(1470, 820, u) - 100 * math.sin(u * 3.1)
        persian(cv, px, py, 0.34, 1, t, i, col='#04050a')
        torch_glow(cv, px + 14, py - 70, 50, 0.7)
    cv.restore()
    band(cv, '#04050a')
    if t > T_EPH:
        stamp(cv, 'EPHIALTES', t, T_EPH, 500, 120, '#ffffff', under=RED)
    if t > T_SECRET:
        stamp(cv, 'BETRAYED', t, T_SECRET + 0.2, 680, 90, RED, under=None)
    vignette(cv, 0.7)


def sH(cv, t):  # 17.5 - 20.28 torches wind behind the Greeks
    gsky(cv, [(0, '#06070e'), (0.5, '#101626'), (1, '#262c44')])
    stars(cv, 70, 9, 700, 0.9, t)
    cv.save(); push(cv, t, 17.4, 20.4, 1.2, 1.0, 540, 900)
    hills(cv, 800, 220, '#0d1220', 81, 9)
    for k in range(18):
        u = k / 18
        tx = 940 - u * 700 + 40 * math.sin(k)
        ty = 620 + u * 140 + 30 * math.sin(k * 1.7)
        torch_glow(cv, tx, ty, 40 + 10 * math.sin(t * 8 + k), 0.8)
        cv.drawCircle(tx, ty, 6, paint('#ffe6a0'))
    hills(cv, 1250, 200, '#070910', 82, 9)
    for i in range(9):
        torch_glow(cv, 80 + i * 120, 1420, 36, 0.5)
        hoplite(cv, 80 + i * 120, 1480, 0.55, 1, t, i, 'stand', a=0.9)
    cv.restore()
    band(cv, '#04050a')
    stamp(cv, 'SURROUNDED', t, T_BEH - 0.2, 520, 120, '#ffffff', under=RED)
    vignette(cv, 0.7)


def sI(cv, t):  # 20.28 - 23.7 dawn, the army marches away
    gsky(cv, [(0, '#2a1224'), (0.4, '#a03a30'), (0.75, '#f08a3a'), (1, '#fbd28a')])
    cv.save(); push(cv, t, 20.2, 23.8, 1.0, 1.1, 540, 1100)
    sun(cv, 540, 1000, 160, glow='#ffd08a')
    hills(cv, 1180, 200, '#5a2328', 91, 12); hills(cv, 1300, 120, '#2a1119', 92, 12)
    for i in range(14):
        x = 900 - ((t - 20.4) * 90 + i * 85) % 1300
        hoplite(cv, x, 1500, 0.75, -1, t, i, 'walk', plume='#7a2b26', a=0.95, spear=True)
    hoplite(cv, 800, 1500, 2.0, 1, t, 0, 'stand')
    cv.restore()
    band(cv)
    stamp(cv, 'GO HOME', t, T_HOME - 0.2, 520, 140, '#ffffff', under=RED)
    embers(cv, t, 0, W, 1500, 24, seed=6, k=0.7)
    vignette(cv, 0.6)


def sJ(cv, t):  # 23.7 - 27.53 the 300 stay
    gsky(cv, [(0, '#2a1224'), (0.4, '#b03a2c'), (0.72, '#f59a3c'), (1, '#fdd48e')])
    cv.save(); push(cv, t, 23.6, 27.6, 1.0, 1.25, 540, 1050)
    sun(cv, 540, 1000, 190, glow='#ffd08a')
    hills(cv, 1200, 220, '#5a2227', 101, 12); hills(cv, 1320, 140, '#27101a', 102, 12)
    for row in range(2):
        for i in range(10):
            hoplite(cv, 40 + i * 110 + 20 * row, 1470 + 30 * row, 0.82, 1, t, i + row, 'stand', a=1.0)
    hoplite(cv, 540, 1500, 2.8, 1, t, 0, 'raise')
    cv.restore()
    band(cv)
    stamp(cv, '300', t, T_STAYED - 0.1, 450, 300, GOLD, under=None)
    stamp(cv, 'STAYED', t, T_STAYED + 0.15, 690, 90, '#ffffff', under=RED)
    embers(cv, t, 0, W, 1500, 30, seed=8, k=0.9)
    vignette(cv, 0.6)


def sK(cv, t):  # 27.53 - 30.1 last stand, arrows blot the sky
    gsky(cv, [(0, '#2a0d10'), (0.45, '#a02a20'), (0.75, '#f0782c'), (1, '#f9b060')])
    cv.save(); push(cv, t, 27.5, 30.2, 1.0, 1.25, 400, 1250, 14)
    hills(cv, 1150, 200, '#4a1a1e', 111, 12)
    for i in range(5):
        hoplite(cv, 150 + i * 110, 1500, 1.15, 1, t, i, 'fight')
    for i in range(10):
        persian(cv, 700 + (i % 5) * 80 + 14 * math.sin(t * 9 + i), 1500 - 30 * (i // 5), 0.9, -1, t, i)
    cv.restore()
    band(cv)
    arrows(cv, t, 80, 0, W, 0, 1450, seed=3, a=0.9, spd=2.2)
    fire(cv, t, 140, 1490, 0.9, seed=2)
    stamp(cv, 'THE LAST STAND', t, T_DIED - 0.05, 520, 110, '#ffffff', under=RED)
    vignette(cv, 0.65)


def sL(cv, t):  # 30.1 - end of narration: Leonidas on the mound, huge sun
    gsky(cv, [(0, '#241020'), (0.4, '#9a3a30'), (0.7, '#f2923a'), (1, '#fdd08a')])
    cv.save(); push(cv, t, 30.0, TEND + 0.2, 1.0, 1.12, 540, 1100)
    sun(cv, 540, 900, 230, glow='#ffd08a')
    hills(cv, 1180, 200, '#5a2227', 121, 12); hills(cv, 1320, 140, '#27101a', 122, 12)
    hoplite(cv, 540, 1500, 3.2, 1, t, 0, 'raise')
    for i in range(7):
        hoplite(cv, 70 + i * 160, 1490, 0.9, 1, t, i, 'stand', a=0.95)
    cv.restore()
    band(cv)
    embers(cv, t, 0, W, 1500, 40, seed=9, k=1.0)
    vignette(cv, 0.55)


def cEnd(cv, t):
    gsky(cv, [(0, '#0a0508'), (1, '#1c0c10')])
    sun(cv, 540, 760, 90, col='#c8892f', glow='#a8561e')
    hills(cv, 1180, 160, '#0e0608', 131, 10)
    u = seg(t, TEND, TEND + 0.4)
    draw_text(cv, 'THERMOPYLAE', W / 2, 1000, TF_TITLE, 150, '#f3ede2', u, stroke=12)
    draw_text(cv, '480 BC  |  THE LAST STAND', W / 2, 1110, TF_TITLE, 72, GOLD, u, stroke=8)
    vignette(cv, 0.5)


SCENES = [
    (0.0, 3.2, sA, None), (3.2, 5.6, sB, None), (5.6, T_AG - 0.05, sC, None), (T_AG - 0.05, 10.53, sD, None),
    (10.53, 12.45, sE, None), (12.45, 14.62, sF, None), (14.62, 17.5, sG, None), (17.5, 20.28, sH, None),
    (20.28, 23.7, sI, None), (23.7, 27.53, sJ, None), (27.53, 30.1, sK, None), (30.1, TEND, sL, None),
    (TEND, DUR + 0.5, cEnd, 'fade'),
]
NO_CAPTIONS = [(TEND, DUR + 2)]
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
        captions(cv, t, TM['lines'], y=1340)
