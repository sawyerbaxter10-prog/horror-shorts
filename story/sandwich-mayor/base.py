"""Sunny glossy blocky summer town with a town square (sandwich-mayor episode). Global timeline: frame = round(t*30)+1."""
import bpy, math, sys, random, os
from mathutils import Vector, Euler

FPS = 30
def F(t): return int(round(t * FPS)) + 1

random.seed(21)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = FPS

_mats = {}
def mat(name, col, emit=0.0, rough=0.36, ecol=None, spec=0.55):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    try: b.inputs["Specular IOR Level"].default_value = spec
    except Exception: pass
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

def cyl(name, loc, r, h, m, parent=None, rot=(0, 0, 0), n=16):
    me = bpy.data.meshes.new(name); V = []; Fc = []
    for z in (-h / 2, h / 2):
        for i in range(n):
            a = 2 * math.pi * i / n; V.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(n):
        j = (i + 1) % n; Fc.append((i, j, n + j, n + i))
    Fc.append(tuple(range(n - 1, -1, -1))); Fc.append(tuple(range(n, 2 * n)))
    me.from_pydata(V, [], Fc); me.update(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot; o["cyl"] = 1
    return o

def ball(name, loc, r, m, parent=None, sub=2, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=(0, 0, 0))
    o = bpy.context.active_object; o.name = name; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    o.location = loc; o.scale = scale; return o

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

def mesh_from(name, V, Fc, mats, fmat=None):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], Fc); me.update()
    for m in mats: me.materials.append(m)
    if fmat:
        for i, pg in enumerate(me.polygons): pg.material_index = fmat[i]
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o

def cube_into(V, Fc, c, size, fm=None, mi=0):
    sx, sy, sz = [s / 2 for s in size]; k = len(V)
    for dx, dy, dz in ((-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)):
        V.append((c[0] + dx, c[1] + dy, c[2] + dz))
    Fc += [(k, k + 3, k + 2, k + 1), (k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
    if fm is not None: fm += [mi] * 6

C = dict(
    grass=mat("grass", (0.2, 0.6, 0.12), rough=0.7), road=mat("road", (0.22, 0.23, 0.27), rough=0.6),
    walk=mat("walk", (0.62, 0.6, 0.58), rough=0.55), plaza=mat("plaza", (0.8, 0.58, 0.38), rough=0.5),
    post=mat("post", (0.12, 0.13, 0.16)), lamp=mat("lamp", (1, 0.92, 0.6), emit=1.5),
    win=mat("win", (0.6, 0.85, 1.0), rough=0.12), door=mat("door", (0.55, 0.2, 0.1)),
    skin=mat("skin", (0.95, 0.72, 0.52)), black=mat("black", (0.01, 0.01, 0.012), rough=0.3),
    white=mat("whitem", (0.97, 0.97, 0.97)), trunk=mat("trunk", (0.35, 0.2, 0.08), rough=0.6),
    leaf=mat("leaf", (0.18, 0.62, 0.15), rough=0.5), leaf2=mat("leaf2", (0.35, 0.78, 0.2), rough=0.5),
    wood=mat("wood", (0.6, 0.38, 0.18), rough=0.5), gold=mat("gold", (1.0, 0.72, 0.12), rough=0.22),
    silver=mat("silver", (0.85, 0.87, 0.9), rough=0.15),
)
WALLS = [(0.95, 0.35, 0.3), (0.3, 0.55, 0.95), (1.0, 0.8, 0.25), (0.4, 0.8, 0.45), (0.95, 0.5, 0.75), (0.98, 0.95, 0.88), (0.55, 0.85, 0.95)]
ROOFS = [(0.75, 0.15, 0.12), (0.2, 0.25, 0.55), (0.45, 0.25, 0.12), (0.15, 0.45, 0.35)]

# ---------- world: bright sky, soft ambient ----------
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True
nt = W.node_tree; bg = nt.nodes["Background"]
bg.inputs[0].default_value = (0.55, 0.72, 1.0, 1); bg.inputs[1].default_value = 0.55
_lp = nt.nodes.new("ShaderNodeLightPath"); _sky = nt.nodes.new("ShaderNodeBackground")
_sky.inputs[0].default_value = (0.12, 0.42, 1.0, 1); _sky.inputs[1].default_value = 1.0
_mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(_lp.outputs["Is Camera Ray"], _mx.inputs[0])
nt.links.new(bg.outputs[0], _mx.inputs[1]); nt.links.new(_sky.outputs[0], _mx.inputs[2])
nt.links.new(_mx.outputs[0], nt.nodes["World Output"].inputs["Surface"])
WORLD_AMB, WORLD_SKY = bg.inputs[1], _sky.inputs[1]

box("ground", (15, -10, -0.1), (300, 220, 0.2), C["grass"])
box("road", (15, -2.5, 0.0), (300, 6, 0.06), C["road"])
V = []; Fc = []
for x in range(-130, 170, 4): cube_into(V, Fc, (x, -2.5, 0.035), (2.0, 0.15, 0.01))
mesh_from("roadline", V, Fc, [mat("roadline", (1, 0.85, 0.2))])
box("walkN", (15, 1.3, 0.04), (300, 1.6, 0.08), C["walk"])
box("walkS", (15, -6.3, 0.04), (300, 1.6, 0.08), C["walk"])

# ---------- lights ----------
def sunlight(name, energy, col, angle, shadow):
    L = bpy.data.lights.new(name, "SUN"); L.energy = energy; L.color = col; L.angle = math.radians(angle)
    L.use_shadow = shadow
    try: L.shadow_filter_radius = 3.0
    except Exception: pass
    o = bpy.data.objects.new(name, L); S.collection.objects.link(o); return o, L
sun, SUNL = sunlight("sun", 2.7, (1.0, 0.96, 0.88), 10.0, True)
fillsun, FILLL = sunlight("fill", 0.6, (0.75, 0.85, 1.0), 30.0, False)
rimsun, RIML = sunlight("rim", 1.4, (1.0, 0.9, 0.75), 10.0, False)
def aim(o, d): o.rotation_euler = Vector(d).normalized().to_track_quat("-Z", "Y").to_euler()
def light_for(cam_dir):
    """key light from upper camera-left, fill from camera-right, rim from behind the subject"""
    d = Vector((cam_dir[0], cam_dir[1], 0)).normalized()
    left = Vector((-d.y, d.x, 0))
    aim(sun, d * 0.75 - left * 0.55 + Vector((0, 0, -0.95)))
    aim(fillsun, d * 0.6 + left * 0.7 + Vector((0, 0, -0.45)))
    aim(rimsun, -d * 1.0 + left * 0.2 + Vector((0, 0, -0.6)))

# ---------- props ----------
HOUSES = {}
def house(name, x, y, side=1, wi=0):
    """side=1: front faces -y (north row); side=-1: front faces +y"""
    wcol = mat("wall%d" % (wi % 7), WALLS[wi % 7]); rcol = mat("roof%d" % (wi % 4), ROOFS[wi % 4], rough=0.45)
    w, d, h = 7, 6, 4.2
    box(name, (x, y, h / 2), (w, d, h), wcol)
    prism(name + "_roof", (x, y, h), w + 0.7, d + 0.7, 2.6, rcol)
    fy = y - side * (d / 2)
    box(name + "_door", (x + 1.6, fy - side * 0.04, 1.1), (1.1, 0.1, 2.2), C["door"])
    box(name + "_knob", (x + 1.95, fy - side * 0.1, 1.05), (0.1, 0.08, 0.1), C["gold"])
    for wx in (-1.6,):
        box(name + "_w1", (x + wx, fy - side * 0.03, 2.3), (1.5, 0.08, 1.2), C["win"])
        box(name + "_w1f", (x + wx, fy - side * 0.05, 2.3), (1.7, 0.06, 1.4), C["white"])
    box(name + "_w2", (x, fy - side * 0.03, 3.6), (1.0, 0.08, 0.6), C["win"])
    box(name + "_chim", (x - 2, y + 1, h + 2.0), (0.7, 0.7, 1.6), mat("brick", (0.7, 0.3, 0.2)))
    HOUSES[name] = dict(x=x, y=y, fy=fy)

def tree(name, x, y, s=1.0):
    cyl(name + "_t", (x, y, 1.3 * s), 0.28 * s, 2.6 * s, C["trunk"], n=8)
    ball(name + "_c1", (x, y, 3.4 * s), 1.6 * s, C["leaf"], sub=2)
    ball(name + "_c2", (x + 0.5 * s, y - 0.3 * s, 4.4 * s), 1.1 * s, C["leaf2"], sub=2)

def lamppost(name, x, y):
    cyl(name + "_p", (x, y, 2.2), 0.09, 4.4, C["post"], n=8)
    ball(name + "_b", (x, y, 4.55), 0.3, C["lamp"], sub=2)

for i, x in enumerate(range(-36, 84, 12)):
    house(f"hN{x}", x, 8, 1, i)
    tree(f"trN{i}", x + 6, 6.0, 0.9 + 0.15 * (i % 3))
for i, x in enumerate(range(-36, 15, 12)):
    house(f"hS{x}", x, -13, -1, i + 3)
for i, x in enumerate(range(54, 90, 12)):
    house(f"hSE{x}", x, -13, -1, i + 5)
for i, (x, y) in enumerate([(-4, -24), (8, -26), (60, -26), (70, -22), (52, -36), (40, -38), (-10, -30), (6, -40)]):
    tree(f"trB{i}", x, y, 1.1 + 0.2 * (i % 3))
for x in [-30, -16, -2, 26, 40, 54, 68, 82]:
    lamppost(f"lp{x}", x, 0.4)

# white picket fences in north front yards
V = []; Fc = []
for hx in range(-36, 84, 12):
    xa, xb = hx - 3.6, hx + 3.6; x = xa
    while x <= xb:
        if not (hx + 0.9 < x < hx + 2.3): cube_into(V, Fc, (x, 2.6, 0.45), (0.14, 0.08, 0.9))
        x += 0.4
    for z in (0.3, 0.7):
        cube_into(V, Fc, ((xa + hx + 0.9) / 2, 2.62, z), (hx + 0.9 - xa, 0.05, 0.08))
        cube_into(V, Fc, ((hx + 2.3 + xb) / 2, 2.62, z), (xb - hx - 2.3, 0.05, 0.08))
mesh_from("fences", V, Fc, [mat("fence", (0.98, 0.98, 0.96), rough=0.4)])

# puffy clouds (smooth spheres, soft white)
CLOUD = mat("cloud", (1, 1, 1), emit=0.65, ecol=(1, 1, 1), rough=0.9)
rd = random.Random(5)
def cloud(name, cx, cy, cz, n=4, r0=3.5, r1=6.5):
    for j in range(n):
        r = rd.uniform(r0, r1)
        o = ball(f"cloud{name}_{j}", (cx + (j - n / 2) * r * 0.85, cy + rd.uniform(-2, 2), cz + rd.uniform(-1, 1.5)), r, CLOUD, sub=2, scale=(1, 1, 0.72))
        o.visible_shadow = False
for i in range(18): cloud(f"n{i}", rd.uniform(-150, 200), rd.uniform(80, 170), rd.uniform(30, 60))
for i in range(14): cloud(f"s{i}", rd.uniform(-150, 200), rd.uniform(-190, -90), rd.uniform(30, 60))
for i in range(6): cloud(f"e{i}", rd.uniform(130, 170), rd.uniform(-80, 60), rd.uniform(30, 55))
for i in range(6): cloud(f"w{i}", rd.uniform(-130, -100), rd.uniform(-80, 60), rd.uniform(30, 55))
# green hills on the horizon
HILL = mat("hill", (0.3, 0.62, 0.3), rough=0.8); HILL2 = mat("hill2", (0.42, 0.7, 0.35), rough=0.8)
for i in range(14):
    x = -190 + i * 30 + rd.uniform(-8, 8)
    for y in (rd.uniform(150, 190), -rd.uniform(150, 190)):
        o = ball(f"hillN{i}_{y:.0f}", (x, y, -6), rd.uniform(28, 40), HILL if i % 2 else HILL2, sub=2, scale=(1.4, 1, 0.55)); o.visible_shadow = False
for i in range(8):
    for x in (rd.uniform(150, 190), -rd.uniform(150, 190)):
        o = ball(f"hillE{i}_{x:.0f}", (x, -150 + i * 40, -6), rd.uniform(28, 40), HILL, sub=2, scale=(1, 1.4, 0.55)); o.visible_shadow = False
