import json, math, os, random, sys
sys.path.insert(0, '/home/claude/stories/kit')
from kit import *
import kit as _kit
from mathutils import Vector
import bmesh
PI = math.pi
_PRIM = {}


def _prim(kind, r, h=0.0, verts=24):
    k = (kind, r, h, verts)
    if k not in _PRIM:
        bm = bmesh.new()
        if kind == 's':
            bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r)
        else:
            bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=h)
        me = bpy.data.meshes.new(kind); bm.to_mesh(me); bm.free()
        me.shade_smooth()
        if kind == 'c':
            me.set_sharp_from_angle(angle=0.6)
        _PRIM[k] = me
    return _PRIM[k]


def _obj(name, proto, m, parent, loc):
    me = proto.copy()
    if m is not None:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    o.location = loc
    return o


def sphere(name, r, loc=(0, 0, 0), m=None, parent=None, scale=(1, 1, 1)):
    o = _obj(name, _prim('s', r), m, parent, loc); o.scale = scale
    return o


def cyl(name, r, h, loc=(0, 0, 0), m=None, parent=None, rot=(0, 0, 0), verts=24):
    o = _obj(name, _prim('c', r, h, verts), m, parent, loc); o.rotation_euler = rot
    return o


_kit.sphere, _kit.cyl = sphere, cyl

# ------------------------------------------------------------------ keyframe helpers
def vis(o, f, on):
    for oo in [o] + list(o.children_recursive):
        if oo.type == 'MESH':
            oo.hide_render = not on; oo.keyframe_insert('hide_render', frame=f)


def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None:
        o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None:
        o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None:
        o.scale = scale; o.keyframe_insert('scale', frame=f)


def tele(o, f, loc=None, rot=None, scale=None):
    """Hard cut: hold the current value through f-1, then jump."""
    if f > 1:
        key(o, f - 1, loc=tuple(o.location) if loc is not None else None,
            rot=tuple(o.rotation_euler) if rot is not None else None,
            scale=tuple(o.scale) if scale is not None else None)
    key(o, f, loc, rot, scale)


def snap(c, f, **kw):
    for o in (c.sh_l, c.sh_r, c.leg_l, c.leg_r, c.head, c.torso):
        lf, lv = c.last_pose.get(o.name, (1, (0.0, 0.0, 0.0)))
        if lf < f - 1:
            o.rotation_euler = lv; o.keyframe_insert('rotation_euler', frame=f - 1)
            c.last_pose[o.name] = (f - 1, lv)
    full = dict(arm_l=(0, 0.06), arm_r=(0, 0.06), leg_l=0, leg_r=0, head=(0, 0, 0), torso=(0, 0))
    full.update(kw)
    c.pose(f, **full)


def put(c, f, x, y, z=0.0, fd=0.0, e=None, rx=0.0, **pose):
    c.place(f, x, y, fd, z=z, rx=rx)
    snap(c, f, **pose)
    if e:
        c.expr(f, e)


def heading(p0, p1):
    return math.atan2(-(p1[0] - p0[0]), (p1[1] - p0[1])) + PI


def go(c, f0, f1, p0, p1, run=False, amp=0.5, step=8, fd=None):
    """Walk/run from p0 to p1 (x,y,z) with leg swing, hard cut into the start."""
    fd = heading(p0, p1) if fd is None else fd
    c.place(f0, p0[0], p0[1], fd, z=p0[2], rx=0.0)
    n = max(1, f1 - f0)
    for i in range(1, n + 1):
        u = i / n
        st = [p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, p0[2] + (p1[2] - p0[2]) * u, 0.0, fd]
        c._key_state(f0 + i, st); c.state = st
    a = amp * (1.6 if run else 1.0)
    f, ph = f0, PI / 2
    while f <= f1:
        s = math.sin(ph)
        c.pose(f, arm_l=(-a * s * 0.9, 0.06), arm_r=(a * s * 0.9, 0.06), leg_l=a * s, leg_r=-a * s,
               torso=((0.18 if run else 0.04), 0))
        f += step // 2; ph += PI / 2


def hop(c, f0, f1, p0, p1, height, fd=0.0, spin=0.0):
    c.place(f0, p0[0], p0[1], fd, z=p0[2], rx=0.0)
    n = max(1, f1 - f0)
    for i in range(1, n + 1):
        u = i / n
        st = [p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u,
              p0[2] + (p1[2] - p0[2]) * u + height * 4 * u * (1 - u), spin * u, fd]
        c._key_state(f0 + i, st); c.state = st


def blade(x, y, h, rnd, col=None):
    cols = ['#3f9e3a', '#57b545', '#2f8a35', '#6cc44e']
    m = mat(col or cols[rnd.randrange(4)], 0.8)
    lean = rnd.uniform(-0.2, 0.2); w = h * 0.075 + 0.3
    box('blade', (w, 0.25, h * 0.65), (x, y, h * 0.32), m, 0.08, rot=(0, lean, 0))
    box('blade_t', (w * 0.6, 0.2, h * 0.42), (x + math.sin(lean) * h * 0.62, y, h * 0.76), m, 0.08, rot=(0, lean * 2.2, 0))


def pebble(x, y, r, col='#9aa0a8', z=None):
    return sphere('pebble', r, (x, y, r * 0.6 if z is None else z), mat(col, 0.85), scale=(1.15, 1.0, 0.75))


def cloud(x, y, z, s):
    m = mat('#ffffff', 1.0, emit=0.35, key=('cloud',))
    for dx, dz, r in ((0, 0, 1.0), (1.1, -0.15, 0.75), (-1.1, -0.2, 0.7), (0.4, 0.5, 0.7)):
        sphere('cloud', r * s, (x + dx * s, y, z + dz * s), m, scale=(1.2, 0.8, 0.8))


def mushroom(x, y, s):
    cyl('mstem', 0.35 * s, 2.6 * s, (x, y, 1.3 * s), mat('#f4ead8', 0.8))
    sphere('mcap', 1.3 * s, (x, y, 2.8 * s), mat('#e8473a', 0.5), scale=(1, 1, 0.6))
    for a in range(5):
        sphere('mdot', 0.2 * s, (x + math.cos(a * 1.3) * s * 0.85, y - abs(math.sin(a * 1.3)) * s * 0.85, 3.25 * s), mat('#ffffff', 0.6))


