"""Blocky 3D story kit (Blender bpy module, Cycles CPU).

Toy-like blocky characters with swappable face textures, simple rooms and props, keyframe helpers,
camera shots, and a frame renderer. Renders at 540x960 (upscaled to 1080x1920 by compose.py), 24 fps.
Front of a character = -Y (it faces a camera placed at -Y looking +Y).
"""
import math, os, random
import bpy
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFilter

FPS = 24
TEX = os.environ.get('KIT_TEX', '/home/claude/stories/kit/tex')
os.makedirs(TEX, exist_ok=True)


def hexcol(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (a,)


# ------------------------------------------------------------------ scene
def new_scene(frames, samples=5, res=(540, 960)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, frames
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1
    sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 6
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.render.use_persistent_data = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.compression = 15
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    w = bpy.data.worlds.new('world'); sc.world = w; w.use_nodes = True
    return sc


def world(color='#b9c9e6', strength=0.9):
    bg = bpy.context.scene.world.node_tree.nodes['Background']
    bg.inputs[0].default_value = hexcol(color); bg.inputs[1].default_value = strength
    return bg


def key_world(frame, color=None, strength=None):
    bg = bpy.context.scene.world.node_tree.nodes['Background']
    if color is not None:
        bg.inputs[0].default_value = hexcol(color); bg.inputs[0].keyframe_insert('default_value', frame=frame)
    if strength is not None:
        bg.inputs[1].default_value = strength; bg.inputs[1].keyframe_insert('default_value', frame=frame)


# ------------------------------------------------------------------ materials and textures
_MATS = {}


def mat(color, rough=0.6, tex=None, scale=1.0, emit=0.0, alpha_tex=False, metal=0.0, key=None):
    k = key or (color, rough, tex, scale, emit, alpha_tex, metal)
    if k in _MATS:
        return _MATS[k]
    m = bpy.data.materials.new('m%d' % len(_MATS)); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexcol(color)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit > 0:
        b.inputs['Emission Color'].default_value = hexcol(color); b.inputs['Emission Strength'].default_value = emit
    if tex:
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(tex, check_existing=True)
        if alpha_tex:
            nt.links.new(n.outputs['Color'], b.inputs['Base Color']); nt.links.new(n.outputs['Alpha'], b.inputs['Alpha'])
            n.extension = 'CLIP'
        else:
            n.projection = 'BOX'; n.projection_blend = 0.2
            tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
            mp.inputs['Scale'].default_value = (scale, scale, scale)
            nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
            nt.links.new(n.outputs['Color'], b.inputs['Base Color'])
        if emit > 0:
            nt.links.new(n.outputs['Color'], b.inputs['Emission Color'])
    _MATS[k] = m
    return m


def tex_polka(name, bg, dot, n=8, r=0.12):
    p = f'{TEX}/{name}.png'
    if not os.path.exists(p):
        S = 512; im = Image.new('RGB', (S, S), bg); d = ImageDraw.Draw(im); step = S / n
        for i in range(n):
            for j in range(n):
                cx = (i + 0.5 + 0.5 * (j % 2)) * step; cy = (j + 0.5) * step
                d.ellipse((cx - r * step, cy - r * step, cx + r * step, cy + r * step), fill=dot)
        im.save(p)
    return p


def tex_stripes(name, a, b, n=8, vertical=True):
    p = f'{TEX}/{name}.png'
    if not os.path.exists(p):
        S = 512; im = Image.new('RGB', (S, S), a); d = ImageDraw.Draw(im); w = S / n
        for i in range(0, n, 2):
            box = (i * w, 0, (i + 1) * w, S) if vertical else (0, i * w, S, (i + 1) * w)
            d.rectangle(box, fill=b)
        im.save(p)
    return p


def tex_planks(name, base='#b07a4a', n=6, seed=1):
    p = f'{TEX}/{name}.png'
    if not os.path.exists(p):
        S = 512; r = random.Random(seed); im = Image.new('RGB', (S, S), base); d = ImageDraw.Draw(im); h = S / n
        bc = tuple(int(base[i:i + 2], 16) for i in (1, 3, 5))
        for i in range(n):
            k = r.uniform(-18, 18); col = tuple(max(0, min(255, int(c + k))) for c in bc)
            d.rectangle((0, i * h, S, (i + 1) * h - 3), fill=col)
            x = r.uniform(0, S); d.line((x, i * h, x, (i + 1) * h - 3), fill=tuple(int(c * 0.7) for c in bc), width=3)
            for _ in range(6):
                y = i * h + r.uniform(4, h - 8); d.line((r.uniform(0, S), y, r.uniform(0, S), y), fill=tuple(int(c * 0.9) for c in col), width=1)
        im.save(p)
    return p


def tex_bricks(name, base='#9b4a3a', mortar='#d8cfc2'):
    p = f'{TEX}/{name}.png'
    if not os.path.exists(p):
        S = 512; im = Image.new('RGB', (S, S), mortar); d = ImageDraw.Draw(im); r = random.Random(3)
        bc = tuple(int(base[i:i + 2], 16) for i in (1, 3, 5)); bh = S / 8; bw = S / 4
        for j in range(8):
            off = (j % 2) * bw / 2
            for i in range(-1, 5):
                k = r.uniform(-15, 15); col = tuple(max(0, min(255, int(c + k))) for c in bc)
                d.rectangle((i * bw + off + 3, j * bh + 3, (i + 1) * bw + off - 3, (j + 1) * bh - 3), fill=col)
        im.save(p)
    return p


# ------------------------------------------------------------------ geometry
def _box_mesh(name, sx, sy, sz, ox=0.0, oy=0.0, oz=0.0):
    x0, x1 = ox - sx / 2, ox + sx / 2; y0, y1 = oy - sy / 2, oy + sy / 2; z0, z1 = oz - sz / 2, oz + sz / 2
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    return me


def box(name, size, loc=(0, 0, 0), m=None, bevel=0.06, parent=None, origin=(0, 0, 0), rot=(0, 0, 0), smooth=True):
    """size (sx, sy, sz); origin = offset of the box center from the object origin (pivot)."""
    me = _box_mesh(name, *size, *origin)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    o.location = loc; o.rotation_euler = rot
    if m is not None:
        me.materials.append(m)
    if bevel > 0:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'NONE'
        if smooth:
            me.shade_smooth()
    return o


def cyl(name, r, h, loc=(0, 0, 0), m=None, parent=None, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=(0, 0, 0))
    o = bpy.context.object; o.name = name
    if parent is not None:
        o.parent = parent
    o.location = loc; o.rotation_euler = rot
    if m is not None:
        o.data.materials.append(m)
    o.data.shade_smooth()
    return o


def sphere(name, r, loc=(0, 0, 0), m=None, parent=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r, location=(0, 0, 0))
    o = bpy.context.object; o.name = name
    if parent is not None:
        o.parent = parent
    o.location = loc; o.scale = scale
    if m is not None:
        o.data.materials.append(m)
    o.data.shade_smooth()
    return o


def plane(name, w, h, loc=(0, 0, 0), m=None, parent=None, rot=(math.pi / 2, 0, 0)):
    """Vertical plane facing -Y by default, with UVs (for faces, posters, signs)."""
    v = [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], [(0, 1, 2, 3)]); me.update()
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    o.location = loc
    o.rotation_euler = (0, 0, rot[2]) if rot != (math.pi / 2, 0, 0) else (0, 0, 0)
    if m is not None:
        me.materials.append(m)
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    o.location = loc
    return o


# ------------------------------------------------------------------ faces
FACE_DIR = f'{TEX}/faces'
os.makedirs(FACE_DIR, exist_ok=True)


def face_png(expr, eye='#1d1a22', blush=True):
    p = f'{FACE_DIR}/{expr}_{eye.strip("#")}_{int(blush)}.png'
    if os.path.exists(p):
        return p
    S = 512; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    E = tuple(int(eye[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    W = (255, 255, 255, 255); M = (120, 40, 45, 255)
    lx, rx, ey = 168, 344, 236

    def eyes_open(h=64, w=44, pupil=True):
        for x in (lx, rx):
            d.ellipse((x - w / 2, ey - h / 2, x + w / 2, ey + h / 2), fill=E)
            if pupil:
                d.ellipse((x - w / 2 + 8, ey - h / 2 + 10, x - w / 2 + 24, ey - h / 2 + 26), fill=W)

    def brows(dy=0, tilt=0):
        for x, s in ((lx, 1), (rx, -1)):
            d.line((x - 34, ey - 62 + dy - tilt * s, x + 34, ey - 62 + dy + tilt * s), fill=E, width=14)

    if expr in ('neutral', 'talk', 'smile', 'happy', 'blink_open'):
        eyes_open()
    if expr == 'neutral':
        d.line((222, 350, 290, 350), fill=M, width=12)
    elif expr == 'smile':
        d.arc((200, 300, 312, 380), 20, 160, fill=M, width=13)
    elif expr == 'happy':
        d.chord((196, 310, 316, 400), 0, 180, fill=M)
    elif expr == 'talk':
        d.ellipse((226, 330, 286, 386), fill=M)
    elif expr == 'closed':
        for x in (lx, rx):
            d.arc((x - 30, ey - 20, x + 30, ey + 24), 20, 160, fill=E, width=12)
        d.line((228, 350, 284, 350), fill=M, width=10)
    elif expr == 'scared':
        for x in (lx, rx):
            d.ellipse((x - 34, ey - 40, x + 34, ey + 40), fill=W, outline=E, width=10)
            d.ellipse((x - 12, ey - 12, x + 12, ey + 12), fill=E)
        brows(-14, -10)
        d.ellipse((236, 336, 276, 384), fill=M)
    elif expr == 'shock':
        for x in (lx, rx):
            d.ellipse((x - 40, ey - 46, x + 40, ey + 46), fill=W, outline=E, width=10)
            d.ellipse((x - 10, ey - 10, x + 10, ey + 10), fill=E)
        brows(-24, -6)
        d.ellipse((216, 320, 296, 420), fill=M)
    elif expr == 'angry':
        eyes_open(56, 44); brows(6, 14)
        d.arc((206, 350, 306, 420), 200, 340, fill=M, width=13)
    elif expr == 'sad':
        eyes_open(56, 40); brows(-4, -14)
        d.arc((206, 352, 306, 420), 200, 340, fill=M, width=12)
    elif expr == 'smirk':
        eyes_open(54, 44); brows(0, 6)
        d.arc((236, 300, 330, 376), 30, 140, fill=M, width=12)
    elif expr == 'creepy':
        for x in (lx, rx):
            d.ellipse((x - 40, ey - 48, x + 40, ey + 48), fill=(8, 8, 10, 255))
            d.ellipse((x - 6, ey - 6, x + 6, ey + 6), fill=W)
        d.chord((170, 300, 342, 430), 0, 180, fill=(20, 10, 12, 255))
        for i in range(7):
            tx = 186 + i * 22; d.rectangle((tx, 366, tx + 14, 384), fill=W)
    if blush and expr not in ('creepy',):
        for x in (lx - 30, rx + 30):
            d.ellipse((x - 30, 300, x + 30, 330), fill=(240, 150, 160, 150))
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    im.save(p)
    return p


EXPRS = ['neutral', 'talk', 'smile', 'happy', 'closed', 'scared', 'shock', 'angry', 'sad', 'smirk', 'creepy']


# ------------------------------------------------------------------ characters
class Char:
    """Blocky toy character. Joints are empties: root > hips > torso > (neck > head, sh_l, sh_r); hips > leg_l, leg_r."""

    def __init__(self, name, x=0.0, y=0.0, face_dir=0.0, skin='#f1d3b3', shirt='#e05555', pants='#3d4a6b',
                 hair='short', hair_col='#5a3a22', shoes='#2a2a30', eye='#1d1a22', scale=1.0, glasses=False,
                 exprs=None, blush=True, kid=True):
        self.name = name
        self.root = empty(name, (x, y, 0)); self.root.rotation_euler = (0, 0, face_dir)
        self.root.scale = (scale, scale, scale)
        ms, mt, mp = mat(skin, 0.55), mat(shirt, 0.65), mat(pants, 0.7)
        L = 1.25 if kid else 1.45
        self.hips = empty(name + '_hips', (0, 0, L), self.root)
        self.leg_l = empty(name + '_legl', (-0.26, 0, 0), self.hips)
        self.leg_r = empty(name + '_legr', (0.26, 0, 0), self.hips)
        for lg in (self.leg_l, self.leg_r):
            box(name + '_leg', (0.47, 0.5, L - 0.18), (0, 0, 0), mp, 0.06, lg, origin=(0, 0, -(L - 0.18) / 2))
            box(name + '_shoe', (0.5, 0.62, 0.2), (0, -0.05, -L + 0.1), mat(shoes, 0.5), 0.05, lg)
        self.torso = empty(name + '_torso', (0, 0, 0), self.hips)
        TH = 1.2 if kid else 1.4
        box(name + '_body', (1.02, 0.54, TH), (0, 0, 0), mt, 0.08, self.torso, origin=(0, 0, TH / 2))
        self.neck = empty(name + '_neck', (0, 0, TH), self.torso)
        self.head = empty(name + '_head', (0, 0, 0.02), self.neck)
        box(name + '_skull', (0.92, 0.9, 0.9), (0, 0, 0), ms, 0.12, self.head, origin=(0, 0, 0.46))
        self.sh_l = empty(name + '_shl', (-0.75, 0, TH - 0.12), self.torso)
        self.sh_r = empty(name + '_shr', (0.75, 0, TH - 0.12), self.torso)
        for sh in (self.sh_l, self.sh_r):
            box(name + '_sleeve', (0.44, 0.46, 0.5), (0, 0, 0), mt, 0.06, sh, origin=(0, 0, -0.17))
            box(name + '_arm', (0.4, 0.42, 1.0), (0, 0, 0), ms, 0.07, sh, origin=(0, 0, -0.55))
        # hair
        mh = mat(hair_col, 0.75)
        if hair in ('short', 'long', 'bun', 'spiky'):
            box(name + '_hair', (1.0, 0.98, 0.26), (0, 0.03, 0.95), mh, 0.08, self.head)
            box(name + '_hairb', (1.0, 0.24, 0.6), (0, 0.4, 0.66), mh, 0.06, self.head)
            box(name + '_fringe', (0.96, 0.14, 0.16), (0.04, -0.42, 0.86), mh, 0.04, self.head, rot=(0, 0.08, 0))
        if hair == 'long':
            box(name + '_hairl', (0.16, 0.9, 0.95), (-0.5, 0.06, 0.45), mh, 0.05, self.head)
            box(name + '_hairr', (0.16, 0.9, 0.95), (0.5, 0.06, 0.45), mh, 0.05, self.head)
            box(name + '_hairback', (1.0, 0.2, 1.1), (0, 0.48, 0.4), mh, 0.06, self.head)
        if hair == 'bun':
            sphere(name + '_bun', 0.24, (0, 0.2, 1.18), mh, self.head)
        if hair == 'spiky':
            for i, (hx, hy) in enumerate([(-0.3, -0.2), (0, -0.25), (0.3, -0.2), (-0.2, 0.2), (0.2, 0.2)]):
                box(name + '_spike%d' % i, (0.26, 0.26, 0.3), (hx, hy, 1.12), mh, 0.04, self.head, rot=(0.3 * hy, -0.3 * hx, 0))
        if hair == 'curly':
            for i in range(10):
                a = i / 10 * 2 * math.pi
                sphere(name + '_curl%d' % i, 0.22, (0.38 * math.cos(a), 0.38 * math.sin(a) + 0.05, 0.95), mh, self.head)
            sphere(name + '_curlc', 0.3, (0, 0.05, 1.02), mh, self.head)
        if hair == 'cap':
            box(name + '_cap', (1.0, 0.98, 0.3), (0, 0.02, 0.97), mh, 0.1, self.head)
            box(name + '_brim', (0.9, 0.5, 0.08), (0, -0.62, 0.86), mh, 0.03, self.head)
        if glasses:
            mg = mat('#1d1d22', 0.3)
            for gx in (-0.2, 0.2):
                o = cyl(name + '_lens', 0.13, 0.04, (gx, -0.47, 0.5), mg, self.head, rot=(math.pi / 2, 0, 0), verts=20)
            box(name + '_bridge', (0.16, 0.03, 0.03), (0, -0.48, 0.52), mg, 0, self.head)
        # faces: one plane per expression, toggled with hide_render
        self.faces = {}
        for e in (exprs or EXPRS):
            fm = mat('#ffffff', 0.5, face_png(e, eye, blush), alpha_tex=True, key=('face', e, eye, blush))
            o = plane(f'{name}_face_{e}', 0.86, 0.86, (0, -0.462, 0.46), fm, self.head)
            o.hide_render = True
            self.faces[e] = o
        self.cur = None
        self.state = [x, y, 0.0, 0.0, face_dir]   # x, y, z, rx, face_dir
        self.last_root = 1
        self.last_pose = {}
        self._key_state(1, self.state)
        self.expr(1, 'neutral')
        self.legs_phase = 0.0

    # ---- keyframes
    def _key_state(self, f, st):
        x, y, z, rx, fd = st
        self.root.location = (x, y, z); self.root.keyframe_insert('location', frame=f)
        self.root.rotation_euler = (rx, 0, fd); self.root.keyframe_insert('rotation_euler', frame=f)
        self.last_root = max(getattr(self, 'last_root', 1), f)

    def place(self, f, x=None, y=None, face_dir=None, z=None, rx=None):
        """Hard cut to a new placement at frame f (holds the old one until f-1)."""
        if f > 1:
            self._key_state(f - 1, self.state)
        st = list(self.state)
        for i, v in enumerate((x, y, z, rx, face_dir)):
            if v is not None:
                st[i] = v
        self._key_state(f, st); self.state = st

    def move(self, f0, f1, x, y, face_dir=None):
        """Glide (no leg swing) from the current placement to (x, y) between f0 and f1."""
        self._key_state(f0, self.state)
        st = list(self.state); st[0], st[1] = x, y
        if face_dir is not None:
            st[4] = face_dir
        self._key_state(f1, st); self.state = st

    def at(self, f, x=None, y=None, face_dir=None, z=None):
        r = self.root
        if x is not None or y is not None or z is not None:
            loc = list(r.location)
            if x is not None: loc[0] = x
            if y is not None: loc[1] = y
            if z is not None: loc[2] = z
            r.location = loc; r.keyframe_insert('location', frame=f)
        if face_dir is not None:
            r.rotation_euler = (0, 0, face_dir); r.keyframe_insert('rotation_euler', frame=f)

    def pose(self, f, arm_l=None, arm_r=None, leg_l=None, leg_r=None, head=None, torso=None, hips_z=None):
        """Angles in radians. arms/legs: (forward_swing, side) ; head: (nod, turn, tilt); torso: (lean_fwd, twist)."""
        def setrot(o, rx, ry, rz):
            lf, lv = self.last_pose.get(o.name, (1, (0.0, 0.0, 0.0)))
            if lf < f - 6:   # hold the previous pose so the change takes ~0.2 s instead of drifting
                o.rotation_euler = lv; o.keyframe_insert('rotation_euler', frame=f - 5)
            o.rotation_euler = (rx, ry, rz); o.keyframe_insert('rotation_euler', frame=f)
            self.last_pose[o.name] = (f, (rx, ry, rz))
        if arm_l is not None: setrot(self.sh_l, -arm_l[0], -arm_l[1] if len(arm_l) > 1 else 0, 0)
        if arm_r is not None: setrot(self.sh_r, -arm_r[0], arm_r[1] if len(arm_r) > 1 else 0, 0)
        if leg_l is not None: setrot(self.leg_l, -leg_l, 0, 0)
        if leg_r is not None: setrot(self.leg_r, -leg_r, 0, 0)
        if head is not None:
            nod, turn, tilt = (list(head) + [0, 0, 0])[:3]
            setrot(self.head, nod, tilt, turn)
        if torso is not None:
            lean, twist = (list(torso) + [0, 0])[:2]
            setrot(self.torso, lean, 0, twist)
        if hips_z is not None:
            self.hips.location = (0, 0, hips_z); self.hips.keyframe_insert('location', frame=f)

    def rest(self, f):
        self.pose(f, arm_l=(0, 0.06), arm_r=(0, 0.06), leg_l=0, leg_r=0, head=(0, 0, 0), torso=(0, 0))

    def expr(self, f, e):
        if e not in self.faces:
            e = 'neutral'
        for k, o in self.faces.items():
            o.hide_render = (k != e)
            o.keyframe_insert('hide_render', frame=f)
        self.cur = e

    def talk(self, f0, f1, base=None, rate=4):
        base = base or self.cur or 'neutral'
        f = f0; open_ = True
        while f < f1:
            self.expr(f, 'talk' if open_ else base); open_ = not open_
            f += rate + (1 if open_ else 0)
        self.expr(f1, base)

    def blink(self, f, base=None):
        base = base or self.cur or 'neutral'
        self.expr(f, 'closed'); self.expr(f + 3, base)

    def walk(self, f0, f1, x0, y0, x1, y1, step=8, amp=0.5, run=False):
        """Walk (or run) in a straight line; turns the root to face the direction of travel."""
        ang = math.atan2(-(x1 - x0), (y1 - y0)) + math.pi
        if self.last_root < f0 - 1:
            self._key_state(f0 - 1, self.state)
        self._key_state(f0, [x0, y0, self.state[2], self.state[3], ang])
        self._key_state(f1, [x1, y1, self.state[2], self.state[3], ang])
        self.state = [x1, y1, self.state[2], self.state[3], ang]
        a = amp * (1.6 if run else 1.0)
        f = f0; ph = 0
        while f <= f1:
            s = math.sin(ph)
            self.pose(f, arm_l=(-a * s * 0.9, 0.06), arm_r=(a * s * 0.9, 0.06), leg_l=a * s, leg_r=-a * s,
                      torso=((0.18 if run else 0.04), 0))
            f += step // 2; ph += math.pi / 2 * (1 if True else 0)
        self.pose(f1 + 2, arm_l=(0, 0.06), arm_r=(0, 0.06), leg_l=0, leg_r=0, torso=(0, 0))

    def wave(self, f0, f1, arm='r'):
        f = f0; k = 0
        while f < f1:
            side = 0.35 if k % 2 else 0.05
            if arm == 'r':
                self.pose(f, arm_r=(2.7, side))
            else:
                self.pose(f, arm_l=(2.7, side))
            f += 5; k += 1
        if arm == 'r':
            self.pose(f1 + 4, arm_r=(0, 0.06))
        else:
            self.pose(f1 + 4, arm_l=(0, 0.06))

    def shiver(self, f0, f1, amt=0.05):
        f = f0; k = 0
        while f < f1:
            self.pose(f, torso=(0, amt * (1 if k % 2 else -1)))
            f += 2; k += 1
        self.pose(f1, torso=(0, 0))

    def hide(self, f, hidden=True):
        for o in [self.root] + list(self.root.children_recursive):
            if o.type == 'MESH':
                if o.name.startswith(self.name + '_face_'):
                    continue
                o.hide_render = hidden; o.keyframe_insert('hide_render', frame=f)
        for k, o in self.faces.items():
            o.hide_render = hidden or (k != (self.cur or 'neutral')); o.keyframe_insert('hide_render', frame=f)


# ------------------------------------------------------------------ props
def room(w=8, d=7, h=6, wall_tex=None, wall_col='#8fb0e8', floor_tex=None, floor_col='#c49a6c', side_walls=True, ceiling=False, front=True):
    mw = mat(wall_col, 0.8, wall_tex, scale=0.35) if wall_tex else mat(wall_col, 0.8)
    mf = mat(floor_col, 0.6, floor_tex, scale=0.3) if floor_tex else mat(floor_col, 0.6)
    box('floor', (w + 8, d + 10, 0.2), (0, d / 2 - 6.5, -0.1), mf, 0)
    box('wall_back', (w, 0.2, h), (0, d - 1.5, h / 2), mw, 0)
    if side_walls:
        box('wall_l', (0.2, d, h), (-w / 2, d / 2 - 1.5, h / 2), mw, 0)
        box('wall_r', (0.2, d, h), (w / 2, d / 2 - 1.5, h / 2), mw, 0)
    box('skirting', (w, 0.26, 0.3), (0, d - 1.62, 0.15), mat('#f3efe6', 0.5), 0.02)
    if front:
        box('wall_front', (w, 0.2, h), (0, -6.5, h / 2), mw, 0)
        if side_walls:
            box('wall_lf', (0.2, 5.0, h), (-w / 2, -4.0, h / 2), mw, 0)
            box('wall_rf', (0.2, 5.0, h), (w / 2, -4.0, h / 2), mw, 0)
    if ceiling:
        box('ceiling', (w, d, 0.2), (0, d / 2 - 1.5, h), mat('#f4f1ea', 0.9), 0)


def bed(x, y, rot=0.0, col='#5b8def', frame='#e9e3d6', w=2.4, l=3.6):
    e = empty('bed', (x, y, 0)); e.rotation_euler = (0, 0, rot)
    box('bed_frame', (w, l, 0.6), (0, 0, 0.3), mat(frame, 0.6), 0.1, e)
    box('bed_head', (w, 0.3, 1.6), (0, l / 2 - 0.15, 0.8), mat(frame, 0.6), 0.1, e)
    box('bed_mattress', (w - 0.15, l - 0.4, 0.35), (0, -0.1, 0.75), mat('#f5f2ec', 0.8), 0.12, e)
    box('bed_blanket', (w - 0.05, l * 0.6, 0.38), (0, -l * 0.18, 0.8), mat(col, 0.85), 0.14, e)
    box('bed_pillow', (w * 0.6, 0.6, 0.28), (0, l / 2 - 0.65, 1.0), mat('#ffffff', 0.85), 0.12, e)
    return e


def door(x, y, rot=0.0, col='#e8dcc8', frame='#f6f1e7', w=1.7, h=3.4):
    e = empty('door', (x, y, 0)); e.rotation_euler = (0, 0, rot)
    mf = mat(frame, 0.5)
    box('door_frame_l', (0.18, 0.3, h + 0.1), (-w / 2 - 0.09, 0, (h + 0.1) / 2), mf, 0.03, e)
    box('door_frame_r', (0.18, 0.3, h + 0.1), (w / 2 + 0.09, 0, (h + 0.1) / 2), mf, 0.03, e)
    box('door_frame_t', (w + 0.36, 0.3, 0.18), (0, 0, h + 0.09), mf, 0.03, e)
    box('door_dark', (w, 0.05, h), (0, 0.12, h / 2), mat('#0c0c10', 1.0), 0, e)
    hinge = empty('door_hinge', (-w / 2, 0, 0), e)
    box('door_panel', (w, 0.12, h), (0, 0, 0), mat(col, 0.55), 0.04, hinge, origin=(w / 2, 0, h / 2))
    sphere('door_knob', 0.08, (w - 0.2, -0.12, h * 0.48), mat('#d4b04a', 0.3, metal=0.8), hinge)
    return e, hinge


def window(x, y, z, w=2.2, h=1.8, sky='#bfe3ff', emit=1.5, rot=0.0):
    e = empty('window', (x, y, z)); e.rotation_euler = (0, 0, rot)
    glass = box('win_glass', (w, 0.05, h), (0, 0, 0), mat(sky, 0.2, emit=emit, key=('sky', sky, emit)), 0, e)
    mf = mat('#ffffff', 0.5)
    for gx, gz, sw, sh in [(0, h / 2, w + 0.2, 0.12), (0, -h / 2, w + 0.2, 0.12), (-w / 2, 0, 0.12, h), (w / 2, 0, 0.12, h), (0, 0, 0.08, h), (0, 0, w, 0.08)]:
        box('win_frame', (sw, 0.16, sh), (gx, -0.04, gz), mf, 0.02, e)
    return e, glass


def lamp(x, y, z=0.0, shade='#ffd27a', power=60, parent=None):
    e = empty('lamp', (x, y, z), parent)
    cyl('lamp_base', 0.25, 0.1, (0, 0, 0.05), mat('#3a3a40', 0.4), e)
    cyl('lamp_pole', 0.04, 1.1, (0, 0, 0.6), mat('#3a3a40', 0.4), e)
    cyl('lamp_shade', 0.35, 0.45, (0, 0, 1.25), mat(shade, 0.6, emit=1.2, key=('shade', shade)), e)
    ld = bpy.data.lights.new('lamp_light', 'POINT'); ld.energy = power; ld.color = hexcol(shade)[:3]; ld.shadow_soft_size = 0.3
    lo = bpy.data.objects.new('lamp_light', ld); bpy.context.scene.collection.objects.link(lo); lo.parent = e; lo.location = (0, 0, 1.25)
    return e, ld


def sun(energy=3.0, rot=(0.9, 0.2, 0.6), col='#fff3e0', angle=0.12):
    ld = bpy.data.lights.new('sun', 'SUN'); ld.energy = energy; ld.color = hexcol(col)[:3]; ld.angle = angle
    o = bpy.data.objects.new('sun', ld); bpy.context.scene.collection.objects.link(o); o.rotation_euler = rot
    return o, ld


def area(loc, energy=300, size=4.0, col='#ffffff', target=(0, 0, 1)):
    ld = bpy.data.lights.new('area', 'AREA'); ld.energy = energy; ld.size = size; ld.color = hexcol(col)[:3]
    o = bpy.data.objects.new('area', ld); bpy.context.scene.collection.objects.link(o); o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o, ld


def key_light(ld, f, energy=None, color=None):
    if energy is not None:
        ld.energy = energy; ld.keyframe_insert('energy', frame=f)
    if color is not None:
        ld.color = hexcol(color)[:3]; ld.keyframe_insert('color', frame=f)


# ------------------------------------------------------------------ camera
class Camera:
    def __init__(self, lens=32):
        cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.sensor_width = 36
        self.cam = bpy.data.objects.new('cam', cd); bpy.context.scene.collection.objects.link(self.cam)
        bpy.context.scene.camera = self.cam
        self.tgt = empty('cam_target', (0, 0, 2))
        c = self.cam.constraints.new('TRACK_TO'); c.target = self.tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
        self.data = cd

    def shot(self, f0, f1, pos0, tgt0, pos1=None, tgt1=None, lens0=None, lens1=None):
        """A shot from frame f0 to f1 (inclusive), moving linearly from (pos0, tgt0) to (pos1, tgt1)."""
        pos1 = pos1 or pos0; tgt1 = tgt1 or tgt0
        for f, p, t, l in ((f0, pos0, tgt0, lens0), (f1, pos1, tgt1, lens1 or lens0)):
            self.cam.location = p; self.cam.keyframe_insert('location', frame=f)
            self.tgt.location = t; self.tgt.keyframe_insert('location', frame=f)
            if l:
                self.data.lens = l; self.data.keyframe_insert('lens', frame=f)


def finalize():
    """Linear interpolation for camera moves (so cuts stay clean), constant for visibility keys."""
    for o in bpy.data.objects:
        ad = o.animation_data
        if not ad or not ad.action:
            continue
        for fc in _fcurves(ad.action):
            for kp in fc.keyframe_points:
                if fc.data_path == 'hide_render':
                    kp.interpolation = 'CONSTANT'
                elif o.name in ('cam', 'cam_target'):
                    kp.interpolation = 'LINEAR'
    for dat in list(bpy.data.cameras) + list(bpy.data.lights) + [bpy.context.scene.world.node_tree]:
        ad = getattr(dat, 'animation_data', None)
        if ad and ad.action:
            for fc in _fcurves(ad.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'


def _fcurves(action):
    if hasattr(action, 'fcurves') and len(getattr(action, 'fcurves', [])) > 0:
        return list(action.fcurves)
    out = []
    for layer in getattr(action, 'layers', []):
        for strip in layer.strips:
            for cb in getattr(strip, 'channelbags', []):
                out.extend(cb.fcurves)
    return out


def render(out_dir, f0, f1):
    sc = bpy.context.scene
    os.makedirs(out_dir, exist_ok=True)
    sc.frame_start, sc.frame_end = f0, f1
    sc.render.filepath = os.path.join(out_dir, 'f_')
    bpy.ops.render.render(animation=True)
