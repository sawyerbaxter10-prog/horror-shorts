"""Snowy blocky town, snow-globe episode. Global timeline (frame = t*30+1)."""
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
    snow=mat("snow", (0.62, 0.68, 0.82), rough=0.9), road=mat("road", (0.09, 0.095, 0.12), rough=0.6),
    print=mat("print", (0.05, 0.06, 0.11), rough=0.9), wet=mat("wet", (0.02, 0.018, 0.016), rough=0.08),
    post=mat("post", (0.08, 0.08, 0.09)), lamp=mat("lamp", (1, 0.6, 0.25), emit=25),
    win=mat("win", (1, 0.45, 0.12), emit=1.3, ecol=(1, 0.42, 0.1)), windark=mat("windark", (0.01, 0.01, 0.02)),
    door=mat("door", (0.15, 0.07, 0.03)), skin=mat("skin", (0.85, 0.65, 0.45)),
    black=mat("black", (0.004, 0.004, 0.004)), moon=mat("moon", (0.8, 0.85, 1), emit=6),
    star=mat("star", (1, 1, 1), emit=30), tree=mat("tree", (0.02, 0.06, 0.03)),
    trunk=mat("trunk", (0.08, 0.04, 0.02)), roofsnow=mat("roofsnow", (0.58, 0.63, 0.78), rough=0.9),
    wood=mat("wood", (0.16, 0.09, 0.045), rough=0.5), brass=mat("brass", (0.7, 0.5, 0.15), rough=0.3),
    eye=mat("miloeye", (1, 0.95, 0.8), emit=40),
)
WALLS = [(0.25, 0.22, 0.3), (0.3, 0.25, 0.2), (0.2, 0.26, 0.28), (0.28, 0.2, 0.2), (0.22, 0.24, 0.2), (0.3, 0.3, 0.32)]

# ---------- world ----------
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True
nt = W.node_tree; bg = nt.nodes["Background"]
bg.inputs[0].default_value = (0.012, 0.018, 0.05, 1); bg.inputs[1].default_value = 1.0
vol = nt.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Density"].default_value = 0.014
vol.inputs["Color"].default_value = (0.45, 0.52, 0.8, 1)
# volume fog removed (noisy at low spp); haze added in post

box("ground", (0, 0, -0.1), (400, 120, 0.2), C["snow"])
box("road", (0, -2.5, 0.0), (400, 6, 0.06), C["road"])
for x in range(-120, 120, 7):  # snow drifts on road edges
    box(f"dr{x}", (x + random.uniform(0, 3), 0.55, 0.03), (random.uniform(2, 5), 0.5, 0.12), C["snow"])
    box(f"drs{x}", (x + random.uniform(0, 3), -5.55, 0.03), (random.uniform(2, 5), 0.5, 0.12), C["snow"])

bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=6, location=(-40, 160, 70))
bpy.context.active_object.data.materials.append(C["moon"]); bpy.context.active_object.name = "moon"
for i in range(140):
    a = random.uniform(-1.2, 1.2) * math.pi; r = 190
    box(f"st{i}", (r * math.sin(a), r * math.cos(a), random.uniform(25, 140)), (0.5, 0.5, 0.5), C["star"])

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


moonl = bpy.data.lights.new("moonL", "SUN"); moonl.energy = 1.5; moonl.color = (0.55, 0.65, 1)
mo = bpy.data.objects.new("moonL", moonl); S.collection.objects.link(mo)
moonl.angle = 0.0; mo.rotation_euler = (math.radians(55), 0, math.radians(200))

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
NX = [-48, -36, -24, -12, 0, 12, 24, 36, 48]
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

# ================= EPISODE: IF A SNOW GLOBE SHOWS YOUR HOUSE, NEVER SHAKE IT =================
DUR = 32.0

def fill(t0, t1, loc, e=60, col=(0.75, 0.8, 1.0)):
    L = bpy.data.lights.new("fill", "POINT"); L.color = col; L.use_shadow = False; L.shadow_soft_size = 1.0
    o = bpy.data.objects.new("fill", L); S.collection.objects.link(o); o.location = loc
    setE(L, [(0, 0), (t0, e), (t1, 0)] if t0 > 0 else [(0, e), (t1, 0)])
    return L

def plight(loc, e, col=(1, 0.7, 0.45), parent=None, size=0.5):
    L = bpy.data.lights.new("pl", "POINT"); L.energy = e; L.color = col; L.use_shadow = False; L.shadow_soft_size = size
    o = bpy.data.objects.new("pl", L); S.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return L

def put(p, t, loc, rot):
    r = p["root"]; r.location = loc; r.rotation_euler = rot
    r.keyframe_insert("location", frame=F(t)); r.keyframe_insert("rotation_euler", frame=F(t))

def stand(p, t, loc, rz):
    put(p, t, loc, (0, 0, rz))
    for k in ("armL", "armR", "legL", "legR", "head"): pose(p, k, t, 0)

def arms(p, t, rx, ry=0):
    pose(p, "armL", t, rx, -ry); pose(p, "armR", t, rx, ry)

def shake_arms(p, t0, t1, per=0.1, a=-55, b=-100, rest=-75):
    t = t0; s = 0
    while t < t1:
        arms(p, t, a if s % 2 == 0 else b); t += per; s += 1
    arms(p, t1, rest)

def walk_legs(p, t0, t1, a, b, rz, step=0.33):
    move(p, t0, t1, a, b, rz, smooth=False)
    t = t0; s = 1
    while t <= t1 + 1e-6:
        pose(p, "legL", t, 28 * s); pose(p, "legR", t, -28 * s); t += step; s = -s
    pose(p, "legL", t1 + 0.2, 0); pose(p, "legR", t1 + 0.2, 0)

def face_dir(px, py, tx, ty):
    """rz so a character (face = local -y) looks from p toward t"""
    return math.atan2(-(tx - px), ty - py) + math.pi

def objs_of(prefix):
    return [o for o in bpy.data.objects if o.name.startswith(prefix) and o.type == "MESH"]

from mathutils import Matrix
# ---------- snow globe ----------
GLASS = bpy.data.materials.new("glass"); GLASS.use_nodes = True
_n = GLASS.node_tree.nodes; _l = GLASS.node_tree.links
_b = _n["Principled BSDF"]; _b.inputs["Base Color"].default_value = (0.75, 0.85, 1.0, 1); _b.inputs["Roughness"].default_value = 0.04
_lw = _n.new("ShaderNodeLayerWeight"); _lw.inputs["Blend"].default_value = 0.35
_mr = _n.new("ShaderNodeMapRange"); _mr.inputs["To Min"].default_value = 0.05; _mr.inputs["To Max"].default_value = 0.6
_l.new(_lw.outputs["Facing"], _mr.inputs["Value"]); _l.new(_mr.outputs["Result"], _b.inputs["Alpha"])
try: GLASS.surface_render_method = "BLENDED"
except Exception: GLASS.blend_method = "BLEND"
GLASS.use_backface_culling = False
FLAKE = mat("flake", (0.9, 0.93, 1.0), emit=1.2, ecol=(0.85, 0.9, 1.0))

def cloud(name, parent, n, size, seed):
    rnd = random.Random(seed); me = bpy.data.meshes.new(name); V = []; Fc = []
    for i in range(n):
        while True:
            x, y, z = rnd.uniform(-0.85, 0.85), rnd.uniform(-0.85, 0.85), rnd.uniform(-0.45, 0.85)
            if x * x + y * y + z * z < 0.8: break
        s = size * rnd.uniform(0.6, 1.3) / 2; k = len(V)
        for dx, dy, dz in ((-s, -s, -s), (s, -s, -s), (s, s, -s), (-s, s, -s), (-s, -s, s), (s, -s, s), (s, s, s), (-s, s, s)):
            V.append((x + dx, y + dy, z + dz))
        Fc += [(k, k + 3, k + 2, k + 1), (k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
    me.from_pydata(V, [], Fc); me.update(); me.materials.append(FLAKE)
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.parent = parent
    return o

def mini_house(name, parent, wi, y=0.18, lit2=False):
    wall = mat("wall%d" % (wi % 6), WALLS[wi % 6])
    out = [box(name + "_b", (0, y, -0.34), (0.62, 0.5, 0.38), wall, parent)]
    r = prism(name + "_r", (0, y, -0.15), 0.72, 0.6, 0.26, C["roofsnow"]); r.parent = parent; out.append(r)
    out.append(box(name + "_w1", (-0.14, y - 0.256, -0.3), (0.14, 0.01, 0.12), C["win"], parent))
    out.append(box(name + "_w2", (0.13, y - 0.256, -0.24), (0.1, 0.01, 0.08), C["win"] if lit2 else C["windark"], parent))
    out.append(box(name + "_d", (0.13, y - 0.256, -0.44), (0.1, 0.01, 0.18), C["door"], parent))
    return out

def globe(name, loc, R, wi=0, parent=None, n=90, lightE=2.0, house=True, flake=0.03):
    g = empty(name, loc, parent); g.scale = (R, R, R)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1, location=(0, 0, 0))
    sp = bpy.context.active_object; sp.name = name + "_glass"; sp.data.materials.append(GLASS); sp.parent = g; sp.location = (0, 0, 0)
    for pg in sp.data.polygons: pg.use_smooth = True
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.87, depth=0.08, location=(0, 0, -0.57))
    fl = bpy.context.active_object; fl.name = name + "_floor"; fl.data.materials.append(C["snow"]); fl.parent = g; fl.location = (0, 0, -0.57)
    box(name + "_base", (0, 0, -0.98), (1.55, 1.55, 0.34), C["wood"], g)
    box(name + "_rim", (0, 0, -0.8), (1.25, 1.25, 0.06), C["brass"], g)
    box(name + "_trt", (-0.48, 0.3, -0.45), (0.06, 0.06, 0.16), C["trunk"], g)
    box(name + "_trc", (-0.48, 0.3, -0.3), (0.24, 0.24, 0.2), C["tree"], g)
    box(name + "_trs", (-0.48, 0.3, -0.19), (0.25, 0.25, 0.03), C["snow"], g)
    box(name + "_trc2", (-0.48, 0.3, -0.12), (0.14, 0.14, 0.14), C["tree"], g)
    hs = mini_house(name + "_mh", g, wi) if house else []
    cl = [cloud(name + "_cl%d" % i, g, n // 2, flake, hash(name) % 1000 + i) for i in range(2)]
    plight((0, -0.45, 0.35), lightE, parent=g, size=0.2)
    return dict(root=g, cloud=cl, houses=hs)

def swirl(gl, t0, t1, spd=1.0, wob=0.0):
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS
        for i, c in enumerate(gl["cloud"]):
            c.rotation_euler = (0.25 * math.sin(t * 1.3 + i) * spd, 0.2 * math.cos(t * 1.1 + i) * spd, (t * (0.7 if i else -0.5) * spd) + i)
            c.location = (0, 0, 0.06 * math.sin(t * 2.0 + i * 2))
            c.keyframe_insert("rotation_euler", frame=f); c.keyframe_insert("location", frame=f)
        if wob:
            r = gl["root"]; r.rotation_euler = (math.radians(wob) * math.sin(t * 31), math.radians(wob) * math.cos(t * 23), 0)
            r.keyframe_insert("rotation_euler", frame=f)
    if wob:
        r = gl["root"]; r.rotation_euler = (0, 0, 0); r.keyframe_insert("rotation_euler", frame=F(t1) + 1)

def jitter(o, t0, t1, amp, base, ramp=0.0, seed=1):
    rnd = random.Random(seed)
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; a = amp * min(1, (t - t0) / ramp) if ramp else amp
        o.location = (base[0] + rnd.uniform(-a, a), base[1] + rnd.uniform(-a, a), base[2] + rnd.uniform(0, a * 0.6))
        o.rotation_euler = (rnd.uniform(-a, a) * 0.3, rnd.uniform(-a, a) * 0.3, rnd.uniform(-a, a) * 0.5)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    o.location = base; o.rotation_euler = (0, 0, 0)
    o.keyframe_insert("location", frame=F(t1) + 1); o.keyframe_insert("rotation_euler", frame=F(t1) + 1)

def hand_globe(p, name, wi, R=0.34, e=3.0):
    """globe held in front of a character with both arms raised (parented to right arm)"""
    return globe(name, (-0.73, -0.4, -0.94), R, wi, parent=p["armR"], n=70, lightE=e)

# ---------- characters ----------
def person(name, shirt, pants, hairm, bun=False, extra=None):
    p = char(name, shirt, pants); face(p, name); hair(p, name, hairm, bun)
    return p

DARK = mat("dark", (0.03, 0.02, 0.02)); GRAY = mat("gray", (0.55, 0.55, 0.57)); BROWN = mat("brown", (0.2, 0.1, 0.04))
REDH = mat("redh", (0.45, 0.1, 0.03)); BLOND = mat("blond", (0.6, 0.45, 0.15))
ted = person("ted", mat("tedS", (0.12, 0.35, 0.2)), mat("tedP", (0.15, 0.15, 0.2)), BROWN)
box("ted_beard", (0, -0.34, 0.14), (0.62, 0.04, 0.2), BROWN, ted["head"])
rachel = person("rachel", mat("rachS", (0.45, 0.12, 0.45)), mat("rachP", (0.08, 0.08, 0.12)), REDH, bun=True)
pk1 = person("pk1", mat("pk1S", (0.4, 0.06, 0.08)), mat("pk1P", (0.2, 0.2, 0.22)), DARK)
box("pk1_must", (0, -0.34, 0.27), (0.36, 0.04, 0.07), DARK, pk1["head"])
pk2 = person("pk2", mat("pk2S", (0.15, 0.25, 0.5)), mat("pk2P", (0.1, 0.1, 0.14)), BLOND, bun=True)
pk3 = person("pk3", mat("pk3S", (0.45, 0.38, 0.25)), mat("pk3P", (0.12, 0.1, 0.08)), GRAY)

MS = mat("miloS", (0.9, 0.7, 0.03), rough=0.25); MP = mat("miloP", (0.04, 0.04, 0.05)); MRED = mat("red", (0.65, 0.02, 0.02))
def make_milo(name, eyeE=8):
    m = char(name, MS, MP, head=C["black"])
    face(m, name, eye=C["eye"], mouth=False)
    box(name + "_beanie", (0, 0, 0.78), (0.76, 0.72, 0.3), MRED, m["head"])
    box(name + "_hood", (0, 0.32, 0.35), (0.86, 0.3, 0.8), MS, m["head"])
    box(name + "_coat", (0, 0, 0.8), (1.12, 0.62, 0.75), MS, m["root"])
    L = plight((0, -0.6, 0.42), eyeE, (1, 0.95, 0.8), parent=m["head"], size=0.05)
    return m
milo = make_milo("milo")

# ---------- interiors ----------
FLOOR = mat("floorw", (0.2, 0.12, 0.07), rough=0.6); NIGHTWIN = mat("nightwin", (0.05, 0.1, 0.25), emit=0.8, ecol=(0.08, 0.14, 0.35))
def room(name, ox, wi, lampE=260):
    wall = mat("rw%d" % wi, [(0.45, 0.36, 0.28), (0.3, 0.38, 0.42), (0.42, 0.3, 0.3), (0.12, 0.1, 0.12)][wi])
    box(name + "_floor", (ox, 0, -0.05), (16, 14, 0.1), FLOOR)
    box(name + "_back", (ox, 4.1, 3), (16, 0.2, 6.2), wall)
    box(name + "_left", (ox - 7, 0, 3), (0.2, 14, 6.2), wall)
    box(name + "_right", (ox + 7, 0, 3), (0.2, 14, 6.2), wall)
    box(name + "_win", (ox + 3.2, 3.98, 3.1), (2.4, 0.05, 2.0), NIGHTWIN)
    box(name + "_wf1", (ox + 3.2, 3.94, 3.1), (2.5, 0.06, 0.1), C["wood"]); box(name + "_wf2", (ox + 3.2, 3.94, 3.1), (0.1, 0.06, 2.1), C["wood"])
    box(name + "_shelf", (ox - 2.6, 3.65, 2.6), (3.2, 0.7, 0.12), C["wood"])
    box(name + "_tbl", (ox - 4.2, 1.0, 0.9), (1.6, 1.6, 0.12), C["wood"])
    box(name + "_lampb", (ox - 4.2, 1.0, 1.25), (0.3, 0.3, 0.6), C["brass"]); box(name + "_lamps", (ox - 4.2, 1.0, 1.8), (0.7, 0.7, 0.5), mat("shade", (1, 0.8, 0.5), emit=2.0))
    box(name + "_pic", (ox - 0.2, 3.98, 3.9), (1.2, 0.05, 0.9), mat("pic", (0.15, 0.12, 0.08)))
    plight((ox - 4.2, 0.6, 2.3), lampE, (1, 0.72, 0.45), size=0.6)
    plight((ox + 1.0, -4.5, 3.2), lampE * 0.35, (0.8, 0.85, 1.0), size=1.5)

TX, RX_, PKX = 200, 230, 260
room("rT", TX, 0); room("rR", RX_, 1); room("rP", PKX, 2)

# ===== A1 0-1.85 HOOK: macro snow globe with your house inside, Milo peering over it =====
MX0, MZ = 300, 4.36
box("mtable", (MX0, 0, 0.5), (16, 10, 1.0), C["wood"])
box("mwall", (MX0, 14, 6), (40, 0.4, 14), mat("mwall", (0.04, 0.05, 0.09)))
box("mwin", (MX0, 13.7, 8), (14, 0.1, 9), mat("mwin", (0.03, 0.06, 0.16), emit=0.25, ecol=(0.06, 0.1, 0.28)))
MG = globe("MG", (MX0, 0, MZ), 3.0, wi=4, n=260, lightE=140, flake=0.022)
MHOUSE = MG["houses"]
mh_ted = mini_house("MG_mht", MG["root"], 1, lit2=True); mh_pk = mini_house("MG_mhp", MG["root"], 3, lit2=True)
vis(MHOUSE, 0, True); vis(mh_ted + mh_pk, 0, False)
plight((MX0 - 6, -6, 8), 260, (0.7, 0.8, 1.0), size=2)
plight((MX0 + 7, -3, 3), 120, (1, 0.7, 0.45), size=2)
miloG = make_milo("miloG", eyeE=300)
miloG["root"].scale = (3, 3, 3)
put(miloG, 0, (MX0, 7.5, 1.34), (0, 0, 0))
swirl(MG, 0, 1.85, 0.6)
rimA = fill(0, 1.85, (MX0 + 3, 11, 11), 900, (0.5, 0.6, 1.0))
# ===== A2 1.85-3.85 Milo outside your window, your globe glowing on the sill =====
YX = 0
box("sill", (YX - 1.6, 4.82, 1.76), (1.7, 0.35, 0.08), C["wood"])
YG = globe("YG", (YX - 1.6, 4.82, 1.8 + 0.3 * 1.12), 0.3, wi=4, n=60, lightE=6)
swirl(YG, 1.85, 3.85, 0.6)
put(milo, 0, OFF, (0, 0, 0))
stand(milo, 1.85, (YX - 3.5, 3.7, 0), face_dir(YX - 3.5, 3.7, YX - 1.0, -3.0))
pose(milo, "head", 1.85, 12)
fill(1.85, 3.85, (YX - 2.2, 1.2, 2.6), 90, (0.8, 0.85, 1.0))
fill(1.85, 3.85, (YX + 2.6, 1.0, 2.2), 45, (0.6, 0.7, 1.0))
put(milo, 3.85, OFF, (0, 0, 0))
# ===== B1 3.85-6.03 Ted shook his once. Just to see. =====
stand(ted, 0, (TX, 0.6, 0), 0)
arms(ted, 0, -78)
pose(ted, "head", 0, 18)
TG = hand_globe(ted, "TG", 1)
shake_arms(ted, 4.55, 5.25, 0.1, -60, -98, -78)
pose(ted, "head", 5.4, 8, 0, 0); pose(ted, "head", 5.6, 22, 0, 0)
swirl(TG, 3.85, 6.03, 0.6); swirl(TG, 4.55, 6.03, 2.5)
# ===== B2 6.03-8.19 Now Ted lives inside it (macro globe, tiny Ted pounding the glass) =====
vis(MHOUSE, 6.03, False); vis(mh_ted, 6.03, True)
tiny_t = person("tt", mat("tedS", (0, 0, 0)), mat("tedP", (0, 0, 0)), BROWN)
box("tt_beard", (0, -0.34, 0.14), (0.62, 0.04, 0.2), BROWN, tiny_t["head"])
box("tt_mouthO", (0, -0.34, 0.2), (0.2, 0.03, 0.14), C["black"], tiny_t["head"])
tiny_t["root"].parent = MG["root"]; tiny_t["root"].scale = (0.14, 0.14, 0.14)
put(tiny_t, 0, (0, 0, -50), (0, 0, 0)); put(tiny_t, 6.03, (0.08, -0.58, -0.53), (0, 0, 0))
for tk in [6.45, 6.8, 7.15, 7.5, 7.85]:
    arms(tiny_t, tk - 0.14, -150); arms(tiny_t, tk, -120)
put(tiny_t, 8.19, (0, 0, -50), (0, 0, 0))
put(miloG, 1.85, OFF, (0, 0, 0))
swirl(MG, 6.03, 8.19, 0.4)
fill(6.03, 8.19, (MX0, -7, 4), 160, (1, 0.8, 0.6))
# ===== C1 8.19-9.94 Rachel shook hers hard =====
stand(rachel, 0, (RX_, 0.6, 0), 0); arms(rachel, 0, -78); pose(rachel, "head", 0, 15)
RG = hand_globe(rachel, "RG", 2)
shake_arms(rachel, 8.75, 9.94, 0.066, -50, -92, -72)
pose(rachel, "head", 8.75, 5, 0, 0)
swirl(RG, 8.19, 8.75, 0.6); swirl(RG, 8.75, 9.94, 4.0)
# ===== C2 9.94-12.49 her house hasn't stopped shaking since =====
RHo = HOUSES["hN12"]; hx = RHo["x"]
hp = empty("rhp", (hx, 8, 0))
for o in bpy.data.objects:
    if (o.name == "hN12" or o.name.startswith("hN12_")) and o.parent is None:
        o.parent = hp; o.matrix_parent_inverse = Matrix.Translation((-hx, -8, 0))
jitter(hp, 9.94, 12.49, 0.09, (hx, 8, 0), ramp=0.3, seed=4)
fill(9.94, 12.49, (hx + 1.5, -1.0, 4.0), 260, (0.8, 0.85, 1.0))
# ===== D1 12.49-14.61 the Parkers never touched theirs =====
PG = globe("PG", (PKX - 2.6, 3.5, 2.66 + 0.3 * 1.12), 0.3, wi=3, n=60, lightE=5)
for i, p in enumerate((pk1, pk2, pk3)):
    walk(p, 12.49, 14.61, (PKX - 5.2 - i * 1.6, 1.2 - 0.25 * i, 0), (PKX + 1.4 - i * 1.6, 1.2 - 0.25 * i, 0), -math.pi / 2 + math.pi, step=0.36)
    pose(p, "head", 12.49, 25); pose(p, "head", 14.61, 25)
# ===== D2 14.61-16.3 so it shook itself =====
jitter(PG["root"], 14.75, 16.3, 0.035, tuple(PG["root"].location), ramp=0.4, seed=9)
swirl(PG, 14.61, 16.3, 3.0)
fill(14.61, 16.3, (PKX - 2.6, 1.6, 3.4), 18, (1, 0.8, 0.6))
# ===== D3 16.3-18.5 now there are three new people inside (macro) =====
vis(mh_ted, 16.3, False); vis(mh_pk, 16.3, True)
tiny_p = []
for i, (sm, pm, hm, bun) in enumerate([("pk1S", "pk1P", DARK, False), ("pk2S", "pk2P", BLOND, True), ("pk3S", "pk3P", GRAY, False)]):
    tp = person(f"tp{i}", mat(sm, (0, 0, 0)), mat(pm, (0, 0, 0)), hm, bun)
    tp["root"].parent = MG["root"]; tp["root"].scale = (0.14, 0.14, 0.14)
    x = (-0.3, 0.0, 0.3)[i]; y = -0.6 + abs(x) * 0.25
    put(tp, 0, (0, 0, -50), (0, 0, 0)); put(tp, 16.3, (x, y, -0.53), (0, 0, x * -0.6))
    arms(tp, 16.3, -165); pose(tp, "head", 16.3, -8)
    put(tp, 18.5, (0, 0, -50), (0, 0, 0)); tiny_p.append(tp)
swirl(MG, 16.3, 18.5, 0.3)
fill(16.3, 18.5, (MX0, -7, 4), 160, (1, 0.8, 0.6))
# ===== E1 18.5-20.5 Milo walks down the street, a globe glowing in his hands =====
EX = 30
walk_legs(milo, 18.5, 20.5, (EX + 0.5, -0.6, 0), (EX - 2.2, -1.6, 0), face_dir(EX, -1, EX - 6, -3), step=0.36)
arms(milo, 18.5, -48)
MGh = hand_globe(milo, "MGh", 0, e=5)
swirl(MGh, 18.5, 20.5, 0.6)
fill(18.5, 20.5, (EX - 4.5, -3.5, 2.6), 120, (0.8, 0.85, 1.0))
# ===== E2 20.5-22.49 Milo shakes it, hard =====
stand(milo, 20.5, (EX - 2.4, -1.7, 0), face_dir(EX - 2.4, -1.7, EX - 5, -4.2))
arms(milo, 20.5, -45); pose(milo, "head", 20.5, 6)
shake_arms(milo, 20.65, 22.3, 0.075, -30, -62, -45)
swirl(MGh, 20.5, 22.49, 4.5)
fill(20.5, 22.49, (EX - 4.3, -3.9, 2.4), 70, (0.8, 0.85, 1.0))
put(milo, 22.49, OFF, (0, 0, 0))
# ===== E3 22.49-24.87 the long shelf =====
SX = 500
box("sh_floor", (SX, 0, -0.05), (60, 14, 0.1), FLOOR)
box("sh_back", (SX, 4.0, 4), (60, 0.2, 8), mat("shwall", (0.05, 0.045, 0.06)))
SHELVES = []
for lv, z in enumerate((1.4, 2.8, 4.2)):
    box(f"shb{lv}", (SX, 3.3, z), (34, 1.2, 0.12), C["wood"])
for i in range(13):
    for lv, z in enumerate((1.4, 2.8, 4.2)):
        x = SX - 15 + i * 2.4 + (lv % 2) * 0.6
        if lv == 2 and i == 12: continue  # the empty spot
        g = globe(f"sg{i}_{lv}", (x, 3.25, z + 0.06 + 0.42 * 1.12), 0.42, wi=(i + lv) % 6, n=40, lightE=4)
        SHELVES.append(g)
EMPTY_SPOT = (SX - 15 + 12 * 2.4, 3.25, 4.2 + 0.06 + 0.42 * 1.12)
plight((SX - 6, -3, 5), 260, (0.6, 0.7, 1.0), size=3); plight((SX + 9, -3, 5), 200, (0.6, 0.7, 1.0), size=3)
stand(milo, 22.49, (SX + 14.2, 1.2, 0), face_dir(SX + 14.2, 1.2, SX + 6, -3))
pose(milo, "head", 22.49, 0)
fill(22.49, 24.87, (SX + 13, -1.0, 3), 70, (0.8, 0.85, 1.0))
# ===== F1 24.87-26.6 and tonight, he got a new one (he sets it in the empty spot) =====
stand(milo, 24.87, (EMPTY_SPOT[0] + 0.7, 1.6, 0), -0.72 * math.pi)
NG = globe("NG", EMPTY_SPOT, 0.42, wi=4, n=40, lightE=5)
ngr = NG["root"]
for f in range(F(24.87), F(26.6) + 1):
    t = (f - 1) / FPS; u = min(1, max(0, (t - 24.95) / 1.1)); e = u * u * (3 - 2 * u)
    ngr.location = (EMPTY_SPOT[0], EMPTY_SPOT[1] - 1.1 * (1 - e), EMPTY_SPOT[2] - 1.3 * (1 - e)); ngr.keyframe_insert("location", frame=f)
    arms(milo, t, -60 - 55 * e)
swirl(NG, 24.87, 26.6, 0.5)
fill(24.87, 26.6, (EMPTY_SPOT[0] - 2.0, -0.6, 4.8), 110, (0.8, 0.85, 1.0))
put(milo, 26.6, OFF, (0, 0, 0))
# ===== F2 26.6-28.7 silence: inside the globe, your house behind you; giant Milo leans in =====
vis(mh_pk, 26.6, False); vis(MHOUSE, 26.6, True)
for f in range(F(26.6), F(DUR) + 1):
    t = (f - 1) / FPS; u = min(1, max(0, (t - 26.6) / 2.1)); e = u * u * (3 - 2 * u)
    put(miloG, t, (MX0 + 0.2, -9.5 + 4.3 * e, -3.2), (0, 0, math.pi))
arms(miloG, 0, 0); arms(miloG, 28.55, 0); arms(miloG, 28.7, -62, 8)
swirl(MG, 26.6, 28.7, 0.25)
vis([MG["cloud"][0]], 0, True); vis([MG["cloud"][0]], 26.6, False)
fill(26.6, DUR + 1, (MX0, -1.0, 3.6), 60, (1, 0.8, 0.6))
fill(26.6, DUR + 1, (MX0 + 4, -11, 9), 300, (0.6, 0.7, 1.0))
# ===== F3 28.7-32 "Hold still." he shakes it =====
swirl(MG, 28.7, DUR, 5.0, wob=7)

HZ = 2.25
SHOTS = {
    "A1": (0.0, 1.85, [(0, (MX0, -13.5, 5.4), (MX0, 0, 5.6)), (1.85, (MX0, -12.3, 5.35), (MX0, 0, 5.55))], 35),
    "A2": (1.85, 3.85, [(1.85, (YX - 0.6, -3.4, 2.0), (YX - 2.5, 4.3, 2.1)), (3.85, (YX - 0.9, -2.6, 2.0), (YX - 2.5, 4.3, 2.1))], 30),
    "B1": (3.85, 6.03, [(3.85, (TX + 1.0, -4.6, 2.5), (TX - 0.2, 0.6, 1.9)), (6.03, (TX + 0.6, -3.7, 2.4), (TX - 0.2, 0.6, 1.95))], 30),
    "B2": (6.03, 8.19, [(6.03, (MX0 + 0.4, -9.0, 3.3), (MX0, 0, 3.6)), (8.19, (MX0 + 0.3, -7.6, 3.2), (MX0, 0, 3.5))], 35),
    "C1": (8.19, 9.94, [(8.19, (RX_ - 1.0, -4.4, 2.5), (RX_ + 0.2, 0.6, 1.9)), (9.94, (RX_ - 0.7, -3.6, 2.4), (RX_ + 0.2, 0.6, 1.95))], 30),
    "C2": (9.94, 12.49, [(9.94, (hx + 4, -7.5, 2.2), (hx, 6.5, 3.2)), (12.49, (hx + 3.2, -6.5, 2.0), (hx, 6.5, 3.2))], 26),
    "D1": (12.49, 14.61, [(12.49, (PKX - 0.5, -7.5, 2.6), (PKX - 1.8, 1.5, 2.2)), (14.61, (PKX - 1.0, -6.8, 2.5), (PKX - 1.8, 1.5, 2.3))], 24),
    "D2": (14.61, 16.3, [(14.61, (PKX - 2.6, 1.2, 3.4), (PKX - 2.6, 3.5, 3.0)), (16.3, (PKX - 2.6, 1.6, 3.3), (PKX - 2.6, 3.5, 3.0))], 40),
    "D3": (16.3, 18.5, [(16.3, (MX0 - 0.4, -9.0, 3.3), (MX0, 0, 3.6)), (18.5, (MX0 - 0.3, -7.6, 3.2), (MX0, 0, 3.5))], 35),
    "E1": (18.5, 20.5, [(18.5, (EX - 5.8, -4.4, 1.6), (EX - 0.5, -1.0, 2.0)), (20.5, (EX - 5.4, -4.2, 1.65), (EX - 1.4, -1.3, 2.0))], 30),
    "E2": (20.5, 22.49, [(20.5, (EX - 5.6, -5.4, 2.1), (EX - 2.4, -1.7, 1.9)), (22.49, (EX - 5.1, -4.9, 2.15), (EX - 2.4, -1.7, 1.95))], 30),
    "E3": (22.49, 24.87, [(22.49, (SX - 8, -3.5, 3.0), (SX - 2, 3.2, 2.9)), (24.87, (SX + 7, -3.5, 3.0), (SX + 13, 3.0, 2.9))], 26),
    "F1": (24.87, 26.6, [(24.87, (EMPTY_SPOT[0] - 4.6, -4.6, 3.0), (EMPTY_SPOT[0] + 0.2, 2.2, 3.0)), (26.6, (EMPTY_SPOT[0] - 4.3, -4.2, 3.05), (EMPTY_SPOT[0] + 0.2, 2.2, 3.05))], 28),
    "F2": (26.6, 28.7, [(26.6, (MX0 + 0.2, 0.9, 5.05), (MX0 + 0.2, -10, 3.9)), (28.7, (MX0 + 0.2, 0.5, 5.0), (MX0 + 0.2, -10, 3.95))], 22),
    "F3": (28.7, DUR, [(28.7, (MX0 + 0.2, 0.5, 5.0), (MX0 + 0.2, -10, 3.95)), (DUR, (MX0 + 0.2, 0.3, 4.95), (MX0 + 0.2, -10, 3.95))], 22),
}

def fcs_of(act):
    try: return list(act.fcurves)
    except AttributeError: return [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
for act in bpy.data.actions:
    for fc in fcs_of(act):
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"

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
    try: S.eevee.volumetric_tile_size = "8"; S.eevee.volumetric_samples = 24; S.eevee.use_volumetric_shadows = False
    except Exception as e: print(e)
    S.render.resolution_x, S.render.resolution_y = w, h
    S.view_settings.view_transform = "Standard"; S.view_settings.exposure = 0.6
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
