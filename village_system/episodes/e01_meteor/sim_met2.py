import math, random, json, sys
from sim3 import make_layout, W, CX, CY, FIRE, WELL, LOGPILE, POND, FIELD, HOUSE_R, N, clamp

FPS = 30
DUR = 60.0
NF = int(FPS * DUR)
T_SKY = 10.4
T_SEE = 14.3
T_HIT = 15.2
T_RUN = 27.2
T_BIG = 39.0
T_HATCH = 46.6
T_SNEEZE2 = 53.5
FALL = 1.4
BOB, TIM = 0, 1


class V:
    pass


def run(seed):
    rng = random.Random(seed)
    houses, trees = make_layout(random.Random(2))

    def blocked(x, y, r):
        for hx, hy in houses:
            if math.hypot(x - hx, y - hy) < HOUSE_R + r: return True
        for tx, ty in trees:
            if math.hypot(x - tx, y - ty) < 16 + r: return True
        if ((x - POND[0]) / (POND[2] + r)) ** 2 + ((y - POND[1]) / (POND[3] + r)) ** 2 < 1: return True
        for (ox, oy, orad) in [(FIRE[0], FIRE[1], 30), (WELL[0], WELL[1], 26), (LOGPILE[0], LOGPILE[1], 26)]:
            if math.hypot(x - ox, y - oy) < orad + r: return True
        return False

    obstacles = [(hx, hy, HOUSE_R + 14) for hx, hy in houses] + [(tx, ty, 28) for tx, ty in trees] + \
                [(WELL[0], WELL[1], 40), (LOGPILE[0], LOGPILE[1], 40)]

    def steer(x, y, tx, ty):
        dx, dy = tx - x, ty - y
        dl = math.hypot(dx, dy) + 1e-9
        ux, uy = dx / dl, dy / dl
        ax = ay = 0.0
        for ox, oy, orad in obstacles:
            rx, ry = ox - x, oy - y
            along = rx * ux + ry * uy
            if 0 < along < orad + 90:
                lat = rx * (-uy) + ry * ux
                if abs(lat) < orad + 6:
                    sgn = -1 if lat > 0 else 1
                    w = (orad + 6 - abs(lat)) / (orad + 6) * 2.2
                    ax += -uy * sgn * w; ay += ux * sgn * w
        dx, dy = ux + ax, uy + ay
        dl = math.hypot(dx, dy) + 1e-9
        return dx / dl, dy / dl

    def push_out_xy(x, y, r=9, fire_ok=False):
        for hx, hy in houses:
            dx, dy = x - hx, y - hy; d = math.hypot(dx, dy)
            if 1e-6 < d < HOUSE_R + r: x, y = hx + dx / d * (HOUSE_R + r), hy + dy / d * (HOUSE_R + r)
        for tx, ty in trees:
            dx, dy = x - tx, y - ty; d = math.hypot(dx, dy)
            if 1e-6 < d < 16 + r: x, y = tx + dx / d * (16 + r), ty + dy / d * (16 + r)
        for (ox, oy, orad) in [(WELL[0], WELL[1], 26), (LOGPILE[0], LOGPILE[1], 26)] + ([] if fire_ok else [(FIRE[0], FIRE[1], 30)]):
            dx, dy = x - ox, y - oy; d = math.hypot(dx, dy)
            if 1e-6 < d < orad + r: x, y = ox + dx / d * (orad + r), oy + dy / d * (orad + r)
        px, py, rx, ry = POND
        dx, dy = (x - px) / (rx + r), (y - py) / (ry + r); d = math.hypot(dx, dy)
        if 1e-6 < d < 1: x, y = px + dx / d * (rx + r), py + dy / d * (ry + r)
        return clamp(x, 40, W - 40), clamp(y, 40, W - 40)

    # Bob & Tim on the north shore of the pond
    pa = lambda a, m=24: (POND[0] + math.cos(a) * (POND[2] + m), POND[1] + math.sin(a) * (POND[3] + m))
    BOB0 = pa(-1.45)
    TIM0 = pa(-1.15, 26)
    tdir = (CX - TIM0[0], CY - TIM0[1]); tl = math.hypot(*tdir)
    DIVE = (tdir[0] / tl, tdir[1] / tl)
    LAND = (TIM0[0] + DIVE[0] * 100, TIM0[1] + DIVE[1] * 100)
    bdir = (BOB0[0] - CX, BOB0[1] - CY); bl = math.hypot(*bdir); bdir = (bdir[0] / bl, bdir[1] / bl)
    WAIT = (CX + bdir[0] * 225, CY + bdir[1] * 225)
    RIM_BOB = (CX + bdir[0] * 95, CY + bdir[1] * 95)
    perp = (-bdir[1], bdir[0])
    RIM_TIM = (CX + bdir[0] * 112 + perp[0] * 42, CY + bdir[1] * 112 + perp[1] * 42)
    BARREL = (CX + bdir[0] * 175 + perp[0] * -95, CY + bdir[1] * 175 + perp[1] * -95)
    BARREL = push_out_xy(*BARREL, r=20)

    # ---- Bob's route from the landing spot to the waiting point ----
    path = [LAND]
    x, y = LAND
    best_d, since = 1e9, 0
    for _ in range(4000):
        dw = math.hypot(WAIT[0] - x, WAIT[1] - y)
        if dw < 20: break
        if dw < best_d - 0.5: best_d, since = dw, 0
        else: since += 1
        if since > 60: break
        ux, uy = steer(x, y, *WAIT)
        x, y = push_out_xy(x + ux * 3, y + uy * 3, fire_ok=False)
        path.append((x, y))
    path.append(WAIT)
    cum = [0.0]
    for i in range(1, len(path)):
        cum.append(cum[-1] + math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]))
    L = cum[-1]

    def at(s):
        s = clamp(s, 0, L)
        lo, hi = 0, len(cum) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if cum[mid] <= s: lo = mid
            else: hi = mid
        seg = cum[hi] - cum[lo] or 1
        k = (s - cum[lo]) / seg
        return (path[lo][0] + (path[hi][0] - path[lo][0]) * k, path[lo][1] + (path[hi][1] - path[lo][1]) * k)

    # Bob's speed profile along the route
    def bob_vel(t):
        V0 = 108
        if t < T_RUN: return 0
        if t < 28.0: return V0
        if t < 28.25: return V0 * (1 - (t - 28.0) / 0.25)  # skid: close call
        if t < 28.7: return 0
        if t < 29.6: return V0
        if t < 29.8: return 0
        if t < 30.2: return -70
        if t < 30.6: return 0
        if t < 33.2: return V0
        if t < 33.6: return 0
        if t < 34.4: return -75
        if t < 35.0: return 0
        return V0
    sB = [0.0] * NF
    s = 0.0
    for f in range(1, NF):
        t = f / FPS
        s = clamp(s + bob_vel(t) / FPS, 0, L)
        sB[f] = s
    sAt = lambda t: sB[min(NF - 1, max(0, int(round(t * FPS))))]

    # ---- gag targets ----
    # marshmallow: house closest to the route where Tim is at ~32.3
    tp = at(sAt(32.3) - 30)
    HM = min(range(len(houses)), key=lambda k: math.hypot(houses[k][0] - tp[0], houses[k][1] - tp[1]))
    hmx, hmy = houses[HM]
    d = math.hypot(tp[0] - hmx, tp[1] - hmy)
    MARSH = (hmx + (tp[0] - hmx) / d * (HOUSE_R + 30), hmy + (tp[1] - hmy) / d * (HOUSE_R + 30))
    # flying house: a house far from the route, visible, not HM
    def dist_route(x, y):
        return min(math.hypot(x - px, y - py) for px, py in path[::5])
    cands = [k for k, (hx, hy) in enumerate(houses) if k != HM and 500 < math.hypot(hx - CX, hy - CY) < 900 and dist_route(hx, hy) > 400]
    HL = cands[0]
    hlx, hly = houses[HL]
    dl_ = (hlx - CX, hly - CY); dd = math.hypot(*dl_)
    LAUNCH_IMPACT = (hlx - dl_[0] / dd * 85, hly - dl_[1] / dd * 85)  # town-side of the house
    MIKE0 = (hlx - dl_[0] / dd * 120 + dl_[1] / dd * 30, hly - dl_[1] / dd * 120 - dl_[0] / dd * 30)
    CHOP_I = 2  # first chopper is the guy who doesn't care

    spots = [('fish', *BOB0), ('fish', *TIM0), ('chop', LOGPILE[0] - 40, LOGPILE[1] + 20), ('mike', *MIKE0)]
    for i in range(10):
        aa = i / 10 * 2 * math.pi + 0.2
        spots.append(('sit', FIRE[0] + math.cos(aa) * 62, FIRE[1] + math.sin(aa) * 62))
    spots += [('chop', LOGPILE[0] + 42, LOGPILE[1] + 18)]
    for aa in [2.2, 2.8, 3.4, 0.6]:
        spots.append(('fish', *pa(aa, 22)))
    for i in range(14):
        spots.append(('farm', rng.uniform(FIELD[0] + 25, FIELD[2] - 25), rng.uniform(FIELD[1] + 25, FIELD[3] - 25)))
    while len(spots) < N:
        x, y = rng.uniform(150, W - 150), rng.uniform(150, W - 150)
        if not blocked(x, y, 12) and math.hypot(x - BOB0[0], y - BOB0[1]) > 220:
            spots.append(('walk', x, y))
    vs = []
    for i, (act, x, y) in enumerate(spots):
        v = V()
        v.i, v.x, v.y = i, x, y
        v.act = 'walk' if act == 'mike' else act
        v.st = 0
        v.z = 0.0; v.roll = 0.0
        v.tx, v.ty = x, y
        v.pause = rng.uniform(0, 2)
        v.vx = v.vy = 0.0
        v.head = rng.uniform(0, 2 * math.pi)
        if act == 'sit': v.head = math.atan2(FIRE[1] - y, FIRE[0] - x)
        elif act == 'fish': v.head = math.atan2(POND[1] - y, POND[0] - x)
        elif act == 'chop': v.head = math.atan2(LOGPILE[1] - y, LOGPILE[0] - x)
        elif act == 'mike': v.head = math.atan2(hly - y, hlx - x); v.pause = 999
        v.walk = rng.uniform(0, 10)
        v.spd = rng.uniform(0.85, 1.15)
        v.react = rng.uniform(0, 1.0)
        v.fly_t = -1; v.fly_v = (0, 0); v.daze_t = -1
        v.ring = rng.uniform(170, 270)
        vs.append(v)
    MIKE = 3

    # ---- meteors ----
    meteors = []
    far = [(400, 500), (2500, 600), (500, 2500), (2400, 400), (300, 1500)]
    for k, tt in enumerate([12.0, 12.6, 13.2, 13.8, 14.5]):
        meteors.append([tt, far[k][0], far[k][1], 1.0, -1])
    meteors.append([T_HIT, TIM0[0], TIM0[1], 1.25, -1])
    meteors.append([23.2, LAUNCH_IMPACT[0], LAUNCH_IMPACT[1], 1.3, -1])
    meteors.append([25.8, LOGPILE[0] + 70, LOGPILE[1] - 45, 1.0, -1])
    cc = at(sAt(28.1) + 75)
    meteors.append([28.2, cc[0], cc[1], 1.1, -1])
    meteors.append([30.0, hmx + 10, hmy - 10, 1.0, HM])
    cand = [k for k, (hx, hy) in enumerate(houses) if math.hypot(hx - CX, hy - CY) > 300 and k not in (HM, HL) and dist_route(hx, hy) > 160]
    rng.shuffle(cand)
    hits = cand[:12]
    times = sorted(rng.uniform(16.0, 37.8) for _ in range(46))
    hi = 0
    for j, tt in enumerate(times):
        if j % 3 == 0 and hi < len(hits):
            k = hits[hi]; hi += 1
            meteors.append([tt, houses[k][0] + rng.uniform(-20, 20), houses[k][1] + rng.uniform(-20, 20), 1.0, k])
            continue
        for _ in range(80):
            x, y = rng.uniform(200, W - 200), rng.uniform(200, W - 200)
            if math.hypot(x - CX, y - CY) < 260: continue
            if tt > 26 and dist_route(x, y) < 180: continue
            if math.hypot(x - LOGPILE[0], y - LOGPILE[1]) < 200: continue
            if math.hypot(x - MIKE0[0], y - MIKE0[1]) < 260 and tt < 23.3: continue
            break
        meteors.append([tt, x, y, rng.uniform(0.8, 1.15), -1])
    meteors.append([T_BIG, FIRE[0], FIRE[1], 3.0, -1])
    meteors.sort(key=lambda m: m[0])
    burn = {m[4]: m[0] for m in meteors if m[4] >= 0}

    events = []
    frames = []
    dt = 1 / FPS
    impacted = set()
    for f in range(NF):
        t = f * dt
        for mi, m in enumerate(meteors):
            if mi not in impacted and t >= m[0]:
                impacted.add(mi)
                events.append((m[0], 'impact', m[1], m[2], m[3]))
                R = 70 * m[3] * (1.6 if abs(m[0] - 23.2) < 0.01 else 1)
                for v in vs:
                    if v.i in (BOB, TIM, CHOP_I): continue
                    d = math.hypot(v.x - m[1], v.y - m[2])
                    if d < R and v.st != 3:
                        v.st = 3; v.fly_t = t
                        ang = math.atan2(v.y - m[2], v.x - m[1]) if d > 1 else rng.uniform(0, 6.28)
                        sp = 150 + 60 * (1 - d / R)
                        v.fly_v = (math.cos(ang) * sp, math.sin(ang) * sp)
                        v.act = 'walk'
                        events.append((t, 'bonk', v.x, v.y))
        recent = [m for m in meteors if m[0] - 1.3 < t < m[0] + 1.5]
        for v in vs:
            dx = dy = 0.0
            spd = 0
            if v.i in (BOB, TIM):
                continue  # scripted below
            if v.i == CHOP_I:
                v.st = 0
                if t > T_BIG + 0.5:
                    v.head += ((math.atan2(CY - v.y, CX - v.x) - v.head + math.pi) % (2 * math.pi) - math.pi) * 0.05
                continue
            if v.i == MIKE and v.st == 0:
                if t > 19.5:
                    v.st = 1
                v.vx = v.vy = 0
                continue
            if v.i == MIKE and v.st == 1 and t < 23.2:
                continue
            if v.st == 3:
                p = (t - v.fly_t) / 0.9
                if p >= 1:
                    v.st = 4; v.daze_t = t; v.z = 0; v.roll = 0
                else:
                    v.x += v.fly_v[0] * dt * (1 - p * 0.5); v.y += v.fly_v[1] * dt * (1 - p * 0.5)
                    v.z = 9 * math.sin(math.pi * p); v.roll = p * 6.28 * 1.5
                    v.x, v.y = push_out_xy(v.x, v.y)
                    continue
            elif v.st == 4:
                if t - v.daze_t > 1.4:
                    v.st = 2
            elif t >= T_BIG + 0.3 + v.react * 0.5 and v.st in (0, 1, 2):
                v.st = 5; v.act = 'walk'
            if v.st == 5:
                ang = math.atan2(v.y - CY, v.x - CX)
                tx, ty = CX + math.cos(ang) * v.ring, CY + math.sin(ang) * v.ring
                if math.hypot(v.x - CX, v.y - CY) > 900:
                    v.st = 6
                else:
                    dx, dy = tx - v.x, ty - v.y
                    if math.hypot(dx, dy) < 8: v.st = 6
                    else: spd = 60
            elif v.st == 6:
                tgt = math.atan2(CY - v.y, CX - v.x)
                v.head += ((tgt - v.head + math.pi) % (2 * math.pi) - math.pi) * min(1, dt * 4)
            elif v.st == 0 and t >= T_SKY + v.react:
                v.st = 1
            elif v.st == 1 and t >= T_HIT + 0.3 + v.react:
                v.st = 2; v.act = 'walk'
                events.append((t, 'panic', v.x, v.y))
            elif v.st == 2:
                near, nd = None, 1e9
                for m in recent:
                    d = math.hypot(v.x - m[1], v.y - m[2])
                    if d < nd: near, nd = m, d
                if near is not None and nd < 320:
                    dx, dy = v.x - near[1], v.y - near[2]
                else:
                    if math.hypot(v.tx - v.x, v.ty - v.y) < 12 or rng.random() < 0.01:
                        v.tx, v.ty = clamp(v.x + rng.uniform(-300, 300), 120, W - 120), clamp(v.y + rng.uniform(-300, 300), 120, W - 120)
                    dx, dy = v.tx - v.x, v.ty - v.y
                # stay off Bob's route around the gag moments and off the plaza before the big one
                br = at(sB[f])
                if 26 < t < 36 and math.hypot(v.x - br[0], v.y - br[1]) < 120:
                    dx, dy = v.x - br[0], v.y - br[1]
                if T_BIG - 2.5 < t < T_BIG and math.hypot(v.x - CX, v.y - CY) < 330:
                    dx, dy = v.x - CX, v.y - CY
                spd = 115 * v.spd
            elif v.st == 0 and v.act == 'walk':
                if v.pause > 0:
                    v.pause -= dt
                elif math.hypot(v.tx - v.x, v.ty - v.y) < 8:
                    v.pause = rng.uniform(0.6, 2.5)
                    for _ in range(20):
                        tx, ty = v.x + rng.uniform(-260, 260), v.y + rng.uniform(-260, 260)
                        if 80 < tx < W - 80 and 80 < ty < W - 80 and not blocked(tx, ty, 12) and math.hypot(tx - BOB0[0], ty - BOB0[1]) > 160:
                            v.tx, v.ty = tx, ty
                            break
                else:
                    dx, dy = v.tx - v.x, v.ty - v.y
                    spd = 34 * v.spd
            dl = math.hypot(dx, dy)
            if dl > 1e-6 and spd > 0:
                v.vx, v.vy = dx / dl * spd, dy / dl * spd
            else:
                v.vx = v.vy = 0
        # ---- scripted Bob & Tim ----
        b, tm = vs[BOB], vs[TIM]
        def face_to(v, tx, ty, rate=10):
            tgt = math.atan2(ty - v.y, tx - v.x)
            v.head += ((tgt - v.head + math.pi) % (2 * math.pi) - math.pi) * min(1, dt * rate)
        def move(v, nx, ny, rate=10):
            vx, vy = (nx - v.x) / dt, (ny - v.y) / dt
            sp = math.hypot(vx, vy)
            if sp > 3:
                v.head += ((math.atan2(vy, vx) - v.head + math.pi) % (2 * math.pi) - math.pi) * min(1, dt * rate)
            v.walk += sp * dt * 0.18
            v.vx, v.vy = vx, vy
            v.x, v.y = nx, ny
        for v in (b, tm):
            v.st = 7; v.z = 0
        if t < T_SEE:
            b.vx = b.vy = tm.vx = tm.vy = 0
            b.roll = tm.roll = 0
        elif t < 14.75:
            k = (t - T_SEE) / 0.45
            tgt = (TIM0[0] - DIVE[0] * 14, TIM0[1] - DIVE[1] * 14)
            move(b, BOB0[0] + (tgt[0] - BOB0[0]) * k, BOB0[1] + (tgt[1] - BOB0[1]) * k)
            tm.vx = tm.vy = 0
        elif t < 15.15:
            p = (t - 14.75) / 0.4
            base_b = (TIM0[0] - DIVE[0] * 14, TIM0[1] - DIVE[1] * 14)
            move(b, base_b[0] + DIVE[0] * 114 * p, base_b[1] + DIVE[1] * 114 * p)
            move(tm, TIM0[0] + DIVE[0] * 100 * p - DIVE[1] * 18 * p, TIM0[1] + DIVE[1] * 100 * p + DIVE[0] * 18 * p)
            b.head = tm.head = math.atan2(DIVE[1], DIVE[0])
            b.z = tm.z = 2.2 * math.sin(math.pi * p)
            b.roll = tm.roll = 1.5 * p
        elif t < 18.6:
            b.vx = b.vy = tm.vx = tm.vy = 0; b.roll = tm.roll = 1.5
        elif t < 19.0:
            b.roll = tm.roll = 1.5 * (1 - (t - 18.6) / 0.4)
        elif t < T_RUN:
            b.roll = tm.roll = 0
            b.vx = b.vy = tm.vx = tm.vy = 0
            face_to(b, CX, CY, 3); face_to(tm, CX, CY, 3)
        elif t < T_BIG + 0.4:
            b.roll = 0
            nb = at(sB[f])
            move(b, *nb)
            if bob_vel(t) < 0:  # running back: face backwards along path
                pass
            if 33.2 <= t < 33.6 or 29.6 <= t < 29.8:
                face_to(b, tm.x, tm.y, 12)
            if t > 37 and bob_vel(t) == 0 or sB[f] >= L - 1:
                face_to(b, CX, CY, 4)
            # Tim
            if 29.4 <= t < 30.6:  # tripped
                tm.vx = tm.vy = 0
                tm.roll = -1.4 * min(1, (t - 29.4) / 0.2) if t < 30.3 else -1.4 * (1 - (t - 30.3) / 0.3)
            elif 32.3 <= t < 34.6:  # marshmallow detour
                tm.roll = 0
                k = min(1, (t - 32.3) / 0.5)
                start = at(sAt(32.3) - 30)
                move(tm, start[0] + (MARSH[0] - start[0]) * k, start[1] + (MARSH[1] - start[1]) * k)
                if k >= 1:
                    face_to(tm, hmx, hmy, 8); tm.vx = tm.vy = 0
            elif 34.6 <= t < 35.2:  # dragged back by Bob
                k = (t - 34.6) / 0.6
                end = at(sB[f] - 25)
                move(tm, MARSH[0] + (end[0] - MARSH[0]) * k, MARSH[1] + (end[1] - MARSH[1]) * k)
            else:
                tm.roll = 0
                gap = 32
                if 30.6 <= t < 31.2:
                    gap = 32
                nt = at(max(0, sB[f] - gap))
                nt = (nt[0] - DIVE[1] * 0, nt[1])
                move(tm, nt[0] + (-(b.y - tm.y)) * 0, nt[1])
            if t > 37.2 and sB[f] >= L - 1:
                face_to(tm, CX, CY, 4)
        elif t < T_SNEEZE2 + 0.3:
            # walk up to the rim
            for v, tgt in ((b, RIM_BOB), (tm, RIM_TIM)):
                dx, dy = tgt[0] - v.x, tgt[1] - v.y
                dd = math.hypot(dx, dy)
                if dd > 4:
                    move(v, v.x + dx / dd * min(dd, 32 * dt), v.y + dy / dd * min(dd, 32 * dt))
                else:
                    v.vx = v.vy = 0
                    face_to(v, CX, CY, 5)
        else:
            # hair on fire -> sprint to the water barrel
            if t < T_SNEEZE2 + 1.8:
                dx, dy = BARREL[0] - b.x, BARREL[1] - b.y
                dd = math.hypot(dx, dy)
                if dd > 3:
                    move(b, b.x + dx / dd * min(dd, 175 * dt), b.y + dy / dd * min(dd, 175 * dt))
            else:
                b.vx = b.vy = 0
            tm.vx = tm.vy = 0
            face_to(tm, b.x, b.y, 3)
        # ---- separation + movement for the crowd ----
        act = [v for v in vs if v.st in (0, 2, 5, 6) and v.act == 'walk']
        for a_ in range(len(act)):
            va = act[a_]
            for b_ in range(a_ + 1, len(act)):
                vb = act[b_]
                dx, dy = vb.x - va.x, vb.y - va.y
                d = math.hypot(dx, dy)
                if 1e-6 < d < 20:
                    p = (20 - d) / 2
                    va.x -= dx / d * p; va.y -= dy / d * p
                    vb.x += dx / d * p; vb.y += dy / d * p
        for v in vs:
            if v.i in (BOB, TIM): continue
            if v.st in (0, 2, 5, 6):
                v.x += v.vx * dt
                v.y += v.vy * dt
                sp = math.hypot(v.vx, v.vy)
                v.walk += sp * dt * 0.18
                if sp > 3:
                    v.head += ((math.atan2(v.vy, v.vx) - v.head + math.pi) % (2 * math.pi) - math.pi) * min(1, dt * 10)
                if v.act == 'walk':
                    v.x, v.y = push_out_xy(v.x, v.y, fire_ok=t > T_BIG)
        frames.append([[round(v.x, 1), round(v.y, 1), v.st, round(v.head, 3), round(v.walk, 3),
                        round(math.hypot(v.vx, v.vy), 1), round(v.z, 2), round(v.roll, 2)] for v in vs])
    doors = [(hx + (CX - hx) / math.hypot(CX - hx, CY - hy) * (HOUSE_R + 12), hy + (CY - hy) / math.hypot(CX - hx, CY - hy) * (HOUSE_R + 12)) for hx, hy in houses]
    return dict(houses=houses, trees=trees, fire=FIRE, well=WELL, logpile=LOGPILE, pond=POND, field=FIELD, W=W,
                fps=FPS, nf=NF, events=events, acts=[s[0] if s[0] != 'mike' else 'walk' for s in spots], frames=frames,
                meteors=meteors, burn=burn, bob=BOB, tim=TIM, tim0=TIM0, bob0=BOB0, rim_bob=RIM_BOB, t_big=T_BIG,
                t_sky=T_SKY, fall=FALL, doors=doors, hl=HL, launch=LAUNCH_IMPACT, hm=HM, marsh=MARSH, chop=CHOP_I,
                mike=MIKE, barrel=BARREL, dive=DIVE, t_hit=T_HIT, t_run=T_RUN, t_sneeze2=T_SNEEZE2, route_len=L)


if __name__ == '__main__':
    d = run(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
    for s in [12, 15, 16, 20, 23.5, 27.2, 28.3, 29.5, 31, 33, 34.8, 36, 38, 40, 44, 54, 56, 59.9]:
        fr = d['frames'][min(d['nf'] - 1, int(s * FPS))]
        b, tm = fr[0], fr[1]
        st = [x[2] for x in fr]
        print(s, 'bob', b[:2], 'tim', tm[:2], 'mike', fr[3][2], {k: st.count(k) for k in range(8)})
    print('route', round(d['route_len']), 'hl', d['hl'], 'hm', d['hm'], 'meteors', len(d['meteors']))
    json.dump(d, open('met2.json', 'w'), separators=(',', ':'))
