"""Episode test: Stalingrad (30 s). Scenes are pure functions of global time t."""
import json, math, random
import skia
from stick import *

TM = json.load(open('/home/claude/ep/timings.json'))
DUR = TM['duration']


def wt(word, n=0):
    """Start time of the n-th occurrence of a word in the narration."""
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.,').lower() == word.lower():
                if k == n:
                    return w['s']
                k += 1
    raise KeyError(word)


# ------------------------------------------------------------------ shared art
def sky(cv, stops):
    cv.drawRect(skia.Rect.MakeWH(W, H), paint(shader=linear(0, 0, 0, H, stops)))


def plane(cv, x, y, ang, k=1.0, col='#30343a'):
    cv.save(); cv.translate(x, y); cv.rotate(math.degrees(ang)); cv.scale(k, k)
    p = skia.Path()
    p.moveTo(-170, -8); p.cubicTo(-120, -30, 60, -34, 150, -14); p.cubicTo(175, -8, 175, 10, 150, 14)
    p.cubicTo(60, 22, -120, 16, -170, 6); p.close()
    cv.drawPath(p, paint(col))
    fin = skia.Path(); fin.moveTo(-150, -6); fin.lineTo(-185, -58); fin.lineTo(-160, -60); fin.lineTo(-120, -10); fin.close()
    cv.drawPath(fin, paint(col))
    wing = skia.Path(); wing.moveTo(-20, 6); wing.lineTo(40, 30); wing.lineTo(95, 26); wing.lineTo(60, 4); wing.close()
    cv.drawPath(wing, paint(shade(col, 0.25)))
    for gx in (70,):
        sp = skia.Path(); sp.moveTo(gx - 6, 14); sp.cubicTo(gx - 14, 40, gx - 4, 62, gx + 6, 62); sp.cubicTo(gx + 14, 50, gx + 12, 26, gx + 8, 14); sp.close()
        cv.drawPath(sp, paint(col))
    cv.drawOval(skia.Rect.MakeXYWH(20, -40, 70, 22), paint('#8fa7b8', 0.85))
    cv.drawOval(skia.Rect.MakeXYWH(165, -38, 10, 76), paint('#d0d6da', 0.35))
    cv.restore()


def tank(cv, x, y, k=1.0, t=0.0, recoil=0.0, col='#5c6156'):
    cv.save(); cv.translate(x, y); cv.scale(k, k)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-210, -40, 420, 86), 43, 43), paint('#24252a'))
    for i in range(6):
        wx = -165 + i * 66
        cv.drawCircle(wx, 4, 30, paint('#3b3d42'))
        cv.drawCircle(wx, 4, 30, paint('#18191c', stroke=5))
        a = t * 6 + i
        cv.drawLine(wx - 22 * math.cos(a), 4 - 22 * math.sin(a), wx + 22 * math.cos(a), 4 + 22 * math.sin(a), paint('#18191c', stroke=5))
    hull = skia.Path(); hull.moveTo(-220, -36); hull.lineTo(170, -36); hull.lineTo(230, -2); hull.lineTo(205, 12); hull.lineTo(-215, 12); hull.close()
    cv.drawPath(hull, paint(col)); cv.drawPath(hull, paint(INK, stroke=6))
    hull2 = skia.Path(); hull2.moveTo(-190, -36); hull2.lineTo(150, -36); hull2.lineTo(120, -86); hull2.lineTo(-170, -86); hull2.close()
    cv.drawPath(hull2, paint(shade(col, 0.08))); cv.drawPath(hull2, paint(INK, stroke=6))
    gx = 320 - recoil * 40
    cv.drawLine(60, -128, gx, -128, paint(INK, stroke=22)); cv.drawLine(60, -128, gx, -128, paint(shade(col, 0.15), stroke=13))
    tur = skia.Path(); tur.moveTo(-110, -86); tur.lineTo(70, -86); tur.lineTo(95, -120); tur.lineTo(60, -160); tur.lineTo(-90, -160); tur.lineTo(-120, -120); tur.close()
    cv.drawPath(tur, paint(col)); cv.drawPath(tur, paint(INK, stroke=6))
    cv.drawRect(skia.Rect.MakeXYWH(-70, -184, 60, 26), paint(shade(col, 0.1))); cv.drawRect(skia.Rect.MakeXYWH(-70, -184, 60, 26), paint(INK, stroke=5))
    cv.drawLine(-100, -160, -150, -260, paint(INK, stroke=3))
    # Balkenkreuz
    cx_, cy_ = -40, -58
    cv.drawRect(skia.Rect.MakeXYWH(cx_ - 22, cy_ - 7, 44, 14), paint('#ffffff'))
    cv.drawRect(skia.Rect.MakeXYWH(cx_ - 7, cy_ - 22, 14, 44), paint('#ffffff'))
    cv.drawRect(skia.Rect.MakeXYWH(cx_ - 18, cy_ - 4, 36, 8), paint('#111111'))
    cv.drawRect(skia.Rect.MakeXYWH(cx_ - 4, cy_ - 18, 8, 36), paint('#111111'))
    cv.restore()
    return x + 330 * k - recoil * 40 * k, y - 128 * k


def rat(cv, x, y, k=1.0, face=1, t=0.0, col='#2e2b2b'):
    cv.save(); cv.translate(x, y); cv.scale(k * face, k)
    b = 3 * math.sin(t * 40)
    tail = skia.Path(); tail.moveTo(-34, -6); tail.cubicTo(-70, -20 + b, -95, 10 - b, -125, -4)
    cv.drawPath(tail, paint('#b88a86', stroke=4))
    cv.drawOval(skia.Rect.MakeXYWH(-42, -30 - abs(b) * 0.5, 74, 34), paint(col))
    head = skia.Path(); head.moveTo(20, -26); head.lineTo(58, -10); head.lineTo(22, -2); head.close()
    cv.drawPath(head, paint(col))
    cv.drawCircle(14, -24, 9, paint(shade(col, -0.2)))
    cv.drawCircle(36, -16, 2.6, paint('#ff4b4b', 0.9))
    for i, lx in enumerate((-22, -8, 6, 18)):
        ly = 3 * math.sin(t * 50 + i * 1.7)
        cv.drawLine(lx, -2, lx + ly, 6, paint(col, stroke=4))
    cv.restore()


def horse_icon(cv, x, y, k=1.0, col='#f3ede2', a=1.0):
    cv.save(); cv.translate(x, y); cv.scale(k, k)
    p = skia.Path()
    p.moveTo(-70, -10); p.cubicTo(-70, -40, 30, -45, 45, -20); p.lineTo(70, -70); p.lineTo(95, -64); p.lineTo(80, -40)
    p.lineTo(58, -10); p.cubicTo(55, 15, -60, 18, -70, -10); p.close()
    cv.drawPath(p, paint(col, a))
    for lx in (-55, -35, 25, 42):
        cv.drawLine(lx, 0, lx + 3, 60, paint(col, a, stroke=10))
    cv.drawLine(-70, -18, -95, 20, paint(col, a, stroke=10))
    cv.restore()


def dog_icon(cv, x, y, k=1.0, col='#f3ede2', a=1.0):
    cv.save(); cv.translate(x, y); cv.scale(k, k)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-60, -30, 105, 42), 21, 21), paint(col, a))
    hp = skia.Path(); hp.moveTo(30, -26); hp.lineTo(48, -58); hp.lineTo(60, -40); hp.lineTo(85, -34); hp.lineTo(80, -18); hp.lineTo(40, -10); hp.close()
    cv.drawPath(hp, paint(col, a))
    for lx in (-50, -30, 20, 36):
        cv.drawLine(lx, 0, lx, 42, paint(col, a, stroke=10))
    cv.drawLine(-58, -20, -80, -48, paint(col, a, stroke=9))
    cv.restore()


def rat_icon(cv, x, y, k=1.0, col='#f3ede2', a=1.0):
    cv.save(); cv.translate(x, y); cv.scale(k, k)
    cv.drawOval(skia.Rect.MakeXYWH(-50, -30, 84, 44), paint(col, a))
    hp = skia.Path(); hp.moveTo(24, -26); hp.lineTo(66, -6); hp.lineTo(24, 6); hp.close(); cv.drawPath(hp, paint(col, a))
    cv.drawCircle(18, -26, 11, paint(col, a))
    t = skia.Path(); t.moveTo(-44, -2); t.cubicTo(-80, -10, -100, 30, -130, 10); cv.drawPath(t, paint(col, a, stroke=7))
    cv.restore()


def stamp(cv, text, t, t0, y, size, col='#f3ede2', sub=None, t1=None, under='#d42f2f'):
    if t < t0:
        return
    u = seg(t, t0, t0 + 0.18)
    sc = 1.35 - 0.35 * e_out(u)
    a = u
    cv.save(); cv.translate(W / 2, y); cv.scale(sc, sc); cv.rotate(-2.5)
    w = text_w(text, TF_TITLE, size)
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2 - 24, 18, w + 48, 16), paint(under, a))
    draw_text(cv, text, 0, 0, TF_TITLE, size, col, a, stroke=10, shadow=0.6)
    cv.restore()
    if sub and t1 is not None and t >= t1:
        u2 = seg(t, t1, t1 + 0.18)
        cv.save(); cv.translate(W / 2, y + size * 0.62); sc2 = 1.25 - 0.25 * e_out(u2); cv.scale(sc2, sc2); cv.rotate(-2.5)
        draw_text(cv, sub, 0, 0, TF_TITLE, size * 0.5, '#ffd84a', u2, stroke=8, shadow=0.6)
        cv.restore()


# ------------------------------------------------------------------ S1: hook — the burning city
SKY1 = ruined_skyline(11, -200, 1400, 1180, 260, 560, 80, 170)
MID1 = ruined_skyline(12, -300, 1500, 1360, 420, 820, 140, 260)


def s1(cv, t):
    sky(cv, [(0, '#0b0a10', 1), (0.42, '#2c120f', 1), (0.62, '#a63c17', 1), (0.7, '#3a1610', 1)])
    z = 1.18 - 0.16 * e_out(seg(t, 0.0, 1.4)) + 0.04 * seg(t, 1.4, 4.3)
    cam = Cam(540 + 30 * seg(t, 0, 4.3), 1000, z)
    cam.shake(shake_from([(0.12, 26), (2.45, 12)], t), t)
    cv.save(); cam.apply(cv, 0.35)
    for i, sx in enumerate((150, 520, 880, 1180)):
        smoke_column(cv, t + i, sx, 1150, 1.3, seed=i, col='#24191a', a=0.6, drift=50)
    draw_skyline(cv, SKY1, '#1d1416', t, fire_amt=0.9)
    explosion(cv, t, 2.45, 860, 1080, 0.8, seed=5, smoke_col='#2a1d1a')
    cv.restore()
    cv.save(); cam.apply(cv, 0.65)
    draw_skyline(cv, MID1, '#120d0d', t, fire_amt=1.0)
    explosion(cv, t, 0.12, 470, 1180, 1.35, seed=2, smoke_col='#261a17')
    embers(cv, t, -100, 1200, 1500, n=60, seed=4, k=1.2)
    cv.restore()
    cv.save(); cam.apply(cv, 1.0)
    rubble(cv, 21, -200, 1400, 1520, '#16100f', 1.4, 90)
    # a soldier sprints for cover through the fire light
    cv.drawRect(skia.Rect.MakeXYWH(-300, 1440, 1800, 700), paint(shader=linear(0, 1440, 0, 2000, [(0, '#ff7a30', 0.35), (0.5, '#ff7a30', 0.08), (1, '#000000', 0)])))
    fire(cv, t, 860, 1690, 1.15, seed=3)
    fire(cv, t, 120, 1760, 0.8, seed=6)
    rx = lerp(1220, -220, e_io(seg(t, 0.35, 3.9)))
    f = Fig(rx, 1500, 1.75, -1, SOV, 'sov', 'rifle_slung', eyes='wide', mouth='open', brow=-0.5, rim='#ff8f4a', pose=run_pose(t * 1.9))
    f.draw(cv)
    embers(cv, t + 3, -100, 1200, 1900, n=30, seed=9, k=1.4)
    # foreground silhouette of a wrecked gun barrel
    cv.drawLine(-40, 1700, 360, 1560, paint('#0b0808', stroke=34))
    cv.drawLine(-40, 1700, 360, 1560, paint('#ff8f4a', 0.25, stroke=4))
    cv.restore()
    grade(cv, '#ff7a30', 0.10, 'soft')


# ------------------------------------------------------------------ S2: map — Stalingrad, 1942
VOLGA = catmull([(1010, -80), (930, 300), (820, 620), (735, 840), (700, 980), (735, 1120), (820, 1330), (900, 1560), (960, 1800), (1040, 2050)])
DON = catmull([(-60, 260), (120, 420), (300, 600), (450, 760), (505, 880), (430, 1000), (300, 1150), (160, 1330), (-60, 1500)])
CITY = (650, 975)
GA1 = catmull([(-60, 930), (180, 905), (420, 950), (585, 972)])
GA2 = catmull([(80, 1720), (260, 1480), (450, 1240), (595, 1050)])
MAPR = random.Random(7)
BLOTS = [(MAPR.uniform(0, W), MAPR.uniform(0, H), MAPR.uniform(40, 160)) for _ in range(60)]


def base_map(cv, winter=False):
    land = '#d9ccA4'.lower() if not winter else '#e6eaee'
    cv.drawRect(skia.Rect.MakeXYWH(-600, -600, W + 1200, H + 1200), paint(land))
    for bx, by, br in BLOTS:
        cv.drawCircle(bx, by, br, paint('#8a7a55' if not winter else '#9fb0c0', 0.10, blur=br * 0.5))
    for gx in range(-600, W + 600, 120):
        cv.drawLine(gx, -600, gx, H + 600, paint('#000000', 0.06, stroke=2))
    for gy in range(-600, H + 600, 120):
        cv.drawLine(-600, gy, W + 600, gy, paint('#000000', 0.06, stroke=2))
    for pts, w in ((VOLGA, 44), (DON, 26)):
        p, _, _ = poly_path(pts)
        cv.drawPath(p, paint('#24486e', stroke=w + 12))
        cv.drawPath(p, paint('#3f80c4' if not winter else '#7fa9d6', stroke=w))
        cv.drawPath(p, paint('#ffffff', 0.18, stroke=w * 0.3))
    cv.save(); cv.translate(820, 560); cv.rotate(-62)
    draw_text(cv, 'VOLGA', 0, 0, TF_LABEL, 40, '#24486e', 0.9)
    cv.restore()
    cv.save(); cv.translate(260, 520); cv.rotate(48)
    draw_text(cv, 'DON', 0, 0, TF_LABEL, 34, '#24486e', 0.9)
    cv.restore()


def city_pin(cv, t, t0, label=True, col='#d42f2f'):
    if t < t0:
        return
    u = e_back(seg(t, t0, t0 + 0.3))
    x, y = CITY
    ring = (t - t0) % 1.2 / 1.2
    cv.drawCircle(x, y, 26 + 70 * ring, paint(col, 0.6 * (1 - ring), stroke=6))
    cv.drawCircle(x, y, 26 * u, paint('#ffffff'))
    cv.drawCircle(x, y, 19 * u, paint(col))
    if label:
        a = seg(t, t0 + 0.05, t0 + 0.3)
        draw_text(cv, 'STALINGRAD', x - 20, y - 60, TF_TITLE, 86, '#1a1a1a', a, stroke=12, stroke_col='#f3ede2', align='center')


def s2(cv, t):
    t0 = 4.25
    lt = t - t0
    cv.clear(C('#141a20'))
    z = 0.98 + 0.10 * e_io(seg(t, t0, 6.0)) + 3.0 * e_in(seg(t, 6.0, 6.38))
    cam = Cam(lerp(500, CITY[0], e_in(seg(t, 5.7, 6.3))), lerp(1000, CITY[1], e_in(seg(t, 5.7, 6.3))), z)
    cam.shake(shake_from([(wt('1942'), 14)], t), t)
    cv.save(); cam.apply(cv)
    base_map(cv)
    arrow(cv, GA1, e_io(seg(t, 4.55, 5.9)), '#6f766c', 46)
    arrow(cv, GA2, e_io(seg(t, 4.8, 6.1)), '#6f766c', 38)
    if t > 5.0:
        a = seg(t, 5.0, 5.3)
        draw_text(cv, 'GERMAN 6TH ARMY', 250, 1010, TF_LABEL, 38, '#2b2f2a', a, stroke=8, stroke_col='#e9dfc4')
    city_pin(cv, t, wt('Stalingrad'))
    cv.restore()
    vignette(cv, 0.7)
    # date stamp in screen space
    stamp(cv, 'AUGUST 1942', t, wt('1942') - 0.05, 420, 150, '#f3ede2')
    if t > 6.05:
        cv.drawRect(skia.Rect.MakeWH(W, H), paint('#ffffff', seg(t, 6.05, 6.35)))


# ------------------------------------------------------------------ S3: the assault
SKY3 = ruined_skyline(31, -300, 1600, 1120, 220, 520, 90, 190)
MID3 = ruined_skyline(32, -400, 1700, 1330, 380, 760, 150, 260)


def s3(cv, t):
    sky(cv, [(0, '#77695d', 1), (0.45, '#b8a184', 1), (0.62, '#d2b892', 1), (1, '#4a3f37', 1)])
    t_hit = wt('smashed')
    cam = Cam(lerp(500, 660, seg(t, 6.35, 8.6)), 930, 1.02)
    cam.shake(shake_from([(t_hit, 30), (8.05, 18), (8.2, 14)], t), t)
    cv.save(); cam.apply(cv, 0.4)
    for i, sx in enumerate((100, 450, 800, 1150)):
        smoke_column(cv, t + i * 2, sx, 1100, 1.4, seed=10 + i, col='#3d3430', a=0.5)
    draw_skyline(cv, SKY3, '#6b5f55', t)
    cv.restore()
    cv.save(); cam.apply(cv, 0.7)
    draw_skyline(cv, MID3, '#4a4038', t, win_col='#2a221d')
    # collapsing chunk of the hit building
    u = seg(t, t_hit, t_hit + 1.1)
    if u > 0:
        cv.save(); cv.translate(760, 760 + 520 * e_in(u)); cv.rotate(28 * e_in(u))
        cv.drawRect(skia.Rect.MakeXYWH(-110, -90, 220, 180), paint('#4a4038'))
        cv.drawRect(skia.Rect.MakeXYWH(-110, -90, 220, 180), paint('#2a221d', stroke=6))
        cv.restore()
    else:
        cv.drawRect(skia.Rect.MakeXYWH(650, 670, 220, 180), paint('#4a4038'))
    explosion(cv, t, t_hit, 760, 860, 1.25, seed=31, smoke_col='#3a302a')
    explosion(cv, t, 8.2, 1150, 1180, 0.9, seed=33, smoke_col='#3a302a')
    cv.restore()
    # dive bombers
    for i, (d, yo) in enumerate(((0.0, 0), (0.28, 90))):
        u = seg(t, 6.35 + d, 7.55 + d)
        if 0 < u < 1:
            px = lerp(-260, 1350, u); py = lerp(260 + yo, 720 + yo, u) - 260 * math.sin(u * math.pi) * 0.4
            cv.save(); cam.apply(cv, 0.8)
            plane(cv, px, py, 0.32 - 0.25 * u, 0.85)
            cv.restore()
        # bomb
        ub = seg(t, 6.7 + d, t_hit + d * 0.2)
        if 0 < ub < 1 and i == 0:
            cv.save(); cam.apply(cv, 0.8)
            bx = lerp(330, 760, ub); by = lerp(520, 860, ub * ub)
            cv.drawOval(skia.Rect.MakeXYWH(bx - 9, by - 20, 18, 40), paint('#1c1c1c'))
            cv.restore()
    cv.save(); cam.apply(cv, 1.0)
    rubble(cv, 33, -300, 1700, 1500, '#352d28', 1.3, 70)
    tx = lerp(-420, 320, e_out(seg(t, 6.35, 7.9)))
    rec = 1 - seg(t, 8.05, 8.4) if t > 8.05 else 0
    mx, my = tank(cv, tx, 1430, 0.95, t, rec)
    muzzle_flash(cv, t, 8.05, mx, my, 0.0, 2.0, tracer=False)
    for i in range(4):
        st = 6.5 + i * 0.22
        x = lerp(-200 - i * 140, 1250, seg(t, st, st + 2.6))
        f = Fig(x, 1385 + (i % 2) * 50, 1.38 - 0.1 * (i % 2), 1, GER, 'ger', 'rifle', eyes='open', mouth='grit', brow=0.6, pose=run_pose(t * 1.8 + i * 0.3))
        f.aim = -0.08
        f.draw(cv)
    cv.restore()
    if t < 6.6:
        cv.drawRect(skia.Rect.MakeWH(W, H), paint('#ffffff', 1 - seg(t, 6.35, 6.6)))


# ------------------------------------------------------------------ S4: room by room, then the rats
FLOOR_H = 420
FLOORS = [1800 - i * FLOOR_H for i in range(5)]   # floor surface y for floor i


def room_bg(cv, i, t):
    y1 = FLOORS[i]; y0 = y1 - FLOOR_H + 40
    wall = ['#5e5046', '#57493f', '#4e4239', '#3e342e'][i % 4]
    cv.drawRect(skia.Rect.MakeXYWH(60, y0, 960, y1 - y0), paint(wall))
    for sx in range(80, 1000, 48):
        cv.drawLine(sx, y0, sx, y1, paint('#000000', 0.08, stroke=10))
    r = random.Random(100 + i)
    for k in range(2):
        hx = r.uniform(220, 860); hy = r.uniform(y0 + 60, y1 - 200)
        p = skia.Path(); n = 14
        for j in range(n):
            a = j / n * 6.283; rr = r.uniform(35, 90) if j % 2 else r.uniform(70, 110)
            (p.moveTo if j == 0 else p.lineTo)(hx + math.cos(a) * rr * 1.25, hy + math.sin(a) * rr)
        p.close()
        cv.drawPath(p, paint(shader=radial(hx, hy, 130, [(0, '#d98a4a', 1), (0.6, '#8a4a28', 1), (1, '#3a2418', 1)])))
        cv.drawPath(p, paint('#1d1512', stroke=10))
        for j in range(4):
            a = r.uniform(0, 6.283)
            cv.drawLine(hx + math.cos(a) * 100, hy + math.sin(a) * 80, hx + math.cos(a) * 160, hy + math.sin(a) * 120, paint('#1d1512', 0.8, stroke=4))
    for wx in (60, 990):
        cv.drawRect(skia.Rect.MakeXYWH(wx - 30, y0 - 40, 60, FLOOR_H), paint('#2f2823'))
    cv.drawRect(skia.Rect.MakeXYWH(30, y1, 1020, 40), paint('#3a312b'))
    cv.drawLine(30, y1 + 2, 1050, y1 + 2, paint('#6a5c50', stroke=5))
    rubble(cv, 200 + i, 70, 1010, y1 + 4, '#2e2622', 0.5, 30, bottom=y1 + 8)


def fall_fig(f, t, t_hit, dirn=-1):
    u = e_in(seg(t, t_hit, t_hit + 0.45))
    if u > 0:
        f.rot = dirn * f.face * u * math.pi / 2 * 0.98
        J, _ = f.joints()
        f.pivot = J['ankle_f']
        f.eyes = 'closed' if u > 0.5 else 'wide'
        f.mouth = 'open'


def blood(cv, t, t0, x, y, dirx, k=1.0, seed=0):
    dt = t - t0
    if dt < 0 or dt > 0.6:
        return
    r = random.Random(seed)
    for i in range(12):
        vx = dirx * r.uniform(150, 420) * k; vy = -r.uniform(50, 300) * k
        cv.drawCircle(x + vx * dt, y + vy * dt + 900 * dt * dt, r.uniform(3, 7) * k, paint('#8e1414', 1 - dt / 0.6))


def s4(cv, t):
    t_str1, t_str2, t_room = wt('street'), wt('street', 1), wt('room')
    t_rat = wt('Germans')
    # camera floor plan: ground floor -> 1 -> 2 -> 3 (rats)
    stops = [(8.55, 0), (t_str1, 1), (t_room - 0.1, 2), (t_rat - 0.2, 3)]
    fl = 0.0
    for ts, f_ in stops:
        fl = lerp(fl, f_, e_io(seg(t, ts, ts + 0.45))) if t >= ts else fl
    cy = FLOORS[0] - 200 - fl * FLOOR_H
    cam = Cam(540, cy, 1.55 + 0.1 * seg(t, t_rat, 14.75))
    flashes = [(9.15, 6), (9.35, 6), (10.25, 22), (10.85, 5), (11.05, 5)]
    cam.shake(shake_from(flashes, t, 0.3), t)
    cv.clear(C('#120e0c'))
    cv.save(); cam.apply(cv)
    for i in range(5):
        room_bg(cv, i, t)
    # floor 0: German enters, trades fire, is hit
    y0 = FLOORS[0] - 128
    g = Fig(lerp(130, 330, e_out(seg(t, 8.5, 9.0))), y0, 1.0, 1, GER, 'ger', 'rifle', eyes='open', mouth='grit', brow=0.6)
    g.aim = -0.02; g.pose['crouch'] = 8
    g.recoil = 1 - seg(t, 8.95, 9.08) if t > 8.95 else 0
    fall_fig(g, t, 9.38)
    g.draw(cv)
    if g.muzzle and t < 9.38:
        muzzle_flash(cv, t, 8.95, *g.muzzle, 0.0, 1.0)
    s = Fig(820, y0 + 20, 1.0, -1, SOV, 'sov', 'rifle', eyes='open', mouth='grit', brow=0.7)
    s.aim = 0.03; s.pose['crouch'] = 30
    s.recoil = (1 - seg(t, 9.15, 9.28)) if t > 9.15 else 0
    s.draw(cv)
    cv.drawRect(skia.Rect.MakeXYWH(700, FLOORS[0] - 70, 150, 70), paint('#3b2a1e')); cv.drawRect(skia.Rect.MakeXYWH(700, FLOORS[0] - 70, 150, 70), paint(INK, stroke=5))
    muzzle_flash(cv, t, 9.15, *s.muzzle, math.pi, 1.0)
    muzzle_flash(cv, t, 9.35, *s.muzzle, math.pi, 1.0)
    blood(cv, t, 9.38, g.J['neck'][0], g.J['neck'][1], -1, 1.0, 3)
    # floor 1: grenade into the room
    y1 = FLOORS[1] - 128
    g2 = Fig(250, y1, 1.0, 1, GER, 'ger', None, eyes='open', mouth='grit', brow=0.6)
    th = seg(t, 9.55, 9.8)
    g2.pose['arm_f'] = (lerp(0.2, -2.6, th) if t < 9.8 else lerp(-2.6, 1.4, seg(t, 9.8, 9.95)), 0.3)
    g2.draw(cv)
    ug = seg(t, 9.8, 10.22)
    if 0 < ug < 1:
        gx = lerp(290, 760, ug); gy = y1 - 120 - 260 * math.sin(ug * math.pi) + 180 * ug
        cv.save(); cv.translate(gx, gy); cv.rotate(ug * 900)
        cv.drawLine(-18, 0, 10, 0, paint(WOOD, stroke=7)); cv.drawRect(skia.Rect.MakeXYWH(10, -9, 20, 18), paint('#3a3d36'))
        cv.restore()
    s2_ = Fig(lerp(780, 930, e_out(seg(t, 10.1, 10.5))), y1 + 10, 1.0, -1, SOV, 'ushanka', 'smg', eyes='wide', mouth='open', brow=-0.6)
    if t > 10.1:
        s2_.pose = run_pose(0.25); s2_.rot = -s2_.face * e_out(seg(t, 10.1, 10.5)) * 1.2; s2_.pivot = (s2_.x, FLOORS[1])
    s2_.draw(cv)
    explosion(cv, t, 10.25, 700, FLOORS[1] - 90, 0.65, seed=41, smoke_col='#2c2521')
    # floor 2: close quarters burst
    y2 = FLOORS[2] - 128
    g3 = Fig(330, y2, 1.0, 1, GER, 'ger', 'rifle', eyes='wide', mouth='grit', brow=0.8)
    g3.aim = 0.0
    g3.recoil = (1 - seg(t, 11.0, 11.12)) if t > 11.0 else 0
    g3.draw(cv)
    s3_ = Fig(700, y2, 1.0, -1, SOV, 'sov', 'smg', eyes='open', mouth='grit', brow=0.8)
    s3_.aim = 0.0
    s3_.recoil = 0.6 * abs(math.sin((t - 10.8) * 40)) if 10.8 < t < 11.3 else 0
    s3_.draw(cv)
    for k, ts in enumerate((10.82, 10.92, 11.02, 11.12, 11.22)):
        muzzle_flash(cv, t, ts, *s3_.muzzle, math.pi, 0.9)
    muzzle_flash(cv, t, 11.0, *g3.muzzle, 0.0, 1.0)
    # floor 3: the dead and the rats
    y3 = FLOORS[3]
    dead = Fig(520, y3 - 40, 1.0, 1, GER, None, None, eyes='dead', mouth='open')
    dead.pose = standing(); dead.pose['arm_f'] = (0.6, 0.4); dead.rot = -math.pi / 2; dead.pivot = (520, y3 - 40)
    dead.draw(cv)
    cv.save(); cv.translate(300, y3 - 18); cv.rotate(-15)
    p = skia.Path(); p.moveTo(-40, 0); p.cubicTo(-40, -45, 40, -45, 40, 0); p.close()
    cv.drawPath(p, paint(GER_HELM)); cv.drawPath(p, paint(INK, stroke=4))
    cv.restore()
    for k, (st, sp, yy, face) in enumerate(((11.85, 1.7, 0, 1), (12.25, 2.1, 10, -1), (12.6, 1.5, -6, 1), (13.1, 2.3, 4, -1), (13.5, 1.8, 0, 1), (14.0, 2.0, 8, -1))):
        u = seg(t, st, st + sp)
        if 0 < u < 1:
            x = lerp(-60, 1140, u) if face > 0 else lerp(1140, -60, u)
            if 470 < x < 640 and k in (0, 4):   # pause to sniff at the body
                pass
            rat(cv, x, y3 + 2 + yy - 4 * abs(math.sin(t * 30 + k)), 1.35, face, t + k, col='#57504c')
    cv.restore()
    # dim, flickering light + flashes
    fl_light = 0.0
    for ts, s_ in flashes:
        if 0 <= t - ts < 0.12:
            fl_light = max(fl_light, 1 - (t - ts) / 0.12)
    cv.drawRect(skia.Rect.MakeWH(W, H), paint('#ffd08a', 0.18 * fl_light, blend='add'))
    if t > t_rat - 0.2:
        cv.drawRect(skia.Rect.MakeWH(W, H), paint('#000000', 0.22 * seg(t, t_rat - 0.2, t_rat + 0.6)))
    vignette(cv, 0.75)
    stamp(cv, 'RATTENKRIEG', t, wt('Rattenkrieg') - 0.03, 700, 150, '#f3ede2', sub='"RAT WAR"', t1=wt('Rat') - 0.03)


# ------------------------------------------------------------------ S5: winter hits
SKY5 = ruined_skyline(51, -300, 1500, 1260, 300, 650, 100, 220)


def frost(cv, t, amt, seed=9):
    if amt <= 0:
        return
    r = random.Random(seed)
    cv.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(W / 2, H / 2, H * 0.62, [(0.55, '#dff1ff', 0), (1, '#e9f6ff', 0.85 * amt)])))
    for i in range(140):
        side = r.random()
        if side < 0.25:
            x, y = r.uniform(0, W), r.uniform(0, 160)
        elif side < 0.5:
            x, y = r.uniform(0, W), H - r.uniform(0, 160)
        elif side < 0.75:
            x, y = r.uniform(0, 120), r.uniform(0, H)
        else:
            x, y = W - r.uniform(0, 120), r.uniform(0, H)
        L = r.uniform(20, 70) * amt
        for j in range(3):
            a = r.uniform(0, 3.14)
            cv.drawLine(x - math.cos(a) * L, y - math.sin(a) * L, x + math.cos(a) * L, y + math.sin(a) * L, paint('#ffffff', 0.55 * amt, stroke=2.2))


def thermometer(cv, t, x, y, temp, a=1.0):
    top, bot = y - 520, y
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 38, top - 30, 76, bot - top + 60), 38, 38), paint('#ffffff', 0.9 * a))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 38, top - 30, 76, bot - top + 60), 38, 38), paint(INK, a, stroke=6))
    cv.drawCircle(x, bot + 40, 62, paint('#ffffff', a)); cv.drawCircle(x, bot + 40, 62, paint(INK, a, stroke=6))
    cv.drawCircle(x, bot + 40, 46, paint('#d42f2f', a))
    lvl = lerp(bot, top + 20, (temp + 40) / 60)
    cv.drawRect(skia.Rect.MakeXYWH(x - 16, lvl, 32, bot + 30 - lvl), paint('#d42f2f', a))
    for tc in range(-40, 21, 10):
        ty = lerp(bot, top + 20, (tc + 40) / 60)
        cv.drawLine(x + 38, ty, x + 62, ty, paint(INK, a, stroke=5))
        draw_text(cv, f'{tc}', x + 72, ty + 12, TF_LABEL, 34, '#ffffff', a, stroke=6, stroke_col='#000000', align='left')


def s5(cv, t):
    sky(cv, [(0, '#6f8193', 1), (0.55, '#c3d0db', 1), (0.66, '#e6eef4', 1), (1, '#f1f5f8', 1)])
    cam = Cam(540, 1000, 1.05 + 0.08 * seg(t, 14.75, 17.4))
    cam.shake(shake_from([(wt('hit'), 10)], t), t)
    cv.save(); cam.apply(cv, 0.5)
    draw_skyline(cv, SKY5, '#5a6773', t, win_col='#3c4650')
    for b in SKY5:
        p = skia.Path(); p.moveTo(*b['top'][0])
        for q in b['top'][1:]:
            p.lineTo(*q)
        cv.drawPath(p, paint('#ffffff', 0.95, stroke=12))
    cv.restore()
    cv.save(); cam.apply(cv, 1.0)
    rubble(cv, 55, -300, 1500, 1500, '#e3ebf1', 1.2, 60)
    jit = 2.5 * math.sin(t * 70)
    sol = Fig(330 + jit, 1330, 2.25, 1, GER, 'ger', None, eyes='tired', mouth='grit', brow=-0.7, hollow=0.6)
    sol.pose = standing(); sol.pose['lean'] = 0.22; sol.pose['head'] = 0.18; sol.pose['crouch'] = 10
    sol.pose['leg_f'] = (0.06, 0.08); sol.pose['leg_b'] = (-0.04, 0.05)
    J, B = sol.joints()
    nx, ny = J['neck']
    sol.hand_f = (nx + 30 * sol.s, ny + 34 * sol.s + jit)
    sol.hand_b = (nx + 14 * sol.s, ny + 48 * sol.s - jit)
    sol.draw(cv)
    # breath vapor
    hx, hy = sol.J['head']
    for k in range(3):
        bt = (t - 15.0 - k * 0.9)
        if 0 < bt < 0.9:
            u = bt / 0.9
            cv.drawCircle(hx + 70 + 90 * u, hy + 30 - 20 * u, 20 + 50 * u, paint('#ffffff', 0.55 * (1 - u), blur=18))
    cv.restore()
    snow(cv, t, n=260, seed=5, wind=-420, fall=420, k=1.3, a=0.9)
    temp = lerp(5, -30, e_io(seg(t, wt('Minus') - 0.1, wt('degrees'))))
    tin = e_out(seg(t, 15.2, 15.6))
    cv.save(); cv.translate(200 * (1 - tin), 0)
    thermometer(cv, t, 830, 1000, temp, tin)
    cv.restore()
    if t > wt('thirty'):
        u = seg(t, wt('thirty'), wt('thirty') + 0.2)
        cv.save(); cv.translate(150, 0)
        stamp(cv, '-30°C', t, wt('thirty'), 1330, 170, '#e9f6ff', under='#3f80c4')
        draw_text(cv, '(-22°F)', W / 2, 1420, TF_LABEL, 52, '#ffffff', u, stroke=9)
        cv.restore()
    frost(cv, t, seg(t, 15.4, 17.2))
    grade(cv, '#7fb2ff', 0.18, 'soft')


# ------------------------------------------------------------------ S6: the encirclement
POCKET = [(540, 820), (640, 780), (712, 870), (728, 1000), (700, 1120), (600, 1160), (530, 1070), (515, 930)]
NORTH = catmull([(120, -40), (210, 300), (360, 620), (470, 880)])
SOUTH = catmull([(880, 1950), (760, 1580), (600, 1270), (480, 985)])
RING = [(625 + 175 * math.cos(a), 975 + 225 * math.sin(a)) for a in [math.pi + i * 2 * math.pi / 60 for i in range(61)]]


def s6(cv, t):
    t_sur = wt('surrounded')
    cv.clear(C('#141a20'))
    z = 1.0 + 0.2 * e_io(seg(t, 17.3, 20.6))
    cam = Cam(lerp(520, 600, seg(t, 17.3, 20.6)), lerp(1060, 1000, seg(t, 17.3, 20.6)), z)
    t_close = t_sur + 1.35
    cam.shake(shake_from([(t_close, 16)], t), t)
    cv.save(); cam.apply(cv)
    base_map(cv, winter=True)
    p = skia.Path(); p.moveTo(*POCKET[0])
    for q in catmull(POCKET + [POCKET[0]], 10)[1:]:
        p.lineTo(*q)
    p.close()
    cv.drawPath(p, paint('#6f766c', 0.55))
    cv.drawPath(p, paint('#3c413a', 0.9, stroke=6))
    arrow(cv, NORTH, e_io(seg(t, t_sur - 0.35, t_sur + 0.8)), '#d42f2f', 36, head=76)
    arrow(cv, SOUTH, e_io(seg(t, t_sur - 0.2, t_sur + 0.95)), '#d42f2f', 36, head=76)
    if t > t_sur + 0.6:
        u = e_io(seg(t, t_sur + 0.6, t_close))
        rp, _, _ = poly_path(RING, u)
        cv.drawPath(rp, paint('#000000', 0.4, stroke=30))
        cv.drawPath(rp, paint('#d42f2f', 1.0, stroke=18))
    if t > t_close:
        pulse = 0.5 + 0.5 * math.sin((t - t_close) * 10)
        cv.drawPath(p, paint('#d42f2f', 0.22 * pulse))
    city_pin(cv, t, 17.3, label=False, col='#6f766c')
    if t > t_sur + 0.9:
        draw_text(cv, 'KALACH', 470, 1060, TF_LABEL, 30, '#7a1d1d', seg(t, t_sur + 0.9, t_sur + 1.1), stroke=7, stroke_col='#e6eaee')
    cv.restore()
    vignette(cv, 0.7)
    a = seg(t, 17.45, 17.75)
    draw_text(cv, 'OPERATION URANUS  ·  NOV 1942', W / 2, 300, TF_LABEL, 40, '#f3ede2', a, stroke=8)
    if t > wt('quarter') - 0.25:
        u = seg(t, wt('quarter') - 0.25, wt('Germans') + 0.2)
        n = int(round(250000 * e_out(u) / 1000) * 1000)
        stamp(cv, f'~{n:,}', t, wt('quarter') - 0.25, 470, 170, '#f3ede2')
        draw_text(cv, 'GERMANS TRAPPED', W / 2, 560, TF_LABEL, 50, '#ffd84a', seg(t, wt('Germans'), wt('Germans') + 0.2), stroke=8)


# ------------------------------------------------------------------ S7: starving
def s7(cv, t):
    sky(cv, [(0, '#05070c', 1), (0.6, '#0e1522', 1), (1, '#1a2333', 1)])
    cam = Cam(540, 1180, 1.25 + 0.15 * e_io(seg(t, 20.6, 25.0)))
    cv.save(); cam.apply(cv, 0.5)
    r = random.Random(71)
    for i in range(7):
        x = -100 + i * 200 + r.uniform(-40, 40); h = r.uniform(300, 650)
        pth = skia.Path(); pth.moveTo(x, 1300); pth.lineTo(x, 1300 - h); pth.lineTo(x + 60, 1300 - h + r.uniform(20, 90)); pth.lineTo(x + 120, 1300 - h + r.uniform(-20, 60)); pth.lineTo(x + 170, 1300); pth.close()
        cv.drawPath(pth, paint('#0a0d13'))
        cv.drawLine(x, 1300 - h, x + 120, 1300 - h + 20, paint('#dfe8f2', 0.5, stroke=8))
    cv.restore()
    cv.save(); cam.apply(cv, 1.0)
    cv.drawRect(skia.Rect.MakeXYWH(-500, 1300, 2100, 900), paint('#c9d3de'))
    cv.drawRect(skia.Rect.MakeXYWH(-500, 1300, 2100, 900), paint(shader=radial(540, 1310, 520, [(0, '#ffb066', 0.55), (1, '#ffb066', 0)])))
    fx, fy = 540, 1320
    # tripod and pot
    for dx in (-110, 110):
        cv.drawLine(fx + dx, fy + 10, fx, fy - 230, paint('#2a1d14', stroke=12))
    cv.drawLine(fx, fy - 230, fx, fy - 175, paint('#333333', stroke=4))
    pot = skia.Path(); pot.moveTo(fx - 62, fy - 175); pot.lineTo(fx + 62, fy - 175); pot.cubicTo(fx + 62, fy - 80, fx - 62, fy - 80, fx - 62, fy - 175); pot.close()
    cv.drawPath(pot, paint('#26282c')); cv.drawPath(pot, paint(INK, stroke=6))
    fire(cv, t, fx, fy + 10, 0.85, seed=7)
    # steam from the pot
    for k in range(4):
        ph = ((t * 0.5) + k / 4) % 1
        cv.drawCircle(fx + 20 * math.sin(ph * 6 + k), fy - 190 - ph * 260, 20 + 40 * ph, paint('#ffffff', 0.25 * (1 - ph), blur=14))
    # huddled soldiers
    frost_t = seg(t, wt('frostbitten'), wt('frostbitten') + 0.7)
    for k, (x, face, sc, ps) in enumerate(((260, 1, 1.25, 'sit'), (830, -1, 1.25, 'sit'), (640, -1, 1.0, 'huddle'))):
        jit = 2.0 * math.sin(t * (60 + k * 7))
        f = Fig(x + jit, 1238 + (0 if ps == 'sit' else -30), sc, face, GER, 'ger', None, eyes='tired', mouth='frown', brow=-0.6, hollow=1.0, rim='#ff9a50')
        f.pose = sit_pose(t, k) if ps == 'sit' else huddle_pose(t, k)
        if k == 2:
            f.helmet = None
        f.draw(cv)
        if k == 0 and frost_t > 0:   # frostbitten fingers turning black
            hx, hy = f.arm_points(f.J, {kk: v * f.s for kk, v in BONES.items()}, 'f')[1]
            cv.drawCircle(hx, hy, 9 * f.s, paint('#1d2433', frost_t))
            cv.drawCircle(hx, hy, 6 * f.s, paint('#2b2f4a', frost_t))
    # breath
    for k, (bx, by) in enumerate(((300, 1020), (790, 1020))):
        bt = (t + k * 0.6) % 1.4
        if bt < 0.9:
            u = bt / 0.9
            cv.drawCircle(bx + (60 if k == 0 else -60) * u, by - 30 * u, 16 + 40 * u, paint('#ffffff', 0.35 * (1 - u), blur=14))
    # what they ate: horse, dog, rat drop into the pot
    for name, fn in (('horses', horse_icon), ('dogs', dog_icon), ('rats', rat_icon)):
        t0 = wt(name) - 0.12
        if t < t0:
            continue
        u_in = e_back(seg(t, t0, t0 + 0.25))
        u_drop = e_in(seg(t, t0 + 0.42, t0 + 0.72))
        if u_drop >= 1:
            continue
        y = lerp(fy - 520, fy - 180, u_drop)
        k_ = lerp(1.25, 0.25, u_drop) * u_in
        cv.drawCircle(fx, y - 10, 120 * k_, paint('#000000', 0.45 * (1 - u_drop)))
        fn(cv, fx, y, k_, '#f3ede2', 1 - 0.5 * u_drop)
    for name in ('horses', 'dogs', 'rats'):
        td = wt(name) - 0.12 + 0.72
        dt = t - td
        if 0 < dt < 0.6:
            for j in range(6):
                a = -math.pi / 2 + (j - 2.5) * 0.35
                d = 140 * e_out(dt / 0.6)
                cv.drawCircle(fx + math.cos(a) * d * 0.6, fy - 185 + math.sin(a) * d, 26 * (1 - dt / 0.6) + 6, paint('#ffffff', 0.5 * (1 - dt / 0.6), blur=10))
    cv.restore()
    snow(cv, t, n=120, seed=8, wind=60, fall=110, k=1.0, a=0.6)
    vignette(cv, 0.8)
    grade(cv, '#3a5a9a', 0.20, 'soft')


# ------------------------------------------------------------------ S8: surrender and the long walk
CROWD = []
_cr = random.Random(88)
for i in range(190):
    u = _cr.random() ** 0.75
    CROWD.append(dict(u=u, lane=_cr.uniform(-1, 1), ph=_cr.random(), keep=False, fade=_cr.uniform(0, 1), helmet=_cr.random() < 0.55))
_keep = sorted(range(len(CROWD)), key=lambda i: CROWD[i]['u'])[::18][:11]
for i in _keep:
    CROWD[i]['keep'] = True


def road_point(u, lane):
    # u=0 near camera (bottom right) -> u=1 far horizon (left)
    x = lerp(860, 140, u ** 0.9)
    y = lerp(1720, 905, 1 - (1 - u) ** 1.6)
    sc = lerp(0.95, 0.08, 1 - (1 - u) ** 1.4)
    return x + lane * 160 * sc, y + lane * 30 * sc, sc


def s8(cv, t):
    t_end = wt('end'); t_only = wt('Only'); t_5 = wt('5,000')
    sky(cv, [(0, '#56606b', 1), (0.42, '#a9b3bb', 1), (0.47, '#d7dde1', 1), (1, '#eef2f4', 1)])
    cam = Cam(540, lerp(980, 1010, seg(t, 25.0, 31.2)), 1.0 + 0.05 * seg(t, 25.0, 31.2))
    cv.save(); cam.apply(cv)
    cv.drawRect(skia.Rect.MakeXYWH(-300, 900, 1700, 1300), paint('#e4e9ec'))
    road = skia.Path(); road.moveTo(560, 2000); road.lineTo(1260, 2000); road.lineTo(170, 900); road.lineTo(120, 900); road.close()
    cv.drawPath(road, paint('#c9d0d5'))
    walk = (t - 25.0) * 0.022
    figs = []
    for i, c in enumerate(CROWD):
        u = (c['u'] + walk) % 1.0
        x, y, sc = road_point(u, c['lane'])
        figs.append((y, i, x, sc))
    figs.sort()
    for y, i, x, sc in figs:
        c = CROWD[i]
        a = 1.0
        if not c['keep']:
            tf = lerp(t_only + 0.25, t_5 + 0.9, c['fade'])
            a = 1 - seg(t, tf, tf + 0.35)
        if a <= 0.01:
            continue
        haze = clamp((1 - sc) * 0.9)
        f = Fig(x, y - 128 * sc - 30 * sc, sc * 1.1, -1, mix(GER, '#c9d0d5', haze), 'ger' if c['helmet'] else None, None,
                eyes='tired', mouth='frown', hollow=1.0, alpha=a)
        f.pose = walk_pose(t * 0.9 + c['ph'], 0.55, lean=0.22)
        f.pose['head'] = 0.3
        sw = 0.18 * math.sin((t * 0.9 + c['ph']) * 2 * math.pi)
        f.pose['arm_f'] = (0.05 - sw, 0.35); f.pose['arm_b'] = (-0.05 + sw, 0.35)
        f.draw(cv)
    cv.restore()
    snow(cv, t, n=150, seed=12, wind=-90, fall=150, k=1.0, a=0.7)
    vignette(cv, 0.55)
    # counter
    if t > wt('91,000') - 0.2:
        if t < t_5 - 0.1:
            n = int(91000 * e_out(seg(t, wt('91,000') - 0.2, wt('91,000') + 0.5)))
            label, lc = 'SURRENDERED', '#f3ede2'
            sub_t = wt('surrendered')
        else:
            n = int(lerp(91000, 5000, e_io(seg(t, t_5 - 0.1, t_5 + 0.6))))
            label, lc = 'MADE IT HOME', '#ffd84a'
            sub_t = wt('home') - 0.05
        stamp(cv, f'{n:,}', t, wt('91,000') - 0.2, 420, 190, '#ffffff', under='#d42f2f' if t < t_5 else '#ffd84a')
        if t > sub_t:
            draw_text(cv, label, W / 2, 530, TF_LABEL, 58, lc, seg(t, sub_t, sub_t + 0.2), stroke=10)
    # end card
    if t > 30.35:
        u = seg(t, 30.35, 31.0)
        cv.drawRect(skia.Rect.MakeWH(W, H), paint('#000000', 0.82 * u))
        draw_text(cv, 'STALINGRAD', W / 2, 930, TF_TITLE, 150, '#f3ede2', u)
        draw_text(cv, '1942 – 1943', W / 2, 1020, TF_LABEL, 56, '#d42f2f', u)


# ------------------------------------------------------------------ assembly
SCENES = [
    (0.00, 4.25, s1, None),
    (4.25, 6.35, s2, 'fade'),
    (6.35, 8.55, s3, None),          # s2 ends in a white flash; s3 starts from white
    (8.55, 14.75, s4, 'fade'),
    (14.75, 17.30, s5, 'white'),
    (17.30, 20.60, s6, 'fade'),
    (20.60, 25.00, s7, 'fade'),
    (25.00, DUR + 0.5, s8, 'fade'),
]
NO_CAPTIONS = [(4.25, 6.35), (11.85, 14.75), (16.15, 17.30), (25.0, DUR + 1)]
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
    if cur > 0 and kind == 'white' and t < a + 0.55:
        u = (t - a) / 0.55
        if u < 0.35:
            cv.saveLayerAlpha(None, 255); SCENES[cur - 1][2](cv, t); cv.restore()
            cv.drawRect(skia.Rect.MakeWH(W, H), paint('#f4f8fb', e_in(u / 0.35)))
        else:
            cv.drawRect(skia.Rect.MakeWH(W, H), paint('#f4f8fb', 1 - e_out((u - 0.35) / 0.65)))
    if not any(s <= t < e for s, e in NO_CAPTIONS):
        captions(cv, t, TM['lines'])
