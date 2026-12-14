"""c01: The Locked Envelope (thriller with a romantic twist), comic panels.
Usage: python3 c01.py stills <dir>   |   python3 c01.py video <out.mp4>   (run audio.py first)"""
import json, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'comic'))
from comic import *

TM = json.load(open(os.path.join(HERE, 'timings.json')))
L = TM['lines']


def W_(i, word):
    for w in L[i]['words']:
        if w['w'].strip('.,?!:').lower() == word.lower():
            return w['s']
    raise KeyError(word)


YOU = dict(skin=(246, 196, 158), hair=(104, 62, 40), shirt=(45, 130, 235), style='messy', collar='hoodie',
           iris=(70, 120, 90))
MAYA = dict(skin=(214, 156, 116), hair=(122, 36, 48), shirt=(255, 200, 45), style='long', freckles=True,
            iris=(110, 62, 30), brow=(96, 30, 40))
VALE = dict(skin=(238, 186, 150), hair=(178, 180, 196), shirt=(46, 140, 100), style='side', collar='vest',
            glasses=True, mustache=True, brow=(130, 132, 150))
KIDS = [dict(skin=(150, 100, 70), hair=(30, 24, 30), shirt=(235, 80, 90), style='bun'),
        dict(skin=(250, 208, 176), hair=(240, 180, 60), shirt=(140, 90, 210), style='side'),
        dict(skin=(196, 138, 100), hair=(40, 30, 30), shirt=(255, 140, 50), style='cap')]

PAPER = (255, 249, 226)
RED = (255, 62, 78)
YEL = (255, 218, 60)
PINK = (255, 100, 160)
FULL = (24, 24, 1032, 1872)


# ------------------------------------------------------------------ sets and props
def classroom(cv, t, wall=(120, 214, 240), kids=True):
    cv.drawRect(skia.Rect.MakeXYWH(-500, -500, 2100, 2900), fill(wall))
    cv.drawRect(skia.Rect.MakeXYWH(-500, 1180, 2100, 1300), fill((236, 172, 104)))
    for i in range(-3, 12):
        cv.drawLine(540 + (i - 4) * 140, 1180, 540 + (i - 4) * 330, 2300, line((192, 130, 76), 6))
    cv.drawLine(-500, 1180, 1600, 1180, line(INK, 10))
    # window: sky, sun, hills, tree
    rrect(cv, 40, 170, 330, 430, 14, (150, 226, 255), 12)
    cv.save()
    cv.clipRect(skia.Rect.MakeXYWH(46, 176, 318, 418))
    circle(cv, 120, 250, 52, (255, 225, 70), 6)
    oval(cv, 260 + 8 * math.sin(t * 0.5), 250, 80, 30, (255, 255, 255), 0)
    oval(cv, 100, 600, 260, 130, (100, 200, 90), 8)
    oval(cv, 330, 620, 200, 140, (70, 170, 80), 8)
    rrect(cv, 270, 420, 24, 110, 6, (130, 82, 50), 6)
    circle(cv, 282 + 5 * math.sin(t * 1.4), 400, 62, (60, 180, 90), 7)
    cv.restore()
    cv.drawLine(205, 170, 205, 600, line((255, 255, 255), 18))
    cv.drawLine(40, 385, 370, 385, line((255, 255, 255), 18))
    # chalkboard
    rrect(cv, 420, 200, 620, 390, 16, (176, 118, 70), 10)
    rrect(cv, 446, 224, 568, 342, 8, (36, 110, 88), 6)
    text(cv, 'DEC 14', 730, 300, 60, (235, 250, 240))
    text(cv, '3:00 PM = OPEN', 730, 385, 52, (255, 240, 150))
    for y, a, b in ((460, 500, 900), (505, 540, 830)):
        cv.drawLine(a, y, b, y, line((150, 200, 180), 7))
    # posters, shelf
    for x, c, r in ((60, PINK, -5), (190, YEL, 4), (300, (150, 110, 230), -3)):
        cv.save(); cv.translate(x, 660); cv.rotate(r)
        rrect(cv, 0, 0, 100, 130, 6, c, 7)
        for k in (30, 60, 90):
            cv.drawLine(18, k, 82, k, line((255, 255, 255), 8))
        cv.restore()
    rrect(cv, 700, 690, 340, 24, 6, (176, 118, 70), 7)
    x = 715
    for k, c in enumerate((RED, (60, 120, 220), YEL, (90, 190, 100), PINK, (150, 100, 220), (255, 150, 50))):
        h = 90 + (k * 37) % 50
        rrect(cv, x, 690 - h, 38, h, 4, c, 6)
        x += 44
    if kids:
        for k, (kx, kd) in enumerate(((150, KIDS[0]), (930, KIDS[1]), (560, KIDS[2]))):
            person(cv, kd, kx, 940, 0.42, t, 'neutral', seed=k + 3)
            rrect(cv, kx - 170, 1100, 340, 56, 12, (208, 140, 82), 8)
            for lx in (kx - 140, kx + 118):
                rrect(cv, lx, 1152, 24, 110, 6, (90, 100, 130), 6)
    halftone(cv, a=16)


def desk(cv, y=1480):
    shape(cv, path([(-80, y), (1160, y), (1260, 2100), (-180, 2100)]), (224, 152, 86), 12)
    for k in (60, 170, 320):
        cv.drawLine(40, y + k, 1040, y + k + 6, line((190, 122, 66), 6))


def envelope(cv, x, y, s, t, shake=0.0, rot=0.0, lock=True, glow=True, c=(255, 214, 120)):
    rnd = random.Random(int(t * 24))
    cv.save()
    cv.translate(x + (rnd.random() - 0.5) * shake, y + (rnd.random() - 0.5) * shake)
    cv.rotate(rot + (rnd.random() - 0.5) * shake * 0.2)
    cv.scale(s, s)
    if glow:
        k = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 2)
        cv.drawOval(skia.Rect.MakeLTRB(-470, -330, 470, 330),
                    skia.Paint(AntiAlias=True, Color=C((255, 255, 200), 120 + 100 * k),
                               MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 60)))
    rrect(cv, -380, -235, 760, 470, 26, c, 14)
    cv.drawLine(-366, 220, -90, -5, line((200, 150, 70), 9))
    cv.drawLine(366, 220, 90, -5, line((200, 150, 70), 9))
    shape(cv, path([(-378, -228), (0, 60), (378, -228)]), (255, 230, 160), 12)
    if lock:
        cv.drawArc(skia.Rect.MakeLTRB(-52, -20, 52, 110), 180, 180, False, line(INK, 40))
        cv.drawArc(skia.Rect.MakeLTRB(-52, -20, 52, 110), 180, 180, False, line((200, 212, 230), 22))
        rrect(cv, -86, 40, 172, 140, 24, (255, 196, 40), 12)
        circle(cv, 0, 94, 20, INK, 0)
        rrect(cv, -8, 100, 16, 46, 5, INK, 0)
    cv.restore()


def clock(cv, x, y, r, mm, ss, t):
    circle(cv, x, y, r + 30, RED, 14)
    circle(cv, x, y, r, (255, 255, 255), 10)
    for i in range(12):
        a = math.radians(i * 30)
        cv.drawLine(x + math.sin(a) * r * 0.82, y - math.cos(a) * r * 0.82, x + math.sin(a) * r * 0.93,
                    y - math.cos(a) * r * 0.93, line(INK, 12))
    for n, a in (('12', 0), ('3', 90), ('6', 180), ('9', 270)):
        text(cv, n, x + math.sin(math.radians(a)) * r * 0.66, y - math.cos(math.radians(a)) * r * 0.66, r * 0.17, INK)
    for ang, ln, wd, c in (((2 + mm / 60) * 30, 0.42, 28, INK), (mm * 6 + ss * 0.1, 0.66, 20, INK),
                           (int(ss) * 6 + min(1, (ss % 1) * 5) * 6, 0.8, 9, RED)):
        a = math.radians(ang)
        cv.drawLine(x, y, x + math.sin(a) * r * ln, y - math.cos(a) * r * ln, line(c, wd))
    circle(cv, x, y, 24, RED, 8)


def keychain(cv, x, y, s, t):
    cv.save(); cv.translate(x, y); cv.rotate(10 * math.sin(t * 4)); cv.scale(s, s)
    cv.drawCircle(0, -150, 62, line(INK, 30))
    cv.drawCircle(0, -150, 62, line((205, 214, 232), 16))
    cv.drawLine(0, -88, 0, -30, line(INK, 26))
    cv.drawLine(0, -88, 0, -30, line((205, 214, 232), 12))
    for k in range(4):
        cv.save(); cv.translate(0, 80); cv.rotate(45 + 90 * k)
        p = skia.Path(); p.moveTo(0, 0); p.cubicTo(-130, -40, -80, -170, 0, -105); p.cubicTo(80, -170, 130, -40, 0, 0)
        shape(cv, p, (60, 205, 100), 11)
        cv.restore()
    circle(cv, 0, 80, 30, YEL, 8)
    cv.restore()


def watch(cv, x, y, s, t):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    rrect(cv, -60, -260, 120, 520, 50, (70, 60, 110), 12)
    circle(cv, 0, 0, 150, (205, 214, 232), 14)
    circle(cv, 0, 0, 116, (255, 255, 255), 9)
    for i in range(12):
        a = math.radians(i * 30)
        cv.drawLine(math.sin(a) * 92, -math.cos(a) * 92, math.sin(a) * 106, -math.cos(a) * 106, line(INK, 8))
    cv.drawLine(0, 0, 66, 4, line(INK, 16))
    cv.drawLine(0, 0, -2, -88, line(INK, 12))
    a = math.radians(int(t * 2) * 30)
    cv.drawLine(0, 0, math.sin(a) * 96, -math.cos(a) * 96, line(RED, 7))
    circle(cv, 0, 0, 14, RED, 5)
    cv.restore()


def paper(cv, x, y, wd, ht, rot=0, c=PAPER, ruled=True):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    rrect(cv, -wd / 2 + 16, -ht / 2 + 22, wd, ht, 14, (0, 0, 0), 0, 70)
    rrect(cv, -wd / 2, -ht / 2, wd, ht, 14, c, 12)
    if ruled:
        k = -ht / 2 + 130
        while k < ht / 2 - 40:
            cv.drawLine(-wd / 2 + 30, k, wd / 2 - 30, k, line((150, 200, 240), 5))
            k += 92
    cv.restore()


def rulecard(cv, t, lt, show, hi, tape5=False, y=690):
    """The rules card. show = number of rules visible; hi = highlighted rule."""
    rules = ['YOU HAVE 60 SECONDS', 'SHE ALREADY KNOWS', 'LOOK UNDER YOUR DESK', "DON'T TRUST MR. VALE",
             'ASK MAYA. NOW.']
    paper(cv, 540, y, 930, 880, -1.5, ruled=False)
    text(cv, 'THE RULES', 540, y - 350, 84, RED, 12, INK, -1.5)
    for i in range(5):
        yy = y - 210 + i * 135
        if i == hi:
            u = min(1, lt / 0.2)
            rrect(cv, 105, yy - 62, 870 * u, 124, 20, YEL, 8)
        if i == 4 and tape5:
            for k, r in ((0, -3), (1, 2)):
                cv.save(); cv.translate(560, yy + k * 8); cv.rotate(r)
                rrect(cv, -390, -44 + k * 10, 780, 70, 8, (28, 28, 36), 6)
                cv.restore()
            text(cv, '5.', 145, yy, 62, INK)
            text(cv, '? ? ?', 560, yy + 4, 56, (255, 255, 255))
        elif i < show:
            text(cv, f'{i + 1}.  {rules[i]}', 135, yy, 54, INK, center=False)
        else:
            text(cv, f'{i + 1}.', 135, yy, 54, (170, 165, 150), center=False)
            cv.drawLine(230, yy + 16, 900, yy + 16, line((190, 184, 165), 8))


def maya_letter(cv, t, lt, reveal):
    paper(cv, 540, 670, 920, 900, 2)
    cv.save(); cv.translate(540, 670); cv.rotate(2)
    text(cv, 'dear december me,', 0, -350, 56, (150, 90, 160), italic=True)
    for k, s in enumerate(('DO NOT LET', 'HIM READ HIS.')):
        text(cv, s, 0, -215 + k * 135, 106, (130, 40, 160), italic=True)
    if reveal > 0:
        u = min(1, reveal / 0.25)
        cv.save(); cv.translate(0, 190); cv.scale(2 - u, 2 - u)
        rrect(cv, -420, -75, 840, 150, 26, YEL, 9)
        text(cv, 'ASK HIM FIRST.', 0, 0, 90, RED, 12, INK, italic=True)
        cv.restore()
        if reveal > 0.4:
            text(cv, '- love, September me', 0, 350, 50, (150, 90, 160), italic=True)
    cv.restore()
    # her thumb / folded edge covering the bottom until the reveal
    off = 0 if reveal <= 0 else min(1, reveal / 0.25) * 900
    cv.save(); cv.translate(off, off * 0.4)
    shape(cv, path([(60, 790), (1030, 830), (1010, 1130), (70, 1100)]), (246, 234, 200), 11)
    arm(cv, (1200, 1500), (850, 920), MAYA['shirt'], MAYA['skin'], 130, 60)
    oval(cv, 775, 870, 90, 56, MAYA['skin'], 10)
    oval(cv, 728, 865, 34, 24, (255, 120, 150), 6)
    cv.restore()


def tag(cv, s, x, y, c, lt, size=56, rot=-4):
    if lt <= 0:
        return
    u = min(1, lt / 0.16)
    f = skia.Font(FONT, size)
    wd = f.measureText(s) + 60
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(u, u)
    rrect(cv, -wd / 2, -size * 0.85, wd, size * 1.7, 16, c, 9)
    text(cv, s, 0, 0, size, INK)
    cv.restore()


def heart(cv, x, y, r, c=PINK):
    p = skia.Path()
    p.moveTo(x, y + r)
    p.cubicTo(x - r * 1.8, y - r * 0.2, x - r * 0.9, y - r * 1.4, x, y - r * 0.45)
    p.cubicTo(x + r * 0.9, y - r * 1.4, x + r * 1.8, y - r * 0.2, x, y + r)
    shape(cv, p, c, 8)


def hearts(cv, t, n=12, y0=1700):
    for i in range(n):
        u = (t * 0.28 + i / n) % 1
        heart(cv, 80 + (i * 377) % 930 + 30 * math.sin(t * 3 + i), y0 - u * 1600, 22 + (i % 3) * 10)


def confetti(cv, t, n=70):
    r = random.Random(4)
    for i in range(n):
        x = r.random() * 1080
        y = (r.random() * 2000 + t * (260 + r.random() * 260)) % 2000 - 40
        c = (RED, YEL, PINK, (80, 200, 120), (80, 150, 255))[i % 5]
        cv.save(); cv.translate(x, y); cv.rotate(t * 200 + i * 40)
        rrect(cv, -16, -8, 32, 16, 4, c, 4)
        cv.restore()


def door(cv, t, lt):
    cv.drawRect(skia.Rect.MakeXYWH(-500, -500, 2100, 2900), fill((255, 176, 80)))
    rrect(cv, 150, 190, 780, 1750, 14, (150, 90, 58), 16)
    rrect(cv, 200, 250, 680, 1650, 10, (196, 126, 74), 10)
    rrect(cv, 330, 340, 420, 360, 14, (170, 228, 255), 14)
    cv.drawLine(380, 640, 560, 390, line((255, 255, 255), 24))
    rrect(cv, 690, 850, 150, 290, 30, (205, 214, 232), 11)
    circle(cv, 765, 920, 48, (240, 244, 255), 9)


# ------------------------------------------------------------------ shots
def full(fn, focus=(540, 960), z0=1.0, z1=1.07):
    def draw(cv, t, lt, dur):
        z = z0 + (z1 - z0) * min(1, lt / max(dur, 0.1))
        panel(cv, FULL, lambda c: fn(c, t, lt, dur), z, focus)
    return draw


def s_hook(cv, t, lt, dur):
    def top(c):
        rays(c, 540, 420, (255, 92, 70), (255, 140, 60), 20, t, 30)
        person(c, YOU, 540, 520, 1.45, t, 'scared', (0, 0.9), body=False)
        halftone(c, a=30)

    def bottom(c):
        rays(c, 540, 1300, (70, 110, 240), (100, 150, 255), 22, t, -25)
        desk(c, 1580)
        envelope(c, 540, 1420, 1.12 + 0.05 * abs(math.sin(t * 6.28)), t, shake=26, rot=-4)
        for k, (x, y, r) in enumerate(((190, 1080, -18), (870, 1040, 14), (900, 1760, -10))):
            if (lt * 4 + k * 0.7) % 1.6 < 1.1:
                sfxword(c, 'TICK!', x, y, 96, YEL, r, 1.0, False)
        halftone(c, a=26)
    panel(cv, (24, 24, 1032, 800), top, 1.0 + lt * 0.07, (540, 470), -1)
    panel(cv, (24, 848, 1032, 1048), bottom, 1.0 + lt * 0.04, (540, 1372), 1)
    cv.save(); cv.translate(540, 850); cv.rotate(-3)
    rrect(cv, -470, -88, 940, 176, 28, YEL, 14)
    text(cv, "IT'S TICKING!", 0, 0, 118, RED, 18, INK)
    cv.restore()


def s_openat3(cv, t, lt, dur):
    def f(c, *a):
        classroom(c, t, (150, 230, 180), False)
        person(c, VALE, 470, 850, 1.25, t, 'smile', talk=lt < 1.4)
        arm(c, (760, 1270), (875, 980), VALE['shirt'], VALE['skin'], 110, 120, point=False)
        c.drawLine(875, 970, 875, 850, line(INK, 62)); c.drawLine(875, 970, 875, 850, line(VALE['skin'], 44))
        bubble(c, 540, 400, ['OPEN AT 3:00.', 'NOT BEFORE!'], 76, (500, 690), lt=lt)
        tag(c, 'MR. VALE', 300, 1520, (255, 255, 255), lt - 0.3, 66)
    full(f, (540, 900))(cv, t, lt, dur)


def s_clock(cv, t, lt, dur):
    def f(c, *a):
        rays(c, 540, 720, (255, 214, 70), (255, 232, 120), 24, t, 12)
        clock(c, 540, 720, 420, 58, 2 + lt, t)
        halftone(c, a=30)
        tag(c, '2:58 PM', 540, 1580, (255, 255, 255), lt, 130)
    full(f, (540, 960), 1.0, 1.12)(cv, t, lt, dur)


def s_door(cv, t, lt, dur):
    def f(c, *a):
        door(c, t, lt)
        turn = min(1, lt / 0.45)
        arm(c, (-150, 1500), (600, 990), VALE['shirt'], VALE['skin'], 150, 80)
        c.save(); c.translate(765, 990); c.rotate(-90 + 90 * turn)
        rrect(c, -150, -20, 170, 40, 14, YEL, 9)
        circle(c, -170, 0, 56, YEL, 10); circle(c, -170, 0, 20, (196, 126, 74), 8)
        c.restore()
        halftone(c, a=26)
        if lt > 0.45:
            speedlines(c, 765, 990, t, 420)
            sfxword(c, 'CLICK!', 500, 560, 210, RED, -10, lt - 0.45)
    full(f, (600, 900), 1.0, 1.12)(cv, t, lt, dur)


def s_peek(cv, t, lt, dur):
    def f(c, *a):
        classroom(c, t, (255, 184, 208))
        person(c, MAYA, 540, 760, 1.35, t, 'neutral', (math.sin(t * 5) * 0.9, 0.7))
        desk(c, 1520)
        c.save(); c.translate(540, 1290); c.rotate(3)
        paper(c, 0, -120, 440, 230, 0, ruled=False)
        c.restore()
        envelope(c, 540, 1360, 0.8, t, rot=3, lock=False, glow=False)
        for x0, x1 in ((120, 290), (960, 790)):
            arm(c, (x0, 1150), (x1, 1400), MAYA['shirt'], MAYA['skin'], 100, 120)
        tag(c, 'MAYA  (your crush)', 540, 330, (255, 255, 255), lt - 0.25, 62)
        heart(c, 930, 330, 44 + 8 * math.sin(t * 8))
    full(f, (540, 900))(cv, t, lt, dur)


def s_pale(cv, t, lt, dur):
    def f(c, *a):
        rays(c, 540, 760, (120, 130, 230), (150, 165, 245), 20, t, -10)
        person(c, MAYA, 540, 800, 2.0, t, 'shock', (0, 0.2), pale=min(1, lt / 0.4))
        speedlines(c, 540, 800, t, 620, c=(255, 255, 255), a=190)
        for i in range(9):
            x = 260 + i * 70
            c.drawLine(x, 360, x, 470 + (i % 3) * 40, line((70, 90, 200), 14, 170))
        halftone(c, a=30)
    full(f, (540, 850), 1.0, 1.14)(cv, t, lt, dur)


def s_hers(cv, t, lt, dur):
    def f(c, *a):
        rays(c, 540, 700, (190, 120, 235), (210, 150, 245), 18, t, 8)
        maya_letter(c, t, lt, 0)
        halftone(c, a=20)
    full(f, (540, 930), 1.0, 1.07)(cv, t, lt, dur)


def s_him(cv, t, lt, dur):
    def f(c, *a):
        rays(c, 540, 800, (255, 70, 90), (255, 140, 80), 16, t, 40)
        person(c, YOU, 540, 850, 1.7, t, 'shock')
        sfxword(c, 'YOU!', 540, 320, 250, YEL, -6, lt - 0.4 if lt > 0.4 else 0.0)
        for x, d in ((110, 1), (970, -1)):
            k = 20 * math.sin(t * 14)
            shape(c, path([(x + d * (k + 120), 850), (x + d * k, 760), (x + d * k, 815), (x - d * 90 + d * k, 815),
                           (x - d * 90 + d * k, 885), (x + d * k, 885), (x + d * k, 940)]), (255, 255, 255), 10)
    full(f, (540, 850), 1.0, 1.1)(cv, t, lt, dur)


def s_grab(cv, t, lt, dur):
    def top(c):
        rays(c, 540, 500, (255, 200, 40), (255, 222, 90), 18, t, 20)
        person(c, MAYA, 640 - 140 * min(1, lt / 0.5), 470, 1.15, t, 'determined', (-0.8, 0.6))
        arm(c, (500, 780), (250, 800), MAYA['shirt'], MAYA['skin'], 100, 60)
        speedlines(c, 500, 480, t, 560)

    def bottom(c):
        rays(c, 540, 1420, (80, 170, 255), (120, 200, 255), 18, t, -20)
        x = 540 + 90 * math.sin(t * 22)
        envelope(c, x, 1420, 0.95, t, shake=30, glow=False, lock=False)
        arm(c, (-100, 1750), (x - 310, 1450), MAYA['shirt'], MAYA['skin'], 120, 60)
        arm(c, (1180, 1750), (x + 310, 1450), YOU['shirt'], YOU['skin'], 120, 60)
        sfxword(c, 'GRAB!', 540, 1120, 160, RED, -8, lt)
    panel(cv, (24, 24, 1032, 920), top, 1.02, (540, 480), -1.5)
    panel(cv, (24, 970, 1032, 926), bottom, 1.0 + 0.05 * lt, (540, 1433), 1.5)


def s_rip(cv, t, lt, dur):
    def f(c, *a):
        rays(c, 540, 850, (255, 80, 70), (255, 130, 70), 22, t, 30)
        u = min(1, lt / 0.35)
        for d in (-1, 1):
            c.save(); c.translate(540 + d * (80 + 300 * u), 1000 + 260 * u); c.rotate(d * 24 * u)
            c.clipRect(skia.Rect.MakeXYWH(-500 if d < 0 else 0, -400, 500, 800))
            envelope(c, -d * 80, 0, 1.1, t, glow=False, lock=False)
            c.restore()
        paper(c, 540, 900 - 330 * u, 560, 640, -6 + 5 * math.sin(t * 7), ruled=False)
        text(c, 'THE RULES', 540, 900 - 330 * u - 220, 66, RED, 9)
        for k in range(5):
            c.drawLine(330, 900 - 330 * u - 110 + k * 80, 750, 900 - 330 * u - 110 + k * 80, line((120, 110, 130), 16))
        r = random.Random(9)
        for i in range(26):
            an, sp = r.random() * 6.28, 300 + r.random() * 600
            x, y = 540 + math.cos(an) * sp * lt, 900 + math.sin(an) * sp * lt + 500 * lt * lt
            shape(c, path([(x, y), (x + 40, y + 12), (x + 8, y + 44)]), (255, 214, 120), 6)
        sfxword(c, 'RRRIP!', 540, 1620, 210, YEL, -8, lt)
    full(f, (540, 960), 1.0, 1.05)(cv, t, lt, dur)


def card_shot(show, hi, bg1, bg2, extra=None, tape5=False):
    def fn(c, t, lt, dur):
        rays(c, 540, 700, bg1, bg2, 20, t, 8)
        rulecard(c, t, lt, show, hi, tape5)
        halftone(c, a=18)
        if extra:
            extra(c, t, lt)
    return full(fn, (540, 960), 1.0, 1.06)


def x_timer(c, t, lt):
    clock(c, 540, 1620, 170, 59, lt, t)
    tag(c, '2:59', 860, 1620, YEL, lt, 80, 8)


def x_maya(c, t, lt):
    person(c, MAYA, 540, 1700, 0.85, t, 'smug', (0.8, -0.8))
    sfxword(c, '!!', 860, 1540, 150, RED, 10, lt)


def x_eyes(c, t, lt):
    person(c, YOU, 540, 1720, 0.85, t, 'scared', (math.sin(t * 4), -0.6))


def s_under(cv, t, lt, dur):
    def f(c, *a):
        c.drawRect(skia.Rect.MakeXYWH(-500, -500, 2100, 2900), fill((74, 60, 130)))
        shape(c, path([(-100, 180), (1180, 180), (1100, 420), (-20, 420)]), (224, 152, 86), 12)
        rrect(c, -20, 418, 1120, 720, 10, (176, 112, 66), 12)
        for x in (10, 990):
            rrect(c, x, 1130, 80, 900, 16, (120, 130, 160), 10)
        # torch beam
        c.drawPath(path([(1080, 1750), (280, 560), (820, 540)]), fill((255, 245, 170), 110))
        circle(c, 540, 780, 300, (255, 240, 160), 0, 120)
        keychain(c, 540, 800, 1.15, t)
        for x, y, r in ((500, 660, 28), (580, 655, -30)):
            c.save(); c.translate(x, y); c.rotate(r)
            rrect(c, -115, -28, 230, 56, 4, (200, 222, 235), 5, 215)
            c.restore()
        for i in range(5):
            a = t * 1.3 + i * 1.26
            k = 18 + 12 * math.sin(t * 7 + i)
            x, y = 540 + 290 * math.cos(a), 800 + 250 * math.sin(a)
            shape(c, path([(x, y - k * 2), (x + k / 2, y - k / 2), (x + k * 2, y), (x + k / 2, y + k / 2),
                           (x, y + k * 2), (x - k / 2, y + k / 2), (x - k * 2, y), (x - k / 2, y - k / 2)]), (255, 255, 255), 5)
        person(c, YOU, 250, 1640, 0.9, t, 'shock', (0.8, -0.9))
        halftone(c, a=30)
        tag(c, 'YOUR LUCKY CHARM', 540, 290, YEL, lt - 0.3, 66)
    full(f, (540, 880), 1.0, 1.1)(cv, t, lt, dur)


def s_sept(cv, t, lt, dur):
    def f(c, *a):
        rays(c, 540, 800, (255, 170, 120), (255, 190, 145), 14, t, 5)
        rrect(c, 250, 200, 580, 420, 26, (255, 255, 255), 14)
        rrect(c, 250, 200, 580, 130, 26, RED, 14)
        text(c, 'SEPTEMBER', 540, 265, 72, (255, 255, 255))
        for j in range(3):
            for i in range(6):
                rrect(c, 290 + i * 86, 360 + j * 80, 66, 60, 8, (235, 232, 245), 5)
        text(c, 'X', 495, 470, 80, RED, 6)
        person(c, YOU, 540, 940, 1.2, t, 'sad', (math.sin(t * 8), 0.8))
        arm(c, (290, 1330), (360, 1010), YOU['shirt'], YOU['skin'], 100, 120)
        bubble(c, 790, 740, ['WHERE IS IT?!'], 58, (660, 880), lt=lt - 0.2)
        for y in range(0, 1920, 34):
            c.drawLine(0, y, 1080, y, line((150, 90, 60), 3, 45))
    full(f, (540, 850))(cv, t, lt, dur)


def s_behind(cv, t, lt, dur):
    def f(c, *a):
        rays(c, 540, 500, (90, 40, 140), (125, 55, 175), 20, t, 14)
        rise = 260 * (1 - min(1, lt / 0.7))
        person(c, VALE, 560, 560 + rise, 1.55, t, 'smug', (0, 0.9))
        for k in (-1, 1):
            c.drawLine(560 + k * 105 - 60, 530 + rise, 560 + k * 105 + 60, 530 + rise, line((255, 255, 255), 9))
        person(c, YOU, 310, 1520, 1.25, t, 'scared', (0.9, -0.5))
        halftone(c, a=40)
        if lt > 1.0:
            sfxword(c, 'BEHIND YOU', 540, 190, 118, RED, -5, lt - 1.0)
    full(f, (540, 960), 1.0, 1.08)(cv, t, lt, dur)


def s_plenty(cv, t, lt, dur):
    def f(c, *a):
        classroom(c, t, (196, 140, 230), False)
        clock(c, 540, 520, 230, 59, 30 + lt, t)
        person(c, VALE, 520, 1000, 1.3, t, 'smug', (-0.6, 0.2), talk=lt < 1.3)
        bubble(c, 540, 1660, ['RELAX. YOU HAVE', 'PLENTY OF TIME...'], 66, (540, 1300), lt=lt - 0.15)
        tag(c, 'LIAR?!', 900, 830, RED, lt - 0.9, 70, 10)
    full(f, (540, 930))(cv, t, lt, dur)


def s_wait(cv, t, lt, dur):
    def f(c, *a):
        rays(c, 540, 760, (255, 120, 170), (255, 150, 190), 18, t, -14)
        person(c, MAYA, 560, 780, 1.35, t, 'scared', (-0.5, 0.4), talk=True)
        u = min(1, lt / 0.4)
        arm(c, (940, 1350), (940 - 620 * u, 1560), MAYA['shirt'], MAYA['skin'], 130, 100)
        bubble(c, 540, 330, ["DON'T.", 'PLEASE WAIT!'], 80, (560, 560), lt=lt - 0.2)
    full(f, (540, 880), 1.0, 1.1)(cv, t, lt, dur)


def s_tape(cv, t, lt, dur):
    def f(c, *a):
        rays(c, 540, 760, (50, 40, 90), (80, 60, 130), 22, t, 20)
        n = max(1, 10 - int(lt * 5))
        burst(c, 540, 450, 330, 310, YEL, 16, t)
        text(c, str(n), 540, 440, 320, RED, 30)
        paper(c, 540, 1000, 940, 330, -2, ruled=False)
        text(c, '5.  ASK ...', 150, 1000, 80, INK, center=False)
        u = min(1, max(0, lt - 0.5) / 0.9)
        x0 = 330 + 600 * u
        shape(c, path([(x0, 935), (970, 920), (975, 1045), (x0, 1060)]), (28, 28, 36), 8)
        shape(c, path([(x0, 935), (x0 + 30, 1060), (x0 + 190, 850), (x0 + 130, 800)]), (60, 60, 74), 8)
        arm(c, (1100, 1600), (min(x0 + 90, 880), 850), YOU['shirt'], YOU['skin'], 130, 100)
        if lt > 0.6:
            sfxword(c, 'RIIIP', 420, 1620, 170, (255, 255, 255), -9, lt - 0.6)
        halftone(c, a=30)
    full(f, (540, 900), 1.0, 1.1)(cv, t, lt, dur)


def s_dance(cv, t, lt, dur):
    def f(c, *a):
        rays(c, 540, 680, (255, 80, 150), (255, 130, 185), 24, t, 25)
        hearts(c, t, 14)
        paper(c, 540, 680, 920, 780, -3, ruled=False)
        c.save(); c.translate(540, 680); c.rotate(-3)
        text(c, 'RULE 5', 0, -290, 84, RED, 12)
        for k, (s, sz) in enumerate((('ASK MAYA', 130), ('TO THE DANCE.', 102), ('RIGHT. NOW.', 112))):
            if lt > (0.05, 0.6, 1.9)[k]:
                text(c, s, 0, -110 + k * 165, sz, INK if k < 2 else RED, 0 if k < 2 else 12, italic=True)
        c.restore()
        person(c, YOU, 540, 1700, 0.8, t, 'blush', (0, -0.8))
    full(f, (540, 940), 1.0, 1.06)(cv, t, lt, dur)


def s_hand(cv, t, lt, dur):
    def top(c):
        c.drawRect(skia.Rect.MakeXYWH(-500, -500, 2100, 2900), fill((90, 180, 255)))
        paper(c, 540, 450, 860, 440, -3)
        text(c, 'THE RULES', 540, 340, 90, INK, rot=-3, italic=True)
        text(c, 'ASK MAYA. NOW.', 540, 520, 84, INK, rot=-3, italic=True)
        tag(c, 'THE ENVELOPE', 300, 130, (255, 255, 255), lt, 52)

    def bottom(c):
        c.drawRect(skia.Rect.MakeXYWH(-500, -500, 2100, 2900), fill((255, 190, 70)))
        paper(c, 540, 1500, 860, 440, 3)
        text(c, 'MATH: PAGE 42', 540, 1390, 90, INK, rot=3, italic=True)
        text(c, 'BUY PENCILS.', 540, 1570, 84, INK, rot=3, italic=True)
        tag(c, 'YOUR NOTEBOOK', 310, 1770, (255, 255, 255), lt, 52)
        # magnifier
        mx, my = 700 - 220 * math.sin(lt * 2.2), 1490
        c.drawLine(mx + 110, my + 110, mx + 280, my + 270, line(INK, 70))
        c.drawCircle(mx, my, 160, fill((220, 245, 255), 70))
        c.drawCircle(mx, my, 160, line(INK, 30))
    panel(cv, (24, 24, 1032, 870), top, 1.0 + lt * 0.04, (540, 420), -1)
    panel(cv, (24, 920, 1032, 976), bottom, 1.0 + lt * 0.04, (540, 1380), 1)
    if lt > 0.75:
        cv.save(); cv.translate(540, 900)
        burst(cv, 0, 0, 520, 190, RED, 20, t)
        text(cv, "IT'S YOURS!", 0, 0, 112, (255, 255, 255), 18, INK, -4)
        cv.restore()


def s_laugh(cv, t, lt, dur):
    def f(c, *a):
        classroom(c, t, (255, 214, 90), False)
        person(c, VALE, 540, 850 + 14 * abs(math.sin(t * 11)), 1.35, t, 'laugh')
        sfxword(c, 'HA HA!', 300, 360, 150, (255, 255, 255), -10, lt)
        if lt > 0.9:
            bubble(c, 540, 1650, ['YOU wrote these.', 'First day of school!'], 66, (560, 1250), lt=lt - 0.9)
    full(f, (540, 920))(cv, t, lt, dur)


def s_future(cv, t, lt, dur):
    def f(c, *a):
        c.drawRect(skia.Rect.MakeXYWH(-500, -500, 2100, 2900), fill((120, 214, 240)))
        rrect(c, 60, 200, 960, 900, 24, (176, 118, 70), 14)
        rrect(c, 96, 236, 888, 828, 12, (36, 110, 88), 8)
        text(c, 'LETTERS TO', 540, 400, 100, (255, 255, 255))
        text(c, 'FUTURE YOU', 540, 540, 110, YEL, 10)
        c.drawLine(180, 630, 900, 630, line((255, 255, 255), 10))
        text(c, 'write it in September', 540, 740, 56, (220, 245, 235), italic=True)
        text(c, 'open it in December', 540, 840, 56, (220, 245, 235), italic=True)
        person(c, VALE, 860, 1180, 0.5, t, 'smile')
        for k, (x, who, e) in enumerate(((190, KIDS[0], 'shock'), (540, KIDS[1], 'laugh'), (890, KIDS[2], 'blush'))):
            person(c, who, x, 1620, 0.72, t, e, (0, 0.6), seed=k)
            envelope(c, x, 1830, 0.33, t, lock=False, glow=False, rot=(k - 1) * 8)
    full(f, (540, 960), 1.0, 1.07)(cv, t, lt, dur)


def s_locked(cv, t, lt, dur):
    def f(c, *a):
        door(c, t, lt)
        x = -200 + 560 * min(1, lt / 0.8)
        person(c, KIDS[1], x, 900, 0.95, t, 'scared', (0.8, 0))
        arm(c, (x + 200, 1220), (765, 1000), KIDS[1]['shirt'], KIDS[1]['skin'], 90, 100)
        person(c, VALE, 850, 1560, 0.8, t, 'smug', (-0.6, -0.4))
        # the key, swinging
        c.save(); c.translate(560, 1500); c.rotate(14 * math.sin(t * 7))
        rrect(c, -18, 0, 36, 190, 12, YEL, 9)
        rrect(c, 0, 140, 66, 30, 8, YEL, 8)
        circle(c, 0, -20, 56, YEL, 10); circle(c, 0, -20, 20, (196, 126, 74), 8)
        c.restore()
        if lt > 0.8:
            sfxword(c, 'RATTLE!', 540, 320, 160, (255, 255, 255), -8, lt - 0.8)
        tag(c, 'NO ESCAPE', 540, 1800, RED, lt - 1.4, 76)
    full(f, (540, 960))(cv, t, lt, dur)


def s_watch(cv, t, lt, dur):
    def f(c, *a):
        rays(c, 540, 650, (60, 190, 170), (90, 210, 190), 20, t, 15)
        u = min(1, lt / 0.4)
        envelope(c, 540, 1620, 0.75, t, lock=False, glow=False, rot=170)
        watch(c, 540, 1320 - 660 * u, 1.3, t)
        for k, (x, y, r) in enumerate(((200, 420, -16), (890, 500, 14), (200, 1000, 10))):
            if (lt * 2 + k * 0.6) % 1.5 < 1.0:
                sfxword(c, 'TICK', x, y, 90, YEL, r, 1.0, False)
        if lt > 1.0:
            paper(c, 540, 1040, 780, 200, -4, ruled=False)
            text(c, 'NO CHICKENING OUT!', 540, 1040, 58, RED, 0, rot=-4, italic=True)
        halftone(c, a=22)
    full(f, (540, 900), 1.0, 1.08)(cv, t, lt, dur)


def s_shows(cv, t, lt, dur):
    def f(c, *a):
        classroom(c, t, (255, 184, 208))
        person(c, MAYA, 540, 720, 1.25, t, 'blush', (0, 0.5))
        u = min(1, lt / 0.6)
        y = 1650 - 120 * u
        paper(c, 540, y, 520, 420, 3, ruled=False)
        text(c, 'DO NOT LET', 540, y - 120, 54, (130, 40, 160), italic=True)
        text(c, 'HIM READ HIS.', 540, y - 45, 54, (130, 40, 160), italic=True)
        rrect(c, 290, y + 20, 500, 190, 10, (246, 234, 200), 9)
        text(c, '? ? ?', 540, y + 110, 70, (170, 150, 120))
        for x0, x1 in ((100, 285), (980, 795)):
            arm(c, (x0, 1180), (x1, y + 30), MAYA['shirt'], MAYA['skin'], 100, 120)
    full(f, (540, 960), 1.0, 1.06)(cv, t, lt, dur)


def s_first(cv, t, lt, dur):
    def f(c, *a):
        rays(c, 540, 700, (190, 120, 235), (210, 150, 245), 18, t, 22)
        reveal = max(0.001, t - W_(26, 'Ask') + 0.05) if t >= W_(26, 'Ask') - 0.05 else 0
        if reveal:
            hearts(c, t, 8)
        maya_letter(c, t, lt, reveal)
    full(f, (540, 930), 1.0, 1.07)(cv, t, lt, dur)


def s_race(cv, t, lt, dur):
    def half(who, bg1, bg2, y, label, look):
        def f(c):
            rays(c, 540, y, bg1, bg2, 16, t, 10)
            person(c, who, 540, y - 80, 1.05, t, 'determined', (0, 0.9))
            desk(c, y + 270)
            paper(c, 540, y + 350, 420, 200, look * 3)
            hx = 540 + 90 * math.sin(t * 16 + look)
            arm(c, (540 + look * 380, y + 200), (hx + look * 40, y + 330), who['shirt'], who['skin'], 90, 100)
            c.drawLine(hx + look * 40, y + 320, hx - look * 50, y + 390, line(INK, 30))
            c.drawLine(hx + look * 40, y + 320, hx - look * 50, y + 390, line(YEL, 16))
            tag(c, label, 540, y - (370 if look > 0 else 470), (255, 255, 255), lt, 52)
        return f
    panel(cv, (24, 24, 1032, 912), half(YOU, (90, 190, 120), (115, 210, 145), 480, 'YOU, SEPTEMBER', 1), 1.0, (540, 480), -1)
    panel(cv, (24, 984, 1032, 912), half(MAYA, (255, 150, 90), (255, 175, 115), 1440, 'MAYA, SEPTEMBER', -1), 1.0, (540, 1350), 1)
    burst(cv, 540, 940, 120, 80, YEL, 14, t)
    text(cv, 'VS', 540, 940, 80, RED, 12)


def s_both(cv, t, lt, dur):
    def f(c, *a):
        rays(c, 540, 850, (255, 100, 160), (255, 150, 190), 26, t, 30)
        k = 30 * min(1, lt / 1.5)
        person(c, YOU, 280 + k, 960, 0.95, t, 'blush', (0.9, 0), talk=lt < 1.2)
        person(c, MAYA, 800 - k, 960, 0.95, t, 'blush', (-0.9, 0), talk=lt < 1.2, seed=2)
        hearts(c, t, 14)
        if lt > 1.25:
            confetti(c, lt - 1.25)
        bubble(c, 320, 440, ['DANCE', 'WITH ME?'], 66, (300, 720), lt=lt - 0.2)
        bubble(c, 760, 440, ['DANCE', 'WITH ME?'], 66, (780, 720), lt=lt - 0.2)
        if lt > 1.25:
            sfxword(c, 'YES!!', 540, 1640, 220, YEL, -7, lt - 1.25)
    full(f, (540, 900), 1.0, 1.06)(cv, t, lt, dur)


def s_threat(cv, t, lt, dur):
    def top(c):
        rays(c, 540, 420, (255, 140, 180), (255, 170, 200), 20, t, 10)
        person(c, YOU, 540, 520, 1.45, t, 'smile', (0, 0.9), body=False)

    def bottom(c):
        rays(c, 540, 1300, (255, 200, 70), (255, 220, 110), 22, t, -10)
        desk(c, 1580)
        envelope(c, 540, 1420, 1.12, t, rot=-4, lock=False)
        watch(c, 540, 1480, 0.55, t)
        for k, (x, y, r) in enumerate(((190, 1080, -18), (870, 1040, 14))):
            if (t * 2 + k * 0.5) % 1.2 < 0.8:
                heart(c, x, y, 62)
                text(c, 'tick', x, y - 4, 40, (255, 255, 255), 6)
    panel(cv, (24, 24, 1032, 800), top, 1.0 + lt * 0.02, (540, 470), -1)
    panel(cv, (24, 848, 1032, 1048), bottom, 1.0 + lt * 0.02, (540, 1372), 1)


def s_end(cv, t, lt, dur):
    s_threat(cv, t, lt + 1.6, dur)
    u = min(1, lt / 0.25)
    cv.save(); cv.translate(540, 850); cv.rotate(-3); cv.scale(u, u)
    rrect(cv, -480, -88, 960, 176, 28, (255, 255, 255), 14)
    text(cv, 'GO, YOU!  - Sept. you', 0, 0, 68, RED, 10, INK)
    cv.restore()
    hearts(cv, t, 8, 1900)


def at(i, off=0.12):
    return max(0.0, L[i]['s'] - off)


SHOTS = [
    (0.0, s_hook),
    (at(1), s_openat3),
    (at(2), s_clock),
    (W_(2, 'Your') - 0.1, s_door),
    (at(3), s_peek),
    (at(4), s_pale),
    (at(5), s_hers),
    (at(6), s_him),
    (at(7), s_grab),
    (W_(7, 'It') - 0.1, s_rip),
    (at(8), card_shot(1, 0, (80, 180, 255), (115, 200, 255), x_timer)),
    (at(9), card_shot(2, 1, (255, 130, 90), (255, 155, 115), x_maya)),
    (at(10), card_shot(3, 2, (120, 200, 110), (145, 218, 130), x_eyes)),
    (at(11), s_under),
    (at(12), s_sept),
    (at(13), card_shot(4, 3, (150, 90, 210), (175, 115, 230), x_eyes)),
    (at(14), s_behind),
    (at(15), s_plenty),
    (at(16), card_shot(4, 4, (255, 90, 90), (255, 120, 110), x_eyes, True)),
    (at(17), s_wait),
    (at(18), s_tape),
    (at(19), s_dance),
    (at(20), s_hand),
    (at(21), s_laugh),
    (at(22), s_future),
    (at(23), s_locked),
    (at(24), s_watch),
    (at(25), s_shows),
    (at(26), s_first),
    (at(27), s_race),
    (at(28), s_both),
    (at(29), s_threat),
    (at(30), s_end),
]

if __name__ == '__main__':
    mode, out = sys.argv[1], os.path.abspath(sys.argv[2])
    if mode == 'stills':
        ts = []
        for i, (s, _) in enumerate(SHOTS):
            e = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TM['duration']
            ts.append(round(s + (e - s) * 0.8, 2))
        render(SHOTS, HERE, out, ts)
    else:
        render(SHOTS, HERE, out)
