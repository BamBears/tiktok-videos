"""Render the episode: one encoded file per scene, joined with the concat demuxer."""
import os, sys, math, subprocess, time
from multiprocessing import Pool

FPS = 60
OUT = '/home/claude/ep/render'


def render_chunk(args):
    idx, f0, f1 = args
    import skia, ep01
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
        ep01.frame(cv, fi / FPS)
        p.stdin.write(s.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType).tobytes())
    p.stdin.close()
    rc = p.wait()
    if rc == 0:
        os.replace(tmp, final)
    return idx, f1 - f0, rc, time.time() - t0


if __name__ == '__main__':
    import ep01
    os.makedirs(OUT, exist_ok=True)
    total = math.ceil(ep01.DUR * FPS)
    bounds = [round(sc[0] * FPS) for sc in ep01.SCENES] + [total]
    chunks = [(i, bounds[i], bounds[i + 1]) for i in range(len(ep01.SCENES))]
    only = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else None
    if only is not None:
        chunks = [c for c in chunks if c[0] in only]
    chunks.sort(key=lambda c: -(c[2] - c[1]))
    with Pool(2) as pool:
        for idx, n, rc, dt in pool.imap_unordered(render_chunk, chunks):
            print(f'scene {idx}: {n} frames rc={rc} {dt:.0f}s', flush=True)
    with open(f'{OUT}/list.txt', 'w') as fh:
        for i in range(len(ep01.SCENES)):
            fh.write(f"file 'seg_{i:02d}.mp4'\n")
    print('frames', total)
