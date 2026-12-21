import sys, os, json, math, struct, subprocess, time, ctypes
import numpy as np, cv2, cairocffi as cairo
import tune

W, H, FPS = 1080, 1920, 60
BG = (8, 7, 15)
COL = [(255, 184, 64), (64, 170, 255)]
BOX = [(68, 542, 506, 1641), (572, 542, 1010, 1641)]
STROKE = 6
FONT = "Poppins"
G = 849.0
lib = ctypes.CDLL(os.path.abspath("splat.so"))
lib.splat.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_float,
                      ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int]

def fmt(n): return f"{int(round(n)):,}"
def c01(c, a=1.0): return (c[0]/255, c[1]/255, c[2]/255, a)
def font(cr, size, bold=True):
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(size)
def text(cr, s, x, y, size, color, bold=True, maxw=None):
    font(cr, size, bold)
    w = cr.text_extents(s)[4]
    if maxw and w > maxw: size *= maxw / w; font(cr, size, bold); w = cr.text_extents(s)[4]
    cr.move_to(x - w / 2, y); cr.set_source_rgba(*color); cr.show_text(s)
    return w
def text_w(cr, s, size, bold=True, maxw=None):
    font(cr, size, bold); w = cr.text_extents(s)[4]
    return min(w, maxw) if maxw else w
def surf_from(arr): return cairo.ImageSurface.create_for_data(memoryview(arr.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)

def blur_add(base, layer, sigma, gain):
    small = cv2.resize(layer, (W//4, H//4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), sigma)
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.addWeighted(base, 1.0, big, gain, 0)

class Renderer:
    def __init__(self, cfg):
        global COL
        if 'colors' in cfg: COL = [tuple(c) for c in cfg['colors']]
        self.cfg = cfg; self.NF = cfg["floors"]
        self.key = None; self.static_img = None
        self.shards = [[], []]; self.seenBreak = [-100, -100]
        self.rng = np.random.default_rng(cfg["seed"])
    def fy(self, b, k): return b[1] + k * (b[3] - b[1]) / self.NF
    def thr(self, k): return round(self.cfg["thBase"] * self.cfg["thGrow"] ** (k - 1))

    def static(self, floors):
        key = tuple(floors)
        if key == self.key: return self.static_img
        NF = self.NF
        a = np.zeros((H, W, 4), np.uint8); a[:] = (BG[2], BG[1], BG[0], 255)
        # glow layer: box borders, faint floor lines, strong glow on the live floor
        g = np.zeros((H, W, 4), np.uint8); s = surf_from(g); cr = cairo.Context(s)
        for i, b in enumerate(BOX):
            x0, y0, x1, y1 = b
            fl = floors[i]
            cr.set_source_rgba(*c01(COL[i])); cr.set_line_width(STROKE * 2.4)
            if fl > NF: cr.move_to(x0, H); cr.line_to(x0, y0); cr.line_to(x1, y0); cr.line_to(x1, H); cr.stroke()
            else: cr.rectangle(x0, y0, x1 - x0, y1 - y0); cr.stroke()
            if fl <= NF:
                y = self.fy(b, fl); cr.set_line_width(22); cr.set_source_rgba(*c01(COL[i]))
                cr.move_to(x0, y); cr.line_to(x1, y); cr.stroke()
        s.flush()
        a = blur_add(a, g, 7, 0.75)
        a = blur_add(a, g, 2.5, 0.35)
        a[..., 3] = 255
        s = surf_from(a); cr = cairo.Context(s)
        cfg = self.cfg
        text(cr, cfg["title"], W/2, 266, 84, (1, 1, 1, 1), maxw=900)
        text(cr, cfg["subtitle"], W/2, 315, 36, (0.86, 0.86, 0.9, 1), bold=False, maxw=820)
        text(cr, "VS", W/2, 1100, 26, (0.55, 0.55, 0.62, 1))
        for i, b in enumerate(BOX):
            x0, y0, x1, y1 = b; fl = floors[i]; cx = (x0 + x1) / 2
            if fl <= NF:  # live section tint
                top = self.fy(b, fl - 1); bot = self.fy(b, fl)
                pat = cairo.LinearGradient(0, y0, 0, bot)
                pat.add_color_stop_rgba(0, *c01(COL[i], 0.0)); pat.add_color_stop_rgba(1, *c01(COL[i], 0.13))
                cr.rectangle(x0 + STROKE/2, y0 + STROKE/2, x1 - x0 - STROKE, bot - y0 - STROKE/2); cr.set_source(pat); cr.fill()
            for k in range(fl + 1, NF):
                y = self.fy(b, k); lab = fmt(self.thr(k))
                lw = text_w(cr, lab, 19, False, maxw=300); gap = lw / 2 + 12
                # neon dashes fading toward the walls
                for xa, xb in ((x0 + STROKE/2, cx - gap), (cx + gap, x1 - STROKE/2)):
                    pat = cairo.LinearGradient(xa, 0, xb, 0)
                    inner = xb if xa < cx else xa
                    near_wall = 0.12
                    if xa < cx: pat.add_color_stop_rgba(0, *c01(COL[i], near_wall)); pat.add_color_stop_rgba(1, *c01(COL[i], 0.85))
                    else: pat.add_color_stop_rgba(0, *c01(COL[i], 0.85)); pat.add_color_stop_rgba(1, *c01(COL[i], near_wall))
                    cr.set_source(pat); cr.set_line_width(2); cr.set_dash([14, 6]); cr.move_to(xa, y); cr.line_to(xb, y); cr.stroke()
                cr.set_dash([])
                # end ticks
                cr.set_source_rgba(*c01(COL[i], 0.9)); cr.set_line_width(3)
                for xt in (x0 + STROKE/2, x1 - STROKE/2): cr.move_to(xt, y - 6); cr.line_to(xt, y + 6); cr.stroke()
                text(cr, lab, cx, y + 7, 19, c01(COL[i], 0.95), bold=False, maxw=300)
            cr.set_source_rgba(*c01(COL[i])); cr.set_line_width(STROKE)
            if fl > NF:
                cr.move_to(x0, y1 + 60); cr.line_to(x0, y0); cr.line_to(x1, y0); cr.line_to(x1, y1 + 60); cr.stroke()
            else:
                cr.rectangle(x0, y0, x1 - x0, y1 - y0); cr.stroke()
            # bright core highlight on the border
            cr.set_source_rgba(1, 1, 1, 0.35); cr.set_line_width(1.5)
            if fl <= NF: cr.rectangle(x0, y0, x1 - x0, y1 - y0); cr.stroke()
            if fl < NF:
                lab = fmt(self.thr(NF)); lw = text_w(cr, lab, 19, False, maxw=300)
                cr.set_source_rgb(*[c/255 for c in BG]); cr.rectangle(cx - lw/2 - 12, y1 - 6, lw + 24, 12); cr.fill()
                text(cr, lab, cx, y1 + 7, 19, c01(COL[i], 0.95), bold=False, maxw=300)
        s.flush()
        self.key, self.static_img = key, a
        return a

    def spawn_shards(self, i, b, fl_broken, bx):
        y = self.fy(b, fl_broken); x0, x1 = b[0] + STROKE/2, b[2] - STROKE/2
        n = 22; seg = (x1 - x0) / n; out = []
        for j in range(n):
            xa = x0 + j * seg; xm = xa + seg / 2
            d = xm - bx; prox = math.exp(-abs(d) / 150)
            vx = np.sign(d if d else 1) * (60 + 260 * prox) * self.rng.uniform(0.6, 1.2)
            vy = -(120 + 320 * prox) * self.rng.uniform(0.6, 1.2)
            out.append((xm, y, seg * 0.92, vx, vy, self.rng.uniform(-9, 9), self.rng.uniform(0.55, 0.85)))
        self.shards[i] = out

    def frame(self, hdr, xy, t):
        NF = self.NF
        floors = [int(h[2]) for h in hdr]
        a = self.static(floors).copy()
        s = surf_from(a); cr = cairo.Context(s)
        for i, b in enumerate(BOX):
            np_, r, fl, count, rem, lastB, winT, bx, hold = hdr[i]; fl = int(fl)
            x0, y0, x1, y1 = b
            if lastB != self.seenBreak[i] and lastB > -50:
                self.seenBreak[i] = lastB; self.spawn_shards(i, b, fl - 1, bx)
            cr.save()
            cr.rectangle(x0 + STROKE/2, y0 + STROKE/2, x1 - x0 - STROKE, (y1 - y0 - STROKE) if fl <= NF else H)
            cr.clip()
            age = t - lastB
            if 0 <= age < 0.55 and fl >= 2:
                k = (1 - age / 0.55) ** 2
                cy = self.fy(b, fl - 1); cx = (x0 + x1) / 2
                pat = cairo.RadialGradient(bx, cy, 0, bx, cy, (x1 - x0) * 0.9)
                pat.add_color_stop_rgba(0, *c01(COL[i], 0.55 * k)); pat.add_color_stop_rgba(1, *c01(COL[i], 0))
                cr.set_source(pat); cr.paint()
            cr.restore()
            cx = (x0 + x1) / 2; rem = hdr[i][4]
            if fl <= NF:
                y = self.fy(b, fl)
                lab = fmt(rem); size = 40; lw = text_w(cr, lab, size, maxw=300)
                gap = lw / 2 + 16
                # neon live floor: colored halo + white core
                cr.set_line_cap(cairo.LINE_CAP_BUTT)
                for lwid, col in ((14 if hdr[i][8] else 10, c01(COL[i], 0.85)), (8 if hdr[i][8] else 5, (1, 1, 1, 1))):
                    cr.set_source_rgba(*col); cr.set_line_width(lwid)
                    cr.move_to(x0 + STROKE/2, y); cr.line_to(cx - gap, y); cr.move_to(cx + gap, y); cr.line_to(x1 - STROKE/2, y); cr.stroke()
                cr.set_source_rgba(1, 1, 1, 1)
                for xc in (cx - gap, cx + gap):
                    cr.arc(xc, y, 5, 0, 2 * math.pi); cr.fill()
                text(cr, lab, cx, y + 14, size, (1, 1, 1, 1), maxw=300)
        s.flush()
        # balls (C), clipped to box interiors
        for i, b in enumerate(BOX):
            p = xy[i]; fl = int(hdr[i][2])
            if len(p):
                lib.splat(a.ctypes.data, W, H, p.ctypes.data, len(p), float(hdr[i][1]), COL[i][2], COL[i][1], COL[i][0],
                          int(b[0] + STROKE/2), int(b[1] + STROKE/2), int(b[2] - STROKE/2), int(b[3] - STROKE/2) if fl <= NF else H)
        s.mark_dirty()
        cr = cairo.Context(s)
        for i, b in enumerate(BOX):
            np_, r, fl, count, rem, lastB, winT, bx, hold = hdr[i]; fl = int(fl)
            x0, y0, x1, y1 = b; cx = (x0 + x1) / 2
            # shards from the last broken floor
            age = t - lastB
            if 0 <= age < 0.9 and self.shards[i]:
                cr.save(); cr.rectangle(x0 + STROKE/2, y0 + STROKE/2, x1 - x0 - STROKE, H); cr.clip()
                for (sx, sy, L, vx, vy, w, life) in self.shards[i]:
                    if age > life: continue
                    px = sx + vx * age; py = sy + vy * age + 0.5 * G * age * age; ang = w * age
                    al = 1 - age / life
                    dx, dy = math.cos(ang) * L / 2, math.sin(ang) * L / 2
                    cr.set_line_cap(cairo.LINE_CAP_ROUND)
                    cr.set_source_rgba(*c01(COL[i], 0.6 * al)); cr.set_line_width(9)
                    cr.move_to(px - dx, py - dy); cr.line_to(px + dx, py + dy); cr.stroke()
                    cr.set_source_rgba(1, 1, 1, al); cr.set_line_width(4)
                    cr.move_to(px - dx, py - dy); cr.line_to(px + dx, py + dy); cr.stroke()
                cr.restore()
            hx = cx
            if self.leader(hdr) == i: text(cr, "LEADER", hx, 375, 22, c01(COL[i]))
            text(cr, fmt(count), hx, 450, 76, (1, 1, 1, 1), maxw=455)
            text(cr, f"FLOOR {min(fl, NF)}/{NF}", hx, 484, 28, (0.8, 0.8, 0.85, 1), bold=False)
            text(cr, f"×{int(self.cfg['mult'][i])} PER FLOOR", hx, 517, 26, c01(COL[i]))
        wins = [(hdr[i][6], i) for i in range(2) if hdr[i][6] >= 0 and t >= hdr[i][6]]
        if wins:
            wt, i = min(wins)
            k = min(1, (t - wt) / 0.25)
            cr.set_source_rgba(0.03, 0.03, 0.06, 0.9 * k); cr.rectangle(80, 950, 920, 210); cr.fill()
            cr.set_source_rgba(*c01(COL[i], k)); cr.set_line_width(4); cr.rectangle(80, 950, 920, 210); cr.stroke()
            text(cr, self.cfg["win"][i], W/2, 1045, 76, c01(COL[i], k), maxw=860)
            text(cr, f"{fmt(hdr[i][3])} balls broke through", W/2, 1110, 32, (1, 1, 1, k), bold=False, maxw=860)
        s.flush()
        return a

    def leader(self, hdr):
        f0, f1 = hdr[0][2], hdr[1][2]
        if f0 != f1: return 0 if f0 > f1 else 1
        if f0 > self.NF: return 0 if hdr[0][6] <= hdr[1][6] else 1
        p0 = 1 - hdr[0][4] / self.thr(int(f0)); p1 = 1 - hdr[1][4] / self.thr(int(f1))
        return 0 if p0 >= p1 else 1

def run(cfgpath, out, frames_only=None):
    cfg = json.load(open(cfgpath))
    work = os.path.splitext(out)[0]
    if "duration" not in cfg:
        w, _ = tune.race(cfg, os.path.basename(work)); cfg["duration"] = round(w[1] + 4.0, 2)
    simcfg, evpath = work + ".simcfg", work + ".events"
    tune.simcfg(cfg, simcfg, evpath, cfg["duration"])
    sim = subprocess.Popen(["./sim", simcfg], stdout=subprocess.PIPE, bufsize=1 << 24)
    R = Renderer(cfg)
    nframes = int(round(cfg["duration"] * FPS))
    enc = None
    if frames_only is None:
        enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", work + "_video.mp4"], stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(nframes):
        raw = sim.stdout.read(20 * 8)
        if len(raw) < 160: break
        h = struct.unpack("20d", raw)
        hdr = [h[2:11], h[11:20]]
        xy = [np.frombuffer(sim.stdout.read(int(hdr[i][0]) * 8), np.float32).reshape(-1, 2).copy() for i in range(2)]
        if frames_only is not None and f not in frames_only:
            # keep shard state in sync
            for i, b in enumerate(BOX):
                if hdr[i][5] != R.seenBreak[i] and hdr[i][5] > -50: R.seenBreak[i] = hdr[i][5]; R.spawn_shards(i, b, int(hdr[i][2]) - 1, hdr[i][7])
            continue
        img = R.frame(hdr, xy, f / FPS)
        if enc: enc.stdin.write(img.data)
        else: cv2.imwrite(f"{work}_f{f:05d}.png", img[..., :3])
        if f % 600 == 0: print(f"{os.path.basename(work)} frame {f}/{nframes} {time.time()-t0:.0f}s", flush=True)
    sim.stdout.close(); sim.wait()
    if enc: enc.stdin.close(); enc.wait()
    return cfg["duration"]

if __name__ == "__main__":
    fo = set(int(x) for x in sys.argv[3].split(",")) if len(sys.argv) > 3 else None
    d = run(sys.argv[1], sys.argv[2], fo)
    print("duration", d)
