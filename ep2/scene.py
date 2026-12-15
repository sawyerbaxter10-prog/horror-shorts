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

NX = [-48, -36, -24, -12, 0, 12, 24, 36, 48]
for i, x in enumerate(NX):
    house(f"hN{x}", x, 8, 1, i, lit=(x in (12,) or None) if x not in (0, 24, -12) else (x == 0))
    tree(f"trN{i}", x + 6, 9.5, 0.9 + 0.2 * (i % 2))
for i, x in enumerate(NX):
    house(f"hS{x}", x + 6, -14, -1, i + 3)
LIGHTS = {}
for x in range(-54, 60, 18):
    LIGHTS[x] = streetlight(f"sl{x}", x, 1.0, 1)
    streetlight(f"slS{x}", x + 9, -6.0, -1)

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

hale = char("hale", mat("haleS", (0.08, 0.18, 0.45)), mat("haleP", (0.35, 0.3, 0.2)))
face(hale, "hale"); hair(hale, "hale", mat("gray", (0.5, 0.5, 0.5)))
ortega = char("ortega", mat("ortS", (0.35, 0.08, 0.38)), mat("ortP", (0.06, 0.06, 0.1)))
face(ortega, "ortega"); hair(ortega, "ortega", mat("dark", (0.03, 0.02, 0.02)), bun=True)
box("ort_scarf", (0, 0, 2.02), (0.8, 0.6, 0.16), mat("scarf", (0.7, 0.5, 0.05)), ortega["root"])
pete = char("pete", mat("peteS", (0.12, 0.25, 0.12)), mat("peteP", (0.2, 0.15, 0.1)))
face(pete, "pete", mouth=False)
box("pete_beard", (0, -0.35, 0.18), (0.6, 0.06, 0.32), mat("white", (0.85, 0.85, 0.85)), pete["head"])
box("pete_hat", (0, 0, 0.78), (0.76, 0.72, 0.3), mat("orangehat", (0.8, 0.3, 0.02)), pete["head"])
box("pete_coat", (0, 0, 0.85), (1.1, 0.6, 0.7), mat("peteS", (0.12, 0.25, 0.12)), pete["root"])
# Milo (recurring): yellow raincoat, red beanie, black face, glowing eyes
milo = char("milo", mat("miloS", (0.85, 0.65, 0.02), rough=0.25), mat("miloP", (0.04, 0.04, 0.05)), head=C["black"])
face(milo, "milo", eye=C["eye"], mouth=False)
box("milo_beanie", (0, 0, 0.78), (0.76, 0.72, 0.3), mat("red", (0.6, 0.02, 0.02)), milo["head"])
box("milo_hood", (0, 0.32, 0.35), (0.86, 0.3, 0.8), mat("miloS", (0.85, 0.65, 0.02)), milo["head"])
box("milo_coat", (0, 0, 0.8), (1.12, 0.62, 0.75), mat("miloS", (0.85, 0.65, 0.02)), milo["root"])
mL = bpy.data.lights.new("miloEyeL", "POINT"); mL.energy = 0; mL.volume_factor = 0; mL.color = (1, 0.95, 0.8); mL.shadow_soft_size = 0.05
mlo = bpy.data.objects.new("miloEyeL", mL); S.collection.objects.link(mlo); mlo.parent = milo["head"]; mlo.location = (0, -0.6, 0.42)

def vis(objs, t, on):
    for o in objs: o.hide_render = not on; o.keyframe_insert("hide_render", frame=F(t))

# ================= STORY =================
# A (0-5.5): street; trail to Hale's door (house x=0, door at x=1.6, y=5)
H0 = HOUSES["hN0"]
trail("tr_hale", [(1.9, -6.0), (1.7, -1.5), (1.6, 1.5), (1.6, 4.85)], C["print"])
# B1 5.5-8.07: Hale opens door, looks around
door_open(H0["door"], 5.55, True, 0.7)
appear(hale, 5.5, (1.6, 4.75, 0), 0)
pose(hale, "head", 5.5, 0); pose(hale, "head", 6.3, 0, 0, 35); pose(hale, "head", 7.0, 0, 0, -35); pose(hale, "head", 7.6, 25, 0, 0)
appear(hale, 8.07, OFF, 0, prev=(1.6, 4.75, 0))
# B2 8.07-11.06: hallway set at BX
BX = 200
fl = mat("floor", (0.2, 0.12, 0.06), rough=0.45); hw = mat("hallwall", (0.28, 0.24, 0.2))
box("h_floor", (BX, 6, 0), (3, 20, 0.1), fl)
box("h_wl", (BX - 1.4, 6, 1.6), (0.2, 20, 3.2), hw); box("h_wr", (BX + 1.4, 6, 1.6), (0.2, 20, 3.2), hw)
box("h_ceil", (BX, 6, 3.2), (3, 20, 0.2), hw); box("h_end", (BX, 15.5, 1.6), (3, 0.2, 3.2), C["black"])
for yy in (3, 8, 12):
    box(f"h_frame{yy}", (BX + 1.29, yy, 1.8), (0.05, 0.8, 0.6), mat("frame", (0.1, 0.06, 0.03)))
    box(f"h_pic{yy}", (BX + 1.26, yy, 1.8), (0.02, 0.6, 0.42), mat("pic", (0.2, 0.22, 0.25)))
box("h_doordark", (BX - 1.28, 10, 1.1), (0.05, 1.1, 2.2), C["black"])
trail("tr_hall", [(BX + 0.1, -1.0), (BX + 0.05, 6), (BX - 0.2, 10.5), (BX - 1.2, 10.2)], C["wet"], z=0.056)
hl = bpy.data.lights.new("hallL", "POINT"); hl.energy = 70; hl.color = (1, 0.7, 0.4); hl.shadow_soft_size = 0.2; hl.volume_factor = 0
hlo = bpy.data.objects.new("hallL", hl); S.collection.objects.link(hlo); hlo.location = (BX, 3.5, 2.9)
hl2 = bpy.data.lights.new("hallL2", "POINT"); hl2.energy = 35; hl2.color = (1, 0.7, 0.4); hl2.shadow_soft_size = 0.2; hl2.volume_factor = 0
hlo2 = bpy.data.objects.new("hallL2", hl2); S.collection.objects.link(hlo2); hlo2.location = (BX, 9.5, 2.9)
for t, e1, e2 in [(8.0, 70, 35), (10.1, 70, 35), (10.17, 0, 0), (10.3, 50, 0), (10.38, 0, 0), (10.6, 70, 0), (11.0, 70, 0)]:
    hl.energy = e1; hl.keyframe_insert("energy", frame=F(t)); hl2.energy = e2; hl2.keyframe_insert("energy", frame=F(t))
appear(hale, 8.07, (BX - 0.6, 0.6, 0.05), math.pi * 1.06, prev=OFF)
pose(hale, "head", 8.07, 25); pose(hale, "head", 9.4, 30); pose(hale, "head", 10.2, 0, 0, 10)
move(hale, 9.9, 10.5, (BX - 0.6, 0.6, 0.05), (BX - 0.6, 1.2, 0.05), math.pi * 1.06)
appear(hale, 11.06, OFF, 0, prev=(BX - 0.6, 1.2, 0.05))
# C1 11.06-13.48: Ortega shovels her path (house x=12, door 13.6)
OX = 13.6
trail("tr_ort", [(OX + 0.1, 2.2), (OX, 4.85)], C["print"])
appear(ortega, 11.06, (OX + 0.1, 1.2, 0), math.pi * 0.72)
shov = empty("shovel", (0, 0, -1.0), ortega["armR"])
box("shov_h", (0, 0, 0.1), (0.1, 0.1, 1.7), C["wood"], shov)
box("shov_b", (0, 0, -0.85), (0.7, 0.1, 0.5), mat("metal", (0.3, 0.32, 0.36), rough=0.3), shov)
shov.rotation_euler = (math.radians(-40), 0, 0)
t = 11.06
while t < 13.5:
    pose(ortega, "armR", t, -55, 0, -20); pose(ortega, "armL", t, -55, 0, 20)
    pose(ortega, "armR", t + 0.35, -15, 0, -20); pose(ortega, "armL", t + 0.35, -15, 0, 20)
    t += 0.7
move(ortega, 11.07, 13.46, (OX + 0.1, 1.2, 0), (OX + 0.1, 2.0, 0), math.pi * 0.72)
pose(ortega, "head", 11.06, 20)
appear(ortega, 13.48, OFF, 0, prev=(OX + 0.1, 2.0, 0))
# C2 13.48-15.98: her roof. front slope from y=4.7,z=4.2 up to ridge y=8,z=6.8
slope = math.atan2(2.6, 3.3)
rt = trail("tr_roof", [(13.9, 0.0), (13.0, 1.8), (11.0, 3.4), (10.3, 4.05)], C["print"], z=0.05)
rt.location = (0, 4.7, 4.2); rt.rotation_euler = (slope, 0, 0)
# D1 15.98-18.12: Pete follows trail backward along side of his house (x=24, side wall at x=27.5)
PX = 24
trail("tr_pete", [(28.15, 9.6), (28.4, 6.0), (27.6, 3.4), (25.9, 1.5), (25.6, -1.0)], C["print"])
box("pete_win", (27.53, 9.6, 2.5), (0.06, 1.3, 1.2), C["black"])
box("pete_winf", (27.56, 9.6, 2.5), (0.06, 1.5, 1.4), mat("wframe", (0.6, 0.6, 0.62)))
box("pete_winsill", (27.7, 9.6, 1.82), (0.4, 1.6, 0.12), C["snow"])
box("pete_winin", (27.585, 9.6, 2.5), (0.04, 1.3, 1.2), C["black"])
peyes = [box(f"pete_eye{i}", (27.62, 9.6 + dy, 2.62), (0.04, 0.12, 0.14), C["eye"]) for i, dy in enumerate((-0.17, 0.17))]
vis(peyes, 0, False); vis(peyes, 19.85, True); vis(peyes, 20.5, False)
sideL = bpy.data.lights.new("sideL", "POINT"); sideL.energy = 0; sideL.color = (0.6, 0.7, 1); sideL.shadow_soft_size = 0.3; sideL.volume_factor = 0
slo = bpy.data.objects.new("sideL", sideL); S.collection.objects.link(slo); slo.location = (31, 6, 4)
for t, e in [(15.9, 0), (15.98, 320), (20.8, 320), (20.85, 0)]:
    sideL.energy = e; sideL.keyframe_insert("energy", frame=F(t))
walk(pete, 15.98, 18.1, (28.2, 3.2, 0), (28.6, 7.0, 0), math.pi, step=0.4)
pose(pete, "head", 15.98, 25)
appear(pete, 18.12, (29.4, 6.3, 0), math.pi * 1.12, prev=(28.5, 6.4, 0), prz=math.pi)
pose(pete, "head", 18.4, 25); pose(pete, "head", 19.3, -20); pose(pete, "head", 19.9, -30, 0, 5)
pose(pete, "armL", 18.12, 0); pose(pete, "armL", 19.9, 0); pose(pete, "armL", 20.1, -20)
appear(pete, 20.82, OFF, 0, prev=(29.4, 6.3, 0))
# E1 20.82-23.83: Milo walks up to Mr. Kane's door (house x=-12, door at -10.4), prints appear behind him
MX = -10.4
mp = path_prints([(MX, -3.2), (MX, 4.4)], 0.62)
walk(milo, 20.82, 23.3, (MX, -3.2, 0), (MX, 4.2, 0), math.pi, step=0.36)
appear(milo, 20.82, (MX, -3.2, 0), math.pi)
for i, (px, py, h, sd) in enumerate(mp):
    o = box(f"mp{i}", (px, py, 0.012), (0.42, 0.24, 0.002), C["print"], rot=(0, 0, h))
    tt = 20.82 + (py + 3.2) / 7.4 * 2.48
    vis([o], 0, False); vis([o], tt + 0.1, True); vis([o], 30.0, False)
HK = HOUSES["hN-12"]
pose(milo, "armR", 23.2, 0); pose(milo, "armR", 23.5, -80); door_open(HK["door"], 23.45, True, 0.5)
pose(milo, "armR", 23.9, 0)
# E2 23.83-27.18: Milo turns to camera, eyes ignite
move(milo, 24.4, 25.2, (MX, 4.2, 0), (MX, 4.2, 0), math.pi, math.pi * 2)
pose(milo, "head", 24.4, 0); pose(milo, "head", 25.6, 0); pose(milo, "head", 25.8, -8, 0, 0); pose(milo, "head", 27.0, -12, 0, 6)
mL.energy = 0; mL.keyframe_insert("energy", frame=F(25.3)); mL.energy = 8; mL.keyframe_insert("energy", frame=F(25.8))
appear(milo, 27.18, OFF, 0, prev=(MX, 4.2, 0))
# F1 27.18-29.46: inside YOUR house: locked front door (set at x=300)
YX = 300
iw = mat("inwall", (0.2, 0.17, 0.15)); fl2 = mat("floor2", (0.14, 0.08, 0.04), rough=0.5)
box("y_floor", (YX, 0, 0), (12, 14, 0.1), fl2); box("y_wall", (YX, 5, 2), (12, 0.2, 4), iw)
box("y_ceil", (YX, 0, 4.0), (12, 14, 0.2), iw)
box("y_wl", (YX - 3, 0, 2), (0.2, 14, 4), iw); box("y_wr", (YX + 3, 0, 2), (0.2, 14, 4), iw)
box("y_door", (YX, 4.87, 1.15), (1.2, 0.08, 2.3), C["door"])
box("y_dwin", (YX, 4.82, 1.95), (0.5, 0.02, 0.35), mat("dwin", (0.25, 0.35, 0.7), emit=1.5))
box("y_bolt", (YX + 0.45, 4.8, 1.3), (0.14, 0.06, 0.14), C["brass"]); box("y_bolt2", (YX + 0.45, 4.77, 1.3), (0.06, 0.04, 0.1), C["brass"])
box("y_knob", (YX + 0.45, 4.79, 1.05), (0.1, 0.08, 0.1), C["brass"])
for i in range(5):
    box(f"y_chain{i}", (YX + 0.62 - i * 0.04, 4.79, 1.55 - i * 0.07 + (0.02 * (i - 2)) ** 2 * 10), (0.05, 0.02, 0.05), C["brass"])
box("y_rug", (YX, 2.8, 0.056), (1.6, 1.0, 0.01), mat("rug", (0.3, 0.06, 0.05)))
yl = bpy.data.lights.new("yL", "POINT"); yl.energy = 50; yl.color = (1, 0.62, 0.35); yl.shadow_soft_size = 0.3; yl.volume_factor = 0
ylo = bpy.data.objects.new("yL", yl); S.collection.objects.link(ylo); ylo.location = (YX - 2, 2, 3.2)
# F2 29.46-31.3: bedroom with open window (set at x=400); prints from window across floor; Milo beside camera
RX = 400
for n, loc, sz in [("r_wt", (RX, 5, 3.4), (12, 0.2, 1.6)), ("r_wb", (RX, 5, 0.55), (12, 0.2, 1.1)),
                   ("r_wl", (RX - 3.8, 5, 2), (5.6, 0.2, 4)), ("r_wr", (RX + 3.8, 5, 2), (5.6, 0.2, 4))]:
    box(n, loc, sz, iw)
box("r_floor", (RX, 0, 0), (12, 14, 0.1), fl2); box("r_ceil", (RX, 0, 4.2), (12, 14, 0.2), iw)
box("r_wsl", (RX - 3, 0, 2), (0.2, 14, 4), iw); box("r_wsr", (RX + 4.5, 0, 2), (0.2, 14, 4), iw)
box("r_sill", (RX, 4.75, 1.12), (2.2, 0.5, 0.08), mat("wframe", (0.6, 0.6, 0.62)))
box("r_sillsnow", (RX + 0.2, 4.7, 1.19), (1.4, 0.4, 0.06), C["snow"])
box("r_sash", (RX, 5.0, 3.0), (2.0, 0.08, 0.8), mat("wframe", (0.6, 0.6, 0.62)))
box("r_outside", (RX, 9, 2), (8, 0.2, 6), mat("outside", (0.05, 0.08, 0.2), emit=1.0))
cl = box("r_curl", (RX - 1.25, 4.7, 2.3), (0.5, 0.1, 2.6), mat("curtain", (0.3, 0.06, 0.07)))
cr = box("r_curr", (RX + 1.25, 4.7, 2.3), (0.5, 0.1, 2.6), mat("curtain", (0.3, 0.06, 0.07)))
for t, a in [(29.3, 0), (29.9, 14), (30.5, -6), (31.3, 12)]:
    cl.rotation_euler = (math.radians(a), 0, 0); cl.keyframe_insert("rotation_euler", frame=F(t))
    cr.rotation_euler = (math.radians(-a * 0.8), 0, 0); cr.keyframe_insert("rotation_euler", frame=F(t))
box("r_bed", (RX - 1.6, 0.5, 0.5), (2.2, 3.6, 0.9), mat("sheet", (0.4, 0.42, 0.5)))
box("r_blank", (RX - 1.6, 0.0, 0.98), (2.3, 2.6, 0.12), mat("bedred", (0.3, 0.05, 0.05)))
trail("tr_room", [(RX + 0.1, 4.4), (RX + 0.5, 2.0), (RX + 1.6, -0.6), (RX + 2.6, -1.6)], C["wet"], z=0.056)
rl = bpy.data.lights.new("rL", "POINT"); rl.energy = 160; rl.color = (0.55, 0.65, 1); rl.shadow_soft_size = 0.5; rl.volume_factor = 0
fil = bpy.data.lights.new("fillL", "POINT"); fil.color = (0.6, 0.7, 1); fil.shadow_soft_size = 0.4; fil.volume_factor = 0
filo = bpy.data.objects.new("fillL", fil); S.collection.objects.link(filo); filo.location = (RX + 1.0, -3.4, 2.6)
for t, e in [(29.4, 0), (30.2, 0), (30.3, 90), (31.4, 90)]:
    fil.energy = e; fil.keyframe_insert("energy", frame=F(t))
rlo = bpy.data.objects.new("rL", rl); S.collection.objects.link(rlo); rlo.location = (RX, 6.5, 2.4)
appear(milo, 29.46, (RX + 2.9, -2.0, 0.05), math.radians(-74), prev=OFF)
pose(milo, "head", 29.46, 0, 0, 0)
mL.energy = 0; mL.keyframe_insert("energy", frame=F(30.2)); mL.energy = 10; mL.keyframe_insert("energy", frame=F(30.35))
appear(milo, 31.4, OFF, 0, prev=(RX + 2.9, -2.0, 0.05))
for o in bpy.data.objects:
    if o.name.startswith("milo_eye"):
        pass

for ch in (hale, ortega, pete, milo):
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
    "A1": (0.0, 2.6, [(0, (-14, -6.5, 5.5), (2, 6, 2.5)), (2.6, (-8, -6.5, 4.6), (2, 6, 2.3))], 22),
    "A2": (2.6, 5.5, [(2.6, (2.6, -4.5, 1.4), (1.6, 1.5, 0.2)), (5.5, (2.3, 0.2, 1.6), (1.6, 5, 1.3))], 22),
    "B1": (5.5, 8.07, [(5.5, (2.6, -1.6, 1.7), (1.6, 5, 2.0)), (8.07, (2.3, -0.6, 1.8), (1.6, 5, 2.1))], 26),
    "B2": (8.07, 11.06, [(8.07, (BX + 0.75, -2.6, 2.6), (BX + 0.1, 8, 0.4)), (11.06, (BX + 0.7, -1.8, 2.5), (BX - 0.1, 9, 0.6))], 22),
    "C1": (11.06, 13.48, [(11.06, (OX + 4.2, 0.0, 2.0), (OX, 2.2, 1.3)), (13.48, (OX + 3.7, 0.4, 2.0), (OX, 2.4, 1.4))], 26),
    "C2": (13.48, 15.98, [(13.48, (12.5, -3.0, 2.0), (12.2, 5, 3.5)), (15.98, (12.0, -1.0, 8.5), (11.3, 6.6, 5.3))], 24),
    "D1": (15.98, 18.12, [(15.98, (28.3, -0.6, 2.4), (28.4, 6, 1.2)), (18.12, (28.5, 2.6, 2.5), (28.4, 9, 1.4))], 24),
    "D2": (18.12, 20.82, [(18.12, (30.9, 11.4, 0.45), (27.9, 9.2, 0.3)), (20.82, (30.7, 11.2, 0.7), (27.6, 9.5, 2.3))], 22),
    "E1": (20.82, 23.83, [(20.82, (MX + 4.5, -4.5, 1.6), (MX, 0, 1.4)), (23.83, (MX + 3.0, 0.5, 2.0), (MX, 4.5, 1.7))], 24),
    "E2": (23.83, 27.18, [(23.83, (MX + 0.2, 1.2, 2.6), (MX, 4.5, 2.4)), (27.18, (MX + 0.1, 2.2, 2.5), (MX, 4.5, 2.5))], 30),
    "F1": (27.18, 29.46, [(27.18, (YX - 0.3, 0.6, 1.6), (YX + 0.1, 5, 1.4)), (29.46, (YX - 0.1, 1.6, 1.5), (YX + 0.3, 5, 1.35))], 26),
    "F2": (29.46, 31.4, [(29.46, (RX - 0.6, -3.2, 1.6), (RX, 5, 1.6)), (30.15, (RX - 0.6, -3.0, 1.6), (RX + 0.4, 5, 1.5)),
                         (30.4, (RX - 0.6, -3.0, 1.75), (RX + 2.9, -1.4, 2.35)), (31.4, (RX - 0.45, -2.9, 1.8), (RX + 2.9, -1.4, 2.4))], 24),
}

def setup(shot, w, h, spp):
    t0, t1, keys, lens = SHOTS[shot]
    S.camera = cam("cam_" + shot, keys, lens)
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
        S.frame_start, S.frame_end, S.frame_step = a, b, step; S.render.use_overwrite = False
        os.makedirs(f"{out}/{shot}", exist_ok=True)
        S.render.filepath = f"{out}/{shot}/f_"
        bpy.ops.render.render(animation=True)
        print("DONE", shot, flush=True)
