"""Bright sunny snowy blocky town, shadow episode. Global timeline (frame = t*30+1)."""
import bpy, math, sys, random, os
from mathutils import Vector

FPS = 30
def F(t): return int(round(t * FPS)) + 1
def F2(t0, dur): return F(t0) + max(1, int(round(dur * FPS)))

random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = FPS

_mats = {}
def mat(name, col, emit=0.0, rough=0.8, ecol=None):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*(ecol or col), 1)
        b.inputs["Emission Strength"].default_value = emit
    _mats[name] = m; return m

def box(name, loc, size, m, parent=None, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    sx, sy, sz = [s / 2 for s in size]
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f); me.update(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot
    return o

def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); S.collection.objects.link(o)
    o.location = loc
    if parent: o.parent = parent
    return o

def prism(name, loc, w, d, h, m):
    me = bpy.data.meshes.new(name)
    v = [(-w/2, -d/2, 0), (w/2, -d/2, 0), (w/2, d/2, 0), (-w/2, d/2, 0), (-w/2, 0, h), (w/2, 0, h)]
    f = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]
    me.from_pydata(v, [], f); me.update()
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    o.location = loc; o.data.materials.append(m); return o

def key(o, path, frame, val):
    getattr(o, path)[:] = val
    o.keyframe_insert(path, frame=frame)

C = dict(
    snow=mat("snow", (0.86, 0.9, 0.97), rough=0.9), road=mat("road", (0.2, 0.21, 0.24), rough=0.6),
    print=mat("print", (0.05, 0.06, 0.11), rough=0.9), wet=mat("wet", (0.02, 0.018, 0.016), rough=0.08),
    post=mat("post", (0.08, 0.08, 0.09)), lamp=mat("lamp", (1, 0.85, 0.5), emit=0.5),
    win=mat("win", (0.55, 0.8, 1.0), emit=0.6, ecol=(0.6, 0.85, 1.0)), windark=mat("windark", (0.3, 0.5, 0.75)),
    door=mat("door", (0.5, 0.12, 0.08)), skin=mat("skin", (0.85, 0.65, 0.45)),
    black=mat("black", (0.004, 0.004, 0.004)), moon=mat("moon", (0.8, 0.85, 1), emit=6),
    star=mat("star", (1, 1, 1), emit=30), tree=mat("tree", (0.06, 0.3, 0.1)),
    trunk=mat("trunk", (0.08, 0.04, 0.02)), roofsnow=mat("roofsnow", (0.85, 0.88, 0.95), rough=0.9),
    wood=mat("wood", (0.16, 0.09, 0.045), rough=0.5), brass=mat("brass", (0.7, 0.5, 0.15), rough=0.3),
    eye=mat("miloeye", (1, 0.95, 0.8), emit=40),
)
WALLS = [(0.85, 0.25, 0.2), (0.2, 0.42, 0.85), (0.95, 0.72, 0.18), (0.3, 0.68, 0.38), (0.85, 0.42, 0.68), (0.92, 0.9, 0.84)]

# ---------- world ----------
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True
nt = W.node_tree; bg = nt.nodes["Background"]
bg.inputs[0].default_value = (0.3, 0.55, 1.0, 1); bg.inputs[1].default_value = 0.4
vol = nt.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Density"].default_value = 0.014
vol.inputs["Color"].default_value = (0.45, 0.52, 0.8, 1)
_lp = nt.nodes.new("ShaderNodeLightPath"); _sky = nt.nodes.new("ShaderNodeBackground"); _sky.inputs[0].default_value = (0.05, 0.28, 1.0, 1); _sky.inputs[1].default_value = 1.0
_mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(_lp.outputs["Is Camera Ray"], _mx.inputs[0]); nt.links.new(bg.outputs[0], _mx.inputs[1]); nt.links.new(_sky.outputs[0], _mx.inputs[2])
nt.links.new(_mx.outputs[0], nt.nodes["World Output"].inputs["Surface"])
# volume fog removed (noisy at low spp); haze added in post

box("ground", (0, 0, -0.1), (400, 120, 0.2), C["snow"])
box("road", (0, -2.5, 0.0), (400, 6, 0.06), C["road"])
for x in range(-120, 120, 7):  # snow drifts on road edges
    box(f"dr{x}", (x + random.uniform(0, 3), 0.55, 0.03), (random.uniform(2, 5), 0.5, 0.12), C["snow"])
    box(f"drs{x}", (x + random.uniform(0, 3), -5.55, 0.03), (random.uniform(2, 5), 0.5, 0.12), C["snow"])


# ---------- footprints ----------
def path_prints(pts, step=0.62, gap=0.17):
    """polyline -> list of (x, y, heading, side)"""
    out = []; side = 1; carry = 0.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay); h = math.atan2(by - ay, bx - ax)
        d = carry
        while d < L:
            px, py = ax + (bx - ax) * d / L, ay + (by - ay) * d / L
            nx, ny = -math.sin(h), math.cos(h)
            out.append((px + nx * gap * side, py + ny * gap * side, h, side)); side = -side; d += step
        carry = d - L
    return out

def trail(name, pts, m, z=0.012, step=0.62, parent=None, size=(0.46, 0.22)):
    """one mesh with flat boot prints (boot = toe block + heel block)"""
    me = bpy.data.meshes.new(name); V = []; Fc = []
    def quad(cx, cy, h, lx, ly, ox):
        c, s = math.cos(h), math.sin(h)
        ox_w = (cx + c * ox, cy + s * ox); i = len(V)
        for dx, dy in ((-lx, -ly), (lx, -ly), (lx, ly), (-lx, ly)):
            V.append((ox_w[0] + c * dx - s * dy, ox_w[1] + s * dx + c * dy, z))
        Fc.append((i, i + 1, i + 2, i + 3))
    for px, py, h, sd in path_prints(pts, step):
        quad(px, py, h, size[0] * 0.33, size[1] / 2, 0.08)
        quad(px, py, h, size[0] * 0.15, size[1] / 2 * 0.85, -0.17)
    me.from_pydata(V, [], Fc); me.update(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def door_open(dp, t0, opn=True, dur=0.6, ang=100):
    a, b = (0, math.radians(ang)) if opn else (math.radians(ang), 0)
    key(dp, "rotation_euler", F(t0), (0, 0, a)); key(dp, "rotation_euler", F2(t0, dur), (0, 0, b))

HOUSES = {}
def house(name, x, y, side=1, wi=0, lit=None):
    wcol = mat("wall%d" % (wi % 6), WALLS[wi % 6])
    w, d, h = 7, 6, 4.2
    box(name, (x, y, h / 2), (w, d, h), wcol)
    prism(name + "_roof", (x, y, h), w + 0.6, d + 0.6, 2.6, C["roofsnow"])
    fy = y - side * (d / 2)
    # door recess (black) + hinged door
    box(name + "_hole", (x + 1.6, fy - side * 0.012, 1.1), (1.1, 0.01, 2.2), C["black"])
    dp = empty(name + "_dp", (x + 1.05, fy - side * 0.05, 0))
    box(name + "_door", (0.55, 0, 1.1), (1.1, 0.08, 2.2), C["door"], dp)
    box(name + "_knob", (0.95, -side * 0.06, 1.05), (0.08, 0.06, 0.08), C["brass"], dp)
    if side == -1: dp.rotation_euler.z = 0
    lit = random.random() < 0.6 if lit is None else lit
    box(name + "_w1", (x - 1.6, fy - side * 0.02, 2.4), (1.4, 0.06, 1.2), C["win"] if lit else C["windark"])
    box(name + "_w2", (x, fy - side * 0.02, 3.7), (1.0, 0.06, 0.5), C["windark"])
    box(name + "_chim", (x - 2, y + 1, h + 2.2), (0.7, 0.7, 1.6), wcol)
    box(name + "_chims", (x - 2, y + 1, h + 3.05), (0.76, 0.76, 0.12), C["snow"])
    pl = bpy.data.lights.new(name + "_pl", "POINT"); pl.energy = 35; pl.color = (1, 0.6, 0.3); pl.shadow_soft_size = 0.1; pl.use_shadow = False
    po = bpy.data.objects.new(name + "_pl", pl); S.collection.objects.link(po); po.location = (x + 1.6, fy - side * 0.6, 2.7)
    box(name + "_plb", (x + 1.6, fy - side * 0.06, 2.6), (0.22, 0.12, 0.3), C["lamp"])
    HOUSES[name] = dict(door=dp, x=x, y=y, fy=fy, light=pl)
    return HOUSES[name]

def streetlight(name, x, y, side=1):
    box(name + "_pole", (x, y, 2.6), (0.18, 0.18, 5.2), C["post"])
    box(name + "_arm", (x, y - side * 0.6, 5.2), (0.12, 1.3, 0.12), C["post"])
    box(name + "_cap", (x, y - side * 0.6, 5.3), (0.2, 1.3, 0.08), C["snow"])
    box(name + "_bulb", (x, y - side * 1.2, 5.05), (0.45, 0.45, 0.2), C["lamp"])
    L = bpy.data.lights.new(name + "_L", "POINT"); L.energy = 300; L.color = (1, 0.62, 0.3); L.shadow_soft_size = 0.0; L.use_shadow = False; L.volume_factor = 0.5
    o = bpy.data.objects.new(name + "_L", L); S.collection.objects.link(o)
    o.location = (x, y - side * 1.2, 4.8); return o

def tree(name, x, y, s=1.0):
    box(name + "_t", (x, y, 1.2 * s), (0.5 * s, 0.5 * s, 2.4 * s), C["trunk"])
    box(name + "_c1", (x, y, 3.2 * s), (2.6 * s, 2.6 * s, 1.8 * s), C["tree"])
    box(name + "_s1", (x, y, 4.15 * s), (2.7 * s, 2.7 * s, 0.14 * s), C["snow"])
    box(name + "_c2", (x, y, 4.8 * s), (1.6 * s, 1.6 * s, 1.2 * s), C["tree"])
    box(name + "_s2", (x, y, 5.45 * s), (1.7 * s, 1.7 * s, 0.14 * s), C["snow"])


sunl = bpy.data.lights.new("sun", "SUN"); sunl.energy = 6.5; sunl.color = (1, 0.95, 0.85); sunl.angle = math.radians(3.0)
SUN_D = Vector((0.62, 0.42, -0.66)).normalized()
sun = bpy.data.objects.new("sun", sunl); S.collection.objects.link(sun)
sun.rotation_euler = SUN_D.to_track_quat("-Z", "Y").to_euler()
try: sunl.use_shadow = True
except Exception: pass

# ---------- characters ----------
def char(name, shirt, pants, head=None):
    hm = head or C["skin"]
    r = empty(name, (0, 0, -50)); parts = {}
    for side, sx in (("L", -0.25), ("R", 0.25)):
        p = empty(f"{name}_leg{side}", (sx, 0, 1.0), r)
        box(f"{name}_legm{side}", (0, 0, -0.5), (0.46, 0.48, 1.0), pants, p)
        box(f"{name}_boot{side}", (0, -0.06, -0.93), (0.5, 0.62, 0.16), C["black"], p)
        parts["leg" + side] = p
    box(f"{name}_torso", (0, 0, 1.5), (1.0, 0.5, 1.0), shirt, r)
    for side, sx in (("L", -0.73), ("R", 0.73)):
        p = empty(f"{name}_arm{side}", (sx, 0, 1.95), r)
        box(f"{name}_armm{side}", (0, 0, -0.45), (0.44, 0.46, 1.0), shirt, p)
        box(f"{name}_hand{side}", (0, 0, -1.02), (0.4, 0.42, 0.2), hm, p)
        parts["arm" + side] = p
    hp = empty(f"{name}_headp", (0, 0, 2.0), r); parts["head"] = hp
    box(f"{name}_head", (0, 0, 0.36), (0.7, 0.66, 0.66), hm, hp)
    parts["root"] = r
    return parts

def face(p, name, eye=None, mouth=True):
    em = eye or C["black"]
    for sx in (-0.15, 0.15):
        box(f"{name}_eye{sx}", (sx, -0.335, 0.42), (0.1, 0.03, 0.12), em, p["head"])
    if mouth: box(f"{name}_mouth", (0, -0.335, 0.22), (0.22, 0.03, 0.04), C["black"], p["head"])

OFF = (0, 0, -50)
def place(p, t, loc, rz=None):
    r = p["root"]; r.location = loc; r.keyframe_insert("location", frame=F(t))
    if rz is not None: r.rotation_euler.z = rz; r.keyframe_insert("rotation_euler", frame=F(t))
def appear(p, t, loc, rz, prev=None, prz=None):
    r = p["root"]
    r.location = prev or OFF; r.keyframe_insert("location", frame=F(t) - 1)
    r.rotation_euler.z = rz if prz is None else prz; r.keyframe_insert("rotation_euler", frame=F(t) - 1)
    r.location = loc; r.keyframe_insert("location", frame=F(t))
    r.rotation_euler.z = rz; r.keyframe_insert("rotation_euler", frame=F(t))
def move(p, t0, t1, a, b, rz0, rz1=None, smooth=True):
    rz1 = rz0 if rz1 is None else rz1
    f0, f1 = F(t0), F(t1); r = p["root"]
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0); e = u * u * (3 - 2 * u) if smooth else u
        r.location = [a[i] + (b[i] - a[i]) * e for i in range(3)]; r.keyframe_insert("location", frame=f)
        r.rotation_euler.z = rz0 + (rz1 - rz0) * e; r.keyframe_insert("rotation_euler", frame=f)
def walk(p, t0, t1, a, b, rz, step=0.33):
    move(p, t0, t1, a, b, rz, smooth=False)
    t = t0; s = 1
    while t <= t1 + 1e-6:
        for k, sg in (("legL", 1), ("legR", -1), ("armL", -1), ("armR", 1)):
            key(p[k], "rotation_euler", F(t), (math.radians(28 * s * sg), 0, 0))
        t += step; s = -s
    for k in ("legL", "legR", "armL", "armR"):
        key(p[k], "rotation_euler", F(t1 + 0.2), (0, 0, 0))
def pose(p, part, t, rx=0, ry=0, rz=0):
    key(p[part], "rotation_euler", F(t), (math.radians(rx), math.radians(ry), math.radians(rz)))

def hair(p, n, m, bun=False):
    box(n + "_hair", (0, 0.02, 0.72), (0.74, 0.7, 0.16), m, p["head"])
    box(n + "_hairb", (0, 0.3, 0.42), (0.74, 0.1, 0.6), m, p["head"])
    if bun: box(n + "_bun", (0, 0.3, 0.85), (0.3, 0.3, 0.3), m, p["head"])

def vis(objs, t, on):
    for o in objs: o.hide_render = not on; o.keyframe_insert("hide_render", frame=F(t))

# ---------- layout ----------
NX = [x for x in range(-132, 180, 12) if x not in (96, 108)]
for i, x in enumerate(NX):
    house(f"hN{x}", x, 8, 1, i, lit=(x in (0, 12, 36)) or (x not in (24, -12) and None))
    tree(f"trN{i}", x + 6, 9.8, 0.9 + 0.2 * (i % 2))
for i, x in enumerate(NX):
    house(f"hS{x}", x + 6, -14, -1, i + 3)
for x in (-42, -18, 6, 30, 54):
    streetlight(f"sl{x}", x, 1.0, 1)
for x in range(-45, 60, 18):
    streetlight(f"slS{x}", x, -6.0, -1)
for x in NX:  # driveways
    box(f"dw{x}", (x - 1.6, 2.7, 0.0), (4.4, 4.6, 0.07), C["road"])

def setE(o, pairs, attr="energy"):
    for t, e in pairs:
        setattr(o, attr, e); o.keyframe_insert(attr, frame=F(t))
# ================= EPISODE: IF YOUR SHADOW WALKS AWAY, NEVER FOLLOW IT =================
DUR = 46.0
from mathutils import Matrix

# daylight: drop the night point lights from the base town
for o in list(bpy.data.objects):
    if o.type == "LIGHT" and o.data.type == "POINT":
        bpy.data.objects.remove(o)

def fill(t0, t1, loc, e=60, col=(1, 0.95, 0.9)):
    L = bpy.data.lights.new("fill", "POINT"); L.color = col; L.use_shadow = False; L.shadow_soft_size = 1.5
    o = bpy.data.objects.new("fill", L); S.collection.objects.link(o); o.location = loc
    setE(L, [(0, 0), (t0, e), (t1, 0)] if t0 > 0 else [(0, e), (t1, 0)])
    return L

def put(p, t, loc, rot):
    r = p["root"]; r.location = loc; r.rotation_euler = rot
    r.keyframe_insert("location", frame=F(t)); r.keyframe_insert("rotation_euler", frame=F(t))

def stand(p, t, loc, rz):
    put(p, t, loc, (0, 0, rz))
    for k in ("armL", "armR", "legL", "legR", "head"): pose(p, k, t, 0)

def arms(p, t, rx, ry=0):
    pose(p, "armL", t, rx, -ry); pose(p, "armR", t, rx, ry)

def face_dir(px, py, tx, ty):
    """rz so a character (face = local -y) looks from p toward t"""
    return math.atan2(-(tx - px), ty - py) + math.pi

def walk(p, t0, t1, a, b, rz, step=0.33):
    """bouncy walk: root bob + slight roll, eased limb swings"""
    f0, f1 = F(t0), F(t1); r = p["root"]
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0); t = (f - 1) / FPS; ph = (t - t0) / step * math.pi
        r.location = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + 0.1 * abs(math.sin(ph)))
        r.rotation_euler = (0, 0.05 * math.sin(ph), rz)
        r.keyframe_insert("location", frame=f); r.keyframe_insert("rotation_euler", frame=f)
    t = t0; s_ = 1
    while t <= t1 + 1e-6:
        for k, sg in (("legL", 1), ("legR", -1), ("armL", -1), ("armR", 1)):
            key(p[k], "rotation_euler", F(t), (math.radians(32 * s_ * sg), 0, 0))
        t += step; s_ = -s_
    for k in ("legL", "legR", "armL", "armR"):
        key(p[k], "rotation_euler", F(t1), (0, 0, 0))

def idle(p, t0, t1, rz, amp=1.6, per=0.55, ph=0.0):
    """breathing sway on the root (keeps location keys)"""
    r = p["root"]; t = t0; i = 0
    while t <= t1:
        r.rotation_euler = (math.radians(amp * math.sin(i * math.pi / 2 + ph) * 0.5), math.radians(amp * math.cos(i * math.pi / 2 + ph)), rz)
        r.keyframe_insert("rotation_euler", frame=F(t)); t += per; i += 1

BLINKERS = []
def blinks(n, t0=0.0, t1=None, seed=0):
    objs = [o for o in bpy.data.objects if o.name.startswith(n + "_eye")]
    rnd = random.Random(seed); t = t0 + rnd.uniform(0.3, 1.5); t1 = DUR if t1 is None else t1
    while t < t1:
        f = F(t)
        for o in objs:
            for ff, sc in ((f - 1, 1.0), (f, 0.12), (f + 2, 0.12), (f + 3, 1.0)):
                o.scale = (1, 1, sc); o.keyframe_insert("scale", frame=ff)
        t += rnd.uniform(1.8, 3.4)

def set_expr(p, t, expr):
    for e, objs in p["faces"].items(): vis(objs, t, e == expr)

def walk_to(p, t0, t1, a, b, step=0.33):
    rz = face_dir(a[0], a[1], b[0], b[1]); walk(p, t0, t1, a, b, rz, step)

def noshadow(p):
    for o in bpy.data.objects:
        if o.name == p["root"].name or o.name.startswith(p["root"].name + "_"):
            o.visible_shadow = False

def kids_of(root):
    out = [root]
    for c in root.children: out += kids_of(c)
    return out

# ---------- faces with expressions ----------
WHITE = mat("white", (1, 1, 1), emit=3.0)
def face2(p, n, expr="neutral", eye=None):
    em = eye or C["black"]; h = p["head"]
    for sx in (-0.15, 0.15):
        box(f"{n}_eye{sx}", (sx, -0.335, 0.43), (0.12, 0.03, 0.15), em, h)
        box(f"{n}_eyew{sx}", (sx + 0.025, -0.352, 0.47), (0.04, 0.01, 0.045), WHITE, h)
    B = C["black"]; fs = {}
    fs["smile"] = [box(f"{n}_ms", (0, -0.335, 0.22), (0.26, 0.03, 0.05), B, h)] + \
        [box(f"{n}_mc{sx}", (sx, -0.335, 0.255), (0.05, 0.03, 0.06), B, h) for sx in (-0.14, 0.14)]
    fs["worried"] = [box(f"{n}_mw", (0, -0.335, 0.2), (0.16, 0.03, 0.04), B, h)] + \
        [box(f"{n}_bw{sx}", (sx, -0.335, 0.58), (0.17, 0.03, 0.04), B, h, rot=(0, r, 0)) for sx, r in ((-0.15, -0.35), (0.15, 0.35))]
    fs["O"] = [box(f"{n}_mo", (0, -0.335, 0.2), (0.13, 0.03, 0.14), B, h)] + \
        [box(f"{n}_bo{sx}", (sx, -0.335, 0.6), (0.17, 0.03, 0.04), B, h, rot=(0, r, 0)) for sx, r in ((-0.15, -0.3), (0.15, 0.3))]
    fs["neutral"] = [box(f"{n}_mn", (0, -0.335, 0.22), (0.2, 0.03, 0.04), B, h)]
    p["faces"] = fs; set_expr(p, 0, expr)

def person(name, shirt, pants, hairm, expr="neutral", bun=False, cast=True):
    p = char(name, shirt, pants); face2(p, name, expr); hair(p, name, hairm, bun)
    if not cast: noshadow(p)
    return p

# ---------- shadows ----------
SHD = bpy.data.materials.new("shd"); SHD.use_nodes = True
_b = SHD.node_tree.nodes["Principled BSDF"]; _b.inputs["Base Color"].default_value = (0.0, 0.01, 0.04, 1)
_b.inputs["Alpha"].default_value = 0.62; _b.inputs["Roughness"].default_value = 1.0
try: SHD.surface_render_method = "BLENDED"
except Exception: SHD.blend_method = "BLEND"
INK = mat("ink", (0.018, 0.018, 0.026), rough=0.6)
SHADE_RZ = math.atan2(-SUN_D.x, SUN_D.y) if False else None
# head of a flat shadow points along the sun's horizontal travel direction
_hd = Vector((SUN_D.x, SUN_D.y)).normalized()
SH_RZ = math.atan2(_hd.x, -_hd.y)          # (sin rz, -cos rz) = head direction
SH_LEN = math.hypot(SUN_D.x, SUN_D.y) / -SUN_D.z

def flat(name, m=SHD, extra=None):
    """flattened character lying on the ground = a shadow. root at the feet."""
    p = char(name, m, m, head=m)
    if extra: extra(p, name, m)
    for o in kids_of(p["root"]):
        if o.type == "MESH": o.visible_shadow = False; o.data.materials[0] = m
    return p

def flat_put(p, t, loc, rx=90, sy=0.04, sz=None, rz=None, sx=1.0):
    r = p["root"]; r.location = (loc[0], loc[1], 0.06 if len(loc) < 3 else loc[2])
    r.rotation_euler = (math.radians(rx), 0, SH_RZ if rz is None else rz)
    r.scale = (sx, sy, SH_LEN if sz is None else sz)
    for k in ("location", "rotation_euler", "scale"): r.keyframe_insert(k, frame=F(t))

def flat_walk(p, t0, t1, a, b, step=0.3, rise=None):
    """shadow slides from a to b, legs scissoring in the ground plane"""
    f0, f1 = F(t0), F(t1)
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        flat_put(p, (f - 1) / FPS, (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
    t = t0; s = 1
    while t <= t1 + 1e-6:
        for k, sg in (("legL", 1), ("legR", -1), ("armL", -1), ("armR", 1)):
            key(p[k], "rotation_euler", F(t), (0, math.radians(18 * s * sg), 0))
        t += step; s = -s
    for k in ("legL", "legR", "armL", "armR"): key(p[k], "rotation_euler", F(t1), (0, 0, 0))

def flat_rise(p, t0, t1, loc, sz0=None, sz1=1.0, sy1=1.0, rz=None, sx0=1.0, sx1=1.0):
    """shadow peels up off the ground into a standing figure"""
    f0, f1 = F(t0), F(t1); sz0 = SH_LEN if sz0 is None else sz0
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0); e = u * u * (3 - 2 * u)
        flat_put(p, (f - 1) / FPS, (loc[0], loc[1], 0.06), rx=90 * (1 - e), sy=0.04 + (sy1 - 0.04) * e, sz=sz0 + (sz1 - sz0) * e, rz=rz, sx=sx0 + (sx1 - sx0) * e)

def attach_shadow(p, name, extra=None):
    """flat shadow parented to a person (static silhouette), person casts no real shadow"""
    noshadow(p)
    s = flat(name, SHD, extra); r = s["root"]; r.parent = p["root"]
    r.location = (0, 0, 0.06); r.rotation_euler = (math.radians(90), 0, SH_RZ); r.scale = (1, 0.04, SH_LEN)
    s["fix"] = True
    return s

def fix_attached(s, p):
    """keep attached shadow aligned to the sun whatever the owner's heading (keys owner rz)"""
    r = s["root"]; pr = p["root"]
    fc = None
    for f in range(1, F(DUR) + 2, 3):
        S.frame_set(f); r.rotation_euler = (math.radians(90), 0, SH_RZ - pr.rotation_euler.z); r.location = (0, 0, 0.06 / max(pr.scale.z, 0.01))
        r.keyframe_insert("rotation_euler", frame=f)

def shadow_man(name, hairm=None, extra=None, grin=False, eyes=False, shirt=None):
    """standing 3D shadow person: ink black, featureless"""
    p = char(name, shirt or INK, INK, head=INK)
    if hairm is not None: hair(p, name, INK)
    if extra: extra(p, name, INK)
    if grin:
        box(name + "_grin", (0, -0.338, 0.22), (0.46, 0.03, 0.09), WHITE, p["head"])
        for i in range(5): box(name + f"_tooth{i}", (-0.18 + i * 0.09, -0.345, 0.22), (0.02, 0.02, 0.09), INK, p["head"])
    if eyes:
        for sx in (-0.15, 0.15): box(f"{name}_e{sx}", (sx, -0.338, 0.47), (0.12, 0.03, 0.12), WHITE, p["head"])
    for o in kids_of(p["root"]):
        if o.type == "MESH": o.visible_shadow = False
    return p

# ---------- cast ----------
BROWN = mat("brown", (0.35, 0.18, 0.06)); GRAY = mat("gray", (0.75, 0.75, 0.78)); DARKH = mat("darkh", (0.05, 0.03, 0.02))
ORANGE = mat("orange", (1.0, 0.42, 0.05)); BLUEJ = mat("bluej", (0.1, 0.25, 0.6)); PURPLE = mat("purple", (0.5, 0.15, 0.65))
PLAID = mat("plaid", (0.75, 0.06, 0.05)); TEAL = mat("teal", (0.0, 0.6, 0.6)); JEANS = mat("jeans", (0.1, 0.18, 0.4))

def dale_extra(p, n, m):
    box(n + "_must", (0, -0.34, 0.29), (0.38, 0.04, 0.07), m if m in (SHD, INK) else BROWN, p["head"])
dale = person("dale", ORANGE, BLUEJ, BROWN, "worried", cast=False); dale_extra(dale, "dale", None); noshadow(dale)
dale_sh = attach_shadow(dale, "daleA")
dale_free = flat("daleF")
dale_ink = shadow_man("daleI", hairm=True, extra=lambda p, n, m: box(n + "_must", (0, -0.34, 0.29), (0.38, 0.04, 0.07), m, p["head"]))
shovel = empty("shovel", (0, 0, 0), dale_ink["armR"])
box("shv_h", (0, -0.15, -1.0), (0.1, 0.1, 1.6), C["wood"], shovel, rot=(math.radians(60), 0, 0))
box("shv_b", (0, -0.9, -1.55), (0.6, 0.06, 0.45), mat("shvb", (0.55, 0.6, 0.65), rough=0.3), shovel, rot=(math.radians(60), 0, 0))

ortiz = person("ortiz", PURPLE, mat("ortP", (0.25, 0.2, 0.3)), GRAY, "neutral", bun=True, cast=False)
box("ortiz_glasses", (0, -0.345, 0.44), (0.5, 0.02, 0.05), C["black"], ortiz["head"]); noshadow(ortiz)
ortiz_sh = attach_shadow(ortiz, "ortA")
ortiz_free = flat("ortF")

bros = []; bro_free = []
for i, bc in enumerate([(0.9, 0.75, 0.1), (0.1, 0.55, 0.2), (0.15, 0.35, 0.9)]):
    b = person(f"hb{i}", PLAID, mat(f"hbP{i}", (0.2, 0.15, 0.1)), BROWN, ["neutral", "worried", "neutral"][i], cast=False)
    box(f"hb{i}_beard", (0, -0.34, 0.16), (0.62, 0.04, 0.22), BROWN, b["head"])
    box(f"hb{i}_cap", (0, 0, 0.78), (0.74, 0.7, 0.22), mat(f"hbc{i}", bc), b["head"])
    noshadow(b); bros.append(b); bro_free.append(flat(f"hbF{i}"))

me = person("me", TEAL, JEANS, DARKH, "neutral", cast=False)
box("me_hood", (0, 0.32, 0.3), (0.8, 0.12, 0.6), TEAL, me["head"]); noshadow(me)
me_sh = attach_shadow(me, "meA")
me_free = flat("meF")
me_ink = shadow_man("meI", hairm=True, grin=True, eyes=True, shirt=TEAL)
box("meI_hood", (0, 0.32, 0.3), (0.8, 0.12, 0.6), TEAL, me_ink["head"])

MS = mat("miloS", (1.0, 0.8, 0.05), rough=0.35); MP = mat("miloP", (0.04, 0.04, 0.05)); MRED = mat("red", (0.8, 0.03, 0.03))
def make_milo(name):
    m = char(name, MS, MP, head=C["black"])
    for sx in (-0.15, 0.15): box(f"{name}_eye{sx}", (sx, -0.335, 0.42), (0.13, 0.03, 0.15), C["eye"], m["head"])
    box(name + "_beanie", (0, 0, 0.78), (0.76, 0.72, 0.3), MRED, m["head"])
    box(name + "_hood", (0, 0.32, 0.35), (0.86, 0.3, 0.8), MS, m["head"])
    box(name + "_coat", (0, 0, 0.8), (1.12, 0.62, 0.75), MS, m["root"])
    for o in kids_of(m["root"]):
        if o.type == "MESH": o.visible_shadow = False
    return m
milo = make_milo("milo")

# extras with REAL shadows (contrast with shadowless Milo)
EXTRA_C = [((0.9, 0.2, 0.5), (0.2, 0.2, 0.3), DARKH), ((0.2, 0.7, 0.9), (0.3, 0.2, 0.1), BROWN), ((0.95, 0.85, 0.2), (0.1, 0.1, 0.2), mat("blond", (0.85, 0.65, 0.2))),
           ((0.45, 0.8, 0.25), (0.2, 0.2, 0.25), mat("redh", (0.6, 0.15, 0.05)))]
extras = [person(f"ex{i}", mat(f"exS{i}", s), mat(f"exP{i}", pnt), h, ["smile", "neutral", "O", "smile"][i], bun=i % 2 == 0) for i, (s, pnt, h) in enumerate(EXTRA_C)]
crowd = [person(f"cr{i}", mat(f"crS{i}", c), mat(f"crP{i}", (0.15, 0.15, 0.2)), [DARKH, BROWN, GRAY][i % 3], ["smile", "neutral", "O"][i % 3], bun=i % 2 == 1)
         for i, c in enumerate([(0.95, 0.5, 0.1), (0.2, 0.6, 0.95), (0.9, 0.2, 0.3), (0.5, 0.85, 0.3), (0.7, 0.3, 0.9), (0.95, 0.9, 0.3)])]
frozen = [person(f"fz{i}", mat(f"exS{i}", s), mat(f"exP{i}", pnt), h, "O", bun=i % 2 == 0, cast=False) for i, (s, pnt, h) in enumerate(EXTRA_C)]
# townsperson whose shadow peels up (E3a)
tp = person("tp", mat("tpS", (0.95, 0.3, 0.2)), JEANS, BROWN, "O", cast=False)
tp_free = flat("tpF")
# the parade: 7 standing shadow people
parade = [shadow_man(f"sm{i}", hairm=(i % 2 == 0)) for i in range(7)]

for p in [dale, dale_free, dale_ink, ortiz, ortiz_free, me, me_free, me_ink, milo, tp, tp_free] + bros + bro_free + extras + parade + frozen + crowd:
    put(p, 0, OFF, (0, 0, 0))

# ===== A1 0-1.6 HOOK: Milo close in bright sun, a crowd of black shadow people behind him =====
AX = -30
stand(milo, 0, (AX, -2.4, 0), 0); pose(milo, "head", 0, 8); pose(milo, "head", 0.9, 8, 0, 12)
PAR_A = [(-2.2, 1.0), (2.1, 0.6), (-0.9, 3.4), (1.2, 3.8), (-3.4, 4.4), (3.3, 4.0), (0.1, 6.4)]
for p, (dx, dy) in zip(parade, PAR_A):
    stand(p, 0, (AX + dx, -2.4 + dy, 0), face_dir(AX + dx, dy, AX + 0.6, -9))
    arms(p, 0, -4)
fill(0, 1.6, (AX + 1.2, -6.0, 3.0), 260)
for p in parade + [milo]: put(p, 1.6, OFF, (0, 0, 0))

# ===== A2 1.6-3.5 Dale walking; his shadow lets go and walks the other way =====
DX = -60
walk(dale, 1.6, 3.5, (DX - 1.0, 2.4, 0), (DX + 1.6, 2.4, 0), face_dir(0, 0, 1, 0), step=0.34)
vis(kids_of(dale_sh["root"]), 0, True); vis(kids_of(dale_sh["root"]), 2.3, False)
vis(kids_of(dale_free["root"]), 0, False); vis(kids_of(dale_free["root"]), 2.3, True)
_dx_at = DX - 1.0 + 2.6 * (2.3 - 1.6) / 1.9
flat_put(dale_free, 0, (_dx_at, 2.4)); flat_walk(dale_free, 2.3, 3.5, (_dx_at, 2.4), (_dx_at - 2.6, 2.4), step=0.24)
fill(1.6, 3.5, (DX + 0.5, -3.5, 2.8), 120)

# ===== B1 3.5-5.35 Mr. Dale followed his. Two blocks. =====
BX = -100
flat_walk(dale_free, 3.5, 5.35, (BX + 2.0, -1.0), (BX - 2.2, -1.0), step=0.26)
walk(dale, 3.5, 5.35, (BX + 5.2, -1.2, 0), (BX + 1.4, -1.2, 0), face_dir(0, 0, -1, 0), step=0.33)
pose(dale, "head", 3.5, 22); pose(dale, "head", 5.3, 22)
fill(3.5, 5.35, (BX + 1.5, -6.0, 3.2), 120)

# ===== B2 5.35-7.3 into the old car wash =====
CW = 100
cwm = mat("cw", (0.95, 0.92, 0.85)); cwr = mat("cwr", (0.85, 0.12, 0.1)); cwb = mat("cwb", (0.15, 0.35, 0.85))
box("cw_body", (CW, 9, 2.4), (10, 8, 4.8), cwm)
box("cw_hole", (CW, 4.98, 1.7), (4.6, 0.1, 3.4), mat("cwh", (0.1, 0.11, 0.15)))
box("cw_hole2", (CW, 5.6, 1.7), (4.6, 1.2, 3.4), mat("cwh2", (0.02, 0.02, 0.03)))
for i in range(5): box(f"cw_s{i}", (CW - 4 + i * 2, 4.96, 4.3), (1.0, 0.06, 0.8), cwr if i % 2 == 0 else cwb)
box("cw_roof", (CW, 9, 4.9), (10.4, 8.4, 0.2), C["snow"])
box("cw_drive", (CW, 1.5, 0.0), (5, 7, 0.07), C["road"])
bpy.ops.object.text_add(location=(CW, 4.9, 3.3)); tx = bpy.context.active_object; tx.data.body = "CAR WASH"; tx.data.align_x = "CENTER"
tx.data.size = 0.9; tx.data.extrude = 0.05; tx.rotation_euler = (math.radians(90), 0, 0); tx.data.materials.append(mat("cwt", (0.1, 0.25, 0.8)))
for sx in (-1.9, 1.9):
    for k in range(6): box(f"cw_brush{sx}{k}", (CW + sx, 5.6, 0.3 + k * 0.5), (0.35, 0.6, 0.4), cwb)
flat_walk(dale_free, 5.35, 6.4, (CW - 0.3, 0.6), (CW - 0.3, 5.6), step=0.24)
walk(dale, 5.35, 7.3, (CW + 0.6, -1.8, 0), (CW + 0.3, 4.7, 0), face_dir(0, 0, 0, 1), step=0.34)
vis(kids_of(dale_free["root"]), 6.4, False)
fill(5.35, 7.3, (CW + 2.5, -2.0, 3.5), 200)
put(dale, 7.3, OFF, (0, 0, 0))

# ===== B3 7.3-9.4 his shadow came out. He didn't. =====
walk(dale_ink, 7.3, 9.4, (CW, 5.3, 0), (CW + 0.2, 1.2, 0), 0, step=0.4)
fill(7.3, 9.4, (CW + 2.0, -2.5, 3.0), 160)

# ===== B4 9.4-13.45 it shovels his driveway, every Sunday at 2:14 =====
DH = HOUSES["hN12"]; DWX = 12 - 1.6
stand(dale_ink, 9.4, (DWX, 2.6, 0), face_dir(DWX, 2.6, DWX - 3, 0))
pose(dale_ink, "head", 9.4, -8)
t = 9.45; s = 0
while t < 13.4:
    arms(dale_ink, t, -35 if s % 2 == 0 else -80); pose(dale_ink, "legL", t, 10 if s % 2 == 0 else -5)
    t += 0.42; s += 1
pose(dale_ink, "head", 12.1, -8, 0, 0); pose(dale_ink, "head", 12.4, 0, 0, -45)
snowpile = box("pile", (DWX - 1.5, 1.4, 0.25), (1.2, 1.0, 0.5), C["snow"])
bpy.ops.object.text_add(location=(10.2, 4.9, 3.5)); clk = bpy.context.active_object; clk.data.body = "2:14"; clk.data.align_x = "CENTER"
clk.data.size = 0.75; clk.data.extrude = 0.03; clk.rotation_euler = (math.radians(90), 0, 0); clk.data.materials.append(mat("clk", (1.0, 0.2, 0.1), emit=3))
clkbg = box("clkbg", (10.2, 4.96, 3.78), (1.9, 0.05, 0.9), C["black"])
vis([clk, clkbg], 0, False); vis([clk, clkbg], 9.4, True); vis([clk, clkbg], 13.45, False)
fill(9.4, 13.45, (DWX - 2.5, -1.5, 3.0), 150)
put(dale_ink, 13.45, OFF, (0, 0, 0))

# ===== C1 13.45-15.3 Mrs. Ortiz didn't follow hers =====
OX = -24; OY = 4.2
stand(ortiz, 13.45, (OX + 1.6, OY, 0), 0)
arms(ortiz, 13.45, -60, 25)
vis(kids_of(ortiz_sh["root"]), 0, True); vis(kids_of(ortiz_sh["root"]), 13.9, False)
vis(kids_of(ortiz_free["root"]), 0, False); vis(kids_of(ortiz_free["root"]), 13.9, True)
flat_put(ortiz_free, 0, (OX + 1.6, OY))
flat_walk(ortiz_free, 13.9, 15.3, (OX + 1.6, OY), (OX - 2.6, OY - 2.2), step=0.24)
pose(ortiz, "head", 14.5, 15, 0, -25)
fill(13.45, 15.3, (OX + 2.5, 0.5, 3.0), 120)
vis(kids_of(ortiz_free["root"]), 15.3, False)

# ===== C2 15.3-17.1 she waited eleven years (rocking chair on the porch) =====
box("ochair", (OX - 1.6, OY - 0.2, 0.55), (1.2, 1.1, 0.12), C["wood"]); box("ochairb", (OX - 1.6, OY + 0.35, 1.2), (1.2, 0.12, 1.4), C["wood"])
put(ortiz, 15.3, (OX - 1.6, OY - 0.1, -0.45), (0, 0, 0)); pose(ortiz, "legL", 15.3, 90); pose(ortiz, "legR", 15.3, 90); arms(ortiz, 15.3, -30, 0)
pose(ortiz, "head", 15.3, 0, 0, 25)
for i in range(11):  # tally marks on the wall
    box(f"tally{i}", (OX - 3.0 + i * 0.16 + (0.1 if i >= 5 else 0) + (0.1 if i >= 10 else 0), OY + 0.75, 3.5), (0.05, 0.03, 0.45), C["black"])
fill(15.3, 17.1, (OX - 1.0, 0.0, 2.6), 110)

# ===== C3 17.1-19.6 yesterday it came back. Taller. =====
stand(ortiz, 17.1, (OX + 1.6, OY, 0), face_dir(OX + 1.6, OY, OX - 3, -2))
arms(ortiz, 17.1, 0); pose(ortiz, "head", 17.1, 10)
for o in kids_of(ortiz["root"]):
    if o.name == "ortiz_m": pass
vis(kids_of(ortiz_free["root"]), 17.1, True)
f0, f1 = F(17.1), F(18.4)
for f in range(f0, f1 + 1):
    u = (f - f0) / (f1 - f0)
    flat_put(ortiz_free, (f - 1) / FPS, (OX - 6.0 + 4.6 * u, OY - 5.0 + 4.0 * u), sz=3.2, rz=face_dir(OX - 1.4, OY - 1.0, OX + 1.6, OY), sx=1.6)
flat_rise(ortiz_free, 18.4, 18.95, (OX - 1.4, OY - 1.0), sz0=3.2, sz1=2.6, sy1=2.2, sx0=1.6, sx1=2.3, rz=face_dir(OX - 1.4, OY - 1.0, OX + 1.6, OY))
r = ortiz_free["root"]
r.rotation_euler = (0, 0, face_dir(OX - 1.4, OY - 1.0, OX + 1.6, OY)); r.keyframe_insert("rotation_euler", frame=F(18.95) + 1)
arms(ortiz_free, 18.95, -20)
fill(17.1, 19.6, (OX + 1.0, -3.0, 3.5), 140)
put(ortiz_free, 19.6, OFF, (0, 0, 0)); put(ortiz, 19.6, OFF, (0, 0, 0))

# ===== D1 19.6-22.35 the Henderson brothers followed theirs together =====
HX = 160
for i, (b, fs) in enumerate(zip(bros, bro_free)):
    y = -1.0 - i * 1.6
    walk(b, 19.6, 22.35, (HX - 4.5 - i * 0.6, y, 0), (HX + 2.5 - i * 0.6, y, 0), face_dir(0, 0, 1, 0), step=0.34)
    flat_walk(fs, 19.6, 22.35, (HX - 1.0 - i * 0.6, y + 0.4), (HX + 6.0 - i * 0.6, y + 0.4), step=0.24)
fill(19.6, 22.35, (HX - 1, -9, 3), 150)
for p in bros + bro_free: put(p, 22.35, OFF, (0, 0, 0))

# ===== D2 22.35-25.95 their yard: three shadows, standing perfectly still. D3 25.95-28.35 nobody's casting them =====
YX = 24
YS = [(YX - 3.4, 3.2), (YX - 1.6, 3.2), (YX + 0.2, 3.2)]
for fs, (x, y) in zip(bro_free, YS): flat_put(fs, 22.35, (x, y), rz=0)
for fs in bro_free: put(fs, 28.35, OFF, (0, 0, 0))
fill(22.35, 28.35, (YX - 1.5, -3.0, 3.5), 90)
# narrator wanders past in D3, casting no shadow (rewatch detail)
vis(kids_of(me_sh["root"]), 0, False)
walk(me, 25.95, 28.35, (YX - 6.5, 0.0, 0), (YX + 1.5, -0.8, 0), face_dir(0, 0, 1, -0.1), step=0.34)
put(me, 28.35, OFF, (0, 0, 0))

# ===== E1 28.35-31.9 Milo never had a shadow. Not even at noon. =====
EX = 0
stand(milo, 28.35, (EX, -2.5, 0), 0); pose(milo, "head", 28.35, 5)
EXP = [(-3.2, -1.2), (2.8, -0.8), (-1.8, 1.8), (3.6, 2.0)]
for p, (dx, dy) in zip(extras, EXP):
    stand(p, 28.35, (EX + dx, -2.5 + dy, 0), face_dir(EX + dx, -2.5 + dy, EX, -2.5))
fill(28.35, 31.9, (EX + 1.0, -7.0, 3.0), 160)
CRP = [(-6.5, 4.6), (-4.8, 5.4), (5.6, 4.2), (7.2, 5.0), (-8.6, 3.0), (8.8, 2.4)]
for i, (p, (dx, dy)) in enumerate(zip(crowd, CRP)):
    rz_ = face_dir(EX + dx, -2.5 + dy, EX, -2.5); stand(p, 28.35, (EX + dx, -2.5 + dy, 0), rz_); idle(p, 28.4, 31.9, rz_, 1.2, 0.6, i)
    put(p, 31.9, OFF, (0, 0, 0))

# ===== E2 31.9-34.05 he walked down Main Street =====
walk(milo, 31.9, 34.05, (EX + 34, -2.5, 0), (EX + 37.5, -2.5, 0), face_dir(0, 0, 1, 0), step=0.36)
for p in extras: put(p, 31.9, OFF, (0, 0, 0))
fill(31.9, 34.05, (EX + 38.5, -6.5, 3), 140)

# ===== E3a 34.05-35.6 every shadow in town got up =====
TPX = 60
stand(tp, 34.05, (TPX, 2.4, 0), face_dir(TPX, 2.4, TPX - 2, -2)); pose(tp, "head", 34.05, 28)
noshadow(tp)
_trz = face_dir(TPX, 2.4, TPX - 1.3, 1.0)
for f in range(F(34.05), F(34.6) + 1):
    u = min(1, max(0, ((f - 1) / FPS - 34.3) / 0.3)); e = u * u * (3 - 2 * u)
    flat_put(tp_free, (f - 1) / FPS, (TPX - 1.6 * e, 2.4 - 1.3 * e), rz=_trz, sz=1.2)
flat_rise(tp_free, 34.6, 35.2, (TPX - 1.6, 1.1), sz0=1.2, sz1=1.05, rz=_trz)
r = tp_free["root"]; r.rotation_euler = (0, 0, face_dir(TPX, 2.4, TPX + 3, -3)); r.keyframe_insert("rotation_euler", frame=F(35.2) + 1)
arms(tp, 34.05, 0); arms(tp, 34.9, -40, 20)
fill(34.05, 35.6, (TPX - 1.5, -2.5, 2.6), 120)
put(tp, 35.6, OFF, (0, 0, 0)); put(tp_free, 35.6, OFF, (0, 0, 0))

# ===== E3b 35.6-37.4 the parade follows Milo =====
PX = 80
walk(milo, 35.6, 37.4, (PX + 3.0, -2.5, 0), (PX - 0.2, -2.5, 0), face_dir(0, 0, -1, -0.3), step=0.36)
for i, p in enumerate(parade):
    dx = 2.2 + i * 1.5; dy = (-1.1, 1.0)[i % 2]
    walk(p, 35.6, 37.4, (PX + 3.0 + dx, -2.5 + dy, 0), (PX - 0.2 + dx, -2.5 + dy, 0), face_dir(0, 0, -1, -0.3), step=0.36)
for i, p in enumerate(frozen):  # their owners stand frozen, shadowless
    stand(p, 35.6, (PX - 3 + i * 2.6, 2.0 + (i % 2) * 0.8, 0), face_dir(0, 0, 0.3, -1)); arms(p, 35.6, -15, 15)
fill(35.6, 37.4, (PX - 2, -8, 3.5), 160)
for p in parade + frozen + [milo]: put(p, 37.4, OFF, (0, 0, 0))

# ===== F1 37.4-38.85 mine went too =====
MX = -80
stand(me, 37.4, (MX, 2.2, 0), face_dir(MX, 2.2, MX - 1, -3)); pose(me, "head", 37.4, 28)
vis(kids_of(me_sh["root"]), 37.4, True); vis(kids_of(me_sh["root"]), 37.75, False)
vis(kids_of(me_free["root"]), 0, False); vis(kids_of(me_free["root"]), 37.75, True)
flat_put(me_free, 0, (MX, 2.2)); flat_walk(me_free, 37.75, 38.85, (MX, 2.2), (MX - 2.4, 1.2), step=0.24)
arms(me, 37.4, 0); arms(me, 38.0, -25, 10)

# ===== F2 38.85-41.75 so I followed it (near silence) =====
walk(me, 38.85, 41.75, (MX - 3.0, -1.5, 0), (MX - 7.4, -2.6, 0), face_dir(0, 0, -1, -0.25), step=0.4)
flat_walk(me_free, 38.85, 40.6, (MX - 5.0, -1.9), (MX - 10.0, -3.0), step=0.26)
for i, p in enumerate(parade):  # distant line of shadow people waiting down the street
    stand(p, 38.85, (MX - 12 - i * 1.2, -2.6 + (0.9 if i % 2 else -0.9), 0), face_dir(0, 0, 1, 0.05))
vis(kids_of(me_free["root"]), 40.6, False)
fill(37.4, 41.75, (MX - 1, -5, 3.0), 120)
put(me, 41.75, OFF, (0, 0, 0))
for p in parade: put(p, 41.75, OFF, (0, 0, 0))

# ===== F3 41.75-46 "Hi. I'm the one that came back." =====
FX = -120
stand(me_ink, 41.75, (FX, -2.4, 0), math.pi); pose(me_ink, "head", 41.75, 0)
f0, f1 = F(41.8), F(42.4)
for f in range(f0, f1 + 1):
    u = (f - f0) / (f1 - f0); e = u * u * (3 - 2 * u)
    me_ink["root"].rotation_euler = (0, 0, math.pi * (1 - e)); me_ink["root"].keyframe_insert("rotation_euler", frame=f)
pose(me_ink, "head", 42.6, 0, 0, 0); pose(me_ink, "head", 43.3, 0, 12, 0)
arms(me_ink, 43.0, 0); pose(me_ink, "armR", 43.0, -150, 0, 0); pose(me_ink, "armR", 43.35, -150, 15, 0); pose(me_ink, "armR", 43.7, -150, -15, 0); pose(me_ink, "armR", 44.05, -150, 15, 0)
fill(41.75, DUR + 1, (FX + 1.2, -6.5, 2.6), 180)

for s_, p_ in ((dale_sh, dale), (ortiz_sh, ortiz), (me_sh, me)): fix_attached(s_, p_)
# faces that react
set_expr(dale, 2.3, "worried")
set_expr(ortiz, 18.45, "O")
set_expr(tp, 0, "neutral"); set_expr(tp, 34.75, "O")
set_expr(me, 0, "neutral"); set_expr(me, 37.85, "worried")
for i, p in enumerate(extras): set_expr(p, 28.35, ["smile", "neutral", "smile", "neutral"][i])
# breathing sway
idle(milo, 0.05, 1.6, 0, 2.0)
for i, (p, (dx, dy)) in enumerate(zip(parade, PAR_A)): idle(p, 0.05, 1.6, face_dir(AX + dx, dy, AX + 0.6, -9), 1.5, 0.5, i)
idle(ortiz, 13.5, 15.3, 0, 1.4)
idle(tp, 34.1, 35.6, face_dir(TPX, 2.4, TPX - 2, -2), 1.4)
for i, p in enumerate(frozen): idle(p, 35.65, 37.4, face_dir(0, 0, 0.3, -1), 1.2, 0.6, i)
for i, (p, (dx, dy)) in enumerate(zip(extras, EXP)): idle(p, 28.4, 31.9, face_dir(EX + dx, -2.5 + dy, EX, -2.5), 1.3, 0.6, i)
idle(milo, 28.4, 31.9, 0, 1.0, 0.7)
idle(me, 37.45, 38.85, face_dir(MX, 2.2, MX - 1, -3), 1.2)
idle(me_ink, 42.45, DUR, 0, 1.6, 0.5)
# blinks
for i, n in enumerate(["dale", "ortiz", "me", "tp"] + [f"hb{k}" for k in range(3)] + [f"ex{k}" for k in range(4)] + [f"fz{k}" for k in range(4)] + [f"cr{k}" for k in range(6)]):
    blinks(n, seed=i)
blinks("milo", 0.9, DUR, seed=77)
# the grin talks: "Hi. I'm the one that came back."
gr = [o for o in bpy.data.objects if o.name.startswith("meI_grin") or o.name.startswith("meI_tooth")]
for o in gr: o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=F(41.7))
t = 41.86; k = 0
while t < 43.6:
    for o in gr: o.scale = (1, 1, 1.9 if k % 2 == 0 else 0.8); o.keyframe_insert("scale", frame=F(t))
    t += 0.13; k += 1
for o in gr: o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=F(43.75))
# "11 YEARS" sign on the porch (reference-style fact prop)
bpy.ops.object.text_add(location=(OX - 2.3, OY - 1.7, 1.7)); yt = bpy.context.active_object; yt.data.body = "11 YEARS"; yt.data.align_x = "CENTER"
yt.data.size = 0.42; yt.data.extrude = 0.02; yt.rotation_euler = (math.radians(90), 0, math.radians(-20)); yt.data.materials.append(mat("yrs", (0.85, 0.05, 0.05)))
box("yrs_b", (OX - 2.3 + 0.03, OY - 1.66, 1.8), (1.9, 0.05, 0.6), mat("yrsb", (0.95, 0.92, 0.8)), rot=(0, 0, math.radians(-20)))
box("yrs_p", (OX - 2.3, OY - 1.6, 0.75), (0.1, 0.1, 1.5), C["wood"])
vis([yt], 0, False); vis([yt], 15.3, True); vis([yt], 17.1, False)

HZ = 2.0
SHOTS = {
    "A1": (0.0, 1.6, [(0, (AX + 0.5, -9.6, 1.0), (AX, -2.4, 2.4)), (1.6, (AX + 0.3, -7.0, 1.35), (AX, -2.4, 2.5))], 30),
    "A2": (1.6, 3.5, [(1.6, (DX + 9.0, -17.0, 16.0), (DX - 0.2, 2.0, 0.0)), (3.5, (DX + 0.3, -4.4, 3.4), (DX - 0.6, 2.0, 0.7))], 28),
    "B1": (3.5, 5.35, [(3.5, (BX + 3.6, -7.6, 2.6), (BX + 3.6, -0.8, 1.0)), (5.35, (BX - 0.4, -7.2, 2.5), (BX - 0.4, -0.8, 1.0))], 22),
    "B2": (5.35, 7.3, [(5.35, (CW + 3.8, -7.5, 2.2), (CW, 3.0, 1.7)), (7.3, (CW + 3.0, -6.4, 2.1), (CW, 3.0, 1.7))], 24),
    "B3": (7.3, 9.4, [(7.3, (CW + 0.7, -5.2, 0.55), (CW + 0.1, 4.0, 2.3)), (9.4, (CW + 0.4, -3.4, 0.6), (CW + 0.1, 3.0, 2.4))], 26),
    "B4a": (9.4, 11.3, [(9.4, (DWX + 2.8, -4.6, 2.4), (DWX - 0.6, 2.6, 1.7)), (11.3, (DWX + 2.3, -3.8, 2.3), (DWX - 0.6, 2.6, 1.7))], 26),
    "B4b": (11.3, 13.45, [(11.3, (DWX - 3.2, -2.0, 2.4), (DWX - 0.1, 2.6, 2.3)), (13.45, (DWX - 2.8, -1.4, 2.4), (DWX - 0.1, 2.6, 2.35))], 30),
    "C1": (13.45, 15.3, [(13.45, (OX - 1.8, -5.0, 2.8), (OX + 0.6, 3.0, 1.2)), (15.3, (OX - 2.2, -4.4, 2.7), (OX + 0.2, 3.0, 1.2))], 24),
    "C2": (15.3, 17.1, [(15.3, (OX + 0.8, -1.8, 1.9), (OX - 2.0, OY, 1.6)), (17.1, (OX + 0.5, -1.2, 1.85), (OX - 2.0, OY, 1.6))], 30),
    "C3": (17.1, 19.6, [(17.1, (OX + 3.2, -6.8, 1.6), (OX - 0.8, OY - 0.5, 2.4)), (19.6, (OX + 3.0, -5.8, 1.5), (OX - 0.6, OY - 0.5, 2.9))], 22),
    "D1": (19.6, 22.35, [(19.6, (HX - 3.4, -10.4, 2.4), (HX - 3.4, -2.2, 1.6)), (22.35, (HX + 3.6, -10.4, 2.4), (HX + 3.6, -2.2, 1.6))], 18),
    "D2a": (22.35, 24.15, [(22.35, (YX - 1.6, -6.5, 3.4), (YX - 1.6, 4.0, 0.8)), (24.15, (YX - 1.6, -5.4, 3.2), (YX - 1.6, 4.0, 0.8))], 26),
    "D2b": (24.15, 25.95, [(24.15, (YX + 2.6, -0.6, 1.4), (YX - 2.6, 3.3, 0.2)), (25.95, (YX + 2.2, -0.2, 1.3), (YX - 2.6, 3.3, 0.2))], 26),
    "D3": (25.95, 28.35, [(25.95, (YX - 1.5, -2.2, 9.0), (YX - 1.5, 2.2, 0)), (28.35, (YX - 1.5, -1.6, 8.0), (YX - 1.5, 2.2, 0))], 26),
    "E1a": (28.35, 30.1, [(28.35, (EX + 0.8, -13.5, 3.2), (EX, -2.5, 1.6)), (30.1, (EX + 0.4, -8.6, 2.3), (EX, -2.5, 1.9))], 28),
    "E1b": (30.1, 31.9, [(30.1, (EX + 3.4, -6.0, 0.5), (EX, -2.5, 1.6)), (31.9, (EX + 2.8, -5.4, 0.45), (EX, -2.5, 1.8))], 24),
    "E2": (31.9, 34.05, [(31.9, (EX + 40.5, -4.6, 1.8), (EX + 35, -2.5, 1.8)), (34.05, (EX + 41.5, -4.4, 1.8), (EX + 38, -2.5, 1.9))], 30),
    "E3a": (34.05, 35.6, [(34.05, (TPX - 2.8, -3.0, 2.0), (TPX - 0.4, 1.8, 1.4)), (35.6, (TPX - 2.4, -2.4, 2.1), (TPX - 0.4, 1.8, 1.6))], 24),
    "E3b": (35.6, 37.4, [(35.6, (PX - 5.5, -6.5, 2.4), (PX + 3.5, -2.2, 1.5)), (37.4, (PX - 5.0, -6.0, 2.3), (PX + 2.0, -2.2, 1.5))], 26),
    "F1": (37.4, 38.85, [(37.4, (MX - 1.6, -2.2, 2.6), (MX - 0.6, 1.6, 0.9)), (38.85, (MX - 1.9, -1.8, 2.5), (MX - 1.2, 1.6, 0.7))], 26),
    "F2": (38.85, 41.75, [(38.85, (MX + 1.8, -2.3, 3.3), (MX - 12, -2.6, 1.2)), (41.75, (MX - 1.5, -2.4, 3.2), (MX - 15, -2.6, 1.3))], 26),
    "F3": (41.75, DUR, [(41.75, (FX + 0.1, -7.2, 2.3), (FX, -2.4, 2.4)), (DUR, (FX + 0.1, -5.2, 2.4), (FX, -2.4, 2.45))], 30),
}

# ================= SET DRESSING (reference look: clouds, mountains, bunting, fences, cars, round trees) =================
def mesh_from(name, V, Fc, mats, fmat=None):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], Fc); me.update()
    for m in mats: me.materials.append(m)
    if fmat:
        for i, pg in enumerate(me.polygons): pg.material_index = fmat[i]
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o

def cube_into(V, Fc, c, size):
    sx, sy, sz = [s / 2 for s in size]; k = len(V)
    for dx, dy, dz in ((-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)):
        V.append((c[0] + dx, c[1] + dy, c[2] + dz))
    Fc += [(k, k + 3, k + 2, k + 1), (k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]

rd = random.Random(5)
# puffy low-poly clouds
CLOUD = mat("cloud", (1, 1, 1), emit=0.9, ecol=(1, 1, 1))
for i in range(26):
    cx, cy, cz = rd.uniform(-160, 200), rd.uniform(70, 170), rd.uniform(28, 60)
    for j in range(rd.randint(3, 5)):
        r = rd.uniform(3.5, 7.0)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(cx + j * r * 0.9 - 6, cy + rd.uniform(-2, 2), cz + rd.uniform(-1, 1.5)))
        o = bpy.context.active_object; o.scale.z = 0.7; o.data.materials.append(CLOUD); o.name = f"cloud{i}_{j}"; o.visible_shadow = False
# also a few clouds behind the camera side (south) for reverse shots
for i in range(10):
    cx, cy, cz = rd.uniform(-160, 200), rd.uniform(-160, -80), rd.uniform(28, 55)
    for j in range(3):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=5, location=(cx + j * 4.5, cy, cz))
        o = bpy.context.active_object; o.scale.z = 0.7; o.data.materials.append(CLOUD); o.visible_shadow = False
# low-poly mountains with snow caps on the horizon
MTN = mat("mtn", (0.35, 0.55, 0.75), rough=0.9); MTNS = mat("mtns", (0.95, 0.97, 1.0), rough=0.9)
for i in range(16):
    x = -190 + i * 26 + rd.uniform(-6, 6); y = rd.uniform(200, 260); h = rd.uniform(45, 85); r = rd.uniform(35, 55)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r, depth=h, location=(x, y, h / 2 - 2)); o = bpy.context.active_object; o.data.materials.append(MTN); o.visible_shadow = False
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r * 0.36, depth=h * 0.36, location=(x, y, h - h * 0.18 - 1.6)); o = bpy.context.active_object; o.data.materials.append(MTNS); o.visible_shadow = False
# rounded snowy trees behind the houses
LEAF = mat("leaf", (0.12, 0.45, 0.15), rough=0.8)
for x in range(-140, 190, 9):
    tx, ty = x + rd.uniform(-2, 2), rd.uniform(13, 18)
    box(f"rt{x}_t", (tx, ty, 1.5), (0.6, 0.6, 3.0), C["trunk"])
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=2.4, location=(tx, ty, 4.6)); o = bpy.context.active_object; o.data.materials.append(LEAF)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.7, location=(tx, ty, 5.6)); o = bpy.context.active_object; o.data.materials.append(C["snow"]); o.scale.z = 0.55
# bunting across the street (one mesh, 5 colors)
BUNT = [mat("b%d" % i, c) for i, c in enumerate([(0.95, 0.15, 0.15), (1.0, 0.8, 0.1), (0.15, 0.5, 0.95), (0.2, 0.8, 0.3), (0.9, 0.3, 0.8)])]
V = []; Fc = []; fm = []; Vs = []; Fs = []
SPANS = [(x, x + 18, y) for x in range(-126, 180, 18) for y in (1.6, -6.6)]
for xa, xb, y in SPANS:
    n = 26
    sag = lambda u: 5.6 - 1.0 * math.sin(math.pi * u)
    for i in range(n):
        u0, u1 = i / n, (i + 0.8) / n
        xa_, xb_ = xa + (xb - xa) * u0, xa + (xb - xa) * u1
        za, zb = sag(u0), sag(u1); zm = (za + zb) / 2 - 0.6
        k = len(V); V += [(xa_, y, za), (xb_, y, zb), ((xa_ + xb_) / 2, y, zm)]; Fc.append((k, k + 1, k + 2)); fm.append(i % 5)
        cube_into(Vs, Fs, ((xa_ + xb_) / 2 + 0.1, y, (sag(u0) + sag(u1 + 0.2 / n)) / 2), ((xb - xa) / n, 0.03, 0.03))
bo = mesh_from("bunting", V, Fc, BUNT, fm)
sol = bo.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.03
mesh_from("bunting_str", Vs, Fs, [mat("str", (0.15, 0.15, 0.15))])
# white picket fences in front yards (gap for the driveway and the front path)
V = []; Fc = []
for hx in NX:
    xa, xb = hx + 0.8, hx + 8.0
    x = xa
    while x <= xb:
        if not (hx + 1.05 < x < hx + 2.15): cube_into(V, Fc, (x, 0.9, 0.45), (0.14, 0.08, 0.9))
        x += 0.38
    for z in (0.3, 0.7):
        cube_into(V, Fc, ((xa + hx + 1.05) / 2, 0.92, z), (hx + 1.05 - xa, 0.05, 0.08))
        cube_into(V, Fc, ((hx + 2.15 + xb) / 2, 0.92, z), (xb - hx - 2.15, 0.05, 0.08))
mesh_from("fences", V, Fc, [mat("fence", (0.97, 0.97, 0.95), rough=0.6)])
# parked cars along the south curb
CARC = [(0.9, 0.1, 0.1), (0.1, 0.4, 0.9), (1.0, 0.75, 0.1), (0.2, 0.75, 0.35), (0.95, 0.95, 0.95), (0.6, 0.2, 0.8)]
GLS = mat("carglass", (0.2, 0.35, 0.5), rough=0.1)
for i, x in enumerate([-110, -88, -66, -48, -12, 52, 66, 120, 140, 178]):
    cm = mat(f"car{i}", CARC[i % 6], rough=0.3); y = -4.55
    box(f"car{i}_b", (x, y, 0.65), (3.8, 1.8, 0.8), cm); box(f"car{i}_c", (x - 0.2, y, 1.35), (2.2, 1.7, 0.65), cm)
    box(f"car{i}_w", (x - 0.2, y, 1.35), (2.25, 1.6, 0.5), GLS); box(f"car{i}_ws", (x + 0.92, y, 1.33), (0.05, 1.5, 0.48), GLS)
    box(f"car{i}_r", (x - 0.2, y, 1.72), (2.2, 1.7, 0.1), C["snow"])
    for dx in (-1.25, 1.25):
        for dy in (-0.85, 0.85): box(f"car{i}_wh{dx}{dy}", (x + dx, y + dy, 0.35), (0.7, 0.25, 0.7), C["black"])
    box(f"car{i}_hl", (x + 1.92, y, 0.8), (0.05, 1.3, 0.2), mat("hl", (1, 0.95, 0.7), emit=1.5))
def fcs_of(act):
    try: return list(act.fcurves)
    except AttributeError: return [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
# eased motion: short gaps ease (bezier); long holds stay put, then ease over the last 8 frames;
# never ease across a cut or for visibility/light switches
CUTS = {F(v[0]) for v in SHOTS.values()}
for act in bpy.data.actions:
    for fc in fcs_of(act):
        kps = fc.keyframe_points
        if fc.data_path in ("hide_render", "energy") or len(kps) < 2:
            for kp in kps: kp.interpolation = "CONSTANT"
            continue
        pts = sorted((kp.co[0], kp.co[1]) for kp in kps)
        add = []
        for (f0, v0), (f1, v1) in zip(pts, pts[1:]):
            if f1 - f0 > 15 and int(f1) not in CUTS and abs(v1 - v0) > 1e-6: add.append((f1 - 8, v0))
        for f, v in add: kps.insert(f, v, options={"FAST"})
        fc.update()
        pts = list(kps)
        for k0, k1 in zip(pts, pts[1:]):
            g = k1.co[0] - k0.co[0]
            if int(k1.co[0]) in CUTS or (g > 15 and abs(k1.co[1] - k0.co[1]) > 1e-6) or abs(k1.co[1] - k0.co[1]) < 1e-9:
                k0.interpolation = "CONSTANT"
            else:
                k0.interpolation = "BEZIER"; k0.handle_right_type = "AUTO_CLAMPED"; k1.handle_left_type = "AUTO_CLAMPED"
        pts[-1].interpolation = "CONSTANT"
        fc.update()

# toy-like bevelled edges on every block
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith(("cloud", "bunting", "fences", "ground", "road")) or len(o.data.vertices) != 8: continue
    d = min(o.dimensions) if min(o.dimensions) > 0 else 0.1
    sc = max(min(o.scale), 1e-3)
    bv = o.modifiers.new("bev", "BEVEL"); bv.width = min(0.06, 0.22 * d) / sc; bv.segments = 2; bv.limit_method = "NONE"; bv.use_clamp_overlap = True

# ---------- cameras ----------
def cam(name, keys, lens=28):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 600
    o = bpy.data.objects.new(name, cd); S.collection.objects.link(o)
    for t, loc, tgt in keys:
        o.location = loc
        o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", frame=F(t))
    return o

def setup(shot, w, h, spp):
    t0, t1, keys, lens = SHOTS[shot]
    S.camera = cam("cam_" + shot, keys, lens)
    for o in bpy.data.objects:
        pass
    try: S.render.engine = "BLENDER_EEVEE_NEXT"
    except Exception: S.render.engine = "BLENDER_EEVEE"
    S.eevee.taa_render_samples = spp
    for k, v in (("use_raytracing", False), ("shadow_ray_count", 1), ("shadow_step_count", 1), ("shadow_resolution_scale", 0.5), ("use_shadows", True), ("use_gtao", False), ("use_bloom", False)):
        try: setattr(S.eevee, k, v)
        except Exception as e: print("skip", k)
    try: S.eevee.volumetric_tile_size = "8"; S.eevee.volumetric_samples = 24; S.eevee.use_volumetric_shadows = False
    except Exception as e: print(e)
    S.render.resolution_x, S.render.resolution_y = w, h
    S.view_settings.view_transform = "Standard"; S.view_settings.exposure = 0.0
    S.render.image_settings.file_format = "PNG"
    return F(t0), F(t1) - 1

if __name__ == "__main__":
    # python3 scene.py SHOTS out_dir w h spp step [single_time]
    shots = sys.argv[1].split(","); out = sys.argv[2]
    w, h, spp, step = map(int, sys.argv[3:7])
    one = float(sys.argv[7]) if len(sys.argv) > 7 else None
    for shot in shots:
        a, b = setup(shot, w, h, spp)
        if one is not None:
            S.frame_set(F(one)); S.render.filepath = f"{out}/{shot}_{one}.png"; bpy.ops.render.render(write_still=True); continue
        S.frame_start, S.frame_end, S.frame_step = a, b, step; S.render.use_overwrite = False; S.render.use_placeholder = True
        os.makedirs(f"{out}/{shot}", exist_ok=True)
        S.render.filepath = f"{out}/{shot}/f_"
        bpy.ops.render.render(animation=True)
        print("DONE", shot, flush=True)
