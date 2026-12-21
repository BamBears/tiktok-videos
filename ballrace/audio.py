import sys, math, numpy as np, wave
SR = 48000; FPS = 60
rng = np.random.default_rng(3)
def env(n, tau): return np.exp(-np.arange(n) / (tau * SR))
def tick_swarm(a):
    n = int(0.03 * SR); t = np.arange(n) / SR; f = 2300 * (1 + rng.uniform(-.04, .04))
    s = np.sin(2*np.pi*f*t) * env(n, .006) + 0.5*np.sin(2*np.pi*f*1.51*t) * env(n, .004)
    s += 0.25 * rng.standard_normal(n) * env(n, .002)
    return a * s
def tock_lone(a):
    n = int(0.07 * SR); t = np.arange(n) / SR; f0 = 980 * (1 + rng.uniform(-.03, .03))
    ph = 2*np.pi*np.cumsum(f0 * (0.86 + 0.14*np.exp(-t/0.01))) / SR
    s = np.sin(ph) * env(n, .018) + 0.35*np.sin(2.76*ph) * env(n, .007)
    att = np.minimum(1, np.arange(n) / (0.0008*SR))
    return a * s * att
def crack(floor):
    n = int(0.28 * SR); t = np.arange(n) / SR
    thump = np.sin(2*np.pi*np.cumsum(55 + 110*np.exp(-t/0.04)) / SR) * env(n, .07)
    noise = rng.standard_normal(n); noise = np.diff(noise, prepend=0) * env(n, .018)
    f = 520 * 2 ** ((floor - 1) * 2 / 12)
    chime = (np.sin(2*np.pi*f*t) + 0.4*np.sin(2*np.pi*2*f*t)) * env(n, .09)
    att = np.minimum(1, np.arange(n) / (0.001*SR))
    return (0.9*thump + 0.35*noise + 0.35*chime) * att
def build(events, dur, out):
    L = np.zeros(int((dur + 1) * SR)); R = np.zeros_like(L)
    pans = [(0.75, 0.45), (0.45, 0.75)]
    hits = {0: [], 1: []}; breaks = []; wins = []
    for line in open(events):
        p = line.split()
        if len(p) < 4: continue
        if p[0] == 'H': hits[int(p[1])].append((float(p[2]), int(p[3])))
        elif p[0] == 'B': breaks.append((int(p[1]), float(p[2]), int(p[3])))
        elif p[0] == 'W': wins.append((int(p[1]), float(p[2])))
    def put(sig, t, side):
        # onset on the first frame that shows the event (never before the picture)
        t = math.ceil(t * FPS - 1e-6) / FPS
        if t < 0 or t >= dur: return
        i = int(round(t * SR)); j = min(len(L), i + len(sig))
        L[i:j] += sig[:j-i] * pans[side][0]; R[i:j] += sig[:j-i] * pans[side][1]
    for side in (0, 1):
        win = 1 / 30; cur = None
        for t, n in sorted(hits[side]):
            if cur and t < cur[0] + win: cur[1] += n; continue
            if cur: emit(cur, side, put)
            cur = [t, n]
        if cur: emit(cur, side, put)
    for side, t, fl in breaks: put(crack(min(fl, 12)) * 0.55, t, side)
    for side, t in wins[:1]:
        n = int(0.9 * SR); tt = np.arange(n) / SR; sig = np.zeros(n)
        for j, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
            o = int(j * 0.09 * SR); m = n - o
            sig[o:] += np.sin(2*np.pi*f*tt[:m]) * env(m, .25) * np.minimum(1, np.arange(m)/(0.002*SR))
        put(sig * 0.3, t, side)
    m = np.stack([L, R], 1)[: int(dur * SR)]
    m = np.tanh(m * 1.4) / np.tanh(1.4) * 0.9
    w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((m * 32767).astype(np.int16).tobytes()); w.close()
def emit(cur, side, put):
    t, n = cur
    if side == 0: put(tick_swarm(0.10 + 0.06 * min(1, math.log10(n + 1) / 3)), t, 0)
    else: put(tock_lone(0.30 if n == 1 else 0.22 + 0.06 * min(1, math.log10(n + 1) / 3)), t, 1)
if __name__ == '__main__': build(sys.argv[1], float(sys.argv[2]), sys.argv[3])
