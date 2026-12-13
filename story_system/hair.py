"""Strand hair for the blocky characters (Sam, Dec 13 2026: "make the hair more realistic").
The head is a rounded box; hair = a thin scalp layer plus hundreds of tapered strands that follow it."""
import math, random
import bpy
from mathutils import Vector

HALF = Vector((0.46, 0.45, 0.45))
RAD = 0.22                      # head corner radius (also used for the skull)
CZ = 0.46
INNER = HALF - Vector((RAD, RAD, RAD))


def surface(p, off=0.0):
    """Point on the rounded head closest to p (head space), pushed out by off. Returns (point, normal)."""
    q = p - Vector((0, 0, CZ))
    c = Vector([max(-INNER[i], min(INNER[i], q[i])) for i in range(3)])
    n = q - c
    if n.length < 1e-6:
        n = Vector((0, 0, 1))
    n.normalize()
    return c + n * (RAD + off) + Vector((0, 0, CZ)), n


def scalp(p, style):
    """Is this head point covered by hair?"""
    front = p.y < -0.22
    side = abs(p.x) > 0.30
    if front and not side:
        return p.z > 0.79 - 0.05 * max(0.0, p.x)        # hairline, a little lower on one side
    if p.y < 0.02:                                       # temples
        return p.z > (0.56 if side else 0.72)
    low = {'short': 0.28, 'spiky': 0.34, 'curly': 0.28, 'cap': 0.25, 'bun': 0.22, 'long': 0.05}[style]
    return p.z > low + max(0.0, 0.14 - p.y) * 1.2


class _Mesh:
    def __init__(self):
        self.v, self.f, self.m = [], [], []

    def tube(self, pts, r0, mi):
        n0 = len(self.v)
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            a = t.orthogonal().normalized(); b = t.cross(a)
            r = r0 * (1 - 0.85 * (i / (len(pts) - 1)) ** 1.6)
            for k in range(4):
                an = k * math.pi / 2
                self.v.append(p + a * (math.cos(an) * r) + b * (math.sin(an) * r))
        for i in range(len(pts) - 1):
            for k in range(4):
                a, b = n0 + i * 4 + k, n0 + i * 4 + (k + 1) % 4
                self.f.append((a, b, b + 4, a + 4)); self.m.append(mi)


def _strand(root, style, rnd):
    p, n = surface(root, 0.02)
    front = p.y < -0.05 and p.z > 0.72
    pts = [p]
    lift = rnd.uniform(0.025, 0.07)
    if style == 'curly':
        lift += 0.05
    if style == 'long':
        length = rnd.uniform(0.9, 1.35)
    elif style == 'curly':
        length = rnd.uniform(0.25, 0.42)
    elif style == 'spiky':
        length = rnd.uniform(0.2, 0.36)
    else:
        length = rnd.uniform(0.26, 0.48)
    steps = 14 if style in ('long', 'curly') else 9
    d = length / steps
    phase = rnd.uniform(0, 6.3)
    jit = Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), rnd.uniform(-0.15, 0.15)))
    cur = p.copy()
    for i in range(1, steps + 1):
        u = i / steps
        _, n = surface(cur)
        if front and style != 'bun':
            flow = Vector((1.0, -0.25, -0.35))              # side-swept fringe
        elif style == 'bun':
            flow = Vector((-cur.x, 0.55 - cur.y, 1.08 - cur.z))  # pulled up and back into the bun
        else:
            flow = Vector((cur.x * 0.5, 0.35 if cur.y > -0.1 else 0.0, -1.0))
        flow += jit
        if style == 'spiky' and cur.z > 0.75:
            flow = n * 1.3 + Vector((0.2, -0.35, 0.5)) + jit
        flow -= n * flow.dot(n) * (0.0 if style == 'spiky' else 1.0)
        if flow.length < 1e-5:
            flow = Vector((0, 0.3, -1))
        cur = cur + flow.normalized() * d
        hang = style == 'long' and cur.z < 0.45
        if style != 'spiky':
            c = Vector((max(-INNER.x, min(INNER.x, cur.x)), max(-INNER.y, min(INNER.y, cur.y)), 0))
            if hang:                                        # hangs straight, clear of neck and face
                cur, _ = surface(Vector((cur.x, cur.y, 0.46)), lift + 0.02)
                cur.z = pts[-1].z - d
                if cur.y < -0.12:
                    cur.y = -0.12
            else:
                cur, _ = surface(cur, 0.02 + lift * min(1.0, u * 1.8))
        q = cur.copy()
        if style == 'curly':
            a = phase + u * 11
            q += Vector((math.cos(a), math.sin(a), 0.6 * math.sin(a * 0.7))) * 0.045 * min(1.0, u * 2)
        if front and q.z < 0.74 and q.y < -0.2 and abs(q.x) < 0.34:
            break                                           # never over the eyes
        pts.append(q)
    return pts


def make_hair(name, style, mats, parent):
    """mats = [base, highlight] materials."""
    rnd = random.Random(sum(map(ord, name)))
    g = _Mesh()
    # scalp layer so no skin shows between strands
    nu, nv = 48, 32
    grid = []
    for j in range(nv + 1):
        th = math.pi * j / nv
        row = []
        for i in range(nu):
            ph = 2 * math.pi * i / nu
            d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            p, _ = surface(Vector((0, 0, CZ)) + d * 2, 0.018)
            row.append((len(g.v), scalp(p, style)))
            g.v.append(p)
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            q = [grid[j][i], grid[j + 1][i], grid[j + 1][(i + 1) % nu], grid[j][(i + 1) % nu]]
            if all(k for _, k in q):
                g.f.append(tuple(i_ for i_, _ in q)); g.m.append(0)
    count = {'short': 1100, 'long': 1000, 'curly': 800, 'spiky': 800, 'bun': 800, 'cap': 500}[style]
    done = tries = 0
    while done < count and tries < count * 12:
        tries += 1
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0.35, 1))).normalized()
        p, _ = surface(Vector((0, 0, CZ)) + d * 2)
        if not scalp(p, style) or (style == 'cap' and p.z > 0.72):
            continue
        pts = _strand(p, style, rnd)
        if len(pts) > 2:
            g.tube(pts, rnd.uniform(0.011, 0.018), 1 if rnd.random() < 0.22 else 0)
            done += 1
    if style == 'bun':
        c = Vector((0, 0.24, 1.08))
        for _ in range(420):
            a, tilt = rnd.uniform(0, 6.3), rnd.uniform(-1.3, 1.3)
            pts = []
            for i in range(8):
                an = a + i * 0.3
                pts.append(c + Vector((math.cos(an) * math.cos(tilt), math.sin(an) * math.cos(tilt), math.sin(tilt) * 0.8)) * 0.2)
            g.tube(pts, 0.016, 1 if rnd.random() < 0.22 else 0)
    me = bpy.data.meshes.new(name)
    me.from_pydata(g.v, [], g.f)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set('material_index', g.m)
    me.shade_smooth()
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    return o
