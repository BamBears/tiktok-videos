import subprocess, sys, json, os
def simcfg(c, path, ev, dur):
    with open(path, "w") as f:
        f.write(f"{c['preroll']} {dur} 60 {c.get('sub',4)} {c['seed']} {c.get('cap',24000)} {ev} {c['floors']} {c['thBase']} {c['thGrow']}\n")
        for i in range(2):
            sd = c["sides"][i]
            f.write(f"{sd['n0']} {c['mult'][i]} {sd.get('startRem',0)} {sd.get('apex',60)} {sd.get('speed',158)}\n")
def race(c, tag="tune"):
    os.makedirs("tune", exist_ok=True)
    simcfg(c, f"tune/{tag}.cfg", f"tune/{tag}.ev", 240)
    subprocess.run(["./sim", f"tune/{tag}.cfg", "q"], check=True)
    B = {0: [], 1: []}; win = None
    for l in open(f"tune/{tag}.ev"):
        p = l.split()
        if p[0] == "B": B[int(p[1])].append(round(float(p[2]), 1))
        if p[0] == "W" and win is None: win = (int(p[1]), float(p[2]))
        if p[0] == "S" and win is not None and "state" not in B: B.setdefault("st", {})[int(p[1])] = (int(p[2]), float(p[3]), float(p[4]))
    return win, B
if __name__ == "__main__":
    c = json.load(open(sys.argv[1]))
    w, B = race(c)
    print("win", w); print("L", B[0]); print("R", B[1])
