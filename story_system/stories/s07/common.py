"""Shared helpers (lifted from s06)."""
import json, math, os, random, sys
sys.path.insert(0, '/home/claude/stories/kit')
from kit import *
from PIL import Image, ImageDraw, ImageFont
import bmesh
import kit as _kit

_PRIM = {}
PI = math.pi
FONT_B = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'


def _prim(kind, r, h=0.0, verts=24):
    k = (kind, r, h, verts)
    if k not in _PRIM:
        bm = bmesh.new()
        if kind == 's':
            bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=r)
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


def put(c, f, x, y, z=0.0, fd=0.0, e=None, **pose):
    c.place(f, x, y, fd, z=z, rx=0.0)
    snap(c, f, **pose)
    if e:
        c.expr(f, e)


def sit(c, f, x, y, fd=0.0, e=None, z=-0.35, **pose):
    d = dict(leg_l=1.5, leg_r=1.5, arm_l=(0.7, 0.05), arm_r=(0.7, 0.05))
    d.update(pose)
    put(c, f, x, y, z=z, fd=fd, e=e, **d)


def heading(p0, p1):
    return math.atan2(-(p1[0] - p0[0]), (p1[1] - p0[1])) + PI


def go(c, f0, f1, p0, p1, run=False, amp=0.5, step=8, fd=None):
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


def hop(c, f0, f1, p0, p1, height, fd=0.0):
    c.place(f0, p0[0], p0[1], fd, z=p0[2], rx=0.0)
    n = max(1, f1 - f0)
    for i in range(1, n + 1):
        u = i / n
        st = [p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u,
              p0[2] + (p1[2] - p0[2]) * u + height * 4 * u * (1 - u), 0.0, fd]
        c._key_state(f0 + i, st); c.state = st


def font(s):
    return ImageFont.truetype(FONT_B, s)


def heart_2d(d, x, y, r, col):
    d.ellipse((x - r, y - r, x, y), fill=col); d.ellipse((x, y - r, x + r, y), fill=col)
    d.polygon([(x - r * 0.96, y - r * 0.3), (x + r * 0.96, y - r * 0.3), (x, y + r * 0.95)], fill=col)


def tex_sign(name, text, bg, fg, w=512, h=160, size=100):
    p = f'{TEX}/{name}.png'
    im = Image.new('RGBA', (w, h), bg); d = ImageDraw.Draw(im)
    d.rectangle((8, 8, w - 9, h - 9), outline=fg, width=8)
    f = font(size); tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, (h - size * 1.45) / 2 + size * 0.1), text, font=f, fill=fg)
    im.save(p)
    return p


def decal(name, w, h, loc, tex, parent=None, emit=0.25, rz=0.0):
    m = mat('#ffffff', 0.7, tex, emit=emit, alpha_tex=True, key=('decal', name))
    o = plane(name, w, h, loc, m, parent)
    o.rotation_euler = (0, 0, rz)
    return o


def heart3d(name, s=0.3):
    e = empty(name, (-300, 0, 0))
    m = mat('#ff3d6e', 0.4, emit=0.9, key=('heart3d',))
    sphere(name + 'a', s * 0.62, (-s * 0.45, 0, s * 0.35), m, e)
    sphere(name + 'b', s * 0.62, (s * 0.45, 0, s * 0.35), m, e)
    box(name + 'c', (s * 0.95, s * 0.8, s * 0.95), (0, 0, -s * 0.05), m, 0.08, e, rot=(0, PI / 4, 0))
    return e


def tree(x, y, s):
    box('trunk', (0.6 * s, 0.6 * s, 3.0 * s), (x, y, 1.5 * s), mat('#7a4a28', 0.9), 0.1)
    lf = mat('#3b9b52', 0.85)
    for dx, dy, dz, r in ((0, 0, 4.0, 1.4), (-0.8, 0, 3.4, 0.9), (0.8, 0.2, 3.5, 0.95), (0, -0.2, 5.0, 0.95)):
        sphere('crown', r * s, (x + dx * s, y + dy * s, dz * s), lf)


def flowers(x, y, z, rnd, n, sx, sy):
    cols = ['#ff5a7a', '#ffd23f', '#ff8c42', '#c77dff', '#ffffff']
    for i in range(n):
        fx, fy, fz = x + rnd.uniform(-sx, sx), y + rnd.uniform(-sy, sy), z + rnd.uniform(0, 0.5)
        cyl('stem', 0.04, 0.5, (fx, fy, fz - 0.2), mat('#3b9b52', 0.8), verts=8)
        sphere('bloom', 0.22, (fx, fy, fz + 0.1), mat(cols[rnd.randrange(5)], 0.6))
        sphere('core', 0.09, (fx, fy - 0.19, fz + 0.12), mat('#ffb703', 0.6))
