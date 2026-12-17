"""Mechanisms + real ball-to-ball pile-ups. 1080x1920, 30 fps, 10 s, silent.  python mech2.py <name> [still_t]"""
import sys, math, ctypes
import numpy as np, cv2
from PIL import Image
import mech as M
from mech import *   # helpers: metal, paste, newmask, m_poly..., seg_collide, poly_collide, text, black, F_T, F_C, F_S

_lib = ctypes.CDLL("/home/claude/sim/libpile.so")
_lib.resolve.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_double, ctypes.c_double, ctypes.c_int]

def ramp(t, t0=1.4, t1=9.6, k=2.2):
    return float(np.clip((t - t0) / (t1 - t0), 0, 1) ** k)

_SPR = {}
def sprite(col, r):
    k = (col, r)
    if k in _SPR: return _SPR[k]
    n = 2 * r + 3; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); cx = cy = r + 1
    d = np.hypot(xx - cx, yy - cy); a = np.clip(r + 0.6 - d, 0, 1)
    nx = (xx - cx) / r; ny = (yy - cy) / r; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    lam = np.clip(-0.45 * nx - 0.55 * ny + 0.7 * nz, 0, 1)
    spec = np.clip(-0.45 * nx - 0.55 * ny + 0.7 * nz, 0, 1) ** 28
    rgb = np.array(col, np.float32)[None, None, :] * (0.45 + 0.7 * lam[..., None]) + 255 * 0.55 * spec[..., None]
    out = (np.clip(rgb, 0, 255).astype(np.uint8), (a * 255).astype(np.uint8)); _SPR[k] = out; return out

class B2(M.Balls):
    def __init__(self, r, n0, speed, grav, palette, cap, seed, cd=0.25, e=0.25, outline=False, t0=1.4, k=2.2):
        M.BR = r
        super().__init__(n0, speed, grav, palette, cap=cap, seed=seed, cd=cd)
        self.rad = r; self.e = e; self.outline = outline; self.t0 = t0; self.k = k; self.full_cap = cap
        self.t = 0.0
    def set_t(self, t): self.t = t
    def spawn(self, hit):
        allowed = max(1, int(self.full_cap * ramp(self.t, self.t0, 9.6, self.k)))
        self.cap = allowed
        n0 = len(self.P)
        super().spawn(hit)
        g = self.gen_color()
        if g is not None and len(self.P) > n0: self.C[n0:] = g
    def collide(self, passes=2):
        if len(self.P) < 2: return
        self.P = np.ascontiguousarray(self.P, dtype=np.float64); self.V = np.ascontiguousarray(self.V, dtype=np.float64)
        _lib.resolve(self.P.ctypes.data, self.V.ctypes.data, len(self.P), float(self.rad), float(self.e), passes)
    def pinch(self, hm, hs, dt, win=0.06):
        n = len(self.P)
        if not hasattr(self, 'TS'): self.TS = np.full(n, 9.0); self.TM = np.full(n, 9.0); self.ev = []
        if len(self.TS) < n:
            pad = n - len(self.TS); self.TS = np.concatenate([self.TS, np.full(pad, 9.0)]); self.TM = np.concatenate([self.TM, np.full(pad, 9.0)])
        self.TS += dt; self.TM += dt; self.TS[hs] = 0; self.TM[hm] = 0
        cr = (self.TS < win) & (self.TM < win) & (self.CD <= 0)
        for k in np.where(cr)[0][:40]: self.ev.append((self.P[k].copy(), self.t))
        self.TS[cr] = 9.0; self.TM[cr] = 9.0
        return cr
    def gen_color(self):
        return int(self.t / self.gen_len) % len(self.palette) if getattr(self, 'gen_len', 0) else None
    def draw(self, fr):
        pal = self.palette; r = self.rad; Hh, Ww = fr.shape[:2]
        if hasattr(self, 'ev'):
            self.ev = [e for e in self.ev if self.t - e[1] < 0.25]
            for (p, t0) in self.ev:
                a = (self.t - t0) / 0.25
                cv2.circle(fr, (int(p[0]), int(p[1])), int(r * (1.5 + 4 * a)), (255, 255, 255), max(1, int(4 * (1 - a))), cv2.LINE_AA)
        for k in range(len(self.P)):
            x = int(self.P[k, 0]) - r - 1; y = int(self.P[k, 1]) - r - 1; n = 2 * r + 3
            if x < 0 or y < 0 or x + n > Ww or y + n > Hh: continue
            rgb, al = sprite(tuple(pal[self.C[k]]), r)
            roi = fr[y:y + n, x:x + n]
            m = al > 0
            if r <= 6 and not self.outline:
                roi[m] = rgb[m]
            else:
                a = (al[..., None].astype(np.uint16)); roi[:] = ((roi.astype(np.uint16) * (255 - a) + rgb.astype(np.uint16) * a) // 255).astype(np.uint8)

def cap_speed(B, lim):
    sp = np.hypot(B.V[:, 0], B.V[:, 1]); f = sp > lim
    if f.any(): B.V[f] *= (lim / sp[f])[:, None]

# ============================================================== 1. saw wedge (mod_lab1)
def c_saw():
    pal = [(235, 60, 60), (70, 200, 80)]
    B = B2(11, 1, 380, 900, pal, cap=380, seed=8, cd=0.35, outline=True, t0=1.6, k=1.8)
    PIV = np.array([CX, CY + R - 78.0]); LW = 400.0
    def ang(t): return math.radians(-90 + 62 * math.sin(t * 1.5))
    def wedge(a):
        h = math.radians(15)
        tipA = PIV + LW * np.array([math.cos(a - h), math.sin(a - h)])
        tipB = PIV + LW * np.array([math.cos(a + h), math.sin(a + h)])
        return [tuple(PIV), tuple(tipB), tuple(tipA)]
    def rw(theta): return np.where(np.sin(theta) > 0.15, R - 38.0, R)
    def step(i, t):
        for s in range(SUB):
            tt = t + s * DT; B.set_t(tt)
            a = ang(tt); om = math.radians(62 * 1.5 * math.cos(tt * 1.5))
            B.V[:, 1] += B.grav * DT
            B.P += B.V * DT; B.CD = np.maximum(B.CD - DT, 0)
            B.collide()
            hit = B.wall(rw)
            hit |= poly_collide(B.P, B.V, PIV, wedge(a), om)
            B.collide(1)
            B.spawn(hit); cap_speed(B, 1100)
        fr = black()
        cv2.circle(fr, (CX, CY), R + 3, (235, 235, 235), 4, cv2.LINE_AA)
        B.draw(fr)
        a = ang(t); mk = newmask(); w = wedge(a)
        m_poly(mk, w); m_circle(mk, tuple(PIV), 44)
        for (p0, p1, sgn) in ((w[0], w[1], 1), (w[0], w[2], -1)):
            p0 = np.array(p0); p1 = np.array(p1); e = p1 - p0; ln = np.hypot(*e); u = e / ln; nrm = np.array([-u[1], u[0]]) * (-sgn)
            for k in range(1, int(ln // 26)):
                c = p0 + u * k * 26
                m_poly(mk, [c - u * 11, c + u * 11, c + nrm * 22])
        for k in range(46):
            th = math.radians(8 + k * (164 / 45))
            c = np.array([CX + (R - 4) * math.cos(th), CY + (R - 4) * math.sin(th)])
            c2 = np.array([CX + (R - 38) * math.cos(th), CY + (R - 38) * math.sin(th)])
            tg = np.array([-math.sin(th), math.cos(th)])
            m_poly(mk, [c + tg * 11, c - tg * 11, c2])
        cv2.ellipse(mk, P((CX, CY)), (int((R - 5) * 8), int((R - 5) * 8)), 0, 8, 172, 255, 14, cv2.LINE_AA, 3)
        rgb, al = metal(mk); paste(fr, rgb, al)
        n = len(B.P); pct = min(100, int(100 * n / 330))
        # overlay like the reference: balls + % full sit at the bottom of the circle
        im = Image.fromarray(fr); d = M.ImageDraw.Draw(im)
        def put(tx, f, y, col):
            w_ = d.textlength(tx, font=f); d.text(((M.W - w_) / 2 + 3, y + 3), tx, font=f, fill=(0, 0, 0)); d.text(((M.W - w_) / 2, y), tx, font=f, fill=col)
        put("WAIT FOR THE END!", M.F_T, 150, (255, 255, 255))
        put("THIS SAW GETS MORE DANGEROUS", M.F_S, 220, (255, 255, 255))
        put(f"{n} BALLS", M.F_C2 if hasattr(M, 'F_C2') else M.F_T, 1450, (255, 255, 255))
        put(f"{pct}% FULL", M.F_T, 1540, (255, 215, 60))
        return np.array(im)
    return step

# ============================================================== 2. two pie wedges (clipperke)
def c_pie():
    pal = [(255, 90, 90), (255, 200, 80), (90, 200, 255), (160, 230, 120), (255, 140, 200), (200, 160, 255)]
    B = B2(8, 40, 420, 1300, pal, cap=1700, seed=12, cd=0.10, e=0.3, t0=0.3, k=1.3); B.gen_len = 1.4
    PIV = np.array([float(CX), float(CY)]); LW = R + 26.0
    def wedge(a, h):
        p1 = PIV + LW * np.array([math.cos(a - h), math.sin(a - h)]); p2 = PIV + LW * np.array([math.cos(a + h), math.sin(a + h)])
        return [tuple(PIV), tuple(p1), tuple(p2)]
    def swing(t): return math.radians(90 + 78 * math.sin(t * 2.1))
    HH = math.radians(9)
    def step(i, t):
        for s in range(SUB):
            tt = t + s * DT; B.set_t(tt); om = math.radians(78 * 2.1 * math.cos(tt * 2.1))
            B.V[:, 1] += B.grav * DT
            B.P += B.V * DT; B.CD = np.maximum(B.CD - DT, 0)
            B.collide()
            hw = B.wall()
            near = np.hypot(*(B.P - PIV).T) > R - 2 * B.rad - 8
            hm = poly_collide(B.P, B.V, PIV, wedge(swing(tt), HH), om)
            B.collide(1)
            cr = B.pinch(hm & near, hw | near, DT, 0.12); B.spawn(cr); cap_speed(B, 1000)
        fr = black(); fr[:] = (12, 12, 18)
        B.draw(fr)
        tmk = newmask()
        cv2.ellipse(tmk, P((CX, CY)), (int((R + 4) * 8), int((R + 4) * 8)), 0, 0, 360, 255, 24, cv2.LINE_AA, 3)
        rgb2, al2 = metal(tmk, tint=(0.50, 0.54, 0.70), base=0.40); paste(fr, rgb2, al2)
        mk = newmask(); m_poly(mk, wedge(swing(t), HH)); dk = newmask(); m_circle(dk, (CX, CY), R - 2); mk = cv2.bitwise_and(mk, dk); m_circle(mk, tuple(PIV), 40)
        rgb, al = metal(mk, tint=(0.70, 0.74, 0.96), base=0.62); paste(fr, rgb, al)
        w = wedge(swing(t), HH); a_ = np.array(w[0]); b_ = (np.array(w[1]) + np.array(w[2])) / 2; u = b_ - a_; ln = np.hypot(*u); u /= ln; nn = np.array([-u[1], u[0]])
        for k in range(1, 7):
            c = a_ + u * k * (ln / 7)
            cv2.line(fr, (int(c[0] - nn[0] * 14), int(c[1] - nn[1] * 14)), (int(c[0] + nn[0] * 14), int(c[1] + nn[1] * 14)), (90, 98, 140), 3, cv2.LINE_AA)
        gc = pal[B.gen_color()]
        return M.counter(fr, len(B.P), gc, ("WILL IT OVERFLOW?", "BALLS SPLIT WHEN CRUSHED"), gc)
    return step

# ============================================================== 3. gears (orbixplay0)
def c_gears():
    pal = [(255, 140, 160), (140, 220, 255), (170, 255, 170), (255, 230, 130), (200, 160, 255), (255, 255, 255)]
    B = B2(7, 40, 300, 1500, pal, cap=2400, seed=21, cd=0.10, e=0.25, t0=0.3, k=1.4); B.gen_len = 1.5
    NG = 16; NR = 64; RR = R - 8.0; RG = RR * NG / NR; TH = 22.0; PH = 0.9
    def gc(t):
        ph = PH * t; return np.array([CX, CY]) + (RR - RG) * np.array([math.cos(ph - 2.6), math.sin(ph - 2.6)]), ph
    def spin(ph): return -(NR / NG - 1) * ph * -1 + 0.0
    def rg(theta, sp): return RG + TH * 0.5 * np.clip(2.2 * np.cos(NG * (theta - sp)), -1, 1)
    def rr(theta): return RR + 8 - TH * 0.5 * np.clip(2.2 * np.cos(NR * theta), -1, 1)
    def step(i, t):
        for s_ in range(SUB):
            tt = t + s_ * DT; B.set_t(tt); G, ph = gc(tt); sp = spin(ph)
            vG = (RR - RG) * PH * np.array([-math.sin(ph - 2.6), math.cos(ph - 2.6)]); om_g = (NR / NG - 1) * PH
            B.V[:, 1] += B.grav * DT
            B.P += B.V * DT; B.CD = np.maximum(B.CD - DT, 0)
            B.collide()
            hit = B.wall(rr)
            d = B.P - G; dist = np.hypot(d[:, 0], d[:, 1]) + 1e-9; th = np.arctan2(d[:, 1], d[:, 0])
            lim = rg(th, sp) + B.rad; h2 = dist < lim
            if h2.any():
                n = d[h2] / dist[h2, None]; q = G + n * lim[h2, None]
                vs = vG + om_g * np.stack([-(q[:, 1] - G[1]), q[:, 0] - G[0]], 1)
                vr = B.V[h2] - vs; vn = (vr * n).sum(1); m = vn < 0
                vr[m] -= 2 * vn[m][:, None] * n[m]; B.V[h2] = vr + vs; B.P[h2] = q + n * 0.5
            B.collide(1); cr = B.pinch(h2, hit, DT, 0.15); B.spawn(cr); cap_speed(B, 1100)
        fr = black()
        B.draw(fr)
        G, ph = gc(t); sp = spin(ph)
        mk = newmask(); m_circle(mk, tuple(G), RG - 2)
        for k in range(NG):
            th = sp + k * 2 * math.pi / NG; tg = np.array([-math.sin(th), math.cos(th)]); u = np.array([math.cos(th), math.sin(th)])
            c = G + u * (RG - 4)
            m_poly(mk, [c - tg * 14, c + tg * 14, c + u * (TH + 2) + tg * 8, c + u * (TH + 2) - tg * 8])
        mk2 = newmask()
        cv2.ellipse(mk2, P((CX, CY)), (int((R + 22) * 8), int((R + 22) * 8)), 0, 0, 360, 255, 56, cv2.LINE_AA, 3)
        for k in range(NR):
            th = k * 2 * math.pi / NR; tg = np.array([-math.sin(th), math.cos(th)]); u = np.array([math.cos(th), math.sin(th)])
            c = np.array([CX, CY]) + u * (R - 2)
            m_poly(mk2, [c - tg * 10, c + tg * 10, c - u * (TH + 4) + tg * 6, c - u * (TH + 4) - tg * 6])
        rgb2, al2 = metal(mk2); paste(fr, rgb2, al2)
        rgb, al = metal(mk, tint=(0.97, 0.97, 0.99)); paste(fr, rgb, al)
        cv2.circle(fr, (int(G[0]), int(G[1])), 40, (60, 62, 70), -1, cv2.LINE_AA)
        cv2.circle(fr, (int(G[0]), int(G[1])), 22, (170, 174, 184), -1, cv2.LINE_AA)
        gcol = pal[B.gen_color()]
        return M.counter(fr, len(B.P), gcol, ("BALLS MULTIPLY", "WHEN THE GEARS CRUSH THEM"), gcol)
    return step

# ============================================================== 4. steel heads (lapataaaate)
def c_hammers():
    pal = [(255, 60, 200), (255, 215, 60), (255, 120, 40), (90, 230, 90), (70, 210, 240), (170, 100, 255)]
    B = B2(8, 14, 520, 0, pal, cap=2300, seed=4, cd=0.08, e=0.2, t0=0.3, k=1.3); B.gen_len = 1.6
    st = {"a": 0.3}; om = math.radians(95); ARM = 372.0; HW = 78.0
    def step(i, t):
        for s in range(SUB):
            B.set_t(t + s * DT); st["a"] += om * DT
            B.P += B.V * DT; B.CD = np.maximum(B.CD - DT, 0)
            B.collide()
            hw = B.wall(); hm = np.zeros(len(B.P), bool)
            for k in range(3):
                th = st["a"] + k * 2 * math.pi / 3
                u = np.array([math.cos(th), math.sin(th)]); v = np.array([-u[1], u[0]]); tip = np.array([CX, CY]) + u * ARM
                hm |= seg_collide(B.P, B.V, (CX, CY), (CX, CY), tip, 20, om)
                hm |= seg_collide(B.P, B.V, (CX, CY), tip - v * HW, tip + v * HW, 34, om)
            B.collide(1)
            cr = B.pinch(hm, hw | (np.hypot(*(B.P - [CX, CY]).T) > R - 2 * B.rad - 4), DT, 0.12)
            B.spawn(cr); B.norm()
        fr = black()
        cv2.circle(fr, (CX, CY), R + 3, (235, 235, 235), 4, cv2.LINE_AA)
        B.draw(fr)
        mk = newmask()
        for k in range(3):
            th = st["a"] + k * 2 * math.pi / 3
            u = np.array([math.cos(th), math.sin(th)]); v = np.array([-u[1], u[0]]); tip = np.array([CX, CY]) + u * ARM
            m_capsule(mk, (CX, CY), tip, 20)
            m_poly(mk, [tip - v * (HW + 20) + u * 8, tip + v * (HW + 20) + u * 8, tip + v * (HW - 4) + u * 50, tip - v * (HW - 4) + u * 50])
            m_poly(mk, [tip - v * (HW + 20) + u * 8, tip - v * (HW - 8) - u * 30, tip + v * (HW - 8) - u * 30, tip + v * (HW + 20) + u * 8])
        m_circle(mk, (CX, CY), 52)
        rgb, al = metal(mk); paste(fr, rgb, al)
        cv2.circle(fr, (CX, CY), 20, (70, 72, 82), -1, cv2.LINE_AA); cv2.circle(fr, (CX - 4, CY - 4), 8, (200, 205, 215), -1, cv2.LINE_AA)
        gc = pal[B.gen_color()]
        return M.counter(fr, len(B.P), gc, ("BALLS MULTIPLY WHEN CRUSHED", "AGAINST THE WALL"), gc)
    return step

# ============================================================== 5. neon arcs (test32940)
def c_arcs():
    pal = [(255, 60, 200), (60, 255, 220), (255, 230, 60), (140, 120, 255), (120, 255, 90)]
    B = B2(7, 1, 480, 0, pal, cap=700, seed=33, cd=0.25, e=0.2, t0=1.3, k=2.2)
    arcs = [(120.0, math.radians(110), math.radians(70), pal[0]), (210.0, math.radians(120), math.radians(-52), pal[1]), (300.0, math.radians(130), math.radians(38), pal[2])]
    TK = 11.0
    def step(i, t):
        for s in range(SUB):
            tt = t + s * DT; B.set_t(tt)
            B.P += B.V * DT; B.CD = np.maximum(B.CD - DT, 0)
            B.collide()
            hit = B.wall()
            d = B.P - [CX, CY]; dist = np.hypot(d[:, 0], d[:, 1]) + 1e-9; th = np.arctan2(d[:, 1], d[:, 0])
            for ra, span, om, col in arcs:
                a0 = om * tt; rel = (th - a0) % (2 * math.pi)
                h = (rel < span) & (np.abs(dist - ra) < TK + M.BR)
                if h.any():
                    n = d[h] / dist[h, None]; side = np.sign(dist[h] - ra); side[side == 0] = 1; nn = n * side[:, None]
                    q = np.array([CX, CY]) + n * ra
                    vs = om * np.stack([-(q[:, 1] - CY), q[:, 0] - CX], 1)
                    vr = B.V[h] - vs; vn = (vr * nn).sum(1); m = vn < 0
                    vr[m] -= 2 * vn[m][:, None] * nn[m]; B.V[h] = vr + vs; B.P[h] = q + nn * (TK + M.BR + 0.5); hit |= h
            B.collide(1)
            B.spawn(hit); B.norm()
        fr = black()
        cv2.circle(fr, (CX, CY), R + 3, (235, 235, 235), 3, cv2.LINE_AA)
        B.draw(fr)
        lay = np.zeros_like(fr)
        for ra, span, om, col in arcs:
            a0 = math.degrees(om * t)
            cv2.ellipse(lay, (CX, CY), (int(ra), int(ra)), 0, a0, a0 + math.degrees(span), col, int(TK * 2), cv2.LINE_AA)
        small = cv2.GaussianBlur(cv2.resize(lay, (M.W // 4, M.H // 4)), (0, 0), 6)
        fr = cv2.addWeighted(fr, 1, cv2.resize(small, (M.W, M.H)), 0.9, 0)
        m_ = lay.sum(2) > 0; fr[m_] = lay[m_]
        mk = newmask(); m_circle(mk, (CX, CY), 38)
        for k in range(10):
            th = t * 1.3 + k * math.pi / 5; tg = np.array([-math.sin(th), math.cos(th)]); u = np.array([math.cos(th), math.sin(th)])
            c = np.array([CX, CY]) + u * 38
            m_poly(mk, [c - tg * 8, c + tg * 8, c + u * 16 + tg * 4, c + u * 16 - tg * 4])
        rgb, al = metal(mk); paste(fr, rgb, al)
        return M.counter(fr, len(B.P), (60, 255, 220), ("NEW COLORS PUSH", "THE OLD ONES OUT"), (60, 255, 220))
    return step

CL2 = {"saw": c_saw, "pie": c_pie, "gears": c_gears, "hammers": c_hammers, "arcs": c_arcs}

if __name__ == "__main__":
    name = sys.argv[1]; fn = CL2[name]()
    if len(sys.argv) > 2:
        want = int(float(sys.argv[2]) * M.FPS)
        for i in range(want + 1): fr = fn(i, i / M.FPS)
        Image.fromarray(fr).save(f"/home/claude/sim/n_{name}.png"); print("still", name)
    else:
        M.encode(fn, f"/home/claude/sim/n_{name}.mp4"); print("wrote", name)
