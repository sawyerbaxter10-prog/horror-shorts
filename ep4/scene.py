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

def setE(o, pairs, attr="energy"):
    for t, e in pairs:
        setattr(o, attr, e); o.keyframe_insert(attr, frame=F(t))
# ================= EPISODE: CAROLERS =================
C["pale"] = mat("pale", (0.62, 0.62, 0.6), rough=0.9)
C["coat"] = mat("ccoat", (0.03, 0.03, 0.04))
C["scarf"] = mat("scarf", (0.45, 0.02, 0.03))
C["scarf2"] = mat("scarf2", (0.03, 0.2, 0.08))
C["book"] = mat("book", (0.75, 0.7, 0.6))
C["wax"] = mat("wax", (0.9, 0.85, 0.7))
C["flame"] = mat("flame", (1, 0.6, 0.2), emit=60)
C["brick"] = mat("brick", (0.25, 0.08, 0.05))
C["soot"] = mat("soot", (0.01, 0.01, 0.01))
C["slat"] = mat("slat", (0.7, 0.68, 0.62))
MOUTHS = []; CANDLES = []
def caroler(name, scarf, hat="top", scale=1.0, head=None, hairm=None):
    p = char(name, C["coat"], C["coat"], head=head or C["pale"])
    p["root"].scale = (scale,) * 3
    box(name + "_skirt", (0, 0, 0.7), (1.12, 0.62, 0.85), C["coat"], p["root"])
    box(name + "_scarf", (0, -0.02, 1.98), (1.06, 0.58, 0.18), scarf, p["root"])
    box(name + "_scarft", (0.25, -0.3, 1.6), (0.22, 0.06, 0.6), scarf, p["root"])
    for sx in (-0.15, 0.15):
        box(f"{name}_eye{sx}", (sx, -0.335, 0.45), (0.09, 0.03, 0.09), C["black"], p["head"])
    m = box(name + "_mouth", (0, -0.34, 0.2), (0.16, 0.03, 0.2), C["black"], p["head"]); MOUTHS.append((m, name))
    if hairm: hair(p, name, hairm)
    elif hat == "top":
        box(name + "_brim", (0, 0, 0.72), (0.95, 0.9, 0.06), C["black"], p["head"])
        box(name + "_tophat", (0, 0, 1.0), (0.62, 0.6, 0.55), C["black"], p["head"])
    else:
        box(name + "_bonnet", (0, 0.06, 0.62), (0.82, 0.74, 0.5), scarf, p["head"])
    # arms forward holding candle (R) and book (L)
    cd = box(name + "_candle", (0, -0.12, -1.25), (0.14, 0.14, 0.4), C["wax"], p["armR"])
    fl = box(name + "_flame", (0, -0.12, -1.0), (0.08, 0.08, 0.14), C["flame"], p["armR"])
    L = bpy.data.lights.new(name + "_cl", "POINT"); L.energy = 14; L.color = (1, 0.6, 0.25); L.shadow_soft_size = 0.2; L.use_shadow = False; L.volume_factor = 0
    lo = bpy.data.objects.new(name + "_cl", L); S.collection.objects.link(lo); lo.parent = p["armR"]; lo.location = (0, -0.3, -0.85)
    CANDLES.append(L)
    box(name + "_book", (0, -0.15, -1.15), (0.5, 0.1, 0.38), C["book"], p["armL"])
    for k, a in (("armR", -62), ("armL", -55)): pose(p, k, 0, a)
    return p

CR = [caroler("cA", C["scarf"], "top", 1.08), caroler("cB", C["scarf2"], "bonnet", 0.94),
      caroler("cC", C["scarf"], "bonnet", 1.0), caroler("cD", C["scarf2"], "top", 0.98)]
GRAY = mat("gray", (0.3, 0.3, 0.32))
haleC = caroler("haleC", C["scarf"], scale=1.0, hairm=GRAY)

def mouths(t, on, who=None):
    objs = [m for m, n in MOUTHS if (who is None or n in who)]
    vis(objs, t, on)
def sing(t0, t1, who=None):
    for m, n in MOUTHS:
        if who and n not in who: continue
        t = t0; ph = hash(n) % 5 * 0.05; k = 0
        while t < t1:
            m.scale = (1, 1, 1.0 if k % 2 == 0 else 0.45); m.keyframe_insert("scale", frame=F(t)); t += 0.28 + ph; k += 1
def arc(t, cx, cy, rz, members, spread=1.25, prev=None):
    n = len(members)
    fx, fy = -math.sin(rz) * -1, -math.cos(rz)  # facing vector of rz: (sin rz, -cos rz)
    fx, fy = math.sin(rz), -math.cos(rz)
    px, py = -fy, fx
    for i, p in enumerate(members):
        o = (i - (n - 1) / 2) * spread; back = -abs(o) * 0.35
        loc = (cx + px * o + fx * back, cy + py * o + fy * back, 0)
        appear(p, t, loc, rz + random.uniform(-0.12, 0.12))
def hide(members, t):
    for p in members: appear(p, t, OFF, 0)
def heads(members, t, rx=0, rz=0, jitter=0):
    for p in members: pose(p, "head", t, rx + random.uniform(-jitter, jitter), random.uniform(-jitter, jitter), rz)

# people
hale = char("hale", mat("haleS", (0.08, 0.18, 0.45)), mat("haleP", (0.35, 0.3, 0.2))); face(hale, "hale"); hair(hale, "hale", GRAY)
ortiz = char("ortiz", mat("orS", (0.35, 0.08, 0.38)), mat("orP", (0.06, 0.06, 0.1))); face(ortiz, "ortiz"); hair(ortiz, "ortiz", mat("dark", (0.03, 0.02, 0.02)), bun=True)
box("ortiz_robe", (0, 0, 0.75), (1.1, 0.6, 0.6), mat("robe", (0.55, 0.5, 0.6)), ortiz["root"])
ray = char("ray", mat("rayS", (0.12, 0.25, 0.12)), mat("rayP", (0.2, 0.15, 0.1))); face(ray, "ray", mouth=False)
box("ray_beard", (0, -0.35, 0.18), (0.6, 0.06, 0.32), mat("white", (0.85, 0.85, 0.85)), ray["head"])
box("ray_hat", (0, 0, 0.78), (0.76, 0.72, 0.3), mat("orangehat", (0.8, 0.3, 0.02)), ray["head"])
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
for p in CR + [haleC, hale, ortiz, ray, milo]: appear(p, 0.0, OFF, 0)

# Ortiz house own window materials
for wn in ("hN0_w1", "hN0_w2"):
    o = bpy.data.objects[wn]; mm = mat("ow_" + wn, (1, 0.45, 0.12), emit=1.3, ecol=(1, 0.42, 0.1)); o.data.materials[0] = mm
for wn in ("hN-24_w1", "hN36_w1", "hN12_w1"):
    bpy.data.objects[wn].data.materials[0] = C["win"]
mouths(0, True); sing(0, 6.9); sing(7.41, 12.35); sing(12.35, 15.11, ["cExtra"]); sing(20.46, 32.5)
mouths(0, False, ["haleC"])

# A1 0-2.2 carolers walk down the street
for i, p in enumerate(CR):
    walk(p, 0, 2.2, (-16 - i * 1.6, -1.2 + (i % 2) * 0.9, 0), (-12.5 - i * 1.6, -1.2 + (i % 2) * 0.9, 0), math.pi / 2, step=0.4)
    appear(p, 0.0, (-16 - i * 1.6, -1.2 + (i % 2) * 0.9, 0), math.pi / 2)
# A2 2.2-4.66 at Hale's door; B1 Hale opens 4.66-7.41
HD = -22.4
arc(2.2, HD, 2.0, math.pi, CR)
for p in CR:
    for k in ("legL", "legR"): pose(p, k, 2.2, 0)
    for k, a in (("armR", -62), ("armL", -55)): pose(p, k, 2.2, a)
heads(CR, 2.2, rx=-8, jitter=6)
door_open(HOUSES["hN-24"]["door"], 0, False, 0.01)
door_open(HOUSES["hN-24"]["door"], 5.2, True, 0.7, ang=100)
appear(hale, 5.3, (HD, 4.55, 0), math.pi * 0)
pose(hale, "armL", 5.2, 0); pose(hale, "armL", 5.5, -40, 0, 20); pose(hale, "armL", 6.4, -20)
mouths(6.9, False); heads(CR, 6.8, rx=-8, jitter=6); heads(CR, 6.95, rx=4, rz=0)
for i, p in enumerate(CR): pose(p, "head", 6.95, 6, 14 if i % 2 else -14, 0)
hide([hale], 7.41)
# B2 7.41-9.98 next night: one more caroler (Hale) at another door, facing camera
mouths(7.41, True); mouths(7.41, False, ["haleC"])
B2 = [CR[0], CR[1], haleC, CR[2], CR[3]]
arc(7.41, 13.6, 0.3, math.pi, B2, spread=1.15)
heads(B2, 7.41, rx=-6, jitter=5); pose(haleC, "head", 7.41, 0); pose(haleC, "head", 8.85, 0); pose(haleC, "head", 9.0, 8, 22, 0)
# C1 9.98-12.35 Ortiz house, lights go off one by one
hide([haleC], 9.98)
arc(9.98, 1.6, 1.9, math.pi, CR); heads(CR, 9.98, rx=-10, jitter=6)
for wn, tt in (("hN0_w2", 10.55), ("hN0_w1", 11.05)):
    es = bpy.data.objects[wn].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    es.default_value = 1.3; es.keyframe_insert("default_value", frame=F(tt) - 1); es.default_value = 0; es.keyframe_insert("default_value", frame=F(tt))
pl = HOUSES["hN0"]["light"]; setE(pl, [(0, 35), (11.5, 35), (11.55, 0)])
lb = bpy.data.objects["hN0_plb"]; vis([lb], 11.55, False); vis([lb], 12.35, True)
hide(CR, 12.35)

# ---------- interior room (RX) ----------
RX = 400
iw = mat("inwall", (0.2, 0.17, 0.15)); fl2 = mat("floor2", (0.14, 0.08, 0.04), rough=0.5)
for n, loc, sz in [("r_wt", (RX, 5, 3.4), (12, 0.2, 1.6)), ("r_wb", (RX, 5, 0.55), (12, 0.2, 1.1)),
                   ("r_wl", (RX - 3.8, 5, 2), (5.6, 0.2, 4)), ("r_wr", (RX + 3.8, 5, 2), (5.6, 0.2, 4))]:
    box(n, loc, sz, iw)
box("r_floor", (RX, 0, 0), (12, 14, 0.1), fl2); box("r_ceil", (RX, 0, 4.2), (12, 14, 0.2), iw)
box("r_wsl", (RX - 3, 0, 2), (0.2, 14, 4), iw); box("r_wsr", (RX + 4.5, 0, 2), (0.2, 14, 4), iw)
box("r_wback", (RX, -3.5, 2), (12, 0.2, 4), iw)
box("r_sill", (RX, 4.75, 1.12), (2.2, 0.5, 0.08), mat("wframe", (0.6, 0.6, 0.62)))
box("r_ground", (RX, 30, -0.1), (60, 50, 0.2), C["snow"])
for i in range(-2, 3): tree(f"r_tr{i}", RX + i * 9 + 3, 26, 1.0)
house("r_hx", RX + 14, 30, 1, 2, lit=True); house("r_hy", RX - 14, 30, 1, 4, lit=False)
streetlight("r_sl", RX + 6, 18, 1)
inl = bpy.data.lights.new("r_amb", "POINT"); inl.energy = 25; inl.color = (0.5, 0.6, 1); inl.use_shadow = False
ilo = bpy.data.objects.new("r_amb", inl); S.collection.objects.link(ilo); ilo.location = (RX + 0.5, 1.0, 3.5)
# fireplace on left wall
for n, loc, sz, m in [("fp_back", (RX - 2.85, 1.5, 1.0), (0.1, 2.4, 2.0), C["soot"]), ("fp_l", (RX - 2.6, 0.55, 0.6), (0.6, 0.5, 1.2), C["brick"]),
                      ("fp_r", (RX - 2.6, 2.45, 0.6), (0.6, 0.5, 1.2), C["brick"]), ("fp_top", (RX - 2.6, 1.5, 1.7), (0.6, 2.4, 1.0), C["brick"]),
                      ("fp_mantel", (RX - 2.4, 1.5, 2.25), (0.9, 2.8, 0.12), C["wood"]), ("fp_ash", (RX - 2.6, 1.5, 0.06), (0.5, 1.4, 0.08), C["soot"])]:
    box(n, loc, sz, m)
for i, sx in enumerate((-0.8, 0, 0.8)):  # stockings
    box(f"fp_st{i}", (RX - 1.98, 1.5 + sx, 1.95), (0.06, 0.25, 0.45), C["scarf"] if i != 1 else C["scarf2"])
ch_head = empty("chH", (RX - 2.6, 1.5, 2.6))
box("chH_h", (0, 0, 0), (0.62, 0.62, 0.62), C["pale"], ch_head)
for sx in (-0.14, 0.14): box(f"chH_e{sx}", (0.315, sx, 0.08), (0.03, 0.09, 0.09), C["black"], ch_head)
chm = box("chH_m", (0.315, 0, -0.12), (0.03, 0.15, 0.2), C["black"], ch_head); MOUTHS.append((chm, "cExtra"))
box("chH_hat", (0, 0, 0.45), (0.56, 0.56, 0.4), C["black"], ch_head)
box("chH_c", (0.12, 0.25, -0.5), (0.12, 0.12, 0.35), C["wax"], ch_head); box("chH_f", (0.12, 0.25, -0.27), (0.07, 0.07, 0.12), C["flame"], ch_head)
fpl = bpy.data.lights.new("fpL", "POINT"); fpl.energy = 0; fpl.color = (1, 0.55, 0.2); fpl.use_shadow = False
fpo = bpy.data.objects.new("fpL", fpl); S.collection.objects.link(fpo); fpo.location = (RX - 2.2, 1.5, 0.6)
key(ch_head, "location", F(12.35), (RX - 2.6, 1.5, 2.6)); key(ch_head, "location", F(13.2), (RX - 2.6, 1.5, 2.6)); key(ch_head, "location", F(13.6), (RX - 2.6, 1.5, 0.85))
key(ch_head, "location", F(15.1), (RX - 2.6, 1.5, 0.8))
setE(fpl, [(0, 0), (13.15, 0), (13.3, 40), (15.1, 30)])
# C2 Ortiz watches fireplace
appear(ortiz, 12.35, (RX + 0.4, 2.9, 0.05), -math.pi / 2)
pose(ortiz, "head", 12.35, 0); pose(ortiz, "head", 13.3, 0); pose(ortiz, "head", 13.45, 10, 0, 0)
pose(ortiz, "armL", 13.3, 0); pose(ortiz, "armL", 13.5, -60, 0, -20); pose(ortiz, "armR", 13.3, 0); pose(ortiz, "armR", 13.5, -60, 0, 20)
move(ortiz, 13.4, 14.2, (RX + 0.4, 2.9, 0.05), (RX + 1.0, 3.1, 0.05), -math.pi / 2)
hide([ortiz], 15.11)
# blinds
SL = []
for i in range(12):
    s = box(f"bl{i}", (RX, 4.82, 1.18 + i * 0.12), (2.3, 0.1, 0.035), C["slat"]); s.rotation_euler.x = math.radians(78); SL.append(s)
vis(SL, 0, False); vis(SL, 15.11, True); vis(SL, 20.46, False)
for i in (5, 6):
    s = SL[i]; z0 = s.location.z
    key(s, "location", F(15.8), (RX, 4.82, z0)); key(s, "location", F(16.1), (RX, 4.78, z0 - 0.09 * (i - 4)))
# D1 15.11-17.27 Ray peeks; carolers outside facing window
appear(ray, 15.11, (RX - 0.55, 3.85, 0.05), math.pi)
pose(ray, "armR", 15.11, 0); pose(ray, "armR", 15.7, -125, 0, 10); pose(ray, "head", 15.11, 0); pose(ray, "head", 16.1, 6)
hide([ray], 17.27)
arc(15.11, RX, 8.0, 0, CR, spread=1.3); heads(CR, 15.11, rx=6, jitter=3)
mouths(15.11, False)
# D2 17.27-20.46 close faces, no mouths, heads tilt together
heads(CR, 17.27, rx=4, jitter=2); heads(CR, 19.2, rx=4, jitter=2)
for p in CR: pose(p, "head", 19.45, 4, 0, 0); pose(p, "head", 19.55, 6, -24, 0)
for L in CANDLES: setE(L, [(0, 14), (15.0, 14), (15.11, 30), (17.27, 14), (18.1, 14), (18.15, 45), (18.5, 14)])
# E1 20.46-23.83 Milo opens his door
MD = 37.6
arc(20.46, MD, 1.6, math.pi, CR); heads(CR, 20.46, rx=-8, jitter=5); mouths(20.46, True)
door_open(HOUSES["hN36"]["door"], 0, False, 0.01); door_open(HOUSES["hN36"]["door"], 21.1, True, 0.5, ang=100)
appear(milo, 21.15, (MD, 4.75, 0), 0)
walk(milo, 21.6, 22.6, (MD, 4.75, 0), (MD, 3.45, 0), 0, step=0.33)
# E2 23.83-27.44 Milo conducts
arc(23.83, MD, 0.6, math.pi, CR, spread=1.1)
for t, r, l in [(23.9, -40, -40), (24.3, -150, -150), (24.7, -120, -165), (25.1, -165, -120), (25.5, -120, -165), (25.9, -170, -170), (27.4, -170, -170)]:
    pose(milo, "armR", t, r, 0, 15); pose(milo, "armL", t, l, 0, -15)
pose(milo, "head", 23.83, 0); pose(milo, "head", 25.8, 0); pose(milo, "head", 25.95, 12, 0, 0)
eyes(25.95, True)
heads(CR, 23.83, rx=-12, jitter=4); heads(CR, 25.9, rx=-12, jitter=4); heads(CR, 26.0, rx=-20)
hide(CR + [milo], 27.44)
# F1 27.44-29.65 through your window: they walk up the yard, Milo leading
FPL = [(RX - 2.2, 21.5), (RX - 0.8, 22.2), (RX + 0.8, 22.0), (RX + 2.2, 21.4)]
for p, (x, y) in zip(CR, FPL):
    appear(p, 27.44, (x, y, 0), 0); walk(p, 27.44, 29.6, (x, y, 0), (x * 0.4 + RX * 0.6, y - 10.5, 0), 0, step=0.42)
appear(milo, 27.44, (RX, 19.5, 0), 0); walk(milo, 27.44, 29.6, (RX, 19.5, 0), (RX, 9.5, 0), 0, step=0.4)
for k in ("armL", "armR"): pose(milo, k, 27.44, 0)
# F2 29.65-32.9 at your window
arc(29.65, RX, 8.0, 0, CR, spread=1.25); heads(CR, 29.65, rx=4, jitter=3)
for p in CR:
    for k in ("legL", "legR"): pose(p, k, 29.65, 0)
    for k, a in (("armR", -62), ("armL", -55)): pose(p, k, 29.65, a)
appear(milo, 29.65, (RX, 5.9, 0), 0); stand(milo, 29.65) if 'stand' in dir() else None
for k in ("armL", "armR", "legL", "legR"): pose(milo, k, 29.65, 0)
pose(milo, "head", 29.65, 0); pose(milo, "head", 31.6, 0); pose(milo, "head", 31.72, 8, 0, 14)
eyes(27.44, False); eyes(31.7, True)
for m, n in MOUTHS:
    if n.startswith("c") and n != "cExtra":
        key(m, "scale", F(31.6), (1, 1, 0.5)); key(m, "scale", F(31.72), (1.3, 1, 1.6))
for L in CANDLES: setE(L, [(31.65, 14), (31.72, 60), (32.9, 40)])

for ch in CR + [haleC, hale, ortiz, ray, milo]:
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
    "A1": (0.0, 2.2, [(0, (-2, -12, 7.5), (-16, 0, 1.5)), (2.2, (-4, -10.5, 6.5), (-15, 0, 1.5))], 22),
    "A2": (2.2, 4.66, [(2.2, (HD + 2.5, -4.5, 1.6), (HD, 4, 2.2)), (4.66, (HD + 1.9, -3.2, 1.7), (HD, 4, 2.2))], 24),
    "B1": (4.66, 7.41, [(4.66, (HD + 4.2, 4.2, 2.6), (HD - 1.2, 3.5, 1.7)), (7.41, (HD + 3.6, 4.1, 2.5), (HD - 1.2, 3.5, 1.8))], 24),
    "B2": (7.41, 9.98, [(7.41, (13.6, 4.5, 2.5), (13.6, 0.5, 2.0)), (9.98, (13.6, 3.9, 2.45), (13.6, 0.8, 2.25))], 26),
    "C1": (9.98, 12.35, [(9.98, (-4.5, -7.5, 3.2), (0.6, 4.5, 2.4)), (12.35, (-3.6, -6.4, 3.0), (0.6, 4.5, 2.5))], 24),
    "C2": (12.35, 15.11, [(12.35, (RX + 2.6, -1.6, 1.9), (RX - 2.6, 1.5, 0.9)), (15.11, (RX + 1.7, -0.6, 1.5), (RX - 2.6, 1.5, 0.8))], 24),
    "D1": (15.11, 17.27, [(15.11, (RX + 1.9, 0.2, 2.3), (RX - 0.1, 10, 2.0)), (17.27, (RX + 1.6, 0.8, 2.25), (RX - 0.1, 10, 2.05))], 26),
    "D2": (17.27, 20.46, [(17.27, (RX + 0.4, 5.0, 2.45), (RX, 8.0, 2.35)), (20.46, (RX + 0.3, 5.6, 2.42), (RX, 8.0, 2.35))], 28),
    "E1": (20.46, 23.83, [(20.46, (MD + 4.4, 0.2, 2.3), (MD - 0.6, 4.0, 1.8)), (23.83, (MD + 3.8, 0.6, 2.25), (MD - 0.6, 4.0, 1.9))], 24),
    "E2": (23.83, 27.44, [(23.83, (MD + 3.4, 1.0, 2.5), (MD - 0.3, 3.3, 2.5)), (27.44, (MD + 2.8, 1.5, 2.5), (MD - 0.3, 3.3, 2.6))], 24),
    "F1": (27.44, 29.65, [(27.44, (RX + 0.4, 2.7, 1.9), (RX, 14, 1.5)), (29.65, (RX + 0.3, 3.1, 1.9), (RX, 12, 1.6))], 24),
    "F2": (29.65, 32.9, [(29.65, (RX + 0.1, 2.2, 2.0), (RX, 8, 2.2)), (32.9, (RX + 0.05, 3.5, 2.15), (RX, 8, 2.35))], 26),
}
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
