"""Snowy blocky town, 'footprints' episode. Global timeline (frame = t*30+1)."""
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

C["head"] = mat("headlamp", (1, 0.95, 0.8), emit=30)
C["tail"] = mat("taillamp", (1, 0.05, 0.02), emit=8)
C["puff"] = mat("puff", (0.5, 0.52, 0.56), emit=0.25, ecol=(0.6, 0.62, 0.7), rough=1)
C["seat"] = mat("seat", (0.06, 0.06, 0.07))
C["tire"] = mat("tire", (0.015, 0.015, 0.015))
CARCOL = [(0.35, 0.04, 0.04), (0.06, 0.12, 0.3), (0.12, 0.2, 0.12), (0.25, 0.25, 0.27), (0.05, 0.05, 0.06), (0.3, 0.22, 0.08)]
CARS = {}

def car(name, cx, cy, rot=0.0, ci=0, running=(0, 34), radio=False):
    """boxy toy SUV. local: nose +y, driver at -x. seat top z=1.55"""
    body = mat(f"carbody{ci}", CARCOL[ci % 6], rough=0.35)
    r = empty(name, (cx, cy, 0)); r.rotation_euler.z = rot
    box(name + "_body", (0, 0, 0.85), (3.6, 5.6, 1.0), body, r)
    box(name + "_bumf", (0, 2.83, 0.5), (3.4, 0.1, 0.3), C["post"], r)
    box(name + "_bumr", (0, -2.83, 0.5), (3.4, 0.1, 0.3), C["post"], r)
    for sx in (-1, 1):
        for sy in (-1.8, 1.8):
            box(f"{name}_wh{sx}{sy}", (sx * 1.75, sy, 0.42), (0.35, 1.0, 0.84), C["tire"], r)
        box(f"{name}_pil{sx}a", (sx * 1.72, 1.15, 2.37), (0.16, 0.16, 2.05), body, r)
        box(f"{name}_pil{sx}b", (sx * 1.72, -1.95, 2.37), (0.16, 0.16, 2.05), body, r)
        box(f"{name}_hl{sx}", (sx * 1.25, 2.81, 0.95), (0.7, 0.06, 0.35), C["head"], r)
        box(f"{name}_tl{sx}", (sx * 1.35, -2.81, 1.0), (0.5, 0.06, 0.35), C["tail"], r)
    box(name + "_roof", (0, -0.4, 3.45), (3.6, 3.3, 0.16), body, r)
    box(name + "_roofsnow", (0, -0.4, 3.56), (3.5, 3.2, 0.08), C["snow"], r)
    box(name + "_hoodsnow", (0, 2.0, 1.37), (3.3, 1.4, 0.05), C["snow"], r)
    box(name + "_dash", (0, 1.05, 1.62), (3.3, 0.3, 0.55), C["seat"], r)
    box(name + "_wheel", (-0.85, 0.72, 2.0), (0.6, 0.08, 0.6), C["black"], r)
    box(name + "_col", (-0.85, 0.85, 1.8), (0.12, 0.3, 0.12), C["black"], r)
    for sx in (-0.85, 0.85):
        box(f"{name}_seat{sx}", (sx, -0.55, 1.4), (1.25, 1.2, 0.3), C["seat"], r)
        box(f"{name}_sback{sx}", (sx, -1.2, 2.2), (1.25, 0.25, 1.4), C["seat"], r)
    box(name + "_rseat", (0, -1.75, 1.4), (3.2, 0.4, 0.3), C["seat"], r)
    # driver door, hinge at front
    dp = empty(name + "_dp", (-1.83, 0.35, 0.85), r)
    box(name + "_door", (0, -1.15, 0), (0.1, 2.3, 0.98), body, dp)
    pins = [box(f"{name}_pin{i}", (sx * 1.8, -1.6, 1.42), (0.07, 0.07, 0.16), C["brass"], r) for i, sx in enumerate((-1, 1))]
    # cabin light
    cl = bpy.data.lights.new(name + "_cab", "POINT"); cl.energy = 6; cl.color = (0.6, 0.7, 1); cl.shadow_soft_size = 0.3; cl.use_shadow = False; cl.volume_factor = 0
    co = bpy.data.objects.new(name + "_cab", cl); S.collection.objects.link(co); co.parent = r; co.location = (0, -0.2, 3.1)
    # headlight beam
    sp = bpy.data.lights.new(name + "_spot", "SPOT"); sp.spot_size = math.radians(70); sp.spot_blend = 0.6
    sp.color = (1, 0.93, 0.78); sp.use_shadow = False; sp.volume_factor = 0.4
    so = bpy.data.objects.new(name + "_spot", sp); S.collection.objects.link(so); so.parent = r
    so.location = (0, 2.95, 0.95); so.rotation_euler = (math.radians(80), 0, 0)
    t0, t1 = running
    hl = [o for o in bpy.data.objects if o.name.startswith(name + "_hl") or o.name.startswith(name + "_tl")]
    sp.energy = 0; sp.keyframe_insert("energy", frame=1)
    vis(hl, 0, t0 <= 0)
    if t0 > 0: vis(hl, t0, True)
    sp.energy = 0; sp.keyframe_insert("energy", frame=max(1, F(t0) - 1)); sp.energy = 2200; sp.keyframe_insert("energy", frame=F(t0))
    # exhaust: puffs from tailpipe, start when running
    box(name + "_pipe", (1.0, -2.9, 0.38), (0.18, 0.2, 0.18), C["post"], r)
    for k in range(5):
        pf = box(f"{name}_pf{k}", (1.0, -3.0, 0.4), (0.3, 0.3, 0.3), C["puff"], r)
        pf.scale = (0, 0, 0); pf.keyframe_insert("scale", frame=1)
        t = max(t0, 0) + k * 0.26
        while t < t1:
            dr = random.uniform(-0.3, 0.3)
            pf.location = (1.0, -3.0, 0.4); pf.scale = (0.4, 0.4, 0.4)
            pf.keyframe_insert("location", frame=F(t)); pf.keyframe_insert("scale", frame=F(t))
            pf.location = (1.0 + dr, -4.3, 1.5 + random.uniform(0, 0.5)); pf.scale = (1.9, 1.9, 1.9)
            pf.keyframe_insert("location", frame=F(t + 1.25) - 1); pf.keyframe_insert("scale", frame=F(t + 1.25) - 1)
            pf.scale = (0, 0, 0); pf.keyframe_insert("scale", frame=F(t + 1.25))
            t += 1.3
    rad = None
    if radio:
        rad = mat(name + "_radio", (1, 0.15, 0.05), emit=2, ecol=(1, 0.15, 0.05))
        box(name + "_rad", (0, 0.88, 1.75), (0.6, 0.05, 0.22), rad, r)
    CARS[name] = dict(r=r, door=dp, pins=pins, cab=cl, spot=sp, cx=cx, cy=cy, rot=rot, rad=rad)
    return CARS[name]

def seat_loc(c, side=-1):
    """world loc of seated char root: side -1 driver"""
    cs, sn = math.cos(c["rot"]), math.sin(c["rot"]); lx, ly = side * 0.85, -0.5
    return (c["cx"] + cs * lx - sn * ly, c["cy"] + sn * lx + cs * ly, 0.55)

def sit(p, t, c, side=-1, prev=None):
    appear(p, t, seat_loc(c, side), c["rot"] + math.pi, prev=prev)
    for k in ("legL", "legR"): pose(p, k, t, -90)
    for k in ("armL", "armR"): pose(p, k, t, -75)
def stand(p, t):
    for k in ("legL", "legR", "armL", "armR"): pose(p, k, t, 0)

def door_swing(c, t0, opn, dur=0.4):
    a, b = (0, -70) if opn else (-70, 0)
    key(c["door"], "rotation_euler", F(t0), (0, 0, math.radians(a))); key(c["door"], "rotation_euler", F2(t0, dur), (0, 0, math.radians(b)))

def setE(light_or_none, pairs, attr="energy"):
    for t, e in pairs:
        setattr(light_or_none, attr, e); light_or_none.keyframe_insert(attr, frame=F(t))

# ---------- characters ----------
dale = char("dale", mat("daleS", (0.08, 0.18, 0.45)), mat("daleP", (0.35, 0.3, 0.2)))
face(dale, "dale"); hair(dale, "dale", mat("gray", (0.5, 0.5, 0.5)))
kim = char("kim", mat("kimS", (0.35, 0.08, 0.38)), mat("kimP", (0.06, 0.06, 0.1)))
face(kim, "kim"); hair(kim, "kim", mat("dark", (0.03, 0.02, 0.02)), bun=True)
box("kim_robe", (0, 0, 0.75), (1.1, 0.6, 0.6), mat("robe", (0.55, 0.5, 0.6)), kim["root"])
keys = empty("keys", (0, -0.1, -1.15), kim["armR"])
box("keys_a", (0, 0, 0), (0.12, 0.05, 0.22), C["brass"], keys); box("keys_b", (0.1, 0, -0.08), (0.1, 0.05, 0.2), mat("keyg", (0.6, 0.6, 0.65), rough=0.2), keys)
GUSC = mat("gusS", (0.12, 0.25, 0.12)); HAT = mat("orangehat", (0.8, 0.3, 0.02))
gus = char("gus", GUSC, mat("gusP", (0.2, 0.15, 0.1)))
face(gus, "gus", mouth=False)
box("gus_beard", (0, -0.35, 0.18), (0.6, 0.06, 0.32), mat("white", (0.85, 0.85, 0.85)), gus["head"])
box("gus_hat", (0, 0, 0.78), (0.76, 0.72, 0.3), HAT, gus["head"])
dbl = char("dbl", GUSC, mat("dblP", (0.02, 0.02, 0.02)), head=C["black"])
box("dbl_hat", (0, 0, 0.78), (0.76, 0.72, 0.3), HAT, dbl["head"])
box("dbl_coat", (0, 0, 0.85), (1.1, 0.6, 0.7), GUSC, dbl["root"])
# Milo (recurring): yellow raincoat, red beanie, black face, glowing eyes
MS = mat("miloS", (0.85, 0.65, 0.02), rough=0.25)
milo = char("milo", MS, mat("miloP", (0.04, 0.04, 0.05)), head=C["black"])
face(milo, "milo", eye=C["eye"], mouth=False)
box("milo_beanie", (0, 0, 0.78), (0.76, 0.72, 0.3), mat("red", (0.6, 0.02, 0.02)), milo["head"])
box("milo_hood", (0, 0.32, 0.35), (0.86, 0.3, 0.8), MS, milo["head"])
box("milo_coat", (0, 0, 0.8), (1.12, 0.62, 0.75), MS, milo["root"])
meyes = [o for o in bpy.data.objects if o.name.startswith("milo_eye")]
mL = bpy.data.lights.new("miloEyeL", "POINT"); mL.energy = 0; mL.volume_factor = 0; mL.color = (1, 0.95, 0.8); mL.shadow_soft_size = 0.05; mL.use_shadow = False
mlo = bpy.data.objects.new("miloEyeL", mL); S.collection.objects.link(mlo); mlo.parent = milo["head"]; mlo.location = (0, -0.6, 0.42)
def eyes(t, on):
    vis(meyes, t, on); mL.energy = 9 if on else 0; mL.keyframe_insert("energy", frame=F(t))
eyes(0, False)

# ---------- cars ----------
cDale = car("cDale", -1.6, 2.0, 0, 0, running=(0, 34), radio=True)
cKim = car("cKim", 10.4, 2.0, 0, 3, running=(0, 34))
cGus = car("cGus", 22.4, 2.6, math.pi, 2, running=(0, 34))
cMilo = car("cMilo", -13.6, 2.0, 0, 5, running=(24.95, 34))
cYou = car("cYou", 34.4, 2.0, 0, 1, running=(0, 34))
for c in (cDale, cKim, cGus, cYou): door_swing(c, 0, False, 0.01)

# ================= STORY =================
# B1 5.36-8.65 Dale gets in, doors lock
door_swing(cDale, 0, True, 0.01)
appear(dale, 5.36, (-4.9, -0.8, 0), math.radians(152))
walk(dale, 5.36, 6.45, (-4.9, -0.8, 0), (-3.9, 1.1, 0), math.radians(152), step=0.3)
sit(dale, 6.55, cDale, prev=(-3.9, 1.1, 0))
door_swing(cDale, 6.65, False, 0.3)
for pn in cDale["pins"]:
    key(pn, "location", F(7.95), (pn.location.x, -1.6, 1.42)); key(pn, "location", F(8.0), (pn.location.x, -1.6, 1.3))
setE(cDale["spot"], [(7.9, 2200), (8.0, 9000), (8.15, 0), (8.3, 9000), (8.45, 2200)])
pose(dale, "head", 6.55, 0); pose(dale, "head", 8.0, 0); pose(dale, "head", 8.2, 0, 0, 40)
# B2 8.65-11.4 interior, radio says his name
pose(dale, "head", 8.65, 0, 0, 10); pose(dale, "head", 9.6, 0, 0, 0); pose(dale, "head", 10.4, 0, 0, -45)
rb = cDale["rad"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for t, e in [(0, 2), (9.3, 2), (9.4, 8), (9.5, 1), (9.7, 9), (9.8, 2), (10.5, 2), (10.6, 40), (11.4, 40)]:
    rb.default_value = e; rb.keyframe_insert("default_value", frame=F(t))
setE(cDale["cab"], [(0, 6), (10.5, 6), (10.6, 60)])
cDale["cab"].color = (0.6, 0.7, 1); cDale["cab"].keyframe_insert("color", frame=F(10.5))
cDale["cab"].color = (1, 0.1, 0.05); cDale["cab"].keyframe_insert("color", frame=F(10.6))
appear(dale, 11.4, OFF, 0, prev=seat_loc(cDale))

# C1 11.4-14.24 Kim pulls the keys; it keeps running
KX, KY = cKim["cx"] - 2.6, 3.2
appear(kim, 11.4, (KX, KY, 0), math.radians(90))
pose(kim, "armR", 11.4, -60, 0, 0); pose(kim, "armR", 11.9, -60); pose(kim, "armR", 12.3, -110, 0, 0); pose(kim, "armR", 14.2, -110)
pose(kim, "head", 11.4, 10); pose(kim, "head", 12.5, -10, 0, -20); pose(kim, "head", 13.3, 5, 0, 0)
move(kim, 12.6, 14.2, (KX, KY, 0), (KX - 0.8, KY - 0.4, 0), math.radians(90))
setE(cKim["spot"], [(13.0, 2200), (13.1, 5000), (13.3, 2200)])
appear(kim, 14.24, OFF, 0, prev=(KX - 0.8, KY - 0.4, 0))

# C2 14.24-16.88 bedroom, headlights aimed at it (set at RX)
RX = 400
iw = mat("inwall", (0.2, 0.17, 0.15)); fl2 = mat("floor2", (0.14, 0.08, 0.04), rough=0.5)
for n, loc, sz in [("r_wt", (RX, 5, 3.4), (12, 0.2, 1.6)), ("r_wb", (RX, 5, 0.55), (12, 0.2, 1.1)),
                   ("r_wl", (RX - 3.8, 5, 2), (5.6, 0.2, 4)), ("r_wr", (RX + 3.8, 5, 2), (5.6, 0.2, 4))]:
    box(n, loc, sz, iw)
box("r_floor", (RX, 0, 0), (12, 14, 0.1), fl2); box("r_ceil", (RX, 0, 4.2), (12, 14, 0.2), iw)
box("r_wsl", (RX - 3, 0, 2), (0.2, 14, 4), iw); box("r_wsr", (RX + 4.5, 0, 2), (0.2, 14, 4), iw)
box("r_sill", (RX, 4.75, 1.12), (2.2, 0.5, 0.08), mat("wframe", (0.6, 0.6, 0.62)))
box("r_bed", (RX - 1.9, 0.5, 0.5), (2.2, 3.6, 0.9), mat("sheet", (0.4, 0.42, 0.5)))
box("r_blank", (RX - 1.9, 0.0, 0.98), (2.3, 2.6, 0.12), mat("bedred", (0.3, 0.05, 0.05)))
box("r_ground", (RX, 30, -0.1), (60, 50, 0.2), C["snow"])
for i in range(-2, 3):
    tree(f"r_tr{i}", RX + i * 9 + 3, 24, 1.0)
cBed = car("cBed", RX, 12.0, math.pi, 3, running=(0, 34))
cBed["spot"].spot_size = math.radians(40)
cBed["r"].location.z = 0.75; bpy.data.objects["r_ground"].location.z = 0.6
setE(cBed["spot"], [(14.0, 4000), (15.85, 4000), (15.95, 30000), (16.9, 30000)])
appear(kim, 14.24, (RX + 0.95, 3.6, 0.05), math.pi, prev=OFF)
pose(kim, "armR", 14.24, 0); pose(kim, "head", 14.24, 0)
pose(kim, "armL", 14.24, 0); pose(kim, "armL", 15.95, 0); pose(kim, "armL", 16.15, -100, 0, -20)
move(kim, 15.95, 16.5, (RX + 0.95, 3.6, 0.05), (RX + 0.95, 2.9, 0.05), math.pi)
appear(kim, 16.88, OFF, 0, prev=(RX + 0.95, 2.9, 0.05))

# D1 16.88-19.06 Gus looks through the windshield (Gus car faces street)
walk(gus, 16.88, 18.1, (25.6, -2.6, 0), (23.35, -1.0, 0), math.radians(-125), step=0.35)
appear(gus, 16.88, (25.6, -2.6, 0), math.radians(-125))
move(gus, 18.1, 18.5, (23.35, -1.0, 0), (23.35, -1.0, 0), math.radians(-125), math.radians(-180))
pose(gus, "head", 16.88, 0); pose(gus, "head", 18.2, 0); pose(gus, "head", 18.7, 22)
pose(gus, "armR", 18.2, 0); pose(gus, "armR", 18.7, -100, 0, 20)
appear(gus, 19.06, OFF, 0, prev=(23.35, -1.0, 0))
# D2 19.06-22.27 somebody in the driver's seat, wearing his coat
sit(dbl, 19.06, cGus, prev=OFF)
pose(dbl, "head", 19.06, 40); pose(dbl, "head", 21.35, 40); pose(dbl, "head", 21.45, -5, 0, 12); pose(dbl, "head", 22.2, -8, 0, 15)
setE(cGus["cab"], [(19.0, 3), (20.2, 3), (20.25, 0), (20.4, 3), (21.35, 3), (21.45, 25)])
appear(dbl, 22.27, OFF, 0, prev=seat_loc(cGus))

# E1 22.27-25.31 Milo gets into a car and starts it
MX0 = cMilo["cx"]
appear(milo, 22.27, (MX0 - 5.2, -1.8, 0), math.radians(143))
walk(milo, 22.27, 23.75, (MX0 - 5.2, -1.8, 0), (MX0 - 2.9, 1.3, 0), math.radians(143), step=0.35)
move(milo, 23.75, 23.9, (MX0 - 2.9, 1.3, 0), (MX0 - 2.9, 1.3, 0), math.radians(143), math.radians(90))
pose(milo, "armR", 23.85, 0); pose(milo, "armR", 24.05, -70)
door_swing(cMilo, 0, False, 0.01); door_swing(cMilo, 24.0, True, 0.35)
sit(milo, 24.45, cMilo, prev=(MX0 - 2.9, 1.3, 0))
door_swing(cMilo, 24.55, False, 0.3)
pose(milo, "head", 24.45, 0)
# E2 25.31-28.66 inside: eyes ignite
pose(milo, "head", 25.31, 0); pose(milo, "head", 27.3, 0); pose(milo, "head", 27.45, 5, 0, -70); pose(milo, "head", 28.6, 8, 0, -72)
eyes(27.45, True); eyes(28.66, False)
setE(cMilo["cab"], [(25.0, 6), (27.4, 6), (27.45, 0)])
# F1 28.66-30.61 your driveway: your car is running, dark shape inside
sit(milo, 28.66, cYou, prev=seat_loc(cMilo))
pose(milo, "head", 28.66, 0, 0, 0)
setE(cYou["cab"], [(0, 0), (30.6, 0), (30.61, 5)])
# F2 30.61-33.2 inside your car: empty front seat; head turns all the way round
pose(milo, "armL", 30.61, -75); pose(milo, "armL", 31.2, -75); pose(milo, "armL", 31.5, -40, 0, -60); pose(milo, "armL", 31.75, -55, 0, -60); pose(milo, "armL", 32.0, -40, 0, -60)
pose(milo, "head", 30.61, 0); pose(milo, "head", 31.3, 0, 0, -40); pose(milo, "head", 32.3, 0, 0, -40); pose(milo, "head", 32.45, 0, 0, -178)
eyes(32.4, True)
setE(cYou["cab"], [(32.4, 5), (32.45, 0)])

for ch in (dale, kim, gus, dbl, milo):
    ad = ch["root"].animation_data
    if ad and ad.action:
        try: fcs = ad.action.fcurves
        except AttributeError: fcs = [fc for l in ad.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
        for fc in fcs:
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

SHOTS = {
    "A1": (0.0, 2.6, [(0, (-14, -9, 7), (2, 4, 1.5)), (2.6, (-8, -8, 5.8), (2, 4, 1.5))], 22),
    "A2": (2.6, 5.36, [(2.6, (-8.8, -1.4, 2.6), (-1.6, 2.0, 1.6)), (5.36, (-7.8, -0.6, 2.5), (-1.6, 2.0, 1.8))], 24),
    "B1": (5.36, 8.65, [(5.36, (-7.5, -3.5, 3.0), (-2.6, 1.2, 1.9)), (8.65, (-6.8, -2.6, 2.8), (-2.6, 1.4, 2.1))], 24),
    "B2": (8.65, 11.4, [(8.65, (-0.45, 1.75, 2.95), (-2.3, 1.85, 2.35)), (11.4, (-0.6, 1.95, 2.85), (-2.1, 2.2, 2.1))], 20),
    "C1": (11.4, 14.24, [(11.4, (6.8, -3.4, 2.4), (8.8, 2.8, 1.8)), (14.24, (7.2, -2.4, 2.4), (8.8, 2.8, 2.0))], 24),
    "C2": (14.24, 16.88, [(14.24, (RX - 0.7, -2.6, 2.1), (RX, 8, 1.2)), (16.88, (RX - 0.55, -1.6, 2.1), (RX, 8, 1.3))], 22),
    "D1": (16.88, 19.06, [(16.88, (25.5, -5.5, 3.0), (23.2, 2.6, 2.0)), (19.06, (24.6, -4.2, 2.8), (23.2, 2.6, 2.2))], 24),
    "D2": (19.06, 22.27, [(19.06, (23.4, -0.4, 2.7), (23.25, 3.1, 2.6)), (22.27, (23.3, 0.2, 2.75), (23.25, 3.1, 2.75))], 26),
    "E1": (22.27, 25.31, [(22.27, (-21.5, -4.5, 3.2), (-15.5, 1.2, 1.8)), (25.31, (-20.5, -3.5, 3.0), (-14.5, 1.2, 1.9))], 24),
    "E2": (25.31, 28.66, [(25.31, (-12.45, 1.75, 2.95), (-14.3, 1.85, 2.4)), (28.66, (-12.6, 1.95, 2.9), (-14.2, 1.7, 2.6))], 20),
    "F1": (28.66, 30.61, [(28.66, (39.5, 4.4, 3.4), (34.2, 1.0, 1.8)), (30.61, (38.8, 4.0, 3.2), (34.2, 1.0, 1.9))], 26),
    "F2": (30.61, 33.2, [(30.61, (35.1, -0.7, 3.15), (34.0, 2.6, 2.5)), (33.2, (35.0, -0.4, 3.1), (33.7, 1.6, 2.85))], 24),
}

def setup(shot, w, h, spp):
    t0, t1, keys, lens = SHOTS[shot]
    S.camera = cam("cam_" + shot, keys, lens)
    for o in bpy.data.objects:
        if o.name.startswith("slS-9_"): o.hide_render = (shot == "A1")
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
