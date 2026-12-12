"""Episode 7: The Halifax Explosion, 6 December 1917 (~69 s)."""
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
                if k == n:
                    return w['s']
                k += 1
    raise KeyError(word)

def ls(i):
    return TM['lines'][i]['s']

def push(cv, t, a, b, z0, z1, cx=W/2, cy=H/2, sh=0.0):
    z = lerp(z0, z1, e_io(seg(t, a, b)))
    cv.translate(cx + sh*wobble(t, 3, 9), cy + sh*wobble(t, 9, 9)); cv.scale(z, z); cv.translate(-cx, -cy)

def rect(cv, x, y, w, h, col, a=1.0, ol=5):
    r = skia.Rect.MakeXYWH(x, y, w, h)
    cv.drawRect(r, paint(col, a))
    if ol: cv.drawRect(r, paint(INK, a, stroke=ol))

def poly(cv, pts, col, a=1.0, ol=5):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); cv.drawPath(p, paint(col, a))
    if ol: cv.drawPath(p, paint(INK, a, stroke=ol))

def circ(cv, x, y, r, col, a=1.0, ol=5):
    cv.drawCircle(x, y, r, paint(col, a))
    if ol: cv.drawCircle(x, y, r, paint(INK, a, stroke=ol))

def txt(cv, s, x, y, size, col='#ffffff', a=1.0, st=9):
    draw_text(cv, s, x, y, TF_TITLE, size, col, a, stroke=st, shadow=0.5)

def pop(cv, t, t0, s, x, y, size, col='#ffffff'):
    if t < t0: return
    k = e_back(seg(t, t0, t0+0.25))
    cv.save(); cv.translate(x, y); cv.scale(0.4+0.6*k, 0.4+0.6*k); cv.rotate(-3)
    txt(cv, s, 0, 0, size, col, seg(t, t0, t0+0.12), 11)
    cv.restore()

# ---------------------------------------------------------------- backgrounds
def winter_sky(cv, t, top='#24365c', bot='#c99a86', sun=True):
    sky(cv, [(0, top, 1), (1, bot, 1)])
    if sun:
        cv.drawCircle(840, 420, 150, paint('#ffe1a8', 0.35, blur=40)); cv.drawCircle(840, 420, 70, paint('#ffeec4'))
    r = random.Random(3)
    for i in range(7):
        x = (r.random()*1300 + t*18*(0.5+r.random())) % 1500 - 200
        y = 180 + r.random()*560
        for k in range(3):
            cv.drawOval(skia.Rect.MakeXYWH(x+k*60, y-(k == 1)*26, 150, 60), paint('#ffffff', 0.22))

def hills(cv, base):
    for col, b, amp, seed in (('#34425f', base-90, 150, 5), ('#28344c', base-30, 110, 9)):
        r = random.Random(seed); pts = [(-50, 1920)]
        x = -50
        while x <= 1150:
            pts.append((x, b - r.uniform(0.3, 1)*amp)); x += 150
        pts.append((1150, 1920))
        poly(cv, pts, col, ol=0)

def house(cv, x, base, w, h, col, roof='#5a2f2a', lit=True, ruin=False, t=0):
    if ruin:
        r = random.Random(int(x))
        poly(cv, [(x, base), (x, base-h*r.uniform(.3, .7)), (x+w*.25, base-h*.25), (x+w*.5, base-h*r.uniform(.4, .8)), (x+w*.7, base-h*.2), (x+w, base-h*r.uniform(.2, .5)), (x+w, base)], shade(col, 0.35))
        for i in range(5):
            bx = x + r.uniform(0, w); cv.drawLine(bx, base-8, bx+r.uniform(-60, 60), base-r.uniform(30, 120), paint('#2c2018', 1, stroke=9))
        return
    rect(cv, x, base-h, w, h, col)
    poly(cv, [(x-16, base-h), (x+w/2, base-h-w*0.42), (x+w+16, base-h)], roof)
    cv.drawLine(x, base-h-8, x+w/2, base-h-w*0.42+6, paint('#ffffff', 0.85, stroke=10))
    for i in range(2):
        for j in range(2):
            rect(cv, x+w*(0.16+0.44*i), base-h+24+j*h*0.42, w*0.24, h*0.24, '#ffd87a' if lit else '#3a4866', ol=4)

def town(cv, base, t=0, ruin=False, seed=2, x0=-30):
    r = random.Random(seed); x = x0
    cols = ['#8a4b43', '#5f7488', '#a3875f', '#6d7a5e', '#7b5d7a']
    while x < 1100:
        w = r.uniform(110, 170); h = r.uniform(110, 210)
        house(cv, x, base, w, h, r.choice(cols), ruin=ruin, t=t)
        x += w + 18

def water(cv, t, y, col='#1d3a55', bottom=H):
    cv.drawRect(skia.Rect.MakeXYWH(0, y, W, bottom-y), paint(col))
    cv.drawLine(0, y, W, y, paint(INK, 1, stroke=5))
    r = random.Random(8)
    for i in range(80):
        yy = y + 20 + r.random()*(min(bottom, H)-y-40)
        x = (r.random()*1200 + t*(30+40*r.random())) % 1200 - 60
        cv.drawLine(x, yy, x+30+r.random()*60, yy, paint('#9fc4e0', 0.25+0.2*math.sin(t*3+i), stroke=4))

def ground(cv, y, col='#dfe6ee', seed=4):
    cv.drawRect(skia.Rect.MakeXYWH(0, y, W, H-y), paint(col))
    cv.drawLine(0, y, W, y, paint(INK, 1, stroke=5))
    r = random.Random(seed)
    for i in range(70):
        x = r.random()*W; yy = y+20+r.random()*(H-y-30)
        cv.drawOval(skia.Rect.MakeXYWH(x, yy, 10+r.random()*30, 6+r.random()*8), paint(shade(col, 0.22), 0.8))

def harbor(cv, t, y=1050, smoke=True):
    winter_sky(cv, t)
    hills(cv, y)
    if smoke:
        for i, x in enumerate((180, 620, 930)):
            smoke_column(cv, t, x, y-230, 0.45, i, col='#8d8a92', a=0.4)
    town(cv, y, t)
    water(cv, t, y)
    for i in range(3):   # gulls
        x = (200 + i*310 + t*70) % 1200 - 60; yy = 300 + i*60 + 20*math.sin(t*3+i)
        f = 14*math.sin(t*9+i)
        cv.drawLine(x-28, yy-f, x, yy, paint(INK, 0.8, stroke=5)); cv.drawLine(x, yy, x+28, yy-f, paint(INK, 0.8, stroke=5))

def ship(cv, x, y, s=1.0, face=1, hull='#2a2c33', flag=None, barrels=False, a=1.0):
    cv.save(); cv.translate(x, y); cv.scale(face*s, s)
    poly(cv, [(-300, -60), (330, -70), (260, 50), (-260, 50)], hull)
    poly(cv, [(-262, 22), (278, 22), (260, 50), (-260, 50)], '#8c2f28', ol=3)
    rect(cv, -200, -130, 190, 70, '#d8d2c4')
    for i in range(4): circ(cv, -175+i*45, -96, 10, '#32445e', ol=3)
    rect(cv, -150, -215, 46, 88, '#c8892f'); rect(cv, -150, -215, 46, 22, INK)
    cv.drawLine(150, -65, 150, -270, paint(INK, 1, stroke=9))
    cv.drawLine(-260, -60, -260, -180, paint(INK, 1, stroke=7))
    if barrels:
        for i in range(5):
            rect(cv, 10+i*48, -122, 42, 58, '#5b7a45'); cv.drawLine(10+i*48, -93, 52+i*48, -93, paint(INK, 1, stroke=4))
    if flag == 'fr':
        for i, c in enumerate(('#2b4ea8', '#f4f4f4', '#d0342c')):
            rect(cv, 154+i*30, -270, 30, 56, c, ol=2)
    if flag == 'no':
        rect(cv, 154, -270, 90, 60, '#c0352e', ol=3); rect(cv, 178, -270, 18, 60, '#ffffff', ol=0); rect(cv, 154, -249, 90, 18, '#ffffff', ol=0)
        rect(cv, 183, -270, 8, 60, '#23427e', ol=0); rect(cv, 154, -244, 90, 8, '#23427e', ol=0)
    cv.restore()

def man(x, y, s, face=1, col='#46546e', pose=None, eyes='open', mouth='flat', brow=0.0, hat='cap', hc=None):
    return Fig(x, y, s, face, uniform=col, helmet=hat, eyes=eyes, mouth=mouth, brow=brow, pose=pose or standing(), hat_col=hc)

def armsup(t, seed=0):
    p = standing(); j = 0.2*math.sin(t*14+seed)
    p['arm_f'] = (2.6+j, 0.3); p['arm_b'] = (2.8-j, 0.3); return p

def fin(cv, a=0.45):
    vignette(cv, a)

def snowfall(cv, t, a=0.6, n=110, wind=60):
    snow(cv, t, n=n, wind=wind, fall=150, a=a)

# ---------------------------------------------------------------- clips
def c01(cv, t):
    cv.save(); push(cv, t, 0, 2.7, 1.0, 1.18, 540, 900)
    harbor(cv, t)
    ship(cv, 540 + (t*40), 1120, 0.8, 1, flag='fr', barrels=True)
    cv.restore()
    pop(cv, t, 0.05, 'THIS CITY...', 540, 430, 120)
    pop(cv, t, wt('biggest'), 'BIGGEST BLAST EVER', 540, 620, 105, '#ffd84a')
    snowfall(cv, t, 0.5); fin(cv)

def c02(cv, t):
    a = wt('blast')
    sky(cv, [(0, '#2a0d0a', 1), (1, '#e0682a', 1)])
    cv.save(); push(cv, t, a, a+1.6, 1.0, 1.2, 540, 850, sh=14)
    billow(cv, 540, 520, 720, 430, t, 2, light='#ffd9a0', dark='#8a3a22', speed=1.2)
    billow(cv, 540, 850, 220, 420, t, 4, light='#f0a860', dark='#5a2a1c', speed=1.2)
    town(cv, 1180, t); ground(cv, 1180, '#4a3434')
    f = man(540, 1520, 2.4, 1, eyes='wide', mouth='open', brow=0.9, pose=armsup(t)); f.draw(cv)
    cv.restore(); fin(cv)

def c03(cv, t):
    a = ls(1)
    sky(cv, [(0, '#0f2440', 1), (1, '#1f4a70', 1)])
    water(cv, t, 0, '#1f4a70')
    cv.save(); push(cv, t, a, a+1.2, 1.0, 1.25, 640, 830)
    poly(cv, [(-40, 250), (500, 200), (560, 420), (460, 560), (620, 700), (560, 820), (640, 880), (520, 1000), (300, 1080), (-40, 1250)], '#cfd8c4')
    poly(cv, [(700, 640), (820, 690), (900, 640), (880, 760), (760, 830), (620, 930), (600, 900), (720, 780)], '#cfd8c4')
    r = random.Random(6)
    for i in range(30):
        x, y = r.uniform(30, 430), r.uniform(330, 1050)
        poly(cv, [(x-18, y), (x, y-42), (x+18, y)], '#3c6b4a', ol=3)
    k = e_back(seg(t, a, a+0.35))
    py = 800 - (1-k)*500
    poly(cv, [(640, py+80), (590, py), (690, py)], '#d42f2f'); circ(cv, 640, py-10, 55, '#d42f2f'); circ(cv, 640, py-10, 20, '#ffffff', ol=0)
    for i in range(2):
        u = (t*1.2 + i*0.5) % 1
        cv.drawCircle(640, 880, 30+u*150, paint('#ffffff', 1-u, stroke=6))
    cv.restore()
    pop(cv, t, a, 'HALIFAX', 540, 1150, 170)
    pop(cv, t, wt('canada'), 'CANADA', 300, 560, 100, '#ffd84a')
    fin(cv)

def c04(cv, t):
    a = wt('december')
    winter_sky(cv, t, '#16223c', '#5a6a90', sun=False); hills(cv, 1150); town(cv, 1150, t); ground(cv, 1150)
    u = e_back(seg(t, a, a+0.3))
    cv.save(); cv.translate(540, 620); cv.scale(u, u); cv.rotate(-3)
    rect(cv, -300, -230, 600, 430, '#f5f1e8'); rect(cv, -300, -230, 600, 110, '#c62828')
    txt(cv, 'DECEMBER', 0, -148, 72, st=0)
    draw_text(cv, '1917', 0, 130, TF_TITLE, 240, INK, 1)
    cv.restore()
    f = man(200, 1330-70, 1.0, 1, pose=huddle_pose(t), eyes='closed'); 
    snowfall(cv, t, 0.95, 220, 90); fin(cv)

def c05(cv, t):
    a = wt('harbor') - 0.2
    cv.save(); push(cv, t, a, a+1.8, 1.25, 1.0, 540, 1000)
    harbor(cv, t, 880)
    for i, (x, y, s) in enumerate([(200, 960, .45), (760, 990, .5), (460, 1100, .65), (140, 1420, .7), (840, 1520, .85), (430, 1700, .9)]):
        ship(cv, x + (t-a)*25*(1 if i % 2 else -1), y + 5*math.sin(t*3+i), s, 1 if i % 2 else -1, hull='#5c6675')
    cv.restore()
    pop(cv, t, wt('war'), 'PACKED WITH WAR SHIPS', 540, 420, 92, '#ffd84a')
    fin(cv)

def c06(cv, t):
    a = ls(2)
    cv.save(); push(cv, t, a, a+2.3, 1.0, 1.15, 540, 1000)
    harbor(cv, t, 900)
    ship(cv, lerp(180, 620, seg(t, a, a+2.4)), 1130+6*math.sin(t*3), 1.25, 1, flag='fr', barrels=True)
    cv.restore()
    pop(cv, t, wt('mont')-0.1, 'THE MONT-BLANC', 540, 430, 130)
    pop(cv, t, wt('french'), 'FROM FRANCE', 540, 560, 75, '#ffd84a')
    fin(cv)

def c07(cv, t):
    a = wt('and')
    sky(cv, [(0, '#0c1a2e', 1), (1, '#1d3a55', 1)])
    water(cv, t, 1060, '#132a40')
    cv.save(); push(cv, t, a, a+2.0, 1.0, 1.12, 540, 850, sh=8*seg(t, wt('bomb'), wt('bomb')+0.1))
    poly(cv, [(40, 720), (1040, 700), (920, 1100), (160, 1100)], '#3a404c')
    rect(cv, 150, 560, 250, 150, '#d8d2c4'); rect(cv, 210, 420, 80, 140, '#c8892f')
    r = random.Random(11)
    for row in range(3):
        for col in range(7):
            x = 150+col*112 + row*10; y = 760+row*105
            red = (row+col) % 3 == 0
            rect(cv, x, y, 96, 88, '#c0392b' if red else ('#c9a23a' if (row+col) % 3 == 1 else '#5b7a45'))
            txt(cv, 'TNT' if red else '!', x+48, y+66, 50, st=4)
    if t > wt('bomb'):
        cv.drawRect(skia.Rect.MakeXYWH(0, 650, W, 500), paint('#ff3b30', 0.18+0.14*math.sin(t*18)))
    cv.restore()
    pop(cv, t, wt('floating'), 'A FLOATING BOMB', 540, 400, 118, '#ff5a3a')
    f = man(880, 560, 1.1, -1, eyes='wide', mouth='grit', brow=0.8, col='#2b4ea8'); f.draw(cv)
    fin(cv)

def crate(cv, x, y, label, col):
    rect(cv, x-210, y-170, 420, 340, col, ol=8)
    for d in (-140, 140): cv.drawLine(x-210, y+d, x+210, y+d, paint(INK, 0.6, stroke=6))
    txt(cv, label, x, y+40, 120 if len(label) < 5 else 82, st=8)

def c08(cv, t):
    a = ls(3)
    sky(cv, [(0, '#22180f', 1), (1, '#4a3420', 1)])
    for i in range(9):
        cv.drawLine(i*135, 0, i*135, 1180, paint('#000000', 0.3, stroke=8))
    cv.drawLine(540, 0, 540, 180, paint(INK, 1, stroke=6))
    cv.drawCircle(540, 210, 260, paint('#ffd27a', 0.25, blur=60)); circ(cv, 540, 210, 36, '#ffe9a8')
    ground(cv, 1180, '#5a4330')
    y1 = lerp(-200, 990, e_in(seg(t, a, a+0.25)))
    y2 = lerp(-200, 640, e_in(seg(t, wt('picric')-0.2, wt('picric')+0.05)))
    cv.save(); push(cv, t, a, a+1.6, 1.0, 1.08, 540, 800, sh=25*shake_from([(a+0.25, 1), (wt('picric')+0.05, 1)], t))
    crate(cv, 540, y1, 'TNT', '#b93a2e'); crate(cv, 540, y2, 'PICRIC ACID', '#c9a23a')
    cv.restore()
    for x, fc in ((140, 1), (940, -1)):
        man(x, 1120, 1.1, fc, eyes='wide', mouth='grit', brow=0.9).draw(cv)
    fin(cv, 0.55)

def c09(cv, t):
    a = wt('barrels')
    harbor(cv, t, 760, smoke=False)
    poly(cv, [(-20, 1080), (1100, 1060), (1100, 1920), (-20, 1920)], '#6b4a33')
    for i in range(9):
        cv.drawLine(i*135, 1070, i*190-220, 1920, paint(INK, 0.45, stroke=5))
    cv.save(); push(cv, t, a, a+1.6, 1.0, 1.18, 540, 950)
    for i in range(6):
        u = e_back(seg(t, a+i*0.12, a+i*0.12+0.25))
        if u <= 0: continue
        x = 140 + i*160; y = 1100 - 250*u
        rect(cv, x-70, y, 140, 250, '#5b7a45', ol=7)
        for d in (50, 190): cv.drawLine(x-70, y+d, x+70, y+d, paint(INK, 1, stroke=8))
        txt(cv, 'FUEL', x, y+142, 50, '#ffd84a', st=5)
    f = man(540, 1400, 1.9, 1, eyes='wide', mouth='grit', brow=0.9, col='#2b4ea8', pose=armsup(t)); f.draw(cv)
    cv.restore()
    pop(cv, t, wt('right'), 'RIGHT ON THE DECK!', 540, 480, 100)
    fin(cv)

def top_ship(cv, x, y, ang, col, label):
    cv.save(); cv.translate(x, y); cv.rotate(ang)
    poly(cv, [(0, -200), (75, -90), (70, 180), (-70, 180), (-75, -90)], col, ol=7)
    rect(cv, -42, 40, 84, 100, '#d8d2c4'); circ(cv, 0, -20, 30, '#c8892f')
    cv.restore()
    txt(cv, label, x+(190 if x < 540 else -190), y+10, 62, st=7)

def strait(cv, t):
    sky(cv, [(0, '#1c4566', 1), (1, '#27597e', 1)]); water(cv, t, 0, '#27597e')
    for side in (0, 1):
        pts = [(0, 0)] + [(130+60*math.sin(i*1.3+side*2), i*160) for i in range(13)] + [(0, 1920)]
        if side: pts = [(W-x, y) for x, y in pts]
        poly(cv, pts, '#dfe6ee')
        r = random.Random(20+side)
        for i in range(26):
            x = r.uniform(10, 70) if not side else W-r.uniform(10, 70); y = r.uniform(60, 1850)
            rect(cv, x-22, y-22, 44, 44, r.choice(['#8a4b43', '#5f7488', '#a3875f']), ol=3)

def c10(cv, t):
    a = ls(4)
    cv.save(); push(cv, t, a, a+1.5, 1.0, 1.15, 540, 800)
    strait(cv, t)
    u = e_in(seg(t, a, wt('crunch')))
    for i in range(5):
        cv.drawCircle(600, 1500-i*80, 10, paint('#ffffff', 0.5))
    top_ship(cv, 470, lerp(1120, 920, u), 8, '#2a2c33', 'MONT-BLANC')
    top_ship(cv, 560, lerp(520, 640, u), 188, '#7a3b30', 'IMO')
    arrow(cv, [(270, 440), (290, 600), (330, 760)], seg(t, wt('wrong')-0.2, wt('wrong')+0.3), '#ff4a3a')
    cv.restore()
    pop(cv, t, wt('wrong'), 'WRONG WAY!', 540, 280, 130, '#ffd84a')
    fin(cv)

def c11(cv, t):
    a = wt('crunch')
    cv.save(); push(cv, t, a, a+0.6, 1.3, 1.0, 540, 900, sh=45*shake_from([(a, 1)], t))
    harbor(cv, t, 920, smoke=False)
    k = e_out(seg(t, a, a+0.2))
    ship(cv, 280+20*k, 1130, 1.0, 1, flag='fr', barrels=True)
    ship(cv, 800-20*k, 1110, 1.0, -1, hull='#7a3b30', flag='no')
    pts = []
    for i in range(20):
        ang = i*math.pi/10; rr = (260 if i % 2 == 0 else 120)*k
        pts.append((560+rr*math.cos(ang), 1060+rr*math.sin(ang)*0.8))
    poly(cv, pts, '#ffd84a', ol=8)
    r = random.Random(4)
    for i in range(40):
        ang = r.random()*6.28; d = (t-a)*(500+r.random()*700)
        cv.drawLine(560+math.cos(ang)*d, 1060+math.sin(ang)*d, 560+math.cos(ang)*(d+50), 1060+math.sin(ang)*(d+50), paint('#fff2b0', 1, stroke=7))
    cv.restore()
    pop(cv, t, a, 'CRUNCH!', 540, 560, 230, '#ff4a3a')
    fin(cv)

def burning(cv, t, x, y, s, k=1.0):
    smoke_column(cv, t, x, y-80*s, 0.9*s*k, 3, col='#1c1a1e', a=0.85)
    ship(cv, x, y, s, 1, flag='fr', barrels=True)
    for i, dx in enumerate((-90, 40, 160)):
        fire(cv, t, x+dx*s, y-70*s, s*k*1.1, seed=i)

def c12(cv, t):
    a = wt('sparks')
    cv.save(); push(cv, t, a, a+1.0, 1.15, 1.4, 560, 1000)
    harbor(cv, t, 940, smoke=False); burning(cv, t, 540, 1140, 1.15, 0.4+0.8*seg(t, a, a+0.6))
    embers(cv, t, 300, 800, 1050, 50)
    cv.restore()
    pop(cv, t, wt('fire'), 'FIRE!', 540, 450, 220, '#ff8a2a')
    fin(cv)

def c13(cv, t):
    a = wt('lifeboats')-0.3
    harbor(cv, t, 760, smoke=False); burning(cv, t, 250+0, 800, 0.6)
    for j, (bx, by, sp) in enumerate([(380, 1080, 150), (240, 1560, 190)]):
        x = bx + (t-a)*sp; y = by + 10*math.sin(t*8+j)
        for i in range(3):
            f = man(x-100+i*100, y-40, 0.85, -1, col='#2b4ea8', eyes='wide', mouth='open', brow=0.8, pose=sit_pose(t, i))
            sw = math.sin(t*16+i)
            f.pose['arm_f'] = (1.2+0.5*sw, 0.6); f.draw(cv)
            cv.drawLine(x-120+i*100+30*sw, y-30, x-170+i*100+80*sw, y+90, paint('#7a4b2a', 1, stroke=13))
        poly(cv, [(x-190, y), (x+200, y), (x+140, y+70), (x-140, y+70)], '#8a5a34', ol=7)
    pop(cv, t, wt('lifeboats'), 'ROW!!', 640, 450, 190, '#ffd84a')
    fin(cv)

def c14(cv, t):
    a = ls(6)
    cv.save(); push(cv, t, a, a+1.2, 1.0, 1.1, 540, 1000)
    harbor(cv, t, 860, smoke=False); burning(cv, t, 620, 960, 0.75)
    ground(cv, 1180)
    for i, x in enumerate((170, 420, 900)):
        f = man(x, 1180-10, 1.25, 1 if x < 620 else -1, col=['#8a4b43', '#46546e', '#6d7a5e'][i], eyes='open', mouth='flat', brow=-0.2); f.draw(cv)
        txt(cv, '?', x+20, 940+14*math.sin(t*6+i), 110, '#ffd84a')
    cv.restore()
    pop(cv, t, a, 'NOBODY KNOWS...', 540, 420, 110)
    fin(cv)

def c15(cv, t):
    a = wt('knows')
    sky(cv, [(0, '#07060c', 1), (1, '#241016', 1)])
    for i in range(12):
        cv.drawLine(i*100, 0, i*100-200, 1920, paint('#ffffff', 0.04, stroke=30))
    cv.save(); push(cv, t, a, a+1.3, 1.0, 1.35, 540, 850)
    crate(cv, 540, 850, '???', '#4a3420')
    ux = 0.5+0.5*math.sin(t*3)
    for x in (430, 650):
        cv.drawOval(skia.Rect.MakeXYWH(x-35, 640, 70, 40), paint('#ff3b30', ux))
    cv.restore()
    pop(cv, t, wt('inside'), "WHAT'S INSIDE?", 540, 450, 115, '#ff5a3a')
    ground(cv, 1500, '#1a1218')
    fin(cv, 0.65)

def c16(cv, t):
    a = ls(7)
    cv.save(); push(cv, t, a, a+1.7, 1.0, 1.12, 540, 1000)
    harbor(cv, t, 800, smoke=False); burning(cv, t, 760, 880, 0.6)
    ground(cv, 1000)
    cv.drawLine(0, 1010, W, 1010, paint('#7a4b2a', 1, stroke=14))
    for i in range(12):
        cv.drawLine(i*100+20, 1010, i*100+20, 1060, paint('#7a4b2a', 1, stroke=12))
    cols = ['#8a4b43', '#46546e', '#6d7a5e', '#7b5d7a', '#a3875f']
    for i in range(7):
        x = -120 + i*140 + (t-a)*130; y = 1160 + (i % 3)*120
        man(x, y, 1.1+(i % 3)*0.12, 1, col=cols[i % 5], eyes='wide', mouth='smile', pose=walk_pose(t*1.8+i*0.3, 0.8), hat='cap' if i % 2 else 'hair').draw(cv)
    cv.restore()
    pop(cv, t, a+0.2, '"COOL, A FIRE!"', 540, 420, 105, '#ffd84a')
    fin(cv)

def c17(cv, t):
    a = wt('kids')
    sky(cv, [(0, '#5a2f2a', 1), (1, '#8a4b43', 1)])
    for j in range(24):
        cv.drawLine(0, j*80, W, j*80, paint(INK, 0.25, stroke=4))
        for i in range(8):
            cv.drawLine(i*160+(j % 2)*80, j*80, i*160+(j % 2)*80, j*80+80, paint(INK, 0.25, stroke=4))
    cv.save(); push(cv, t, a, a+2.1, 1.0, 1.18, 540, 850)
    rect(cv, 110, 500, 860, 700, '#ffe3a6', ol=12)
    cv.save(); cv.clipRect(skia.Rect.MakeXYWH(116, 506, 848, 690))
    for i, (x, s) in enumerate([(300, 1.9), (560, 2.2), (800, 1.7)]):
        man(x, 1120, s, -1 if i == 2 else 1, col=['#2b4ea8', '#6d7a5e', '#c0392b'][i], eyes='wide', mouth='open', hat='hair', brow=0.3).draw(cv)
    cv.restore()
    rect(cv, 110, 1190, 860, 40, '#dfe6ee', ol=6)
    cv.drawLine(540, 500, 540, 640, paint(INK, 1, stroke=18)); cv.drawLine(110, 640, 970, 640, paint(INK, 1, stroke=18))
    cv.drawRect(skia.Rect.MakeXYWH(116, 506, 848, 130), paint('#ff8a2a', 0.45+0.25*math.sin(t*12)))
    cv.drawLine(180, 1100, 330, 660, paint('#ffffff', 0.35, stroke=26))
    cv.restore()
    snowfall(cv, t, 0.7); fin(cv)

def office(cv, t):
    sky(cv, [(0, '#4a3826', 1), (1, '#6b5238', 1)])
    for i in range(10):
        cv.drawLine(i*120, 0, i*120, 1180, paint('#000000', 0.2, stroke=6))
    rect(cv, 70, 340, 380, 360, '#9fc4e0', ol=14)
    cv.save(); cv.clipRect(skia.Rect.MakeXYWH(78, 348, 364, 344))
    water(cv, t, 560, bottom=700); burning(cv, t, 250, 590, 0.35)
    cv.restore()
    cv.drawLine(260, 340, 260, 700, paint(INK, 1, stroke=12))
    circ(cv, 860, 420, 100, '#f3ede2', ol=10)
    cv.drawLine(860, 420, 860+math.cos(math.radians(175))*55, 420+math.sin(math.radians(175))*55, paint(INK, 1, stroke=10))
    ang = math.radians(-90 + 6 + t*30)
    cv.drawLine(860, 420, 860+math.cos(ang)*80, 420+math.sin(ang)*80, paint(INK, 1, stroke=6))
    ground(cv, 1180, '#3a2b1e')

def desk(cv):
    rect(cv, 390, 1010, 620, 40, '#7a4b2a', ol=6)
    for x in (420, 950): rect(cv, x, 1050, 34, 190, '#5a371f')
    rect(cv, 640, 980, 130, 30, '#2a2c30'); circ(cv, 750, 962, 20, '#c8892f')

def vince(x, y, s, face=1, **kw):
    return man(x, y, s, face, col='#2f5d50', hat='cap', hc='#1f2a44', **kw)

def c18(cv, t):
    a = ls(8)
    cv.save(); push(cv, t, a, a+1.7, 1.0, 1.1, 540, 900)
    office(cv, t)
    f = vince(360, 1080, 2.0, 1, eyes='wide', mouth='grit', brow=0.7, pose=sit_pose(t)); f.hand_f = (660, 960); f.draw(cv)
    desk(cv)
    cv.restore()
    pop(cv, t, wt('vince'), 'VINCE COLEMAN', 540, 1190, 115, '#ffd84a')
    pop(cv, t, wt('railway'), 'TRAIN DISPATCHER', 540, 250, 80)
    fin(cv)

def c19(cv, t):
    a = ls(9)
    cv.save(); push(cv, t, a, a+0.9, 1.1, 1.0, 540, 900)
    office(cv, t)
    rect(cv, 760, 700, 250, 480, '#2e1f14', ol=10)
    rect(cv, 790, 730, 190, 450, '#c9d8e6', ol=6)
    f = vince(400, 1070, 1.9, 1, eyes='wide', mouth='flat', brow=0.3); f.look = 1.5; f.draw(cv)
    cv.restore()
    pop(cv, t, wt('run'), 'RUN?', 850, 640, 130, '#ffd84a')
    pop(cv, t, wt('instead')+0.1, 'NOPE. HE STAYS.', 540, 270, 100)
    fin(cv)

def c20(cv, t):
    a = wt('taps')
    sky(cv, [(0, '#2a1d12', 1), (1, '#4a3420', 1)])
    ground(cv, 1050, '#6b4a33')
    cv.save(); push(cv, t, a, a+1.1, 1.0, 1.15, 540, 900)
    down = max(0, math.sin(t*26))
    rect(cv, 240, 1000, 600, 110, '#2a2c30', ol=8)
    cv.save(); cv.rotate(down*5-4, 760, 950); rect(cv, 300, 920, 500, 44, '#c8892f', ol=7); circ(cv, 320, 900, 62, '#1d1c22', ol=8); cv.restore()
    for x in (680, 780): circ(cv, x, 1000, 30, '#c8892f')
    hx, hy = 300, 790+down*40
    cv.drawLine(-60, 420, hx, hy, paint(INK, 1, stroke=130)); cv.drawLine(-60, 420, hx, hy, paint('#2f5d50', 1, stroke=112))
    circ(cv, hx+10, hy+20, 66, SKIN, ol=8)
    for i in range(10):
        u = (t*1.8 + i*0.1) % 1
        x = 600+u*520; y = 830-u*360+30*math.sin(i*2+u*6)
        if i % 3 == 0: cv.drawLine(x, y, x+50, y-28, paint('#ffd84a', 1-u, stroke=18))
        else: circ(cv, x, y, 12, '#ffd84a', 1-u, ol=0)
    cv.restore()
    pop(cv, t, a, 'TAP TAP TAP', 540, 400, 130)
    fin(cv)

def loco(cv, x, y, s, t, col='#22252c'):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    rect(cv, -240, -150, 300, 130, col); rect(cv, 60, -230, 180, 210, '#7a2f2a'); rect(cv, 90, -205, 120, 80, '#ffd87a')
    rect(cv, -210, -240, 56, 92, col); rect(cv, -225, -255, 86, 24, col)
    poly(cv, [(-240, -30), (-320, 30), (-240, 30)], '#c8892f')
    for wx, r in ((-180, 46), (-60, 46), (80, 58), (190, 46)):
        circ(cv, wx, 20, r, '#8c2f28', ol=8)
        a = t*9
        cv.drawLine(wx-math.cos(a)*r*.7, 20-math.sin(a)*r*.7, wx+math.cos(a)*r*.7, 20+math.sin(a)*r*.7, paint(INK, 1, stroke=7))
    cv.restore()
    smoke_column(cv, t, x-180*s, y-270*s, 0.5*s, 7, col='#e8e8ee', a=0.75, drift=90)

def c21(cv, t):
    a = wt('stop')-0.1
    winter_sky(cv, t, '#1d2c48', '#8a7a86'); hills(cv, 1000); ground(cv, 1000)
    for i in range(14):
        x = i*95 - (t*40) % 95
        poly(cv, [(x, 990), (x+30, 900), (x+60, 990)], '#23452f', ol=3)
    cv.drawLine(0, 1190, W, 1190, paint('#5a5e66', 1, stroke=14))
    for i in range(14): rect(cv, i*90, 1198, 40, 22, '#5a371f', ol=3)
    cv.save(); push(cv, t, a, a+1.4, 1.0, 1.08, 540, 1000)
    u = e_out(seg(t, a, a+1.4))
    loco(cv, lerp(1350, 640, u), 1110, 1.15, t)
    cv.restore()
    cv.drawLine(170, 1180, 170, 640, paint(INK, 1, stroke=18))
    rect(cv, 110, 540, 120, 200, '#1d1c22', ol=7)
    cv.drawCircle(170, 600, 90, paint('#ff3b30', 0.4, blur=30)); circ(cv, 170, 600, 38, '#ff3b30')
    pop(cv, t, a+0.1, 'STOP THAT TRAIN!', 540, 420, 110, '#ffd84a')
    fin(cv)

def c22(cv, t):
    a = ls(10)
    sky(cv, [(0, '#1a120c', 1), (1, '#3a2a1c', 1)])
    cv.drawCircle(540, 700, 600, paint('#ffd27a', 0.18, blur=90))
    cv.save(); push(cv, t, a, a+1.9, 1.0, 1.12, 540, 800)
    rect(cv, 120, 520, 840, 520, '#f1e6c8', ol=10)
    for i in range(12):
        cv.drawLine(150, 580+i*38, 930, 580+i*38, paint('#000000', 0.08, stroke=3))
    s1 = 'HOLD THE TRAIN.'; s2 = 'SHIP ON FIRE.'; 
    draw_text(cv, s1, 540, 660, TF_TITLE, 92, INK, seg(t, a, a+0.2))
    draw_text(cv, s2, 540, 790, TF_TITLE, 92, INK, seg(t, a+0.5, a+0.7))
    draw_text(cv, 'GOODBYE.', 540, 960, TF_TITLE, 130, '#b3261e', seg(t, wt('goodbye')-0.05, wt('goodbye')+0.15))
    cv.restore()
    txt(cv, 'HIS LAST MESSAGE', 540, 390, 90)
    embers(cv, t, 100, 980, 1900, 30)
    fin(cv, 0.65)

def c23(cv, t):
    a = ls(11)
    sky(cv, [(0, '#22283a', 1), (1, '#55506a', 1)])
    cv.save(); push(cv, t, a, a+1.0, 1.0, 1.25, 540, 750)
    circ(cv, 540, 750, 350, '#f3ede2', ol=18)
    for i in range(12):
        g = math.radians(i*30)
        cv.drawLine(540+math.cos(g)*290, 750+math.sin(g)*290, 540+math.cos(g)*325, 750+math.sin(g)*325, paint(INK, 1, stroke=12))
    cv.drawLine(540, 750, 540-180, 750+6, paint(INK, 1, stroke=24))
    m = math.radians(-90 + 24 * min(1, seg(t, a, a+0.5)))
    cv.drawLine(540, 750, 540+math.cos(m)*270, 750+math.sin(m)*270, paint(INK, 1, stroke=14))
    circ(cv, 540, 750, 28, '#d42f2f')
    cv.restore()
    pop(cv, t, a, '9:04 AM', 540, 1190, 150, '#ffd84a')
    fin(cv)

def c24(cv, t):
    a = wt('explodes')
    cv.save(); push(cv, t, a, a+1.0, 1.35, 1.0, 540, 800, sh=50*shake_from([(a, 1)], t))
    harbor(cv, t, 1000, smoke=False)
    k = seg(t, a, a+1.0)
    billow(cv, 540, lerp(900, 560, e_out(k)), 300+600*e_out(k), 260+300*e_out(k), t, 2, light='#e8b080', dark='#4a2a24', speed=1.5)
    explosion(cv, t, a, 540, 960, 2.2, 5)
    cv.restore()
    if t > a:
        cv.drawRect(skia.Rect.MakeWH(W, H), paint('#fff6d8', max(0, 1-(t-a)/0.35)))
    pop(cv, t, a+0.1, 'BOOM', 540, 1120, 280, '#ffd84a')
    fin(cv)

def c25(cv, t):
    a = ls(12)
    cv.save(); push(cv, t, a, a+1.3, 1.0, 1.15, 540, 1000, sh=25*shake_from([(a, 1)], t))
    winter_sky(cv, t, '#2b1a1c', '#a0604a', sun=False); hills(cv, 1000)
    for i, x in enumerate((150, 500, 860)):
        smoke_column(cv, t, x, 950, 0.9, i, col='#231d20', a=0.8)
    town(cv, 1000, t, ruin=True); ground(cv, 1000, '#8d8890')
    town(cv, 1200, t, ruin=True, seed=9)
    for i, x in enumerate((100, 520, 900)): fire(cv, t, x, 1130, 0.7, seed=i)
    rubble(cv, 3, -20, 1100, 1560, '#4a4248', bottom=1920)
    cv.restore()
    pop(cv, t, a+0.05, 'FLATTENED', 540, 430, 180)
    fin(cv)

def c26(cv, t):
    a = wt('12,000')-0.1
    sky(cv, [(0, '#1b1216', 1), (1, '#4a2a26', 1)])
    for j in range(7):
        for i in range(8):
            x = 40+i*128; y = 640+j*88
            hit_ = t > a + (i+j*8)*0.016
            if hit_:
                poly(cv, [(x, y+60), (x+10, y+35), (x+35, y+48), (x+60, y+25), (x+85, y+60)], '#6a5a5e', ol=3)
                if (i+j) % 4 == 0: fire(cv, t, x+40, y+55, 0.22, seed=i+j, glow=False)
            else:
                rect(cv, x, y+20, 80, 40, '#a3875f', ol=3); poly(cv, [(x-6, y+20), (x+40, y-10), (x+86, y+20)], '#8c2f28', ol=3)
    v = int(12000*e_out(seg(t, a, a+1.0)))
    txt(cv, f'{v:,}', 540, 420, 200, '#ffd84a')
    txt(cv, 'BUILDINGS WRECKED', 540, 530, 80)
    fin(cv)

def anchor(cv, x, y, s, rot):
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    for col, w in ((INK, 52), ('#6d737e', 34)):
        cv.drawLine(0, -140, 0, 120, paint(col, 1, stroke=w)); cv.drawLine(-80, -80, 80, -80, paint(col, 1, stroke=w))
        p = skia.Path(); p.moveTo(-120, 30); p.quadTo(-100, 140, 0, 130); p.quadTo(100, 140, 120, 30); cv.drawPath(p, paint(col, 1, stroke=w))
        cv.drawCircle(0, -175, 36, paint(col, 1, stroke=w*0.7))
    cv.restore()

def c27(cv, t):
    a = ls(13)
    winter_sky(cv, t, '#31476e', '#d8a080'); hills(cv, 1120); town(cv, 1120, t, ruin=True); ground(cv, 1120)
    u = seg(t, a, a+1.15)
    x = lerp(100, 900, u); y = 1000 - math.sin(u*math.pi*0.86)*520
    pts = [(lerp(100, 900, v), 1000 - math.sin(v*math.pi*0.86)*520) for v in [i/30*u for i in range(31)]]
    for i in range(0, 30, 2):
        cv.drawLine(*pts[i], *pts[i+1], paint('#ffffff', 0.9, stroke=9))
    anchor(cv, x, y, 0.85, u*600)
    f = man(930, 1180, 1.1, -1, eyes='wide', mouth='open', brow=0.9, pose=armsup(t)); f.draw(cv)
    pop(cv, t, wt('2'), '2+ MILES!', 540, 330, 180, '#ffd84a')
    fin(cv)

def c28(cv, t):
    a = ls(14)
    sky(cv, [(0, '#1c2438', 1), (1, '#38445e', 1)])
    cv.save(); push(cv, t, a, a+1.8, 1.0, 1.1, 540, 800, sh=30*shake_from([(wt('turns'), 1)], t))
    rect(cv, 140, 470, 800, 720, '#9fc4e0', ol=18)
    cv.save(); cv.clipRect(skia.Rect.MakeXYWH(150, 480, 780, 700))
    billow(cv, 540, 900, 600, 500, t, 3, light='#e8b080', dark='#5a2a24')
    cv.restore()
    cv.drawLine(540, 470, 540, 1190, paint(INK, 1, stroke=16)); cv.drawLine(140, 830, 940, 830, paint(INK, 1, stroke=16))
    r = random.Random(3)
    for i in range(18):
        g = r.random()*6.28
        cv.drawLine(540, 830, 540+math.cos(g)*520*seg(t, a+0.1, a+0.4), 830+math.sin(g)*460*seg(t, a+0.1, a+0.4), paint('#ffffff', 0.9, stroke=5))
    u = max(0, t-wt('turns'))
    for i in range(46):
        g = r.random()*6.28; d = u*(250+r.random()*700); sz = 24+r.random()*46
        x = 540+math.cos(g)*(60+d); y = 830+math.sin(g)*(60+d)
        if u > 0:
            cv.save(); cv.translate(x, y); cv.rotate(u*300+i*40)
            poly(cv, [(0, -sz), (sz*0.35, sz*0.5), (-sz*0.3, sz*0.35)], '#d8f0ff', ol=4)
            cv.restore()
    cv.restore()
    ground(cv, 1500, '#232a3a')
    pop(cv, t, wt('knives'), 'GLASS = KNIVES', 540, 350, 120, '#ff6a4a')
    fin(cv)

def c29(cv, t):
    a = wt('hundreds')
    sky(cv, [(0, '#3a4660', 1), (1, '#7a6a74', 1)]); hills(cv, 1000); town(cv, 1000, t, ruin=True); ground(cv, 1000)
    for i, x in enumerate((100, 360, 720, 980)):
        smoke_column(cv, t, x, 900, 0.35, i, col='#2a2428', a=0.5)
    cv.save(); push(cv, t, a, a+2.3, 1.0, 1.15, 540, 1000)
    for i, (x, y, s) in enumerate([(200, 1060, 1.3), (880, 1070, 1.3), (540, 1130, 2.0)]):
        f = man(x, y, s, -1 if i == 1 else 1, col=['#8a4b43', '#6d7a5e', '#46546e'][i], eyes='closed', mouth='frown', brow=0.8, hat='hair'); f.draw(cv)
        hx, hy = f.J['head']
        cv.drawLine(hx-36*s, hy, hx+36*s, hy, paint(INK, 1, stroke=24*s)); cv.drawLine(hx-36*s, hy, hx+36*s, hy, paint('#ffffff', 1, stroke=17*s))
    cv.restore()
    pop(cv, t, wt('blinded')-0.1, 'HUNDREDS BLINDED', 540, 430, 118)
    snowfall(cv, t, 0.3, 60); fin(cv)

def wave_shape(cv, t, x, y, s, col='#1f5b86'):
    p = skia.Path(); p.moveTo(-200, 1920); p.lineTo(-200, y)
    p.cubicTo(x-500*s, y-100*s, x-250*s, y-620*s, x+80*s, y-600*s)
    p.cubicTo(x+360*s, y-590*s, x+420*s, y-330*s, x+260*s, y-300*s)
    p.cubicTo(x+270*s, y-440*s, x+40*s, y-460*s, x, y-260*s)
    p.cubicTo(x+40*s, y-60*s, x+300*s, y, x+700, y+40); p.lineTo(x+700, 1920); p.close()
    cv.drawPath(p, paint(col)); cv.drawPath(p, paint(INK, 1, stroke=8))
    r = random.Random(5)
    for i in range(60):
        px = x+80*s+r.uniform(-60, 320)*s; py = y-600*s+r.uniform(-40, 160)*s+30*math.sin(t*9+i)
        cv.drawCircle(px, py, 8+r.random()*18, paint('#eaf6ff', 0.9))

def c30(cv, t):
    a = ls(15)
    winter_sky(cv, t, '#232c45', '#8a7a86', sun=False); hills(cv, 1000); town(cv, 1100, t, ruin=True); ground(cv, 1100, '#8d8890')
    cv.save(); push(cv, t, a, a+1.0, 1.0, 1.05, 540, 1000, sh=16)
    u = e_out(seg(t, a, a+1.2))
    wave_shape(cv, t, lerp(-300, 520, u), 1200, 1.1)
    cv.restore()
    man(930, 1150, 1.2, -1, eyes='wide', mouth='open', brow=0.9, pose=run_pose(t*3)).draw(cv)
    pop(cv, t, wt('wave')-0.05, 'TSUNAMI!', 540, 380, 180)
    fin(cv)

def c31(cv, t):
    a = wt('drags')
    sky(cv, [(0, '#1b3350', 1), (1, '#27597e', 1)])
    hills(cv, 760); town(cv, 760, t, ruin=True)
    water(cv, t, 760, '#1f5b86')
    cols = ['#8a4b43', '#c9a23a', '#6d7a5e', '#c0392b']
    for i, (x, y) in enumerate([(820, 960), (420, 1060), (700, 1500), (220, 1560)]):
        xx = x - (t-a)*260; yy = y+40*math.sin(t*6+i)
        f = man(xx, yy, 1.3, 1, col=cols[i], eyes='wide', mouth='open', brow=0.9, pose=armsup(t, i), hat='hair'); f.rot = 0.3*math.sin(t*5+i); f.draw(cv)
        p = skia.Path(); p.moveTo(xx-130, yy+10)
        for k in range(1, 9): p.lineTo(xx-130+k*33, yy+10+18*math.sin(k*1.6+t*9))
        p.lineTo(xx+134, yy+170); p.lineTo(xx-130, yy+170); p.close()
        cv.drawPath(p, paint('#1f5b86')); cv.drawLine(xx-130, yy+10, xx+130, yy+10, paint('#eaf6ff', 0.8, stroke=8))
    for i in range(5):
        x = (900+i*230-(t-a)*330) % 1300 - 100; y = 880+i*110
        cv.save(); cv.translate(x, y); cv.rotate(20*math.sin(t*4+i)); rect(cv, -70, -14, 140, 28, '#7a4b2a'); cv.restore()
    fin(cv)

def c32(cv, t):
    a = ls(16)
    sky(cv, [(0, '#10131f', 1), (1, '#39405a', 1)]); hills(cv, 900); ground(cv, 900, '#aab4c4')
    n = int(36*seg(t, a, a+1.0))
    for i in range(n):
        x = 90+(i % 6)*180; y = 940+(i//6)*140
        if 1240 < y < 1440: pass
        rect(cv, x-30, y-70, 60, 90, '#6f7784', ol=4); cv.drawCircle(x, y-70, 30, paint('#6f7784'))
        cv.drawLine(x, y-72, x, y-24, paint(INK, 1, stroke=8)); cv.drawLine(x-16, y-58, x+16, y-58, paint(INK, 1, stroke=8))
    v = int(1700*e_out(seg(t, wt('1,700')-0.1, wt('1,700')+0.7)))
    txt(cv, f'{v:,}+', 540, 520, 260, '#ff5a4a')
    pop(cv, t, wt('dead'), 'DEAD', 540, 700, 170)
    snowfall(cv, t, 0.6); fin(cv)

def c33(cv, t):
    a = wt('9,000')-0.1
    sky(cv, [(0, '#8fa8a4', 1), (1, '#c8d6d2', 1)])
    for i in range(3):
        x = 80+i*360
        rect(cv, x, 640, 240, 300, '#5f7488', ol=10); cv.drawLine(x+120, 640, x+120, 940, paint(INK, 1, stroke=8))
    ground(cv, 1000, '#9fb4b0')
    rect(cv, 470, 200, 140, 140, '#ffffff'); rect(cv, 522, 215, 36, 110, '#d42f2f', ol=0); rect(cv, 485, 252, 110, 36, '#d42f2f', ol=0)
    for j, y in enumerate((1020, 1180, 1520, 1700)):
        for i in range(2):
            x = 280+i*520 + (j % 2)*30
            rect(cv, x-210, y, 420, 36, '#e8eef2'); rect(cv, x-200, y+36, 20, 60, '#9aa3ad'); rect(cv, x+180, y+36, 20, 60, '#9aa3ad')
            rect(cv, x-110, y-44, 290, 44, '#6d8fb0')
            circ(cv, x-155, y-44, 44, SKIN)
            cv.drawLine(x-198, y-62, x-112, y-62, paint('#ffffff', 1, stroke=16))
            txt(cv, 'x x', x-150, y-24, 40, INK, st=0)
    v = int(9000*e_out(seg(t, a, a+0.6)))
    txt(cv, f'{v:,} HURT', 540, 530, 180, '#ffd84a')
    fin(cv)

def c34(cv, t):
    a = ls(17)
    sky(cv, [(0, '#07060c', 1), (1, '#1c1830', 1)])
    cv.save(); push(cv, t, a, a+1.5, 1.0, 1.3, 540, 900)
    for i in range(60):
        r = random.Random(i)
        cv.drawCircle(r.random()*W, r.random()*900, 2+r.random()*3, paint('#ffffff', 0.5))
    billow(cv, 540, 330, 900, 260, t, 8, light='#6a6478', dark='#2a2636')
    lightning(cv, t, wt('worse'), 300, 420, 600, 4)
    ground(cv, 1200, '#3a3448')
    f = man(540, 1080, 2.8, 1, eyes='wide', mouth='grit', brow=0.9, hat='hair'); f.draw(cv)
    cv.restore()
    pop(cv, t, wt('worse'), 'IT GETS WORSE', 540, 340, 140, '#ff5a4a')
    fin(cv, 0.6)

def c35(cv, t):
    a = ls(17)+1.5
    sky(cv, [(0, '#5a6782', 1), (1, '#c3ccd8', 1)]); hills(cv, 1050)
    cv.save(); push(cv, t, a, a+1.0, 1.15, 1.0, 540, 1000)
    town(cv, 1050, t, ruin=True); ground(cv, 1050, '#eef2f7'); town(cv, 1230, t, ruin=True, seed=14)
    man(540, 1110, 2.0, -1, eyes='closed', mouth='frown', pose=walk_pose(t*1.0, 0.5, lean=0.45), col='#8a4b43').draw(cv)
    cv.restore()
    snow(cv, t, n=600, wind=900, fall=420, a=0.95, k=1.4)
    pop(cv, t, wt('blizzard'), 'BLIZZARD!', 540, 440, 200)
    fin(cv)

def c36(cv, t):
    a = ls(18)
    sky(cv, [(0, '#1d2740', 1), (1, '#66728e', 1)]); hills(cv, 940); town(cv, 940, t, ruin=True); ground(cv, 940, '#dfe6ee')
    cv.save(); push(cv, t, a, a+2.0, 1.0, 1.12, 540, 1050)
    cols = ['#8a4b43', '#46546e', '#6d7a5e', '#7b5d7a']
    for j, y in enumerate((980, 1100, 1220, 1520, 1700)):
        for i in range(5):
            man(100+i*220+(j % 2)*60, y, 0.9+j*0.08, 1 if (i+j) % 2 else -1, col=cols[(i+j) % 4], eyes='closed', mouth='frown', brow=0.7, pose=huddle_pose(t, i+j*5), hat='cap' if i % 2 else 'hair').draw(cv)
    cv.restore()
    v = int(25000*e_out(seg(t, a, a+1.1)))
    txt(cv, f'{v:,}', 540, 420, 220, '#ffd84a'); txt(cv, 'NO REAL SHELTER', 540, 540, 90)
    snowfall(cv, t, 0.9, 260, 300); fin(cv)

def c37(cv, t):
    a = wt('freezing')-0.5
    sky(cv, [(0, '#0c1830', 1), (1, '#3a5a80', 1)]); hills(cv, 1100); ground(cv, 1100, '#cfdcea')
    cv.save(); push(cv, t, a, a+1.4, 1.0, 1.2, 540, 850, sh=12)
    f = man(540, 1180, 3.6, 1, col='#46546e', eyes='wide', mouth='grit', brow=0.8, pose=huddle_pose(t*3, 1), hat='cap'); f.draw(cv)
    hx, hy = f.J['head']
    for i in range(5):
        x = hx-90+i*45
        poly(cv, [(x-12, hy+110), (x+12, hy+110), (x, hy+150+(i % 2)*25)], '#cfeaff', ol=3)
    cv.restore()
    txt(cv, 'BRRRR', 540+8*math.sin(t*60), 420, 190, '#cfeaff')
    snowfall(cv, t, 0.9, 200, 250); fin(cv)

def c38(cv, t):
    a = ls(19)
    winter_sky(cv, t, '#2a4470', '#e0a878'); hills(cv, 1000)
    r = random.Random(3)
    for i in range(14):
        x = r.random()*1100; poly(cv, [(x-45, 1000), (x, 860), (x+45, 1000)], '#23452f', ol=4)
    ground(cv, 1000)
    cv.drawLine(0, 1190, W, 1190, paint('#5a5e66', 1, stroke=14))
    u = (t-a)
    loco(cv, 200+u*260, 1110, 1.1, t)
    for k in (1, 2):
        x = 200+u*260-k*440
        rect(cv, x-170, 900, 380, 190, '#7a2f2a'); rect(cv, x-40, 940, 120, 110, '#f4f4f4'); rect(cv, x+4, 950, 32, 90, '#d42f2f', ol=0); rect(cv, x-25, 979, 90, 32, '#d42f2f', ol=0)
        for wx in (-110, 150): circ(cv, x+wx, 1130, 42, '#1d1c22')
    pop(cv, t, a+0.05, 'BOSTON TO THE RESCUE', 540, 430, 105, '#ffd84a')
    snowfall(cv, t, 0.7); fin(cv)

def tree(cv, t, x, y, s, lit=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    rect(cv, -30, -10, 60, 90, '#6b4a33')
    for i in range(5):
        w = 330-i*55; yy = -i*120
        poly(cv, [(-w, yy), (0, yy-190), (w, yy)], '#1f6b3a' if i % 2 else '#247a43', ol=7)
    r = random.Random(4)
    cols = ['#ff4a3a', '#ffd84a', '#5ab4ff', '#ffffff']
    for i in range(int(46*lit)):
        lv = r.randrange(5); w = 330-lv*55
        px = r.uniform(-w*0.65, w*0.65); py = -lv*120-18-r.random()*(190*(1-abs(px)/w)-20)
        tw = 0.6+0.4*math.sin(t*8+i)
        cv.drawCircle(px, py, 24, paint(cols[i % 4], 0.45*tw, blur=10)); circ(cv, px, py, 12, cols[i % 4], ol=3)
    star(cv, 0, -670, 66, '#ffd84a')
    cv.restore()

def city_night(cv, t, label):
    sky(cv, [(0, '#0a1230', 1), (1, '#2a3a6a', 1)])
    r = random.Random(12)
    for i in range(70):
        cv.drawCircle(r.random()*W, r.random()*800, 2+r.random()*3, paint('#ffffff', 0.4+0.4*math.sin(t*3+i)))
    town(cv, 1100, t, seed=21); town(cv, 1180, t, seed=33, x0=-90); ground(cv, 1180, '#cfdcea')

def c39(cv, t):
    a = ls(20)
    cv.save(); push(cv, t, a, a+2.2, 1.25, 1.0, 540, 900)
    city_night(cv, t, 'BOSTON')
    tree(cv, t, 540, 1150, 0.95, seg(t, a+0.5, a+2.0))
    for i, x in enumerate((110, 250, 850, 980)):
        man(x, 1190, 0.95, 1 if x < 540 else -1, col=['#8a4b43', '#c9a23a', '#6d7a5e', '#c0392b'][i], eyes='wide', mouth='smile', pose=armsup(t*0.5, i)).draw(cv)
    cv.restore()
    pop(cv, t, wt('christmas'), 'EVERY CHRISTMAS', 540, 280, 105, '#ffd84a')
    snowfall(cv, t, 0.7); fin(cv)

def c40(cv, t):
    a = wt('halifax', 1)-0.1
    sky(cv, [(0, '#14253f', 1), (1, '#27597e', 1)]); water(cv, t, 0, '#27597e')
    poly(cv, [(-40, 350), (300, 420), (420, 700), (300, 1000), (420, 1100), (250, 1350), (-40, 1500)], '#dfe6ee')
    poly(cv, [(560, 560), (780, 420), (1010, 520), (960, 700), (760, 760), (620, 720)], '#dfe6ee')
    circ(cv, 800, 620, 22, '#d42f2f'); txt(cv, 'HALIFAX', 800, 540, 76)
    circ(cv, 260, 1020, 22, '#d42f2f'); txt(cv, 'BOSTON', 250, 1120, 76)
    pts = catmull([(790, 650), (720, 900), (540, 1040), (300, 1030)])
    u = e_io(seg(t, a, a+1.0))
    arrow(cv, pts, u, '#ffd84a', 20, head=56)
    _, (ex, ey), _a = poly_path(pts, u)
    tree(cv, t, ex, ey-20, 0.3)
    pop(cv, t, a, 'SENDS A TREE', 540, 270, 120)
    fin(cv)

def c41(cv, t):
    a = wt('tree')
    cv.save(); push(cv, t, a, a+1.6, 1.0, 1.15, 540, 850)
    city_night(cv, t, '')
    tree(cv, t, 540, 1150, 1.05)
    cv.restore()
    pop(cv, t, wt('thank'), 'THANK YOU', 540, 1210, 170, '#ffd84a')
    snowfall(cv, t, 0.8); fin(cv)

def cEnd(cv, t):
    city_night(cv, t, '')
    tree(cv, t, 540, 1150, 0.62)
    u = seg(t, TEND, TEND+0.3)
    txt(cv, 'THE HALIFAX EXPLOSION', 540, 400, 108, '#f3ede2', u, 12)
    txt(cv, 'DECEMBER 6, 1917', 540, 520, 80, '#ffd84a', u)
    txt(cv, 'WOULD YOU HAVE WATCHED?', 540, 1400, 74, '#f3ede2', u)
    snowfall(cv, t, 0.7); fin(cv)

_S = [
    (0.0, c01), (wt('blast'), c02), (ls(1)-0.08, c03), (wt('december')-0.08, c04), (wt('harbor')-0.2, c05),
    (ls(2)-0.05, c06), (wt('and')-0.05, c07), (ls(3)-0.05, c08), (wt('barrels')-0.05, c09), (ls(4)-0.05, c10),
    (wt('crunch')-0.02, c11), (wt('fire')-0.05, c12), (wt('lifeboats')-0.3, c13), (ls(6)-0.05, c14), (wt('knows')-0.05, c15),
    (ls(7)-0.05, c16), (wt('kids')-0.08, c17), (ls(8)-0.05, c18), (ls(9)-0.05, c19), (wt('taps')-0.08, c20),
    (wt('stop')-0.15, c21), (ls(10)-0.05, c22), (ls(11)-0.05, c23), (wt('explodes')-0.02, c24), (ls(12)-0.02, c25),
    (wt('12,000')-0.1, c26), (ls(13)-0.05, c27), (ls(14)-0.05, c28), (wt('hundreds')-0.08, c29), (ls(15)-0.05, c30),
    (wt('drags')-0.05, c31), (ls(16)-0.05, c32), (wt('9,000')-0.12, c33), (ls(17)-0.05, c34), (ls(17)+1.5, c35),
    (ls(18)-0.05, c36), (wt('freezing')-0.5, c37), (ls(19)-0.05, c38), (ls(20)-0.05, c39), (wt('halifax', 1)-0.1, c40),
    (wt('tree')-0.08, c41), (TEND, cEnd),
]
SCENES = [(a, (_S[i+1][0] if i+1 < len(_S) else DUR+0.5), fn, 'fade' if fn is cEnd else None) for i, (a, fn) in enumerate(_S)]
NO_CAPTIONS = [(TEND, DUR+1)]
XF = 0.25

def frame(cv, t):
    cur = 0
    for i, sc in enumerate(SCENES):
        if sc[0] <= t: cur = i
    a, b, fn, kind = SCENES[cur]
    cv.save(); fn(cv, t); cv.restore()
    if cur > 0 and kind == 'fade' and t < a+XF:
        cv.saveLayerAlpha(None, int((1-e_io((t-a)/XF))*255)); SCENES[cur-1][2](cv, t); cv.restore()
    if not any(s <= t < e for s, e in NO_CAPTIONS):
        captions(cv, t, TM['lines'])
