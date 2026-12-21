# Daily batch: find 3 comeback races, render, encode for Buffer, write manifest.json
# Usage: python3 daily.py YYYY-MM-DD
import sys, os, json, random, subprocess, datetime, math
from multiprocessing import Pool
import tune
from zoneinfo import ZoneInfo

DAY = sys.argv[1]
d0 = datetime.date(2026, 12, 22)
dn = (datetime.date.fromisoformat(DAY) - d0).days
rng = random.Random(int(DAY.replace('-', '')))
base = json.load(open("runA.json"))

PALETTE = [(255,60,200),(255,225,70),(120,220,255),(255,130,40),(150,110,255),(60,230,130),(255,80,80),(80,200,255),
           (255,170,200),(170,255,90),(255,200,120),(90,140,255),(0,230,210),(255,110,160),(200,255,60),(190,140,255),
           (255,150,60),(110,255,200),(255,235,150),(140,170,255),(255,90,120),(120,255,140),(240,120,255),(255,210,40)]
def pairs():
    ps = []
    for i in range(len(PALETTE)):
        for j in range(len(PALETTE)):
            if i == j: continue
            a, b = PALETTE[i], PALETTE[j]
            if sum((a[k]-b[k])**2 for k in range(3)) > 160**2: ps.append((a, b))
    random.Random(7).shuffle(ps)
    return ps
PAIRS = pairs()

def mk(n0, m0, m1, g, sr, seed):
    c = json.loads(json.dumps(base)); c.update(mult=[m0, m1], seed=seed, thGrow=g)
    c["sides"][0].update(n0=n0, startRem=0); c["sides"][1].update(n0=1, startRem=sr)
    return c

def probe(args):
    n0, m0, m1, g, seed, tag = args
    out = []
    for sr in range(4, 24, 2):
        c = mk(n0, m0, m1, g, sr, seed)
        w, B = tune.race(c, f"{tag}_{sr}")
        if not w: continue
        st = B.get("st", {}); lose = 1 - w[0]
        if lose not in st: continue
        fl, rem, th = st[lose]
        frac = rem / th if fl <= 16 else 0
        if fl == 16 and 0.0 < frac <= 0.15 and 59 <= w[1] <= 110:
            out.append((frac, w[0], w[1], sr))
    return (n0, m0, m1, g, seed, sorted(out)[:1])

def find(k_needed=3):
    found, used = [], set()
    tries = 0
    with Pool(2) as pool:
        while len(found) < k_needed and tries < 60:
            batch = []
            for _ in range(4):
                g = rng.choice([7, 8]); m0 = rng.choice([6, 7]) if g == 8 else rng.choice([5, 6])
                m1 = rng.choice([11, 12]) if g == 8 else rng.choice([9, 10])
                n0 = rng.choice([20, 25, 30, 35, 38, 40, 45, 50, 60])
                seed = rng.randint(1, 10**6)
                batch.append((n0, m0, m1, g, seed, f"d{tries}_{len(batch)}"))
            tries += 1
            for n0, m0, m1, g, seed, res in pool.map(probe, batch):
                if res and (n0, m0, m1) not in used and len(found) < k_needed:
                    used.add((n0, m0, m1)); frac, win, wt, sr = res[0]
                    found.append(dict(n0=n0, m0=m0, m1=m1, g=g, seed=seed, sr=sr, win=win, wt=wt, frac=frac))
                    print("found", found[-1], flush=True)
    return found

HOOKS = [
    "{A} vs {B}… the swarm leads the WHOLE race 😳 Watch the last 10 seconds 👀 Who wins? 👇",
    "{A} vs {B}… this one comes down to the LAST second 🤯 Pick a side before it ends 👇",
    "{A} vs {B} ⚡ Numbers hit the QUADRILLIONS. Who breaks through all 16 floors first? 👇",
    "{A} vs {B}… I did NOT expect this ending 😳 Pick your winner 👇",
    "{A} vs {B} 🔥 One side is almost through… watch till the end 👀",
    "{A} vs {B}… who smashes all 16 floors first? Comment before it ends 👇",
]
TAGS = " #ballrace #simulation #satisfying #oddlysatisfying #fyp"

def main():
    races = find(3)
    if len(races) < 3: print("ERROR only found", len(races)); sys.exit(1)
    outdir = "/mnt/user-data/outputs"; os.makedirs(outdir, exist_ok=True)
    times = ["13:00", "17:00", "20:00"]
    manifest = []
    for k, r in enumerate(races):
        cols = PAIRS[(dn * 3 + k) % len(PAIRS)]
        c = mk(r["n0"], r["m0"], r["m1"], r["g"], r["sr"], r["seed"])
        c["colors"] = [list(cols[0]), list(cols[1])]
        c["title"] = f"1 BALL ×{r['m1']} vs {r['n0']} BALLS ×{r['m0']}"
        c["win"] = [f"{r['n0']} BALLS WIN!", "1 BALL WINS!"]
        name = f"{DAY}_{k+1}"
        json.dump(c, open(f"cfg_{name}.json", "w"), ensure_ascii=False)
        subprocess.run(["python3", "render.py", f"cfg_{name}.json", f"out/{name}.mp4"], check=True, stdout=open(f"out/{name}.log", "w"))
        dur = float(open(f"out/{name}.log").read().split("duration")[-1].split()[0])
        subprocess.run(["python3", "audio.py", f"out/{name}.events", str(dur), f"out/{name}.wav"], check=True)
        br = int(97e6 * 8 / dur / 1000) - 200
        final = f"{outdir}/Ball Race {DAY} {k+1}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"out/{name}_video.mp4", "-i", f"out/{name}.wav", "-c:v", "libx264", "-preset", "medium",
                        "-crf", "18", "-maxrate", f"{br}k", "-bufsize", f"{2*br}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                        "-movflags", "+faststart", final], check=True)
        A = f"{r['n0']} balls ×{r['m0']}"; B = f"1 ball ×{r['m1']}"
        hook = HOOKS[(dn * 3 + k) % len(HOOKS)]
        manifest.append(dict(file=final, bytes=os.path.getsize(final), caption=hook.format(A=A, B=B) + TAGS,
                             dueAt=datetime.datetime.fromisoformat(f"{DAY}T{times[k]}:00").replace(tzinfo=ZoneInfo("America/New_York")).isoformat(), duration=dur))
        print("rendered", final, flush=True)
    json.dump(manifest, open("manifest.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(manifest, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main()
