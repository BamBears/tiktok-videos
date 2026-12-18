import math, random, json, sys

FPS = 30
DUR = 31.5
NF = int(FPS * DUR)
W = 2800
CX, CY = 1400, 1400
FIRE = (1400, 1400)
WELL = (1300, 1300)
LOGPILE = (1560, 1240)
POND = (2100, 2020, 270, 175)
FIELD = (420, 1900, 960, 2380)

T_DROP = 11.8
T_PZ_Z = 14.0
T_RELEASE = 14.6
N = 150
HOUSE_R = 62


def clamp(v, a, b):
    return a if v < a else b if v > b else v


def make_layout(rng):
    houses = []
    for rad, cnt, off in [(270, 7, 0.35), (560, 11, 0.1), (850, 15, 0.3), (1120, 19, 0.05)]:
        for k in range(cnt):
            a = k / cnt * 2 * math.pi + off
            x, y = CX + math.cos(a) * rad, CY + math.sin(a) * rad * 0.97
            if ((x - POND[0]) / (POND[2] + 140)) ** 2 + ((y - POND[1]) / (POND[3] + 140)) ** 2 < 1:
                continue
            if FIELD[0] - 90 < x < FIELD[2] + 90 and FIELD[1] - 90 < y < FIELD[3] + 90:
                continue
            houses.append((x, y))
    trees = []
    tries = 0
    while len(trees) < 300 and tries < 60000:
        tries += 1
        x, y = rng.uniform(50, W - 50), rng.uniform(50, W - 50)
        r = math.hypot(x - CX, y - CY)
        edge = min(x, y, W - x, W - y)
        if edge > 260 and rng.random() < 0.8:
            continue
        if any(math.hypot(x - hx, y - hy) < 120 for hx, hy in houses):
            continue
        if any(math.hypot(x - tx, y - ty) < 48 for tx, ty in trees):
            continue
        if ((x - POND[0]) / (POND[2] + 50)) ** 2 + ((y - POND[1]) / (POND[3] + 50)) ** 2 < 1:
            continue
        if FIELD[0] - 30 < x < FIELD[2] + 30 and FIELD[1] - 30 < y < FIELD[3] + 30:
            continue
        if r < 200:
            continue
        trees.append((x, y))
    return houses, trees


class V:
    pass


def run(seed):
    rng = random.Random(seed)
    houses, trees = make_layout(rng)
    doors = []
    for hx, hy in houses:
        dx, dy = CX - hx, CY - hy
        d = math.hypot(dx, dy)
        doors.append((hx + dx / d * (HOUSE_R + 12), hy + dy / d * (HOUSE_R + 12)))

    def blocked(x, y, r):
        for hx, hy in houses:
            if math.hypot(x - hx, y - hy) < HOUSE_R + r:
                return True
        for tx, ty in trees:
            if math.hypot(x - tx, y - ty) < 16 + r:
                return True
        if ((x - POND[0]) / (POND[2] + r)) ** 2 + ((y - POND[1]) / (POND[3] + r)) ** 2 < 1:
            return True
        if math.hypot(x - FIRE[0], y - FIRE[1]) < 30 + r:
            return True
        if math.hypot(x - WELL[0], y - WELL[1]) < 26 + r:
            return True
        if math.hypot(x - LOGPILE[0], y - LOGPILE[1]) < 26 + r:
            return True
        return False

    def push_out(v):
        r = 9
        for hx, hy in houses:
            dx, dy = v.x - hx, v.y - hy
            d = math.hypot(dx, dy)
            if 1e-6 < d < HOUSE_R + r:
                v.x, v.y = hx + dx / d * (HOUSE_R + r), hy + dy / d * (HOUSE_R + r)
        for (ox, oy, orad) in [(FIRE[0], FIRE[1], 30), (WELL[0], WELL[1], 26), (LOGPILE[0], LOGPILE[1], 26)]:
            dx, dy = v.x - ox, v.y - oy
            d = math.hypot(dx, dy)
            if 1e-6 < d < orad + r and v.act == 'walk':
                v.x, v.y = ox + dx / d * (orad + r), oy + dy / d * (orad + r)
        for tx, ty in trees:
            dx, dy = v.x - tx, v.y - ty
            d = math.hypot(dx, dy)
            if 1e-6 < d < 16 + r:
                v.x, v.y = tx + dx / d * (16 + r), ty + dy / d * (16 + r)
        px, py, rx, ry = POND
        dx, dy = (v.x - px) / (rx + r), (v.y - py) / (ry + r)
        d = math.hypot(dx, dy)
        if 1e-6 < d < 1:
            v.x, v.y = px + dx / d * (rx + r), py + dy / d * (ry + r)
        v.x = clamp(v.x, 40, W - 40)
        v.y = clamp(v.y, 40, W - 40)

    spots = []
    for i in range(10):
        a = i / 10 * 2 * math.pi + 0.2
        spots.append(('sit', FIRE[0] + math.cos(a) * 62, FIRE[1] + math.sin(a) * 62))
    spots += [('chop', LOGPILE[0] - 40, LOGPILE[1] + 20), ('chop', LOGPILE[0] + 42, LOGPILE[1] + 18),
              ('chop', LOGPILE[0], LOGPILE[1] + 48)]
    for a in [2.0, 2.4, 2.9, 3.4, 3.8, 4.3, 4.7]:
        spots.append(('fish', POND[0] + math.cos(a) * (POND[2] + 22), POND[1] + math.sin(a) * (POND[3] + 22)))
    for i in range(14):
        spots.append(('farm', rng.uniform(FIELD[0] + 25, FIELD[2] - 25), rng.uniform(FIELD[1] + 25, FIELD[3] - 25)))
    while len(spots) < N:
        x, y = rng.uniform(150, W - 150), rng.uniform(150, W - 150)
        if not blocked(x, y, 12):
            spots.append(('walk', x, y))
    vs = []
    for i, (act, x, y) in enumerate(spots):
        v = V()
        v.i, v.x, v.y, v.act = i, x, y, act
        v.state = 'ok'
        v.tx, v.ty = x, y
        v.pause = rng.uniform(0, 2)
        v.vx = v.vy = 0.0
        v.head = rng.uniform(0, 2 * math.pi)
        if act == 'sit':
            v.head = math.atan2(FIRE[1] - y, FIRE[0] - x)
        elif act == 'fish':
            v.head = math.atan2(POND[1] - y, POND[0] - x)
        elif act == 'chop':
            v.head = math.atan2(LOGPILE[1] - y, LOGPILE[0] - x)
        v.walk = rng.uniform(0, 10)
        v.panic_t = -1
        v.turn_t = -1
        v.turn_len = 1
        v.cool = 0
        v.stam = 1.0
        v.house = -1
        v.happy = -10
        v.spd_mul = rng.uniform(0.85, 1.15)
        vs.append(v)
    pz = vs[0]
    occ = [0] * len(houses)
    shake = [0.0] * len(houses)
    events = []
    frames = []
    dt = 1 / FPS
    CAP = 1
    for f in range(NF):
        t = f * dt
        if pz.state == 'ok' and t >= T_DROP:
            pz.state = 'turning'; pz.turn_t = t; pz.turn_len = T_PZ_Z - T_DROP
            events.append((t, 'drop', pz.x, pz.y))
        zombies = [v for v in vs if v.state == 'zombie']
        healthy = [v for v in vs if v.state == 'ok']
        rel = t >= T_RELEASE
        for v in vs:
            if v.state == 'hidden':
                continue
            if v.state == 'turning':
                if t - v.turn_t >= v.turn_len:
                    v.state = 'zombie'; v.act = 'walk'; v.cool = 0.3
                    events.append((t, 'zombie', v.x, v.y))
                v.vx = v.vy = 0
                continue
            dx = dy = 0.0
            spd = 0
            if v.state == 'zombie':
                if not rel or v.cool > 0:
                    v.cool -= dt
                    v.vx = v.vy = 0
                    continue
                best, bd = None, 1e9
                for h in healthy:
                    d = math.hypot(h.x - v.x, h.y - v.y)
                    if d < bd:
                        best, bd = h, d
                target = None
                if best is not None:
                    target = (best.x, best.y)
                    spd = 205 + (50 if bd < 90 else 0)
                else:
                    hb, hd = -1, 1e9
                    for k in range(len(houses)):
                        if occ[k] > 0:
                            d = math.hypot(doors[k][0] - v.x, doors[k][1] - v.y)
                            if d < hd:
                                hb, hd = k, d
                    if hb >= 0:
                        ang = (v.i * 2.39) % (2 * math.pi)
                        target = (doors[hb][0] + math.cos(ang) * 30, doors[hb][1] + math.sin(ang) * 30)
                        spd = 45 if hd > 40 else 0
                        if hd < 70:
                            shake[hb] = min(1.0, shake[hb] + 0.06)
                if target:
                    dx, dy = target[0] - v.x, target[1] - v.y
                for h in healthy:
                    if h.state == 'ok' and math.hypot(h.x - v.x, h.y - v.y) < 26:
                        h.state = 'turning'; h.turn_t = t; h.turn_len = 0.6
                        v.cool = 0.15
                        events.append((t, 'bite', h.x, h.y))
                        break
            else:
                near, nd = None, 1e9
                for z in zombies:
                    d = math.hypot(z.x - v.x, z.y - v.y)
                    if d < nd:
                        near, nd = z, d
                if rel and near is not None and nd < 280:
                    if v.panic_t < 0:
                        v.panic_t = t; v.act = 'walk'
                        events.append((t, 'panic', v.x, v.y))
                    ax, ay = v.x - near.x, v.y - near.y
                    al = math.hypot(ax, ay) + 1e-6
                    ax, ay = ax / al, ay / al
                    best, bs = -1, -1e9
                    for k in range(len(houses)):
                        if occ[k] >= CAP:
                            continue
                        hx, hy = doors[k]
                        d = math.hypot(hx - v.x, hy - v.y)
                        if d > 170 or t < 16.5 or v.i % 4 != 0:
                            continue
                        if math.hypot(hx - near.x, hy - near.y) < d * 0.9:
                            continue
                        if -d > bs:
                            best, bs = k, -d
                    if best >= 0:
                        hx, hy = doors[best]
                        dx, dy = hx - v.x, hy - v.y
                        dl = math.hypot(dx, dy)
                        if dl < 16:
                            v.state = 'hidden'; v.house = best
                            occ[best] += 1
                            events.append((t, 'hide', hx, hy, best))
                            continue
                        dx, dy = dx / dl + ax * 0.5, dy / dl + ay * 0.5
                    else:
                        dx, dy = ax, ay
                        m = 160
                        if v.x < m: dx += (m - v.x) / m * 1.6
                        if v.x > W - m: dx -= (v.x - (W - m)) / m * 1.6
                        if v.y < m: dy += (m - v.y) / m * 1.6
                        if v.y > W - m: dy -= (v.y - (W - m)) / m * 1.6
                    v.stam = max(0.45, v.stam - dt * 0.32)
                    spd = 125 * v.stam * v.spd_mul
                    if t - v.panic_t < 0.6:
                        spd = 0
                else:
                    if v.panic_t >= 0 and nd > 320:
                        v.panic_t = -1
                    if v.act == 'walk':
                        if v.pause > 0:
                            v.pause -= dt
                        elif math.hypot(v.tx - v.x, v.ty - v.y) < 8:
                            v.pause = rng.uniform(0.6, 2.5)
                            for _ in range(20):
                                tx, ty = v.x + rng.uniform(-260, 260), v.y + rng.uniform(-260, 260)
                                if 80 < tx < W - 80 and 80 < ty < W - 80 and not blocked(tx, ty, 12):
                                    v.tx, v.ty = tx, ty
                                    break
                            if rng.random() < 0.3:
                                v.happy = t
                        else:
                            dx, dy = v.tx - v.x, v.ty - v.y
                            spd = 34 * v.spd_mul
            dl = math.hypot(dx, dy)
            if dl > 1e-6 and spd > 0:
                v.vx, v.vy = dx / dl * spd, dy / dl * spd
            else:
                v.vx = v.vy = 0
        act = [v for v in vs if v.state in ('ok', 'zombie') and v.act == 'walk']
        for a in range(len(act)):
            va = act[a]
            for b in range(a + 1, len(act)):
                vb = act[b]
                if va.state != vb.state:
                    continue
                dx, dy = vb.x - va.x, vb.y - va.y
                d = math.hypot(dx, dy)
                if 1e-6 < d < 20:
                    p = (20 - d) / 2
                    va.x -= dx / d * p; va.y -= dy / d * p
                    vb.x += dx / d * p; vb.y += dy / d * p
        for v in vs:
            if v.state in ('ok', 'zombie'):
                v.x += v.vx * dt
                v.y += v.vy * dt
                sp = math.hypot(v.vx, v.vy)
                v.walk += sp * dt * 0.18
                if sp > 3:
                    target = math.atan2(v.vy, v.vx)
                    da = (target - v.head + math.pi) % (2 * math.pi) - math.pi
                    v.head += da * min(1, dt * 10)
                if v.act == 'walk':
                    push_out(v)
        for k in range(len(houses)):
            shake[k] *= 0.9
        st = {'ok': 0, 'turning': 1, 'zombie': 2, 'hidden': 3}
        frames.append([[round(v.x, 1), round(v.y, 1), st[v.state], round(v.head, 3), round(v.walk, 3),
                        round(math.hypot(v.vx, v.vy), 1)] for v in vs] + [[round(s, 3) for s in shake], list(occ)])
    stat = [dict(act=v.act0 if hasattr(v, 'act0') else None) for v in vs]
    out = dict(houses=houses, doors=doors, trees=trees, fire=FIRE, well=WELL, logpile=LOGPILE, pond=POND,
               field=FIELD, W=W, fps=FPS, nf=NF, pz=pz.i, events=events,
               acts=[s[0] for s in spots], frames=frames,
               t_drop=T_DROP, t_pz=T_PZ_Z, t_rel=T_RELEASE)
    return out


if __name__ == '__main__':
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    d = run(seed)
    for s in [12, 15, 17, 19, 21, 23, 25, 27, 28, 31]:
        fr = d['frames'][min(d['nf'] - 1, int(s * FPS))]
        st = [x[2] for x in fr[:-2]]
        print(s, 'ok', st.count(0), 'turn', st.count(1), 'z', st.count(2), 'hid', st.count(3))
    print('houses', len(d['houses']), 'trees', len(d['trees']))
    if len(sys.argv) > 2:
        json.dump(d, open('sim.json', 'w'), separators=(',', ':'))
