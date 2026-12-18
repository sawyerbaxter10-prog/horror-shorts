"""Snowy blocky town, 'midnight snowplow' episode. Global timeline (frame = t*30+1)."""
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
# ================= EPISODE: NEVER LOOK AT THE MIDNIGHT SNOWPLOW DRIVER =================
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

def show(name, t, on):
    vis([o for o in bpy.data.objects if o.name.startswith(name + "_") and o.type == "MESH"], t, on)

def turn_head(p, t0, t1, a, b):
    f0, f1 = F(t0), F(t1)
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0); e = u * u * (3 - 2 * u)
        key(p["head"], "rotation_euler", f, tuple(math.radians(a[i] + (b[i] - a[i]) * e) for i in range(3)))

# ---------- the plow truck (local forward = -y; world heading +x with rz = pi/2) ----------
ORANGE = mat("plowO", (0.85, 0.32, 0.02), rough=0.45)
YEL = mat("blade", (0.9, 0.7, 0.05), rough=0.4)
DARK = mat("cabin", (0.03, 0.03, 0.035))
TR = empty("truck", (0, 0, -60))
box("truck_chassis", (0, 0.6, 0.9), (2.6, 7.2, 0.5), DARK, TR)
for wx in (-1.45, 1.45):
    for wy in (-1.8, 2.6):
        box(f"truck_wh{wx}{wy}", (wx, wy, 0.6), (0.5, 1.2, 1.2), C["black"], TR)
box("truck_hood", (0, -2.45, 1.45), (2.6, 1.7, 0.9), ORANGE, TR)
box("truck_grille", (0, -3.31, 1.3), (1.6, 0.04, 0.6), DARK, TR)
box("truck_floor", (0, -0.75, 1.2), (3.0, 1.9, 0.12), DARK, TR)
box("truck_back", (0, 0.2, 2.15), (3.0, 0.15, 1.9), ORANGE, TR)
box("truck_roof", (0, -0.7, 3.15), (3.1, 2.0, 0.15), ORANGE, TR)
for sx in (-1.5, 1.5):
    box(f"truck_pf{sx}", (sx, -1.6, 2.4), (0.14, 0.14, 1.5), ORANGE, TR)
    box(f"truck_pb{sx}", (sx, 0.1, 2.4), (0.14, 0.14, 1.5), ORANGE, TR)
box("truck_sideL", (-1.5, -0.75, 1.55), (0.12, 1.75, 0.7), ORANGE, TR)
box("truck_dash", (0, -1.5, 1.85), (2.9, 0.35, 0.2), DARK, TR)
box("truck_wheel", (-0.75, -1.25, 2.05), (0.6, 0.08, 0.6), C["black"], TR, rot=(math.radians(-30), 0, 0))
DP = empty("truck_dp", (1.5, -1.6, 1.2), TR)  # driver-side door hinge (world north side)
box("truck_door", (0, 0.82, 0.38), (0.1, 1.64, 0.76), ORANGE, DP)
box("truck_body", (0, 2.6, 2.0), (2.9, 3.4, 1.7), ORANGE, TR)
box("truck_bodysnow", (0, 2.6, 2.9), (2.95, 3.45, 0.12), C["snow"], TR)
blade = box("truck_blade", (0, -4.1, 0.6), (4.4, 0.3, 1.1), YEL, TR, rot=(0, 0, 0.28))
box("truck_bladesnow", (0.3, -4.7, 0.35), (3.6, 0.9, 0.7), C["snow"], TR, rot=(0, 0, 0.28))
BEAC = mat("beacon", (1, 0.45, 0.02), emit=40)
box("truck_beacon", (0, -0.6, 3.35), (0.55, 0.55, 0.3), BEAC, TR)
SPOTS = []
HL = mat("headl", (1, 0.95, 0.8), emit=60)
for hx in (-0.9, 0.9):
    box(f"truck_hl{hx}", (hx, -3.32, 1.6), (0.5, 0.06, 0.32), HL, TR)
    sl = bpy.data.lights.new("hlS", "SPOT"); sl.energy = 1500; sl.spot_size = math.radians(70); sl.color = (1, 0.93, 0.8); sl.use_shadow = False
    so = bpy.data.objects.new("hlS", sl); S.collection.objects.link(so); so.parent = TR; so.location = (hx, -3.4, 1.6); so.rotation_euler = (math.radians(-95), 0, 0); SPOTS.append(sl)
bl = bpy.data.lights.new("beaconL", "POINT"); bl.color = (1, 0.45, 0.05); bl.use_shadow = False; bl.shadow_soft_size = 0.2
blo = bpy.data.objects.new("beaconL", bl); S.collection.objects.link(blo); blo.parent = TR; blo.location = (0, -0.6, 3.8)
for f in range(1, F(DUR) + 2, 2):
    t = (f - 1) / FPS; bl.energy = 600 * max(0, math.sin(2 * math.pi * 1.6 * t)) ** 2 + 30; bl.keyframe_insert("energy", frame=f)
dl = bpy.data.lights.new("dashL", "POINT"); dl.color = (0.6, 0.85, 1.0); dl.energy = 45; dl.use_shadow = False; dl.shadow_soft_size = 0.3
dlo = bpy.data.objects.new("dashL", dl); S.collection.objects.link(dlo); dlo.parent = TR; dlo.location = (0, -2.0, 2.4)

Y0 = -1.4
def truck(t, x, x1=None, t1=None):
    TR.rotation_euler = (0, 0, math.pi / 2)
    if x1 is None:
        TR.location = (x, Y0, 0); TR.keyframe_insert("location", frame=F(t)); TR.keyframe_insert("rotation_euler", frame=F(t)); return
    f0, f1 = F(t), F(t1)
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        TR.location = (x + (x1 - x) * u, Y0, 0); TR.keyframe_insert("location", frame=f); TR.keyframe_insert("rotation_euler", frame=f)
def door(t, opn):
    key(DP, "rotation_euler", F(t), (0, 0, math.radians(75) if opn else 0))
door(0, False)

def seat(p, t, lx, s=0.8):
    p["root"].parent = TR
    put(p, t, (lx, -0.62, 0.62), (0, 0, 0)); p["root"].scale = (s, s, s)
    pose(p, "legL", t, -90); pose(p, "legR", t, -90); pose(p, "armL", t, -55); pose(p, "armR", t, -55); pose(p, "head", t, 0)

# ---------- people ----------
PALE = mat("pale", (0.72, 0.72, 0.7), rough=0.9)
RED = mat("redeye", (1, 0.05, 0.02), emit=6, ecol=(1, 0.05, 0.02))
COAT = mat("tcoat", (0.03, 0.03, 0.035))
def driver(name):
    p = char(name, COAT, COAT, head=PALE)
    for sx in (-0.15, 0.15):
        box(f"{name}_eye{sx}", (sx, -0.335, 0.42), (0.15, 0.03, 0.17), C["black"], p["head"])
        box(f"{name}_pup{sx}", (sx, -0.352, 0.42), (0.05, 0.02, 0.05), RED, p["head"])
    box(f"{name}_mouth", (0, -0.335, 0.14), (0.26, 0.03, 0.06), C["black"], p["head"])
    box(f"{name}_cap", (0, 0, 0.74), (0.74, 0.7, 0.18), mat("capd", (0.06, 0.06, 0.07)), p["head"])
    box(f"{name}_brim", (0, -0.45, 0.68), (0.74, 0.3, 0.05), mat("capd", (0.06, 0.06, 0.07)), p["head"])
    for side in ("L", "R"): bpy.data.objects[f"{name}_hand{side}"].data.materials[0] = PALE
    return p
def hollow(name, shirt, pants, hairm, bun=False):
    p = char(name, shirt, pants, head=PALE)
    for sx in (-0.15, 0.15): box(f"{name}_eye{sx}", (sx, -0.335, 0.42), (0.15, 0.03, 0.17), C["black"], p["head"])
    box(f"{name}_mouth", (0, -0.335, 0.2), (0.2, 0.03, 0.04), C["black"], p["head"])
    hair(p, name, hairm, bun=bun); return p

drvC = driver("drvC"); drvS = driver("drvS")
DSH, DPA = mat("daleS", (0.15, 0.3, 0.6)), mat("daleP", (0.12, 0.12, 0.16))
BROWN = mat("brown", (0.18, 0.09, 0.03)); GRAY = mat("gray", (0.5, 0.5, 0.52))
dale = char("dale", DSH, DPA); face(dale, "dale"); hair(dale, "dale", BROWN)
daleC = hollow("daleC", DSH, DPA, BROWN)
RSH = mat("ruthS", (0.55, 0.12, 0.35))
ruth = char("ruth", RSH, mat("ruthP", (0.08, 0.08, 0.12))); face(ruth, "ruth"); hair(ruth, "ruth", GRAY, bun=True)
box("ruth_coat", (0, 0, 0.8), (1.1, 0.6, 0.7), RSH, ruth["root"])
ruthC = hollow("ruthC", RSH, mat("ruthP", (0.08, 0.08, 0.12)), GRAY, bun=True)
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
PEOPLE = [drvS, dale, ruth, pa, pb, milo]
for p in PEOPLE: put(p, 0.0, OFF, (0, 0, 0))
CAB = [drvC, daleC, ruthC]
for p in CAB: seat(p, 0.0, -0.75)
for nm in ("daleC", "ruthC"): show(nm, 0, False)
show("drvC", 0, True)

YX, DL, RT, PK, ML = 0, -24, -12, 12, 36

# Dale's window: fake facade with a hole + blinds, warm room glow behind
WX = DL - 1.6
bpy.data.objects[f"hN{DL}_w1"].hide_render = True
WALLD = bpy.data.objects[f"hN{DL}"].data.materials[0]
box("dw_low", (WX, 4.25, 0.9), (2.6, 0.12, 1.8), WALLD); box("dw_top", (WX, 4.25, 3.6), (2.6, 0.12, 1.2), WALLD)
box("dw_l", (WX - 1.1, 4.25, 2.4), (0.4, 0.12, 1.2), WALLD); box("dw_r", (WX + 1.1, 4.25, 2.4), (0.4, 0.12, 1.2), WALLD)
box("dw_back", (WX, 4.98, 2.4), (1.8, 0.02, 1.6), mat("roomglow", (1, 0.5, 0.15), emit=1.2))
for z in (1.88, 2.02, 2.16, 2.66, 2.8, 2.94):
    box(f"dw_slat{z}", (WX, 4.3, z), (1.8, 0.05, 0.08), mat("slat", (0.75, 0.7, 0.6)))
rl = bpy.data.lights.new("roomL", "POINT"); rl.energy = 25; rl.color = (1, 0.6, 0.3); rl.use_shadow = False
rlo = bpy.data.objects.new("roomL", rl); S.collection.objects.link(rlo); rlo.location = (WX, 4.7, 3.0)

# A1 0-1.9 HOOK: driver close-up in the cab, red pinpoint eyes, beacon flashing (truck idling outside your house)
truck(0.0, YX - 1)
fill(0, 1.9, (YX + 3.6, Y0 - 1.6, 3.0), 50, (0.7, 0.8, 1.0))
# A2 1.9-3.85 the plow rolls down the street
truck(1.9, -34, -21, 3.85)
fill(1.9, 3.85, (-24, -5.0, 4.0), 120, (0.8, 0.85, 1.0))
# B1 3.85-5.9 Dale peeks through his blinds; headlights wash over the house
stand(dale, 3.85, (WX, 4.72, 0), 0)
truck(3.85, DL - 9)
hl = fill(3.85, 5.9, (WX - 3, 1.0, 2.0), 0, (1, 0.93, 0.8))
setE(hl, [(3.85, 30), (4.6, 160), (5.9, 160)])
fill(3.85, 5.9, (WX + 0.6, 2.4, 2.6), 25, (1, 0.45, 0.1))
put(dale, 5.9, OFF, (0, 0, 0))
# B2 5.9-8.5 By morning, Dale is driving the plow
show("drvC", 5.9, False); show("daleC", 5.9, True)
truck(5.9, 20, 21.5, 8.5)
fill(5.9, 8.5, (24.6, Y0 - 2.6, 3.2), 45, (0.75, 0.85, 1.0))
# C1 8.5-10.9 Ruth tries not to look... then glances
truck(8.5, -80)
stand(ruth, 8.5, (RT - 1.0, 3.0, 0), math.pi / 2)
pose(ruth, "head", 8.5, 0, 0, 70); turn_head(ruth, 9.55, 9.75, (0, 0, 70), (12, 0, -75))
hc = fill(8.5, 10.9, (RT - 1.0, -2.0, 1.8), 0, (1, 0.93, 0.8)); setE(hc, [(8.5, 20), (9.5, 30), (9.6, 220), (10.9, 220)])
fill(8.5, 10.9, (RT + 2.0, 0.5, 3.0), 30, (0.8, 0.85, 1.0))
put(ruth, 10.9, OFF, (0, 0, 0))
# C2 10.9-13.0 now there are two in the cab
seat(ruthC, 10.9, 0.75); show("ruthC", 10.9, True)
truck(10.9, 8)
fill(10.9, 13.0, (13.0, Y0, 3.4), 60, (0.75, 0.85, 1.0))
# D1 13.0-14.7 the Parkers never looked: eyes down, facing their house, plow passing behind
show("daleC", 13.0, False); show("ruthC", 13.0, False); show("drvC", 13.0, True)
stand(pa, 13.0, (PK + 0.6, 1.3, 0), math.pi); stand(pb, 13.0, (PK + 2.6, 1.3, 0), math.pi)
pose(pa, "head", 13.0, 28, 0, 0); pose(pb, "head", 13.0, 28, 0, 0)
truck(13.0, PK - 9, PK + 5, 14.7)
fill(13.0, 17.95, (PK + 1.6, 4.0, 3.0), 45, (1, 0.85, 0.7))
# D2 14.7-16.2 the plow stopped. door open. cab empty.
truck(14.7, PK + 1); door(14.7, True); show("drvC", 14.7, False)
fill(14.7, 16.2, (PK + 1.7, -0.5, 3.0), 40, (1, 0.6, 0.2))
# D3 16.2-17.95 the driver is standing right behind them
stand(drvS, 16.2, (PK + 1.6, 0.2, 0), math.pi); drvS["root"].scale = (1.12, 1.12, 1.12)
pose(drvS, "head", 16.2, 22, 0, 0)
fill(16.2, 17.95, (PK + 1.6, 2.8, 3.3), 40, (0.8, 0.85, 1.0))
put(pa, 17.95, OFF, (0, 0, 0)); put(pb, 17.95, OFF, (0, 0, 0)); put(drvS, 17.95, OFF, (0, 0, 0))
door(17.95, False); show("drvC", 17.95, True)
# E1 17.95-19.7 Milo stands in the middle of the road, plow coming at him
stand(milo, 17.95, (ML + 2, -2.4, 0), -math.pi / 2)
truck(17.95, ML - 24, ML - 9, 19.7)
fill(17.95, 19.7, (ML + 4, -4.5, 3.5), 40, (0.75, 0.8, 1.0))
# E2 19.7-21.5 Milo close-up, staring into the headlights
truck(19.7, ML - 9)
fill(19.7, 21.5, (ML - 2.5, -3.5, 3.0), 12, (1, 0.93, 0.8))
for sl in SPOTS: setE(sl, [(0, 1500), (19.7, 450), (21.5, 1500)])
# E3 21.5-24.4 the driver looks away first
fill(21.5, 24.4, (ML - 2.5, Y0 - 1.8, 3.0), 45, (0.7, 0.8, 1.0))
turn_head(drvC, 23.05, 23.35, (0, 0, 0), (8, 0, -70))
put(milo, 24.4, OFF, (0, 0, 0))
# F1 24.4-27.2 your house: the plow idles outside, driver looking up at your window
truck(24.4, YX - 1)
pose(drvC, "head", 24.4, -22, 0, 65)
fill(24.4, 27.2, (YX + 2.0, 1.5, 3.5), 40, (0.75, 0.8, 1.0))
# F2 27.2-32 back on the driver; he snaps to face you (loops into A1)
fill(27.2, DUR + 1, (YX + 3.6, Y0 - 1.6, 3.0), 50, (0.7, 0.8, 1.0))
turn_head(drvC, 27.34, 27.5, (-22, 0, 65), (0, 0, 0))

HX = YX - 1 + 0.7; HY = Y0 - 0.75; HZ = 2.5  # driver head when truck at YX-1
SHOTS = {
    "A1": (0.0, 1.9, [(0, (HX + 3.9, HY, 2.75), (HX, HY, 2.5)), (1.9, (HX + 3.5, HY, 2.72), (HX, HY, 2.5))], 40),
    "A2": (1.9, 3.85, [(1.9, (-15, -6.6, 1.3), (-27, -1.0, 2.0)), (3.85, (-15.5, -6.4, 1.4), (-22, -1.0, 2.0))], 24),
    "B1": (3.85, 5.9, [(3.85, (WX + 0.8, -1.4, 2.3), (WX, 4.6, 2.42)), (5.9, (WX + 0.3, 1.0, 2.38), (WX, 4.6, 2.42))], 34),
    "B2": (5.9, 8.5, [(5.9, (24.8, Y0 - 3.4, 3.0), (20.7, HY, 2.45)), (8.5, (25.4, Y0 - 2.8, 2.9), (22.2, HY, 2.45))], 36),
    "C1": (8.5, 10.9, [(8.5, (RT + 1.2, -1.0, 2.3), (RT - 1.0, 3.0, 2.3)), (10.9, (RT + 0.8, 0.0, 2.35), (RT - 1.0, 3.0, 2.35))], 36),
    "C2": (10.9, 13.0, [(10.9, (8 + 6.0, Y0, 2.95), (8.7, Y0, 2.4)), (13.0, (8 + 5.3, Y0, 2.9), (8.7, Y0, 2.4))], 34),
    "D1": (13.0, 14.7, [(13.0, (PK + 1.6, 4.6, 3.3), (PK + 1.6, -1.5, 1.4)), (14.7, (PK + 1.6, 4.4, 3.2), (PK + 1.6, -1.5, 1.4))], 22),
    "D2": (14.7, 16.2, [(14.7, (PK + 0.4, 4.6, 3.0), (PK + 1.9, -1.4, 1.9)), (16.2, (PK + 0.6, 4.3, 2.9), (PK + 1.9, -1.4, 1.9))], 24),
    "D3": (16.2, 17.95, [(16.2, (PK + 1.6, 4.6, 2.9), (PK + 1.6, 0.4, 2.3)), (17.95, (PK + 1.6, 4.3, 2.8), (PK + 1.6, 0.4, 2.4))], 24),
    "E1": (17.95, 19.7, [(17.95, (ML + 6.0, -4.4, 1.3), (ML - 10, -1.4, 1.8)), (19.7, (ML + 5.4, -4.2, 1.35), (ML - 8, -1.4, 1.8))], 24),
    "E2": (19.7, 21.5, [(19.7, (ML - 1.6, -2.5, 2.45), (ML + 2, -2.4, 2.4)), (21.5, (ML - 1.0, -2.5, 2.45), (ML + 2, -2.4, 2.4))], 36),
    "E3": (21.5, 24.4, [(21.5, (ML - 9 + 4.4, HY - 1.3, 2.8), (ML - 9 + 0.7, HY, 2.5)), (24.4, (ML - 9 + 4.0, HY - 1.0, 2.78), (ML - 9 + 0.7, HY, 2.5))], 40),
    "F1": (24.4, 27.2, [(24.4, (YX + 0.4, 4.3, 3.8), (YX - 0.5, Y0, 1.6)), (27.2, (YX + 0.3, 4.1, 3.7), (YX - 0.5, Y0, 1.8))], 30),
    "F2": (27.2, DUR, [(27.2, (HX + 3.3, HY, 2.7), (HX, HY, 2.5)), (DUR, (HX + 3.9, HY, 2.75), (HX, HY, 2.5))], 40),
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
