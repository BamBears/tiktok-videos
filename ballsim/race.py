"""Counter-race clips like @bongballs. python race.py two|four [still_t]"""
import sys, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 10
FN = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
def font(p, s): return ImageFont.truetype(p, s)
rng = np.random.default_rng(7)
BG = (10, 10, 24)

def fmt(n): return f"{int(n):,}"

class Lane:
    def __init__(self, x0, x1, col, mult, start, floors, y0=557, y1=1650, ladder=False, ball=False):
        self.x0, self.x1, self.col, self.mult, self.start, self.floors = x0, x1, col, mult, start, floors
        self.y0, self.y1, self.ladder, self.ball = y0, y1, ladder, ball
        self.w, self.h = x1 - x0, y1 - y0

def swarm(lane, frac, front_frac, t):
    """RGB layer (h,w,3) uint8 + alpha mask for the lane interior."""
    h, w = lane.h, lane.w
    sh, sw = h // 3, w // 3
    r = rng.random((sh, sw), dtype=np.float32)
    ys = (np.arange(sh)[:, None] / sh).astype(np.float32)
    # dense zone: from top down to front line; sparse dust down to the white line
    dense = np.clip((front_frac - ys) / 0.10, 0, 1) * 0.78
    dust = (ys < frac) * 0.025
    top_fade = np.clip(ys / 0.05, 0.25, 1)
    dens = np.maximum(dense * top_fade, dust)
    m = r < dens
    # brightness noise so it looks like a pile of dots
    br = 0.55 + 0.45 * rng.random((sh, sw), dtype=np.float32)
    col = np.array(lane.col[::-1], np.float32)  # BGR for cv2 later; we build RGB below
    col = np.array(lane.col, np.float32)
    img = (br[..., None] * col[None, None, :]).astype(np.uint8)
    img = cv2.resize(img, (w, h), interpolation=cv2.INTER_NEAREST)
    mk = cv2.resize(m.astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST)
    return img, mk

def draw_clip(cfg, t):
    fr = np.zeros((H, W, 3), np.uint8); fr[:] = BG
    texts = []  # (x_center, y, text, font, color, align)
    # title block
    texts.append((W / 2, 230, cfg["title"], font(FN, cfg.get("tsize", 60)), (255, 255, 255)))
    texts.append((W / 2, 305, cfg["sub"], font(FB, 40), (190, 190, 200)))
    prog = min(1.0, max(0.0, (t - cfg["t0"]) / (cfg["t1"] - cfg["t0"])))
    leader = None
    for ln in cfg["lanes"]:
        fl = ln.fl(t)  # floor progress, 0..floors
        count = ln.cnt(t)
        frac = np.clip(fl / ln.floors, 0, 1)
        front = np.clip(frac * ln.dense_k, 0, 1)
        # box
        c = tuple(int(v) for v in ln.col)
        glow = np.zeros_like(fr)
        cv2.rectangle(glow, (ln.x0, ln.y0), (ln.x1, ln.y1), c, 10, cv2.LINE_AA)
        glow = cv2.GaussianBlur(glow, (0, 0), 9)
        fr = cv2.add(fr, glow)
        cv2.rectangle(fr, (ln.x0, ln.y0), (ln.x1, ln.y1), c, 4, cv2.LINE_AA)
        inner = fr[ln.y0 + 4:ln.y1 - 3, ln.x0 + 4:ln.x1 - 3]
        # swarm
        ln2 = Lane(ln.x0 + 4, ln.x1 - 3, ln.col, ln.mult, ln.start, ln.floors, ln.y0 + 4, ln.y1 - 3)
        if ln.ball:  # a few big dots only
            nballs = int(min(60, count))
            if nballs:
                rr = np.random.default_rng(int(t * FPS) + 3)
                bx = rr.integers(8, ln2.w - 8, nballs); by = (rr.random(nballs) ** 1.5 * max(20, frac * ln2.h * 0.9)).astype(int) + 8
                for x, y in zip(bx, by):
                    cv2.circle(inner, (int(x), int(y)), 4 if count < 60 else 3, c, -1, cv2.LINE_AA)
            if count > 60:
                img, mk = swarm(ln2, frac, front, t); m = mk.astype(bool)
                inner[m] = img[m]
        else:
            img, mk = swarm(ln2, frac, front, t); m = mk.astype(bool)
            inner[m] = img[m]
        # ladder
        ys = ln.y0 + 8 + frac * (ln.y1 - ln.y0 - 40)
        if ln.ladder:
            nlad = ln.floors
            for k in range(nlad):
                yy = int(ln.y0 + 8 + (k + 1) / ln.floors * (ln.y1 - ln.y0 - 40))
                if yy > ys + 55:
                    cv2.line(fr, (ln.x0 + 6, yy), (ln.x1 - 6, yy), tuple(int(v * 0.55) for v in c), 2, cv2.LINE_AA)
                    v = ln.start * ln.mult ** (k + 1); sv = fmt(v) if ln.x1 - ln.x0 > 300 else (f'{v/1e12:.1f}T' if v >= 1e12 else f'{v/1e9:.1f}B' if v >= 1e9 else f'{v/1e6:.1f}M' if v >= 1e6 else fmt(v)); texts.append(((ln.x0 + ln.x1) / 2, yy - 24, sv, font(FB, 26 if ln.x1 - ln.x0 > 300 else 24), tuple(int(v2 * 0.8) for v2 in c)))
        # white progress line + number
        yy = int(ys)
        cv2.line(fr, (ln.x0 + 6, yy), (ln.x1 - 6, yy), (255, 255, 255), 4, cv2.LINE_AA)
        if ln.x1 - ln.x0 > 300 or not ln.ball:
            pass
        texts.append(((ln.x0 + ln.x1) / 2, min(yy + 32, ln.y1 - 30), fmt(count), font(FN, 34 if ln.x1 - ln.x0 > 300 else 26), (255, 255, 255), ln.x1 - ln.x0 - 10))
        # header numbers
        texts.append(((ln.x0 + ln.x1) / 2, 410 if ln.x1 - ln.x0 > 300 else 440, fmt(count), font(FN, 38 if ln.x1 - ln.x0 > 300 else 30), (255, 255, 255), ln.x1 - ln.x0 - 6))
        texts.append(((ln.x0 + ln.x1) / 2, 452 if ln.x1 - ln.x0 > 300 else 478, f"FLOOR {min(ln.floors, int(fl) + 1)}/{ln.floors}", font(FB, 22), (170, 170, 185)))
        texts.append(((ln.x0 + ln.x1) / 2, 505 if ln.x1 - ln.x0 > 300 else 515, ln.label, font(FN, 42 if ln.x1 - ln.x0 > 300 else 30), c))
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    for tx in texts:
        x, y, s, f, col = tx[:5]
        if len(tx) > 5:
            while d.textlength(s, font=f) > tx[5] and f.size > 12: f = font(f.path, f.size - 1)
        w_ = d.textlength(s, font=f)
        d.text((x - w_ / 2, y - f.size * 0.5), s, font=f, fill=col)
    # bottom caption
    f = font(FB, 36); s = cfg["caption"]
    d.text((W / 2 - d.textlength(s, font=f) / 2, 1740), s, font=f, fill=(235, 235, 240))
    # result card
    if t >= cfg["t_end"]:
        a = np.clip((t - cfg["t_end"]) / 0.35, 0, 1)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rounded_rectangle((90, 880, 990, 1130), 28, fill=(8, 8, 14, int(235 * a)), outline=(70, 70, 80, int(255 * a)), width=3)
        for i, (s, f, col) in enumerate(cfg["card"]):
            od.text((W / 2 - od.textlength(s, font=f) / 2, 925 + i * 78), s, font=f, fill=col + (int(255 * a),))
        if "badge" in cfg:
            bx, by = cfg["badge_xy"]
            od.rounded_rectangle((bx - 90, by - 45, bx + 90, by + 45), 18, fill=(15, 12, 6, int(235 * a)), outline=(255, 190, 40, int(255 * a)), width=3)
            fb = font(FN, 60); od.text((bx - od.textlength(cfg["badge"], font=fb) / 2, by - 34), cfg["badge"], font=fb, fill=(255, 190, 40, int(255 * a)))
        im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    return np.array(im)

def smooth(a, b, t, t0, t1, k=1.0):
    x = np.clip((t - t0) / (t1 - t0), 0, 1) ** k
    return a + (b - a) * x

def build(kind):
    if kind == "two":
        L = Lane(56, 502, (245, 130, 235), 2, 1_000_000_000, 18, ladder=False); L.label = "×2 EACH FLOOR"; L.hdrmax = 18
        R = Lane(572, 1022, (170, 255, 40), 8, 1, 18, ladder=True, ball=True); R.label = "×8 EACH FLOOR"; R.hdrmax = 18
        L.dense_k = 0.92; R.dense_k = 0.92
        L.fl = lambda t: smooth(15.0, 17.85, t, 0.0, 9.2)
        R.fl = lambda t: smooth(0.0, 17.15, t, 0.0, 9.2, 1.0)
        L.cnt = lambda t: 1_000_000_000 * 2 ** (L.fl(t) - 1)
        R.cnt = lambda t: 8 ** R.fl(t)
        cfg = dict(title="1 BALL VS 1,000,000,000 BALLS", sub="WHO REACHES THE BOTTOM FIRST?", lanes=[L, R], t0=0, t1=9.2, t_end=9.0,
                   caption="Pick a side in the comments",
                   card=[("1,000,000,000 BALLS WIN!", font(FN, 50), (255, 190, 40)), ("Close, but not enough!", font(FB, 40), (255, 255, 255)), ("1 BALL WAS 85% THROUGH THE LAST FLOOR", font(FB, 28), (190, 190, 200))],
                   badge="1ST", badge_xy=(279, 770))
        return cfg
    if kind == "four":
        cols = [(60, 255, 210), (60, 190, 255), (200, 130, 255), (255, 90, 90)]
        mults = [1, 3, 9, 27]; starts = [100_000_000, 100_000, 100, 1]; labels = ["×1", "×3", "×9", "×27"]
        xs = [40 + i * 258 for i in range(4)]
        lanes = []
        for i in range(4):
            Ln = Lane(xs[i], xs[i] + 240, cols[i], mults[i], starts[i], 12, ladder=(i == 3), ball=(i == 3)); Ln.label = labels[i]; Ln.hdrmax = 13
            Ln.dense_k = 0.9
            lanes.append(Ln)
        # end floors: green stays 1x -> floor progress equal timing; faster mult reaches deeper
        endfl = [10.2, 11.3, 11.7, 11.5]
        for i, Ln in enumerate(lanes):
            e = endfl[i]; Ln.fl = (lambda e: (lambda t: smooth(0.0, e, t, 0.0, 9.0, 1.0)))(e)
            Ln.cnt = (lambda Ln: (lambda t: Ln.start * Ln.mult ** Ln.fl(t)))(Ln)
        cfg = dict(title="100,000,000 VS 100,000 VS 100 VS 1", tsize=46, sub="WHO REACHES THE BOTTOM FIRST?", lanes=lanes, t0=0, t1=9.0, t_end=9.0,
                   caption="Pick a side in the comments",
                   card=[("1 BALL WINS!", font(FN, 58), (255, 100, 100)), ("100 BALLS WERE 36% THROUGH THE LAST FLOOR", font(FB, 26), (200, 200, 210))])
        return cfg

def encode(cfg, path, still=None):
    if still is not None:
        Image.fromarray(draw_clip(cfg, still)).save(path); return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", str(DUR), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "32k", "-shortest", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    for i in range(DUR * FPS):
        p.stdin.write(np.ascontiguousarray(draw_clip(cfg, i / FPS)).tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    k = sys.argv[1]; cfg = build(k)
    if len(sys.argv) > 2: encode(cfg, f"/home/claude/sim/r_{k}.png", float(sys.argv[2]))
    else: encode(cfg, f"/home/claude/sim/r_{k}.mp4")
    print("done", k)
