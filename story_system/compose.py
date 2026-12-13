"""Frames (540x960 PNG) -> 1080x1920 mp4 with word-by-word captions, then add the audio mix.

Usage: python3 compose.py <story dir> <out.mp4>
Needs <story dir>/frames/f_0001.png ..., timings.json (from tts.py) and mix.wav (from audio.py).
Caption style of the animated-story series: one word at a time, Poppins Bold, white with a thick black
outline, key words yellow, a quick pop-in, centered at y=1290."""
import glob, json, os, subprocess, sys
import skia
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shader import shade

W, H, FPS = 1080, 1920, 24
FONT = skia.Typeface.MakeFromFile('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf')
SMALL = {'a', 'an', 'the', 'and', 'or', 'but', 'to', 'of', 'in', 'on', 'at', 'it', 'is', 'was', 'i', 'my', 'me',
         'so', 'as', 'for', 'with', 'from', 'her', 'his', 'he', 'she', 'we', 'you', 'they', 'that', 'this', 'had',
         'were', 'be', 'by', 'up', 'out', 'just', 'did', 'not', 'no', 'all', 'one', "i'm", 'then', 'if', 'when'}


def words(tm):
    out = []
    for ln in tm['lines']:
        ws = ln['words']
        for i, w in enumerate(ws):
            end = ws[i + 1]['s'] if i + 1 < len(ws) else w['e'] + 0.3
            out.append((w['s'], end, w['w']))
    return out


def draw_caption(cv, t, ws, y=1290):
    for s, e, w in ws:
        if s - 0.02 <= t < e:
            clean = w.strip('.,!?"').lower()
            small = clean in SMALL
            size = 92 if small else 118
            col = skia.Color(255, 255, 255) if small else skia.Color(255, 216, 74)
            u = min(1.0, max(0.0, (t - s + 0.02) / 0.1))
            sc = 1.25 - 0.25 * (1 - (1 - u) ** 3)
            f = skia.Font(FONT, size)
            txt = w.strip('"')
            tw = f.measureText(txt)
            cv.save(); cv.translate(W / 2, y); cv.scale(sc, sc)
            sh = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 120), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8))
            cv.drawString(txt, -tw / 2 + 4, 10, f, sh)
            st = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0), Style=skia.Paint.kStroke_Style, StrokeWidth=18,
                            StrokeJoin=skia.Paint.kRound_Join)
            cv.drawString(txt, -tw / 2, 0, f, st)
            cv.drawString(txt, -tw / 2, 0, f, skia.Paint(AntiAlias=True, Color=col))
            cv.restore()
            break


def main(d, out):
    tm = json.load(open(os.path.join(d, 'timings.json')))
    ws = words(tm)
    frames = sorted(glob.glob(os.path.join(d, 'frames', 'f_*.png')))
    tmp = os.path.join(d, 'video_only.mp4')
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = skia.Surface(W, H); cv = surf.getCanvas()
    for i, fp in enumerate(frames):
        im = shade(Image.open(fp)).convert('RGBA').resize((W, H), Image.LANCZOS)
        img = skia.Image.fromarray(__import__('numpy').asarray(im), colorType=skia.ColorType.kRGBA_8888_ColorType)
        cv.clear(skia.ColorBLACK); cv.drawImage(img, 0, 0)
        draw_caption(cv, i / FPS, ws)
        p.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType).tobytes())
    p.stdin.close(); p.wait()
    part = out[:-4] + '.part.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', os.path.join(d, 'mix.wav'), '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', part], check=True)
    os.replace(part, out)
    print('wrote', out, len(frames), 'frames')


if __name__ == '__main__':
    main(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]))
