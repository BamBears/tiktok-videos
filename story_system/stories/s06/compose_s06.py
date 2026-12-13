"""Compose with phone-message pop-ups and a countdown on top of the word captions."""
import json, os, sys
sys.path.insert(0, '/home/claude/stories/kit')
import skia, compose

HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timings.json')))
L = lambda i: TM['lines'][i]['s'] - 0.06


def W(i, word):
    for w in TM['lines'][i]['words']:
        if w['w'].strip('.,?!:').lower() == word.lower():
            return w['s'] - 0.04
    raise KeyError(word)


MSGS = [(0.0, L(1), ["DON'T turn around."]),
        (L(6), L(7), ["He followed you", "from the bus stop."]),
        (L(9), W(9, 'Wait'), ["When I say GO...", "RUN."])]
NUMS = [(W(11, 'Three'), W(11, 'Two'), '3'), (W(11, 'Two'), W(11, 'GO'), '2'), (W(11, 'GO'), L(12) + 0.15, 'GO!')]
BOLD = compose.FONT
base = compose.draw_caption


def paint(col):
    return skia.Paint(AntiAlias=True, Color=col)


def bubble(cv, t, s, e, lines):
    u = 1.0 if s == 0 else min(1.0, (t - s) / 0.14)
    sc = 0.6 + 0.4 * (1 - (1 - u) ** 3)
    jit = (7 if int((t - s) * 30) % 2 else -7) if (t - s) < 0.3 and s > 0 else 0
    h = 190 + 82 * len(lines)
    cv.save(); cv.translate(540 + jit, 190 + h / 2); cv.scale(sc, sc); cv.translate(-540, -h / 2)
    r = skia.Rect.MakeXYWH(80, 0, 920, h)
    cv.drawRoundRect(r.makeOffset(0, 12), 52, 52, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 110),
                     MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18)))
    cv.drawRoundRect(r, 52, 52, paint(skia.Color(250, 250, 252, 245)))
    cv.drawCircle(160, 82, 46, paint(skia.Color(238, 111, 134)))
    cv.drawString('M', 138, 103, skia.Font(BOLD, 56), paint(skia.Color(255, 255, 255)))
    cv.drawString('Mia', 232, 82, skia.Font(BOLD, 52), paint(skia.Color(20, 20, 26)))
    cv.drawString('text message  •  now', 232, 122, skia.Font(BOLD, 30), paint(skia.Color(130, 130, 140)))
    for i, ln in enumerate(lines):
        cv.drawString(ln, 130, 215 + i * 82, skia.Font(BOLD, 68), paint(skia.Color(20, 20, 26)))
    cv.restore()


def overlay(cv, t, ws, y=1290):
    base(cv, t, ws, y)
    for s, e, lines in MSGS:
        if s <= t < e:
            bubble(cv, t, s, e, lines)
    for s, e, txt in NUMS:
        if s <= t < e:
            sc = 1.5 - 0.5 * min(1.0, (t - s) / 0.15)
            f = skia.Font(BOLD, 300)
            tw = f.measureText(txt)
            cv.save(); cv.translate(540, 420); cv.scale(sc, sc)
            cv.drawString(txt, -tw / 2, 100, f, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0), Style=skia.Paint.kStroke_Style, StrokeWidth=30, StrokeJoin=skia.Paint.kRound_Join))
            cv.drawString(txt, -tw / 2, 100, f, paint(skia.Color(255, 84, 112)))
            cv.restore()


compose.draw_caption = overlay
if __name__ == '__main__':
    compose.main(HERE, os.path.abspath(sys.argv[1]))
