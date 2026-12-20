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
# ================= EPISODE: NEVER TELL THE NEW NEIGHBOR YOUR NAME =================
DUR = 48.5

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
ORANGE = mat("orange", (1.0, 0.42, 0.05)); BLUEJ = mat("bluej", (0.1, 0.25, 0.6)); PURPLE = mat("purple", (0.5, 0.15, 0.65))
PLAID = mat("plaid", (0.75, 0.06, 0.05)); TEAL = mat("teal", (0.0, 0.6, 0.6)); JEANS = mat("jeans", (0.1, 0.18, 0.4))
TAGW = mat("tagw", (0.97, 0.97, 0.95), rough=0.5); TAGR = mat("tagr", (0.85, 0.05, 0.05)); INKT = mat("inkt", (0.02, 0.02, 0.03))

def name_tag(p, n, label):
    t = p["root"]
    box(n + "_tag", (0.24, -0.262, 1.72), (0.36, 0.02, 0.26), TAGW, t)
    box(n + "_tagr", (0.24, -0.274, 1.81), (0.36, 0.012, 0.07), TAGR, t)
    objs = [bpy.data.objects[n + "_tag"], bpy.data.objects[n + "_tagr"]]
    if label: objs.append(text3d(n + "_tagt", label, (0.24, -0.278, 1.69), 0.1, INKT, parent=t, extrude=0.004))
    return objs

# the new neighbor: pale, pastel dress, blonde bun, huge grin, black unblinking eyes
PALE = mat("pale", (0.72, 0.52, 0.44)); PINK = mat("pink", (0.98, 0.6, 0.72)); BLOND = mat("blond", (0.95, 0.78, 0.35))
nb = person("nb", PINK, mat("nbP", (0.95, 0.95, 0.95)), BLOND, "grin", bun=True, skin=PALE, hl=False)
box("nb_skirt", (0, 0, 0.82), (1.15, 0.7, 0.5), PINK, nb["root"])
for sx in (-0.15, 0.15): bpy.data.objects[f"nb_eye{sx}"].scale = (1.25, 1, 1.25)
nb_tag = name_tag(nb, "nb", "ROSA")
# pie held in both hands, tilted toward whoever she is facing
pie = empty("pie", (0, -0.9, 1.62), nb["root"]); pie.rotation_euler = (math.radians(68), 0, 0)
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.34, depth=0.12, location=(0, 0, 0)); o = bpy.context.active_object; o.name = "pie_crust"; o.parent = pie; o.data.materials.append(mat("crust", (0.78, 0.5, 0.2)))
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.29, depth=0.04, location=(0, 0, 0.06)); o = bpy.context.active_object; o.name = "pie_top"; o.parent = pie; o.data.materials.append(mat("cream", (0.98, 0.93, 0.82)))
pie_txt = text3d("pie_txt", "HI SAM", (0, 0.0, 0.085), 0.15, mat("icing", (0.9, 0.05, 0.1), rough=0.3), rot=(0, 0, 0), parent=pie, extrude=0.012)
pie_objs = kids_of(pie)

kemp = person("kemp", ORANGE, BLUEJ, BROWN, "smile")
kemp2 = person("kemp2", ORANGE, BLUEJ, BROWN, "smile", hl=False)
for k_ in ("kemp", "kemp2"): box(k_ + "_must", (0, -0.34, 0.29), (0.38, 0.04, 0.07), BROWN, bpy.data.objects[k_ + "_headp"])
mrsk = person("mrsk", mat("grn", (0.2, 0.72, 0.4)), mat("mrskP", (0.3, 0.25, 0.2)), mat("redh", (0.7, 0.2, 0.05)), "worried", bun=True)
box("mrsk_skirt", (0, 0, 0.82), (1.15, 0.7, 0.5), mat("grn", (0.2, 0.72, 0.4)), mrsk["root"])
alv = person("alv", PURPLE, mat("alvP", (0.25, 0.2, 0.3)), GRAY, "smile", bun=True)
box("alv_glasses", (0, -0.345, 0.44), (0.5, 0.02, 0.05), C["black"], alv["head"])
alv_tag = name_tag(alv, "alv", "")
qm = text3d("qmark", "?", (0, 0, 0), 0.9, mat("qm", (1.0, 0.85, 0.05), emit=1.2), extrude=0.08)
bros = []
for i, bc in enumerate([(0.9, 0.75, 0.1), (0.15, 0.35, 0.9)]):
    b = person(f"hb{i}", PLAID, mat(f"hbP{i}", (0.2, 0.15, 0.1)), BROWN, "smile")
    box(f"hb{i}_cap", (0, 0, 0.78), (0.74, 0.7, 0.22), mat(f"hbc{i}", bc), b["head"])
    box(f"hb{i}_brim", (0, -0.42, 0.7), (0.7, 0.3, 0.06), mat(f"hbc{i}", bc), b["head"])
    bros.append(b)
me = person("me", TEAL, JEANS, DARKH, "neutral")
box("me_hood", (0, 0.32, 0.3), (0.8, 0.12, 0.6), TEAL, me["head"])

MS = mat("miloS", (1.0, 0.8, 0.05), rough=0.35); MP = mat("miloP", (0.04, 0.04, 0.05)); MRED = mat("red", (0.8, 0.03, 0.03))
def make_milo(name):
    m = char(name, MS, MP, head=C["black"])
    for sx in (-0.15, 0.15): box(f"{name}_eye{sx}", (sx, -0.335, 0.42), (0.13, 0.03, 0.15), C["eye"], m["head"])
    box(name + "_beanie", (0, 0, 0.78), (0.76, 0.72, 0.3), MRED, m["head"])
    box(name + "_hood", (0, 0.32, 0.35), (0.86, 0.3, 0.8), MS, m["head"])
    box(name + "_coat", (0, 0, 0.8), (1.12, 0.62, 0.75), MS, m["root"])
    return m
milo = make_milo("milo")

EXTRA_C = [((0.9, 0.2, 0.5), (0.2, 0.2, 0.3), DARKH), ((0.2, 0.7, 0.9), (0.3, 0.2, 0.1), BROWN), ((0.95, 0.85, 0.2), (0.1, 0.1, 0.2), mat("blondx", (0.85, 0.65, 0.2))),
           ((0.45, 0.8, 0.25), (0.2, 0.2, 0.25), mat("redhx", (0.6, 0.15, 0.05))), ((0.95, 0.5, 0.1), (0.15, 0.15, 0.2), GRAY), ((0.7, 0.3, 0.9), (0.15, 0.15, 0.2), DARKH)]
crowd = [person(f"cr{i}", mat(f"crS{i}", s), mat(f"crP{i}", pn), h, ["smile", "neutral", "O", "smile", "neutral", "smile"][i], bun=i % 2 == 1) for i, (s, pn, h) in enumerate(EXTRA_C)]

CAST = [nb, kemp, kemp2, mrsk, alv, me, milo] + bros + crowd
for p in CAST: put(p, 0, OFF, (0, 0, 0))
qm.location = OFF; qm.keyframe_insert("location", frame=1)

# ---------- props ----------
GLS = mat("carglass", (0.2, 0.35, 0.5), rough=0.1)
def truck(name, x, y, rz=0.0):
    r = empty(name, (x, y, 0)); r.rotation_euler = (0, 0, rz)
    TW = mat("truckw", (0.97, 0.97, 0.97), rough=0.5); TO = mat("trucko", (1.0, 0.45, 0.05))
    box(name + "_box", (-1.2, 0, 2.0), (5.0, 2.5, 3.0), TW, r)
    box(name + "_str", (-1.2, -1.27, 1.6), (5.0, 0.04, 0.5), TO, r); box(name + "_str2", (-1.2, 1.27, 1.6), (5.0, 0.04, 0.5), TO, r)
    box(name + "_cab", (2.2, 0, 1.4), (1.8, 2.4, 2.0), TO, r)
    box(name + "_ws", (3.11, 0, 1.75), (0.04, 2.0, 0.8), GLS, r)
    for dx in (-2.6, 0.2, 2.3):
        for dy in (-1.2, 1.2): box(f"{name}_wh{dx}{dy}", (dx, dy, 0.45), (0.9, 0.3, 0.9), C["black"], r)
    for sg, yy in ((1, -1.29), (-1, 1.29)):
        t = text3d(f"{name}_txt{sg}", "MOVING", (-1.2, yy, 2.6), 0.62, mat("trk_t", (0.1, 0.25, 0.8)), rot=(90, 0, 0 if sg == 1 else 180), parent=r, extrude=0.02)
    return r
trk = truck("trk", -4.5, -1.7)
trk2 = truck("trk2", 33.0, -0.9)
# boxes on the neighbor's lawn
for i, (bx, by) in enumerate([(-0.6, 3.6), (-0.1, 3.4), (-0.35, 3.5)]):
    box(f"mbx{i}", (bx, by, 0.3 + (0.6 if i == 2 else 0)), (0.7, 0.6, 0.6), mat("cardb", (0.75, 0.55, 0.32)))
WELC = text3d("welcome", "WELCOME!", (0.0, 5.05, 4.0), 0.55, mat("welc", (0.9, 0.1, 0.4)), rot=(90, 0, 0))
box("welc_b", (0.0, 5.03, 4.0), (3.6, 0.04, 0.8), mat("welcb", (1, 0.95, 0.7)))

def mailbox(name, x, y, label, rz=0.0):
    r = empty(name, (x, y, 0)); r.rotation_euler = (0, 0, rz)
    box(name + "_post", (0, 0, 0.6), (0.14, 0.14, 1.2), C["wood"], r)
    box(name + "_box", (0, 0.1, 1.3), (0.5, 0.9, 0.45), mat("mbx", (0.15, 0.3, 0.75), rough=0.4), r)
    box(name + "_flag", (0.3, 0.3, 1.5), (0.04, 0.08, 0.4), TAGR, r)
    box(name + "_plate", (0, -0.12, 0.85), (0.7, 0.04, 0.3), TAGW, r)
    text3d(name + "_lab", label, (0, -0.145, 0.85), 0.2, INKT, parent=r, extrude=0.005)
    return r
mailbox("mbMe", 36.6, -7.35, "SAM", rz=math.pi)

# FOR SALE sign with 9 YEARS rider in front of the Pruitt house (hS-24 -> x=-18)
PX_, PY_ = -14.6, -8.7
box("fs_post", (PX_, PY_, 0.9), (0.12, 0.12, 1.8), C["wood"])
box("fs_arm", (PX_ + 0.7, PY_, 1.75), (1.5, 0.1, 0.1), C["wood"])
box("fs_b", (PX_ + 0.8, PY_, 1.2), (1.4, 0.05, 0.85), TAGW)
text3d("fs_t", "FOR\nSALE", (PX_ + 0.8, PY_ + 0.04, 1.2), 0.32, TAGR, rot=(90, 0, 180), extrude=0.01)
box("fs_r", (PX_ + 0.8, PY_, 0.55), (1.3, 0.05, 0.35), mat("rider", (1.0, 0.85, 0.1)))
text3d("fs_rt", "9 YEARS", (PX_ + 0.8, PY_ + 0.035, 0.55), 0.22, INKT, rot=(90, 0, 180), extrude=0.01)

# ===== A1 0-1.4 HOOK  &  F3 42.37-48.5 final: neighbor on MY porch holding the pie =====
NBX, NBY = 0.0, 4.1          # her porch (hN0)
MEX = 36.0                   # my house hS30 -> x=36, door x=37.6, front y=-11
PORCH = (MEX + 1.6, -9.0, 0)
def nb_pie_pose(t):
    arms(nb, t, -75, 8); pose(nb, "head", t, -4)
stand(nb, 0, PORCH, 0); nb_pie_pose(0)
vis(pie_objs, 0, True)
fill(0, 1.4, (MEX + 1.6, -11.6, 3.2), 45)

# ===== A2 1.4-2.9 drone swoop down to the moving truck and her house =====
stand(nb, 1.4, (NBX + 1.6, NBY, 0), 0); pose(nb, "armR", 1.4, -150, 0, 0)
for k_, tt in enumerate([1.6, 1.9, 2.2, 2.5, 2.8]): pose(nb, "armR", tt, -150, 0, 18 if k_ % 2 == 0 else -18)
vis(pie_objs, 1.4, False)
for i, (p, (x, y), wk) in enumerate(zip(crowd[:4], [(-8, -6.6), (6, -6.6), (-12, 0.2), (9, 0.3)], [1, -1, 1, -1])):
    walk(p, 1.4, 2.9, (x, y, 0), (x + 2.2 * wk, y, 0), face_dir(0, 0, wk, 0), step=0.36)
    put(p, 2.9, OFF, (0, 0, 0))

# ===== B1 2.9-4.4 Mr. Kemp told her his =====
KPX, KPY = NBX + 1.6, 2.55
stand(nb, 2.9, (NBX + 1.6, NBY, 0), 0); arms(nb, 2.9, -8, 6)
stand(kemp, 2.9, (KPX, KPY, 0), math.pi); pose(kemp, "armR", 2.9, -70); pose(nb, "armR", 2.9, -70)
for k_, tt in enumerate([3.1, 3.3, 3.5, 3.7, 3.9]):
    pose(kemp, "armR", tt, -70 + (8 if k_ % 2 == 0 else -8)); pose(nb, "armR", tt, -70 + (8 if k_ % 2 == 0 else -8))
talk(kemp, 3.25, 4.35)
fill(2.9, 4.4, (KPX + 2.5, 0.0, 3.0), 120); fill(2.9, 5.85, (KPX + 0.8, 3.6, 2.6), 160)

# ===== B2 4.4-5.85 just to be polite =====
pose(kemp, "armR", 4.4, -150, 0, 0); pose(kemp, "armR", 4.7, -150, 0, 15); pose(kemp, "armR", 5.0, -150, 0, -15); pose(kemp, "armR", 5.3, -150, 0, 10)
pose(nb, "armR", 4.4, 0); pose(kemp, "head", 4.4, 0, 0, 0); pose(kemp, "head", 5.2, 0, 0, -8)
talk(kemp, 4.65, 5.6)
nbh = bpy.data.objects["nb_headp"]
for f_, s_ in ((F(4.4), 1.0), (F(5.3), 1.0), (F(5.7), 1.15)): nbh.scale = (s_, s_, s_); nbh.keyframe_insert("scale", frame=f_)
nbh.scale = (1, 1, 1); nbh.keyframe_insert("scale", frame=F(5.85))
fill(4.4, 5.85, (KPX + 3.5, 0.5, 2.8), 110)
put(kemp, 5.85, OFF, (0, 0, 0))

# ===== B3 5.85-7.5 now there are two Mr. Kemps / B4 7.5-9.07 only one blinks =====
KX = 12.0
stand(kemp, 5.85, (KX - 0.75, 2.9, 0), 0); stand(kemp2, 5.85, (KX + 0.75, 2.9, 0), 0)
pose(kemp, "head", 6.3, 0, 0, -15); pose(kemp, "head", 6.9, 0, 0, 0)
idle(kemp, 5.9, 9.07, 0, 1.4, 0.55, 0); idle(kemp2, 5.9, 9.07, 0, 0.0, 0.55, 0)  # kemp2 is unnaturally still
fill(5.85, 9.07, (KX, -3.0, 3.2), 140)

# ===== B5 9.07-11.95 his wife isn't sure which one she kept =====
stand(mrsk, 9.07, (KX + 1.6, 4.2, 0), 0)
for k_, (tt, a) in enumerate([(9.4, 28), (10.0, -28), (10.6, 28), (11.2, -28), (11.7, 0)]): pose(mrsk, "head", tt, 0, 0, a)
arms(mrsk, 9.07, -25, 15)
for p in (kemp, kemp2): pass
stand(kemp, 9.07, (KX - 1.6, 2.6, 0), face_dir(KX - 1.6, 2.6, KX + 1.6, 4.2)); stand(kemp2, 9.07, (KX + 3.6, 2.4, 0), face_dir(KX + 3.6, 2.4, KX + 1.6, 4.2))
fill(9.07, 11.95, (KX + 1.6, 0.5, 3.0), 120)
for p in (kemp, kemp2, mrsk): put(p, 11.95, OFF, (0, 0, 0))

# ===== C1 11.95-14.67 Mrs. Alvarez told her first name =====
stand(alv, 11.95, (KPX, KPY, 0), math.pi); arms(alv, 11.95, -20, 10)
stand(nb, 11.95, (NBX + 1.6, NBY, 0), 0); arms(nb, 11.95, -8, 6)
talk(alv, 12.0, 13.25)
r_ = nb["root"]
for tt, lx in ((13.3, 0), (14.0, -14), (14.66, -14)):
    r_.rotation_euler = (math.radians(lx), 0, 0); r_.keyframe_insert("rotation_euler", frame=F(tt))
pose(nb, "head", 13.3, 0, 0, 0); pose(nb, "head", 14.2, -6, 14, 0)
fill(11.95, 14.67, (KPX + 2.5, 0.5, 3.0), 110)
# her name tag: hidden until she has taken the name (but visible in the hook/final shots)
vis(nb_tag, 0, True); vis(nb_tag, 1.4, False); vis(nb_tag, 14.67, True)

# ===== C2 14.67-17.32 the neighbor's name tag says ROSA =====
stand(nb, 14.67, (NBX + 1.6, NBY, 0), 0); arms(nb, 14.67, -5, 6)
pose(nb, "head", 14.67, 0); pose(nb, "head", 16.9, -8, 0, 10)
fill(14.67, 17.32, (NBX + 2.2, 1.5, 2.2), 150)
put(alv, 14.67, OFF, (0, 0, 0))

# ===== C3 17.32-20.44 Mrs. Alvarez can't remember who that is =====
AX = -11.0
stand(alv, 17.32, (AX, 2.8, 0), 0); set_expr(alv, 17.32, "worried")
for tt, a in ((17.6, 12), (18.3, -12), (18.9, 18), (19.6, -10), (20.2, 14)): pose(alv, "head", tt, 0, a, 0)
pose(alv, "armR", 17.9, -110, 0, 20); pose(alv, "armR", 18.8, -110, 0, 20); pose(alv, "armR", 19.4, -15)
idle(alv, 17.35, 20.44, 0, 1.2)
for f_, s_ in ((F(18.95), 0.01), (F(19.2), 1.25), (F(19.35), 1.0)):
    qm.location = (AX + 0.1, 2.6, 3.6); qm.scale = (s_, s_, s_); qm.keyframe_insert("location", frame=f_); qm.keyframe_insert("scale", frame=f_)
qm.rotation_euler = (math.radians(90), 0, 0)
qm.location = OFF; qm.keyframe_insert("location", frame=F(20.44))
fill(17.32, 20.44, (AX + 1.0, -1.0, 3.0), 120)
put(alv, 20.44, OFF, (0, 0, 0))

# ===== D1 20.44-23.43 the Pruitt brothers never said a word, they just waved =====
BRY = -6.5
for i, b in enumerate(bros):
    stand(b, 20.44, (0.4 + i * 1.6, BRY, 0), math.pi)
    t = 21.6 + i * 0.05; pose(b, "armR", 21.4, -160, 0, 0)
    k_ = 0
    while t < 24.3:
        pose(b, "armR", t, -160, 0, 18 if k_ % 2 == 0 else -18); t += 0.28; k_ += 1
    idle(b, 20.5, 24.3, math.pi, 1.0, 0.6, i)
stand(nb, 20.44, (NBX + 1.6, NBY, 0), 0); arms(nb, 20.44, -5, 6)
fill(20.44, 23.43, (1.2, -3.0, 3.0), 380)

# ===== D2 23.43-24.33 she guessed both names (talks) / 24.33-25.66 brothers recoil =====
talk(nb, 23.5, 24.9, per=0.11, big=1.6)
pose(nb, "head", 23.43, -4, 10, 0)
for i, b in enumerate(bros):
    set_expr(b, 24.4, "O")
    r_ = b["root"]
    for tt, dy, dz in ((24.33, 0, 0), (24.5, -0.25, 0.45), (24.7, -0.6, 0.0)):
        r_.location = (0.4 + i * 1.6, BRY + dy, dz); r_.keyframe_insert("location", frame=F(tt))
    arms(b, 24.4, -60, 25)
fill(23.43, 25.66, (1.2, -3.2, 3.0), 380)

# ===== D3 25.66-28.82 their house has been for sale for nine years (brothers still waving on the porch) =====
for i, b in enumerate(bros):
    set_expr(b, 25.66, "neutral")
    stand(b, 25.66, (-17.2 + i * 1.4, -10.1, 0), math.pi)
    t = 25.7; k_ = 0
    while t < 28.82:
        pose(b, "armR", t, -160, 0, 14 if k_ % 2 == 0 else -14); t += 0.6; k_ += 1
for b in bros: put(b, 28.82, OFF, (0, 0, 0))
fill(25.66, 28.82, (-16.0, -6.0, 3.2), 380)

# ===== E1 28.82-30.0 Milo hero shot / 30.0-32.12 Milo tells her his name =====
walk(milo, 28.82, 30.0, (6.8, 0.1, 0), (5.0, 0.1, 0), face_dir(0, 0, -1, 0), step=0.36)
pose(milo, "head", 29.0, 0, 0, 20); pose(milo, "head", 29.7, 0, 0, 20)
stand(milo, 30.0, (KPX, KPY, 0), math.pi); pose(milo, "head", 30.0, 0, 0, 0); pose(milo, "head", 30.6, 0, 18, 0); pose(milo, "head", 31.6, 0, 18, 0)
stand(nb, 30.0, PORCH[:2] and (NBX + 1.6, NBY, 0), 0); nb_pie_pose(30.0); vis(pie_objs, 30.0, True)
eyes = [bpy.data.objects[f"milo_eye{sx}"] for sx in (-0.15, 0.15)]
for o in eyes:
    for tt, s_ in ((30.5, 1.0), (30.9, 1.35), (31.6, 1.35), (31.9, 1.0)):
        o.scale = (s_, 1, s_); o.keyframe_insert("scale", frame=F(tt))
fill(28.82, 30.0, (4.0, -2.0, 1.5), 200)
fill(30.0, 33.6, (KPX - 2.5, 0.0, 3.0), 120)

# ===== E2 32.12-33.6 she dropped the pie =====
set_expr(nb, 32.45, "O"); arms(nb, 32.45, -72, 8); arms(nb, 32.65, -20, 30)
pose(nb, "head", 32.45, 6)
pr = pie
for tt, loc, rx in ((32.5, (0, -0.9, 1.62), 68), (32.75, (0, -1.1, 0.9), 20), (33.0, (0, -1.15, 0.12), 0), (33.15, (0, -1.15, 0.12), 0)):
    pr.location = loc; pr.rotation_euler = (math.radians(rx), 0, math.radians(0 if tt < 32.9 else 25)); pr.keyframe_insert("location", frame=F(tt)); pr.keyframe_insert("rotation_euler", frame=F(tt))
vis(pie_objs, 33.6, False)
pr.location = (0, -0.9, 1.62); pr.rotation_euler = (math.radians(68), 0, 0); pr.keyframe_insert("location", frame=F(33.6)); pr.keyframe_insert("rotation_euler", frame=F(33.6))
put(nb, 33.6, OFF, (0, 0, 0))

# ===== E3 33.6-36.31 the moving truck was gone by sunset =====
f0, f1 = F(33.8), F(36.31)
for f in range(F(33.6), f1 + 1):
    u = max(0, (f - f0) / (f1 - f0)); e = u * u
    trk.location = (-4.5 - 42 * e, -1.7, 0); trk.keyframe_insert("location", frame=f)
trk.location = (-4.5, -1.7, 0); trk.keyframe_insert("location", frame=F(36.31) + 1)
stand(milo, 33.6, (1.2, -3.4, 0), face_dir(1.2, -3.4, -10, -1.7))
pose(milo, "armR", 34.3, -150, 0, 0)
for k_, tt in enumerate([34.6, 34.9, 35.2, 35.5, 35.8, 36.1]): pose(milo, "armR", tt, -150, 0, 18 if k_ % 2 == 0 else -18)
setE(sunl, [(0, 6.5), (33.6, 4.2), (36.31, 6.5)])
for tt, c in ((0, (1, 0.95, 0.85)), (33.6, (1.0, 0.55, 0.25)), (36.31, (1, 0.95, 0.85))):
    sunl.color = c; sunl.keyframe_insert("color", frame=F(tt))
fill(33.6, 36.31, (-0.6, -4.2, 2.3), 450, col=(1, 0.85, 0.65))
put(milo, 36.31, OFF, (0, 0, 0))

# ===== F1 36.31-37.7 me at my mailbox (it says SAM) / 37.7-39.14 POV across the street =====
stand(me, 36.31, (MEX + 1.5, -7.6, 0), math.pi); pose(me, "head", 36.31, 0); pose(me, "head", 37.0, 0, 0, 10)
stand(nb, 37.7, (MEX + 1.6, NBY, 0), 0); pose(nb, "armR", 37.7, -150)
for k_, tt in enumerate([38.0, 38.4, 38.8]): pose(nb, "armR", tt, -150, 0, 14 if k_ % 2 == 0 else -14)
set_expr(nb, 37.7, "grin")
fill(36.31, 37.7, (MEX + 0.8, -5.0, 2.6), 320)
put(nb, 39.14, OFF, (0, 0, 0))

# ===== F2 39.14-40.6 my worried face / 40.6-42.37 POV through my door: she is on my porch =====
set_expr(me, 39.14, "worried")
for tt, a in ((39.3, 0), (39.8, -10), (40.3, 10)): pose(me, "head", tt, 0, 0, a)
idle(me, 39.2, 40.6, math.pi, 1.0)
fill(39.14, 40.6, (MEX + 1.5, -5.4, 2.8), 320)
put(me, 40.6, OFF, (0, 0, 0))
stand(nb, 40.6, PORCH, 0); nb_pie_pose(40.6); vis(pie_objs, 40.6, True)
fill(40.6, DUR + 1, (MEX + 1.6, -11.6, 3.2), 45)
# final line: she talks it? no -- she just grins; head tilts slowly
pose(nb, "head", 42.4, -4, 0, 0); pose(nb, "head", 44.5, -4, 0, 10); pose(nb, "head", 44.75, -2, 0, 10)
# background townsfolk stop and stare at my house
for i, (p, x) in enumerate(zip(crowd, [MEX - 6, MEX - 3.5, MEX + 4.5, MEX + 7, MEX - 9, MEX + 10])):
    stand(p, 40.6, (x, -1.0 - (i % 2) * 2.2, 0), face_dir(x, -1.0, MEX + 1.6, -10)); idle(p, 40.65, DUR, face_dir(x, -1.0, MEX + 1.6, -10), 0.8, 0.7, i)

# ---------- faces, blinks ----------
for i, n in enumerate(["kemp", "mrsk", "alv", "me", "hb0", "hb1"] + [f"cr{k}" for k in range(6)]): blinks(n, seed=i)
blink_at("kemp", [6.4, 7.85, 8.55])   # one Kemp blinks; kemp2 never does
blinks("milo", 0.9, DUR, seed=77)
for i, (p, rz_) in enumerate(((nb, 0),)): idle(p, 0.05, 1.4, 0, 0.8, 0.7); idle(p, 42.4, DUR, 0, 0.8, 0.7)
idle(nb, 14.7, 17.3, 0, 0.6, 0.8); idle(nb, 20.5, 23.4, 0, 0.6, 0.8); idle(milo, 30.05, 32.1, math.pi, 0.8)

HZ = 2.0
SHOTS = {
    "A1": (0.0, 1.4, [(0, (MEX + 1.6, -10.6, 2.5), (MEX + 1.6, -9.0, 2.5)), (1.4, (MEX + 1.6, -10.35, 2.45), (MEX + 1.6, -9.0, 2.45))], 24),
    "A2": (1.4, 2.9, [(1.4, (-14.0, -30.0, 22.0), (1.0, 3.0, 0.5)), (2.2, (-4.0, -12.0, 7.0), (1.2, 3.5, 1.5)), (2.9, (0.6, -2.0, 2.6), (1.6, 4.1, 2.2))], 26),
    "B1": (2.9, 4.4, [(2.9, (KPX + 1.4, -0.6, 3.0), (KPX - 0.3, 4.1, 2.2)), (4.4, (KPX + 1.1, 0.0, 2.9), (KPX - 0.3, 4.1, 2.3))], 26),
    "B2": (4.4, 5.85, [(4.4, (KPX + 1.5, 3.75, 2.45), (KPX - 0.1, KPY, 2.1)), (5.85, (KPX + 1.2, 3.6, 2.45), (KPX - 0.1, KPY, 2.2))], 26),
    "B3": (5.85, 7.5, [(5.85, (KX, -4.8, 2.0), (KX, 2.9, 1.7)), (7.5, (KX, -2.6, 2.1), (KX, 2.9, 1.9))], 28),
    "B4": (7.5, 9.07, [(7.5, (KX, -0.4, 2.45), (KX, 2.9, 2.35)), (9.07, (KX, 0.0, 2.45), (KX, 2.9, 2.35))], 30),
    "B5a": (9.07, 10.5, [(9.07, (KX + 1.0, -3.4, 1.0), (KX + 1.0, 3.6, 2.0)), (10.5, (KX + 1.3, -2.6, 1.05), (KX + 1.0, 3.6, 2.0))], 24),
    "B5b": (10.5, 11.95, [(10.5, (KX + 1.6, 1.4, 2.5), (KX + 1.6, 4.2, 2.35)), (11.95, (KX + 1.6, 1.9, 2.5), (KX + 1.6, 4.2, 2.35))], 32),
    "C1a": (11.95, 13.3, [(11.95, (KPX - 3.6, 0.8, 2.4), (KPX, 3.4, 2.0)), (13.3, (KPX - 3.2, 1.1, 2.4), (KPX, 3.4, 2.1))], 26),
    "C1b": (13.3, 14.67, [(13.3, (KPX + 1.2, 1.7, 2.5), (KPX, NBY, 2.4)), (14.67, (KPX + 0.9, 2.1, 2.5), (KPX, NBY, 2.4))], 30),
    "C2": (14.67, 17.32, [(14.67, (KPX + 0.6, 2.2, 1.95), (KPX + 0.24, NBY, 1.75)), (16.4, (KPX + 0.35, 2.75, 1.85), (KPX + 0.24, NBY, 1.73)), (17.32, (KPX + 0.3, 2.6, 2.1), (KPX + 0.1, NBY, 2.25))], 32),
    "C3a": (17.32, 18.9, [(17.32, (AX - 1.2, -2.2, 2.2), (AX, 2.8, 1.9)), (18.9, (AX - 0.6, -1.4, 2.2), (AX, 2.8, 2.0))], 28),
    "C3b": (18.9, 20.44, [(18.9, (AX + 0.4, 0.6, 2.4), (AX, 2.8, 2.6)), (20.44, (AX + 0.3, 0.9, 2.45), (AX, 2.8, 2.7))], 26),
    "D1a": (20.44, 22.2, [(20.44, (1.2, -1.6, 2.0), (1.2, BRY, 2.0)), (22.2, (1.2, -2.6, 2.1), (1.2, BRY, 2.1))], 28),
    "D1b": (22.2, 23.43, [(22.2, (3.0, 4.75, 3.0), (1.0, BRY, 1.6)), (23.43, (2.8, 4.75, 2.9), (1.0, BRY, 1.7))], 26),
    "D2a": (23.43, 24.33, [(23.43, (KPX + 0.4, 1.9, 1.9), (KPX, NBY, 2.4)), (24.33, (KPX + 0.3, 2.3, 1.95), (KPX, NBY, 2.4))], 30),
    "D2b": (24.33, 25.66, [(24.33, (1.2, -2.8, 2.2), (1.2, BRY, 2.1)), (25.66, (1.2, -3.3, 2.2), (1.2, BRY - 0.4, 2.0))], 28),
    "D3": (25.66, 28.82, [(25.66, (-15.4, -1.0, 3.0), (-15.5, -10.0, 1.6)), (28.82, (-15.5, -4.2, 2.4), (-15.6, -10.0, 1.7))], 24),
    "E1a": (28.82, 30.0, [(28.82, (4.4, -2.2, 0.55), (6.4, 0.1, 2.2)), (30.0, (3.6, -2.0, 0.6), (5.2, 0.1, 2.3))], 24),
    "E1b": (30.0, 32.12, [(30.0, (KPX - 3.2, 1.6, 2.6), (KPX, 3.3, 2.1)), (32.12, (KPX - 2.7, 1.9, 2.5), (KPX, 3.3, 2.1))], 26),
    "E2": (32.12, 33.6, [(32.12, (KPX - 2.3, 2.3, 2.2), (KPX, NBY, 1.7)), (33.6, (KPX - 2.1, 2.4, 1.8), (KPX, NBY - 0.6, 1.0))], 26),
    "E3": (33.6, 36.31, [(33.6, (4.0, -6.2, 1.9), (-6.0, -2.8, 1.7)), (36.31, (4.3, -6.4, 2.0), (-12.0, -2.8, 1.7))], 26),
    "F1a": (36.31, 37.7, [(36.31, (MEX + 0.4, -4.6, 1.7), (MEX + 1.1, -7.5, 1.6)), (37.7, (MEX + 0.6, -5.1, 1.7), (MEX + 1.1, -7.5, 1.7))], 28),
    "F1b": (37.7, 39.14, [(37.7, (MEX + 1.4, -7.0, 2.3), (MEX + 0.5, 4.0, 2.0)), (39.14, (MEX + 1.4, -6.4, 2.3), (MEX + 0.8, 4.0, 2.0))], 36),
    "F2a": (39.14, 40.6, [(39.14, (MEX + 1.5, -5.6, 2.45), (MEX + 1.5, -7.6, 2.4)), (40.6, (MEX + 1.5, -6.0, 2.45), (MEX + 1.5, -7.6, 2.4))], 30),
    "F2b": (40.6, 42.37, [(40.6, (MEX + 1.6, -10.85, 2.3), (MEX + 1.6, -6.0, 1.9)), (42.37, (MEX + 1.6, -10.85, 2.15), (MEX + 1.6, -9.0, 2.15))], 22),
    "F3": (42.37, DUR, [(42.37, (MEX + 1.6, -10.85, 2.15), (MEX + 1.6, -9.0, 2.15)), (DUR, (MEX + 1.6, -10.6, 2.15), (MEX + 1.6, -9.0, 2.15))], 24),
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
