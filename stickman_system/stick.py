"""Reusable stickman series engine (skia).

Everything is a pure function of time so any frame can be drawn on its own.
World units are pixels of a 1080x1920 vertical frame.
"""
import math, random
import numpy as np
import skia

W, H = 1080, 1920
FPS = 60

FONT_DIR = '/usr/share/fonts/'
TF_CAPTION = skia.Typeface.MakeFromFile(FONT_DIR + 'opentype/inter/InterDisplay-Black.otf')
TF_TITLE = skia.Typeface.MakeFromFile(FONT_DIR + 'truetype/google-fonts/ofl/anton/Anton-Regular.ttf')
TF_LABEL = skia.Typeface.MakeFromFile(FONT_DIR + 'opentype/inter/Inter-ExtraBold.otf')

# ---------------------------------------------------------------- palette
INK = '#14151a'
SKIN = '#f3ede2'
GER = '#7d8478'      # field grey uniform
GER_HELM = '#5f665d'
SOV = '#8a7d4f'      # Soviet khaki
SOV_HELM = '#55663a'
STAR = '#d42f2f'
WOOD = '#7a4b2a'
STEEL = '#2a2c30'


def C(h, a=1.0):
    h = h.lstrip('#')
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), max(0, min(255, int(round(a * 255)))))


def mix(h1, h2, t):
    a = [int(h1.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(h2.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    return '#%02x%02x%02x' % tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def shade(h, f):
    return mix(h, '#000000', f) if f > 0 else mix(h, '#ffffff', -f)


def paint(color='#ffffff', a=1.0, stroke=None, cap='round', blur=None, blend=None, shader=None):
    p = skia.Paint(AntiAlias=True)
    p.setColor(C(color, a))
    if stroke is not None:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap if cap == 'round' else skia.Paint.kButt_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if blend == 'add':
        p.setBlendMode(skia.BlendMode.kPlus)
    elif blend == 'screen':
        p.setBlendMode(skia.BlendMode.kScreen)
    elif blend == 'multiply':
        p.setBlendMode(skia.BlendMode.kMultiply)
    if shader is not None:
        p.setShader(shader)
    return p


def radial(x, y, r, stops):
    """stops: list of (pos, color_hex, alpha)."""
    return skia.GradientShader.MakeRadial(skia.Point(x, y), max(r, 0.1), [C(c, a) for _, c, a in stops], [s for s, _, _ in stops])


def linear(x0, y0, x1, y1, stops):
    return skia.GradientShader.MakeLinear([skia.Point(x0, y0), skia.Point(x1, y1)], [C(c, a) for _, c, a in stops], [s for s, _, _ in stops])


# ---------------------------------------------------------------- timing helpers
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def seg(t, a, b):
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)


def lerp(a, b, t):
    return a + (b - a) * t


def e_out(t):
    return 1 - (1 - t) ** 3


def e_in(t):
    return t ** 3


def e_io(t):
    return 0.5 - 0.5 * math.cos(math.pi * clamp(t))


def e_back(t, k=1.7):
    t = clamp(t)
    return 1 + (k + 1) * (t - 1) ** 3 + k * (t - 1) ** 2


def wobble(t, seed=0, freq=1.0):
    """Smooth pseudo-noise in [-1, 1]."""
    r = random.Random(seed)
    s = 0.0
    for i in range(4):
        f = freq * (0.6 + r.random() * 1.6) * (1.7 ** i)
        s += math.sin(t * f * 2 * math.pi + r.random() * 6.283) / (1.6 ** i)
    return s / 1.9


# ---------------------------------------------------------------- camera
class Cam:
    """World->screen. (cx, cy) world point at screen center, zoom z, rotation rot (deg)."""

    def __init__(self, cx=W / 2, cy=H / 2, z=1.0, rot=0.0):
        self.cx, self.cy, self.z, self.rot = cx, cy, z, rot
        self.sx = self.sy = 0.0

    def shake(self, amount, t, seed=1):
        self.sx += amount * wobble(t, seed, 9.0)
        self.sy += amount * wobble(t, seed + 7, 9.0)
        self.rot += amount * 0.02 * wobble(t, seed + 3, 7.0)

    def apply(self, cv, depth=1.0):
        """depth<1 gives parallax (far layers move less)."""
        cv.translate(W / 2 + self.sx, H / 2 + self.sy)
        z = 1 + (self.z - 1) * depth
        cv.scale(z, z)
        cv.rotate(self.rot)
        cv.translate(-(W / 2 + (self.cx - W / 2) * depth), -(H / 2 + (self.cy - H / 2) * depth))


def shake_from(events, t, decay=0.45):
    """events: list of (time, strength). Returns current shake amplitude."""
    a = 0.0
    for t0, s in events:
        if t >= t0:
            a += s * math.exp(-(t - t0) / decay * 3.0)
    return a


# ---------------------------------------------------------------- stickman
BONES = dict(torso=100, neck=12, head=34, upper=54, fore=52, thigh=64, shin=62)


def _dir(a, f):
    return f * math.sin(a), math.cos(a)


def ik2(sx, sy, tx, ty, l1, l2, bend):
    """Two-bone IK. Returns elbow point. bend=+1/-1 picks the side."""
    dx, dy = tx - sx, ty - sy
    d = math.hypot(dx, dy)
    d = max(1e-3, min(d, l1 + l2 - 1e-3))
    a = math.atan2(dy, dx)
    cosb = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
    b = math.acos(cosb) * bend
    return sx + l1 * math.cos(a + b), sy + l1 * math.sin(a + b)


def standing():
    return dict(lean=0.04, head=0.0, crouch=0.0,
                arm_f=(0.18, 0.25), arm_b=(-0.12, 0.2),
                leg_f=(0.10, 0.05), leg_b=(-0.10, 0.05))


def walk_pose(phase, amp=1.0, lean=0.08):
    s = math.sin(phase * 2 * math.pi)
    c = math.cos(phase * 2 * math.pi)
    p = standing()
    p['lean'] = lean
    p['leg_f'] = (0.42 * amp * s, 0.15 + 0.55 * amp * max(0.0, -c))
    p['leg_b'] = (-0.42 * amp * s, 0.15 + 0.55 * amp * max(0.0, c))
    p['arm_f'] = (-0.45 * amp * s, 0.35)
    p['arm_b'] = (0.45 * amp * s, 0.35)
    p['bob'] = -6 * amp * abs(c)
    return p


def run_pose(phase, amp=1.0):
    s = math.sin(phase * 2 * math.pi)
    c = math.cos(phase * 2 * math.pi)
    p = standing()
    p['lean'] = 0.32
    p['leg_f'] = (0.85 * amp * s + 0.1, 0.2 + 1.2 * amp * max(0.0, -c))
    p['leg_b'] = (-0.85 * amp * s + 0.1, 0.2 + 1.2 * amp * max(0.0, c))
    p['arm_f'] = (-0.9 * amp * s, 1.3)
    p['arm_b'] = (0.9 * amp * s, 1.3)
    p['bob'] = -14 * amp * abs(c)
    return p


def hands_up_pose(phase=0.0, amp=0.6):
    p = walk_pose(phase, amp, lean=0.12)
    p['arm_f'] = (2.75, 0.35)
    p['arm_b'] = (2.95, 0.25)
    p['head'] = 0.25
    return p


def huddle_pose(t=0.0, seed=0):
    p = standing()
    j = 0.03 * wobble(t, seed, 7.0)
    p['lean'] = 0.32 + j
    p['head'] = 0.30
    p['crouch'] = 40
    p['leg_f'] = (0.55, 1.05)
    p['leg_b'] = (0.35, 0.95)
    p['arm_f'] = (1.1 + j, 1.9)
    p['arm_b'] = (0.9 - j, 2.0)
    return p


def sit_pose(t=0.0, seed=0):
    p = standing()
    j = 0.03 * wobble(t, seed, 8.0)
    p['lean'] = 0.22 + j
    p['head'] = 0.28
    p['crouch'] = 62
    p['leg_f'] = (1.45, 2.1)
    p['leg_b'] = (1.25, 2.0)
    p['arm_f'] = (1.05 + j * 2, 1.8)
    p['arm_b'] = (0.95, 1.9)
    return p


class Fig:
    """A stickman. (x, y) is the hip in world space; s is scale; face=+1 right, -1 left."""

    def __init__(self, x, y, s=1.0, face=1, uniform=GER, helmet='ger', weapon=None,
                 eyes='open', mouth='flat', brow=0.0, look=0.0, hollow=0.0, rim=None, pose=None, alpha=1.0, mono=None, hat_col=None):
        self.x, self.y, self.s, self.face = x, y, s, face
        self.uniform, self.helmet, self.weapon = uniform, helmet, weapon
        self.eyes, self.mouth, self.brow, self.look, self.hollow = eyes, mouth, brow, look, hollow
        self.rim = rim
        self.pose = pose or standing()
        self.alpha = alpha
        self.ink, self.skin, self.hat_col = INK, SKIN, hat_col
        if mono:
            self.uniform = mono; self.skin = mono; self.ink = shade(mono, 0.45); self.hat_col = mono
        self.hand_f = None   # optional IK targets (world)
        self.hand_b = None
        self.aim = None      # rifle aim angle (radians, 0 = facing direction)
        self.recoil = 0.0
        self.muzzle = None   # filled after draw
        self.rot = 0.0       # whole-body rotation (falls), radians
        self.pivot = None

    # -- geometry
    def joints(self):
        s, f, p = self.s, self.face, self.pose
        B = {k: v * s for k, v in BONES.items()}
        hx, hy = self.x, self.y + p.get('crouch', 0) * s + p.get('bob', 0) * s
        lean = p['lean']
        nx, ny = hx + f * math.sin(lean) * B['torso'], hy - math.cos(lean) * B['torso']
        shx, shy = hx + f * math.sin(lean) * (B['torso'] - 10 * s), hy - math.cos(lean) * (B['torso'] - 10 * s)
        ha = lean + p.get('head', 0)
        hcx = nx + f * math.sin(ha) * (B['neck'] + B['head'])
        hcy = ny - math.cos(ha) * (B['neck'] + B['head'])
        J = dict(hip=(hx, hy), neck=(nx, ny), sh=(shx, shy), head=(hcx, hcy))
        for side in ('f', 'b'):
            ha_, kb = p['leg_' + side]
            kx, ky = hx + _dir(ha_, f)[0] * B['thigh'], hy + _dir(ha_, f)[1] * B['thigh']
            ax, ay = kx + _dir(ha_ - kb, f)[0] * B['shin'], ky + _dir(ha_ - kb, f)[1] * B['shin']
            J['knee_' + side], J['ankle_' + side] = (kx, ky), (ax, ay)
        return J, B

    def arm_points(self, J, B, side):
        f = self.face
        sx, sy = J['sh']
        tgt = self.hand_f if side == 'f' else self.hand_b
        if tgt is not None:
            ex, ey = ik2(sx, sy, tgt[0], tgt[1], B['upper'], B['fore'], f)
            return (ex, ey), tgt
        a, el = self.pose['arm_' + side]
        ex, ey = sx + _dir(a, f)[0] * B['upper'], sy + _dir(a, f)[1] * B['upper']
        hx, hy = ex + _dir(a + el, f)[0] * B['fore'], ey + _dir(a + el, f)[1] * B['fore']
        return (ex, ey), (hx, hy)

    # -- drawing
    def _limb(self, cv, pts, color, w, o):
        path = skia.Path()
        path.moveTo(*pts[0])
        for q in pts[1:]:
            path.lineTo(*q)
        if self.rim:
            cv.drawPath(path, paint(self.rim, 0.55 * self.alpha, stroke=w + 2 * o + 5 * self.s))
        cv.drawPath(path, paint(self.ink, self.alpha, stroke=w + 2 * o))
        cv.drawPath(path, paint(color, self.alpha, stroke=w))

    def draw(self, cv):
        cv.save()
        if self.rot:
            px, py = self.pivot or (self.x, self.y)
            cv.translate(px, py)
            cv.rotate(math.degrees(self.rot))
            cv.translate(-px, -py)
        J, B = self.joints()
        s, f = self.s, self.face
        w, o = 13 * s, 3.2 * s
        back = shade(self.uniform, 0.22)
        # rifle aim: put both hands on the rifle
        rifle = None
        if self.weapon and self.aim is not None:
            ang = self.aim
            dx, dy = f * math.cos(ang), math.sin(ang)
            bx = J['sh'][0] + f * 6 * s - dx * (14 + self.recoil * 14) * s
            by = J['sh'][1] + 10 * s - dy * (14 + self.recoil * 14) * s
            L = (168 if self.weapon == 'rifle' else 120) * s
            rifle = (bx, by, dx, dy, L)
            self.hand_b = (bx + dx * 34 * s, by + dy * 34 * s + 6 * s)
            self.hand_f = (bx + dx * (92 if self.weapon == 'rifle' else 70) * s, by + dy * (92 if self.weapon == 'rifle' else 70) * s + 4 * s)
        # back leg & arm
        self._limb(cv, [J['hip'], J['knee_b'], J['ankle_b']], back, w, o)
        self._boot(cv, J['ankle_b'], J['knee_b'], back)
        eb, hb = self.arm_points(J, B, 'b')
        self._limb(cv, [J['sh'], eb, hb], back, w, o)
        cv.drawCircle(*hb, 7.5 * s, paint(self.ink, self.alpha))
        cv.drawCircle(*hb, 5.2 * s, paint(shade(self.skin, 0.15), self.alpha))
        # torso
        self._limb(cv, [J['hip'], J['neck']], self.uniform, w * 1.55, o)
        # belt
        bx_, by_ = lerp(J['hip'][0], J['neck'][0], 0.18), lerp(J['hip'][1], J['neck'][1], 0.18)
        cv.drawCircle(bx_, by_, 5.5 * s, paint(self.ink, self.alpha))
        # front leg
        self._limb(cv, [J['hip'], J['knee_f'], J['ankle_f']], self.uniform, w, o)
        self._boot(cv, J['ankle_f'], J['knee_f'], self.uniform)
        # head
        self._head(cv, J, B)
        # rifle
        if rifle:
            self.muzzle = self._rifle(cv, *rifle)
        elif self.weapon == 'rifle_slung':
            nx, ny = J['neck']; hx, hy = J['hip']
            self._rifle(cv, hx - f * 26 * s, hy - 10 * s, f * 0.35, -0.94, 150 * s, slung=True)
        # front arm
        ef, hf = self.arm_points(J, B, 'f')
        self._limb(cv, [J['sh'], ef, hf], self.uniform, w, o)
        cv.drawCircle(*hf, 7.5 * s, paint(self.ink, self.alpha))
        cv.drawCircle(*hf, 5.2 * s, paint(self.skin, self.alpha))
        cv.restore()
        self.J = J

    def _boot(self, cv, ankle, knee, color):
        s, f = self.s, self.face
        ax, ay = ankle
        p = skia.Path()
        p.moveTo(ax - f * 4 * s, ay)
        p.lineTo(ax + f * 17 * s, ay + 3 * s)
        cv.drawPath(p, paint(self.ink, self.alpha, stroke=14 * s))

    def _head(self, cv, J, B):
        s, f = self.s, self.face
        cx, cy = J['head']
        r = B['head']
        a = self.alpha
        if self.rim:
            cv.drawCircle(cx, cy, r + 6 * s, paint(self.rim, 0.5 * a))
        cv.drawCircle(cx, cy, r + 3.5 * s, paint(self.ink, a))
        cv.drawCircle(cx, cy, r, paint(self.skin, a))
        # face
        ex0 = cx + f * r * 0.30
        ey = cy + r * 0.06
        gap = r * 0.36
        lk = self.look * r * 0.08
        for i, sgn in enumerate((-1, 1)):
            exx = ex0 + sgn * gap / 2 * (0.78 if (sgn == -f) else 1.0)
            if self.hollow > 0:
                cv.drawOval(skia.Rect.MakeXYWH(exx - 7 * s, ey + 2 * s, 14 * s, 10 * s), paint('#6b5f66', 0.5 * self.hollow * a, blur=2 * s))
            if self.eyes == 'dead':
                for d in (-1, 1):
                    cv.drawLine(exx - 5 * s, ey - 5 * s * d, exx + 5 * s, ey + 5 * s * d, paint(self.ink, a, stroke=3.2 * s))
            elif self.eyes == 'closed':
                p = skia.Path(); p.moveTo(exx - 5 * s, ey + 1 * s); p.quadTo(exx, ey + 5 * s, exx + 5 * s, ey + 1 * s)
                cv.drawPath(p, paint(self.ink, a, stroke=3.2 * s))
            elif self.eyes == 'wide':
                cv.drawCircle(exx, ey, 7.2 * s, paint('#ffffff', a))
                cv.drawCircle(exx, ey, 7.2 * s, paint(self.ink, a, stroke=2.4 * s))
                cv.drawCircle(exx + f * 1.5 * s + lk, ey, 3.2 * s, paint(self.ink, a))
            elif self.eyes == 'tired':
                cv.drawOval(skia.Rect.MakeXYWH(exx - 4 * s + lk, ey - 2 * s, 8 * s, 8.5 * s), paint(self.ink, a))
                cv.drawLine(exx - 6 * s, ey - 2.5 * s, exx + 6 * s, ey - 1.0 * s, paint(self.skin, a, stroke=3.5 * s))
            else:
                cv.drawOval(skia.Rect.MakeXYWH(exx - 4.2 * s + lk, ey - 7 * s, 8.4 * s, 13 * s), paint(self.ink, a))
                cv.drawCircle(exx - 1 * s + lk, ey - 3 * s, 1.6 * s, paint('#ffffff', 0.9 * a))
            # brow
            b = self.brow * sgn * f
            by = ey - 13 * s
            cv.drawLine(exx - 6 * s, by - b * 4 * s, exx + 6 * s, by + b * 4 * s, paint(self.ink, a, stroke=3.0 * s))
        mx, my = cx + f * r * 0.30, cy + r * 0.56
        m = self.mouth
        if m == 'flat':
            cv.drawLine(mx - 7 * s, my, mx + 7 * s, my, paint(self.ink, a, stroke=3 * s))
        elif m == 'open':
            cv.drawOval(skia.Rect.MakeXYWH(mx - 6 * s, my - 6 * s, 12 * s, 13 * s), paint(self.ink, a))
        elif m == 'grit':
            cv.drawRect(skia.Rect.MakeXYWH(mx - 9 * s, my - 4 * s, 18 * s, 8 * s), paint('#ffffff', a))
            cv.drawRect(skia.Rect.MakeXYWH(mx - 9 * s, my - 4 * s, 18 * s, 8 * s), paint(self.ink, a, stroke=2.4 * s))
            cv.drawLine(mx - 9 * s, my, mx + 9 * s, my, paint(self.ink, a, stroke=1.6 * s))
        elif m == 'frown':
            p = skia.Path(); p.moveTo(mx - 7 * s, my + 3 * s); p.quadTo(mx, my - 4 * s, mx + 7 * s, my + 3 * s)
            cv.drawPath(p, paint(self.ink, a, stroke=3 * s))
        elif m == 'smile':
            p = skia.Path(); p.moveTo(mx - 8 * s, my - 2 * s); p.quadTo(mx, my + 7 * s, mx + 8 * s, my - 2 * s)
            cv.drawPath(p, paint(self.ink, a, stroke=3 * s))
        self._hat(cv, cx, cy, r)

    def _hat(self, cv, cx, cy, r):
        s, f, a = self.s, self.face, self.alpha
        h = self.helmet
        if h is None:
            return
        p = skia.Path()
        if h == 'ger':
            p.moveTo(cx + f * 1.04 * r, cy - 0.28 * r)
            p.cubicTo(cx + f * 1.0 * r, cy - 1.52 * r, cx - f * 1.08 * r, cy - 1.52 * r, cx - f * 1.04 * r, cy - 0.20 * r)
            p.lineTo(cx - f * 1.28 * r, cy + 0.24 * r)
            p.lineTo(cx - f * 0.98 * r, cy + 0.22 * r)
            p.lineTo(cx - f * 0.86 * r, cy - 0.08 * r)
            p.lineTo(cx + f * 1.14 * r, cy - 0.15 * r)
            p.close()
            col = GER_HELM
        elif h == 'sov':
            p.moveTo(cx + f * 1.12 * r, cy - 0.20 * r)
            p.cubicTo(cx + f * 1.08 * r, cy - 1.52 * r, cx - f * 1.12 * r, cy - 1.52 * r, cx - f * 1.10 * r, cy - 0.12 * r)
            p.lineTo(cx - f * 1.22 * r, cy - 0.02 * r)
            p.lineTo(cx + f * 1.24 * r, cy - 0.08 * r)
            p.close()
            col = SOV_HELM
        elif h == 'ushanka':
            p.moveTo(cx + f * 1.10 * r, cy - 0.34 * r)
            p.cubicTo(cx + f * 1.15 * r, cy - 1.62 * r, cx - f * 1.2 * r, cy - 1.62 * r, cx - f * 1.12 * r, cy - 0.26 * r)
            p.lineTo(cx - f * 0.98 * r, cy + 0.66 * r)
            p.lineTo(cx - f * 0.50 * r, cy + 0.66 * r)
            p.lineTo(cx - f * 0.45 * r, cy - 0.22 * r)
            p.close()
            col = '#6d5a45'
        elif h == 'hair':
            p.moveTo(cx + f * 0.92 * r, cy - 0.50 * r)
            p.cubicTo(cx + f * 0.9 * r, cy - 1.38 * r, cx - f * 1.18 * r, cy - 1.38 * r, cx - f * 1.06 * r, cy + 0.18 * r)
            p.lineTo(cx - f * 0.74 * r, cy + 0.12 * r)
            p.cubicTo(cx - f * 0.62 * r, cy - 0.55 * r, cx + f * 0.2 * r, cy - 0.72 * r, cx + f * 0.92 * r, cy - 0.50 * r)
            p.close()
            col = '#2b2118'
        elif h == 'tophat':
            p.moveTo(cx - f * 0.72 * r, cy - 0.78 * r); p.lineTo(cx - f * 0.62 * r, cy - 2.0 * r)
            p.lineTo(cx + f * 0.78 * r, cy - 2.0 * r); p.lineTo(cx + f * 0.82 * r, cy - 0.80 * r); p.close()
            col = '#1d1c22'
        elif h == 'cap':  # 1910s flat cap with a brim on the face side
            p.moveTo(cx - f * 1.04 * r, cy - 0.30 * r)
            p.cubicTo(cx - f * 1.02 * r, cy - 1.42 * r, cx + f * 0.92 * r, cy - 1.46 * r, cx + f * 1.02 * r, cy - 0.52 * r)
            p.lineTo(cx + f * 1.58 * r, cy - 0.40 * r)
            p.lineTo(cx + f * 1.52 * r, cy - 0.24 * r)
            p.lineTo(cx - f * 1.02 * r, cy - 0.18 * r)
            p.close()
            col = '#4a4038'
        elif h == 'pillow':
            p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - 1.35 * r, cy - 1.62 * r, 2.7 * r, 0.95 * r), 0.4 * r, 0.4 * r))
            col = '#f1ece0'
        else:
            return
        if self.hat_col:
            col = self.hat_col
        cv.drawPath(p, paint(col, a))
        cv.drawPath(p, paint(self.ink, a, stroke=3.6 * s))
        if h == 'tophat':
            cv.drawLine(cx - f * 1.15 * r, cy - 0.76 * r, cx + f * 1.2 * r, cy - 0.80 * r, paint(self.ink, a, stroke=9 * s))
            cv.drawLine(cx - f * 0.66 * r, cy - 1.0 * r, cx + f * 0.8 * r, cy - 1.0 * r, paint('#7a2a2a', a, stroke=5 * s))
        if h == 'pillow':
            for d in (-1, 1):
                cv.drawLine(cx + d * 0.95 * r, cy - 0.75 * r, cx + d * 0.62 * r, cy + 0.98 * r, paint('#e8e0cc', a, stroke=4 * s))
            cv.drawLine(cx - 0.62 * r, cy + 0.98 * r, cx + 0.62 * r, cy + 0.98 * r, paint('#e8e0cc', a, stroke=4 * s))
        if h in ('ger', 'sov', 'ushanka'):
            hl = skia.Path()
            hl.moveTo(cx - f * 0.45 * r, cy - 1.10 * r)
            hl.quadTo(cx + f * 0.1 * r, cy - 1.27 * r, cx + f * 0.55 * r, cy - 1.0 * r)
            cv.drawPath(hl, paint('#ffffff', 0.22 * a, stroke=4 * s))
        if h in ('sov', 'ushanka'):
            star(cv, cx + f * (0.15 if h == 'sov' else 0.55) * r, cy - (0.72 if h == 'sov' else 0.88) * r, 0.24 * r, STAR, a)

    def _rifle(self, cv, bx, by, dx, dy, L, slung=False):
        s, a = self.s, self.alpha
        def pt(d):
            return bx + dx * d, by + dy * d
        if self.weapon in ('rifle', 'rifle_slung') or slung:
            cv.drawLine(*pt(0), *pt(L * 0.62), paint(self.ink, a, stroke=13 * s))
            cv.drawLine(*pt(0), *pt(L * 0.62), paint(WOOD, a, stroke=8.5 * s))
            cv.drawLine(*pt(L * 0.55), *pt(L), paint(self.ink, a, stroke=7 * s))
            cv.drawLine(*pt(L * 0.55), *pt(L), paint(STEEL, a, stroke=3.5 * s))
        else:  # smg with drum
            cv.drawLine(*pt(0), *pt(L * 0.45), paint(self.ink, a, stroke=13 * s))
            cv.drawLine(*pt(0), *pt(L * 0.45), paint(WOOD, a, stroke=8.5 * s))
            cv.drawLine(*pt(L * 0.4), *pt(L), paint(self.ink, a, stroke=10 * s))
            cv.drawLine(*pt(L * 0.4), *pt(L), paint(STEEL, a, stroke=6 * s))
            mx, my = pt(L * 0.55)
            cv.drawCircle(mx - dy * 14 * s, my + dx * 14 * s, 13 * s, paint(self.ink, a))
            cv.drawCircle(mx - dy * 14 * s, my + dx * 14 * s, 9.5 * s, paint(STEEL, a))
        return pt(L + 4 * s)


def star(cv, x, y, r, color, a=1.0):
    p = skia.Path()
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        q = (x + rr * math.cos(ang), y + rr * math.sin(ang))
        (p.moveTo if i == 0 else p.lineTo)(*q)
    p.close()
    cv.drawPath(p, paint(color, a))


# ---------------------------------------------------------------- effects (stateless)
def explosion(cv, t, t0, x, y, k=1.0, seed=0, smoke_col='#3a3632'):
    dt = t - t0
    if dt < 0 or dt > 4.5:
        return
    r = random.Random(seed)
    # smoke (behind)
    for i in range(14):
        a0 = r.random() * 6.283
        sp = (60 + r.random() * 120) * k
        life = 2.5 + r.random() * 2
        u = clamp(dt / life)
        if u >= 1:
            continue
        px = x + math.cos(a0) * sp * e_out(u) * 1.2 + 30 * k * math.sin(dt * 0.8 + i)
        py = y + math.sin(a0) * sp * 0.5 * e_out(u) - (90 + r.random() * 160) * k * u
        rad = (40 + r.random() * 50) * k * (0.5 + 1.6 * e_out(u))
        al = 0.75 * (1 - u) * clamp(dt / 0.25)
        cv.drawCircle(px, py, rad, paint(smoke_col, al, blur=min(26, rad * 0.35)))
    # fireball
    if dt < 1.1:
        u = dt / 1.1
        for i in range(9):
            a0 = r.random() * 6.283
            d = (20 + r.random() * 70) * k * e_out(min(1, dt / 0.35))
            rad = (55 + r.random() * 45) * k * (0.6 + 0.8 * e_out(min(1, dt / 0.3))) * (1 - 0.6 * u)
            col = mix('#fff2b0', '#e0521b', clamp(dt / 0.45))
            col = mix(col, '#5a2a18', clamp((dt - 0.45) / 0.6))
            cv.drawCircle(x + math.cos(a0) * d, y + math.sin(a0) * d - 40 * k * u, rad, paint(col, 0.95 * (1 - u ** 2), blur=rad * 0.18))
    # flash
    if dt < 0.45:
        u = dt / 0.45
        R = 380 * k * (0.6 + 0.8 * u)
        cv.drawCircle(x, y, R, paint(shader=radial(x, y, R, [(0, '#fffbe6', 0.9 * (1 - u)), (0.35, '#ffb347', 0.45 * (1 - u)), (1, '#ff6a00', 0)]), blend='add'))
    # shockwave
    if dt < 0.5:
        u = dt / 0.5
        cv.drawCircle(x, y, 40 * k + 320 * k * e_out(u), paint('#fff0d0', 0.55 * (1 - u), stroke=14 * k * (1 - u) + 1))
    # debris
    for i in range(22):
        a0 = -math.pi / 2 + (r.random() - 0.5) * 2.6
        sp = (500 + r.random() * 900) * k
        vx, vy = math.cos(a0) * sp, math.sin(a0) * sp
        px, py = x + vx * dt, y + vy * dt + 0.5 * 1900 * k * dt * dt
        if dt > 2.2 or py > y + 400 * k:
            continue
        sz = (6 + r.random() * 12) * k
        cv.save(); cv.translate(px, py); cv.rotate(dt * (200 + r.random() * 500))
        cv.drawRect(skia.Rect.MakeXYWH(-sz / 2, -sz / 2, sz, sz * 0.7), paint('#1d1b19', 0.95))
        cv.restore()
    # sparks
    for i in range(26):
        a0 = r.random() * 6.283
        sp = (700 + r.random() * 900) * k
        life = 0.35 + r.random() * 0.4
        if dt > life:
            continue
        vx, vy = math.cos(a0) * sp, math.sin(a0) * sp
        px, py = x + vx * dt, y + vy * dt + 900 * dt * dt
        cv.drawLine(px, py, px - vx * 0.025, py - vy * 0.025, paint('#ffd27a', 1 - dt / life, stroke=3.2 * k, blend='add'))


def muzzle_flash(cv, t, t0, x, y, ang, k=1.0, tracer=True):
    dt = t - t0
    if dt < 0 or dt > 0.4:
        return
    if dt < 0.07:
        u = dt / 0.07
        cv.save(); cv.translate(x, y); cv.rotate(math.degrees(ang))
        p = skia.Path()
        L = 46 * k * (1 - 0.3 * u)
        p.moveTo(0, -9 * k); p.lineTo(L, 0); p.lineTo(0, 9 * k); p.lineTo(L * 0.35, 0); p.close()
        cv.drawPath(p, paint('#fff4c2', 1.0, blend='add'))
        cv.restore()
        cv.drawCircle(x, y, 70 * k, paint(shader=radial(x, y, 70 * k, [(0, '#ffe7a0', 0.8), (1, '#ff9a2a', 0)]), blend='add'))
    if tracer and dt < 0.3:
        d0, d1 = 3200 * dt * k, 3200 * dt * k + 160 * k
        c, s_ = math.cos(ang), math.sin(ang)
        cv.drawLine(x + c * d0, y + s_ * d0, x + c * d1, y + s_ * d1, paint('#ffe9a8', 0.9 * (1 - dt / 0.3), stroke=4 * k, blend='add'))


def smoke_column(cv, t, x, y, k=1.0, seed=0, col='#2b2a29', a=0.55, drift=40):
    r = random.Random(seed)
    n = 14
    for i in range(n):
        ph = (t * 0.12 + i / n + r.random() * 0.02) % 1.0
        px = x + drift * k * ph * 3 + 18 * k * math.sin(ph * 9 + i)
        py = y - ph * 900 * k
        rad = (40 + 160 * ph) * k
        al = a * (1 - ph) * clamp(ph * 6)
        cv.drawCircle(px, py, rad, paint(col, al, blur=min(26, rad * 0.45)))


def embers(cv, t, x0, x1, y, n=40, seed=0, k=1.0):
    r = random.Random(seed)
    for i in range(n):
        ph = (t * (0.15 + r.random() * 0.25) + r.random()) % 1.0
        px = lerp(x0, x1, r.random()) + 60 * math.sin(ph * 8 + i) * k
        py = y - ph * 900 * k
        fl = 0.5 + 0.5 * math.sin(t * 14 + i * 3)
        cv.drawCircle(px, py, (2 + 3 * r.random()) * k, paint('#ffb15a', (1 - ph) * (0.5 + 0.5 * fl), blend='add'))


def fire(cv, t, x, y, k=1.0, seed=0, glow=True):
    r = random.Random(seed)
    if glow:
        R = 260 * k * (1 + 0.06 * wobble(t, seed, 3))
        cv.drawCircle(x, y - 40 * k, R, paint(shader=radial(x, y - 40 * k, R, [(0, '#ff9a3c', 0.55), (1, '#ff5a00', 0)]), blend='add'))
    for layer, (col, hk, wk) in enumerate([('#c9361b', 1.0, 1.0), ('#f07b22', 0.75, 0.75), ('#ffd36b', 0.45, 0.5)]):
        for i in range(3):
            off = (i - 1) * 22 * k * wk
            hgt = (110 + 40 * wobble(t * 1.3, seed + i * 11 + layer, 2.5)) * k * hk
            w_ = 38 * k * wk
            sway = 14 * k * wobble(t, seed + i, 1.8)
            p = skia.Path()
            p.moveTo(x + off - w_, y)
            p.cubicTo(x + off - w_, y - hgt * 0.5, x + off + sway - w_ * 0.3, y - hgt * 0.75, x + off + sway, y - hgt)
            p.cubicTo(x + off + sway + w_ * 0.3, y - hgt * 0.75, x + off + w_, y - hgt * 0.5, x + off + w_, y)
            p.close()
            cv.drawPath(p, paint(col, 0.9, blur=2 * k))


def snow(cv, t, n=220, seed=3, wind=120, fall=160, k=1.0, a=0.9, area=(0, 0, W, H), blur_near=True):
    r = random.Random(seed)
    x0, y0, w, h = area
    for i in range(n):
        depth = r.random()
        sp = fall * (0.4 + depth * 1.2)
        px = (r.random() * w + wind * (0.4 + depth) * t + 30 * math.sin(t * (0.6 + r.random()) + i)) % w + x0
        py = (r.random() * h + sp * t) % h + y0
        rad = (1.5 + 4.5 * depth) * k
        cv.drawCircle(px, py, rad, paint('#ffffff', a * (0.35 + 0.65 * depth), blur=(1.5 * depth if blur_near else None)))


def vignette(cv, strength=0.55, col='#000000'):
    cv.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(W / 2, H / 2, H * 0.72, [(0.45, col, 0), (1, col, strength)])))


def grade(cv, col, a, mode='multiply'):
    p = paint(col, a)
    p.setBlendMode({'multiply': skia.BlendMode.kMultiply, 'screen': skia.BlendMode.kScreen,
                    'overlay': skia.BlendMode.kOverlay, 'color': skia.BlendMode.kColor,
                    'soft': skia.BlendMode.kSoftLight}[mode])
    cv.drawRect(skia.Rect.MakeWH(W, H), p)


# ---------------------------------------------------------------- environments
def ruined_skyline(seed, x0, x1, base, hmin, hmax, wmin=90, wmax=220):
    r = random.Random(seed)
    out = []
    x = x0
    while x < x1:
        w = r.uniform(wmin, wmax)
        h = r.uniform(hmin, hmax)
        top = []
        n = r.randint(3, 6)
        for i in range(n + 1):
            u = i / n
            jag = r.uniform(0, h * 0.35) if 0 < i < n else r.uniform(0, h * 0.12)
            top.append((x + u * w, base - h + jag))
        wins = []
        cols = max(2, int(w // 34)); rows = max(2, int(h // 46))
        for cx in range(cols):
            for ry in range(rows):
                if r.random() < 0.72:
                    wins.append((x + 14 + cx * (w - 28) / cols, base - h * 0.85 + ry * (h * 0.8) / rows, r.random()))
        out.append(dict(x=x, w=w, h=h, top=top, wins=wins, base=base, lit=r.random()))
        x += w + r.uniform(-20, 25)
    return out


def draw_skyline(cv, bldgs, col, t=0, fire_col='#ff8a2a', fire_amt=0.0, win_col=None):
    for b in bldgs:
        p = skia.Path()
        p.moveTo(b['x'], b['base'])
        for q in b['top']:
            p.lineTo(*q)
        p.lineTo(b['x'] + b['w'], b['base'])
        p.close()
        cv.drawPath(p, paint(col))
        for (wx, wy, rv) in b['wins']:
            topy = min(q[1] for q in b['top'])
            if wy < topy + 10:
                continue
            if fire_amt > 0 and rv < 0.25:
                fl = 0.6 + 0.4 * math.sin(t * (6 + rv * 9) + rv * 40)
                cv.drawRect(skia.Rect.MakeXYWH(wx, wy, 16, 22), paint(fire_col, fire_amt * fl))
                cv.drawCircle(wx + 8, wy + 11, 34, paint(fire_col, 0.18 * fire_amt * fl, blur=14, blend='add'))
            else:
                cv.drawRect(skia.Rect.MakeXYWH(wx, wy, 16, 22), paint(win_col or shade(col, 0.45)))


def rubble(cv, seed, x0, x1, y, col, k=1.0, h=60, bottom=None):
    r = random.Random(seed)
    bottom = H * 3 if bottom is None else bottom
    p = skia.Path()
    p.moveTo(x0, bottom)
    p.lineTo(x0, y)
    x = x0
    while x < x1:
        x += r.uniform(20, 70) * k
        p.lineTo(x, y - r.uniform(0, h) * k)
    p.lineTo(x1, bottom)
    p.close()
    cv.drawPath(p, paint(col))
    for i in range(int((x1 - x0) / 55)):
        bx = r.uniform(x0, x1); by = y - r.uniform(-30, h * 0.6) * k
        sz = r.uniform(14, 42) * k
        cv.save(); cv.translate(bx, by); cv.rotate(r.uniform(-40, 40))
        cv.drawRect(skia.Rect.MakeXYWH(-sz / 2, -sz / 3, sz, sz * 0.6), paint(shade(col, -0.12)))
        cv.drawRect(skia.Rect.MakeXYWH(-sz / 2, -sz / 3, sz, sz * 0.6), paint(shade(col, 0.35), stroke=2))
        cv.restore()
    for i in range(int((x1 - x0) / 160)):
        bx = r.uniform(x0, x1); by = y - r.uniform(0, h) * k
        cv.drawLine(bx, by, bx + r.uniform(-50, 50), by - r.uniform(30, 80), paint('#2c2622', 0.9, stroke=4))


# ---------------------------------------------------------------- text
def text_w(s, tf, size):
    return skia.Font(tf, size).measureText(s)


def draw_text(cv, s, x, y, tf, size, col='#ffffff', a=1.0, stroke=0, stroke_col='#000000', align='center', shadow=0.0, track=0):
    f = skia.Font(tf, size)
    w = f.measureText(s)
    if align == 'center':
        x -= w / 2
    elif align == 'right':
        x -= w
    if shadow:
        cv.drawString(s, x + 4, y + 6, f, paint('#000000', shadow * a, blur=6))
    if stroke:
        p = paint(stroke_col, a, stroke=stroke)
        cv.drawString(s, x, y, f, p)
    cv.drawString(s, x, y, f, paint(col, a))
    return w


def captions(cv, t, lines, y=1330, size=74, max_chars=16):
    """TikTok-style captions: short chunks, active word highlighted."""
    chunks = []
    for ln in lines:
        cur = []
        for w in ln['words']:
            if cur and (len(' '.join(x['w'] for x in cur + [w])) > max_chars or cur[-1]['w'][-1] in '.,'):
                chunks.append(cur); cur = []
            cur.append(w)
        if cur:
            chunks.append(cur)
    for i, ch in enumerate(chunks):
        s, e = ch[0]['s'], ch[-1]['e']
        nxt = chunks[i + 1][0]['s'] if i + 1 < len(chunks) else e + 0.6
        end = min(e + 0.35, nxt)
        if not (s - 0.02 <= t < end):
            continue
        pop = e_back(seg(t, s - 0.02, s + 0.14), 2.2)
        f = skia.Font(TF_CAPTION, size)
        words = [w['w'] for w in ch]
        space = f.measureText(' ')
        widths = [f.measureText(w) for w in words]
        total = sum(widths) + space * (len(words) - 1)
        cv.save()
        cv.translate(W / 2, y)
        sc = 0.82 + 0.18 * pop
        cv.scale(sc, sc)
        x = -total / 2
        for w, wd, wt in zip(words, widths, ch):
            active = wt['s'] <= t < wt['e'] + 0.05
            col = '#ffd84a' if active else '#ffffff'
            cv.drawString(w, x + 3, 8, f, paint('#000000', 0.55, blur=5))
            cv.drawString(w, x, 0, f, paint('#000000', 1, stroke=14))
            cv.drawString(w, x, 0, f, paint(col))
            x += wd + space
        cv.restore()
        break


# ---------------------------------------------------------------- polyline helpers (maps, arrows)
def catmull(pts, n=24):
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(n):
            u = j / n
            u2, u3 = u * u, u * u * u
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * u + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * u2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * u3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * u + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * u2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * u3)
            out.append((x, y))
    out.append(pts[-1])
    return out


def poly_path(pts, upto=1.0):
    """Path along pts for the first `upto` fraction of its length. Returns (path, end_point, end_angle)."""
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    tgt = L[-1] * clamp(upto)
    p = skia.Path(); p.moveTo(*pts[0])
    end, ang = pts[0], 0.0
    for i in range(1, len(pts)):
        if L[i] >= tgt:
            seglen = L[i] - L[i - 1]
            u = (tgt - L[i - 1]) / seglen if seglen > 0 else 0
            end = (lerp(pts[i - 1][0], pts[i][0], u), lerp(pts[i - 1][1], pts[i][1], u))
            ang = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
            p.lineTo(*end)
            return p, end, ang
        p.lineTo(*pts[i])
        end = pts[i]
        ang = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
    return p, end, ang


def arrow(cv, pts, upto, col, width=34, a=1.0, head=70, outline='#000000'):
    if upto <= 0.001:
        return
    p, (ex, ey), ang = poly_path(pts, upto)
    cv.drawPath(p, paint(outline, 0.55 * a, stroke=width + 10))
    cv.drawPath(p, paint(col, a, stroke=width, cap='butt'))
    hp = skia.Path()
    c, s = math.cos(ang), math.sin(ang)
    hp.moveTo(ex + c * head * 0.55, ey + s * head * 0.55)
    hp.lineTo(ex - c * head * 0.5 - s * head * 0.6, ey - s * head * 0.5 + c * head * 0.6)
    hp.lineTo(ex - c * head * 0.5 + s * head * 0.6, ey - s * head * 0.5 - c * head * 0.6)
    hp.close()
    cv.drawPath(hp, paint(outline, 0.55 * a, stroke=10))
    cv.drawPath(hp, paint(col, a))


# ---------------------------------------------------------------- shared scene helpers
def sky(cv, stops):
    cv.drawRect(skia.Rect.MakeWH(W, H), paint(shader=linear(0, 0, 0, H, stops)))


def stamp(cv, text, t, t0, y, size, col='#f3ede2', sub=None, t1=None, under='#d42f2f', x=None, rot=-2.5):
    if t < t0:
        return
    u = seg(t, t0, t0 + 0.18)
    sc = 1.35 - 0.35 * e_out(u)
    cx = W / 2 if x is None else x
    cv.save(); cv.translate(cx, y); cv.scale(sc, sc); cv.rotate(rot)
    w = text_w(text, TF_TITLE, size)
    if under:
        cv.drawRect(skia.Rect.MakeXYWH(-w / 2 - 24, 18, w + 48, 16), paint(under, u))
    draw_text(cv, text, 0, 0, TF_TITLE, size, col, u, stroke=10, shadow=0.6)
    cv.restore()
    if sub and t1 is not None and t >= t1:
        u2 = seg(t, t1, t1 + 0.18)
        cv.save(); cv.translate(cx, y + size * 0.62); sc2 = 1.25 - 0.25 * e_out(u2); cv.scale(sc2, sc2); cv.rotate(rot)
        draw_text(cv, sub, 0, 0, TF_TITLE, size * 0.5, '#ffd84a', u2, stroke=8, shadow=0.6)
        cv.restore()


def billow(cv, x, y, w, h, t, seed=0, light='#b7aea2', dark='#4a443f', n=26, a=1.0, speed=0.5, grow=1.0):
    """A churning cloud mass (ash columns, smoke, pyroclastic surges)."""
    r = random.Random(seed)
    parts = []
    for i in range(n):
        px = x + (r.random() - 0.5) * w + 0.06 * w * math.sin(t * speed * 2 + i)
        py = y + (r.random() - 0.5) * h + 0.05 * h * math.cos(t * speed * 1.7 + i * 1.3)
        rad = (0.16 + 0.2 * r.random()) * min(w, h) * grow * (1 + 0.07 * math.sin(t * speed * 3 + i))
        parts.append((py, px, rad))
    parts.sort()
    for py, px, rad in parts:
        sh = radial(px - rad * 0.35, py - rad * 0.45, rad * 1.35, [(0, light, a), (1, dark, a)])
        cv.drawCircle(px, py, rad, paint(shader=sh))


def lightning(cv, t, t0, x, y, length, seed=0, k=1.0):
    dt = t - t0
    if dt < 0 or dt > 0.18:
        return
    r = random.Random(seed)
    pts = [(x, y)]
    for i in range(9):
        x += r.uniform(-60, 60) * k; y += length / 9
        pts.append((x, y))
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    al = 1 - dt / 0.18
    cv.drawPath(p, paint('#bfe3ff', 0.5 * al, stroke=18 * k, blur=10, blend='add'))
    cv.drawPath(p, paint('#ffffff', al, stroke=4 * k))
