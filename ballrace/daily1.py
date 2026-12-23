# One video per run: python3 daily1.py YYYY-MM-DD SLOT   (SLOT 1, 2 or 3 -> 1 PM, 5 PM, 8 PM ET)
# Finds one comeback race, renders it, encodes it for Buffer, writes manifest1.json.
import sys, os, json, random, subprocess, datetime
DAY, SLOT = sys.argv[1], int(sys.argv[2])
sys.argv = [sys.argv[0], DAY]
import daily
from zoneinfo import ZoneInfo

daily.rng = random.Random(int(DAY.replace('-', '')) * 10 + SLOT)
k = SLOT - 1
races = daily.find(1)
if not races:
    print("ERROR no race found"); sys.exit(1)
r = races[0]
cols = daily.PAIRS[(daily.dn * 3 + k) % len(daily.PAIRS)]
c = daily.mk(r["n0"], r["m0"], r["m1"], r["g"], r["sr"], r["seed"])
c["colors"] = [list(cols[0]), list(cols[1])]
c["title"] = f"1 BALL ×{r['m1']} vs {r['n0']} BALLS ×{r['m0']}"
c["win"] = [f"{r['n0']} BALLS WIN!", "1 BALL WINS!"]
name = f"{DAY}_{SLOT}"
os.makedirs("out", exist_ok=True); os.makedirs("chk", exist_ok=True)
json.dump(c, open(f"cfg_{name}.json", "w"), ensure_ascii=False)
subprocess.run(["python3", "render.py", f"cfg_{name}.json", f"out/{name}.mp4"], check=True, stdout=open(f"out/{name}.log", "w"))
dur = float(open(f"out/{name}.log").read().split("duration")[-1].split()[0])
subprocess.run(["python3", "audio.py", f"out/{name}.events", str(dur), f"out/{name}.wav"], check=True)
br = int(97e6 * 8 / dur / 1000) - 200
outdir = "/mnt/user-data/outputs"; os.makedirs(outdir, exist_ok=True)
local = f"out/final_{name}.mp4"
final = f"{outdir}/Ball Race {DAY} {SLOT}.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"out/{name}_video.mp4", "-i", f"out/{name}.wav", "-c:v", "libx264", "-preset", "medium",
                "-crf", "18", "-maxrate", f"{br}k", "-bufsize", f"{2*br}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                "-movflags", "+faststart", local], check=True)
errs = subprocess.run(["ffmpeg", "-v", "error", "-i", local, "-f", "null", "-"], capture_output=True, text=True).stderr.strip()
if errs: print("ERROR video has decode errors:", errs[:300]); sys.exit(1)
import shutil; shutil.copyfile(local, final)
times = {1: "13:00", 2: "17:00", 3: "20:00"}
A = f"{r['n0']} balls ×{r['m0']}"; B = f"1 ball ×{r['m1']}"
hook = daily.HOOKS[(daily.dn * 3 + k) % len(daily.HOOKS)]
due = datetime.datetime.fromisoformat(f"{DAY}T{times[SLOT]}:00").replace(tzinfo=ZoneInfo("America/New_York")).isoformat()
m = dict(file=final, bytes=os.path.getsize(final), caption=hook.format(A=A, B=B) + daily.TAGS, dueAt=due, duration=dur)
json.dump(m, open("manifest1.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(m, indent=1, ensure_ascii=False))
