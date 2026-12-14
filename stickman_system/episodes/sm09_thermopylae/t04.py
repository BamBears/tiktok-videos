"""Episode t04 (sm09): Thermopylae, the last stand. Black-silhouette heroic look. 66 s."""
import json, math, os, random, sys
sys.path.insert(0, '/home/claude/ep'); sys.path.insert(0, '/home/claude/ep')
import skia
from stick import *
import t03_helpers as T3
from t03_helpers import (BLK, GOLD, RED, BAND, push, gsky, sun, hills, cliff, band, torch_glow, typed, counter, hoplite, persian, horde,
                 arrows, stars)

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
AUD = TM['duration']
TEND = AUD + 0.02
DUR = AUD + 1.8


def wt(word, n=0):
    k = 0
    for ln in TM['lines']:
        for w in ln['words']:
            if w['w'].strip('.,?!').lower() == word.lower():
                if k == n:
                    return w['s']
                k += 1
    raise KeyError(word)


def LS(i):
    return TM['lines'][i]['s']


SUN4 = [(0, '#220f1c'), (0.4, '#7c2a2c'), (0.7, '#d9702c'), (0.9, '#f4b266')]
DAWN = [(0, '#2a1224'), (0.4, '#b03a2c'), (0.72, '#f59a3c'), (1, '#fdd48e')]
NIGHT = [(0, '#06070e'), (0.5, '#121828'), (1, '#2a3048')]
DUSK = [(0, '#18101c'), (0.35, '#5c2430'), (0.65, '#b95a2c'), (1, '#e9a35c')]


def steam(cv, t, x, y, n=14, seed=1, a=0.35):
    r = random.Random(seed)
    for i in range(n):
        ph = (t * 0.35 + r.random()) % 1
        px = x + (r.random() - 0.5) * 160 + 30 * math.sin(t * 1.5 + i)
        py = y - ph * 520
        rad = 30 + ph * 90
        cv.drawCircle(px, py, rad, paint(shader=radial(px, py, rad, [(0, '#f2e8d8', a * (1 - ph)), (1, '#f2e8d8', 0)])))


def trireme(cv, x, y, s=1.0, face=1, t=0.0, ph=0.0, sail='#d9cdb0', a=1.0):
    cv.save(); cv.translate(x, y + 5 * math.sin(t * 1.6 + ph)); cv.scale(face * s, s); cv.rotate(0.03 * math.sin(t * 1.4 + ph))
    hull = skia.Path(); hull.moveTo(-170, -40); hull.lineTo(190, -40); hull.quadTo(220, -60, 240, -110); hull.quadTo(180, -10, 120, 0); hull.lineTo(-110, 0); hull.quadTo(-170, -10, -190, -70); hull.close()
    cv.drawPath(hull, paint(BLK, a))
    for i in range(9):
        ox = -120 + i * 36; sw = 14 * math.sin(t * 3 + i * 0.5 + ph)
        cv.drawLine(ox, -20, ox - 40, 40 + sw, paint(BLK, a, stroke=5))
    cv.drawLine(10, -40, 10, -330, paint(BLK, a, stroke=9))
    sl = skia.Path(); sl.moveTo(14, -320); sl.lineTo(160 + 12 * math.sin(t * 2 + ph), -300); sl.lineTo(150, -120); sl.lineTo(14, -110); sl.close()
    cv.drawPath(sl, paint(sail, a)); cv.drawPath(sl, paint(BLK, a, stroke=5))
    cv.drawLine(90, -300, 90, -120, paint('#b0a58a', a, stroke=3))
    fl = skia.Path(); fl.moveTo(10, -330); fl.lineTo(-40, -318 + 5 * math.sin(t * 5)); fl.lineTo(10, -300); fl.close(); cv.drawPath(fl, paint(RED, a))
    cv.restore()


def sea(cv, t, y0, top='#5a2a30', bot='#1c0d14'):
    cv.drawRect(skia.Rect.MakeXYWH(0, y0, W, H - y0), paint(shader=linear(0, y0, 0, BAND + 60, [(0, top, 1), (1, bot, 1)])))
    for i in range(18):
        yy = y0 + 20 + i * ((BAND - y0) / 18)
        for k in range(4):
            xx = (k * 300 + i * 97 + t * (30 + i * 3)) % (W + 200) - 100
            cv.drawLine(xx, yy, xx + 60 + i * 4, yy, paint('#f4b070', 0.22, stroke=3))


# ---------------------------------------------------------------- scenes
def s_est(cv, t, a, b):  # establishing sunset over the plain
    gsky(cv, SUN4)
    cv.save(); push(cv, t, a, b, 1.0, 1.12, 700, 900)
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


def s_300(cv, t, a, b):
    gsky(cv, [(0, '#220f1c'), (0.45, '#8a2e2a'), (0.75, '#e07a30'), (1, '#f6bd72')])
    cv.save(); push(cv, t, a, b + 0.2, 1.0, 1.18, 540, 1000)
    sun(cv, 540, 980, 150)
    hills(cv, 1180, 220, '#4a1d24', 21, 10); hills(cv, 1290, 140, '#240f18', 22, 12)
    for i in range(9):
        hoplite(cv, 130 + i * 106, 1470, 0.78, 1, t, i, 'stand', a=0.95)
    hoplite(cv, 540, 1500, 2.5, 1, t, 0, 'raise')
    cv.restore()
    band(cv)
    counter(cv, int(300 * e_out(seg(t, wt('three'), wt('three') + 0.9))), 520, 'SPARTANS', t, wt('three') - 0.1, 260)
    stamp(cv, '+ ~7,000 GREEKS', t, wt('thousands') - 0.05, 790, 64, '#ffffff', under=RED)
    vignette(cv, 0.6)


def s_gates(cv, t, a, b):  # the Hot Gates: steam, cliffs, sea
    gsky(cv, [(0, '#1b0e1c'), (0.4, '#6e2a30'), (0.7, '#d8742e'), (1, '#f2b068')])
    cv.save(); push(cv, t, a, b, 1.0, 1.2, 540, 1000)
    sun(cv, 540, 1050, 120)
    hills(cv, 1220, 200, '#35171f', 31, 10)
    cliff(cv, -1, 400, 400, seed=5, jag=90); cliff(cv, 1, 400, 460, seed=6, jag=90)
    steam(cv, t, 540, 1480, 16, 2, 0.45); steam(cv, t, 400, 1490, 8, 5, 0.3); steam(cv, t, 700, 1490, 8, 7, 0.3)
    for i in range(6):
        hoplite(cv, 410 + i * 50, 1500 - 6 * (i % 2), 0.8, 1, t, i, 'stand')
    cv.restore()
    band(cv)
    stamp(cv, 'THE HOT GATES', t, wt('hot') - 0.1, 480, 140, '#ffffff', under=RED)
    vignette(cv, 0.6)


def s_narrow(cv, t, a, b):  # narrow strip: only a few can fight at once
    gsky(cv, [(0, '#1b0e1c'), (0.4, '#70302e'), (0.7, '#d27030'), (1, '#f0ad66')])
    cv.save(); push(cv, t, a, b, 1.0, 1.22, 540, 1100)
    sun(cv, 540, 1000, 110)
    hills(cv, 1180, 180, '#34161f', 33, 10)
    cliff(cv, -1, 330, 480, seed=8, jag=80); cliff(cv, 1, 330, 520, seed=9, jag=80)
    # Persians queue up behind the gap, only 3 reach the Greeks
    for k in range(14):
        persian(cv, 700 + (k % 7) * 38 + 8 * math.sin(t * 5 + k), 1500 - 28 * (k // 7), 0.6, -1, t, k)
    for i in range(3):
        hoplite(cv, 360 + i * 56, 1500 - 5 * (i % 2), 0.95, 1, t, i, 'fight')
    cv.restore()
    band(cv)
    n = 3 if t > wt('few') - 0.05 else 0
    stamp(cv, 'ONLY A FEW CAN FIGHT', t, wt('only') - 0.05, 470, 80, '#ffffff', under=RED, sub='AT ONCE', t1=wt('once') - 0.2)
    vignette(cv, 0.6)


def s_army(cv, t, a, b):
    gsky(cv, DUSK)
    cv.save(); push(cv, t, a - 0.05, b + 0.1, 1.0, 1.2, 540, 1100)
    sun(cv, 300, 900, 90, glow='#ff9a50')
    hills(cv, 1000, 150, '#4a1d26', 41, 14)
    mv = seg(t, a, b)
    horde(cv, t, -60, W + 80, 1020, 3, 30, 0.2, 0.26, seed=7, density=36, move=-30 * mv)
    horde(cv, t, -40, W + 60, 1140, 4, 52, 0.34, 0.5, seed=8, density=50, move=-50 * mv, flags=False)
    horde(cv, t, -30, W + 40, 1360, 3, 70, 0.7, 0.9, seed=9, density=70, move=-80 * mv, flags=False)
    cv.restore()
    band(cv)
    stamp(cv, "XERXES' ARMY", t, wt('xerxes') - 0.1, 520, 130, '#ffffff', under=RED)
    embers(cv, t, 0, W, 1500, 20, seed=4, k=0.7)
    vignette(cv, 0.6)


def s_clash(cv, t, a, b):
    gsky(cv, [(0, '#1c1020'), (0.45, '#5a2630'), (0.75, '#c35a2a'), (1, '#e69a58')])
    cv.save(); push(cv, t, a, b, 1.0, 1.15, 400, 1200, 8)
    sun(cv, 820, 950, 100)
    hills(cv, 1100, 160, '#3a1a22', 51, 12)
    wv = (t - a) * 1.9
    for k in range(3):
        for i in range(5):
            px = 1200 - ((wv * 280 + k * 330 + i * 54) % 1100)
            persian(cv, px, 1500 - 8 * (i % 2), 0.7, -1, t, i + k)
    for i in range(4):
        hoplite(cv, 150 + i * 105, 1500 - 5 * (i % 2), 1.0, 1, t, i, 'fight')
    cv.restore()
    band(cv)
    arrows(cv, t, 22, 0, W, 300, 1400, seed=6, a=0.6)
    w0, w1 = wt('wave', 0), wt('wave', 1)
    lab = '1' if t < w0 + 0.4 else ('2' if t < w1 + 0.4 else '3')
    stamp(cv, 'WAVE ' + lab, t, a + 0.02, 520, 150, '#ffffff', under=RED, rot=-3)
    vignette(cv, 0.6)


def s_wall(cv, t, a, b):
    gsky(cv, [(0, '#150b18'), (0.4, '#4c1f2a'), (0.75, '#b0502a'), (1, '#dd8a50')])
    cv.save(); push(cv, t, a, b, 1.0, 1.3, 330, 1250, 10)
    hills(cv, 1130, 150, '#33161e', 61, 12)
    for i in range(6):
        hoplite(cv, 120 + i * 100, 1500, 1.25, 1, t, i, 'fight')
    for i in range(4):
        persian(cv, 880 + (i % 2) * 90 + 20 * math.sin(t * 8 + i), 1500 - 20 * (i // 2), 0.95, -1, t, i * 2)
    cv.restore()
    band(cv)
    arrows(cv, t, 46, 0, W, 100, 1450, seed=8, a=0.85, spd=1.8)
    stamp(cv, 'DAY 2', t, wt('days') + 0.2, 520, 150, GOLD, under=RED, rot=-3)
    vignette(cv, 0.65)


def s_hold(cv, t, a, b):  # they could not break through
    gsky(cv, [(0, '#241020'), (0.4, '#8a3030'), (0.72, '#ee8c3a'), (1, '#fcc880')])
    cv.save(); push(cv, t, a, b, 1.0, 1.25, 540, 1150)
    sun(cv, 540, 1000, 170, glow='#ffd08a')
    hills(cv, 1200, 200, '#5a2227', 71, 12)
    for i in range(7):
        hoplite(cv, 90 + i * 150, 1500, 1.35, 1, t, i, 'stand')
    for i in range(6):
        k = seg(t, a, b)
        persian(cv, 1100 - 260 * (1 - e_out(k)) * 0 + 40 * i + 260 * k * (1 + i % 2) * 0.6, 1500, 0.6, 1, t, i, a=0.85)
    cv.restore()
    band(cv)
    stamp(cv, 'NOBODY GETS THROUGH', t, wt('mighty') - 0.05, 520, 90, GOLD, under=RED)
    embers(cv, t, 0, W, 1500, 30, seed=3, k=0.9)
    vignette(cv, 0.6)


def s_traitor(cv, t, a, b):
    gsky(cv, NIGHT)
    stars(cv, 70, 5, 800, 0.9, t)
    cv.drawCircle(820, 330, 90, paint(shader=radial(820, 330, 240, [(0, '#c8d4ff', 0.35), (1, '#c8d4ff', 0)])))
    cv.drawCircle(820, 330, 70, paint('#eef2ff'))
    cv.save(); push(cv, t, a, b, 1.0, 1.2, 540, 1100)
    hills(cv, 900, 260, '#0d1220', 81, 10); hills(cv, 1100, 240, '#070a12', 82, 9)
    pth = skia.Path(); pth.moveTo(60, 1500); pth.quadTo(500, 1350, 380, 1220); pth.quadTo(250, 1100, 700, 1000); pth.quadTo(900, 950, 960, 800)
    cv.drawPath(pth, paint('#1a2236', 0.9, stroke=18))
    prog = e_io(seg(t, a, b + 0.5))
    for i in range(3):
        u = clamp(prog * 1.1 - i * 0.12, 0, 1)
        if u <= 0:
            continue
        px = lerp(120, 940, u) + 60 * math.sin(u * 6 + i); py = lerp(1470, 820, u) - 100 * math.sin(u * 3.1)
        persian(cv, px, py, 0.42, 1, t, i, col='#04050a')
        torch_glow(cv, px + 14, py - 80, 55, 0.7)
    cv.restore()
    band(cv, '#04050a')
    stamp(cv, 'EPHIALTES', t, wt('ephialtes'), 500, 120, '#ffffff', under=RED)
    stamp(cv, 'BETRAYED', t, wt('secret') + 0.1, 680, 90, RED, under=None)
    vignette(cv, 0.7)


def s_elite(cv, t, a, b):  # the elite column marches around the mountain by night
    gsky(cv, NIGHT)
    stars(cv, 80, 9, 700, 0.9, t)
    cv.drawCircle(300, 300, 100, paint(shader=radial(300, 300, 280, [(0, '#c8d4ff', 0.3), (1, '#c8d4ff', 0)])))
    cv.drawCircle(300, 300, 78, paint('#eef2ff'))
    cv.save(); push(cv, t, a, b, 1.15, 1.0, 540, 900)
    hills(cv, 800, 220, '#0d1220', 91, 9)
    hills(cv, 1000, 240, '#080b14', 92, 10)
    for k in range(26):
        u = (k * 0.045 + (t - a) * 0.12) % 1.2
        tx = lerp(-100, 1180, u); ty = 820 - 150 * math.sin(clamp(u, 0, 1) * 3.0) + 30 * math.sin(k)
        persian(cv, tx, ty + 80, 0.26, 1, t, k, col='#03040a')
        torch_glow(cv, tx + 8, ty + 30, 30, 0.7)
    hills(cv, 1280, 200, '#04050a', 93, 9)
    cv.restore()
    band(cv, '#04050a')
    stamp(cv, 'ELITE TROOPS', t, wt('elite') - 0.1, 500, 110, '#ffffff', under=RED)
    vignette(cv, 0.7)


def s_surround(cv, t, a, b):  # dawn: surrounded
    gsky(cv, [(0, '#2a1224'), (0.4, '#8a3a38'), (0.75, '#d98446'), (1, '#f2b878')])
    cv.save(); push(cv, t, a, b, 1.0, 1.15, 540, 1100)
    sun(cv, 540, 1060, 120, glow='#ffd08a')
    hills(cv, 1150, 180, '#4a2028', 95, 10)
    for i in range(9):
        persian(cv, 960 + (i % 3) * 50, 1150 - 40 * (i // 3) + 12 * math.sin(t * 4 + i), 0.45, -1, t, i, col='#1a0b10')
        torch_glow(cv, 975 + (i % 3) * 50, 1070 - 40 * (i // 3), 28, 0.6)
    for i in range(7):
        hoplite(cv, 120 + i * 120, 1500, 0.9, 1, t, i, 'stand')
    for i in range(10):
        persian(cv, 20 + i * 24, 1150 + 8 * (i % 2), 0.4, 1, t, i, col='#1a0b10')
    cv.restore()
    band(cv)
    stamp(cv, 'SURROUNDED', t, wt('surrounded') - 0.25, 520, 130, '#ffffff', under=RED)
    vignette(cv, 0.65)


def s_home(cv, t, a, b):
    gsky(cv, DAWN)
    cv.save(); push(cv, t, a, b, 1.0, 1.1, 540, 1100)
    sun(cv, 540, 1000, 160, glow='#ffd08a')
    hills(cv, 1180, 200, '#5a2328', 91, 12); hills(cv, 1300, 120, '#2a1119', 92, 12)
    for i in range(14):
        x = 900 - ((t - a) * 90 + i * 85) % 1300
        hoplite(cv, x, 1500, 0.75, -1, t, i, 'walk', plume='#7a2b26', a=0.95)
    hoplite(cv, 800, 1500, 2.0, 1, t, 0, 'stand')
    cv.restore()
    band(cv)
    stamp(cv, 'GO HOME', t, wt('home') - 0.2, 520, 140, '#ffffff', under=RED)
    embers(cv, t, 0, W, 1500, 24, seed=6, k=0.7)
    vignette(cv, 0.6)


def s_stay(cv, t, a, b):
    gsky(cv, DAWN)
    cv.save(); push(cv, t, a, b, 1.0, 1.25, 540, 1050)
    sun(cv, 540, 1000, 190, glow='#ffd08a')
    hills(cv, 1200, 220, '#5a2227', 101, 12); hills(cv, 1320, 140, '#27101a', 102, 12)
    for row in range(2):
        for i in range(10):
            hoplite(cv, 40 + i * 110 + 20 * row, 1470 + 30 * row, 0.82, 1, t, i + row, 'stand')
    hoplite(cv, 540, 1500, 2.8, 1, t, 0, 'raise')
    cv.restore()
    band(cv)
    stamp(cv, '300', t, wt('stayed') - 0.1, 450, 300, GOLD, under=None)
    stamp(cv, 'STAYED', t, wt('stayed') + 0.15, 690, 90, '#ffffff', under=RED)
    embers(cv, t, 0, W, 1500, 30, seed=8, k=0.9)
    vignette(cv, 0.6)


def s_thesp(cv, t, a, b):
    gsky(cv, [(0, '#2a1224'), (0.4, '#a83a30'), (0.72, '#f08a3a'), (1, '#fbc880')])
    cv.save(); push(cv, t, a, b, 1.0, 1.2, 540, 1100)
    sun(cv, 540, 1000, 170, glow='#ffd08a')
    hills(cv, 1200, 200, '#5a2227', 111, 12)
    for i in range(6):
        hoplite(cv, 70 + i * 90, 1490, 0.95, 1, t, i, 'stand')
    for row in range(3):
        for i in range(8):
            hoplite(cv, 620 + i * 60 + 18 * row, 1470 + 14 * row, 0.8, 1, t, i + row, 'stand', plume='#d9a32a')
    cv.restore()
    band(cv)
    n = int(700 * e_out(seg(t, wt('seven'), wt('seven') + 0.8)))
    stamp(cv, str(n), t, wt('seven') - 0.05, 470, 220, GOLD, under=None)
    stamp(cv, 'THESPIANS', t, wt('seven') + 0.1, 640, 80, '#ffffff', under=RED)
    embers(cv, t, 0, W, 1500, 26, seed=5, k=0.8)
    vignette(cv, 0.6)


def s_spears(cv, t, a, b):  # spears break
    gsky(cv, [(0, '#2a0d10'), (0.45, '#a02a20'), (0.75, '#f0782c'), (1, '#f9b060')])
    cv.save(); push(cv, t, a, b, 1.0, 1.3, 540, 1250, 14)
    hills(cv, 1150, 200, '#4a1a1e', 121, 12)
    for i in range(4):
        hoplite(cv, 110 + i * 120, 1500, 1.2, 1, t, i, 'fight')
    for i in range(8):
        persian(cv, 700 + (i % 4) * 80 + 14 * math.sin(t * 9 + i), 1500 - 30 * (i // 4), 0.95, -1, t, i)
    # broken spear fragments flying
    tb = wt('spears') + 0.45
    if t > tb:
        u = t - tb
        for k in range(6):
            fx = 560 + 70 * k + 160 * u * (1 + 0.3 * (k % 3)); fy = 1100 - 220 * u + 520 * u * u + 20 * k
            cv.save(); cv.translate(fx, fy); cv.rotate(6 * u + k)
            cv.drawLine(-30, 0, 30, 0, paint('#c9c4b5', 0.9, stroke=5)); cv.restore()
    cv.restore()
    band(cv)
    arrows(cv, t, 40, 0, W, 0, 1450, seed=3, a=0.8, spd=2.0)
    stamp(cv, 'SPEARS BROKE', t, wt('spears') + 0.3, 520, 120, '#ffffff', under=RED)
    vignette(cv, 0.65)


def s_swords(cv, t, a, b):  # swords, then bare hands
    gsky(cv, [(0, '#240a0e'), (0.45, '#901e1c'), (0.75, '#e0661e'), (1, '#f4a050')])
    cv.save(); push(cv, t, a, b, 1.0, 1.35, 500, 1250, 18)
    hills(cv, 1160, 200, '#421418', 131, 12)
    for i in range(4):
        x = 280 + i * 120
        hoplite(cv, x, 1500, 1.3, 1, t, i, 'fight', spear=False)
        sw = math.sin(t * 11 + i) * 0.5
        cv.save(); cv.translate(x + 40, 1500 - 220); cv.rotate(-0.8 + sw)
        cv.drawLine(0, 0, 90, 0, paint('#d8d3c4', 0.95, stroke=7)); cv.restore()
    for i in range(7):
        persian(cv, 760 + (i % 4) * 80 + 16 * math.sin(t * 9 + i), 1500 - 28 * (i // 4), 1.0, -1, t, i)
    cv.restore()
    band(cv)
    explosion_t = wt('swords')
    stamp(cv, 'SWORDS', t, wt('swords') - 0.05, 470, 110, '#ffffff', under=RED)
    stamp(cv, 'BARE HANDS', t, wt('hands') - 0.1, 640, 100, GOLD, under=RED)
    embers(cv, t, 0, W, 1500, 40, seed=10, k=1.0)
    vignette(cv, 0.7)


def s_fell(cv, t, a, b):  # Leonidas falls, the line holds to the end
    gsky(cv, [(0, '#1c0a0e'), (0.4, '#7a2420'), (0.72, '#d9622a'), (1, '#f0a45a')])
    cv.save(); push(cv, t, a, b, 1.0, 1.2, 540, 1200, 10)
    sun(cv, 540, 980, 200, glow='#ff9a50')
    hills(cv, 1200, 210, '#3c1418', 141, 12)
    k = seg(t, wt('fell'), wt('fell') + 0.9)
    for i in range(6):
        hoplite(cv, 60 + i * 170, 1500, 1.0, 1, t, i, 'stand', a=0.9)
    cv.save(); cv.translate(540, 1500); cv.rotate(-1.35 * e_in(k) * 0 + (-1.2 * e_in(k)))
    hoplite(cv, 0, 0, 2.6, 1, t, 0, 'raise')
    cv.restore()
    cv.restore()
    band(cv)
    arrows(cv, t, 60, 0, W, 0, 1450, seed=4, a=0.9, spd=2.0)
    stamp(cv, 'LEONIDAS FELL', t, wt('fell') - 0.1, 480, 120, '#ffffff', under=RED)
    vignette(cv, 0.7)


def s_mound(cv, t, a, b):  # they stood: the huge sun
    gsky(cv, DAWN)
    cv.save(); push(cv, t, a, b, 1.0, 1.15, 540, 1100)
    sun(cv, 540, 900, 230, glow='#ffd08a')
    hills(cv, 1180, 200, '#5a2227', 151, 12); hills(cv, 1320, 140, '#27101a', 152, 12)
    hoplite(cv, 540, 1500, 3.2, 1, t, 0, 'raise')
    for i in range(7):
        hoplite(cv, 70 + i * 160, 1490, 0.9, 1, t, i, 'stand', a=0.95)
    cv.restore()
    band(cv)
    stamp(cv, 'THEY BOUGHT TIME', t, wt('bought') - 0.05, 480, 100, GOLD, under=RED)
    embers(cv, t, 0, W, 1500, 40, seed=9, k=1.0)
    vignette(cv, 0.55)


def s_sea(cv, t, a, b):  # Salamis: Greek ships
    gsky(cv, [(0, '#1e1020'), (0.4, '#7c2c34'), (0.7, '#e0782e'), (1, '#f6bc72')])
    cv.save(); push(cv, t, a, b, 1.0, 1.15, 540, 1100)
    sun(cv, 540, 1000, 170, glow='#ffd08a')
    hills(cv, 1090, 140, '#3a1920', 161, 12)
    sea(cv, t, 1090, '#8a3a30', '#1c0d14')
    for i in range(5):
        trireme(cv, 160 + i * 230, 1300 + 40 * (i % 2), 0.75 + 0.12 * (i % 2), 1 if i % 2 else -1, t, i)
    cv.restore()
    band(cv)
    stamp(cv, 'SALAMIS', t, wt('sea') - 0.2, 480, 130, '#ffffff', under=RED, sub='480 BC', t1=wt('sea') + 0.2)
    embers(cv, t, 0, W, 1500, 20, seed=2, k=0.7)
    vignette(cv, 0.6)


def s_land(cv, t, a, b):  # Plataea: the army wins on land
    gsky(cv, [(0, '#22101e'), (0.4, '#7c2a2c'), (0.7, '#d9702c'), (1, '#f4b266')])
    cv.save(); push(cv, t, a, b, 1.0, 1.15, 540, 1100)
    sun(cv, 540, 950, 160, glow='#ffd08a')
    hills(cv, 1100, 180, '#3d1a22', 171, 12); hills(cv, 1250, 110, '#24101a', 172, 14)
    for row in range(3):
        for i in range(11):
            hoplite(cv, 30 + i * 100 + 25 * row, 1440 + 32 * row, 0.8, 1, t, i + row, 'walk', a=1.0)
    cv.restore()
    band(cv)
    stamp(cv, 'PLATAEA', t, wt('land') - 0.2, 480, 130, '#ffffff', under=RED, sub='479 BC', t1=wt('land') + 0.2)
    embers(cv, t, 0, W, 1500, 30, seed=7, k=0.8)
    vignette(cv, 0.6)


def cEnd(cv, t, a, b):
    gsky(cv, [(0, '#0a0508'), (1, '#1c0c10')])
    sun(cv, 540, 760, 90, col='#c8892f', glow='#a8561e')
    hills(cv, 1180, 160, '#0e0608', 131, 10)
    u = seg(t, TEND, TEND + 0.4)
    draw_text(cv, 'THERMOPYLAE', W / 2, 1000, TF_TITLE, 150, '#f3ede2', u, stroke=12)
    draw_text(cv, '480 BC  |  THE LAST STAND', W / 2, 1110, TF_TITLE, 72, GOLD, u, stroke=8)
    vignette(cv, 0.5)


def mk(fn, a, b):
    return (a, b, (lambda cv, t, fn=fn, a=a, b=b: fn(cv, t, a, b)), None)


_L = [LS(i) for i in range(13)]
SC = [
    (0.0, 3.2, s_est), (3.2, 5.6, s_300), (5.6, _L[1] + 2.0, s_gates), (_L[1] + 2.0, _L[2] - 0.05, s_narrow),
    (_L[2] - 0.05, _L[3] - 0.02, s_army), (_L[3] - 0.02, _L[3] + 2.0, s_clash), (_L[3] + 2.0, _L[4] - 0.02, s_wall),
    (_L[4] - 0.02, _L[5] - 0.02, s_hold), (_L[5] - 0.02, _L[5] + 3.0, s_traitor), (_L[5] + 3.0, _L[6] - 0.02, s_elite),
    (_L[6] - 0.02, _L[7] - 0.02, s_elite), (_L[7] - 0.02, _L[8] - 0.02, s_surround), (_L[8] - 0.02, _L[8] + 3.2, s_home),
    (_L[8] + 3.2, _L[9] - 0.02, s_stay), (_L[9] - 0.02, _L[10] - 0.02, s_thesp), (_L[10] - 0.02, _L[10] + 3.3, s_spears),
    (_L[10] + 3.3, _L[11] - 0.02, s_swords), (_L[11] - 0.02, _L[12] - 0.02, s_fell), (_L[12] - 0.02, _L[12] + 2.4, s_mound),
    (_L[12] + 2.4, _L[12] + 4.3, s_sea), (_L[12] + 4.3, TEND, s_land),
]
SCENES = [mk(fn, a, b) for a, b, fn in SC] + [(TEND, DUR + 0.5, (lambda cv, t: cEnd(cv, t, TEND, DUR)), 'fade')]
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
