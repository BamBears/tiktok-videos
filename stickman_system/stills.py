"""Contact sheet of single frames, to look at before rendering.

Usage:  EPDIR=/home/claude/ep5 EP=ep05 python3 /home/claude/ep/stills.py 3.9,10.9,22 sheet.png [full]
Default: 360x640 thumbnails side by side. Add 'full' to save each frame at 1080x1920 as frame_<t>.png too
(open the busiest moments at full size: small thumbnails hide overlaps and missing glyphs)."""
import os, sys, time
sys.path.insert(0, '/home/claude/ep'); sys.path.insert(0, os.path.abspath(os.environ['EPDIR']))
import importlib, skia
from PIL import Image
ep = importlib.import_module(os.environ['EP'])
from stick import W, H

ts = [float(x) for x in sys.argv[1].split(',')]
out = sys.argv[2]
full = len(sys.argv) > 3 and sys.argv[3] == 'full'
s = skia.Surface(W, H); cv = s.getCanvas()
ims = []
for t in ts:
    t0 = time.time()
    cv.clear(skia.ColorBLACK); ep.frame(cv, t)
    a = s.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)
    im = Image.fromarray(a).convert('RGB')
    if full:
        im.save(os.path.join(os.path.dirname(os.path.abspath(out)), f'frame_{t:.2f}.png'))
    print(f't={t} {1000 * (time.time() - t0):.0f}ms')
    ims.append(im.resize((360, 640)))
cols = min(len(ims), 6); rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (360 * cols, 640 * rows))
for i, im in enumerate(ims):
    sheet.paste(im, (360 * (i % cols), 640 * (i // cols)))
sheet.save(out)
