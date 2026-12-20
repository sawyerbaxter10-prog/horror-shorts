"""Bright sunny snowy blocky town, new-neighbor episode. Global timeline (frame = t*30+1)."""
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
# ================= EPISODE: NEVER COUNT THE PEOPLE AT THE BUS STOP =================
DUR = 46.5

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

def walk(p, t0, t1, a, b, rz, step=0.33, arms_=True):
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
            if arms_ or k.startswith("leg"): key(p[k], "rotation_euler", F(t), (math.radians(32 * s_ * sg), 0, 0))
        t += step; s_ = -s_
    for k in (("legL", "legR", "armL", "armR") if arms_ else ("legL", "legR")):
        key(p[k], "rotation_euler", F(t1), (0, 0, 0))

def idle(p, t0, t1, rz, amp=1.6, per=0.55, ph=0.0, lean=0.0):
    """breathing sway on the root (keeps location keys)"""
    r = p["root"]; t = t0; i = 0
    while t <= t1:
        r.rotation_euler = (math.radians(lean + amp * math.sin(i * math.pi / 2 + ph) * 0.5), math.radians(amp * math.cos(i * math.pi / 2 + ph)), rz)
        r.keyframe_insert("rotation_euler", frame=F(t)); t += per; i += 1

def blinks(n, t0=0.0, t1=None, seed=0):
    objs = [o for o in bpy.data.objects if o.name.startswith(n + "_eye")]
    rnd = random.Random(seed); t = t0 + rnd.uniform(0.3, 1.5); t1 = DUR if t1 is None else t1
    while t < t1:
        f = F(t)
        for o in objs:
            for ff, sc in ((f - 1, 1.0), (f, 0.12), (f + 2, 0.12), (f + 3, 1.0)):
                o.scale = (1, 1, sc); o.keyframe_insert("scale", frame=ff)
        t += rnd.uniform(1.8, 3.4)

def blink_at(n, ts):
    objs = [o for o in bpy.data.objects if o.name.startswith(n + "_eye")]
    for t in ts:
        f = F(t)
        for o in objs:
            for ff, sc in ((f - 1, 1.0), (f, 0.12), (f + 2, 0.12), (f + 3, 1.0)):
                o.scale = (1, 1, sc); o.keyframe_insert("scale", frame=ff)

def set_expr(p, t, expr):
    for e, objs in p["faces"].items(): vis(objs, t, e == expr)

def talk(p, t0, t1, per=0.12, big=1.9):
    """mouth flaps: scale every mouth piece vertically"""
    objs = [o for objs in p["faces"].values() for o in objs]
    for o in objs: o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=F(t0) - 1)
    t = t0; k = 0
    while t < t1:
        for o in objs: o.scale = (1, 1, big if k % 2 == 0 else 0.6); o.keyframe_insert("scale", frame=F(t))
        t += per * random.uniform(0.8, 1.25); k += 1
    for o in objs: o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=F(t1) + 1)

def noshadow(p):
    for o in kids_of(p["root"]): o.visible_shadow = False

def kids_of(root):
    out = [root]
    for c in root.children: out += kids_of(c)
    return out

def text3d(name, body, loc, size, m, rot=(90, 0, 0), parent=None, extrude=0.02):
    bpy.ops.object.text_add(location=loc); tx = bpy.context.active_object; tx.name = name
    tx.data.body = body; tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"; tx.data.size = size; tx.data.extrude = extrude
    tx.rotation_euler = tuple(math.radians(a) for a in rot); tx.data.materials.append(m)
    if parent: tx.parent = parent; tx.location = loc
    return tx

# ---------- faces with expressions ----------
WHITE = mat("white", (1, 1, 1), emit=3.0)
def face2(p, n, expr="neutral", eye=None, hl=True):
    em = eye or C["black"]; h = p["head"]
    for sx in (-0.15, 0.15):
        box(f"{n}_eye{sx}", (sx, -0.335, 0.43), (0.12, 0.03, 0.15), em, h)
        if hl: box(f"{n}_eyew{sx}", (sx + 0.025, -0.352, 0.47), (0.04, 0.01, 0.045), WHITE, h)
    B = C["black"]; fs = {}
    fs["smile"] = [box(f"{n}_ms", (0, -0.335, 0.22), (0.26, 0.03, 0.05), B, h)] + \
        [box(f"{n}_mc{sx}", (sx, -0.335, 0.255), (0.05, 0.03, 0.06), B, h) for sx in (-0.14, 0.14)]
    fs["worried"] = [box(f"{n}_mw", (0, -0.335, 0.2), (0.16, 0.03, 0.04), B, h)] + \
        [box(f"{n}_bw{sx}", (sx, -0.335, 0.58), (0.17, 0.03, 0.04), B, h, rot=(0, r, 0)) for sx, r in ((-0.15, -0.35), (0.15, 0.35))]
    fs["O"] = [box(f"{n}_mo", (0, -0.335, 0.2), (0.13, 0.03, 0.14), B, h)] + \
        [box(f"{n}_bo{sx}", (sx, -0.335, 0.6), (0.17, 0.03, 0.04), B, h, rot=(0, r, 0)) for sx, r in ((-0.15, -0.3), (0.15, 0.3))]
    fs["neutral"] = [box(f"{n}_mn", (0, -0.335, 0.22), (0.2, 0.03, 0.04), B, h)]
    fs["grin"] = [box(f"{n}_grin", (0, -0.338, 0.2), (0.56, 0.03, 0.12), WHITE, h)] + \
        [box(f"{n}_gt{i}", (-0.21 + i * 0.07, -0.345, 0.2), (0.015, 0.02, 0.12), B, h) for i in range(7)] + \
        [box(f"{n}_gl", (0, -0.34, 0.135), (0.6, 0.03, 0.02), B, h), box(f"{n}_gu", (0, -0.34, 0.265), (0.6, 0.03, 0.02), B, h)]
    p["faces"] = fs; set_expr(p, 0, expr)

def person(name, shirt, pants, hairm, expr="neutral", bun=False, skin=None, eye=None, hl=True):
    p = char(name, shirt, pants, head=skin); face2(p, name, expr, eye, hl); hair(p, name, hairm, bun)
    return p

# ---------- cast ----------
BROWN = mat("brown", (0.35, 0.18, 0.06)); GRAY = mat("gray", (0.75, 0.75, 0.78)); DARKH = mat("darkh", (0.05, 0.03, 0.02))
TEAL = mat("teal", (0.0, 0.6, 0.6)); JEANS = mat("jeans", (0.1, 0.18, 0.4)); WHT = mat("tagw", (0.97, 0.97, 0.95), rough=0.5)
INKT = mat("inkt", (0.02, 0.02, 0.03)); RED = mat("tagr", (0.85, 0.05, 0.05)); YEL = mat("signy", (1.0, 0.82, 0.08), rough=0.4)

me = person("me", TEAL, JEANS, DARKH, "neutral")
box("me_hood", (0, 0.32, 0.3), (0.8, 0.12, 0.6), TEAL, me["head"])

# Mr. Dobbs: brown overcoat, gray hair, glasses, gray mustache
dobbs = person("dobbs", mat("coatb", (0.45, 0.26, 0.1)), mat("dobP", (0.2, 0.2, 0.25)), GRAY, "neutral")
box("dobbs_glasses", (0, -0.345, 0.44), (0.5, 0.02, 0.05), C["black"], dobbs["head"])
box("dobbs_must", (0, -0.34, 0.29), (0.38, 0.04, 0.07), GRAY, dobbs["head"])
box("dobbs_hat", (0, 0, 0.84), (0.6, 0.56, 0.28), mat("hatg", (0.25, 0.22, 0.2)), dobbs["head"])
box("dobbs_brim", (0, 0, 0.71), (0.9, 0.86, 0.05), mat("hatg", (0.25, 0.22, 0.2)), dobbs["head"])
# 11 years of snow: piles on hat and shoulders + long beard (only once he is in line)
SNOWM = C["snow"]
dob_snow = [box("dobbs_sh", (0, 0, 1.06), (0.7, 0.62, 0.3), SNOWM, dobbs["head"]),
            box("dobbs_sL", (-0.62, 0, 2.05), (0.6, 0.6, 0.22), SNOWM, dobbs["root"]),
            box("dobbs_sR", (0.62, 0, 2.05), (0.6, 0.6, 0.22), SNOWM, dobbs["root"]),
            box("dobbs_beard", (0, -0.36, 0.0), (0.5, 0.08, 0.55), GRAY, dobbs["head"])]
for sx in (-0.2, 0.0, 0.2): dob_snow.append(box(f"dobbs_ic{sx}", (sx, -0.3, 0.66), (0.05, 0.05, 0.16), mat("ice", (0.8, 0.92, 1.0), rough=0.1), dobbs["head"]))

# Mrs. Reyes: red sweater, black bun, white apron
reyes = person("reyes", mat("redsw", (0.85, 0.12, 0.15)), mat("reyP", (0.15, 0.12, 0.2)), DARKH, "smile", bun=True, skin=mat("skin2", (0.62, 0.42, 0.28)))
box("reyes_apron", (0, -0.27, 1.25), (0.7, 0.04, 1.0), WHT, reyes["root"])
# Pastor Bell: black clothes, white collar, white hair
bell = person("bell", mat("blackc", (0.04, 0.04, 0.05)), mat("bellP", (0.06, 0.06, 0.07)), mat("whiteh", (0.92, 0.92, 0.92)), "smile")
box("bell_collar", (0, -0.26, 1.93), (0.3, 0.03, 0.12), WHT, bell["root"])

# the "extra" ones: pale gray skin, gray coats, black eyes with no shine, frozen grin
PALE = mat("pale", (0.7, 0.68, 0.66)); GCOAT = mat("gcoat", (0.38, 0.4, 0.45))
strangers = []
for i in range(3):
    s_ = person(f"st{i}", GCOAT, mat("stP", (0.15, 0.15, 0.17)), mat("sthair", (0.12, 0.12, 0.13)), "grin", skin=PALE, hl=False)
    for sx in (-0.15, 0.15): bpy.data.objects[f"st{i}_eye{sx}"].scale = (1.3, 1, 1.3)
    strangers.append(s_)
st0, st1, st2 = strangers

CR_S = [(0.9, 0.2, 0.5), (0.2, 0.7, 0.9), (0.95, 0.85, 0.2), (0.45, 0.8, 0.25), (0.95, 0.5, 0.1), (0.7, 0.3, 0.9), (0.2, 0.4, 0.95), (0.95, 0.3, 0.3),
        (0.3, 0.85, 0.7), (1.0, 0.65, 0.75), (0.6, 0.45, 0.25), (0.25, 0.6, 0.3), (0.85, 0.85, 0.9), (0.95, 0.7, 0.1), (0.4, 0.25, 0.7), (0.1, 0.5, 0.55)]
CR_H = [DARKH, BROWN, mat("blondx", (0.85, 0.65, 0.2)), mat("redhx", (0.6, 0.15, 0.05)), GRAY]
SKINS = [C["skin"], mat("skin2", (0.62, 0.42, 0.28)), mat("skin3", (0.4, 0.25, 0.15)), mat("skin4", (0.92, 0.75, 0.6))]
crowd = []
for i, sc in enumerate(CR_S):
    p = person(f"cr{i}", mat(f"crS{i}", sc), mat(f"crP{i}", (0.12 + 0.05 * (i % 3), 0.12, 0.2)), CR_H[i % 5], "neutral", bun=i % 3 == 1, skin=SKINS[i % 4])
    if i % 4 == 0: box(f"cr{i}_beanie", (0, 0, 0.78), (0.76, 0.72, 0.26), mat(f"crB{i}", CR_S[(i + 5) % 16]), p["head"])
    if i % 4 == 2: box(f"cr{i}_scarf", (0, 0, 1.97), (1.05, 0.6, 0.16), mat(f"crB{i}", CR_S[(i + 7) % 16]), p["root"])
    crowd.append(p)

MS = mat("miloS", (1.0, 0.8, 0.05), rough=0.35); MP = mat("miloP", (0.04, 0.04, 0.05)); MRED = mat("red", (0.8, 0.03, 0.03))
def make_milo(name):
    m = char(name, MS, MP, head=C["black"])
    for sx in (-0.15, 0.15): box(f"{name}_eye{sx}", (sx, -0.335, 0.42), (0.13, 0.03, 0.15), C["eye"], m["head"])
    box(name + "_beanie", (0, 0, 0.78), (0.76, 0.72, 0.3), MRED, m["head"])
    box(name + "_hood", (0, 0.32, 0.35), (0.86, 0.3, 0.8), MS, m["head"])
    box(name + "_coat", (0, 0, 0.8), (1.12, 0.62, 0.75), MS, m["root"])
    return m
milo = make_milo("milo")

CAST = [me, dobbs, reyes, bell, milo] + strangers + crowd
for p in CAST: put(p, 0, OFF, (0, 0, 0))

# ---------- the bus stop ----------
SUN_D2 = Vector((0.45, -0.6, -0.66)).normalized(); sun.rotation_euler = SUN_D2.to_track_quat("-Z", "Y").to_euler()
SX, LY = -34.0, -7.6
LX = [SX - 4.2 + 1.2 * i for i in range(8)]
GLASS = mat("shglass", (0.55, 0.75, 0.9), rough=0.15); FRAME = mat("shframe", (0.15, 0.35, 0.75), rough=0.4)
box("sh_back", (SX, -8.75, 1.45), (10.4, 0.08, 2.3), GLASS)
box("sh_backf", (SX, -8.75, 2.65), (10.6, 0.14, 0.14), FRAME)
for x in (SX - 5.2, SX + 5.2, SX - 1.7, SX + 1.7): box(f"sh_post{x}", (x, -8.75, 2.0), (0.14, 0.14, 4.0), FRAME)
box("sh_roof", (SX, -8.1, 4.05), (11.0, 1.7, 0.16), FRAME)
box("sh_roofs", (SX, -8.1, 4.18), (11.0, 1.7, 0.1), C["snow"])
box("sh_bench", (SX, -8.4, 0.5), (8.0, 0.5, 0.1), C["wood"])
box("sh_road", (SX, -7.2, 0.035), (12.0, 3.4, 0.03), mat("pave", (0.55, 0.56, 0.6)))
# BUS sign
box("bs_pole", (SX + 5.9, -6.4, 1.5), (0.1, 0.1, 3.0), C["post"])
box("bs_sign", (SX + 5.9, -6.38, 2.75), (0.9, 0.05, 0.7), YEL)
text3d("bs_txt", "BUS", (SX + 5.9, -6.35, 2.75), 0.36, INKT, rot=(90, 0, 180), extrude=0.01)
# WAITING counter board (west end, faces the street)
BDX, BDY, BDZ = SX, -7.35, 3.5
for dx in (-0.5, 0.5): box(f"bd_hang{dx}", (BDX + dx, BDY, 4.0), (0.05, 0.05, 0.3), C["post"])
box("bd_panel", (BDX, BDY, BDZ), (1.7, 0.1, 0.9), mat("bdp", (0.04, 0.04, 0.05), rough=0.3))
box("bd_trim", (BDX, BDY + 0.01, BDZ + 0.47), (1.8, 0.12, 0.06), YEL)
LED = mat("led", (1.0, 0.55, 0.05), emit=9, ecol=(1.0, 0.5, 0.05))
text3d("bd_lab", "WAITING", (BDX + 0.4, BDY + 0.056, BDZ), 0.15, mat("ledw", (1, 1, 1), emit=3), rot=(90, 0, 180), extrude=0.003)
DIG = {}
for v in list(range(6, 21)):
    DIG[v] = text3d(f"bd_{v}", str(v), (BDX - 0.42, BDY + 0.056, BDZ - 0.02), 0.7, LED, rot=(90, 0, 180), extrude=0.004)
def board(t, v):
    for k, o in DIG.items(): o.hide_render = k != v; o.keyframe_insert("hide_render", frame=F(t))
# 11 YEARS pop-up sign
yrs = empty("yrs", OFF)
box("yrs_b", (0, 0, 0), (1.5, 0.06, 0.6), RED, yrs)
text3d("yrs_t", "11 YEARS", (0, 0.04, 0), 0.32, mat("yrsw", (1, 1, 1), emit=1.5), rot=(90, 0, 180), parent=yrs, extrude=0.01)

for o in bpy.data.objects:
    if o.name.startswith(("sh_roof", "sh_back", "bd_")): o.visible_shadow = False
def stage(t, spots):
    """spots: list of (person, (x, y), rz). Everyone else goes off-stage at t."""
    used = {id(p) for p, _, _ in spots}
    for p in CAST:
        if id(p) not in used: put(p, t, OFF, (0, 0, 0))
    for p, (x, y), rz in spots:
        stand(p, t, (x, y, 0), rz)

def line(t, people, xs=None, rz=math.pi, look=None):
    xs = xs or LX
    out = []
    for p, x in zip(people, xs):
        out.append((p, (x, LY), face_dir(x, LY, *look) if look else rz))
    return out

LINE8 = [crowd[0], st0, crowd[1], dobbs, st1, crowd[2], crowd[3], me]
A1CAM = [(SX + 3.6, -3.1, 1.5), (SX - 0.2, -7.6, 2.5)]
A1CAM2 = [(SX + 3.0, -3.6, 1.55), (SX - 0.2, -7.6, 2.5)]

# ===== A1 0-1.4 HOOK: eight blank faces at the bus stop staring at you; the board says 9 =====
stage(0, line(0, LINE8, look=(A1CAM[0][0], A1CAM[0][1])))
board(0, 9); vis(dob_snow, 0, True)

# ===== A2 1.4-3.18 drone swoop down to the stop =====
stage(1.4, line(1.4, LINE8) + [(crowd[8], (SX + 9, -6.2), face_dir(0, 0, -1, 0)), (crowd[9], (SX - 12, -1.0), face_dir(0, 0, 1, 0))])
walk(crowd[8], 1.4, 3.17, (SX + 9, -6.2, 0), (SX + 6.5, -6.2, 0), face_dir(0, 0, -1, 0), 0.34)
walk(crowd[9], 1.4, 3.17, (SX - 12, -1.0, 0), (SX - 9, -1.0, 0), face_dir(0, 0, 1, 0), 0.34)

# ===== B1 3.18-5.23 Mr. Dobbs counted six =====
L6 = [crowd[0], st0, crowd[1], st1, crowd[2], crowd[3]]
DBX, DBY = SX + 0.8, -0.3
stage(3.18, line(3.18, L6) + [(dobbs, (DBX, DBY), 0)])
board(3.18, 6); vis(dob_snow, 3.18, False)
pose(dobbs, "armR", 3.4, -88, 0, 30)
for k_, tt in enumerate([3.7, 4.0, 4.3, 4.6, 4.9, 5.2]): pose(dobbs, "armR", tt, -88, 0, 30 - k_ * 12)
pose(dobbs, "head", 3.4, 0, 0, 20); pose(dobbs, "head", 5.1, 0, 0, -20)
fill(3.18, 5.23, (DBX + 1.5, -2.0, 3.0), 120)

# ===== B2 5.23-6.64 then he counted again =====
stage(5.23, [(dobbs, (DBX, DBY), 0)]); set_expr(dobbs, 5.23, "worried")
pose(dobbs, "armR", 5.23, -88, 0, 30)
for k_, tt in enumerate([5.5, 5.75, 6.0, 6.25, 6.5]): pose(dobbs, "armR", tt, -88, 0, 30 - k_ * 14)
pose(dobbs, "head", 5.23, 0, 0, 15); pose(dobbs, "head", 6.5, 0, 0, -15)
fill(5.23, 6.64, (DBX, -2.4, 2.6), 160)

# ===== B3 6.64-7.37 Seven. (he is the seventh) / B4 7.37-10.31 waiting for eleven years =====
L7 = L6 + [dobbs]
stage(6.64, line(6.64, L7)); board(6.64, 7); vis(dob_snow, 6.64, True); set_expr(dobbs, 6.64, "neutral")
for i, p in enumerate(L6): pose(p, "head", 6.64, 0, 0, 0); pose(p, "head", 6.9, 0, 0, -22)  # all glance at him
fill(6.64, 10.31, (SX + 1.0, -3.0, 3.2), 260)
stage(7.37, line(7.37, L7))
for f_, s_ in ((F(8.0), 0.01), (F(8.2), 1.2), (F(8.35), 1.0)):
    yrs.location = (LX[6] - 1.0, -7.1, 3.25); yrs.scale = (s_, s_, s_); yrs.keyframe_insert("location", frame=f_); yrs.keyframe_insert("scale", frame=f_)
yrs.location = OFF; yrs.keyframe_insert("location", frame=F(10.31))
yrs.location = OFF; yrs.keyframe_insert("location", frame=1)

# ===== C1 10.31-12.94 Mrs. Reyes counted from her front porch =====
RX, RY = -34.0, 3.9            # house hN-36: door at x=-34.4, front wall y=5
L7b = [crowd[0], st0, crowd[1], dobbs, crowd[2], crowd[3], crowd[4]]
stage(10.31, line(10.31, L7b) + [(reyes, (RX, RY), 0.15)]); board(10.31, 7)
for k_, tt in enumerate([10.5, 10.8, 11.1, 11.4, 11.7, 12.0, 12.3, 12.6]):
    pose(reyes, "armR", tt, -84, 0, 25 - k_ * 7)
fill(10.31, 12.94, (RX + 1.5, 1.0, 3.0), 200)

# ===== C2 12.94-13.87 "Eight." (board close-up) =====
board(13.05, 8)
fill(12.94, 13.87, (BDX, -4.5, 3.0), 60)

# ===== C3 13.87-16.7 the eighth one was standing right behind her =====
stage(13.87, [(reyes, (RX + 0.25, RY - 0.2), 0), (st1, (RX - 0.45, 4.95), 0)])
pose(reyes, "armR", 13.87, -84, 0, -20); pose(reyes, "armR", 14.6, -10)
door_open(HOUSES["hN-36"]["door"], 13.87, True, 0.9, 110)
HOUSES["hN-36"]["door"].rotation_euler = (0, 0, 0); HOUSES["hN-36"]["door"].keyframe_insert("rotation_euler", frame=1)
r_ = st1["root"]
for tt, loc, lean in ((13.87, (RX - 0.45, 4.95, 0), 0), (14.5, (RX - 0.45, 4.95, 0), 0), (15.4, (RX - 0.15, 4.55, 0), -10), (16.69, (RX - 0.05, 4.45, 0), -12)):
    r_.location = loc; r_.rotation_euler = (math.radians(lean), 0, 0); r_.keyframe_insert("location", frame=F(tt)); r_.keyframe_insert("rotation_euler", frame=F(tt))
pose(st1, "head", 14.6, 0, 0, 0); pose(st1, "head", 15.6, 0, 18, 0)
pose(reyes, "head", 15.3, 0, 0, 0); pose(reyes, "head", 15.65, 0, 0, -70)
set_expr(reyes, 15.55, "O")
fill(13.87, 16.7, (RX + 0.4, 2.2, 3.0), 160)

# ===== D1 16.7-18.3 Pastor Bell: "silly rule" / 18.3-19.84 he counted twenty =====
L9 = [crowd[0], st0, crowd[1], dobbs, st1, crowd[2], crowd[3], crowd[4], crowd[5]]
X9 = [SX - 4.0 + 1.0 * i for i in range(9)]
BLX, BLY = SX + 7.8, -5.6
D1CAM = (SX + 7.0, -3.2, 2.4)
stage(16.7, line(16.7, L9, X9) + [(bell, (BLX, BLY), face_dir(BLX, BLY, D1CAM[0], D1CAM[1]))]); board(16.7, 9)
talk(bell, 16.75, 18.2, per=0.11)
pose(bell, "armR", 16.9, -60, 0, -30); pose(bell, "armR", 17.2, -60, 0, 10); pose(bell, "armR", 17.5, -60, 0, -30); pose(bell, "armR", 17.8, -60, 0, 10)
pose(bell, "head", 16.7, 0, 0, 0); pose(bell, "head", 17.4, 8, 10, 0); pose(bell, "head", 18.1, 0, 0, 0)
fill(16.7, 18.3, (BLX - 0.5, -3.4, 2.8), 220)
stand(bell, 18.3, (SX + 5.2, -5.4, 0), face_dir(SX + 5.2, -5.4, SX, LY))
for k_ in range(10):
    tt = 18.45 + k_ * 0.13; pose(bell, "armR", tt, -88, 0, 25 - (k_ % 5) * 12)
    board(tt + 0.05, 11 + k_)
board(18.45, 10)
fill(18.3, 19.84, (BLX + 1.5, -3.0, 3.0), 220)

# ===== D2 19.84-22.42 the bus stop only fits nine =====
stage(19.84, line(19.84, L9, X9)); board(19.84, 20)
for i, p in enumerate(L9): idle(p, 19.9, 22.4, math.pi, 1.4, 0.5, i)
fill(19.84, 22.42, (SX - 3.0, -3.5, 3.2), 260)

# ===== D3 22.42-25.04 the rest were standing on his lawn =====
HB = HOUSES["hN12"]; BDX2 = 13.6
LAWN = crowd[6:16] + [st2]
LP = [(8.4, 2.0), (9.8, 3.2), (10.8, 1.6), (11.6, 2.6), (12.6, 1.4), (15.4, 3.0), (15.6, 1.5), (16.8, 2.4), (18.0, 1.6), (9.3, 1.2), (14.4, 1.5)]
spots = [(p, xy, face_dir(xy[0], xy[1], BDX2, 4.6)) for p, xy in zip(LAWN, LP)] + [(bell, (BDX2, 4.35), 0)]
stage(22.42, spots[:-1]); stand(bell, 23.7, (BDX2, 4.35, 0), 0); set_expr(bell, 22.42, "O")
door_open(HB["door"], 22.3, True, 0.05, 105); HB["door"].rotation_euler = (0, 0, 0); HB["door"].keyframe_insert("rotation_euler", frame=1)
for i, p in enumerate(LAWN): idle(p, 22.45, 25.0, face_dir(LP[i][0], LP[i][1], BDX2, 4.6), 0.5, 0.7, i)
arms(bell, 22.42, -20, 12)
fill(22.42, 25.04, (13.0, 0.0, 3.0), 300)

# ===== E1 25.04-26.4 Milo walks up / 26.4-28.43 Milo counts them, out loud =====
LINE8b = [crowd[0], st0, crowd[1], dobbs, st1, crowd[2], crowd[3], crowd[4]]
stage(25.04, line(25.04, LINE8b) + [(milo, (SX + 11, -5.4), face_dir(0, 0, -1, 0))]); board(25.04, 8)
walk(milo, 25.04, 26.39, (SX + 11, -5.4, 0), (SX + 7.0, -5.4, 0), face_dir(0, 0, -1, 0), 0.34)
MX, MY = SX + 0.6, -5.1
WEST = face_dir(0, 0, -1, 0)
stage(26.4, line(26.4, LINE8b) + [(milo, (SX + 5.0, -6.2), WEST)])
walk(milo, 26.4, 28.42, (SX + 5.0, -6.2, 0), (SX - 3.0, -6.2, 0), WEST, 0.5, arms_=False)
for k_, tt in enumerate([26.5, 26.75, 27.0, 27.25, 27.5, 27.75, 28.0, 28.25]):
    pose(milo, "armR", tt, -85, 0, 72); pose(milo, "armR", tt + 0.12, -80, 0, 62); pose(milo, "head", tt, 0, 0, 45)
    p = LINE8b[7 - k_]; pose(p, "head", tt, 0, 0, 0); pose(p, "head", tt + 0.12, -14, 0, 0)  # flinch
fill(26.4, 28.43, (SX + 3.5, -2.6, 3.0), 260); fill(25.04, 26.4, (SX + 6, -3.0, 1.5), 260)

# ===== E2 28.43-30.99 every morning there's one less =====
stage(28.43, line(28.43, LINE8b) + [(milo, (SX - 3.0, -6.2), face_dir(0, 0, 1, 0))])
pose(milo, "armR", 28.43, -85, 0, 0)
set_expr(crowd[4], 28.55, "O")
r_ = crowd[4]["root"]
for tt, loc in ((28.43, (LX[7], LY, 0)), (28.6, (LX[7], LY, 0.35)), (28.75, (LX[7] + 0.4, LY, 0))):
    r_.location = loc; r_.keyframe_insert("location", frame=F(tt))
walk(crowd[4], 28.8, 30.0, (LX[7] + 0.4, LY + 1.0, 0), (LX[7] + 9, LY + 1.4, 0), face_dir(0, 0, 1, 0), 0.2)
put(crowd[4], 30.01, OFF, (0, 0, 0))
board(29.5, 7)
for i, p in enumerate(LINE8b[:7]): idle(p, 28.5, 30.9, math.pi, 1.0, 0.6, i)
fill(28.43, 30.99, (SX + 1.0, -2.0, 3.2), 260)

# ===== F1 30.99-33.85 I walked past the bus stop, I didn't count =====
L7c = LINE8b[:7]
MIX, MIY = SX + 5.6, -5.3
ME_A, ME_B = SX - 7.5, SX + 2.6
stage(30.99, line(30.99, L7c) + [(milo, (MIX, MIY), 0), (me, (ME_A, -6.0), face_dir(0, 0, 1, 0))]); board(30.99, 7)
walk(me, 30.99, 34.2, (ME_A, -6.0, 0), (ME_B, -6.0, 0), face_dir(0, 0, 1, 0), 0.32)
set_expr(me, 32.4, "worried")
def mex(t): return ME_A + (ME_B - ME_A) * min(1, max(0, (t - 30.99) / (34.2 - 30.99)))
fill(30.99, 33.85, (SX - 1, -3.0, 3.0), 240)

# ===== F2 33.85-36.4 Milo looked right at me =====
stand(me, 34.21, (ME_B, -6.0, 0), face_dir(0, 0, 1, 0)); set_expr(me, 34.21, "worried")
pose(milo, "head", 33.85, 0, 0, 0)
put(milo, 33.85, (MIX, MIY, 0), (0, 0, 0)); put(milo, 35.0, (MIX, MIY, 0), (0, 0, 0)); put(milo, 35.6, (MIX, MIY, 0), (0, 0, face_dir(MIX, MIY, ME_B, -6.0)))
pose(milo, "armR", 35.5, 0); pose(milo, "armR", 35.9, -90, 0, -10)
eyes = [bpy.data.objects[f"milo_eye{sx}"] for sx in (-0.15, 0.15)]
for o in eyes:
    for tt, s_ in ((35.2, 1.0), (35.6, 1.4), (38.6, 1.4)):
        o.scale = (s_, 1, s_); o.keyframe_insert("scale", frame=F(tt))
fill(33.85, 36.4, (MIX - 1.5, -3.2, 2.5), 200)

# ===== F3 36.4-37.3 my face / 37.3-38.67 the board: 8 =====
set_expr(me, 36.4, "O")
fill(36.4, 37.3, (ME_B + 1.6, -4.4, 2.6), 200)
board(37.55, 8)
fill(37.3, 38.67, (BDX, -4.5, 3.0), 60)

# ===== G 38.67-46.5 FINAL: I'm in the line. Go back and count them. The board ticks to 9. =====
stage(38.67, line(38.67, LINE8, rz=math.pi)); board(38.67, 8); set_expr(me, 38.67, "neutral")
for i, p in enumerate(LINE8):
    rz1 = face_dir(LX[i], LY, A1CAM[0][0], A1CAM[0][1])
    put(p, 39.3 + 0.12 * i, (LX[i], LY, 0), (0, 0, math.pi)); put(p, 40.1 + 0.12 * i, (LX[i], LY, 0), (0, 0, rz1))
board(41.4, 9)
fill(38.67, DUR + 1, (SX - 6.0, -3.5, 3.0), 160)
fill(0, 1.4, (SX - 6.0, -3.5, 3.0), 160)
fill(1.4, 3.18, (SX + 2.0, -2.0, 4.0), 150)

# ---------- blinks, idles ----------
for i, n in enumerate(["dobbs", "reyes", "bell", "me"] + [f"cr{k}" for k in range(16)]): blinks(n, seed=i)
blinks("milo", 0.9, DUR, seed=77)
for i, p in enumerate(LINE8):
    idle(p, 0.05, 1.39, face_dir(LX[i], LY, A1CAM[0][0], A1CAM[0][1]), 0.6, 0.7, i)
    idle(p, 40.6 + 0.12 * i, DUR, face_dir(LX[i], LY, A1CAM[0][0], A1CAM[0][1]), 0.6, 0.7, i)
idle(reyes, 10.35, 12.9, 0.15, 0.8); idle(dobbs, 7.4, 10.3, math.pi, 0.5, 0.8)

def follow(t0, t1, dx, y, z, ty, tz, n=6):
    out = []
    for k in range(n + 1):
        t = t0 + (t1 - t0) * k / n; x = mex(t)
        out.append((t, (x + dx, y, z), (x + (0.6 if dx < 0 else dx * 0.2), ty, tz)))
    return out

SHOTS = {
    "A1": (0.0, 1.4, [(0, *A1CAM), (1.4, *A1CAM2)], 26),
    "A2": (1.4, 3.18, [(1.4, (SX + 16.0, 22.0, 22.0), (SX, LY, 0.5)), (2.4, (SX + 6.0, 4.0, 8.0), (SX, LY, 1.2)), (3.18, (SX + 1.0, -2.0, 2.8), (SX, LY, 1.8))], 24),
    "B1": (3.18, 5.23, [(3.18, (DBX + 2.7, 3.4, 3.0), (SX - 1.2, LY, 1.5)), (5.23, (DBX + 2.4, 3.0, 2.9), (SX - 1.2, LY, 1.5))], 24),
    "B2": (5.23, 6.64, [(5.23, (DBX + 0.3, -2.2, 2.35), (DBX, DBY, 2.35)), (6.64, (DBX + 0.25, -1.8, 2.38), (DBX, DBY, 2.38))], 30),
    "B3": (6.64, 7.37, [(6.64, (SX - 0.6, -0.4, 2.7), (SX - 0.6, LY, 1.7)), (7.37, (SX - 0.6, -0.9, 2.65), (SX - 0.6, LY, 1.7))], 18),
    "B4": (7.37, 10.31, [(7.37, (LX[6] + 0.3, -4.0, 2.5), (LX[6] + 0.4, LY, 2.55)), (10.31, (LX[6] + 0.25, -5.2, 2.45), (LX[6] + 0.35, LY, 2.6))], 26),
    "C1a": (10.31, 11.6, [(10.31, (RX + 1.9, 4.7, 3.4), (SX - 1.0, LY, 1.0)), (11.6, (RX + 1.8, 4.6, 3.35), (SX - 1.0, LY, 1.0))], 24),
    "C1b": (11.6, 12.94, [(11.6, (RX + 0.4, 1.4, 2.35), (RX, RY, 2.4)), (12.94, (RX + 0.35, 1.7, 2.35), (RX, RY, 2.4))], 30),
    "C2": (12.94, 13.87, [(12.94, (BDX - 0.1, -4.6, BDZ + 0.15), (BDX, BDY, BDZ)), (13.87, (BDX - 0.05, -5.0, BDZ + 0.1), (BDX, BDY, BDZ))], 30),
    "C3a": (13.87, 15.3, [(13.87, (RX + 0.1, 1.7, 2.45), (RX - 0.05, 4.4, 2.6)), (15.3, (RX + 0.05, 2.1, 2.5), (RX - 0.05, 4.4, 2.65))], 28),
    "C3b": (15.3, 16.7, [(15.3, (RX - 1.0, 2.1, 2.5), (RX - 0.1, 4.2, 2.5)), (16.7, (RX - 0.85, 2.4, 2.5), (RX - 0.1, 4.2, 2.5))], 28),
    "D1a": (16.7, 18.3, [(16.7, D1CAM, (BLX, BLY, 2.3)), (18.3, (D1CAM[0] + 0.2, D1CAM[1] - 0.4, 2.4), (BLX, BLY, 2.3))], 28),
    "D1b": (18.3, 19.84, [(18.3, (SX + 6.6, -3.7, 2.7), (SX - 1.0, LY, 1.8)), (19.84, (SX + 6.2, -4.0, 2.6), (SX - 1.0, LY, 1.8))], 24),
    "D2": (19.84, 22.42, [(19.84, (SX - 6.2, -3.4, 2.4), (SX + 0.3, LY, 1.9)), (22.42, (SX - 5.6, -3.9, 2.35), (SX + 0.3, LY, 1.9))], 22),
    "D3a": (22.42, 23.7, [(22.42, (BDX2 + 0.1, 4.55, 2.5), (12.8, -1.0, 1.1)), (23.7, (BDX2 + 0.1, 4.35, 2.45), (12.8, -1.0, 1.1))], 22),
    "D3b": (23.7, 25.04, [(23.7, (13.0, -3.0, 4.5), (13.0, 3.0, 1.6)), (25.04, (13.0, -5.5, 6.5), (13.0, 3.0, 1.8))], 22),
    "E1a": (25.04, 26.4, [(25.04, (SX + 7.0, -3.9, 0.5), (SX + 10.0, -5.4, 2.2)), (26.4, (SX + 5.2, -3.6, 0.55), (SX + 7.6, -5.4, 2.3))], 22),
    "E1b": (26.4, 28.43, [(26.4, (SX - 6.6, -5.0, 2.3), (SX + 2.5, -6.6, 1.9)), (28.43, (SX - 6.0, -5.1, 2.3), (SX + 1.0, -6.6, 1.9))], 24),
    "E2": (28.43, 30.99, [(28.43, (SX + 1.5, -1.2, 3.2), (SX + 1.5, -7.0, 1.3)), (30.99, (SX + 1.9, -1.6, 3.1), (SX + 2.2, -7.0, 1.3))], 20),
    "F1a": (30.99, 32.4, follow(30.99, 32.4, -0.6, -2.4, 2.2, -6.6, 1.8)),
    "F1b": (32.4, 33.85, follow(32.4, 33.85, 2.8, -5.6, 2.3, -6.0, 2.3)),
    "F2": (33.85, 36.4, [(33.85, (mex(33.85), -6.05, 2.4), (MIX, MIY, 2.2)), (34.2, (ME_B, -6.05, 2.4), (MIX, MIY, 2.3)), (36.4, (ME_B + 0.6, -5.95, 2.38), (MIX, MIY, 2.35))], 34),
    "F3a": (36.4, 37.3, [(36.4, (ME_B + 1.7, -6.3, 2.35), (ME_B, -6.0, 2.4)), (37.3, (ME_B + 1.45, -6.25, 2.38), (ME_B, -6.0, 2.4))], 30),
    "F3b": (37.3, 38.67, [(37.3, (BDX - 0.1, -4.6, BDZ + 0.15), (BDX, BDY, BDZ)), (38.67, (BDX - 0.05, -5.1, BDZ + 0.1), (BDX, BDY, BDZ))], 30),
    "G": (38.67, DUR, [(38.67, *A1CAM2), (DUR, *A1CAM)], 26),
}
for k_ in ("F1a", "F1b"): SHOTS[k_] = (*SHOTS[k_], 24)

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
    prev = None
    for t, loc, tgt in keys:
        o.location = loc
        q = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
        prev = q.to_euler("XYZ", prev) if prev is not None else q.to_euler()
        o.rotation_euler = prev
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
