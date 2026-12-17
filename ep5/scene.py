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
# ================= EPISODE: CHRISTMAS LIGHTS THAT SPELL WORDS =================
DUR = 32.0
GLYPH = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "G": ["01111", "10000", "10000", "10011", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    " ": ["000"] * 7,
}
BULB = [mat("bR", (1, 0.04, 0.02), emit=3.5), mat("bG", (0.05, 1, 0.12), emit=3.0), mat("bY", (1, 0.6, 0.05), emit=3.0),
        mat("bB", (0.1, 0.3, 1), emit=4.5), mat("bW", (1, 0.85, 0.6), emit=2.5)]
WIRE = mat("wire", (0.02, 0.05, 0.02))

def cubes_mesh(name, pts, s, m):
    me = bpy.data.meshes.new(name); V = []; Fc = []
    h = s / 2
    for (x, y, z) in pts:
        i = len(V)
        for dx, dy, dz in [(-h, -h, -h), (h, -h, -h), (h, h, -h), (-h, h, -h), (-h, -h, h), (h, -h, h), (h, h, h), (-h, h, h)]:
            V.append((x + dx, y + dy, z + dz))
        for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            Fc.append(tuple(i + q for q in f))
    me.from_pydata(V, [], Fc); me.update(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o

SIGNS = {}
def sign(name, hx, lines, pitch=0.18, fy=4.82, zc=None, lcol=(1, 0.75, 0.5)):
    """bulb letters on a house front; returns list of objects (one per color) + light"""
    zc = zc or ([3.55] if len(lines) == 1 else [3.95, 2.45])
    per = {i: [] for i in range(len(BULB))}; li = 0
    for line, z0 in zip(lines, zc):
        w = sum(len(GLYPH[c][0]) + 1 for c in line) - 1
        x = hx - w * pitch / 2
        for c in line:
            g = GLYPH[c]
            if c != " ":
                ci = li % len(BULB); li += 1
                for r, row in enumerate(g):
                    for k, ch in enumerate(row):
                        if ch == "1": per[ci].append((x + k * pitch, fy, z0 + (3 - r) * pitch))
            x += (len(g[0]) + 1) * pitch
    objs = [cubes_mesh(f"{name}_{i}", pts, pitch * 0.72, BULB[i]) for i, pts in per.items() if pts]
    L = bpy.data.lights.new(name + "_L", "POINT"); L.energy = 0; L.color = lcol; L.use_shadow = False; L.shadow_soft_size = 1.5
    lo = bpy.data.objects.new(name + "_L", L); S.collection.objects.link(lo); lo.location = (hx, fy - 2.2, 3.0)
    SIGNS[name] = (objs, L); vis(objs, 0, False); setE(L, [(0, 0)])
    return objs, L
def sig(name, t, on, e=120):
    objs, L = SIGNS[name]; vis(objs, t, on)
    L.energy = e if on else 0; L.keyframe_insert("energy", frame=F(t))
    L.keyframe_insert("energy", frame=F(t) - 1) if False else None
def flicker(name, t0, t1, rate=0.1, end_on=True):
    t = t0; on = True
    while t < t1:
        sig(name, t, on); on = not on; t += rate * random.uniform(0.6, 1.6)
    sig(name, t1, end_on)

# roof-edge string lights on every north house
EAVE = {}
for x in NX:
    fy = 5.0
    per = {i: [] for i in range(len(BULB))}
    for j, xx in enumerate([x - 3.6 + k * 0.4 for k in range(19)]):
        per[j % len(BULB)].append((xx, fy - 0.36, 4.1))
    box(f"wire{x}", (x, fy - 0.36, 4.13), (7.4, 0.03, 0.03), WIRE)
    EAVE[x] = [cubes_mesh(f"eave{x}_{i}", p, 0.13, BULB[i]) for i, p in per.items()]

# ---------- signs ----------
sign("sRead", -24, ["READ", "ME"])
sign("sHello", -12, ["HELLO"])
sign("sThanks", -12, ["THANKS"])
sign("sLook", 12, ["LOOK", "UP"])
sign("sGus", 24, ["GUS"], pitch=0.22)
sign("sLeave", 36, ["LEAVE"])
sign("sSorry", 36, ["SORRY", "MILO"])
sign("sBehind", 0, ["BEHIND", "YOU"])
for wn in ("hN-12_w1", "hN12_w1", "hN24_w1", "hN0_w1", "hN-24_w1"):
    bpy.data.objects[wn].data.materials[0] = C["windark"]
bpy.data.objects["hN36_w1"].data.materials[0] = C["win"]

def fill(t0, t1, loc, e=60, col=(0.75, 0.8, 1.0)):
    L = bpy.data.lights.new("fill", "POINT"); L.color = col; L.use_shadow = False; L.shadow_soft_size = 1.0
    o = bpy.data.objects.new("fill", L); S.collection.objects.link(o); o.location = loc
    setE(L, [(0, 0), (t0, e), (t1, 0)] if t0 > 0 else [(0, e), (t1, 0)])
    return L

def hide(members, t):
    for p in members: appear(p, t, OFF, 0)

# ---------- people ----------
GRAY = mat("gray", (0.45, 0.45, 0.47))
dale = char("dale", mat("daleS", (0.1, 0.25, 0.6)), mat("daleP", (0.35, 0.3, 0.2))); face(dale, "dale"); hair(dale, "dale", GRAY)
CAP = mat("cap", (0.55, 0.05, 0.05))
box("dale_cap", (0, -0.06, 0.76), (0.76, 0.8, 0.2), CAP, dale["head"])
cap = box("lostcap", (0, 0, -50), (0.76, 0.8, 0.2), CAP)
kim = char("kim", mat("kimS", (0.45, 0.12, 0.5)), mat("kimP", (0.08, 0.08, 0.12))); face(kim, "kim"); hair(kim, "kim", mat("dark", (0.03, 0.02, 0.02)), bun=True)
box("kim_coat", (0, 0, 0.8), (1.1, 0.6, 0.7), mat("kimS", (0.45, 0.12, 0.5)), kim["root"])
gus = char("gus", mat("gusS", (0.12, 0.35, 0.14)), mat("gusP", (0.25, 0.18, 0.1))); face(gus, "gus", mouth=False)
box("gus_beard", (0, -0.35, 0.18), (0.6, 0.06, 0.32), mat("white", (0.9, 0.9, 0.9)), gus["head"])
box("gus_hat", (0, 0, 0.78), (0.76, 0.72, 0.3), mat("orangehat", (0.85, 0.35, 0.02)), gus["head"])
plug = box("gus_plug", (0, -0.15, -1.2), (0.2, 0.3, 0.22), mat("plugm", (0.85, 0.85, 0.8)), gus["armR"])
cord = box("gus_cord", (0, 0.6, -1.25), (0.05, 1.3, 0.05), WIRE, gus["armR"])
PALE = mat("pale", (0.7, 0.7, 0.68), rough=0.9)
thing = char("thing", mat("tcoat", (0.02, 0.02, 0.025)), mat("tcoat", (0.02, 0.02, 0.025)), head=PALE)
thing["root"].scale = (1.15, 1.15, 1.35)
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
eyes(0, True)
PEOPLE = [dale, kim, gus, thing, milo]
for p in PEOPLE: appear(p, 0.0, OFF, 0)
def mouth_talk(name, t0, t1):
    m = bpy.data.objects[name + "_mouth"]; t = t0; k = 0
    while t < t1:
        m.scale = (1, 1, 1.0 if k % 2 else 3.5); m.keyframe_insert("scale", frame=F(t)); t += 0.13; k += 1
    m.scale = (1, 1, 1); m.keyframe_insert("scale", frame=F(t1))

HX = {"read": -24, "dale": -12, "you": 0, "kim": 12, "gus": 24, "milo": 36}
for x in NX:
    door_open(HOUSES[f"hN{x}"]["door"], 0, False, 0.01)

# A 0-3.9 READ ME, pale thing in the open doorway
sig("sRead", 0, True); sig("sRead", 3.9, False)
door_open(HOUSES["hN-24"]["door"], 0.0, True, 0.02, ang=95)
appear(thing, 0.0, (-24 + 1.6, 4.55, 0), 0)
thing["root"].scale = (1.0, 1.0, 1.05); thing["root"].keyframe_insert("scale", frame=1)
pose(thing, "head", 0, 0, 0, 0); pose(thing, "head", 1.4, 0, 0, 0); pose(thing, "head", 1.55, 8, 0, 18); pose(thing, "head", 3.0, 8, 0, 18)
hide([thing], 3.9)
fill(0, 3.9, (-24 + 1.6, 3.0, 2.6), 25)
# B1 3.9-7.15 Dale reads HELLO
sig("sHello", 3.9, True); sig("sHello", 7.15, False)
appear(dale, 3.9, (-12 + 1.9, 1.4, 0), math.pi + 0.35)
pose(dale, "head", 3.9, 0); pose(dale, "head", 5.5, -12, 0, 0)
mouth_talk("dale", 5.75, 6.85)
fill(3.9, 7.15, (-12 + 2.4, 3.2, 3.0), 45, (1, 0.8, 0.6))
hide([dale], 7.15)
# B2 7.15-10.14 THANKS, Dale gone, cap in the snow, door open
sig("sThanks", 7.15, True); sig("sThanks", 10.14, False)
key(cap, "location", F(7.15) - 1, (0, 0, -50)); key(cap, "location", F(7.15), (-12.2, 1.4, 0.1)); key(cap, "location", F(10.14), (0, 0, -50))
cap.rotation_euler = (0, 0, 0.5)
door_open(HOUSES["hN-12"]["door"], 7.1, True, 0.02, ang=80); door_open(HOUSES["hN-12"]["door"], 10.14, False, 0.02, ang=80)
flicker("sThanks", 9.0, 9.35)
# C1 10.14-12.46 Kim, LOOK UP ; C2 12.46-13.67 she looks up: thing on the roof
sig("sLook", 10.14, True); sig("sLook", 13.67, False)
appear(kim, 10.14, (12 - 0.4, 1.6, 0), math.pi)
pose(kim, "head", 10.14, 0); pose(kim, "head", 12.3, 0); pose(kim, "head", 12.6, -38, 0, 0)
fill(10.14, 13.67, (12 + 1.5, 0.2, 2.8), 40)
appear(thing, 12.46, (12 - 1.0, 5.3, 4.72), 0)
thing["root"].rotation_euler.x = math.radians(28); thing["root"].keyframe_insert("rotation_euler", frame=F(12.46))
for k in ("armL", "armR"): pose(thing, k, 12.46, -35)
pose(thing, "head", 12.46, -10, 0, 0); pose(thing, "head", 12.62, -25, 0, -22)
fill(12.46, 13.67, (12 - 1.0, 2.0, 5.5), 90, (0.8, 0.85, 1))
hide([kim, thing], 13.67)
key(thing["root"], "rotation_euler", F(13.67), (0, 0, 0))
# D1 13.67-15.82 Gus unplugs; D2 15.82-18.09 lights spell GUS anyway
appear(gus, 13.67, (24.5, 3.1, 0), 0)
pose(gus, "armR", 13.67, -50, 0, 10); pose(gus, "armR", 14.5, -50, 0, 10); pose(gus, "armR", 14.75, -85, 0, 25)
vis(EAVE[24], 0, True); vis(EAVE[24], 14.7, False); vis(EAVE[24], 18.09, True)
fill(13.67, 18.09, (24.5, 0.5, 3.0), 45)
sig("sGus", 16.45, True, e=220); sig("sGus", 18.09, False)
pose(gus, "head", 15.82, 0); pose(gus, "head", 16.45, 0); pose(gus, "head", 16.6, 6, 0, 18)
pose(gus, "armR", 16.45, -85, 0, 25); pose(gus, "armR", 16.6, -20, 0, 5)
hide([gus], 18.09)
# E1 18.09-21.09 Milo reads LEAVE out loud ; E2 21.09-24.98 lights flicker, then SORRY MILO
sig("sLeave", 18.09, True)
appear(milo, 18.09, (36 + 1.6, 1.4, 0), math.pi + 0.3)
pose(milo, "head", 18.09, 0); pose(milo, "head", 19.9, 0); pose(milo, "head", 20.1, -8, 0, 0)
eyes(20.15, True, 16); eyes(20.6, True, 9)
flicker("sLeave", 21.09, 22.5, rate=0.09, end_on=False)
vis(EAVE[36], 0, True); vis(EAVE[36], 21.5, False); vis(EAVE[36], 22.95, True)
sig("sSorry", 22.95, True, e=150); sig("sSorry", 24.98, False)
key(milo["root"], "location", F(22.95), (36 + 2.9, 0.9, 0)); key(milo["root"], "rotation_euler", F(22.95), (0, 0, math.pi + 0.3)); key(milo["root"], "rotation_euler", F(23.4), (0, 0, math.pi + 0.3)); key(milo["root"], "rotation_euler", F(23.9), (0, 0, 0.15))
key(milo["root"], "rotation_euler", F(24.98), (0, 0, 0.15))
fill(18.09, 24.98, (36 + 2.0, -0.5, 3.0), 50)
hide([milo], 24.98)
# F1 24.98-27.73 your house: BEHIND YOU flickers on ; F2 27.73-DUR reverse: Milo right behind you
flicker("sBehind", 25.35, 26.3, rate=0.12, end_on=True)
sig("sBehind", DUR + 1, True)
appear(milo, 27.73, (0.15, -0.6, 0), math.pi)
for k in ("armL", "armR"): pose(milo, k, 27.73, 0)
eyes(24.98, False); eyes(29.05, True, 14); eyes(29.6, True, 6)
pose(milo, "head", 27.73, 0); pose(milo, "head", 28.95, 0); pose(milo, "head", 29.1, 6, 0, -16)
fill(27.73, DUR + 1, (0.2, 2.5, 2.6), 35, (1, 0.8, 0.7))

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

RD, DL, KM, GS, ML = -24, -12, 12, 24, 36
SHOTS = {
    "A1": (0.0, 1.9, [(0, (RD + 0.9, -1.2, 2.1), (RD + 0.4, 5, 3.0)), (1.9, (RD + 0.8, 0.2, 2.2), (RD + 0.5, 5, 3.0))], 22),
    "A2": (1.9, 3.9, [(1.9, (RD - 7.5, -6.0, 3.4), (RD, 5, 2.8)), (3.9, (RD - 5.5, -4.6, 3.0), (RD, 5, 2.9))], 24),
    "B1": (3.9, 5.5, [(3.9, (DL + 3.6, -3.0, 3.3), (DL - 0.3, 5, 3.2)), (5.5, (DL + 3.2, -2.2, 3.2), (DL - 0.3, 5, 3.25))], 22),
    "B2": (5.5, 7.15, [(5.5, (DL + 1.9 - 0.9, 4.0, 2.75), (DL + 1.9, 1.4, 2.45)), (7.15, (DL + 1.9 - 0.75, 3.6, 2.65), (DL + 1.9, 1.4, 2.45))], 26),
    "B3": (7.15, 10.14, [(7.15, (DL - 2.0, -6.5, 3.6), (DL, 4, 2.4)), (10.14, (DL - 1.2, -4.4, 3.0), (DL, 4, 2.2))], 24),
    "C1": (10.14, 12.46, [(10.14, (KM + 3.4, -2.8, 2.9), (KM - 0.8, 5, 3.2)), (12.46, (KM + 2.9, -2.0, 2.85), (KM - 0.8, 5, 3.3))], 22),
    "C2": (12.46, 13.67, [(12.46, (KM + 1.4, -0.6, 1.5), (KM - 1.0, 5.2, 5.6)), (13.67, (KM + 1.3, -0.1, 1.6), (KM - 1.0, 5.2, 5.7))], 22),
    "D1": (13.67, 15.82, [(13.67, (GS + 2.2, -0.6, 2.4), (GS + 0.4, 3.2, 2.2)), (15.82, (GS + 1.8, -0.1, 2.35), (GS + 0.4, 3.2, 2.2))], 26),
    "D2": (15.82, 18.09, [(15.82, (GS + 0.5, -3.6, 2.9), (GS + 0.2, 5, 3.3)), (18.09, (GS + 0.5, -2.7, 2.9), (GS + 0.2, 5, 3.35))], 22),
    "E1": (18.09, 21.09, [(18.09, (ML - 3.6, -2.6, 2.2), (ML + 0.6, 3.4, 3.1)), (21.09, (ML - 3.0, -1.9, 2.2), (ML + 0.6, 3.4, 3.15))], 22),
    "E2": (21.09, 22.95, [(21.09, (ML + 3.4, -2.4, 3.0), (ML - 0.2, 5, 3.3)), (22.95, (ML + 3.1, -1.7, 3.0), (ML - 0.2, 5, 3.3))], 22),
    "E3": (22.95, 24.98, [(22.95, (ML + 1.4, -4.6, 2.7), (ML + 1.1, 4, 3.0)), (24.98, (ML + 1.35, -3.7, 2.65), (ML + 1.1, 4, 2.95))], 20),
    "F1": (24.98, 27.73, [(24.98, (0.3, -4.6, 2.2), (0, 5, 3.1)), (27.73, (0.25, -3.0, 2.2), (0, 5, 3.15))], 22),
    "F2": (27.73, DUR, [(27.73, (0.2, 3.3, 2.4), (0.15, -6, 1.9)), (29.0, (0.2, 2.8, 2.4), (0.15, -6, 2.0)), (DUR, (0.2, 2.4, 2.4), (0.15, -6, 2.1))], 26),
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
