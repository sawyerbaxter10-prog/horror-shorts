"""Builds the blocky town + all animation on one global timeline (frame = t*30+1).
Usage: python3 scene.py SHOT out_dir [width height samples]"""
import bpy, math, sys, random
from mathutils import Vector

FPS = 30
def F(t): return int(round(t * FPS)) + 1

random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = FPS

# ---------- materials ----------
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
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    if parent: o.parent = parent; o.location = loc
    return o

def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); S.collection.objects.link(o)
    o.location = loc
    if parent: o.parent = parent
    return o

def prism(name, loc, w, d, h, m):
    # triangular roof along X
    me = bpy.data.meshes.new(name)
    v = [(-w/2, -d/2, 0), (w/2, -d/2, 0), (w/2, d/2, 0), (-w/2, d/2, 0), (-w/2, 0, h), (w/2, 0, h)]
    f = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]
    me.from_pydata(v, [], f); me.update()
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    o.location = loc; o.data.materials.append(m); return o

def key(o, path, frame, val):
    setattr(o, path, val) if not isinstance(val, (tuple, list)) else None
    if isinstance(val, (tuple, list)):
        getattr(o, path)[:] = val
    o.keyframe_insert(path, frame=frame)

# ---------- palette ----------
C = dict(
    grass=mat("grass", (0.05, 0.11, 0.05)), road=mat("road", (0.035, 0.035, 0.04)),
    walk=mat("walk", (0.13, 0.13, 0.14)), line=mat("line", (0.5, 0.45, 0.2)),
    post=mat("post", (0.08, 0.08, 0.09)), mbox=mat("mbox", (0.12, 0.13, 0.15), rough=0.4),
    flag=mat("flag", (0.8, 0.03, 0.02), emit=0.6), lamp=mat("lamp", (1, 0.6, 0.25), emit=25),
    win=mat("win", (1, 0.55, 0.2), emit=4), windark=mat("windark", (0.01, 0.01, 0.02)),
    door=mat("door", (0.15, 0.07, 0.03)), paper=mat("paper", (0.8, 0.8, 0.75)),
    ink=mat("ink", (0.02, 0.03, 0.15)), skin=mat("skin", (0.85, 0.65, 0.45)),
    black=mat("black", (0.005, 0.005, 0.005)), moon=mat("moon", (0.8, 0.85, 1), emit=6),
    star=mat("star", (1, 1, 1), emit=30), tree=mat("tree", (0.02, 0.06, 0.03)),
    trunk=mat("trunk", (0.08, 0.04, 0.02)),
)
WALLS = [(0.25, 0.22, 0.3), (0.3, 0.25, 0.2), (0.2, 0.26, 0.28), (0.28, 0.2, 0.2), (0.22, 0.24, 0.2), (0.3, 0.3, 0.32)]
ROOFS = [(0.08, 0.05, 0.06), (0.05, 0.06, 0.09), (0.09, 0.07, 0.04)]

# ---------- world ----------
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True
nt = W.node_tree; bg = nt.nodes["Background"]
bg.inputs[0].default_value = (0.01, 0.016, 0.045, 1); bg.inputs[1].default_value = 1.0
vol = nt.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Density"].default_value = 0.022
vol.inputs["Color"].default_value = (0.35, 0.45, 0.75, 1)
nt.links.new(vol.outputs[0], nt.nodes["World Output"].inputs["Volume"])

# ground
box("grass", (0, 0, -0.1), (400, 120, 0.2), C["grass"])
box("road", (0, -2.5, 0.01), (400, 6, 0.04), C["road"])
for x in range(-120, 120, 6):
    box(f"ln{x}", (x, -2.5, 0.04), (2.5, 0.15, 0.02), C["line"])
box("walkN", (0, 1.6, 0.04), (400, 1.6, 0.1), C["walk"])
box("walkS", (0, -6.6, 0.04), (400, 1.6, 0.1), C["walk"])

# sky
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=6, location=(-40, 160, 70))
bpy.context.active_object.data.materials.append(C["moon"]); bpy.context.active_object.name = "moon"
for i in range(160):
    a = random.uniform(-1.2, 1.2) * math.pi; r = 190
    x, y = r * math.sin(a), r * math.cos(a); z = random.uniform(25, 140)
    box(f"st{i}", (x, y, z), (0.5, 0.5, 0.5), C["star"])

def mailbox(name, x, y, facing=-1):
    """door faces street (facing=-1 -> -Y). returns dict(flag_pivot, door_pivot, root)"""
    r = empty(name, (x, y, 0))
    box(name + "_post", (0, 0, 0.6), (0.18, 0.18, 1.2), C["post"], r)
    box(name + "_box", (0, 0, 1.42), (0.5, 0.9, 0.48), C["mbox"], r)
    box(name + "_top", (0, 0, 1.68), (0.5, 0.9, 0.06), C["mbox"], r)
    fp = empty(name + "_flagp", (0.28, 0.25, 1.35), r)
    box(name + "_flagstick", (0, 0, 0), (0.05, 0.5, 0.06), C["flag"], fp).location = (0, -0.25, 0)
    box(name + "_flagtab", (0, 0, 0), (0.05, 0.18, 0.2), C["flag"], fp).location = (0, -0.48, 0.1)
    # flag down: stick horizontal. up: rotate about X by -90deg
    dp = empty(name + "_doorp", (0, -0.47 * -facing * -1 if False else (-0.46 if facing == -1 else 0.46), 1.19), r)
    box(name + "_door", (0, 0, 0), (0.52, 0.05, 0.5), C["mbox"], dp).location = (0, 0, 0.25)
    if facing == 1:
        r.rotation_euler.z = math.pi
    return dict(root=r, flag=fp, door=dp)

def F2(t0, dur): return F(t0) + max(1, int(round(dur * FPS)))
def flag_up(mb, t0, dur=0.25):
    key(mb["flag"], "rotation_euler", F(t0), (0, 0, 0))
    key(mb["flag"], "rotation_euler", F2(t0, dur), (math.radians(-90), 0, 0))
def flag_down(mb, t0, dur=0.3):
    key(mb["flag"], "rotation_euler", F(t0), (math.radians(-90), 0, 0))
    key(mb["flag"], "rotation_euler", F2(t0, dur), (0, 0, 0))
def door(mb, t0, opn=True, dur=0.35):
    a, b = (0, math.radians(100)) if opn else (math.radians(100), 0)
    key(mb["door"], "rotation_euler", F(t0), (a, 0, 0))
    key(mb["door"], "rotation_euler", F2(t0, dur), (b, 0, 0))

def house(name, x, y, side=1, wi=0):
    """side=1 north side (front faces -Y)"""
    wcol = mat("wall%d" % (wi % 6), WALLS[wi % 6]); rcol = mat("roof%d" % (wi % 3), ROOFS[wi % 3])
    w, d, h = 7, 6, 4.2
    box(name, (x, y, h / 2), (w, d, h), wcol)
    roof = prism(name + "_roof", (x, y, h), w + 0.6, d + 0.6, 2.6, rcol)
    fy = y - side * (d / 2 + 0.02)
    box(name + "_door", (x + 1.6, fy, 1.1), (1.1, 0.08, 2.2), C["door"])
    lit = random.random() < 0.6
    for wx in (-1.6,):
        box(name + "_w1", (x + wx, fy, 2.4), (1.4, 0.08, 1.2), C["win"] if lit else C["windark"])
    box(name + "_w2", (x, fy, 5.4 if False else 3.7), (1.0, 0.08, 0.5), C["windark"])
    box(name + "_chim", (x - 2, y + 1, h + 2.2), (0.7, 0.7, 1.6), wcol)

def streetlight(name, x, y, side=1):
    box(name + "_pole", (x, y, 2.6), (0.18, 0.18, 5.2), C["post"])
    box(name + "_arm", (x, y - side * 0.6, 5.2), (0.12, 1.3, 0.12), C["post"])
    box(name + "_bulb", (x, y - side * 1.2, 5.05), (0.45, 0.45, 0.2), C["lamp"])
    L = bpy.data.lights.new(name + "_L", "POINT"); L.energy = 260; L.color = (1, 0.62, 0.3)
    L.shadow_soft_size = 0.0
    o = bpy.data.objects.new(name + "_L", L); S.collection.objects.link(o)
    o.location = (x, y - side * 1.2, 4.8); return o

def tree(name, x, y, s=1.0):
    box(name + "_t", (x, y, 1.2 * s), (0.5 * s, 0.5 * s, 2.4 * s), C["trunk"])
    box(name + "_c1", (x, y, 3.2 * s), (2.6 * s, 2.6 * s, 1.8 * s), C["tree"])
    box(name + "_c2", (x, y, 4.6 * s), (1.6 * s, 1.6 * s, 1.2 * s), C["tree"])

MB = {}; LIGHTS = {}
NX = [-48, -36, -24, -12, 0, 12, 24, 36, 48]
for i, x in enumerate(NX):
    house(f"hN{i}", x, 8, 1, i)
    MB[x] = mailbox(f"mbN{x}", x - 2.2, 2.9, -1)
    tree(f"trN{i}", x + 6, 9, 0.9 + 0.2 * (i % 2))
for i, x in enumerate(NX):
    house(f"hS{i}", x + 6, -14, -1, i + 3)
    MB["S%d" % (x + 6)] = mailbox(f"mbS{x+6}", x + 6 + 2.2, -8.1, 1)
for x in range(-54, 60, 18):
    LIGHTS[x] = streetlight(f"sl{x}", x, 1.0, 1)
    streetlight(f"slS{x}", x + 9, -6.0, -1)

moonl = bpy.data.lights.new("moonL", "SUN"); moonl.energy = 0.6; moonl.color = (0.55, 0.65, 1)
mo = bpy.data.objects.new("moonL", moonl); S.collection.objects.link(mo)
moonl.angle = 0.0; mo.rotation_euler = (math.radians(55), 0, math.radians(200))

# ---------- characters ----------
def char(name, shirt, pants, head=None, hat=None, extra=None):
    hm = head or C["skin"]
    r = empty(name, (0, 0, 0))
    parts = {}
    for side, sx in (("L", -0.25), ("R", 0.25)):
        p = empty(f"{name}_leg{side}", (sx, 0, 1.0), r)
        box(f"{name}_legm{side}", (0, 0, 0), (0.46, 0.48, 1.0), pants, p).location = (0, 0, -0.5)
        parts["leg" + side] = p
    box(f"{name}_torso", (0, 0, 0), (1.0, 0.5, 1.0), shirt, r).location = (0, 0, 1.5)
    for side, sx in (("L", -0.73), ("R", 0.73)):
        p = empty(f"{name}_arm{side}", (sx, 0, 1.95), r)
        box(f"{name}_armm{side}", (0, 0, 0), (0.44, 0.46, 1.0), shirt, p).location = (0, 0, -0.45)
        box(f"{name}_hand{side}", (0, 0, 0), (0.4, 0.42, 0.2), hm, p).location = (0, 0, -1.02)
        parts["arm" + side] = p
    hp = empty(f"{name}_headp", (0, 0, 2.0), r); parts["head"] = hp
    box(f"{name}_head", (0, 0, 0), (0.7, 0.66, 0.66), hm, hp).location = (0, 0, 0.36)
    parts["root"] = r
    return parts

def face(p, name, eye=None, mouth=True):
    em = eye or C["black"]
    for sx in (-0.15, 0.15):
        box(f"{name}_eye{sx}", (0, 0, 0), (0.1, 0.03, 0.12), em, p["head"]).location = (sx, -0.335, 0.42)
    if mouth:
        box(f"{name}_mouth", (0, 0, 0), (0.22, 0.03, 0.04), C["black"], p["head"]).location = (0, -0.335, 0.22)

def place(p, t, loc, rz=None):
    r = p["root"]; r.location = loc
    r.keyframe_insert("location", frame=F(t))
    if rz is not None:
        r.rotation_euler.z = rz; r.keyframe_insert("rotation_euler", frame=F(t))

def appear(p, t, loc, rz, prev=None, prz=None):
    r = p["root"]; pl = prev or OFF
    r.location = pl; r.keyframe_insert("location", frame=F(t) - 1)
    r.rotation_euler.z = rz if prz is None else prz; r.keyframe_insert("rotation_euler", frame=F(t) - 1)
    r.location = loc; r.keyframe_insert("location", frame=F(t))
    r.rotation_euler.z = rz; r.keyframe_insert("rotation_euler", frame=F(t))
OFF = (0, 0, -50)

def walk(p, t0, t1, a, b, rz, step=0.33):
    place(p, t0, a, rz); place(p, t1, b, rz)
    t = t0; s = 1
    while t <= t1 + 1e-6:
        for k, sg in (("legL", 1), ("legR", -1), ("armL", -1), ("armR", 1)):
            key(p[k], "rotation_euler", F(t), (math.radians(30 * s * sg), 0, 0))
        t += step; s = -s
    for k in ("legL", "legR", "armL", "armR"):
        key(p[k], "rotation_euler", F(t1 + 0.2), (0, 0, 0))

def pose(p, part, t, rx=0, ry=0, rz=0):
    key(p[part], "rotation_euler", F(t), (math.radians(rx), math.radians(ry), math.radians(rz)))

# Dale: blue shirt, khaki pants, gray hair cap
dale = char("dale", mat("daleS", (0.08, 0.18, 0.45)), mat("daleP", (0.35, 0.3, 0.2)))
face(dale, "dale"); box("dale_hair", (0, 0, 0), (0.74, 0.7, 0.14), mat("gray", (0.5, 0.5, 0.5)), dale["head"]).location = (0, 0.02, 0.72)
# Penn: green dress, bun
penn = char("penn", mat("pennS", (0.1, 0.35, 0.22)), mat("pennP", (0.1, 0.3, 0.2)))
face(penn, "penn"); box("penn_hair", (0, 0, 0), (0.74, 0.7, 0.16), mat("brown", (0.2, 0.1, 0.05)), penn["head"]).location = (0, 0.02, 0.72)
box("penn_bun", (0, 0, 0), (0.3, 0.3, 0.3), mat("brown", (0.2, 0.1, 0.05)), penn["head"]).location = (0, 0.3, 0.85)
box("penn_slip", (0, 0, 0), (1.1, 0.6, 0.5), mat("pennS", (0.1, 0.35, 0.22)), penn["root"]).location = (0, 0, 0.8)
# Gus: red flannel, overalls, white beard, cap
gus = char("gus", mat("gusS", (0.45, 0.06, 0.05)), mat("gusP", (0.1, 0.15, 0.3)))
face(gus, "gus", mouth=False)
box("gus_beard", (0, 0, 0), (0.6, 0.06, 0.3), mat("white", (0.85, 0.85, 0.85)), gus["head"]).location = (0, -0.35, 0.18)
box("gus_cap", (0, 0, 0), (0.76, 0.72, 0.18), mat("gusP", (0.1, 0.15, 0.3)), gus["head"]).location = (0, 0, 0.74)
box("gus_bill", (0, 0, 0), (0.6, 0.35, 0.06), mat("gusP", (0.1, 0.15, 0.3)), gus["head"]).location = (0, -0.48, 0.68)
box("gus_bib", (0, 0, 0), (0.7, 0.05, 0.5), mat("gusP", (0.1, 0.15, 0.3)), gus["root"]).location = (0, -0.26, 1.3)
# Milo: yellow raincoat, red beanie, black face, glowing eyes (recurring)
eyeg = mat("miloeye", (1, 0.95, 0.8), emit=40)
milo = char("milo", mat("miloS", (0.85, 0.65, 0.02), rough=0.25), mat("miloP", (0.04, 0.04, 0.05)), head=C["black"])
face(milo, "milo", eye=eyeg, mouth=False)
box("milo_beanie", (0, 0, 0), (0.76, 0.72, 0.3), mat("red", (0.6, 0.02, 0.02)), milo["head"]).location = (0, 0, 0.78)
box("milo_hood", (0, 0, 0), (0.86, 0.3, 0.8), mat("miloS", (0.85, 0.65, 0.02)), milo["head"]).location = (0, 0.32, 0.35)
box("milo_coat", (0, 0, 0), (1.12, 0.62, 0.75), mat("miloS", (0.85, 0.65, 0.02)), milo["root"]).location = (0, 0, 0.8)
box("milo_bag", (0, 0, 0), (0.6, 0.35, 0.7), mat("bag", (0.18, 0.1, 0.05)), milo["root"]).location = (0.65, 0.1, 1.1)
mL = bpy.data.lights.new("miloEyeL", "POINT"); mL.energy = 0; mL.color = (1, 0.95, 0.8); mL.shadow_soft_size = 0.05
mlo = bpy.data.objects.new("miloEyeL", mL); S.collection.objects.link(mlo); mlo.parent = milo["head"]; mlo.location = (0, -0.6, 0.42)

def letter(name, parent, loc, photo=False):
    o = box(name, (0, 0, 0), (0.55, 0.03, 0.38), C["paper"], parent); o.location = loc
    if photo:
        box(name + "_img", (0, 0, 0), (0.45, 0.01, 0.28), mat("photo", (0.05, 0.04, 0.06)), o).location = (0, -0.02, 0)
        box(name + "_bed", (0, 0, 0), (0.3, 0.01, 0.08), mat("bedred", (0.3, 0.05, 0.05)), o).location = (0, -0.03, 0.06)
    else:
        for i in range(4):
            box(f"{name}_l{i}", (0, 0, 0), (0.4 - 0.06 * (i % 2), 0.01, 0.025), C["ink"], o).location = (-0.02, -0.02, 0.12 - i * 0.075)
    return o

def vis(objs, t, on):
    for o in objs:
        o.hide_render = not on; o.keyframe_insert("hide_render", frame=F(t))

def tree_of(o):
    out = [o]
    for c in o.children: out += tree_of(c)
    return out

# ---------- story animation ----------
# Rule shot: Dale's mailbox (x=-12) flag pops up
mD = MB[-12]; mP = MB[0]; mG = MB[12]
flag_up(mD, 2.7)
# Dale at his mailbox 4.4 - 9.4
dx, dy = -12 - 2.2, 2.9
DL = (dx - 1.0, dy - 0.15, 0); DR = math.radians(100)
place(dale, 0, OFF); appear(dale, 4.45, DL, DR)
pose(dale, "armR", 4.4, 0); pose(dale, "armR", 4.9, -80); door(mD, 4.95); pose(dale, "armR", 5.4, -95)
pose(dale, "armR", 5.9, -60)
dl = letter("dale_letter", dale["armR"], (0, -0.05, -1.15)); vis(tree_of(dl), 0, False); vis(tree_of(dl), 5.6, True)
# C1: holds letter up to face, head tilts
place(dale, 6.4, DL, DR); pose(dale, "armR", 6.4, -60); pose(dale, "armR", 7.2, -85); pose(dale, "head", 6.4, 0); pose(dale, "head", 8.2, 15, 0, 8)
pose(dale, "head", 8.3, 15, 0, 8); pose(dale, "head", 8.45, 5, 0, -12)  # snap look at sting
appear(dale, 9.4, OFF, DR, prev=DL)
# dropped letter on ground for C2
gl = letter("ground_letter", None, (dx - 0.6, dy - 1.4, 0.07)); gl.rotation_euler = (math.radians(90), 0, 0.4)
vis(tree_of(gl), 0, False); vis(tree_of(gl), 9.4, True); vis(tree_of(gl), 11.5, False)
# flicker the streetlight near Dale (x=-18 -> nearest lights)
fl = LIGHTS[-18]
for t, e in [(9.4, 260), (9.9, 30), (10.05, 260), (10.6, 0), (10.7, 200), (10.8, 0), (11.0, 260)]:
    fl.data.energy = e; fl.data.keyframe_insert("energy", frame=F(t))
# Penn 11.5 - 13.4 at x=0 mailbox
px, py = -2.2, 2.9
door(mD, 11.4, False, 0.05)
PL = (px - 1.0, py - 0.15, 0); PR = math.radians(100)
place(penn, 0, OFF); appear(penn, 11.55, PL, PR)
pose(penn, "armR", 11.5, 0); pose(penn, "armR", 11.9, -85); door(mP, 11.95); pose(penn, "armR", 12.6, -60)
pl = letter("penn_photo", penn["armR"], (0, -0.05, -1.15), photo=True); vis(tree_of(pl), 0, False); vis(tree_of(pl), 12.5, True)
pose(penn, "head", 12.6, 0); pose(penn, "head", 13.3, 18)
# bedroom set at x=200 : D2 13.4-16.15 ; Penn walks in
BX = 200
bm = mat("bwall", (0.18, 0.14, 0.16)); fm = mat("floor", (0.12, 0.07, 0.04))
box("b_floor", (BX, 0, 0), (14, 14, 0.1), fm)
box("b_wallN", (BX, 5, 3), (14, 0.2, 6), bm); box("b_wallW", (BX - 5, 0, 3), (0.2, 14, 6), bm)
box("b_wallE", (BX + 5, 0, 3), (0.2, 14, 6), bm)
box("b_door", (BX + 2, 4.88, 1.6), (1.6, 0.1, 3.2), C["door"])
box("b_doorgap", (BX + 1.15, 4.86, 1.6), (0.08, 0.1, 3.2), C["lamp"])
# bed: camera under it near (BX-1, -1)
box("b_mattress", (BX - 1, -1.5, 1.0), (3.2, 4.4, 0.5), mat("sheet", (0.55, 0.55, 0.6)))
box("b_blanket", (BX - 1, -1.0, 1.3), (3.4, 3.4, 0.15), mat("bedred", (0.3, 0.05, 0.05)))
box("b_frame", (BX - 1, -1.5, 0.68), (3.4, 4.6, 0.15), mat("wood", (0.15, 0.08, 0.04)))
for lx in (-1.6, 1.6):
    for ly in (-3.7, 0.7):
        box(f"b_leg{lx}{ly}", (BX - 1 + lx, -1.5 + ly, 0.3), (0.2, 0.2, 0.6), mat("wood", (0.15, 0.08, 0.04)))
_skirt=box("b_skirt", (BX - 1, 0.82, 1.0 - 0.38), (3.4, 0.03, 0.3), mat("bedred", (0.3, 0.05, 0.05)))
box("b_lamp", (BX + 3.5, 3.5, 1.2), (0.5, 0.5, 0.6), C["win"]); box("b_tbl", (BX + 3.5, 3.5, 0.45), (0.9, 0.9, 0.9), mat("wood", (0.15, 0.08, 0.04)))
bl = bpy.data.lights.new("bedL", "POINT"); bl.energy = 400; bl.shadow_soft_size = 0; bl.color = (1, 0.6, 0.3)
blo = bpy.data.objects.new("bedL", bl); S.collection.objects.link(blo); blo.location = (BX + 3.4, 3.3, 2.2)
# Penn walks in through door to bedside (she's at BX in D2)
appear(penn, 13.4, (BX + 0.3, 4.3, 0), -0.35, prev=PL, prz=PR)
walk(penn, 13.4, 15.4, (BX + 0.3, 4.3, 0), (BX - 0.5, 1.5, 0), -0.28)
vis(tree_of(pl), 13.4, False)
appear(penn, 16.15, OFF, -0.28, prev=(BX - 0.5, 1.5, 0))
# Gus 16.15 - 22 at x=12
gx, gy = 12 - 2.2, 2.9
door(mP, 16.0, False, 0.05)
place(gus, 0, OFF); GL = (gx - 1.0, gy - 0.15, 0); GR = math.radians(100); appear(gus, 16.15, GL, GR)
flag_up(mG, 0, 0.04)
pose(gus, "armR", 16.15, 0); pose(gus, "armR", 16.5, -85); door(mG, 16.55); pose(gus, "armR", 17.0, -50)
pose(gus, "head", 16.15, 0); pose(gus, "head", 17.1, 25); pose(gus, "head", 18.4, 25)
pose(gus, "head", 18.9, 10, 0, -25)  # looks at flag
flag_down(mG, 19.6, 0.35)
place(gus, 20.45, GL, GR)
r = gus["root"]
r.scale = (1, 1, 1); r.keyframe_insert("scale", frame=F(20.45))
r.location = (gx, gy - 0.55, 1.2); r.keyframe_insert("location", frame=F(20.8))
r.scale = (0.02, 0.02, 0.02); r.keyframe_insert("scale", frame=F(20.8))
pose(gus, "armL", 20.45, 0); pose(gus, "armL", 20.6, -160); pose(gus, "armR", 20.45, -50); pose(gus, "armR", 20.6, -170)
door(mG, 20.85, False, 0.12)
# Milo 22 - 28.7 : walks along north mailboxes from x=-30 to x=-6, flags pop as he passes
place(milo, 0, OFF); appear(milo, 22.0, (-31, 1.9, 0), math.pi / 2)
walk(milo, 22.0, 25.35, (-31, 1.9, 0), (-17.5, 1.9, 0), math.pi / 2, step=0.4)
for x in (-24, -36):
    pass
# pass mailbox at -26.2 at ~ t where milo x = -26.2
for mx in (-26.2,):
    t = 22.0 + (mx - (-31)) / (13.5) * 3.35
    flag_up(MB[-24], t, 0.15)
# Close up F2 25.4-28.7 near Dale mailbox -14.2 (flag already up)
appear(milo, 25.4, (-15.2, 1.7, 0), math.pi / 2, prev=(-17.5, 1.9, 0))
pose(milo, "armR", 25.4, -20); pose(milo, "armR", 26.0, -75)
ml = letter("milo_letter", milo["armR"], (0, -0.05, -1.15)); vis(tree_of(ml), 0, False); vis(tree_of(ml), 25.4, True); vis(tree_of(ml), 28.7, False)
pose(milo, "head", 25.4, 0); pose(milo, "head", 26.6, 0, 0, 0); pose(milo, "head", 27.4, 0, 0, -85)
mL.energy = 0; mL.keyframe_insert("energy", frame=F(26.9)); mL.energy = 6; mL.keyframe_insert("energy", frame=F(27.5))
# G 28.7 - 31.0 : your house (south x=6) mailbox at 8.2,-8.1; milo stands beside, facing camera (-Y)
yb = MB["S6"]
appear(milo, 28.7, (9.3, -8.3, 0), 0, prev=(-15.2, 1.7, 0), prz=math.pi / 2)
pose(milo, "armR", 28.7, 0); pose(milo, "head", 28.7, 0); pose(milo, "armR", 29.6, 0)
mL.energy = 5; mL.keyframe_insert("energy", frame=F(28.7))
flag_up(yb, 30.45, 0.12)
pose(milo, "armR", 30.5, 0); pose(milo, "armR", 30.8, -150, 0, 0)  # slow wave
appear(milo, 31.0, OFF, 0, prev=(9.3, -8.3, 0))
flag_down(mD, 30.95, 0.01); door(mD, 30.95, False, 0.01)
# window frame for G (in front of camera inside your house)
WF = []
wm = mat("wframe", (0.03, 0.025, 0.02))
WF.append(box("wf_top", (6, -10.7, 3.6), (4, 0.1, 0.25), wm)); WF.append(box("wf_bot", (6, -10.7, 1.15), (4, 0.1, 0.25), wm))
WF.append(box("wf_l", (4.4, -10.7, 2.4), (0.25, 0.1, 2.6), wm)); WF.append(box("wf_r", (7.6, -10.7, 2.4), (0.25, 0.1, 2.6), wm))
WF.append(box("wf_mv", (6, -10.7, 2.4), (0.12, 0.1, 2.6), wm)); WF.append(box("wf_mh", (6, -10.7, 2.4), (3.4, 0.1, 0.12), wm))
WF.append(box("wf_wall", (6, -10.72, 2.4), (14, 0.08, 6), mat("inwall", (0.05, 0.045, 0.05))))
WF.append(box("cur_l", (4.1, -10.8, 2.5), (1.0, 0.1, 3.4), mat("curtain", (0.25, 0.05, 0.06))))
WF.append(box("cur_r", (8.1, -10.8, 2.5), (0.9, 0.1, 3.4), mat("curtain", (0.25, 0.05, 0.06))))
# cut window hole: wall is a solid plane; replace with 4 wall pieces
bpy.data.objects.remove(WF.pop(6))
for n, loc, sz in [("ww_t", (6, -10.72, 4.85), (14, 0.08, 2.3)), ("ww_b", (6, -10.72, 0.5), (14, 0.08, 1.2)),
                   ("ww_l", (0.7, -10.72, 2.4), (7.0, 0.08, 2.6)), ("ww_r", (11.3, -10.72, 2.4), (7.0, 0.08, 2.6))]:
    WF.append(box(n, loc, sz, mat("inwall", (0.05, 0.045, 0.05))))
for o in WF: o.location.x += 2.6
WF_NAMES = [o.name for o in WF]

# ---------- cameras ----------
def cam(name, keys, lens=28):
    """keys: list of (t, loc, look_at)"""
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 600
    o = bpy.data.objects.new(name, cd); S.collection.objects.link(o)
    for t, loc, tgt in keys:
        o.location = loc
        d = Vector(tgt) - Vector(loc)
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", frame=F(t))
    return o

SHOTS = {
    # name: (t0, t1, camera keys, lens, hide-names)
    "A": (0.0, 4.45, [(0, (-30, -5.5, 2.2), (-8, 4, 2.6)), (4.45, (-18.5, -1.5, 1.9), (-13.6, 3.2, 1.5))], 24),
    "B": (4.45, 6.45, [(4.45, (-10.2, 0.4, 2.4), (-14.9, 2.8, 1.7)), (6.45, (-10.85, 0.72, 2.4), (-14.9, 2.8, 1.75))], 30),
    "C1": (6.45, 9.4, [(6.45, (-12.3, 1.4, 2.5), (-14.9, 2.8, 2.3)), (9.4, (-12.85, 1.65, 2.5), (-14.9, 2.8, 2.35))], 32),
    "C2": (9.4, 11.55, [(9.4, (-8, -2.5, 1.2), (-14.5, 2.5, 1.0)), (11.55, (-9, -1.8, 1.0), (-14.5, 2.5, 1.0))], 26),
    "D1": (11.55, 13.4, [(11.55, (1.8, 0.4, 2.4), (-2.9, 2.8, 1.7)), (13.4, (1.15, 0.72, 2.4), (-2.9, 2.8, 1.75))], 30),
    "D2": (13.4, 16.15, [(13.4, (BX - 1.0, -2.4, 0.3), (BX - 0.3, 4.5, 0.75)), (16.15, (BX - 1.0, -1.9, 0.28), (BX - 0.5, 3.0, 0.6))], 24),
    "E1": (16.15, 18.6, [(16.15, (13.8, 0.4, 2.6), (9.1, 2.8, 1.7)), (18.6, (13.15, 0.72, 2.5), (9.1, 2.8, 1.75))], 28),
    "E2": (18.6, 22.0, [(18.6, (13.2, -0.9, 2.2), (9.5, 2.8, 1.5)), (22.0, (12.8, -0.5, 2.2), (9.5, 2.8, 1.5))], 30),
    "F1": (22.0, 25.4, [(22.0, (-34, -4.5, 3.0), (-30, 2, 1.6)), (25.4, (-21, -4.5, 3.0), (-18, 2, 1.6))], 24),
    "F2": (25.4, 28.7, [(25.4, (-15.2, -2.6, 2.3), (-15.2, 1.7, 2.3)), (28.7, (-15.2, -1.0, 2.4), (-15.2, 1.7, 2.45))], 32),
    "G": (28.7, 31.0, [(28.7, (8.6, -12.9, 2.3), (8.7, -8.2, 1.7)), (31.0, (8.6, -12.3, 2.3), (8.7, -8.2, 1.7))], 30),
    "H": (31.0, 31.6, [(31.0, (-30, -5.5, 2.2), (-8, 4, 2.6)), (31.6, (-29.5, -5.3, 2.2), (-8, 4, 2.6))], 24),
}

if __name__ == "__main__":
    shot = sys.argv[1]; out = sys.argv[2]
    w, h, spp = (int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (720, 1280, 16)
    only = sys.argv[6] if len(sys.argv) > 6 else None
    t0, t1, keys, lens = SHOTS[shot]
    c = cam("cam_" + shot, keys, lens); S.camera = c
    for n in WF_NAMES: bpy.data.objects[n].hide_render = (shot != "G")
    if shot == "G":
        for o in bpy.data.objects:
            if o.name.startswith("hS4"): o.hide_render = True
    S.render.engine = "BLENDER_EEVEE"
    S.eevee.taa_render_samples = spp
    try:
        S.eevee.volumetric_tile_size = "16"; S.eevee.volumetric_samples = 32
    except Exception as e: print(e)
    S.render.resolution_x, S.render.resolution_y = w, h
    S.view_settings.view_transform = "Standard"; S.view_settings.exposure = 0.6
    S.frame_start = F(t0); S.frame_end = F(t1) - 1
    if only:
        a = only.split(":"); S.frame_start = F(float(a[0])); S.frame_end = F(float(a[-1]))
    S.render.image_settings.file_format = "PNG"
    S.render.filepath = f"{out}/{shot}_"
    bpy.ops.render.render(animation=True)
