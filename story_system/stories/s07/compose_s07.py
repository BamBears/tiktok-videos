"""Compose with sound-effect bursts and a rule stamp on top of the word captions."""
import json, os, sys
sys.path.insert(0, '/home/claude/stories/kit')
import skia, compose

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
C = dict(json.load(open(os.path.join(HERE, 'cuts.json'))))


def W(i, word, n=0):
    k = 0
    for w in TM['lines'][i]['words']:
        if w['w'].strip('.,?!:').lower() == word.lower():
            if k == n:
                return w['s'] - 0.04
            k += 1
    raise KeyError(word)


BOLD = compose.FONT
base = compose.draw_caption
# (start, end, text, x, y, size, colour, tilt)
POPS = [
    (0.0, C['youjump'] + 0.1, 'ACHOO!', 540, 360, 210, (255, 84, 112), -8),
    (W(3, 'ONE'), C['club'], 'RULE #1', 540, 300, 170, (255, 70, 70), -6),
    (W(3, 'No'), C['club'], 'NO VISITORS', 540, 470, 124, (255, 255, 255), -6),
    (C['upstairs'] + 0.78, C['yell'], 'ACHOO!', 620, 330, 180, (255, 84, 112), 9),
    (C['ring'], C['sing'], 'BRRRING!', 540, 320, 180, (125, 255, 155), 8),
    (W(15, 'SECOND'), C['roof'], '2ND FLOOR', 540, 330, 160, (255, 216, 74), -6),
    (W(20, 'Branch'), W(20, 'Branch', 1), 'CRACK!', 330, 420, 150, (255, 255, 255), -10),
    (W(20, 'Branch', 1), W(20, 'SPLASH'), 'CRACK!', 760, 560, 150, (255, 255, 255), 10),
    (W(20, 'SPLASH'), C['bath'] + 0.2, 'SPLASH!', 540, 360, 230, (110, 215, 255), -7),
    (W(28, 'SHOES'), C['shoes'], '!!!', 850, 420, 220, (255, 84, 112), 10),
]


def overlay(cv, t, ws, y=1290):
    base(cv, t, ws, y)
    for s, e, txt, x, py, size, col, tilt in POPS:
        if s <= t < e:
            u = 1.0 if s == 0 else min(1.0, (t - s) / 0.12)
            sc = 1.45 - 0.45 * u
            jit = (8 if int(t * 30) % 2 else -8) if (t - s) < 0.3 else 0
            f = skia.Font(BOLD, size)
            tw = f.measureText(txt)
            cv.save(); cv.translate(x + jit, py); cv.rotate(tilt); cv.scale(sc, sc)
            cv.drawString(txt, -tw / 2, size * 0.35, f, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0), Style=skia.Paint.kStroke_Style, StrokeWidth=26, StrokeJoin=skia.Paint.kRound_Join))
            cv.drawString(txt, -tw / 2, size * 0.35, f, skia.Paint(AntiAlias=True, Color=skia.Color(*col)))
            cv.restore()


compose.draw_caption = overlay
compose.shade = lambda im: im      # frames are already shaded by pshade.py
if __name__ == '__main__':
    compose.main(HERE, os.path.abspath(sys.argv[1]))
