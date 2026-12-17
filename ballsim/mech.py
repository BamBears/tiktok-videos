"""Steel-mechanism ball sims, 1080x1920, 30 fps, 10 s, silent. python mech.py <name> [still_t]"""
import sys, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 10.0
CX, CY, R = 540, 940, 440
PAD = 60
S = 2 * R + 2 * PAD
OX, OY = CX - R - PAD, CY - R - PAD
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_T = ImageFont.truetype(FONT, 50)
F_C = ImageFont.truetype(FONT, 150)
F_S = ImageFont.truetype(FONT, 46)
SUB = 4
DT = 1.0 / FPS / SUB
BR = 5

# ---------- metal shading
_yy, _xx = np.mgrid[0:S, 0:S].astype(np.float32)
_L = np.array([-0.62, -0.78], np.float32)
_grad = ((_xx - S / 2) * _L[0] + (_yy - S / 2) * _L[1]) / S
_rn = np.random.default_rng(1).standard_normal((S, S)).astype(np.float32)
_streak = cv2.GaussianBlur(_rn, (0, 0), sigmaX=0.6, sigmaY=14)
_streak = _streak / (np.abs(_streak).max() + 1e-6)

def metal(mask, tint=(0.95, 0.97, 1.0), base=0.60):
    m = (mask > 127).astype(np.uint8)
    dist = cv2.distanceTransform(m, cv2.DIST_L2, 3)
    bev = np.clip(dist / 11.0, 0, 1)
    blur = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 3.0)
    gy, gx = np.gradient(blur)
    mag = np.sqrt(gx * gx + gy * gy) + 1e-6
    face = ((-gx / mag) * _L[0] + (-gy / mag) * _L[1])
    rim = (1 - bev) * face
    shade = base + 0.28 * _grad + 0.07 * _streak + 0.55 * rim * (1 - bev) - 0.10 * (1 - bev) + 0.08 * bev
    g = np.clip(shade, 0, 1)
    rgb = np.stack([g * tint[0], g * tint[1], g * tint[2]], -1) * 255
    return rgb.astype(np.uint8), (mask.astype(np.float32) / 255)

def paste(fr, rgb, alpha):
    reg = fr[OY:OY + S, OX:OX + S]
    a = alpha[..., None]
    reg[:] = (reg * (1 - a) + rgb * a).astype(np.uint8)

# ---------- mask helpers (coords in full-frame px)
def newmask():
    return np.zeros((S, S), np.uint8)
def P(pt):
    return (int(round((pt[0] - OX) * 8)), int(round((pt[1] - OY) * 8)))
def m_poly(mask, pts):
    cv2.fillPoly(mask, [np.array([P(p) for p in pts], np.int32)], 255, cv2.LINE_AA, 3)
def m_circle(mask, c, r):
    cv2.circle(mask, P(c), int(r * 8), 255, -1, cv2.LINE_AA, 3)
def m_capsule(mask, a, b, r):
    cv2.line(mask, P(a), P(b), 255, max(1, int(2 * r)), cv2.LINE_AA, 3)
    m_circle(mask, a, r); m_circle(mask, b, r)

# ---------- text
def text(fr, lines):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    for t, f, y, col in lines:
        w = d.textlength(t, font=f)
        d.text(((W - w) / 2 + 3, y + 4), t, font=f, fill=(0, 0, 0))
        d.text(((W - w) / 2, y), t, font=f, fill=col)
    return np.array(im)

# ---------- collisions
def seg_collide(Pp, V, pivot, A, B, rad, om):
    A = np.asarray(A, float); B = np.asarray(B, float)
    ab = B - A; L2 = ab @ ab
    t = np.clip(((Pp - A) @ ab) / L2, 0, 1)
    q = A + t[:, None] * ab
    d = Pp - q; dist = np.hypot(d[:, 0], d[:, 1]) + 1e-9
    hit = dist < BR + rad
    if hit.any():
        n = d[hit] / dist[hit, None]
        qh = q[hit]
        vs = om * np.stack([-(qh[:, 1] - pivot[1]), qh[:, 0] - pivot[0]], 1)
        vr = V[hit] - vs
        vn = (vr * n).sum(1)
        m = vn < 0
        vr[m] -= 2 * vn[m][:, None] * n[m]
        V[hit] = vr + vs
        Pp[hit] = qh + n * (BR + rad + 0.5)
    return hit

def poly_collide(Pp, V, pivot, pts, om):
    """convex polygon, pts CCW in screen coords (y down => use outward normal test)."""
    n_e = len(pts)
    best_d = np.full(len(Pp), -1e9); best_n = np.zeros((len(Pp), 2)); best_q = np.zeros((len(Pp), 2))
    for k in range(n_e):
        a = np.array(pts[k], float); b = np.array(pts[(k + 1) % n_e], float)
        e = b - a; ln = np.hypot(*e)
        nrm = np.array([e[1], -e[0]]) / ln
        sd = (Pp - a) @ nrm
        better = sd > best_d
        best_d = np.where(better, sd, best_d)
        best_n[better] = nrm; best_q[better] = Pp[better] - sd[better, None] * nrm
    hit = best_d < BR
    if hit.any():
        n = best_n[hit]; q = best_q[hit]
        vs = om * np.stack([-(q[:, 1] - pivot[1]), q[:, 0] - pivot[0]], 1)
        vr = V[hit] - vs
        vn = (vr * n).sum(1)
        m = vn < 0
        vr[m] -= 2 * vn[m][:, None] * n[m]
        V[hit] = vr + vs
        Pp[hit] = q + n * (BR + 0.5)
    return hit

class Balls:
    def __init__(self, n0, speed, grav, palette, cap=2000, seed=1, cd=0.1, wall_split=True):
        self.r = np.random.default_rng(seed)
        ang = self.r.uniform(0, 2 * np.pi, n0)
        rad = self.r.uniform(0.2, 0.7, n0) * R
        self.P = np.stack([CX + rad * np.cos(ang), CY + rad * np.sin(ang)], 1)
        a2 = self.r.uniform(0, 2 * np.pi, n0)
        self.V = np.stack([np.cos(a2), np.sin(a2)], 1) * speed
        self.C = self.r.integers(0, len(palette), n0)
        self.CD = np.zeros(n0)
        self.palette = palette; self.cap = cap; self.speed = speed; self.grav = grav; self.cd = cd
    def spawn(self, hit):
        idx = np.where(hit & (self.CD <= 0))[0]
        self.CD[hit] = np.maximum(self.CD[hit], 0)
        if len(idx) == 0 or len(self.P) >= self.cap: return
        idx = idx[: self.cap - len(self.P)]
        a = self.r.uniform(0, 2 * np.pi, len(idx))
        newV = np.stack([np.cos(a), np.sin(a)], 1) * self.speed
        col = self.C[idx].copy()
        mut = self.r.random(len(idx)) < 0.08
        col[mut] = self.r.integers(0, len(self.palette), mut.sum())
        self.P = np.vstack([self.P, self.P[idx]]); self.V = np.vstack([self.V, newV])
        self.C = np.concatenate([self.C, col])
        self.CD = np.concatenate([self.CD, np.full(len(idx), self.cd)])
        self.CD[idx] = self.cd
    def wall(self, rw_fn=None):
        d = self.P - [CX, CY]; dist = np.hypot(d[:, 0], d[:, 1]) + 1e-9
        rw = R if rw_fn is None else rw_fn(np.arctan2(d[:, 1], d[:, 0]))
        hit = dist + BR > rw
        if hit.any():
            n = d[hit] / dist[hit, None]
            vn = (self.V[hit] * n).sum(1)
            m = vn > 0
            v = self.V[hit]; v[m] -= 2 * vn[m][:, None] * n[m]; self.V[hit] = v
            rwh = rw[hit] if isinstance(rw, np.ndarray) else rw
            self.P[hit] = np.array([CX, CY]) + n * (np.asarray(rwh).reshape(-1, 1) - BR - 0.5)
        return hit
    def norm(self):
        sp = np.hypot(self.V[:, 0], self.V[:, 1]) + 1e-9
        if self.grav == 0:
            f = np.clip(sp, self.speed * 0.9, self.speed * 1.6) / sp
            self.V *= f[:, None]
    def draw(self, fr):
        pal = self.palette
        for k in range(len(self.P)):
            cv2.circle(fr, (int(self.P[k, 0]), int(self.P[k, 1])), BR, pal[self.C[k]], -1, cv2.LINE_AA)

def black():
    b = np.zeros((H, W, 3), np.uint8); b[:] = (6, 6, 10); return b

def counter(fr, n, col, caption, cap_col=(255, 255, 255), label="BALLS"):
    return text(fr, [(caption[0], F_T, 150, (255, 255, 255)), (caption[1], F_T, 212, cap_col),
                     (f"{n:,}", F_C, 1450, col), (label, F_S, 1625, (230, 230, 230))])

# ================================================================ 1. three steel hammer heads
def m_hammers():
    pal = [(255, 120, 30), (255, 150, 40), (110, 235, 90), (255, 215, 60), (90, 200, 255)]
    B = Balls(2, 560, 0, pal, cap=2200, seed=4, cd=0.22)
    st = {"a": 0.3}
    om = math.radians(105)
    def step(i, t):
        for _ in range(SUB):
            st["a"] += om * DT
            B.P += B.V * DT; B.CD = np.maximum(B.CD - DT, 0)
            hit = B.wall()
            for k in range(3):
                th = st["a"] + k * 2 * math.pi / 3
                u = np.array([math.cos(th), math.sin(th)]); v = np.array([-u[1], u[0]])
                tip = np.array([CX, CY]) + u * 235
                hit |= seg_collide(B.P, B.V, (CX, CY), (CX, CY), tip, 20, om)
                hit |= seg_collide(B.P, B.V, (CX, CY), tip - v * 62, tip + v * 62, 30, om)
            B.spawn(hit); B.norm()
        fr = black()
        cv2.circle(fr, (CX, CY), R + 3, (235, 235, 235), 4, cv2.LINE_AA)
        B.draw(fr)
        mk = newmask()
        for k in range(3):
            th = st["a"] + k * 2 * math.pi / 3
            u = np.array([math.cos(th), math.sin(th)]); v = np.array([-u[1], u[0]])
            tip = np.array([CX, CY]) + u * 235
            m_capsule(mk, (CX, CY), tip, 20)
            m_poly(mk, [tip - v * 78 + u * 10, tip + v * 78 + u * 10, tip + v * 52 + u * 52, tip - v * 52 + u * 52])
            m_poly(mk, [tip - v * 78 + u * 10, tip - v * 56 - u * 36, tip + v * 56 - u * 36, tip + v * 78 + u * 10])
        m_circle(mk, (CX, CY), 52)
        rgb, al = metal(mk)
        paste(fr, rgb, al)
        for k in range(3):
            th = st["a"] + k * 2 * math.pi / 3
            u = np.array([math.cos(th), math.sin(th)]); v = np.array([-u[1], u[0]])
            tip = np.array([CX, CY]) + u * 235
            for s_ in (-52, -26, 26, 52):
                c = tip + v * s_ - u * 8
                cv2.circle(fr, (int(c[0]), int(c[1])), 4, (60, 62, 70), -1, cv2.LINE_AA)
        cv2.circle(fr, (CX, CY), 20, (70, 72, 82), -1, cv2.LINE_AA)
        cv2.circle(fr, (CX - 4, CY - 4), 8, (200, 205, 215), -1, cv2.LINE_AA)
        return counter(fr, len(B.P), (255, 130, 40), ("THREE STEEL HEADS", "EVERY HIT SPLITS THE BALL"), (255, 170, 70))
    return step

# ================================================================ 2. saw wedge + saw floor
def m_saw():
    pal = [(255, 215, 60), (255, 150, 40), (255, 90, 90), (200, 255, 120), (140, 200, 255)]
    B = Balls(2, 430, 900, pal, cap=2000, seed=8, cd=0.25)
    PIV = np.array([CX, CY + R - 78.0]); LW = 400.0
    st = {}
    def ang(t): return math.radians(-90 + 62 * math.sin(t * 1.5))
    def wedge(a):
        h = math.radians(15)
        tipA = PIV + LW * np.array([math.cos(a - h), math.sin(a - h)])
        tipB = PIV + LW * np.array([math.cos(a + h), math.sin(a + h)])
        return [tuple(PIV), tuple(tipB), tuple(tipA)]
    def rw(theta): return np.where(np.sin(theta) > 0.15, R - 38.0, R)
    def step(i, t):
        for s in range(SUB):
            tt = t + s * DT
            a = ang(tt); om = math.radians(62 * 1.5 * math.cos(tt * 1.5))
            B.V[:, 1] += B.grav * DT
            B.P += B.V * DT; B.CD = np.maximum(B.CD - DT, 0)
            hit = B.wall(rw)
            hit |= poly_collide(B.P, B.V, PIV, wedge(a), om)
            B.spawn(hit)
            sp = np.hypot(B.V[:, 0], B.V[:, 1]); fast = sp > 1100; B.V[fast] *= (1100 / sp[fast])[:, None]
        fr = black()
        cv2.circle(fr, (CX, CY), R + 3, (235, 235, 235), 4, cv2.LINE_AA)
        B.draw(fr)
        a = ang(t)
        mk = newmask()
        w = wedge(a)
        m_poly(mk, w)
        m_circle(mk, tuple(PIV), 44)
        # teeth along both wedge edges
        for (p0, p1, sgn) in ((w[0], w[1], 1), (w[0], w[2], -1)):
            p0 = np.array(p0); p1 = np.array(p1); e = p1 - p0; ln = np.hypot(*e); u = e / ln; nrm = np.array([-u[1], u[0]]) * (-sgn)
            for k in range(1, int(ln // 26)):
                c = p0 + u * k * 26
                m_poly(mk, [c - u * 11, c + u * 11, c + nrm * 22])
        # floor band with teeth (lower arc)
        for k in range(46):
            th = math.radians(8 + k * (164 / 45))
            c = np.array([CX + (R - 4) * math.cos(th), CY + (R - 4) * math.sin(th)])
            c2 = np.array([CX + (R - 38) * math.cos(th), CY + (R - 38) * math.sin(th)])
            tg = np.array([-math.sin(th), math.cos(th)])
            m_poly(mk, [c + tg * 11, c - tg * 11, c2])
        cv2.ellipse(mk, P((CX, CY)), (int((R - 5) * 8), int((R - 5) * 8)), 0, 8, 172, 255, 14, cv2.LINE_AA, 3)
        rgb, al = metal(mk)
        paste(fr, rgb, al)
        pct = min(100, int(len(B.P) / 20))
        return counter(fr, len(B.P), (255, 215, 60), ("THIS SAW GETS MORE", "DANGEROUS EVERY SECOND"), (255, 215, 60), label=f"{pct}% FULL")
    return step

# ================================================================ 3. two pie wedges (geiger)
def m_pie():
    pal = [(255, 70, 70), (255, 120, 120), (110, 190, 255), (255, 255, 255), (255, 200, 90)]
    B = Balls(2, 520, 700, pal, cap=1800, seed=12, cd=0.25)
    PIV = np.array([CX, CY + R - 58.0]); LW = 420.0
    def wedges(t):
        a = math.radians(24 + 20 * (0.5 + 0.5 * math.sin(t * 1.7)))
        da = math.radians(20 * 0.5 * 1.7 * math.cos(t * 1.7))
        res = []
        for sgn in (-1, 1):
            base = math.radians(-90) + sgn * a
            h = math.radians(21)
            p1 = PIV + LW * np.array([math.cos(base - h), math.sin(base - h)])
            p2 = PIV + LW * np.array([math.cos(base + h), math.sin(base + h)])
            res.append(([tuple(PIV), tuple(p2), tuple(p1)], sgn * da))
        return res
    def step(i, t):
        for s in range(SUB):
            tt = t + s * DT
            B.V[:, 1] += B.grav * DT
            B.P += B.V * DT; B.CD = np.maximum(B.CD - DT, 0)
            hit = B.wall()
            for pts, om in wedges(tt):
                hit |= poly_collide(B.P, B.V, PIV, pts, om)
            B.spawn(hit)
            sp = np.hypot(B.V[:, 0], B.V[:, 1]); fast = sp > 1000; B.V[fast] *= (1000 / sp[fast])[:, None]
        fr = black(); fr[:] = (14, 15, 20)
        B.draw(fr)
        mk = newmask()
        for pts, om in wedges(t): m_poly(mk, pts)
        m_circle(mk, tuple(PIV), 40)
        # tick-ring wall
        tmk = newmask()
        cv2.ellipse(tmk, P((CX, CY)), (int((R + 4) * 8), int((R + 4) * 8)), 0, 0, 360, 255, 22, cv2.LINE_AA, 3)
        rgb2, al2 = metal(tmk, tint=(0.52, 0.56, 0.74), base=0.42)
        paste(fr, rgb2, al2)
        for k in range(120):
            th = k * math.pi * 2 / 120
            c1 = (int(CX + (R - 7) * math.cos(th)), int(CY + (R - 7) * math.sin(th)))
            c2 = (int(CX + (R + 15) * math.cos(th)), int(CY + (R + 15) * math.sin(th)))
            cv2.line(fr, c1, c2, (22, 24, 34), 2, cv2.LINE_AA)
        rgb, al = metal(mk, tint=(0.74, 0.78, 1.0), base=0.66)
        paste(fr, rgb, al)
        for pts, om in wedges(t):
            a = np.array(pts[0]); b = (np.array(pts[1]) + np.array(pts[2])) / 2
            u = (b - a); ln = np.hypot(*u); u /= ln; nn = np.array([-u[1], u[0]])
            for k in range(1, 14):
                c = a + u * k * (ln / 14)
                cv2.line(fr, (int(c[0] - nn[0] * 38), int(c[1] - nn[1] * 38)), (int(c[0] + nn[0] * 38), int(c[1] + nn[1] * 38)), (88, 96, 140), 2, cv2.LINE_AA)
        return counter(fr, len(B.P), (255, 90, 90), ("EVERY HIT SPLITS A BALL", "WATCH IT OVERFLOW"), (255, 130, 130))
    return step

# ================================================================ 4. gears
def m_gears():
    pal = [(255, 170, 40), (255, 100, 60), (120, 240, 120), (255, 230, 90), (80, 190, 255)]
    B = Balls(2, 520, 0, pal, cap=2000, seed=21, cd=0.22)
    NG = 14; RG = 150.0; TH = 24.0
    GC = np.array([CX - 150.0, CY + 60.0])
    NR = 58
    om_g = math.radians(60)
    def rg(theta, spin):
        return RG + TH * 0.5 * np.clip(2.2 * np.cos(NG * (theta - spin)), -1, 1)
    def rr(theta, spin):
        return (R - 6) - TH * 0.5 * np.clip(2.2 * np.cos(NR * (theta - spin)), -1, 1)
    def step(i, t):
        for s in range(SUB):
            tt = t + s * DT; spin_g = om_g * tt; spin_r = -om_g * NG / NR * tt
            B.P += B.V * DT; B.CD = np.maximum(B.CD - DT, 0)
            hit = B.wall(lambda th: rr(th, spin_r))
            d = B.P - GC; dist = np.hypot(d[:, 0], d[:, 1]) + 1e-9
            th = np.arctan2(d[:, 1], d[:, 0])
            lim = rg(th, spin_g) + BR
            h2 = dist < lim
            if h2.any():
                n = d[h2] / dist[h2, None]
                q = GC + n * lim[h2, None]
                vs = om_g * np.stack([-(q[:, 1] - GC[1]), q[:, 0] - GC[0]], 1)
                vr = B.V[h2] - vs; vn = (vr * n).sum(1); m = vn < 0
                vr[m] -= 2 * vn[m][:, None] * n[m]; B.V[h2] = vr + vs
                B.P[h2] = q + n * 0.5
            hit |= h2
            B.spawn(hit); B.norm()
        fr = black()
        B.draw(fr)
        spin_g = om_g * t; spin_r = -om_g * NG / NR * t
        mk = newmask()
        # spur gear
        m_circle(mk, tuple(GC), RG - 2)
        for k in range(NG):
            th = spin_g + k * 2 * math.pi / NG; tg = np.array([-math.sin(th), math.cos(th)]); u = np.array([math.cos(th), math.sin(th)])
            c = GC + u * (RG - 4)
            m_poly(mk, [c - tg * 16, c + tg * 16, c + u * (TH + 2) + tg * 9, c + u * (TH + 2) - tg * 9])
        mk2 = newmask()
        cv2.ellipse(mk2, P((CX, CY)), (int((R + 24) * 8), int((R + 24) * 8)), 0, 0, 360, 255, 60, cv2.LINE_AA, 3)
        for k in range(NR):
            th = spin_r + k * 2 * math.pi / NR; tg = np.array([-math.sin(th), math.cos(th)]); u = np.array([math.cos(th), math.sin(th)])
            c = np.array([CX, CY]) + u * (R - 4)
            m_poly(mk2, [c - tg * 11, c + tg * 11, c - u * (TH + 2) + tg * 6, c - u * (TH + 2) - tg * 6])
        rgb2, al2 = metal(mk2)
        paste(fr, rgb2, al2)
        rgb, al = metal(mk, tint=(0.97, 0.97, 0.99))
        paste(fr, rgb, al)
        cv2.circle(fr, (int(GC[0]), int(GC[1])), 44, (50, 52, 60), -1, cv2.LINE_AA)
        cv2.circle(fr, (int(GC[0]), int(GC[1])), 28, (150, 154, 164), -1, cv2.LINE_AA)
        return counter(fr, len(B.P), (255, 170, 40), ("THE GEARS KEEP GRINDING", "THE BALLS KEEP MULTIPLYING"), (255, 190, 70))
    return step

# ================================================================ 5. neon arcs
def m_arcs():
    pal = [(255, 60, 200), (60, 255, 220), (255, 230, 60), (140, 120, 255), (120, 255, 90)]
    B = Balls(2, 480, 0, pal, cap=1500, seed=33, cd=0.22)
    arcs = [(120.0, math.radians(110), math.radians(70), pal[0]), (210.0, math.radians(120), math.radians(-52), pal[1]), (300.0, math.radians(130), math.radians(38), pal[2])]
    TK = 11.0
    def step(i, t):
        for s in range(SUB):
            tt = t + s * DT
            B.P += B.V * DT; B.CD = np.maximum(B.CD - DT, 0)
            hit = B.wall()
            d = B.P - [CX, CY]; dist = np.hypot(d[:, 0], d[:, 1]) + 1e-9; th = np.arctan2(d[:, 1], d[:, 0])
            for ra, span, om, col in arcs:
                a0 = om * tt
                rel = (th - a0) % (2 * math.pi)
                inarc = rel < span
                near = np.abs(dist - ra) < TK + BR
                h = inarc & near
                if h.any():
                    n = d[h] / dist[h, None]
                    side = np.sign(dist[h] - ra); side[side == 0] = 1
                    nn = n * side[:, None]
                    q = np.array([CX, CY]) + n * ra
                    vs = om * np.stack([-(q[:, 1] - CY), q[:, 0] - CX], 1)
                    vr = B.V[h] - vs; vn = (vr * nn).sum(1); m = vn < 0
                    vr[m] -= 2 * vn[m][:, None] * nn[m]; B.V[h] = vr + vs
                    B.P[h] = q + nn * (TK + BR + 0.5)
                    hit |= h
            B.spawn(hit); B.norm()
        fr = black()
        cv2.circle(fr, (CX, CY), R + 3, (235, 235, 235), 3, cv2.LINE_AA)
        B.draw(fr)
        lay = np.zeros_like(fr)
        for ra, span, om, col in arcs:
            a0 = math.degrees(om * t)
            cv2.ellipse(lay, (CX, CY), (int(ra), int(ra)), 0, a0, a0 + math.degrees(span), col, int(TK * 2), cv2.LINE_AA)
        small = cv2.GaussianBlur(cv2.resize(lay, (W // 4, H // 4)), (0, 0), 6)
        fr = cv2.addWeighted(fr, 1, cv2.resize(small, (W, H)), 0.9, 0)
        m_ = lay.sum(2) > 0
        fr[m_] = lay[m_]
        mk = newmask(); m_circle(mk, (CX, CY), 38)
        for k in range(10):
            th = t * 1.3 + k * math.pi / 5; tg = np.array([-math.sin(th), math.cos(th)]); u = np.array([math.cos(th), math.sin(th)])
            c = np.array([CX, CY]) + u * 38
            m_poly(mk, [c - tg * 8, c + tg * 8, c + u * 16 + tg * 4, c + u * 16 - tg * 4])
        rgb, al = metal(mk); paste(fr, rgb, al)
        return counter(fr, len(B.P), (60, 255, 220), ("NEW COLORS PUSH", "THE OLD ONES OUT"), (60, 255, 220))
    return step

CLIPS = {"hammers": m_hammers, "saw": m_saw, "pie": m_pie, "gears": m_gears, "arcs": m_arcs}

def encode(step, path):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", str(DUR), "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "32k", "-shortest", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(np.ascontiguousarray(step(i, i / FPS)).tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    name = sys.argv[1]; fn = CLIPS[name]()
    if len(sys.argv) > 2:
        want = int(float(sys.argv[2]) * FPS)
        for i in range(want + 1):
            fr = fn(i, i / FPS)
        Image.fromarray(fr).save(f"/home/claude/sim/m_{name}.png"); print("still", name)
    else:
        encode(fn, f"/home/claude/sim/m_{name}.mp4"); print("wrote", name)
