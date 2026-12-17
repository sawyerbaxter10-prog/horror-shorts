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
# ================= EPISODE: SNOW ANGELS YOU DIDN'T MAKE =================
DUR = 32.0
IMPR = mat("imprint", (0.07, 0.09, 0.19), rough=0.95)

def angel(name, x, y, rz=0.0, s=1.0, z=0.014):
    """flat snow-angel imprint; origin at the feet, head toward local +y"""
    rects = [((0, 2.45), 0.8, 0.78, 0), ((0, 1.5), 1.1, 1.15, 0), ((0, 0.9), 0.75, 0.5, 0)]
    for a in range(-26, 27, 9):  # legs fan
        r = math.radians(a); rects.append(((math.sin(r) * 0.55, 0.95 - math.cos(r) * 0.55), 0.5, 1.15, a))
    for sd in (-1, 1):  # wings fan
        for a in range(-10, 95, 12):
            r = math.radians(a); cx = sd * (0.55 + math.cos(r) * 0.6); cy = 1.95 + math.sin(r) * 0.6
            rects.append(((cx, cy), 1.25, 0.5, sd * a))
    me = bpy.data.meshes.new(name); V = []; Fc = []
    for (cx, cy), w, h, a in rects:
        r = math.radians(a); c, sn = math.cos(r), math.sin(r); i = len(V)
        for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
            V.append(((cx + c * dx - sn * dy) * s, (cy + sn * dx + c * dy) * s, z + 0.0004 * (i % 7)))
        Fc.append((i, i + 1, i + 2, i + 3))
    me.from_pydata(V, [], Fc); me.update(); me.materials.append(IMPR)
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    o.location = (x, y, 0); o.rotation_euler.z = rz
    return o

AX = 2.2; AY = 1.1  # yard angel offset from house x, feet y
ANG = {}
for x in NX:
    ANG[x] = angel(f"ang{x}", x + AX, AY); vis([ANG[x]], 0, True)
for x in NX:  # south yards (head toward south houses)
    angel(f"angS{x}", x + 6 + 2.2, -6.6, rz=math.pi)
ang_hank2 = angel("angHank2", -24 + 5.0, AY + 0.1, rz=0.12)
ang_door = angel("angDoor", -12 + 1.6, 4.75, rz=math.pi)  # head at Ruth's doorstep
vis([ang_hank2, ang_door], 0, False)

def fill(t0, t1, loc, e=60, col=(0.75, 0.8, 1.0)):
    L = bpy.data.lights.new("fill", "POINT"); L.color = col; L.use_shadow = False; L.shadow_soft_size = 1.0
    o = bpy.data.objects.new("fill", L); S.collection.objects.link(o); o.location = loc
    setE(L, [(0, 0), (t0, e), (t1, 0)] if t0 > 0 else [(0, e), (t1, 0)])
    return L

def put(p, t, loc, rot):
    r = p["root"]; r.location = loc; r.rotation_euler = rot
    r.keyframe_insert("location", frame=F(t)); r.keyframe_insert("rotation_euler", frame=F(t))

def hide(members, t):
    for p in members: put(p, t, OFF, (0, 0, 0))

def stand(p, t, loc, rz):
    put(p, t, loc, (0, 0, rz))
    for k in ("armL", "armR", "legL", "legR", "head"): pose(p, k, t, 0)

def lie(p, t, x, y, rz=0.0):
    """lying face-up, feet at (x,y), head toward +y (rotated by rz)"""
    put(p, t, (x, y, 0.3), (-math.pi / 2, 0, rz))
    for k in ("armL", "armR", "legL", "legR", "head"): pose(p, k, t, 0)

def flap(p, t0, t1, per=0.9, arm=(8, 150), leg=(0, 26), ph=0.0):
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; u = 0.5 - 0.5 * math.cos(2 * math.pi * (t - t0) / per + ph)
        a = math.radians(arm[0] + (arm[1] - arm[0]) * u); l = math.radians(leg[0] + (leg[1] - leg[0]) * u)
        key(p["armL"], "rotation_euler", f, (0, a, 0)); key(p["armR"], "rotation_euler", f, (0, -a, 0))
        key(p["legL"], "rotation_euler", f, (0, l, 0)); key(p["legR"], "rotation_euler", f, (0, -l, 0))

def mouth_talk(name, t0, t1):
    m = bpy.data.objects[name + "_mouth"]; t = t0; k = 0
    while t < t1:
        m.scale = (1, 1, 1.0 if k % 2 else 3.5); m.keyframe_insert("scale", frame=F(t)); t += 0.13; k += 1
    m.scale = (1, 1, 1); m.keyframe_insert("scale", frame=F(t1))

# ---------- people ----------
hank = char("hank", mat("hankS", (0.65, 0.25, 0.05)), mat("hankP", (0.12, 0.16, 0.35))); face(hank, "hank"); hair(hank, "hank", mat("brown", (0.18, 0.09, 0.03)))
CAP = mat("cap", (0.05, 0.25, 0.6))
box("hank_cap", (0, -0.06, 0.76), (0.76, 0.8, 0.2), CAP, hank["head"])
cap = box("lostcap", (0, 0, -50), (0.76, 0.8, 0.2), CAP)
ruth = char("ruth", mat("ruthS", (0.2, 0.45, 0.45)), mat("ruthP", (0.08, 0.08, 0.12))); face(ruth, "ruth"); hair(ruth, "ruth", mat("gray", (0.5, 0.5, 0.52)), bun=True)
box("ruth_coat", (0, 0, 0.8), (1.1, 0.6, 0.7), mat("ruthS", (0.2, 0.45, 0.45)), ruth["root"])
broom = box("broom_h", (0, -0.55, -1.15), (0.08, 1.4, 0.08), C["wood"], ruth["armR"]); broom.rotation_euler.x = math.radians(-35)
box("broom_b", (0, -0.62, 0.0), (0.5, 0.18, 0.12), mat("straw", (0.7, 0.55, 0.2)), broom)
pa = char("pa", mat("paS", (0.35, 0.05, 0.08)), mat("paP", (0.2, 0.2, 0.22))); face(pa, "pa"); hair(pa, "pa", mat("dark", (0.03, 0.02, 0.02)))
pb = char("pb", mat("pbS", (0.15, 0.4, 0.15)), mat("pbP", (0.1, 0.1, 0.14))); face(pb, "pb"); hair(pb, "pb", mat("blond", (0.6, 0.45, 0.15)), bun=True)
PALE = mat("pale", (0.7, 0.7, 0.68), rough=0.9)
thing = char("thing", mat("tcoat", (0.02, 0.02, 0.025)), mat("tcoat", (0.02, 0.02, 0.025)), head=PALE)
for sx in (-0.15, 0.15): box(f"thing_eye{sx}", (sx, -0.335, 0.42), (0.13, 0.03, 0.17), C["black"], thing["head"])
box("thing_mouth", (0, -0.335, 0.14), (0.3, 0.03, 0.16), C["black"], thing["head"])
for side in ("L", "R"): bpy.data.objects[f"thing_hand{side}"].data.materials[0] = PALE
# Milo (recurring): yellow raincoat w/ hood, red beanie, solid black face, two glowing white eyes, dark pants
MS = mat("miloS", (0.9, 0.7, 0.03), rough=0.25)
milo = char("milo", MS, mat("miloP", (0.04, 0.04, 0.05)), head=C["black"])
face(milo, "milo", eye=C["eye"], mouth=False)
box("milo_beanie", (0, 0, 0.78), (0.76, 0.72, 0.3), mat("red", (0.65, 0.02, 0.02)), milo["head"])
box("milo_hood", (0, 0.32, 0.35), (0.86, 0.3, 0.8), MS, milo["head"])
box("milo_coat", (0, 0, 0.8), (1.12, 0.62, 0.75), MS, milo["root"])
meyes = [o for o in bpy.data.objects if o.name.startswith("milo_eye")]
mL = bpy.data.lights.new("miloEyeL", "POINT"); mL.energy = 0; mL.color = (1, 0.95, 0.8); mL.shadow_soft_size = 0.05; mL.use_shadow = False
mlo = bpy.data.objects.new("miloEyeL", mL); S.collection.objects.link(mlo); mlo.parent = milo["head"]; mlo.location = (0, -0.6, 0.42)
def eyes(t, on, e=9):
    vis(meyes, t, on); mL.energy = e if on else 0; mL.keyframe_insert("energy", frame=F(t))
eyes(0, True, 8)
PEOPLE = [hank, ruth, pa, pb, thing, milo]
for p in PEOPLE: put(p, 0.0, OFF, (0, 0, 0))

YX = 0  # "your" house
HK, RT, PK, ML = -24, -12, 12, 36

# A1 0-1.8 top-down: Milo lying in the angel in YOUR yard, eyes glowing, sweeping
lie(milo, 0.0, YX + AX, AY)
flap(milo, 0.0, 1.8, per=1.3, ph=math.pi * 0.6)
fill(0, 1.8, (YX + AX, AY + 1.6, 4.2), 70, (0.8, 0.85, 1.0))
hide([milo], 1.8)
# A2 1.8-3.69 street: an angel in every yard
fill(1.8, 3.69, (YX + 1, -1.5, 4.5), 90, (0.75, 0.8, 1.0))
# B1 3.69-5.99 Hank lies down in one, laughing
lie(hank, 3.69, HK + AX, AY)
flap(hank, 3.69, 5.99, per=0.75)
pose(hank, "head", 3.69, 0, 0, 0)
mouth_talk("hank", 4.9, 5.9)
fill(3.69, 5.99, (HK + AX + 1.0, AY + 0.6, 3.4), 80, (1, 0.85, 0.7))
hide([hank], 5.99)
# B2 5.99-8.6 two angels, his cap, no Hank (Milo far back by the house corner)
vis([ang_hank2], 5.99, True); vis([ang_hank2], 8.6, False)
key(cap, "location", F(5.99) - 1, (0, 0, -50)); key(cap, "location", F(5.99), (HK + AX + 0.1, AY + 2.5, 0.1)); key(cap, "location", F(8.6), (0, 0, -50))
cap.rotation_euler = (0.25, 0, 0.6)
stand(milo, 5.99, (HK + 5.0, 7.2, 0), -0.25); eyes(5.99, True, 3)
hide([milo], 8.6)
fill(5.99, 8.6, (HK + AX + 1.5, AY - 0.5, 3.2), 70)
# C1 8.6-10.53 Ruth sweeps her angel away
stand(ruth, 8.6, (RT + AX - 0.9, AY + 1.6, 0), math.pi / 2)
for f in range(F(8.6), F(10.53) + 1):
    t = (f - 1) / FPS; s = math.sin(2 * math.pi * (t - 8.6) / 0.7)
    key(ruth["armR"], "rotation_euler", f, (math.radians(-40), 0, math.radians(25 * s)))
    key(ruth["armL"], "rotation_euler", f, (math.radians(-30), 0, math.radians(20 * s)))
pose(ruth, "head", 8.6, -20, 0, 0)
fill(8.6, 10.53, (RT + AX - 2.0, AY - 1.0, 3.2), 70, (1, 0.85, 0.7))
vis([ANG[RT]], 10.53, False)
# C2 10.53-13.05 it came back: right at her front door
vis([ang_door], 10.53, True)
door_open(HOUSES[f"hN{RT}"]["door"], 0, False, 0.01)
door_open(HOUSES[f"hN{RT}"]["door"], 10.6, True, 0.5, ang=95)
stand(ruth, 10.53, (RT + 1.6, 4.62, 0), 0)
pose(ruth, "head", 10.53, 0); pose(ruth, "head", 11.2, -28, 0, 0)
for k in ("armL", "armR"): pose(ruth, k, 10.53, 0)
pose(ruth, "armR", 12.0, -20, 0, 0)
fill(10.53, 13.05, (RT + 1.6, 1.5, 3.0), 70, (0.8, 0.85, 1))
hide([ruth], 13.05)
# D1 13.05-15.17 the Parkers never touched theirs (on the porch, staring at it)
stand(pa, 13.05, (PK + 0.4, 4.3, 0), 0.1); stand(pb, 13.05, (PK + 2.9, 4.3, 0), -0.1)
fill(13.05, 18.19, (PK + 1.6, 1.8, 3.4), 60, (1, 0.85, 0.7))
# D2 15.17-18.19 something else lay down in it. And waved.
lie(thing, 15.17, PK + AX, AY)
pose(thing, "armL", 15.17, 0, 10, 0); pose(thing, "armR", 15.17, 0, -10, 0)
flap(thing, 16.85, 18.19, per=1.6, arm=(10, 120), leg=(0, 0))
pose(thing, "head", 15.17, 0); pose(thing, "head", 17.27, 0, 0, 0)
for f in range(F(17.27), F(17.5) + 1):
    u = (f - F(17.27)) / (F(17.5) - F(17.27)); key(thing["head"], "rotation_euler", f, (math.radians(10 * u), 0, math.radians(-40 * u)))
fill(15.17, 18.19, (PK + AX - 0.5, AY + 1.0, 2.6), 60, (0.8, 0.85, 1))
hide([pa, pb, thing], 18.19)
# E1 18.19-21.37 Milo stands over one, then falls straight back into it
stand(milo, 18.19, (ML + AX, AY, 0), 0); eyes(18.19, True, 8)
f0, f1 = F(19.35), F(19.75)
for f in range(f0, f1 + 1):
    u = ((f - f0) / (f1 - f0)) ** 2
    key(milo["root"], "rotation_euler", f, (-math.pi / 2 * u, 0, 0)); key(milo["root"], "location", f, (ML + AX, AY, 0.3 * u))
flap(milo, 20.0, 21.37, per=0.9)
eyes(19.5, True, 16); eyes(19.9, True, 8)
fill(18.19, 21.37, (ML + AX - 0.5, AY - 1.5, 3.2), 70, (0.85, 0.85, 1))
hide([milo], 21.37)
# E2 21.37-23.0 he walks on down the street
for k in ("armL", "armR", "legL", "legR"): pose(milo, k, 21.37, 0)
milo["root"].rotation_euler = (0, 0, math.pi / 2)
walk(milo, 21.37, 24.57, (ML + 3.5, -0.2, 0), (ML + 11.5, -0.2, 0), math.pi / 2)
fill(21.37, 23.0, (ML + 5.5, -3.0, 3.0), 70, (0.85, 0.85, 1))
# E3 23.0-24.57 from above: one in every yard, Milo walking away
eyes(23.0, True, 20)
fill(23.0, 24.57, (ML + 6, -2.0, 8.0), 220, (0.8, 0.85, 1))
hide([milo], 24.57)
# F1 24.57-27.2 your yard from your upstairs window
fill(24.57, 27.2, (YX + AX, AY + 1.0, 3.0), 60, (0.8, 0.85, 1))
# F2 27.2-32 top-down on the angel. Empty... then Milo in it (loops into A1)
fill(27.2, DUR + 1, (YX + AX, AY + 1.6, 4.2), 70, (0.8, 0.85, 1))
eyes(24.57, False)
lie(milo, 28.85, YX + AX, AY)
eyes(28.85, True, 16); eyes(29.3, True, 8)
flap(milo, 29.3, DUR + 0.1, per=1.3, ph=math.pi)

RD = None
SHOTS = {
    "A1": (0.0, 1.8, [(0, (YX + AX, AY + 1.55, 5.4), (YX + AX, AY + 2.35, 0)), (1.8, (YX + AX, AY + 1.55, 5.0), (YX + AX, AY + 2.3, 0))], 24),
    "A2": (1.8, 3.69, [(1.8, (YX - 3.5, -5.2, 2.4), (YX + 1.5, 4, 1.0)), (3.69, (YX - 2.6, -4.6, 2.2), (YX + 1.5, 4, 1.0))], 18),
    "B1": (3.69, 5.99, [(3.69, (HK + AX + 0.2, AY - 1.4, 3.3), (HK + AX, AY + 1.6, 0.2)), (5.99, (HK + AX + 0.2, AY - 0.9, 3.0), (HK + AX, AY + 1.6, 0.2))], 22),
    "B2": (5.99, 8.6, [(5.99, (HK + 3.6, -4.2, 2.6), (HK + 2.6, 4, 0.9)), (8.6, (HK + 3.6, -3.2, 2.4), (HK + 2.6, 4, 0.9))], 20),
    "C1": (8.6, 10.53, [(8.6, (RT + AX + 0.6, -2.4, 3.6), (RT + AX - 0.2, AY + 1.6, 0.6)), (10.53, (RT + AX + 0.6, -1.8, 3.4), (RT + AX - 0.2, AY + 1.6, 0.6))], 22),
    "C2": (10.53, 13.05, [(10.53, (RT + 1.1, -1.0, 2.9), (RT + 1.6, 3.9, 1.0)), (13.05, (RT + 1.2, -0.3, 2.8), (RT + 1.6, 3.9, 1.1))], 22),
    "D1": (13.05, 15.17, [(13.05, (PK + 2.6, -2.8, 1.2), (PK + 1.7, 4.5, 1.8)), (15.17, (PK + 2.5, -2.1, 1.25), (PK + 1.7, 4.5, 1.8))], 20),
    "D2": (15.17, 18.19, [(15.17, (PK + AX + 0.4, AY - 2.6, 3.6), (PK + AX, AY + 1.9, 0.4)), (18.19, (PK + AX + 0.4, AY - 1.9, 3.3), (PK + AX, AY + 1.9, 0.4))], 22),
    "E1": (18.19, 21.37, [(18.19, (ML + AX - 0.3, -3.2, 2.2), (ML + AX, AY + 1.0, 1.2)), (19.5, (ML + AX - 0.3, -2.7, 2.6), (ML + AX, AY + 1.3, 0.6)), (21.37, (ML + AX - 0.2, -1.9, 3.4), (ML + AX, AY + 1.6, 0.2))], 22),
    "E2": (21.37, 23.0, [(21.37, (ML + 3.0, -4.6, 1.7), (ML + 4.5, 1.5, 1.4)), (23.0, (ML + 6.8, -4.6, 1.7), (ML + 8.3, 1.5, 1.4))], 20),
    "E3": (23.0, 24.57, [(23.0, (ML + 9.5, -13.0, 13.0), (ML + 9.5, 1.5, 0)), (24.57, (ML + 9.5, -12.0, 12.0), (ML + 9.5, 1.5, 0))], 22),
    "F1": (24.57, 27.2, [(24.57, (YX + 0.3, 4.55, 3.9), (YX + AX, AY + 1.0, 0)), (27.2, (YX + 0.6, 4.3, 3.6), (YX + AX, AY + 1.2, 0))], 22),
    "F2": (27.2, DUR, [(27.2, (YX + AX, AY + 1.45, 6.4), (YX + AX, AY + 2.35, 0)), (DUR, (YX + AX, AY + 1.55, 5.4), (YX + AX, AY + 2.35, 0))], 24),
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
