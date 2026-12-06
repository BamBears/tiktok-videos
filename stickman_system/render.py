"""Render an episode: one encoded mp4 per scene, then join them with the concat demuxer.

Usage:  EPDIR=/home/claude/ep5 EP=ep05 python3 /home/claude/ep/render.py          # all scenes
        EPDIR=/home/claude/ep5 EP=ep05 python3 /home/claude/ep/render.py 3,4      # only these scenes
Writes EPDIR/render/seg_XX.mp4 (a scene is written to .part.mp4 and renamed only when ffmpeg exits 0)
and EPDIR/render/list.txt. The crossfade into a scene lives in that scene's file, so after changing
scene N also re-render N+1 if N+1 fades in from it.
Run it in the FOREGROUND (Bash timeout up to 600000 ms, split scenes across calls if needed):
background processes are stopped a few minutes after a reply ends."""
import os, sys, math, subprocess, time
from multiprocessing import Pool

FPS = 60
EPDIR = os.path.abspath(os.environ['EPDIR'])
EP = os.environ['EP']
OUT = os.path.join(EPDIR, 'render')
sys.path.insert(0, '/home/claude/ep'); sys.path.insert(0, EPDIR)


def render_chunk(args):
    idx, f0, f1 = args
    import skia, importlib
    ep = importlib.import_module(EP)
    from stick import W, H
    tmp = f'{OUT}/seg_{idx:02d}.part.mp4'
    final = f'{OUT}/seg_{idx:02d}.mp4'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-threads', '1', '-r', str(FPS), tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    s = skia.Surface(W, H); cv = s.getCanvas()
    t0 = time.time()
    for fi in range(f0, f1):
        cv.clear(skia.ColorBLACK)
        ep.frame(cv, fi / FPS)
        p.stdin.write(s.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType).tobytes())
    p.stdin.close()
    rc = p.wait()
    if rc == 0:
        os.replace(tmp, final)
    return idx, f1 - f0, rc, time.time() - t0


if __name__ == '__main__':
    import importlib
    ep = importlib.import_module(EP)
    os.makedirs(OUT, exist_ok=True)
    total = math.ceil(ep.DUR * FPS)
    bounds = [round(sc[0] * FPS) for sc in ep.SCENES] + [total]
    chunks = [(i, bounds[i], bounds[i + 1]) for i in range(len(ep.SCENES))]
    only = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else None
    if only is not None:
        chunks = [c for c in chunks if c[0] in only]
    chunks.sort(key=lambda c: -(c[2] - c[1]))
    with Pool(2) as pool:
        for idx, n, rc, dt in pool.imap_unordered(render_chunk, chunks):
            print(f'scene {idx}: {n} frames rc={rc} {dt:.0f}s', flush=True)
    with open(f'{OUT}/list.txt', 'w') as fh:
        for i in range(len(ep.SCENES)):
            fh.write(f"file 'seg_{i:02d}.mp4'\n")
    missing = [i for i in range(len(ep.SCENES)) if not os.path.exists(f'{OUT}/seg_{i:02d}.mp4')]
    print('frames', total, '| missing scenes:', missing or 'none')
