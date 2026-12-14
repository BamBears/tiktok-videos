"""Comic-panel drawing engine for the clips3 stories (skia only, all art drawn in code).

A story defines SHOTS = [(start_s, draw_fn, kind)] where draw_fn(cv, t, lt, dur) paints a 1080x1920 page
(using panel() for framed panels). render() slams each new page in, adds the one-word captions from
compose.py and muxes mix.wav."""
import math, os, random, subprocess, sys
import skia

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import compose

W, H, FPS = 1080, 1920, 24
INK = (20, 14, 30)
FONT = skia.Typeface.MakeFromFile('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf')
FONT_I = skia.Typeface.MakeFromFile('/usr/share/fonts/truetype/google-fonts/Poppins-BoldItalic.ttf')


def C(c, a=255):
    return skia.Color(c[0], c[1], c[2], int(a))


def fill(c, a=255):
    return skia.Paint(AntiAlias=True, Color=C(c, a))


def line(c=INK, w=8, a=255):
    return skia.Paint(AntiAlias=True, Color=C(c, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                      StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)


def path(pts, close=True, smooth=False):
    p = skia.Path()
    p.moveTo(*pts[0])
    if smooth:
        n = len(pts)
        mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        p = skia.Path()
        p.moveTo(*mid(pts[-1], pts[0]))
        for i in range(n):
            m = mid(pts[i], pts[(i + 1) % n])
            p.quadTo(pts[i][0], pts[i][1], m[0], m[1])
    else:
        for q in pts[1:]:
            p.lineTo(*q)
    if close:
        p.close()
    return p


def shape(cv, p, c, w=8, a=255):
    cv.drawPath(p, fill(c, a))
    if w:
        cv.drawPath(p, line(INK, w))


def rrect(cv, x, y, wd, ht, r, c, w=8, a=255):
    rc = skia.Rect.MakeXYWH(x, y, wd, ht)
    cv.drawRoundRect(rc, r, r, fill(c, a))
    if w:
        cv.drawRoundRect(rc, r, r, line(INK, w))


def circle(cv, x, y, r, c, w=8, a=255):
    cv.drawCircle(x, y, r, fill(c, a))
    if w:
        cv.drawCircle(x, y, r, line(INK, w))


def oval(cv, x, y, rx, ry, c, w=8, a=255):
    rc = skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry)
    cv.drawOval(rc, fill(c, a))
    if w:
        cv.drawOval(rc, line(INK, w))


def text(cv, s, x, y, size, c=(255, 255, 255), outline=0, oc=INK, rot=0, italic=False, center=True, a=255):
    f = skia.Font(FONT_I if italic else FONT, size)
    tw = f.measureText(s)
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    ox = -tw / 2 if center else 0
    if outline:
        cv.drawString(s, ox, size * 0.35, f, line(oc, outline, a))
    cv.drawString(s, ox, size * 0.35, f, fill(c, a))
    cv.restore()
    return tw


_DOTS = None


def halftone(cv, rect=(0, 0, W, H), a=34, c=None):
    """Printed-comic dot screen, denser toward the bottom."""
    global _DOTS
    if _DOTS is None:
        s = skia.Surface(W, H)
        k = s.getCanvas()
        k.clear(skia.ColorTRANSPARENT)
        step = 26
        for j in range(H // step + 2):
            for i in range(W // step + 2):
                x = i * step + (step / 2 if j % 2 else 0)
                y = j * step
                k.drawCircle(x, y, 1.5 + 7 * (y / H) ** 2, fill(INK))
        _DOTS = s.makeImageSnapshot()
    cv.save()
    cv.clipRect(skia.Rect.MakeXYWH(*rect))
    cv.drawImage(_DOTS, 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=a / 255))
    cv.restore()


def rays(cv, cx, cy, c1, c2, n=18, t=0.0, spin=8):
    cv.drawRect(skia.Rect.MakeXYWH(-600, -600, W + 1200, H + 1200), fill(c1))
    for i in range(n):
        a = math.radians(i * 360 / n + t * spin)
        b = a + math.radians(180 / n)
        shape(cv, path([(cx, cy), (cx + 2800 * math.cos(a), cy + 2800 * math.sin(a)),
                        (cx + 2800 * math.cos(b), cy + 2800 * math.sin(b))]), c2, 0)


def speedlines(cv, cx, cy, t, r0=520, n=44, c=INK, a=170):
    rnd = random.Random(int(t * 12))
    for i in range(n):
        an = rnd.random() * math.tau
        r = r0 * (0.9 + rnd.random() * 0.5)
        dx, dy = math.cos(an), math.sin(an)
        wd = 0.008 + rnd.random() * 0.014
        shape(cv, path([(cx + dx * r, cy + dy * r), (cx + math.cos(an - wd) * 2200, cy + math.sin(an - wd) * 2200),
                        (cx + math.cos(an + wd) * 2200, cy + math.sin(an + wd) * 2200)]), c, 0, a)


def burst(cv, x, y, rx, ry, c, n=16, t=0.0, w=10):
    pts = []
    for i in range(n * 2):
        a = i * math.pi / n + 0.05 * math.sin(t * 9)
        k = 1.0 if i % 2 == 0 else 0.72
        pts.append((x + math.cos(a) * rx * k, y + math.sin(a) * ry * k))
    shape(cv, path(pts), c, w)


def sfxword(cv, s, x, y, size, c, rot=-8, lt=1.0, shake=True):
    u = min(1.0, max(0.0, lt / 0.14))
    sc = 1.8 - 0.8 * u
    jit = (7 if int(lt * 24) % 2 else -7) if shake and lt < 0.45 else 0
    cv.save()
    cv.translate(x + jit, y)
    cv.scale(sc, sc)
    text(cv, s, 7, 10, size, INK, 30, INK, rot, True)
    text(cv, s, 0, 0, size, c, 22, INK, rot, True)
    cv.restore()


def bubble(cv, x, y, lines, size=58, tail=None, c=(255, 255, 255), tc=INK, lt=1.0):
    if lt < 0:
        return
    u = min(1.0, lt / 0.15)
    sc = 0.6 + 0.4 * u + 0.08 * math.sin(math.pi * u)
    f = skia.Font(FONT, size)
    wd = max(f.measureText(s) for s in lines) + 90
    ht = len(lines) * size * 1.18 + 60
    cv.save()
    cv.translate(x, y)
    cv.scale(sc, sc)
    if tail:
        tx, ty = tail[0] - x, tail[1] - y
        nx = max(-wd / 4, min(wd / 4, tx * 0.5))
        by = ht / 2 - 12 if ty > 0 else -ht / 2 + 12
        shape(cv, path([(nx - 36, by), (tx, ty), (nx + 36, by)]), c, 9)
    rrect(cv, -wd / 2, -ht / 2, wd, ht, min(70, ht / 2), c, 9)
    if tail:
        cv.drawPath(path([(nx - 29, by), (nx, by + (28 if ty > 0 else -28)), (nx + 29, by)]), fill(c))
    for i, s in enumerate(lines):
        text(cv, s, 0, -ht / 2 + 30 + size * 1.18 * (i + 0.5), size, tc)
    cv.restore()


def panel(cv, rect, fn, zoom=1.0, focus=None, tilt=0.0, border=12):
    """Draw fn(cv) (in 1080x1920 world coordinates) inside a framed panel, camera on `focus`."""
    x, y, wd, ht = rect
    fx, fy = focus or (x + wd / 2, y + ht / 2)
    cv.save()
    cv.translate(x + wd / 2, y + ht / 2)
    cv.rotate(tilt)
    cv.translate(-(x + wd / 2), -(y + ht / 2))
    rc = skia.Rect.MakeXYWH(x, y, wd, ht)
    cv.save()
    cv.clipRect(rc, True)
    cv.translate(x + wd / 2, y + ht / 2)
    cv.scale(zoom, zoom)
    cv.translate(-fx, -fy)
    fn(cv)
    cv.restore()
    cv.drawRect(rc, line(INK, border))
    cv.restore()


# ------------------------------------------------------------------ characters
def person(cv, who, x, y, s, t, expr='neutral', look=(0, 0), talk=False, pale=0.0, seed=0, body=True):
    """who: dict(skin, hair, shirt, style, ...). (x, y) = head centre, s = scale (head radius 170*s)."""
    cv.save()
    cv.translate(x, y + 5 * math.sin(t * 2.2 + seed))
    cv.scale(s, s)
    skin = tuple(int(a + (b - a) * pale) for a, b in zip(who['skin'], (226, 236, 248)))
    hair, style = who['hair'], who['style']
    dark = tuple(int(v * 0.78) for v in skin)
    # back hair
    if style == 'long':
        shape(cv, path([(-200, -60), (-160, -200), (0, -240), (160, -200), (205, -60), (235, 250), (265, 400),
                        (120, 380), (0, 300), (-120, 380), (-265, 400), (-230, 250)], smooth=True), hair, 10)
    if body:
        sh = who['shirt']
        shape(cv, path([(-90, 185), (-250, 250), (-330, 420), (-360, 900), (360, 900), (330, 420), (250, 250),
                        (90, 185)], smooth=False), sh, 10)
        shape(cv, path([(-52, 120), (-56, 215), (0, 250), (56, 215), (52, 120)]), skin, 8)
        if who.get('collar') == 'hoodie':
            shape(cv, path([(-105, 190), (-60, 270), (0, 285), (60, 270), (105, 190), (70, 175), (0, 245), (-70, 175)]),
                  tuple(int(v * 0.8) for v in sh), 8)
            for k in (-40, 40):
                cv.drawLine(k, 270, k * 1.2, 410, line((245, 245, 245), 12))
        elif who.get('collar') == 'vest':
            shape(cv, path([(-90, 185), (0, 380), (90, 185), (50, 180), (0, 245), (-50, 180)]), (250, 250, 250), 8)
            shape(cv, path([(-18, 248), (18, 248), (30, 370), (0, 410), (-30, 370)]), (220, 60, 70), 7)
        else:
            shape(cv, path([(-75, 185), (0, 300), (75, 185), (45, 180), (0, 245), (-45, 180)]), (250, 250, 250), 8)
            for k in (340, 420, 500):
                circle(cv, 0, k, 13, (255, 255, 255), 5)
    for k in (-1, 1):
        oval(cv, k * 168, 14, 36, 46, skin, 9)
        cv.drawArc(skia.Rect.MakeLTRB(k * 168 - 16, -6, k * 168 + 16, 36), 90 if k > 0 else -90, 180, False, line(dark, 6))
    shape(cv, path([(-166, -40), (-150, -150), (0, -186), (150, -150), (166, -40), (148, 82), (82, 156), (0, 180),
                    (-82, 156), (-148, 82)], smooth=True), skin, 10)
    # face
    wide = expr in ('shock', 'scared')
    blink = ((t + seed * 1.7) % 3.1) < 0.11 and not wide
    happy = expr in ('laugh',)
    lx, ly = look
    for k in (-1, 1):
        ex, ey = k * 68, -8
        if blink or happy:
            p = skia.Path()
            p.moveTo(ex - 36, ey + (6 if happy else 0))
            p.quadTo(ex, ey - 28 if happy else ey + 16, ex + 36, ey + (6 if happy else 0))
            cv.drawPath(p, line(INK, 11))
        else:
            ry = 52 if wide else 40
            if expr == 'smug':
                ry = 27
            oval(cv, ex, ey, 42, ry, (255, 255, 255), 8)
            jx = (random.Random(int(t * 14) + k).random() - 0.5) * 7 if expr == 'scared' else 0
            ir = 17 if wide else 25
            cv.save()
            cv.clipRect(skia.Rect.MakeLTRB(ex - 40, ey - ry + 3, ex + 40, ey + ry - 3))
            circle(cv, ex + lx * 17 + jx, ey + ly * 14, ir, who.get('iris', (80, 52, 34)), 4)
            circle(cv, ex + lx * 17 + jx, ey + ly * 14, ir * 0.52, INK, 0)
            circle(cv, ex + lx * 17 + jx - ir * 0.34, ey + ly * 14 - ir * 0.36, ir * 0.27, (255, 255, 255), 0)
            cv.restore()
            if style == 'long':
                for m in range(3):
                    cv.drawLine(ex + k * (20 + m * 9), ey - ry + 6 + m * 9, ex + k * (42 + m * 10), ey - ry - 8 + m * 13,
                                line(INK, 7))
        # brows (inner, outer heights)
        inner, outer = {'neutral': (0, 0), 'shock': (-34, -24), 'scared': (-34, 0), 'angry': (26, -14),
                        'sad': (-22, 10), 'smile': (-8, -6), 'laugh': (-20, -12), 'determined': (22, -10),
                        'smug': (14, -20), 'blush': (-20, 4)}.get(expr, (0, 0))
        cv.drawLine(k * 30, -70 + inner, k * 112, -74 + outer, line(who.get('brow', hair), 17))
    p = skia.Path()
    p.moveTo(6, 16)
    p.quadTo(26, 54, -4, 58)
    cv.drawPath(p, line(dark, 8))
    if who.get('freckles'):
        for k in (-1, 1):
            for dx, dy in ((0, 0), (22, 10), (-6, 20)):
                circle(cv, k * (96 + dx), 46 + dy, 5, (190, 110, 80), 0)
    if expr in ('blush', 'smile', 'laugh') or who.get('rosy'):
        for k in (-1, 1):
            oval(cv, k * 104, 58, 34, 18, (255, 90, 110), 0, 150 if expr == 'blush' else 90)
    # mouth
    my = 100
    opening = 0.0
    if talk:
        opening = 0.25 + 0.75 * abs(math.sin(t * 13 + seed))
    if expr in ('shock', 'scared'):
        oval(cv, 0, my + 12, 30, 42 if expr == 'shock' else 28, (110, 30, 45), 9)
        oval(cv, 0, my + 34 if expr == 'shock' else my + 26, 18, 11, (240, 110, 120), 0)
    elif expr == 'laugh' or (expr == 'smile' and talk):
        hh = 62 if expr == 'laugh' else 20 + 34 * opening
        p = skia.Path()
        p.moveTo(-62, my - 6)
        p.quadTo(0, my + 6, 62, my - 6)
        p.quadTo(0, my + hh * 1.7, -62, my - 6)
        shape(cv, p, (110, 30, 45), 9)
        cv.drawRoundRect(skia.Rect.MakeLTRB(-38, my - 1, 38, my + 13), 6, 6, fill((255, 255, 255)))
    elif talk:
        oval(cv, 0, my + 8, 34, 8 + 24 * opening, (110, 30, 45), 9)
    else:
        p = skia.Path()
        if expr in ('smile', 'blush'):
            p.moveTo(-48, my - 4)
            p.quadTo(0, my + 40, 48, my - 4)
        elif expr in ('sad', 'angry'):
            p.moveTo(-38, my + 20)
            p.quadTo(0, my - 14, 38, my + 20)
        elif expr == 'smug':
            p.moveTo(-42, my + 12)
            p.quadTo(16, my + 26, 54, my - 14)
        else:
            p.moveTo(-32, my + 8)
            p.quadTo(0, my + 2, 32, my + 8)
        cv.drawPath(p, line(INK, 10))
    if who.get('mustache'):
        shape(cv, path([(0, 68), (50, 62), (92, 98), (48, 90), (0, 92), (-48, 90), (-92, 98), (-50, 62)], smooth=True),
              hair, 7)
    # front hair
    if style == 'messy':
        shape(cv, path([(-178, 0), (-196, -120), (-150, -196), (-96, -196), (-80, -246), (-20, -210), (40, -252),
                        (78, -204), (150, -212), (150, -172), (200, -110), (176, 0), (150, -90), (96, -92),
                        (84, -132), (30, -84), (10, -130), (-60, -76), (-70, -120), (-140, -74)]), hair, 10)
    elif style == 'long':
        shape(cv, path([(-184, 70), (-200, -90), (-130, -205), (0, -230), (130, -205), (200, -90), (184, 70),
                        (152, -30), (120, -92), (60, -84), (20, -140), (-30, -96), (-110, -62), (-152, -26)],
                       smooth=True), hair, 10)
        circle(cv, 128, -168, 30, (255, 92, 150), 8)
    elif style == 'side':
        shape(cv, path([(-176, 8), (-186, -100), (-120, -186), (20, -206), (140, -172), (188, -90), (176, 8),
                        (150, -70), (110, -116), (-10, -134), (-70, -108), (-140, -78)], smooth=True), hair, 10)
    elif style == 'bun':
        circle(cv, 0, -232, 62, hair, 10)
        shape(cv, path([(-176, -6), (-176, -130), (-90, -204), (90, -204), (176, -130), (176, -6), (130, -104),
                        (0, -132), (-130, -104)], smooth=True), hair, 10)
    elif style == 'cap':
        shape(cv, path([(-178, -60), (-150, -190), (0, -228), (150, -190), (178, -60), (0, -108)], smooth=True),
              who.get('cap', (60, 170, 90)), 10)
    if who.get('glasses'):
        for k in (-1, 1):
            cv.drawRoundRect(skia.Rect.MakeLTRB(k * 68 - 58, -58, k * 68 + 58, 42), 30, 30, fill((200, 235, 255), 55))
            cv.drawRoundRect(skia.Rect.MakeLTRB(k * 68 - 58, -58, k * 68 + 58, 42), 30, 30, line(INK, 11))
        cv.drawLine(-12, -22, 12, -22, line(INK, 11))
    if expr in ('scared', 'shock'):
        d = (t * 0.9 + seed) % 1.0
        sy = -100 + 90 * d
        p = skia.Path()
        p.moveTo(188, sy - 46)
        p.quadTo(222, sy + 8, 188, sy + 16)
        p.quadTo(154, sy + 8, 188, sy - 46)
        shape(cv, p, (120, 205, 255), 7)
    cv.restore()


def arm(cv, p0, p1, sleeve, skin, w=92, bend=80, hand=True, point=False):
    """Arm from shoulder p0 to hand p1 (world coords)."""
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + bend
    p = skia.Path()
    p.moveTo(*p0)
    p.quadTo(mx, my, *p1)
    cv.drawPath(p, line(INK, w + 18))
    cv.drawPath(p, line(sleeve, w))
    if hand:
        r = w * 0.56
        if point:
            a = math.atan2(p1[1] - my, p1[0] - mx)
            q = (p1[0] + math.cos(a) * r * 2.1, p1[1] + math.sin(a) * r * 2.1)
            cv.drawLine(*p1, *q, line(INK, r * 0.8 + 14))
            cv.drawLine(*p1, *q, line(skin, r * 0.8))
        circle(cv, p1[0], p1[1], r, skin, 9)


# ------------------------------------------------------------------ page + video
def render(shots, story_dir, out, stills=None):
    """shots: list of (start, fn). stills: list of times -> save PNGs instead of the video."""
    import json
    tm = json.load(open(os.path.join(story_dir, 'timings.json')))
    words = compose.words(tm)
    total = tm['duration']
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()

    def frame(t):
        i = 0
        for k, (s, _) in enumerate(shots):
            if t >= s:
                i = k
        s, fn = shots[i]
        dur = (shots[i + 1][0] if i + 1 < len(shots) else total) - s
        lt = t - s
        cv.clear(C((255, 250, 240)))
        cv.save()
        if i and lt < 0.17:  # slam in, alternating direction
            u = 1 - (1 - lt / 0.17) ** 3
            mode = i % 3
            if mode == 0:
                k = 1.22 - 0.22 * u
                cv.translate(W / 2, H / 2)
                cv.scale(k, k)
                cv.rotate((1 - u) * 3)
                cv.translate(-W / 2, -H / 2)
            elif mode == 1:
                cv.translate((1 - u) * W * 0.45, 0)
            else:
                cv.translate(0, (1 - u) * H * 0.3)
        fn(cv, t, lt, dur)
        cv.restore()
        compose.draw_caption(cv, t, words)

    if stills is not None:
        os.makedirs(out, exist_ok=True)
        for t in stills:
            frame(t)
            surf.makeImageSnapshot().save(os.path.join(out, f's_{t:06.2f}.png'), skia.kPNG)
        return
    tmp = out[:-4] + '.part.mp4'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-i', os.path.join(story_dir, 'mix.wav'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '21',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(total * FPS)
    for i in range(n):
        frame(i / FPS)
        p.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit('ffmpeg failed')
    os.replace(tmp, out)
    print('wrote', out, n, 'frames')
