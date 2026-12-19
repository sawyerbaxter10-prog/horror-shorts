"""Snowy blocky town, frozen-pond-knocks episode. Global timeline (frame = t*30+1)."""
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
# ================= EPISODE: IF THE FROZEN POND KNOCKS, NEVER KNOCK BACK =================
DUR = 32.0

def fill(t0, t1, loc, e=60, col=(0.75, 0.8, 1.0)):
    L = bpy.data.lights.new("fill", "POINT"); L.color = col; L.use_shadow = False; L.shadow_soft_size = 1.0
    o = bpy.data.objects.new("fill", L); S.collection.objects.link(o); o.location = loc
    setE(L, [(0, 0), (t0, e), (t1, 0)] if t0 > 0 else [(0, e), (t1, 0)])
    return L

def put(p, t, loc, rot):
    r = p["root"]; r.location = loc; r.rotation_euler = rot
    r.keyframe_insert("location", frame=F(t)); r.keyframe_insert("rotation_euler", frame=F(t))

def stand(p, t, loc, rz):
    put(p, t, loc, (0, 0, rz))
    for k in ("armL", "armR", "legL", "legR", "head"): pose(p, k, t, 0)

def kneel(p, t, x, y, rz):
    put(p, t, (x, y, -0.72), (0, 0, rz))
    pose(p, "legL", t, 90); pose(p, "legR", t, 90); pose(p, "armL", t, -10); pose(p, "armR", t, -10); pose(p, "head", t, 22)

def knock_arm(p, times, part="armR", up=-75, down=-25, rest=-10):
    for tk in times:
        pose(p, part, tk - 0.18, up); pose(p, part, tk, down); pose(p, part, tk + 0.12, up)
    pose(p, part, times[-1] + 0.3, rest)

def show(name, t, on):
    vis([o for o in bpy.data.objects if o.name.startswith(name + "_") and o.type == "MESH"], t, on)

def turn_head(p, t0, t1, a, b):
    f0, f1 = F(t0), F(t1)
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0); e = u * u * (3 - 2 * u)
        key(p["head"], "rotation_euler", f, tuple(math.radians(a[i] + (b[i] - a[i]) * e) for i in range(3)))

def face_to(px, py, tx, ty):
    """rz so a drowned figure's head (local +y) points from p toward t"""
    return math.atan2(-(tx - px), ty - py)

# ---------- the pond: hole in the ground, dark basin, translucent ice ----------
PX, PY, PR = 86, 16, 11
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=PR, depth=3, location=(PX, PY, 0))
cut = bpy.context.active_object; cut.name = "pondcut"; cut.hide_render = True; cut.hide_viewport = True
gnd = bpy.data.objects["ground"]
mod = gnd.modifiers.new("hole", "BOOLEAN"); mod.operation = "DIFFERENCE"; mod.object = cut; mod.solver = "EXACT"
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=PR, depth=1.6, location=(PX, PY, -0.85), end_fill_type="NOTHING")
bpy.context.active_object.name = "pond_wall"; bpy.context.active_object.data.materials.append(mat("murk", (0.01, 0.02, 0.03)))
bpy.ops.mesh.primitive_circle_add(vertices=24, radius=PR, fill_type="NGON", location=(PX, PY, -1.6))
bpy.context.active_object.name = "pond_bed"; bpy.context.active_object.data.materials.append(mat("murk", (0.01, 0.02, 0.03)))
ICE = mat("ice", (0.2, 0.32, 0.48), rough=0.06)
ICE.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.3
try: ICE.surface_render_method = "BLENDED"
except Exception: ICE.blend_method = "BLEND"
try: ICE.use_transparent_shadow = True
except Exception: pass
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=PR + 0.05, depth=0.08, location=(PX, PY, -0.01))
bpy.context.active_object.name = "pond_ice"; bpy.context.active_object.data.materials.append(ICE)
random.seed(5)
for i in range(0):  # snow dusting + cracks on the ice
    a = random.uniform(0, 2 * math.pi); r = PR * math.sqrt(random.uniform(0.05, 0.9))
    box(f"pdust{i}", (PX + r * math.cos(a), PY + r * math.sin(a), 0.035), (random.uniform(0.8, 2.4), random.uniform(0.5, 1.4), 0.01), C["snow"], rot=(0, 0, random.uniform(0, 3)))
CRK = mat("crack", (0.85, 0.92, 1.0), emit=0.4)
for i in range(22):
    a = random.uniform(0, 2 * math.pi); r = PR * math.sqrt(random.uniform(0.02, 0.85))
    box(f"pcrk{i}", (PX + r * math.cos(a), PY + r * math.sin(a), 0.036), (random.uniform(0.6, 1.8), 0.035, 0.01), CRK, rot=(0, 0, random.uniform(0, 3)))
for i in range(20):  # snowbank rim
    a = i / 20 * 2 * math.pi
    box(f"prim{i}", (PX + (PR + 0.6) * math.cos(a), PY + (PR + 0.6) * math.sin(a), 0.15), (3.8, 1.2, 0.35), C["snow"], rot=(0, 0, a + math.pi / 2))
for i, (tx, ty, s) in enumerate([(PX + 15, PY - 2, 1.1), (PX + 13, PY + 9, 1.0), (PX + 4, PY + 15, 1.2), (PX - 8, PY + 14, 0.9), (PX + 16, PY + 4, 1.3), (PX - 14, PY + 9, 1.0)]):
    tree(f"trP{i}", tx, ty, s)
streetlight("slP1", PX - 7, PY - 12.2, 1); streetlight("slP2", PX + 7, PY - 12.2, 1)
box("bench", (PX + 3, PY - 12.6, 0.45), (2.4, 0.7, 0.12), C["wood"]); box("benchb", (PX + 3, PY - 12.95, 0.85), (2.4, 0.1, 0.7), C["wood"])

# ---------- people ----------
PALE = mat("pale", (0.6, 0.66, 0.68), rough=0.9)
RED = mat("redeye", (1, 0.05, 0.02), emit=14, ecol=(1, 0.05, 0.02))
SOAK = mat("soak", (0.05, 0.07, 0.09), rough=0.2); SOAKP = mat("soakp", (0.03, 0.035, 0.045), rough=0.2)
WEEDH = mat("weedh", (0.03, 0.045, 0.035))

def thing(name, shirt=SOAK, hairm=WEEDH):
    p = char(name, shirt, SOAKP, head=PALE)
    for sx in (-0.15, 0.15):
        box(f"{name}_eye{sx}", (sx, -0.335, 0.42), (0.16, 0.03, 0.18), C["black"], p["head"])
        box(f"{name}_pup{sx}", (sx, -0.352, 0.42), (0.05, 0.02, 0.05), RED, p["head"])
    box(f"{name}_mouth", (0, -0.335, 0.15), (0.2, 0.03, 0.12), C["black"], p["head"])
    hair(p, name, hairm)
    box(f"{name}_strand", (0.3, -0.05, 0.25), (0.1, 0.6, 0.5), hairm, p["head"])
    return p

def drowned(name, shirt=SOAK, hairm=WEEDH):
    """lying face-up under the ice; local +y = head direction"""
    r = empty(name, (0, 0, -60))
    box(f"{name}_legs", (0, -1.55, -0.05), (0.9, 1.7, 0.45), SOAKP, r)
    box(f"{name}_torso", (0, -0.2, 0), (1.0, 1.1, 0.5), shirt, r)
    hp = empty(f"{name}_hp", (0, 0.72, 0.02), r)
    box(f"{name}_head", (0, 0, 0), (0.7, 0.66, 0.66), PALE, hp)
    for sx in (-0.15, 0.15):
        box(f"{name}_eye{sx}", (sx, 0.05, 0.335), (0.16, 0.18, 0.03), C["black"], hp)
        box(f"{name}_pup{sx}", (sx, 0.05, 0.352), (0.08, 0.08, 0.02), RED, hp)
    box(f"{name}_mouth", (0, -0.16, 0.335), (0.2, 0.1, 0.03), C["black"], hp)
    box(f"{name}_hair", (0, 0.33, 0.0), (0.74, 0.14, 0.7), hairm, hp)
    parts = dict(root=r, head=hp)
    for side, sx in (("L", -0.62), ("R", 0.62)):
        box(f"{name}_arm{side}", (sx, 0.45, 0.06), (0.38, 0.8, 0.38), shirt, r)
        he = empty(f"{name}_h{side}", (sx, 0.98, 0.15), r)
        box(f"{name}_hand{side}", (0, 0, 0), (0.42, 0.42, 0.2), PALE, he)
        parts["h" + side] = he
    return parts

def hand_knock(d, times, side="R"):
    h = d["h" + side]
    for tk in times:
        key(h, "location", F(tk - 0.1), (h.location[0], h.location[1], 0.12)); key(h, "location", F(tk), (h.location[0], h.location[1], 0.3))
        key(h, "location", F(tk + 0.1), (h.location[0], h.location[1], 0.12))

UZ = -0.5
# Gus
GUSJ = mat("gusJ", (0.62, 0.3, 0.06)); GUSP = mat("gusP", (0.12, 0.12, 0.16)); BROWN = mat("brown", (0.18, 0.09, 0.03))
gus = char("gus", GUSJ, GUSP); face(gus, "gus"); hair(gus, "gus", BROWN)
box("gus_beard", (0, -0.34, 0.14), (0.62, 0.04, 0.22), BROWN, gus["head"])
box("gus_cap", (0, 0, 0.78), (0.74, 0.7, 0.2), mat("gcap", (0.1, 0.3, 0.12)), gus["head"])
gusU = drowned("gusU", GUSJ, BROWN)
# Ruth
GRAY = mat("gray", (0.5, 0.5, 0.52)); RSH = mat("ruthS", (0.55, 0.12, 0.35))
ruth = char("ruth", RSH, mat("ruthP", (0.08, 0.08, 0.12))); face(ruth, "ruth"); hair(ruth, "ruth", GRAY, bun=True)
box("ruth_coat", (0, 0, 0.8), (1.1, 0.6, 0.7), RSH, ruth["root"])
# the Hendersons
pa = char("pa", mat("paS", (0.35, 0.05, 0.08)), mat("paP", (0.2, 0.2, 0.22))); face(pa, "pa"); hair(pa, "pa", mat("dark", (0.03, 0.02, 0.02)))
pb = char("pb", mat("pbS", (0.15, 0.4, 0.15)), mat("pbP", (0.1, 0.1, 0.14))); face(pb, "pb"); hair(pb, "pb", mat("blond", (0.6, 0.45, 0.15)), bun=True)
# Milo (recurring): yellow raincoat w/ hood, red beanie, solid black face, two glowing white eyes, dark pants
MS = mat("miloS", (0.9, 0.7, 0.03), rough=0.25)
milo = char("milo", MS, mat("miloP", (0.04, 0.04, 0.05)), head=C["black"])
face(milo, "milo", eye=C["eye"], mouth=False)
box("milo_beanie", (0, 0, 0.78), (0.76, 0.72, 0.3), mat("red", (0.65, 0.02, 0.02)), milo["head"])
box("milo_hood", (0, 0.32, 0.35), (0.86, 0.3, 0.8), MS, milo["head"])
box("milo_coat", (0, 0, 0.8), (1.12, 0.62, 0.75), MS, milo["root"])
mL = bpy.data.lights.new("miloEyeL", "POINT"); mL.energy = 8; mL.color = (1, 0.95, 0.8); mL.shadow_soft_size = 0.05; mL.use_shadow = False
mlo = bpy.data.objects.new("miloEyeL", mL); S.collection.objects.link(mlo); mlo.parent = milo["head"]; mlo.location = (0, -0.6, 0.42)
# pond things
TH = [thing("thA"), thing("thB", mat("soak2", (0.07, 0.06, 0.08), rough=0.2)), thing("thC"), thing("thD", mat("soak3", (0.05, 0.08, 0.07), rough=0.2)), thing("thE")]
hk = drowned("hk")
UW = [drowned(f"uw{i}", [SOAK, mat("soak2", (0, 0, 0)), mat("soak3", (0, 0, 0))][i % 3]) for i in range(16)]
for p in [gus, gusU, ruth, pa, pb, milo, hk] + TH + UW: put(p, 0.0, OFF, (0, 0, 0))

# ===== A1 0-1.9 HOOK: a face right under the ice, hand knocking up at you =====
put(hk, 0.0, (PX + 4, PY + 5, UZ), (0, 0, 0))
key(hk["hL"], "location", F(0), (-0.62, 0.98, 0.3))
hand_knock(hk, [0.15, 0.45, 1.55])
fill(0, 1.9, (PX + 4, PY + 5.6, -1.1), 70, (0.45, 0.7, 1.0))
fill(0, 1.9, (PX + 4, PY + 4.5, 2.5), 12, (0.7, 0.8, 1.0))
# ===== A2 1.9-3.87 the pond at night, town behind =====
fill(1.9, 3.87, (PX, PY, 7), 250, (0.7, 0.8, 1.0))
fill(1.9, 3.87, (PX + 4, PY + 5.6, -1.1), 30, (0.45, 0.7, 1.0))
# ===== B1 3.87-6.25 Gus knocks back once. As a joke. =====
GX, GY = PX - 3, PY - 5
kneel(gus, 3.87, GX, GY, 0)
knock_arm(gus, [5.0])
pose(gus, "head", 5.3, -8, 0, 10)  # laughs, looks up at camera
fill(3.87, 6.25, (GX + 1.5, GY - 2.5, 2.5), 45, (0.8, 0.85, 1.0))
put(gus, 6.25, OFF, (0, 0, 0))
# ===== B2 6.25-8.55 Now Gus knocks from underneath =====
put(gusU, 6.25, (GX, GY - 0.6, UZ), (0, 0, 0))
hand_knock(gusU, [7.0, 7.35, 7.7], "R"); hand_knock(gusU, [7.15, 7.5], "L")
fill(6.25, 8.55, (GX, GY + 0.2, -1.1), 45, (0.45, 0.7, 1.0))
fill(6.25, 8.55, (GX, GY - 1.0, 2.5), 10, (0.7, 0.8, 1.0))
# ===== C1 8.55-10.45 Ruth knocked back twice =====
RX, RY = PX + 3, PY + 1
kneel(ruth, 8.55, RX, RY, 0)
knock_arm(ruth, [9.95, 10.2])
fill(8.55, 12.45, (RX + 1.5, RY - 2.5, 2.5), 45, (0.8, 0.85, 1.0))
# ===== C2 10.45-12.45 the whole pond knocked back =====
random.seed(21)
KN = [10.7, 10.95, 11.1, 11.3, 11.45, 11.6, 11.8, 11.95, 12.15]
for i, d in enumerate(UW):
    a = i / len(UW) * 2 * math.pi + random.uniform(-0.15, 0.15); r = random.uniform(2.6, 5.4)
    x, y = RX + r * math.cos(a), RY - 0.5 + r * math.sin(a)
    put(d, 10.45, (x, y, UZ), (0, 0, face_to(x, y, RX, RY - 0.5)))
    hand_knock(d, sorted(random.sample(KN, 3)), "R"); hand_knock(d, sorted(random.sample(KN, 2)), "L")
    put(d, 12.45, OFF, (0, 0, 0))
fill(10.45, 12.45, (RX, RY, -1.15), 160, (0.45, 0.7, 1.0))
put(ruth, 12.45, OFF, (0, 0, 0))
# ===== D1 12.45-14.85 the Hendersons never knocked: eyes down, hurrying past =====
walk(pa, 12.45, 14.85, (79.5, 2.7, 0), (75.6, 2.7, 0), -math.pi / 2)
walk(pb, 12.45, 14.85, (81.0, 3.5, 0), (77.1, 3.5, 0), -math.pi / 2)
pose(pa, "head", 12.45, 28, 0, 0); pose(pb, "head", 12.45, 28, 0, 0)
pose(pa, "head", 14.0, 20, 0, 35)  # glances back at the pond
put(UW[0], 12.45, (78.5, 7.2, UZ), (0, 0, face_to(78.5, 7.2, 76, 3)))
put(UW[0], 14.85, OFF, (0, 0, 0))
fill(12.45, 14.85, (75.5, -0.5, 3.0), 50, (0.9, 0.85, 0.8))
fill(12.45, 14.85, (78.5, 7.5, -1.1), 35, (0.45, 0.7, 1.0))
put(pa, 14.85, OFF, (0, 0, 0)); put(pb, 14.85, OFF, (0, 0, 0))
# ===== D2 14.85-16.4 so it followed them home (wet prints to their door) =====
HD = 48; DX = HD + 1.6
trail("wetprints", [(77, 4.6), (66, 3.2), (55, 3.0), (DX, 3.5), (DX, 4.2)], C["wet"], z=0.02)
thA = TH[0]
walk(thA, 14.85, 16.4, (56.5, 3.0, 0), (DX + 0.6, 3.4, 0), -math.pi / 2, step=0.42)
fill(14.85, 16.4, (54.5, 1.5, 3.0), 45, (0.8, 0.85, 1.0))
# ===== D3 16.4-17.9 and knocked on their door =====
stand(thA, 16.4, (DX, 3.75, 0), math.pi)
knock_arm(thA, [16.55, 16.85, 17.15], part="armL", up=-70, down=-90, rest=0)
pose(thA, "head", 16.4, 0); turn_head(thA, 17.3, 17.45, (0, 0, 0), (0, 0, -135))
fill(16.4, 17.9, (DX + 1.8, 2.0, 3.0), 40, (0.8, 0.85, 1.0))
put(thA, 17.9, OFF, (0, 0, 0))
# ===== E1 17.9-19.9 Milo walks out onto the ice =====
MX, MY = 81, 11.5
walk(milo, 17.9, 19.9, (73.5, 11.8, 0), (79.8, MY, 0), math.pi / 2, step=0.36)
fill(17.9, 19.9, (80, 8.5, 2.5), 45, (0.8, 0.85, 1.0))
# ===== E2 19.9-21.1 Milo kneels =====
kneel(milo, 19.9, MX, MY, 0)
pose(milo, "head", 19.9, 0)
fill(19.9, 21.1, (MX + 0.8, MY - 2.4, 1.8), 14, (0.8, 0.85, 1.0))
# ===== E3 21.1-22.6 three knocks; everything under the ice comes to him =====
pose(milo, "head", 21.1, 30)
knock_arm(milo, [21.2, 21.5, 21.8])
random.seed(33)
for i, d in enumerate(UW):
    a = i / len(UW) * 2 * math.pi; r = 1.9 + (i % 3) * 1.1
    x, y = MX + r * math.cos(a), MY - 1.3 + r * math.sin(a)
    put(d, 21.1, (x, y, UZ), (0, 0, face_to(x, y, MX, MY - 1.3)))
    put(d, 22.6, OFF, (0, 0, 0))
fill(21.1, 22.6, (MX, MY - 1.3, -1.15), 160, (0.45, 0.7, 1.0))
fill(21.1, 24.3, (MX + 1.5, MY - 3.0, 3.0), 40, (0.8, 0.85, 1.0))
# ===== E4 22.6-24.3 that's how he lets them out =====
HX, HY = MX, MY - 1.9
hole = [box("hole_w", (HX, HY, 0.04), (1.9, 1.7, 0.02), C["black"], rot=(0, 0, 0.3))]
for i in range(7):
    a = i / 7 * 2 * math.pi
    hole.append(box(f"hole_c{i}", (HX + 1.05 * math.cos(a), HY + 0.95 * math.sin(a), 0.09), (0.7, 0.4, 0.14), mat("icechunk", (0.55, 0.7, 0.85), rough=0.1), rot=(random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), a)))
vis(hole, 0, False); vis(hole, 22.6, True)
riser = thing("riser")
rr = riser["root"]
for p in ("armL", "armR"): pose(riser, p, 0, -165)
pose(riser, "head", 0, -15)
for f in range(F(22.6), F(24.3) + 1):
    u = min(1, max(0, ((f - 1) / FPS - 22.75) / 1.3)); e = u * u * (3 - 2 * u)
    rr.location = (HX, HY + 0.1, -2.8 + 0.9 * e); rr.rotation_euler = (0, 0, math.pi * 0.95); rr.keyframe_insert("location", frame=f); rr.keyframe_insert("rotation_euler", frame=f)
put(riser, 0, OFF, (0, 0, 0)); put(riser, 24.3, OFF, (0, 0, 0))
fill(22.6, 24.3, (HX, HY - 0.5, 1.2), 30, (0.55, 0.75, 1.0))
put(milo, 24.3, OFF, (0, 0, 0))
# ===== F1 24.3-26.1 and tonight, they found your door =====
YX = 0; YDX = YX + 1.6
SPOTS_F = [(YDX, 3.75), (YDX - 2.3, 2.5), (YDX + 2.2, 2.3), (YDX - 4.3, 0.9), (YDX + 4.0, 0.7)]
for p, (x, y) in zip(TH, SPOTS_F): stand(p, 24.3, (x, y, 0), math.pi)
fill(24.3, 26.1, (YDX, 0.5, 2.8), 140, (0.75, 0.8, 1.0))
# ===== F2 26.1-28.2 silence. three knocks on your door =====
knock_arm(thA, [26.4, 26.9, 27.4], part="armL", up=-70, down=-90, rest=0)
fill(26.1, 28.2, (YDX + 1.8, 3.0, 2.6), 30, (0.8, 0.85, 1.0))
# ===== F3 28.2-32 "Don't knock back." it turns to you =====
pose(thA, "head", 28.2, 0); turn_head(thA, 28.28, 28.42, (0, 0, 0), (0, 0, -130))
fill(28.2, DUR + 1, (YDX + 1.3, 2.7, 2.6), 30, (0.8, 0.85, 1.0))

HZ = 2.36
SHOTS = {
    "A1": (0.0, 1.9, [(0, (PX + 4, PY + 5.15, 2.0), (PX + 4, PY + 5.8, -0.2)), (1.9, (PX + 4, PY + 5.3, 1.65), (PX + 4, PY + 5.8, -0.2))], 32),
    "A2": (1.9, 3.87, [(1.9, (PX + 14, PY + 1, 4.2), (PX - 10, PY - 5, 0.8)), (3.87, (PX + 13, PY + 0.5, 4.0), (PX - 10, PY - 5, 0.8))], 24),
    "B1": (3.87, 6.25, [(3.87, (GX + 3.6, GY - 1.6, 1.35), (GX, GY + 0.2, 0.75)), (6.25, (GX + 3.0, GY - 1.3, 1.3), (GX, GY + 0.2, 0.75))], 30),
    "B2": (6.25, 8.55, [(6.25, (GX, GY - 0.55, 2.6), (GX, GY + 0.3, -0.2)), (8.55, (GX, GY - 0.3, 2.0), (GX, GY + 0.3, -0.2))], 30),
    "C1": (8.55, 10.45, [(8.55, (RX - 3.6, RY - 1.6, 1.35), (RX, RY + 0.2, 0.75)), (10.45, (RX - 3.0, RY - 1.3, 1.3), (RX, RY + 0.2, 0.75))], 30),
    "C2": (10.45, 12.45, [(10.45, (RX, RY - 4.5, 6.8), (RX, RY - 0.5, 0)), (12.45, (RX, RY - 4.2, 8.0), (RX, RY - 0.5, 0))], 24),
    "D1": (12.45, 14.85, [(12.45, (76.5, -3.0, 1.9), (78.8, 3.2, 1.3)), (14.85, (75.5, -2.6, 1.85), (77.2, 3.2, 1.3))], 28),
    "D2": (14.85, 16.4, [(14.85, (60.0, 2.0, 1.2), (DX, 4.2, 1.6)), (16.4, (58.5, 2.2, 1.25), (DX, 4.2, 1.6))], 28),
    "D3": (16.4, 17.9, [(16.4, (DX + 2.1, 2.2, 2.2), (DX, 4.2, 2.1)), (17.9, (DX + 1.7, 2.5, 2.25), (DX, 4.0, 2.2))], 30),
    "E1": (17.9, 19.9, [(17.9, (84.5, 9.2, 0.7), (77.5, 11.8, 1.7)), (19.9, (84.0, 9.4, 0.75), (79.0, 11.6, 1.7))], 28),
    "E2": (19.9, 21.1, [(19.9, (MX, MY - 2.4, 1.35), (MX, MY, 1.55)), (21.1, (MX, MY - 1.9, 1.4), (MX, MY, 1.55))], 38),
    "E3": (21.1, 22.6, [(21.1, (MX, MY - 6.0, 7.0), (MX, MY - 1.2, 0)), (22.6, (MX, MY - 5.6, 6.4), (MX, MY - 1.2, 0))], 26),
    "E4": (22.6, 24.3, [(22.6, (HX + 2.4, HY - 4.4, 1.5), (HX, HY + 0.6, 0.5)), (24.3, (HX + 2.1, HY - 4.0, 1.45), (HX, HY + 0.6, 0.6))], 28),
    "F1": (24.3, 26.1, [(24.3, (YDX - 0.6, -5.0, 1.7), (YDX, 5.0, 2.2)), (26.1, (YDX - 0.4, -4.2, 1.75), (YDX, 5.0, 2.2))], 28),
    "F2": (26.1, 28.2, [(26.1, (YDX + 3.0, 3.7, 2.1), (YDX, 4.4, 1.9)), (28.2, (YDX + 2.7, 3.75, 2.1), (YDX, 4.4, 1.9))], 26),
    "F3": (28.2, DUR, [(28.2, (YDX + 1.6, 2.4, 2.45), (YDX, 3.75, HZ)), (DUR, (YDX + 1.1, 2.85, 2.42), (YDX, 3.75, HZ))], 34),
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
