"""Falling ball crushes striped slabs, counter doubles (like @mindconnect21). python crush.py [still_t] """
import sys, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 10
BG = (10, 10, 32)
FONT = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 44)
rng = np.random.default_rng(5)

# world: ball falls along y. slabs: (top, thickness, color RGB)
COLS = [(255, 60, 140), (190, 70, 255), (90, 90, 255), (60, 200, 255), (60, 255, 190), (255, 200, 60)]
GAP = 1100; T = 520
slabs = [(1500 + i * (GAP + T), T, COLS[i % len(COLS)]) for i in range(6)]
CAM_Y = 640  # screen y of ball

# simulate ball path analytically in steps of dt, store per frame state
def simulate():
    dt = 1 / FPS / 4; y = 0.0; v = 0.0; t = 0.0; cnt = 1
    states = []; parts = []  # particles: arrays
    P = np.zeros((0, 2), np.float32); V = np.zeros((0, 2), np.float32); L = np.zeros(0, np.float32); C = np.zeros((0, 3), np.uint8)
    hit_idx = -1; counts = []
    frames = []
    nfr = DUR * FPS
    step = 0
    while len(frames) < nfr:
        # ball dynamics
        inslab = None
        for i, (top, th, col) in enumerate(slabs):
            if top <= y <= top + th: inslab = i
        if inslab is None:
            v = min(v + 2200 * dt, 1500)
        else:
            v = max(v - 500 * dt, 760 + 40 * inslab)
            top, th, col = slabs[inslab]
            if hit_idx != inslab:
                hit_idx = inslab; cnt *= 2
            # eruption
            n = int(700 * dt * 30)
            px = rng.random(n) * W
            P = np.vstack([P, np.stack([px, np.full(n, y)], 1).astype(np.float32)])
            ang = rng.random(n) * np.pi
            sp = 150 + rng.random(n) * 700
            V = np.vstack([V, np.stack([(rng.random(n) - 0.5) * 900, -sp], 1).astype(np.float32)])
            L = np.concatenate([L, 1.2 + rng.random(n) * 3.0]).astype(np.float32)
            cc = np.array(col, np.float32)[None, :] * (0.7 + 0.5 * rng.random((n, 1)))
            C = np.vstack([C, np.clip(cc, 0, 255).astype(np.uint8)])
        y += v * dt
        # particles
        if len(P):
            V[:, 1] += 500 * dt; V *= (1 - 0.6 * dt); P += V * dt; L -= dt
            k = L > 0; P, V, L, C = P[k], V[k], L[k], C[k]
        step += 1
        if step % 4 == 0:
            frames.append((y, cnt, P.copy(), C.copy()))
    return frames

FR = simulate()

def render(i):
    y, cnt, P, C = FR[i]
    fr = np.zeros((H, W, 3), np.uint8); fr[:] = BG
    off = CAM_Y - y  # screen = world + off
    for k, (top, th, col) in enumerate(slabs):
        a = int(top + off); b = int(top + th + off)
        # eaten region: from top down to ball y
        a2 = max(a, int(CAM_Y + 6)) if top <= y <= top + th else a
        if y > top + th: continue
        a_, b_ = max(a2, 0), min(b, H)
        if a_ >= b_: continue
        rows = np.arange(a_, b_)
        band = ((rows // 4) % 2 == 0)
        slab = np.zeros((b_ - a_, W, 3), np.uint8)
        slab[band] = col
        slab[~band] = (int(col[0] * 0.45), int(col[1] * 0.35), int(col[2] * 0.7))
        fr[a_:b_] = slab
        if a2 == a and 0 <= a < H: cv2.line(fr, (0, a), (W, a), (230, 230, 240), 2)
    # particles
    if len(P):
        sx = P[:, 0].astype(int); sy = (P[:, 1] + off).astype(int)
        m = (sx >= 0) & (sx < W - 4) & (sy >= 0) & (sy < H - 4)
        sx, sy, cc = sx[m], sy[m], C[m]
        for dx in range(4):
            for dy in range(4):
                fr[sy + dy, sx + dx] = cc
    # ball with trail
    glow = np.zeros_like(fr)
    cv2.line(glow, (W // 2, CAM_Y - 230), (W // 2, CAM_Y), (200, 200, 220), 10, cv2.LINE_AA)
    glow = cv2.GaussianBlur(glow, (0, 0), 9)
    fr = cv2.add(fr, (glow * 0.8).astype(np.uint8))
    cv2.circle(fr, (W // 2, CAM_Y), 18, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(fr, (W // 2, CAM_Y), 30, (200, 200, 255), 2, cv2.LINE_AA)
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    s = str(cnt); d.text((W // 2 - d.textlength(s, font=FONT) / 2, CAM_Y - 100), s, font=FONT, fill=(255, 255, 255))
    return np.array(im)

def encode(path, still=None):
    if still is not None:
        Image.fromarray(render(int(still * FPS))).save(path); return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", str(DUR), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "32k", "-shortest", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    for i in range(DUR * FPS):
        p.stdin.write(np.ascontiguousarray(render(i)).tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    if len(sys.argv) > 1: encode("/home/claude/sim/c_still.png", float(sys.argv[1]))
    else: encode("/home/claude/sim/c_crush.mp4")
    print("done")
