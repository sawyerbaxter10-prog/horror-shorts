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
# ================= EPISODE: IN THIS TOWN, THE TALLEST SANDWICH IS MAYOR =================
import json
DUR = 72.30
OFF = (0, 0, -60)

def fc_of(o, path, idx):
    ad = o.animation_data
    if not ad or not ad.action: return None
    for l in ad.action.layers:
        for st in l.strips:
            cb = st.channelbag(ad.action_slot)
            if cb:
                f = cb.fcurves.find(path, index=idx)
                if f: return f
    return None

def osc(o, path, idx, amp, period, phase=0.0):
    """continuous additive sine on a channel (idle breathing / sway)"""
    if fc_of(o, path, idx) is None:
        o.keyframe_insert(path, index=idx, frame=1)
    fc = fc_of(o, path, idx)
    m = fc.modifiers.new("FNGENERATOR"); m.function_type = "SIN"; m.amplitude = amp
    m.phase_multiplier = 2 * math.pi / (period * FPS); m.phase_offset = phase; m.use_additive = True

def dkey(o, f, loc=None, rot=None, scl=None):
    """dense/placement key: these channels end up CONSTANT (exact per-frame values)"""
    o["dense"] = 1
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)
    if scl is not None: o.scale = scl; o.keyframe_insert("scale", frame=f)

def track(o, t0, t1, fn):
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; r = fn(t)
        dkey(o, f, *r)

def clamp01(u): return max(0.0, min(1.0, u))
def eio(u): u = clamp01(u); return u * u * u * (u * (6 * u - 15) + 10)
def eout(u): u = clamp01(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp01(u); return u * u * u
def eback(u, s=1.7): u = clamp01(u); u -= 1; return 1 + u * u * ((s + 1) * u + s)
def lerp(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))
def face_dir(px, py, tx, ty): return math.atan2(tx - px, -(ty - py))
def R(*d): return tuple(math.radians(x) for x in d)

def vis(objs, t, on):
    for o in objs: o.hide_render = not on; o.keyframe_insert("hide_render", frame=F(t))

# ---------- characters ----------
WHITE = mat("eyewhite", (1, 1, 1), emit=2.0); TEAR = mat("tear", (0.35, 0.75, 1.0), emit=0.8, rough=0.1)
def char(name, shirt, pants, skin, shoe=None, scale=1.0, hs=1.0):
    root = empty(name, OFF); root.scale = (scale,) * 3
    body = empty(name + "_body", (0, 0, 0), root); p = dict(root=root, body=body, name=name, sc=scale)
    for side, sx in (("L", -0.25), ("R", 0.25)):
        lp = empty(f"{name}_leg{side}", (sx, 0, 1.0), body)
        box(f"{name}_legm{side}", (0, 0, -0.47), (0.46, 0.5, 0.94), pants, lp)
        box(f"{name}_shoe{side}", (0, -0.06, -0.92), (0.5, 0.64, 0.18), shoe or C["black"], lp)
        p["leg" + side] = lp
    box(f"{name}_torso", (0, 0, 1.5), (1.0, 0.52, 1.02), shirt, body)
    for side, sx in (("L", -0.74), ("R", 0.74)):
        ap = empty(f"{name}_arm{side}", (sx, 0, 1.94), body)
        box(f"{name}_armm{side}", (0, 0, -0.44), (0.44, 0.48, 0.96), shirt, ap)
        box(f"{name}_hand{side}", (0, 0, -1.0), (0.42, 0.44, 0.22), skin, ap)
        p["arm" + side] = ap; p["hand" + side] = empty(f"{name}_hnd{side}", (0, 0, -1.08), ap)
    hp = empty(f"{name}_headp", (0, 0, 2.02), body); hp.scale = (hs,) * 3; p["head"] = hp
    box(f"{name}_head", (0, 0, 0.37), (0.74, 0.7, 0.7), skin, hp)
    return p

def face(p, expr="smile", big=1.0):
    n = p["name"]; h = p["head"]; B = C["black"]; Y = -0.362
    for sx in (-0.16, 0.16):
        box(f"{n}_eye{sx}", (sx, Y, 0.43), (0.12 * big, 0.03, 0.16 * big), B, h)
        box(f"{n}_eyew{sx}", (sx + 0.03 * big, Y - 0.017, 0.47), (0.045 * big, 0.01, 0.05 * big), WHITE, h)
    fs = {}
    fs["neutral"] = [box(f"{n}_mn", (0, Y, 0.22), (0.2, 0.03, 0.045), B, h)]
    fs["smile"] = [box(f"{n}_ms", (0, Y, 0.21), (0.26, 0.03, 0.05), B, h)] + \
        [box(f"{n}_mc{sx}", (sx, Y, 0.245), (0.055, 0.03, 0.065), B, h) for sx in (-0.14, 0.14)]
    fs["grin"] = [box(f"{n}_gr", (0, Y, 0.2), (0.4, 0.03, 0.13), B, h), box(f"{n}_grt", (0, Y - 0.012, 0.245), (0.34, 0.01, 0.04), WHITE, h),
                  box(f"{n}_grg", (0, Y - 0.012, 0.165), (0.2, 0.01, 0.04), mat("tongue", (0.95, 0.35, 0.4)), h)]
    fs["worried"] = [box(f"{n}_mw", (0, Y, 0.2), (0.16, 0.03, 0.045), B, h)] + \
        [box(f"{n}_bw{sx}", (sx, Y, 0.6), (0.17, 0.03, 0.045), B, h, rot=(0, r, 0)) for sx, r in ((-0.15, -0.35), (0.15, 0.35))]
    fs["O"] = [box(f"{n}_mo", (0, Y, 0.2), (0.14, 0.03, 0.16), B, h)] + \
        [box(f"{n}_bo{sx}", (sx, Y, 0.63), (0.17, 0.03, 0.045), B, h, rot=(0, r, 0)) for sx, r in ((-0.15, -0.25), (0.15, 0.25))]
    fs["smug"] = [box(f"{n}_sm", (0.04, Y, 0.22), (0.24, 0.03, 0.045), B, h, rot=(0, 0.2, 0)), box(f"{n}_smc", (0.15, Y, 0.25), (0.05, 0.03, 0.06), B, h),
                  box(f"{n}_sb", (-0.16, Y, 0.6), (0.17, 0.03, 0.045), B, h, rot=(0, 0.25, 0)), box(f"{n}_sb2", (0.16, Y, 0.55), (0.17, 0.03, 0.045), B, h)]
    fs["angry"] = [box(f"{n}_ma", (0, Y, 0.19), (0.22, 0.03, 0.06), B, h)] + \
        [box(f"{n}_ba{sx}", (sx, Y, 0.57), (0.2, 0.03, 0.06), B, h, rot=(0, r, 0)) for sx, r in ((-0.14, 0.45), (0.14, -0.45))]
    fs["cry"] = [box(f"{n}_cs", (0, Y, 0.2), (0.34, 0.03, 0.1), B, h)] + \
        [box(f"{n}_cb{sx}", (sx, Y, 0.6), (0.17, 0.03, 0.045), B, h, rot=(0, r, 0)) for sx, r in ((-0.15, -0.3), (0.15, 0.3))]
    p["faces"] = fs
    p["tears"] = [box(f"{n}_tear{sx}", (sx, Y - 0.005, 0.3), (0.06, 0.02, 0.2), TEAR, h) for sx in (-0.16, 0.16)]
    p["mouths"] = [o for k in fs for o in fs[k] if "_m" in o.name or "_gr" in o.name or "_cs" in o.name or "_sm" in o.name and "_smc" not in o.name]
    set_expr(p, 0, expr); vis(p["tears"], 0, False)

def set_expr(p, t, expr):
    for e, objs in p["faces"].items(): vis(objs, t, e == expr)

def hair(p, m, style="short"):
    n = p["name"]; h = p["head"]
    box(n + "_hair", (0, 0.03, 0.77), (0.8, 0.76, 0.18), m, h)
    box(n + "_hairb", (0, 0.34, 0.45), (0.8, 0.12, 0.62), m, h)
    if style == "tuft": box(n + "_tuft", (0.05, 0.0, 0.92), (0.16, 0.16, 0.2), m, h, rot=(0, 0.3, 0))
    if style == "fringe": box(n + "_fr", (0.1, -0.33, 0.66), (0.5, 0.08, 0.14), m, h)

def ppose(p, part, t, rx=0, ry=0, rz=0):
    if part in ("armL", "armR") and rx < -95: ry = -ry   # raised arms: positive ry on armL / negative on armR spread outward
    o = p[part]; o.rotation_euler = R(rx, ry, rz); o.keyframe_insert("rotation_euler", frame=F(t))

def seq(p, part, keys):
    for k in keys: ppose(p, part, *k)

def bkey(p, t, z=0.0, sq=1.0, rx=0.0, ry=0.0):
    """body reaction key: hop height, squash, lean"""
    b = p["body"]; b.location = (0, 0, z); s2 = 1 / math.sqrt(sq); b.scale = (s2, s2, sq); b.rotation_euler = R(rx, ry, 0)
    for path in ("location", "scale", "rotation_euler"): b.keyframe_insert(path, frame=F(t))

def hop(p, t, h=0.7, dur=0.5):
    """anticipation squash -> jump -> land squash -> settle (lands at t+dur)"""
    bkey(p, t - 0.14); bkey(p, t - 0.02, -0.08, 0.82); bkey(p, t + 0.06, 0.15, 1.12)
    bkey(p, t + dur * 0.5, h, 1.02); bkey(p, t + dur, 0, 0.84); bkey(p, t + dur + 0.1, 0, 1.06); bkey(p, t + dur + 0.2, 0, 1.0)

def neutral(p, t):
    for k in ("armL", "armR", "legL", "legR", "head"): ppose(p, k, t)
    bkey(p, t)

def put(p, t, loc, rz=0.0):
    dkey(p["root"], F(t), loc, (0, 0, rz))

def stand(p, t, loc, rz=0.0, expr=None):
    put(p, t, loc, rz); neutral(p, t)
    if expr: set_expr(p, t, expr)

def talk(p, t0, t1, per=0.11, big=1.9):
    objs = p["mouths"]; rnd = random.Random(int(t0 * 100))
    for o in objs: o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=F(t0) - 1)
    t = t0; k = 0
    while t < t1:
        for o in objs: o.scale = (1, 1, big if k % 2 == 0 else 0.55); o.keyframe_insert("scale", frame=F(t))
        t += per * rnd.uniform(0.8, 1.3); k += 1
    for o in objs: o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=F(t1) + 1)

def blinks(p, seed=0):
    n = p["name"]; objs = [o for o in bpy.data.objects if o.name.startswith(n + "_eye")]
    rnd = random.Random(seed); t = rnd.uniform(0.4, 1.6)
    while t < DUR:
        f = F(t)
        for o in objs:
            for ff, sc in ((f - 1, 1.0), (f, 0.1), (f + 2, 0.1), (f + 3, 1.0)):
                o.scale = (o.scale[0], 1, sc); o.keyframe_insert("scale", frame=ff)
        t += rnd.uniform(1.9, 3.6)

def idle(p, seed):
    rnd = random.Random(seed)
    osc(p["body"], "rotation_euler", 1, 0.028, rnd.uniform(2.3, 3.0), rnd.uniform(0, 6))
    osc(p["body"], "location", 2, 0.012, rnd.uniform(2.6, 3.3), rnd.uniform(0, 6))
    osc(p["head"], "rotation_euler", 0, 0.035, rnd.uniform(3.2, 4.0), rnd.uniform(0, 6))
    osc(p["head"], "rotation_euler", 2, 0.05, rnd.uniform(4.5, 6.0), rnd.uniform(0, 6))
    for a in ("armL", "armR"): osc(p[a], "rotation_euler", 1, 0.035 * (1 if a == "armR" else -1), rnd.uniform(2.6, 3.2), rnd.uniform(0, 6))

def walk(p, t0, t1, a, b, rz, step=0.34, amp=30, arms=True, ease=0.3, bob=0.09):
    """per-frame walk: eased start/stop along a->b, sine leg/arm swing, bob, sway"""
    T = t1 - t0; e = min(ease, T / 2)
    def s_of(t):  # trapezoid velocity: accelerate, cruise, decelerate (normalised distance 0..1)
        x = t - t0; vmax = 1 / (T - e)
        if x < e: return 0.5 * vmax * x * x / e
        if x > T - e: y = T - x; return 1 - 0.5 * vmax * y * y / e
        return vmax * (x - e / 2)
    r = p["root"]; r["dense"] = 1
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; s = clamp01(s_of(t))
        w = min(1, (t - t0) / e, (t1 - t) / e) if e > 0 else 1; w = eio(max(0, w))
        ph = (t - t0) / step * math.pi
        dkey(r, f, (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, a[2] + (b[2] - a[2]) * s), (0, 0, rz))
        sw = math.sin(ph) * amp * w
        p["legL"].rotation_euler = R(sw, 0, 0); p["legR"].rotation_euler = R(-sw, 0, 0)
        p["legL"].keyframe_insert("rotation_euler", frame=f); p["legR"].keyframe_insert("rotation_euler", frame=f)
        if arms:
            p["armL"].rotation_euler = R(-sw * 0.9, 0, -3); p["armR"].rotation_euler = R(sw * 0.9, 0, 3)
            p["armL"].keyframe_insert("rotation_euler", frame=f); p["armR"].keyframe_insert("rotation_euler", frame=f)
        bd = p["body"]; bd.location = (0, 0, bob * abs(math.sin(ph)) * w); bd.rotation_euler = (math.radians(4 * w), math.radians(3 * math.sin(ph) * w), 0)
        bd.scale = (1, 1, 1); bd.keyframe_insert("location", frame=f); bd.keyframe_insert("rotation_euler", frame=f); bd.keyframe_insert("scale", frame=f)

def sit(p, t):
    ppose(p, "legL", t, -88); ppose(p, "legR", t, -88)

# ---------- palette ----------
ORANGE = mat("theoS", (1.0, 0.42, 0.08)); JEANS = mat("jeans", (0.12, 0.25, 0.62)); BROWNH = mat("brownh", (0.35, 0.18, 0.06))
CAPB = mat("capb", (0.1, 0.45, 0.95)); LIME = mat("pipS", (0.5, 0.9, 0.15)); DKG = mat("pipP", (0.12, 0.38, 0.12))
GINGER = mat("ginger", (0.95, 0.45, 0.1)); PURP = mat("baronS", (0.45, 0.1, 0.62)); BLK = mat("blkc", (0.04, 0.04, 0.05))
PINK = mat("pink", (1.0, 0.6, 0.75)); BLOND = mat("blond", (1.0, 0.82, 0.35)); LBLUE = mat("mailS", (0.55, 0.75, 0.95)); NAVY = mat("navy", (0.08, 0.12, 0.35))
SKIN2 = mat("skin2", (0.68, 0.45, 0.3)); SKIN3 = mat("skin3", (0.42, 0.26, 0.16)); PALE = mat("pale", (1.0, 0.86, 0.75))
RED = mat("red", (0.9, 0.08, 0.1)); WHT = mat("wht", (0.97, 0.97, 0.95))

theo = char("theo", ORANGE, JEANS, C["skin"], shoe=mat("shoeW", (0.95, 0.95, 0.95))); face(theo, "smile"); hair(theo, BROWNH, "fringe")
box("theo_cap", (0, 0.05, 0.8), (0.8, 0.76, 0.2), CAPB, theo["head"]); box("theo_capb", (0, 0.5, 0.74), (0.6, 0.35, 0.06), CAPB, theo["head"])
box("theo_pocket", (0, -0.27, 1.32), (0.6, 0.04, 0.3), mat("theoS2", (0.9, 0.32, 0.05)), theo["body"])

pip = char("pip", LIME, DKG, C["skin"], shoe=RED, scale=0.74, hs=1.12); face(pip, "grin", big=1.25); hair(pip, GINGER, "tuft")
box("pip_hood", (0, 0.36, 0.3), (0.84, 0.16, 0.62), LIME, pip["head"])
for sx in (-0.24, 0.0, 0.24): box(f"pip_dot{sx}", (sx, -0.27, 1.55 + abs(sx) * 0.3), (0.12, 0.04, 0.12), DKG, pip["body"])
for sx in (-0.2, 0.2): box(f"pip_frk{sx}", (sx, -0.364, 0.33), (0.05, 0.01, 0.05), mat("freck", (0.75, 0.4, 0.2)), pip["head"])

baron = char("baron", PURP, BLK, PALE, shoe=BLK, scale=1.08); face(baron, "smug"); hair(baron, mat("grayh", (0.8, 0.8, 0.82)))
box("baron_hat", (0, 0, 1.15), (0.62, 0.6, 0.75), BLK, baron["head"]); box("baron_hatb", (0, 0, 0.84), (0.95, 0.92, 0.06), BLK, baron["head"])
box("baron_band", (0, 0, 0.93), (0.64, 0.62, 0.14), mat("bandP", (0.75, 0.2, 0.95)), baron["head"])
box("baron_must", (0, -0.375, 0.3), (0.44, 0.04, 0.07), BLK, baron["head"])
for sx in (-0.25, 0.25): box(f"baron_curl{sx}", (sx, -0.375, 0.35), (0.08, 0.04, 0.1), BLK, baron["head"])
cyl("baron_mono", (0.16, -0.385, 0.43), 0.11, 0.025, C["gold"], baron["head"], rot=R(90, 0, 0))
box("baron_tail", (0, 0.1, 0.72), (1.02, 0.36, 0.55), PURP, baron["body"])
for z in (1.25, 1.55, 1.85): box(f"baron_btn{z}", (0, -0.275, z), (0.1, 0.04, 0.1), C["gold"], baron["body"])
cane = empty("cane", (0, 0, 0), baron["handR"]); cyl("cane_s", (0, -0.5, 0.0), 0.05, 1.6, BLK, cane, rot=R(90, 0, 0), n=8); ball("cane_k", (0, -1.3, 0.0), 0.12, C["gold"], cane, sub=1)

baby = char("baby", PINK, PINK, C["skin"], shoe=PINK, scale=0.52, hs=1.4); face(baby, "smile", big=1.2); box("baby_tuft", (0, 0, 0.8), (0.14, 0.14, 0.22), BLOND, baby["head"])
SASH = mat("sash", (0.85, 0.08, 0.12), rough=0.3)
box("baby_sash", (0, 0, 1.5), (1.06, 0.58, 0.2), SASH, baby["body"], rot=R(0, 40, 0))

mail = char("mail", LBLUE, NAVY, SKIN2); face(mail, "smile"); hair(mail, BROWNH)
box("mail_cap", (0, -0.05, 0.8), (0.8, 0.8, 0.18), NAVY, mail["head"]); box("mail_capb", (0, -0.45, 0.73), (0.7, 0.3, 0.05), NAVY, mail["head"])
box("mail_bag", (0.6, 0, 1.25), (0.25, 0.7, 0.6), mat("bagb", (0.55, 0.32, 0.12)), mail["body"])

CR_S = [(0.95, 0.25, 0.55), (0.2, 0.7, 0.95), (0.98, 0.85, 0.2), (0.55, 0.3, 0.9), (0.2, 0.8, 0.5), (0.95, 0.5, 0.15), (0.3, 0.45, 0.95), (0.9, 0.2, 0.25)]
HAIRS = [BROWNH, BLOND, mat("blkh", (0.05, 0.04, 0.03)), GINGER, mat("grayh2", (0.75, 0.75, 0.78))]
SKINS = [C["skin"], SKIN2, SKIN3, PALE]
crowd = []
for i, sc in enumerate(CR_S):
    q = char(f"cr{i}", mat(f"crS{i}", sc), mat(f"crP{i}", (0.15 + 0.1 * (i % 3), 0.15, 0.3)), SKINS[i % 4]); face(q, "smile"); hair(q, HAIRS[i % 5], "fringe" if i % 2 else "short")
    crowd.append(q)

CAST = [theo, pip, baron, baby, mail] + crowd
for i, q in enumerate(CAST): put(q, 0, OFF); idle(q, i); blinks(q, i * 7 + 1)

# ---------- sandwich parts ----------
CRUST = mat("crust", (0.8, 0.38, 0.08), rough=0.45); CRUMB = mat("crumb", (1.0, 0.78, 0.4), rough=0.5)
HAM = mat("ham", (1.0, 0.5, 0.58), rough=0.3); CHEESE = mat("cheese", (1.0, 0.8, 0.1), rough=0.3)
LETT = mat("lettuce", (0.35, 0.85, 0.15), rough=0.35); TOM = mat("tomato", (0.95, 0.12, 0.08), rough=0.2)
PICK = mat("pickle", (0.32, 0.6, 0.1), rough=0.3); PICK2 = mat("pickle2", (0.55, 0.8, 0.25), rough=0.3); TOAST = mat("toast", (0.55, 0.28, 0.08), rough=0.5)
TH = dict(toast=0.36, bread=0.36, ham=0.12, cheese=0.08, lettuce=0.1, tomato=0.15, pickles=0.12, wheel=0.7)

def cyl_into(V, Fc, fm, mi, c, r, h, n=10, axis="z", ang=0.0):
    k = len(V)
    for zz in (-h / 2, h / 2):
        for i in range(n):
            a = 2 * math.pi * i / n; u, v = r * math.cos(a), r * math.sin(a)
            if axis == "z": p = (u, v, zz)
            else: p = (zz, u, v)
            ca, sa = math.cos(ang), math.sin(ang)
            V.append((c[0] + p[0] * ca - p[1] * sa, c[1] + p[0] * sa + p[1] * ca, c[2] + p[2]))
    for i in range(n): j = (i + 1) % n; Fc.append((k + i, k + j, k + n + j, k + n + i)); fm.append(mi)
    Fc.append(tuple(k + i for i in range(n - 1, -1, -1))); Fc.append(tuple(k + n + i for i in range(n))); fm += [mi, mi]

def layer_geo(kind, V, Fc, fm, z0, w=2.3, rnd=None):
    """append one layer to a mesh; materials: 0 crust 1 crumb 2 ham 3 cheese 4 lettuce 5 tomato 6 pickle 7 toast"""
    rnd = rnd or random
    if kind == "bread":
        cube_into(V, Fc, (0, 0, z0 + 0.18), (w, w, 0.34), fm, 0); cube_into(V, Fc, (0, 0, z0 + 0.18), (w - 0.14, w - 0.14, 0.36), fm, 1)
    elif kind == "toast":
        cube_into(V, Fc, (0, 0, z0 + 0.18), (w, w, 0.34), fm, 7)
    elif kind == "ham":
        cyl_into(V, Fc, fm, 2, (0.1, -0.05, z0 + 0.06), w * 0.6, 0.12, n=14)
    elif kind == "cheese":
        k = len(V); cube_into(V, Fc, (0, 0, z0 + 0.04), (w * 0.95, w * 0.95, 0.08), fm, 3)
        a = rnd.uniform(0.6, 0.9)
        for i in range(k, len(V)):
            x, y, z = V[i]; V[i] = (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)
    elif kind == "lettuce":
        for i in range(6):
            a = i * math.pi / 3 + rnd.uniform(-0.2, 0.2)
            cube_into(V, Fc, (math.cos(a) * w * 0.36, math.sin(a) * w * 0.36, z0 + 0.05 + 0.02 * (i % 2)), (w * 0.55, w * 0.55, 0.08), fm, 4)
    elif kind == "tomato":
        for dx, dy in ((-0.55, -0.4), (0.5, -0.35), (0.0, 0.5)): cyl_into(V, Fc, fm, 5, (dx, dy, z0 + 0.075), 0.5, 0.15, n=12)
    elif kind == "pickles":
        for i in range(6):
            a = i * math.pi / 3 + 0.3; cyl_into(V, Fc, fm, 6, (math.cos(a) * 0.65, math.sin(a) * 0.65, z0 + 0.06), 0.3, 0.12, n=10)
    elif kind == "wheel":
        cyl_into(V, Fc, fm, 3, (0, 0, z0 + 0.35), 1.45, 0.7, n=20)
    return z0 + TH[kind]

SMATS = [CRUST, CRUMB, HAM, CHEESE, LETT, TOM, PICK, TOAST]
def layer_obj(name, kind, parent, z, w=2.3, seed=0):
    V = []; Fc = []; fm = []; layer_geo(kind, V, Fc, fm, 0.0, w, random.Random(seed))
    o = mesh_from(name, V, Fc, SMATS, fm); o.parent = parent; o.location = (0, 0, z); o["layer"] = 1
    return o

def stack(name, kinds, loc, w=2.3):
    root = empty(name, OFF); root["dense"] = 1
    z = 0.0; L = []
    for i, k in enumerate(kinds):
        L.append((layer_obj(f"{name}_{i}", k, root, z, w, i), z)); z += TH[k]
    return dict(root=root, layers=L, h=z, home=loc)

def drop_in(o, z, t, h=2.2, dur=0.22):
    """layer falls in from above, lands at t with a squash"""
    o["dense"] = 1
    dkey(o, F(t - dur) - 1, (0, 0, z + h), None, (0.001, 0.001, 0.001))
    for f in range(F(t - dur), F(t) + 1):
        u = clamp01(((f - 1) / FPS - (t - dur)) / dur); dkey(o, f, (0, 0, z + h * (1 - u * u)), None, (1, 1, 1))
    for dt, s in ((0.04, (1.12, 1.12, 0.6)), (0.1, (0.96, 0.96, 1.15)), (0.16, (1, 1, 1))): dkey(o, F(t + dt), (0, 0, z), None, s)

def show_all(S_, t, on=True):
    for o, z in S_["layers"]: dkey(o, F(t), (0, 0, z), None, (1, 1, 1) if on else (0.001, 0.001, 0.001))

def wobble(o, t0, t1, a0, a1, per=0.9, base=(0, 0, 0), loc=None):
    def fn(t):
        u = clamp01((t - t0) / max(1e-3, t1 - t0)); a = a0 + (a1 - a0) * u
        return (loc, (base[0] + math.radians(a) * math.sin(2 * math.pi * t / per), base[1] + math.radians(a * 0.6) * math.sin(2 * math.pi * t / (per * 1.37) + 1), base[2]), None)
    track(o, t0, t1, fn)

# ---------- set: town square ----------
SP = (29.0, -12.5); TRP = (25.0, -12.2); CAFE = (19.0, -11.5); STG = (33.0, -25.5); WT = (46.5, -10.5)
box("plaza", (33, -17, 0.03), (30, 21, 0.06), C["plaza"])
V = []; Fc = []
for x in range(19, 48, 2):
    for y in range(-27, -7, 2): cube_into(V, Fc, (x, y, 0.065), (1.84, 1.84, 0.01))
mesh_from("plazatiles", V, Fc, [mat("tile", (0.97, 0.85, 0.62), rough=0.45)])
cyl("plate", (SP[0], SP[1], 0.1), 1.7, 0.12, WHT)
# stage
box("stage", (STG[0], STG[1], 0.5), (8, 4, 1.0), mat("stageR", (0.85, 0.12, 0.15)))
box("stage_top", (STG[0], STG[1], 1.02), (8.2, 4.2, 0.08), C["wood"])
for i in range(3): box(f"step{i}", (STG[0], STG[1] + 2.2 + i * 0.4, 0.17 + 0.33 * (2 - i) / 2), (2.4, 0.4, 0.34 + 0.33 * (2 - i)), C["wood"])
for sx in (-3.6, 3.6): box(f"stpole{sx}", (STG[0] + sx, STG[1] - 1.7, 3.0), (0.25, 0.25, 4.0), C["gold"])
box("stboard", (STG[0], STG[1] - 1.7, 4.6), (7.6, 0.2, 1.3), mat("stboardB", (0.15, 0.35, 0.85)))
MAYT = mat("goldtext", (1.0, 0.8, 0.2), rough=0.2, emit=0.3)
def text3d(name, body, loc, size, m, rot=(90, 0, 0), parent=None, extrude=0.03):
    bpy.ops.object.text_add(location=loc); tx = bpy.context.active_object; tx.name = name
    tx.data.body = body; tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"; tx.data.size = size; tx.data.extrude = extrude
    tx.rotation_euler = R(*rot); tx.data.materials.append(m)
    if parent: tx.parent = parent; tx.location = loc
    return tx
text3d("st_txt", "MAYOR", (STG[0], STG[1] - 1.58, 4.6), 1.0, MAYT, rot=(90, 0, 180))
# high chair
HC = (STG[0], STG[1] - 0.3)
for dx in (-0.45, 0.45):
    for dy in (-0.45, 0.45): box(f"hcl{dx}{dy}", (HC[0] + dx, HC[1] + dy, 1.5), (0.1, 0.1, 1.0), WHT)
box("hc_seat", (HC[0], HC[1], 2.03), (1.1, 1.1, 0.1), WHT); box("hc_back", (HC[0], HC[1] - 0.55, 2.6), (1.1, 0.1, 1.1), WHT)
box("hc_tray", (HC[0], HC[1] + 0.62, 2.45), (1.2, 0.3, 0.06), mat("trayp", (0.6, 0.85, 1.0)))
SEATZ = 2.08
# water tower
for dx in (-2.2, 2.2):
    for dy in (-2.2, 2.2): box(f"wtl{dx}{dy}", (WT[0] + dx, WT[1] + dy, 6.5), (0.35, 0.35, 13.0), mat("wtleg", (0.55, 0.6, 0.68)))
cyl("wt_tank", (WT[0], WT[1], 15.0), 3.2, 4.2, mat("wtank", (0.45, 0.75, 0.95)), n=24)
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=3.5, depth=1.8, location=(WT[0], WT[1], 18.0)); o = bpy.context.active_object; o.name = "wt_roof"; o.data.materials.append(mat("wroof", (0.9, 0.25, 0.2)))
cyl("wt_band", (WT[0], WT[1], 13.2), 3.25, 0.3, WHT, n=24)
WT_TOP = 18.9
# cafe (Pip lands on its roof)
box("cafe", (CAFE[0], CAFE[1], 2.1), (5, 5, 4.2), mat("cafeW", (0.55, 0.9, 0.8)))
box("cafe_roof", (CAFE[0], CAFE[1], 4.25), (5.3, 5.3, 0.1), mat("cafeR", (0.95, 0.95, 0.9)))
for sx, sy, w, d in ((0, -2.6, 5.4, 0.25), (0, 2.6, 5.4, 0.25), (-2.6, 0, 0.25, 5.4), (2.6, 0, 0.25, 5.4)): box(f"cafe_par{sx}{sy}", (CAFE[0] + sx, CAFE[1] + sy, 4.45), (w, d, 0.4), mat("cafeR", (0.95, 0.95, 0.9)))
ROOFZ = 4.3
for i in range(8): box(f"awn{i}", (CAFE[0] + 2.75, CAFE[1] - 2.1 + i * 0.6, 3.0), (0.8, 0.6, 0.08), RED if i % 2 else WHT, rot=(0, -0.35, 0))
box("cafe_door", (CAFE[0] + 2.53, CAFE[1] + 0.8, 1.1), (0.08, 1.2, 2.2), C["door"]); box("cafe_win", (CAFE[0] + 2.53, CAFE[1] - 1.0, 1.6), (0.08, 1.8, 1.4), C["win"])
text3d("cafe_txt", "CAFE", (CAFE[0] + 2.6, CAFE[1], 3.65), 0.55, MAYT, rot=(90, 0, 90))
# market stalls, planters, balloons, benches
STR = [RED, mat("stY", (1, 0.8, 0.1)), mat("stB", (0.2, 0.5, 0.95)), mat("stG", (0.3, 0.8, 0.35))]
for i, (x, y) in enumerate([(22.5, -20.5), (43.5, -20.5), (41.5, -15.5)]):
    box(f"stall{i}", (x, y, 0.6), (2.6, 1.4, 1.2), C["wood"])
    for k in range(6): box(f"stalla{i}_{k}", (x - 1.3 + 0.26 + k * 0.52, y, 2.6), (0.52, 1.8, 0.1), STR[i] if k % 2 else WHT, rot=(0.2, 0, 0))
    for dx in (-1.2, 1.2): box(f"stallp{i}{dx}", (x + dx, y - 0.6, 1.3), (0.1, 0.1, 2.6), WHT)
FLW = [mat("fl1", (1, 0.3, 0.5), emit=0.1), mat("fl2", (1, 0.85, 0.2)), mat("fl3", (0.6, 0.4, 1.0)), mat("fl4", (1, 1, 1))]
for i, (x, y) in enumerate([(19.2, -7.8), (47, -7.8), (19.2, -16), (47, -18), (24, -27), (42, -27)]):
    box(f"planter{i}", (x, y, 0.4), (1.6, 1.6, 0.8), mat("planter", (0.9, 0.6, 0.35)))
    ball(f"bush{i}", (x, y, 1.1), 0.75, C["leaf2"], sub=2, scale=(1, 1, 0.7))
    for k in range(5): ball(f"flw{i}_{k}", (x + 0.5 * math.cos(k * 1.3), y + 0.5 * math.sin(k * 1.3), 1.45), 0.16, FLW[(i + k) % 4], sub=1)
BAL = [RED, mat("balY", (1, 0.85, 0.1), rough=0.15), mat("balB", (0.2, 0.55, 1.0), rough=0.15), mat("balP", (0.95, 0.4, 0.8), rough=0.15), mat("balG", (0.3, 0.9, 0.4), rough=0.15)]
for i, (x, y) in enumerate([(STG[0] - 4.3, STG[1] - 1.5), (STG[0] + 4.3, STG[1] - 1.5), (20.5, -8.6), (45.5, -8.6)]):
    for k in range(5):
        bx, by, bz = x + 0.5 * math.cos(k * 1.26), y + 0.5 * math.sin(k * 1.26), 5.6 + 0.5 * (k % 2)
        ball(f"bal{i}_{k}", (bx, by, bz), 0.42, BAL[(k + i) % 5], sub=2, scale=(1, 1, 1.18))
        box(f"bals{i}_{k}", ((bx + x) / 2, (by + y) / 2, bz / 2), (0.02, 0.02, bz), WHT)
for i, (x, y) in enumerate([(37, -9.0), (22, -16.5)]):
    box(f"bench{i}", (x, y, 0.5), (2.4, 0.7, 0.12), C["wood"]); box(f"benchb{i}", (x, y + 0.32, 0.9), (2.4, 0.1, 0.6), C["wood"])
    for dx in (-1.0, 1.0): box(f"benchl{i}{dx}", (x + dx, y, 0.25), (0.12, 0.6, 0.5), C["post"])
# bunting over the plaza
BUNT = [mat("bu%d" % i, c) for i, c in enumerate([(0.95, 0.15, 0.15), (1.0, 0.8, 0.1), (0.15, 0.5, 0.95), (0.2, 0.8, 0.3), (0.9, 0.3, 0.8)])]
V = []; Fc = []; fm = []; Vs = []; Fs = []
for (xa, ya), (xb, yb) in [((19.5, -8.0), (46.5, -8.0)), ((STG[0] - 3.6, STG[1] - 1.7), (19.5, -8.0)), ((STG[0] + 3.6, STG[1] - 1.7), (46.5, -8.0))]:
    n = 30
    for i in range(n):
        u0, u1 = i / n, (i + 0.75) / n
        za, zb = 5.4 - 1.0 * math.sin(math.pi * u0), 5.4 - 1.0 * math.sin(math.pi * u1)
        pa = (xa + (xb - xa) * u0, ya + (yb - ya) * u0); pb = (xa + (xb - xa) * u1, ya + (yb - ya) * u1)
        k = len(V); V += [(pa[0], pa[1], za), (pb[0], pb[1], zb), ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2, (za + zb) / 2 - 0.55)]; Fc.append((k, k + 1, k + 2)); fm.append(i % 5)
bo = mesh_from("bunting", V, Fc, BUNT, fm); sol = bo.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.03
for sx in (19.5, 46.5): box(f"buntpole{sx}", (sx, -8.0, 2.8), (0.15, 0.15, 5.6), WHT)
# mailbox (plain red, no logos)
MB = (25.0, -8.0)
box("mb_post", (MB[0], MB[1], 0.55), (0.14, 0.14, 1.1), C["post"]); box("mb_box", (MB[0], MB[1], 1.35), (0.55, 0.8, 0.55), RED)
box("mb_slot", (MB[0] + 0.28, MB[1], 1.45), (0.02, 0.45, 0.07), C["black"]); box("mb_flag", (MB[0] - 0.3, MB[1] + 0.2, 1.6), (0.04, 0.08, 0.35), mat("flagY", (1, 0.8, 0.1)))
# trampoline
cyl("tr_frame", (TRP[0], TRP[1], 0.8), 1.6, 0.16, mat("trframe", (0.15, 0.5, 1.0)), n=24)
trmat = cyl("tr_mat", (TRP[0], TRP[1], 0.82), 1.42, 0.06, C["black"], n=24)
for k in range(6): box(f"trleg{k}", (TRP[0] + 1.45 * math.cos(k * 1.047), TRP[1] + 1.45 * math.sin(k * 1.047), 0.4), (0.1, 0.1, 0.8), mat("trframe", (0.15, 0.5, 1.0)))
TRZ = 0.85
# ladder (leans on the tower's west side)
LAD = empty("ladder", OFF); LAD["dense"] = 1
V = []; Fc = []
for sx in (-0.42, 0.42): cube_into(V, Fc, (sx, 0, 2.8), (0.12, 0.12, 5.6))
for i in range(12): cube_into(V, Fc, (0, 0, 0.35 + i * 0.44), (0.84, 0.08, 0.08))
lo = mesh_from("ladder_m", V, Fc, [mat("ladderM", (0.95, 0.65, 0.1))]); lo.parent = LAD
LADB = (SP[0], SP[1] - 2.55, 0.0); LADANG = math.radians(13)   # south side, leans toward +y
def on_ladder(s, back=0.42):  # feet position at height s along the ladder
    return (LADB[0], LADB[1] + s * math.sin(LADANG) - back, s * math.cos(LADANG))

# ---------- sandwiches ----------
T1K = ["bread", "ham", "cheese"] + ["bread"] * 12
tw1 = stack("tw1", T1K, SP)
T2K = ["bread", "lettuce", "ham", "cheese", "tomato", "bread", "ham", "pickles", "cheese", "bread", "lettuce", "tomato", "ham", "bread", "cheese",
       "bread", "pickles", "ham", "lettuce", "bread", "cheese", "tomato", "ham", "bread", "lettuce", "cheese", "pickles", "bread"]
tw2 = stack("tw2", T2K, SP)
CUTI = 14  # gull steals layers CUTI..end
t2top = empty("t2top", (0, 0, tw2["layers"][CUTI][1]), tw2["root"]); t2top["dense"] = 1
for o, z in tw2["layers"][CUTI:]: o.parent = t2top; o.location = (0, 0, z - tw2["layers"][CUTI][1])
TW2H = tw2["h"]
# mega tower: one mesh, ~48 m
MK = []; rr = random.Random(9); z = 0.0
FILL = ["ham", "cheese", "lettuce", "tomato", "pickles"]
V = []; Fc = []; fm = []
while z < 47.5:
    k = "bread" if len(MK) % 3 == 0 else ("wheel" if rr.random() < 0.06 else rr.choice(FILL))
    MK.append(k); z = layer_geo(k, V, Fc, fm, z, 2.3, rr)
MEGAH = z
mega_o = mesh_from("mega_m", V, Fc, SMATS, fm); mega = empty("mega", OFF); mega["dense"] = 1; mega_o.parent = mega
cyl("mega_pick", (0.85, 0.85, MEGAH + 1.0), 0.05, 2.0, C["wood"], mega, n=6); box("mega_flag", (1.2, 0.85, MEGAH + 1.7), (0.7, 0.03, 0.45), RED, mega)
ball("mega_olive", (0.85, 0.85, MEGAH + 0.25), 0.3, PICK, mega, sub=2)
# crumb tower: all bread, on the baron's truck
V = []; Fc = []; fm = []; z = 0.0
for i in range(52): z = layer_geo("bread", V, Fc, fm, z, 2.2)
CRUMBH = z
# ---------- baron's truck ----------
TRUCK = empty("truck", OFF); TRUCK["dense"] = 1
TP = mat("truckP", (0.5, 0.12, 0.7), rough=0.25)
box("tr_cab", (-2.4, 0, 1.5), (2.0, 2.5, 1.9), TP, TRUCK); box("tr_hood", (-3.8, 0, 1.0), (1.0, 2.4, 1.0), TP, TRUCK)
box("tr_ws", (-3.42, 0, 1.95), (0.06, 2.2, 0.8), C["win"], TRUCK); box("tr_bed", (1.0, 0, 0.95), (4.8, 2.6, 0.6), TP, TRUCK)
box("tr_trim", (-0.5, 0, 0.65), (7.6, 2.66, 0.12), C["gold"], TRUCK); box("tr_grill", (-4.32, 0, 0.95), (0.06, 1.8, 0.6), C["silver"], TRUCK)
for dy in (-0.8, 0.8): box(f"tr_hl{dy}", (-4.33, dy, 1.2), (0.05, 0.35, 0.25), mat("hl", (1, 0.95, 0.7), emit=2))
WHEELS = []
for dx in (-3.2, 2.4):
    for dy in (-1.3, 1.3):
        wp = empty(f"whp{dx}{dy}", (dx, dy, 0.55), TRUCK); WHEELS.append(wp)
        cyl(f"wh{dx}{dy}", (0, 0, 0), 0.55, 0.4, C["black"], wp, rot=R(90, 0, 0)); cyl(f"whc{dx}{dy}", (0, -0.21 if dy < 0 else 0.21, 0), 0.25, 0.04, C["gold"], wp, rot=R(90, 0, 0), n=6)
CRUMBT = empty("crumbt", (1.0, 0, 1.25), TRUCK)
co = mesh_from("crumb_m", V, Fc, SMATS, fm); co.parent = CRUMBT
box("crumb_flag", (0.4, 0, CRUMBH + 1.4), (0.8, 0.03, 0.5), PURP, CRUMBT); cyl("crumb_pick", (0, 0, CRUMBH + 0.9), 0.05, 1.8, C["gold"], CRUMBT, n=6)
CABZ = 2.45
# ---------- small props ----------
def prop_pickle(name, parent, loc=(0, 0, 0), s=1.0, rot=(90, 0, 0)):
    o = cyl(name, loc, 0.16 * s, 0.75 * s, PICK, parent, rot=R(*rot), n=10)
    for k in range(4): ball(f"{name}_b{k}", (0.15 * s * math.cos(k * 1.6), 0.15 * s * math.sin(k * 1.6), -0.25 * s + k * 0.17 * s), 0.05 * s, PICK2, o, sub=1)
    return o
def jar(name, parent, loc):
    j = empty(name, loc, parent)
    cyl(name + "_g", (0, 0, 0), 0.32, 0.65, mat("jarg", (0.7, 0.9, 0.75), rough=0.08), j); cyl(name + "_l", (0, 0, 0.38), 0.34, 0.12, RED, j)
    box(name + "_lab", (0, -0.31, 0.0), (0.42, 0.05, 0.3), mat("jarlab", (1, 0.9, 0.3)), j)
    return j
pip_pk = empty("pip_pk", (0, 0, 0), pip["handR"]); prop_pickle("pip_pickle", pip_pk, (0, -0.15, -0.1), 1.3, rot=(0, 0, 0))
pip_jar = jar("pip_jar", pip["handL"], (0.0, -0.3, -0.15))
theo_bread = empty("theo_bread", (0, 0, 0), theo["handR"]); layer_obj("theo_bread_m", "bread", theo_bread, -0.1, 1.2)
mail_bread = layer_obj("mail_hatbread", "bread", mail["head"], 0.95, 0.9)
mail_slice = empty("mail_slice", (0, 0, 0), mail["handR"]); layer_obj("mail_slice_m", "bread", mail_slice, 0.0, 0.7).rotation_euler = R(90, 0, 0)
cracker = empty("cracker", (0, 0, 0), baby["handR"])
for z_, m_ in ((0.0, mat("crk", (0.95, 0.6, 0.2))), (0.12, CHEESE), (0.2, mat("crk", (0.95, 0.6, 0.2)))): box(f"crk{z_}", (0, -0.4, z_ - 0.2), (1.0, 1.0, 0.12), m_, cracker)
toast = empty("toast", (0, 0, 0), baron["handL"]); layer_obj("toast_m", "toast", toast, -0.1, 0.9)
theo_sash = box("theo_sash", (0, 0, 1.5), (1.08, 0.58, 0.22), SASH, theo["body"], rot=R(0, -40, 0))
bulb = empty("bulb", OFF); ball("bulb_g", (0, 0, 0.25), 0.3, mat("bulbY", (1, 0.85, 0.2), emit=1.6), bulb, sub=2); cyl("bulb_b", (0, 0, -0.2), 0.17, 0.3, C["silver"], bulb, n=10); bulb["dense"] = 1
for o in (theo_bread, mail_slice, cracker, toast, pip_pk, pip_jar): o["dense"] = 1; dkey(o, 1, None, None, (0.001, 0.001, 0.001))
dkey(theo_sash, 1, None, None, (0.001, 0.001, 0.001)); vis([mail_bread], 0, False)
# sparkle star bursts (pop on big moments)
SPK = mat("spark", (1, 0.9, 0.3), emit=8)
def sparkle(name, t, loc, s=1.0, n=8):
    e = empty(name, OFF); e["dense"] = 1
    for k in range(n):
        a = 2 * math.pi * k / n; box(f"{name}_{k}", (math.cos(a) * 0.9, 0, math.sin(a) * 0.9), (0.18, 0.05, 0.18), SPK, e, rot=(0, a + 0.78, 0))
    dkey(e, F(t) - 1, OFF, None, (0.01,) * 3)
    for f in range(F(t), F(t + 0.45) + 1):
        u = ((f - 1) / FPS - t) / 0.45; dkey(e, f, loc, (0, math.radians(90 * u), 0), (s * (0.3 + 1.2 * eout(u)) * (1 - u ** 3),) * 3)
    dkey(e, F(t + 0.45) + 1, OFF, None, (0.01,) * 3)
# seagull
gull = empty("gull", OFF); gull["dense"] = 1
ball("gull_b", (0, 0, 0), 0.45, WHT, gull, sub=2, scale=(1.6, 0.8, 0.75)); ball("gull_h", (-0.7, 0, 0.3), 0.28, WHT, gull, sub=2)
box("gull_bk", (-1.0, 0, 0.25), (0.3, 0.1, 0.1), mat("beak", (1, 0.6, 0.05)), gull)
for sx in (-0.12, 0.12): box(f"gull_e{sx}", (-0.82, sx * 2, 0.38), (0.06, 0.04, 0.06), C["black"], gull)
GW = []
for sy in (-1, 1):
    wp = empty(f"gull_wp{sy}", (0, 0.25 * sy, 0.15), gull); GW.append(wp)
    box(f"gull_w{sy}", (0, 0.75 * sy, 0), (0.7, 1.5, 0.08), mat("gwing", (0.75, 0.78, 0.82)), wp)
# tumbleweed
tumble = empty("tumble", OFF); tumble["dense"] = 1
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.55); tw_ = bpy.context.active_object; tw_.name = "tumble_m"; tw_.parent = tumble
tw_.data.materials.append(mat("tumbleM", (0.65, 0.45, 0.2), rough=0.8)); wf = tw_.modifiers.new("wf", "WIREFRAME"); wf.thickness = 0.06
# pickle mountain (one mesh)
V = []; Fc = []; fm = []; rp = random.Random(4)
for i in range(110):
    h = rp.uniform(0, 1) ** 1.6; ang = rp.uniform(0, 2 * math.pi); rad = (1 - h) * 2.3 * rp.uniform(0.2, 1)
    cyl_into(V, Fc, fm, i % 2, (math.cos(ang) * rad, math.sin(ang) * rad, 0.2 + h * 3.6), 0.2, 0.8, n=8, axis="x", ang=rp.uniform(0, 3.14))
pile = empty("pile", OFF); pile["dense"] = 1; po = mesh_from("pile_m", V, Fc, [PICK, PICK2], fm); po.parent = pile
# giant fork
fork = empty("fork", OFF); fork["dense"] = 1; FM = mat("forkM", (0.9, 0.92, 0.95), rough=0.12)
box("fork_h", (0, 0, 16), (1.1, 0.35, 16), FM, fork); box("fork_n", (0, 0, 7.4), (2.6, 0.4, 1.4), FM, fork)
for k in range(4): box(f"fork_t{k}", (-1.05 + k * 0.7, 0, 4.2), (0.32, 0.32, 5.6), FM, fork)
# cloud ring the mega tower punches through
for k, a in enumerate([-10, 40, 100, 160, 220, 270]):
    a = math.radians(a); cloud(f"ring{k}", SP[0] + math.cos(a) * 9.5, SP[1] + math.sin(a) * 9.5, 40 + (k % 3), n=3, r0=3, r1=4.3)
# townsfolk items
ITEMS = {}
def item(name, kind):
    e = empty(name, OFF); e["dense"] = 1
    if kind == "lettuce": ball(name + "_m", (0, 0, 0), 0.5, LETT, e, sub=2)
    elif kind == "tomato": ball(name + "_m", (0, 0, 0), 0.45, TOM, e, sub=2); box(name + "_st", (0, 0, 0.45), (0.15, 0.15, 0.12), C["leaf"], e)
    elif kind == "wheel": cyl(name + "_m", (0, 0, 0), 0.9, 0.55, CHEESE, e, n=20)
    elif kind == "loaf": box(name + "_m", (0, 0, 0), (0.9, 0.5, 0.5), CRUST, e)
    ITEMS[name] = e; return e
# ================= TIMELINE (word-timed) =================
SPX, SPY = SP
PZ = 0.16                     # plate top
def at(o, t, loc, rot=(0, 0, 0), scl=None): dkey(o, F(t), loc, rot, scl)
PROPS = [tw1["root"], tw2["root"], LAD, mega, TRUCK, gull, tumble, pile, fork, bulb]
for o in PROPS: at(o, 0, OFF)
def props(t, **kw):
    """place listed props, send every other prop off-stage at shot start t"""
    m = dict(tw1=tw1["root"], tw2=tw2["root"], lad=LAD, mega=mega, truck=TRUCK, gull=gull, tumble=tumble, pile=pile, fork=fork, bulb=bulb)
    for k, o in m.items():
        if k in kw: v = kw[k]; at(o, t, v[0], v[1] if len(v) > 1 else (0, 0, 0), v[2] if len(v) > 2 else (1, 1, 1))
        else: at(o, t, OFF)

def stage(t, spots):
    used = {id(s[0]) for s in spots}
    for q in CAST:
        if id(q) not in used: put(q, t, OFF)
    for s in spots: stand(s[0], t, s[1], s[2], s[3] if len(s) > 3 else None)

def show(o, t, on=True): dkey(o, F(t), None, None, (1, 1, 1) if on else (0.001, 0.001, 0.001))
def popin(o, t, s=1.0, dur=0.3):
    dkey(o, F(t) - 1, None, None, (0.001,) * 3)
    for f in range(F(t), F(t + dur) + 1):
        u = ((f - 1) / FPS - t) / dur; v = s * eback(u, 2.4); dkey(o, f, None, None, (max(v, 0.001),) * 3)
def tears(p, t, on): vis(p["tears"], t, on)
LAD_ROT = (-LADANG, 0, 0)
TW2_ON = ((SPX, SPY, PZ),)
def ladder_pos(p, s, sc=1.0):
    x, y, z = on_ladder(s); return (x, y, z)
BABY_SEAT = (HC[0], HC[1], SEATZ - 0.39)
def baby_sit(t, expr="smile"):
    stand(baby, t, BABY_SEAT, math.pi, expr); sit(baby, t)

EV = []   # (time, sfx kind)
def sfx(t, k): EV.append(dict(t=round(t, 3), k=k))

# ===== A1 0-4.25 HOOK: Theo teeters on a ladder atop a wobbling sandwich tower =====
props(0, tw2=TW2_ON[0:1] + ((0, 0, 0),), lad=(LADB, LAD_ROT))
last = tw2["layers"][-1][0]
for o, z in tw2["layers"]: show(o, 0)
show(last, 0, False); drop_in(last, tw2["layers"][-1][1] - tw2["layers"][CUTI][1], 2.37, 1.2, 0.18)
stage(0, [(theo, on_ladder(4.3), 0, "worried"), (pip, (SPX + 1.9, SPY - 3.7, 0), face_dir(SPX + 1.9, SPY - 3.7, SPX + 1.8, SPY - 8.8), "grin")])
show(theo_bread, 0); show(theo_bread, 2.3); show(theo_bread, 2.37, False)
seq(theo, "armR", [(0, -165, 0, 10), (1.9, -175, 0, 15), (2.2, -150, 0, 5), (2.37, -120, 0, 0), (2.6, -110, 0, -10)])
seq(theo, "armL", [(0, -120, 0, -5), (2.6, -120, 0, -5), (3.55, -110, 0, -5), (3.75, -175, 25, 0), (4.25, -168, 20, 0)])
seq(theo, "armR", [(3.55, -110, 0, -10), (3.75, -175, -25, 0), (4.25, -168, -20, 0)])
bkey(theo, 0, 0, 1, 0, -6); bkey(theo, 0.6, 0, 1, 0, 7); bkey(theo, 1.2, 0, 1, 0, -6); bkey(theo, 1.8, 0, 1, 0, 5); bkey(theo, 2.4, 0, 1, 0, -3)
set_expr(theo, 2.37, "smile"); set_expr(theo, 3.63, "grin")
popin(theo_sash, 3.63, 1.0); sparkle("spkA1", 3.63, (on_ladder(4.3)[0], on_ladder(4.3)[1] - 0.7, on_ladder(4.3)[2] + 1.7), 1.4)
bkey(theo, 3.5, 0, 1); bkey(theo, 3.63, 0.1, 1.08); bkey(theo, 3.8, 0, 0.95); bkey(theo, 3.95, 0, 1)
show(pip_pk, 0); seq(pip, "armR", [(0, -165, 0, 0), (4.25, -165, 0, 0)]); seq(pip, "armL", [(0, -20, 0, -10), (3.5, -20, 0, -10), (3.75, -170, 15, 0)])
hop(pip, 0.5, 0.5, 0.45); hop(pip, 1.6, 0.5, 0.45); hop(pip, 3.63, 0.9, 0.5)
wobble(tw2["root"], 0, 4.25, 2.5, 4.0, 0.95, loc=(SPX, SPY, PZ))
sfx(0.05, "wobble"); sfx(2.37, "pop"); sfx(3.63, "chime"); sfx(3.63, "pop"); sfx(1.6, "boing_s")

# ===== B1 4.25-6.40 the mayor is a baby =====
props(4.25)
stage(4.25, [(baby, BABY_SEAT, math.pi, "smile")]); sit(baby, 4.25); show(theo_sash, 4.25, False)
seq(baby, "armL", [(4.25, -60, 0, 0), (5.45, -60, 0, 0), (5.6, -150, 20, 0), (5.8, -70, 0, 0), (5.95, -150, 20, 0), (6.15, -70, 0, 0)])
seq(baby, "armR", [(4.25, -60, 0, 0), (5.45, -60, 0, 0), (5.6, -150, -20, 0), (5.8, -70, 0, 0), (5.95, -150, -20, 0), (6.15, -70, 0, 0)])
bkey(baby, 5.5); bkey(baby, 5.67, 0.18, 1.1); bkey(baby, 5.85, 0, 0.9); bkey(baby, 6.0, 0, 1)
set_expr(baby, 5.67, "grin"); sfx(5.67, "squeak")

# ===== B2 6.40-8.12 her sandwich is one cracker =====
baby_sit(6.40, "smile"); show(cracker, 6.40)
seq(baby, "armR", [(6.40, -30, 0, 15), (7.4, -30, 0, 15), (7.65, -175, 0, 0), (8.12, -170, 0, 0)])
seq(baby, "armL", [(6.40, -50, 0, 0), (7.5, -50, 0, 0), (7.7, -120, 0, -20)])
set_expr(baby, 7.65, "grin"); sparkle("spkB2", 7.68, (HC[0] + 0.25, HC[1] + 0.2, 3.95), 0.7)
bkey(baby, 7.5); bkey(baby, 7.65, 0.1, 1.08); bkey(baby, 7.85, 0, 1)
sfx(7.65, "chime")

# ===== B3 8.12-9.62 slow year: a tumbleweed rolls through the empty square =====
baby_sit(8.12, "neutral"); show(cracker, 8.12)
seq(baby, "armR", [(8.12, -80, 0, 0)]); set_expr(baby, 8.7, "O"); set_expr(baby, 9.3, "neutral")
track(tumble, 8.12, 9.62, lambda t: ((38.0 - 12.0 * (t - 8.12) / 1.5 * 1.0, -19.0, 0.55 + 0.35 * abs(math.sin((t - 8.12) * 5.5))), (0, math.radians(-480 * (t - 8.12)), 0), (1, 1, 1)))
sfx(8.2, "wind"); sfx(8.93, "whoosh_s")

# ===== C1 9.62-12.48 me and Pip decided to run =====
props(9.62)
TH_A, TH_B = (8.0, 1.7, 0), (13.6, 1.7, 0); PI_A, PI_B = (8.4, 0.75, 0), (14.0, 0.75, 0)
stage(9.62, [(theo, TH_A, math.pi / 2, "smile"), (pip, PI_A, math.pi / 2, "grin")])
show(pip_pk, 9.62); show(pip_jar, 9.62, False); show(cracker, 9.62, False)
walk(theo, 9.62, 11.85, TH_A, TH_B, math.pi / 2, 0.34)
walk(pip, 9.62, 11.85, PI_A, PI_B, math.pi / 2, 0.27, 34, arms=False, bob=0.12)
seq(pip, "armR", [(9.62, -40, 0, 0), (11.85, -40, 0, 0)])
seq(pip, "armL", [(9.62, 10, 0, 0), (10.95, 10, 0, 0), (11.17, -160, 30, 0), (11.32, -150, 0, 0), (11.47, -165, 35, 0), (11.62, -150, 0, 0), (11.85, -20, 0, 0)])
seq(pip, "head", [(11.0, 0, 0, 0), (11.17, 0, 0, -30), (11.7, 0, 0, -30), (11.9, 0, 0, 0)])
# "run": anticipation crouch, then a heroic hop with fists up
hop(theo, 12.12, 0.55, 0.45); hop(pip, 12.15, 0.75, 0.45)
seq(theo, "armR", [(11.95, 0, 0, 0), (12.05, 20, 0, 0), (12.25, -170, 0, 5), (12.48, -165, 0, 5)])
seq(theo, "armL", [(11.95, 0, 0, 0), (12.05, 20, 0, 0), (12.25, -40, 0, -20)])
seq(pip, "armR", [(12.0, 10, 0, 0), (12.25, -170, -15, 0)]); seq(pip, "armL", [(12.0, 10, 0, 0), (12.25, -170, 15, 0)])
set_expr(theo, 12.17, "grin"); sfx(12.17, "whoosh_s"); sfx(11.17, "pop_s")

# ===== C2 12.48-13.50 Pip: "Extra pickles!" =====
stage(12.48, [(pip, PI_B, face_dir(PI_B[0], PI_B[1], 16.1, -0.6), "grin")])
seq(pip, "armR", [(12.48, -170, -15, 0), (13.5, -170, -15, 0)]); seq(pip, "armL", [(12.48, -60, 0, 0), (12.6, -175, 25, 0), (13.5, -170, 20, 0)])
hop(pip, 12.62, 0.9, 0.5); talk(pip, 12.57, 13.36, 0.1, 2.0)
sfx(12.6, "boing")

# ===== C3 13.50-15.40 Pip says that about everything (Theo turns to us, deadpan) =====
T3, P3 = (13.0, 1.5, 0), (14.3, 1.3, 0)
stage(13.50, [(theo, T3, face_dir(13.0, 1.5, 14.3, 1.3), "neutral"), (pip, P3, face_dir(14.3, 1.3, 13.0, 1.5), "grin")])
show(pip_jar, 13.50); show(pip_pk, 13.50, False)
seq(pip, "armL", [(13.5, -70, 0, 25), (15.4, -70, 0, 25)]); seq(pip, "armR", [(13.5, -70, 0, -25), (15.4, -70, 0, -25)])
talk(pip, 13.6, 14.45, 0.1, 2.0); hop(pip, 13.75, 0.35, 0.35); hop(pip, 14.3, 0.35, 0.35)
seq(theo, "head", [(13.5, 0, 0, 0), (14.3, 0, 0, 0), (14.55, 0, 0, -78), (15.4, 0, 0, -80)])
put(theo, 14.6, T3, face_dir(13.0, 1.5, 14.3, 1.3))
track(theo["root"], 14.6, 15.0, lambda t: (T3, (0, 0, face_dir(13.0, 1.5, 14.3, 1.3) - math.radians(25) * eio((t - 14.6) / 0.4)), None))
seq(theo, "head", [(14.6, 0, 0, -78), (15.0, 0, 0, -55)])
sfx(14.75, "cricket")

# ===== D1 15.40-19.25 try one: ham, cheese, twelve slices of bread =====
props(15.40, tw1=((SPX, SPY, PZ),))
for o, z in tw1["layers"]: show(o, 15.40, False)
DT = [15.55, 16.74, 17.02] + [17.68 + 0.105 * k for k in range(12)]
for (o, z), t in zip(tw1["layers"], DT): drop_in(o, z, t, 1.6, 0.16); sfx(t, "pop" if t < 17.5 else "pop_s")
TD1, PD1 = (SPX - 1.9, SPY - 1.0, 0), (SPX + 1.9, SPY - 1.0, 0)
stage(15.40, [(theo, TD1, math.radians(-15), "smile"), (pip, PD1, math.radians(15), "grin")])
show(pip_jar, 15.40, False); show(pip_pk, 15.40)
k_ = []
for t in DT: k_ += [(t - 0.14, -150, 0, -30), (t - 0.02, -60, 0, -40)]
seq(theo, "armR", [(15.4, -20, 0, 0)] + k_ + [(19.25, -40, 0, -20)])
seq(theo, "armL", [(15.4, -10, 0, 0), (17.6, -10, 0, 0), (17.8, -100, 0, 20), (19.25, -100, 0, 20)])
for t in (16.74, 17.02, 18.0, 18.6): hop(pip, t, 0.4, 0.35)
seq(pip, "armR", [(15.4, -160, 0, 0)]); seq(pip, "armL", [(15.4, -150, 20, 0), (16.6, -150, 20, 0), (16.8, -100, 0, 20), (17.0, -160, 25, 0)])
set_expr(theo, 18.4, "worried")
wobble(tw1["root"], 15.40, 19.25, 0.0, 4.5, 0.8, loc=(SPX, SPY, PZ))

# ===== D2 19.25-21.10 it tips over onto the mailman =====
props(19.25, tw1=((SPX, SPY, PZ),))
for o, z in tw1["layers"]: show(o, 19.25)
MY = SPY + 4.4
stage(19.25, [(theo, TD1, math.radians(-15), "worried"), (pip, PD1, math.radians(15), "O"), (mail, (SPX - 3.6, MY, 0), math.pi / 2, "smile")])
dkey(mail["root"], 1, None, None, (1, 1, 1)); dkey(mail["root"], F(20.54) - 1, None, None, (1, 1, 1))
walk(mail, 19.25, 20.54, (SPX - 2.8, MY, 0), (SPX + 0.9, MY, 0), math.pi / 2, 0.32, 26, ease=0.15)
PIV_L, PIV_W = Vector((0, 1.15, 0)), Vector((SPX, SPY + 1.15, PZ))
def tip(t):
    if t < 19.75: a = math.radians(4.5) * math.sin(2 * math.pi * t / 0.8)
    elif t < 19.95: a = math.radians(5) * eio((t - 19.75) / 0.2)
    elif t < 20.54: a = math.radians(5) - math.radians(95) * ein((t - 19.95) / 0.59)
    elif t < 20.66: a = math.radians(-90) + math.radians(7) * math.sin(math.pi * (t - 20.54) / 0.12)
    else: a = math.radians(-90)
    rot = Euler((a, 0, 0)); loc = PIV_W - rot.to_matrix() @ PIV_L
    return (tuple(loc), (a, 0, 0), None)
track(tw1["root"], 19.25, 21.10, tip)
track(mail["root"], 20.54, 21.10, lambda t: ((SPX + 0.9, MY, 0), (0, 0, math.pi / 2), (1.25, 1.25, 0.4)))
set_expr(mail, 20.3, "O"); seq(mail, "head", [(20.2, 0, 0, 0), (20.4, -25, 0, 30)])
seq(theo, "armL", [(19.25, -10, 0, 0), (20.3, -10, 0, 0), (20.5, -110, 0, -20)]); seq(theo, "armR", [(19.25, -10, 0, 0), (20.3, -10, 0, 0), (20.5, -110, 0, 20)])
set_expr(theo, 20.54, "O"); seq(pip, "armL", [(19.25, 0, 0, 0), (20.4, 0, 0, 0), (20.6, -160, 0, 40)]); seq(pip, "armR", [(19.25, 0, 0, 0), (20.4, 0, 0, 0), (20.6, -160, 0, -40)])
sfx(19.75, "creak"); sfx(20.15, "whoosh"); sfx(20.54, "crash")

# ===== D3 21.10-22.75 he delivered it anyway =====
props(21.10, tw1=((SPX, SPY, PZ), (math.radians(-90), 0, 0)))
at(tw1["root"], 21.10, tuple(PIV_W - Euler((math.radians(-90), 0, 0)).to_matrix() @ PIV_L), (math.radians(-90), 0, 0))
MD = (MB[0] + 0.85, MB[1], 0)
stage(21.10, [(mail, MD, -math.pi / 2, "smile")]); dkey(mail["root"], F(21.10), None, None, (1, 1, 1)); vis([mail_bread], 21.10, True); vis([mail_bread], 22.75, False)
show(mail_slice, 21.10); show(mail_slice, 21.55); show(mail_slice, 21.6, False)
seq(mail, "armR", [(21.10, -60, 0, 0), (21.3, -70, 0, 0), (21.42, -95, 0, 0), (21.6, -90, 0, 0), (21.9, -20, 0, 0)])
track(mail["root"], 21.95, 22.3, lambda t: (MD, (0, 0, -math.pi / 2 - (math.pi / 2) * eio((t - 21.95) / 0.35)), None))
seq(mail, "head", [(21.8, 0, 0, 0), (21.98, 0, 0, -45), (22.3, 0, 0, 0)])
seq(mail, "armL", [(21.10, 0, 0, 0), (22.05, 0, 0, 0), (22.25, -150, 0, 30), (22.45, -140, 0, 30), (22.75, -150, 0, 30)])
set_expr(mail, 22.06, "grin"); sfx(21.42, "slide"); sfx(22.1, "ding")

# ===== E1 22.75-24.98 try two: we climbed a ladder =====
props(22.75, tw2=((SPX, SPY, PZ),), lad=(LADB, LAD_ROT))
for o, z in tw2["layers"]: show(o, 22.75)
stage(22.75, [(theo, on_ladder(0), math.pi, "smile"), (pip, (SPX - 1.6, SPY - 3.7, 0), face_dir(SPX - 1.6, SPY - 3.7, SPX, SPY - 2.6), "grin")])
show(pip_pk, 22.75); show(pip_jar, 22.75, False)
def climb(t):
    s = 4.3 * eio((t - 22.85) / 1.55); return (on_ladder(s), (0, 0, math.pi), None)
track(theo["root"], 22.75, 24.98, climb)
for f in range(F(22.75), F(24.98) + 1):
    t = (f - 1) / FPS; w = 1.0 if 22.85 < t < 24.4 else 0.0
    if 24.4 <= t < 24.6: w = 1 - (t - 24.4) / 0.2
    ph = (t - 22.85) / 0.3 * math.pi; s_ = math.sin(ph) * w
    for part, v in (("armL", (-135 + 30 * s_, 0, 0)), ("armR", (-135 - 30 * s_, 0, 0)), ("legL", (-35 - 30 * s_ * 1 if w else -10, 0, 0)), ("legR", (-35 + 30 * s_ if w else -10, 0, 0))):
        p_ = theo[part]; p_.rotation_euler = R(*v); p_.keyframe_insert("rotation_euler", frame=f)
seq(theo, "head", [(22.75, -15, 0, 0), (24.98, -20, 0, 0)])
for k in range(6): sfx(23.0 + 0.27 * k, "clank")
sfx(24.46, "pop_s")

# ===== E2 24.98-25.95 Pip: "Extra pickles!" =====
PE2 = (SPX - 1.5, SPY - 3.7, 0)
stage(24.98, [(pip, PE2, face_dir(PE2[0], PE2[1], SPX - 0.3, SPY - 6.2), "grin"), (theo, on_ladder(4.3), math.pi, "smile")])
seq(theo, "armL", [(24.98, -120, 0, 0)]); seq(theo, "armR", [(24.98, -120, 0, 0)])
seq(pip, "armR", [(24.98, -90, 0, 0), (25.1, -175, -10, 0)]); seq(pip, "armL", [(24.98, -30, 0, 0), (25.12, -170, 20, 0)])
hop(pip, 25.08, 0.8, 0.45); talk(pip, 25.07, 25.86, 0.1, 2.0); sfx(25.1, "boing")

# ===== E3 25.95-28.28 a seagull stole the whole top half =====
stage(25.95, [(theo, on_ladder(4.3), 0, "grin"), (pip, PE2, face_dir(PE2[0], PE2[1], SPX, SPY), "grin")])
track(theo["root"], 26.68, 27.2, lambda t: (on_ladder(4.3), (0, 0, math.radians(-150) * eio((t - 26.68) / 0.5)), None))
ZC = tw2["layers"][CUTI][1]; TOPZ = PZ + TW2H
GRAB = Vector((SPX + 0.1, SPY, TOPZ + 0.55))
def gpos(t):
    if t < 26.59:
        u = eout((t - 25.95) / 0.64); a = Vector((SPX + 9.0, SPY + 1.5, 10.0))
        p_ = a.lerp(GRAB, u); p_.z += -1.5 * math.sin(math.pi * u) * 0.0; return p_
    u = ein((t - 26.59) / 1.7) * 0.75 + 0.25 * ((t - 26.59) / 1.7)
    return GRAB.lerp(Vector((SPX - 13.0, SPY + 3.0, 14.5)), u) + Vector((0, 0, 0.6 * math.sin(math.pi * clamp01((t - 26.59) / 0.5))))
track(gull, 25.95, 28.28, lambda t: (tuple(gpos(t)), (0, math.radians(8 * math.sin(t * 6)), math.radians(6) if t > 26.59 else 0), (1.2, 1.2, 1.2)))
for f in range(F(25.95), F(28.28) + 1):
    t = (f - 1) / FPS; a = math.radians(40 * math.sin(2 * math.pi * t / 0.3))
    for i, wp in enumerate(GW): wp.rotation_euler = (a * (1 if i else -1), 0, 0); wp.keyframe_insert("rotation_euler", frame=f)
at(t2top, 25.95, (0, 0, ZC))
track(t2top, 26.59, 28.28, lambda t: (tuple(gpos(t) - Vector((SPX, SPY, PZ)) - Vector((0, 0, TW2H - ZC + 0.55))), (0, 0, math.radians(-25) * eio((t - 26.6) / 1.5)), None))
at(tw2["root"], 25.95, (SPX, SPY, PZ))
seq(theo, "armL", [(25.95, 0, 95, 0), (26.5, 0, 95, 0), (26.7, -175, 20, 0), (28.28, -170, 20, 0)]); seq(theo, "armR", [(25.95, 0, -95, 0), (26.5, 0, -95, 0), (26.75, -160, -20, 0)])
seq(theo, "head", [(25.95, 0, 0, 0), (26.55, 0, 0, 0), (26.7, -20, 0, -60), (27.0, -35, 0, -30), (28.28, -40, 0, -20)])
set_expr(theo, 26.6, "O"); set_expr(theo, 27.6, "worried")
sfx(26.23, "squawk"); sfx(26.0, "whoosh"); sfx(26.59, "snatch"); sfx(27.1, "whoosh_s")

# ===== F1 28.28-30.30 try three: a trampoline =====
props(28.28, tw2=((SPX, SPY, PZ),))
at(t2top, 28.28, (0, 0, ZC))
TF1 = (SPX - 1.6, SPY - 2.2, 0)
stage(28.28, [(theo, TF1, math.radians(-50), "smile"), (pip, (TRP[0], TRP[1], TRZ), math.radians(-20), "grin")])
show(pip_pk, 28.28, False); show(pip_jar, 28.28)
LAND = [28.58, 29.18, 29.73]
def bounce(t):
    if t < LAND[0]: u = (t - 28.28) / (LAND[0] - 28.28); z = 1.1 * (1 - u * u)
    elif t < LAND[1]: u = (t - LAND[0]) / (LAND[1] - LAND[0]); z = 1.5 * 4 * u * (1 - u)
    elif t < LAND[2]: u = (t - LAND[1]) / (LAND[2] - LAND[1]); z = 1.6 * 4 * u * (1 - u)
    elif t < 29.88: z = -0.25 * math.sin(math.pi * (t - LAND[2]) / 0.15)
    else: z = 9.0 * eout((t - 29.88) / 0.9) * 1.0
    return ((TRP[0], TRP[1], TRZ + z), (0, 0, math.radians(-20)), None)
track(pip["root"], 28.28, 30.30, bounce)
for t in LAND[:2]: bkey(pip, t - 0.06); bkey(pip, t, 0, 0.8); bkey(pip, t + 0.08, 0, 1.1); bkey(pip, t + 0.18, 0, 1)
bkey(pip, 29.66); bkey(pip, 29.8, 0, 0.62); bkey(pip, 29.95, 0, 1.25); bkey(pip, 30.2, 0, 1.05)
seq(pip, "armL", [(28.28, -150, 20, 0), (29.7, -150, 20, 0), (29.8, -40, 0, 0), (30.0, -175, 15, 0)]); seq(pip, "armR", [(28.28, -150, -20, 0), (29.7, -150, -20, 0), (29.8, -40, 0, 0), (30.0, -175, -15, 0)])
seq(pip, "legL", [(28.28, -10, 0, 0)]); seq(pip, "legR", [(28.28, 10, 0, 0)])
set_expr(pip, 29.8, "O")
seq(theo, "head", [(28.28, 0, 0, 0), (29.8, 0, 0, 0), (30.1, -30, 0, 0)])
set_expr(theo, 29.9, "O")
for t in LAND[:2]: sfx(t, "boing_s")
sfx(29.73, "boing_big")

# ===== F2 30.30-32.95 he bounced so high he landed on the roof =====
stage(30.30, [(pip, (TRP[0], TRP[1], TRZ + 9), math.radians(-20), "O")])
LANDP = (CAFE[0] + 0.8, CAFE[1] - 0.6, ROOFZ - 0.555)
def fly(t):
    a = (TRP[0], TRP[1], TRZ + 9.0); pk = 31.35
    if t < pk: u = eout((t - 30.30) / (pk - 30.30)); z = a[2] + (15.5 - a[2]) * u
    else: u = ein((t - pk) / (32.66 - pk)); z = 15.5 + (LANDP[2] - 15.5) * u
    w = eio((t - 30.30) / (32.66 - 30.30))
    x = a[0] + (LANDP[0] - a[0]) * w; y = a[1] + (LANDP[1] - a[1]) * w
    if t >= 32.66:
        x, y, z = LANDP; z += 0.25 * math.sin(math.pi * clamp01((t - 32.66) / 0.18)) * (t < 32.84)
    spin = math.radians(-360) * eio((t - 30.45) / 1.95)
    rz = math.radians(-20) + (math.pi / 2 - math.radians(-20)) * eio((t - 31.8) / 0.8)
    return ((x, y, z), (spin, 0, rz), None)
track(pip["root"], 30.30, 32.95, fly)
seq(pip, "armL", [(30.3, -175, 15, 0), (31.3, -175, 40, 0), (32.6, -160, 30, 0), (32.66, -40, 0, 0)]); seq(pip, "armR", [(30.3, -175, -15, 0), (31.3, -175, -40, 0), (32.6, -160, -30, 0), (32.66, -40, 0, 0)])
seq(pip, "legL", [(30.3, 0, 0, 0), (31.0, -40, 0, 0), (32.4, -40, 0, 0), (32.66, -88, 0, 0)]); seq(pip, "legR", [(30.3, 0, 0, 0), (31.0, 20, 0, 0), (32.4, 20, 0, 0), (32.66, -88, 0, 0)])
bkey(pip, 32.6); bkey(pip, 32.66, 0, 0.7); bkey(pip, 32.8, 0, 1.1); bkey(pip, 32.95, 0, 1)
sfx(30.4, "boing_big"); sfx(30.6, "whoosh"); sfx(32.66, "thud")

# ===== F3 32.95-34.95 ...still holding the pickles =====
stage(32.95, [(pip, LANDP, math.pi / 2, "O")]); sit(pip, 32.95)
show(pip_jar, 32.95)
for f in range(F(32.95), F(33.95) + 1):
    t = (f - 1) / FPS; w = 1 - eio((t - 32.95) / 1.0)
    pip["head"].rotation_euler = (math.radians(10 * math.sin(t * 13) * w), math.radians(14 * math.cos(t * 13) * w), 0); pip["head"].keyframe_insert("rotation_euler", frame=f)
seq(pip, "armL", [(32.95, -40, 0, 0), (33.9, -40, 0, 0), (34.2, -178, 10, 0), (34.95, -172, 10, 0)]); seq(pip, "armR", [(32.95, -40, 0, 0), (33.95, -40, 0, 0), (34.25, -150, -30, 0)])
set_expr(pip, 33.95, "grin"); sparkle("spkF3", 34.25, (LANDP[0] + 0.2, LANDP[1], LANDP[2] + 2.6), 0.8)
bkey(pip, 34.1); bkey(pip, 34.22, 0.12, 1.08); bkey(pip, 34.4, 0, 1)
sfx(33.0, "tweet"); sfx(34.2, "chime")

# ===== G1 34.95-36.50 then the music stopped =====
props(34.95, tw2=((SPX, SPY, PZ),))
TG, PG = (SPX - 1.5, SPY - 2.2, 0), (SPX + 0.3, SPY - 2.5, 0)
stage(34.95, [(theo, TG, 0, "grin"), (pip, PG, 0, "grin")])
show(pip_jar, 34.95, False); show(pip_pk, 34.95)
for i, t in enumerate([35.0, 35.25, 35.5, 35.75]):
    s = 1 if i % 2 else -1
    seq(theo, "armL", [(t, -150 if s > 0 else -40, 20, 0)]); seq(theo, "armR", [(t, -40 if s > 0 else -150, -20, 0)])
    seq(pip, "armL", [(t, -40 if s > 0 else -160, 20, 0)]); seq(pip, "armR", [(t, -160 if s > 0 else -40, -20, 0)])
    bkey(theo, t, 0.12 * (i % 2), 1, 0, 8 * s); bkey(pip, t, 0.2 * ((i + 1) % 2), 1, 0, -8 * s)
for p_ in (theo, pip):
    bkey(p_, 35.91); seq(p_, "head", [(35.91, 0, 0, 0), (36.05, 0, 0, 55), (36.5, 0, 0, 60)])
    set_expr(p_, 36.0, "worried")
track(theo["root"], 36.08, 36.5, lambda t: (TG, (0, 0, math.radians(25) * eio((t - 36.08) / 0.4)), None))
track(pip["root"], 36.12, 36.5, lambda t: (PG, (0, 0, math.radians(25) * eio((t - 36.12) / 0.38)), None))
sfx(35.91, "scratch")

# ===== G2 36.50-38.85 Baron Crumbsworth rolled into town =====
props(36.50, truck=((72, -2.5, 0),))
TX0, TX1 = 72.0, 40.5
def tx(t): return TX0 + (TX1 - TX0) * eout((t - 36.55) / 1.9)
def truck_at(t):
    a = 0.0
    if t > 38.45: d = t - 38.45; a = math.radians(-3.0) * math.exp(-d * 6) * math.cos(d * 22)
    return ((tx(t), -2.5, 0), (0, a, 0), None)
track(TRUCK, 36.50, 38.85, truck_at)
for f in range(F(36.5), F(38.85) + 1):
    t = (f - 1) / FPS
    for wp in WHEELS: wp.rotation_euler = (0, -(TX0 - tx(t)) / 0.55, 0); wp.keyframe_insert("rotation_euler", frame=f)
    d = max(0, t - 38.45); CRUMBT.rotation_euler = (0, math.radians(2.5) * math.exp(-d * 3) * math.sin(d * 9) if t > 38.45 else 0, 0); CRUMBT.keyframe_insert("rotation_euler", frame=f)
stage(36.50, [(baron, (TX0 - 2.4, -2.5, CABZ), -math.pi / 2, "smug")])
track(baron["root"], 36.50, 38.85, lambda t: ((tx(t) - 2.4, -2.5, CABZ), (0, 0, -math.pi / 2), (1.08,) * 3))
seq(baron, "armL", [(36.5, -75, 0, -55)]); seq(baron, "armR", [(36.5, -75, 0, 55)])
show(cane, 36.50, False)
sfx(36.55, "engine"); sfx(37.6, "horn"); sfx(38.4, "brake")

# ===== G3 38.85-41.60 "Step aside, peasants. Behold..." =====
props(38.85, truck=((TX1, -2.5, 0),))
BZ = (TX1 - 2.4, -2.5, CABZ)
stage(38.85, [(baron, BZ, face_dir(BZ[0], BZ[1], 36.2, -6.6), "smug")]); show(cane, 38.85)
talk(baron, 38.95, 42.86, 0.12, 1.8)
seq(baron, "armR", [(38.85, -30, 0, 0), (39.8, -30, 0, 0), (40.02, -95, 0, 0), (40.4, -90, 0, 0), (40.6, -120, -60, 0), (40.8, -150, -80, 0), (41.6, -150, -80, 0)])
seq(baron, "armL", [(38.85, -60, 0, -50), (40.5, -60, 0, -50), (40.8, -150, 75, 0), (41.6, -150, 75, 0)])
seq(baron, "head", [(38.85, 0, 0, 0), (39.3, 12, 0, -15), (40.0, -5, 0, 0), (40.66, -15, 0, 0)])
bkey(baron, 40.55); bkey(baron, 40.66, -0.05, 0.9); bkey(baron, 40.85, 0.05, 1.08); bkey(baron, 41.1, 0, 1)
sfx(40.02, "whoosh_s"); sfx(40.66, "sting_s")

# ===== G4 41.60-43.12 ...the Crumb Tower! (tilt up) =====
props(41.60, truck=((TX1, -2.5, 0),))
stage(41.60, [(baron, BZ, face_dir(BZ[0], BZ[1], 36.2, -6.6), "smug")]); show(cane, 41.6)
seq(baron, "armR", [(41.6, -150, -75, 0)]); seq(baron, "armL", [(41.6, -150, 75, 0)])
sfx(42.34, "sting")

# ===== H1 43.12-45.68 taller than the water tower =====
props(43.12, truck=((TX1, -2.5, 0),))
TH1, PH1 = (34.8, -13.6, 0), (35.9, -13.0, 0)
stage(43.12, [(theo, TH1, face_dir(34.8, -13.6, 41.5, -2.5), "O"), (pip, PH1, face_dir(35.9, -13.0, 41.5, -2.5), "O"), (baron, BZ, face_dir(BZ[0], BZ[1], 34.8, -13.6), "smug")])
for p_ in (theo, pip): seq(p_, "head", [(43.12, 0, 0, 0), (43.5, -28, 0, 0), (45.68, -32, 0, 0)])
seq(baron, "armL", [(43.12, -75, 0, -55)]); seq(baron, "armR", [(43.12, -75, 0, 55)])
sfx(43.4, "gasp")

# ===== H2 45.68-47.62 I looked closer... all bread =====
props(45.68, truck=((TX1, -2.5, 0),))
stage(45.68, [(baron, BZ, face_dir(BZ[0], BZ[1], 37.0, -8.4), "smug")])
seq(baron, "armL", [(45.68, -75, 0, -55)]); seq(baron, "armR", [(45.68, -75, 0, 55)])
sfx(47.68, "boop")

# ===== H3 47.62-48.82 no filling (Theo smirks at us) =====
stage(47.62, [(theo, TH1, face_dir(34.8, -13.6, 34.0, -16.9), "O")])
set_expr(theo, 47.88, "smug"); talk(theo, 47.91, 48.5, 0.11, 1.6)
seq(theo, "head", [(47.62, 0, 0, 0), (47.85, 0, 0, 0), (48.05, 0, 12, 8), (48.82, 0, 12, 8)])
seq(theo, "armR", [(47.62, 0, 0, 0), (47.9, 0, 0, 0), (48.15, -20, 0, 25), (48.82, -20, 0, 25)])
sfx(47.95, "ding")

# ===== I1 48.82-51.20 Pip had the best idea of his life =====
stage(48.82, [(pip, PH1, face_dir(35.9, -13.0, 35.6, -15.4), "worried")])
show(pip_pk, 48.82, False); show(pip_jar, 48.82, False)
seq(pip, "armR", [(48.82, -120, 0, -40), (49.9, -120, 0, -40), (50.1, -170, -10, 0)])
seq(pip, "head", [(48.82, 0, 15, 0), (49.6, 0, -15, 0), (50.0, 0, 0, 0)])
at(bulb, 48.82, (PH1[0], PH1[1], 2.95), (0, 0, 0), (0.001,) * 3)
for f in range(F(50.07), F(51.2) + 1):
    t = (f - 1) / FPS; u = (t - 50.07) / 0.35; s = eback(u, 2.6)
    dkey(bulb, f, (PH1[0], PH1[1], 2.95 + 0.06 * math.sin(t * 7)), (0, 0, math.radians(8 * math.sin(t * 5))), (max(s, 0.001),) * 3)
set_expr(pip, 50.07, "grin"); bkey(pip, 49.95); bkey(pip, 50.07, 0.2, 1.1); bkey(pip, 50.3, 0, 0.92); bkey(pip, 50.45, 0, 1)
sfx(50.07, "ding_big")

# ===== I2 51.20-52.28 "Extra pickles!" =====
props(51.20, truck=((TX1, -2.5, 0),))
stage(51.20, [(pip, PH1, face_dir(35.9, -13.0, 36.1, -15.5), "grin")])
show(pip_pk, 51.20); show(pip_jar, 51.20)
seq(pip, "armR", [(51.2, -90, 0, 0), (51.32, -175, -20, 0)]); seq(pip, "armL", [(51.2, -90, 0, 0), (51.32, -175, 20, 0)])
hop(pip, 51.32, 1.0, 0.5); talk(pip, 51.29, 52.08, 0.1, 2.0); sfx(51.3, "boing")

# ===== J1 52.28-54.40 everyone in town brought one thing =====
props(52.28, tw2=((SPX, SPY, PZ),))
at(t2top, 52.28, (0, 0, ZC))
TJ = (SPX - 1.8, SPY - 1.6, 0)
CR_PATH = [((21.5, -17.5), (25.6, -14.6)), ((22.0, -9.5), (25.8, -11.0)), ((37.5, -9.5), (32.4, -10.8)), ((37.8, -16.5), (32.6, -14.8)),
           ((24.0, -21.0), (27.0, -16.0)), ((35.0, -21.5), (31.6, -16.4)), ((19.5, -13.5), (24.6, -12.9)), ((39.0, -13.0), (33.4, -12.9))]
CARRY = ["lettuce", "tomato", "wheel", "loaf", "tomato", "lettuce", "loaf", "wheel"]
spots = [(theo, TJ, 0, "grin"), (pip, (SPX + 1.6, SPY - 2.2, 0), 0, "grin")]
for q, (a, b) in zip(crowd, CR_PATH): spots.append((q, (a[0], a[1], 0), face_dir(a[0], a[1], b[0], b[1]), "smile"))
stage(52.28, spots)
for i, (q, (a, b), kind) in enumerate(zip(crowd, CR_PATH, CARRY)):
    rz = face_dir(a[0], a[1], b[0], b[1]); t0 = 52.28 + 0.07 * i
    walk(q, t0, 54.2, (a[0], a[1], 0), (b[0], b[1], 0), rz, 0.3 + 0.02 * (i % 3), 30, arms=False)
    it = item(f"carry{i}", kind); it.parent = q["body"]; it["dense"] = 1
    dkey(it, 1, (0, -0.75, 2.35 if kind != "wheel" else 2.2), (math.radians(90), 0, 0) if kind == "wheel" else (0, 0, 0), (0.001,) * 3)
    show(it, 52.28); show(it, 54.4, False)
    seq(q, "armL", [(52.28, -150, 0, 20)]); seq(q, "armR", [(52.28, -150, 0, -20)])
for t in (52.4, 52.75, 53.1, 53.45, 53.8, 54.15):
    seq(theo, "armR", [(t, -170, -20, 0), (t + 0.17, -120, -40, 0)]); seq(theo, "armL", [(t, -120, 40, 0), (t + 0.17, -170, 20, 0)])
hop(pip, 52.6, 0.5, 0.4); hop(pip, 53.5, 0.5, 0.4)
sfx(52.4, "cheer")

# ===== J2 54.40-57.36 lettuce. tomatoes. a whole wheel of cheese =====
props(54.40, tw2=((SPX, SPY, PZ),))
at(t2top, 54.40, (0, 0, ZC))
EXTRA = []; z = TW2H
for i, (k, t) in enumerate((("lettuce", 54.54), ("tomato", 55.08), ("wheel", 56.96))):
    o = layer_obj(f"extra{i}", k, tw2["root"], z, 2.3, 50 + i); o["dense"] = 1
    dkey(o, 1, (0, 0, z), None, (0.001,) * 3); dkey(o, F(54.40) - 1, (0, 0, z), None, (0.001,) * 3)
    src = Vector((-3.5 + 2.5 * i, -4.0, -1.0)); dst = Vector((0, 0, z)); dur = 0.5 if k != "wheel" else 0.7
    def toss(t, src=src, dst=dst, t1=t, dur=dur):
        u = clamp01((t - (t1 - dur)) / dur); p_ = src.lerp(dst, u); p_.z += 3.5 * 4 * u * (1 - u) * (1 if u < 1 else 0)
        sq = 1.0 if u < 1 else (0.6 if t - t1 < 0.05 else (1.12 if t - t1 < 0.12 else 1.0))
        return (tuple(p_), (0, 0, (1 - u) * 6), (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq))
    track(o, t - dur, 57.36, toss); dkey(o, F(t - dur) - 1, tuple(src), None, (0.001,) * 3)
    sfx(t, "splat" if k != "wheel" else "thud"); sfx(t - dur, "whoosh_s")
    z += TH[k]; EXTRA.append((o, z))
stage(54.40, [(theo, (SPX - 2.6, SPY - 2.6, 0), face_dir(SPX - 2.6, SPY - 2.6, SPX, SPY), "grin")])
seq(theo, "head", [(54.4, -35, 0, 0)]); seq(theo, "armR", [(54.4, -165, 0, 0)]); seq(theo, "armL", [(54.4, -165, 0, 0)])

# ===== J3 57.36-59.22 Pip brought... a lot of pickles =====
props(57.36, tw2=((SPX, SPY, PZ),), pile=((SPX + 4.4, SPY - 0.2, 0.0), (0, 0, 0), (0.001,) * 3))
at(t2top, 57.36, (0, 0, ZC))
for o, z in EXTRA: show(o, 57.36, False)
for f in range(F(58.29), F(59.22) + 1):
    t = (f - 1) / FPS; u = (t - 58.29) / 0.4; dkey(pile, f, (SPX + 4.4, SPY - 0.2, 0.0), (0, 0, 0), (max(eback(u, 2.0), 0.001),) * 3)
PJ = (SPX + 2.5, SPY - 2.9, 0)
stage(57.36, [(pip, PJ, face_dir(PJ[0], PJ[1], SPX + 2.3, SPY - 9.0), "grin"), (theo, (SPX + 0.6, SPY - 3.1, 0), math.radians(-60), "smile")])
show(pip_pk, 57.36, False); show(pip_jar, 57.36, False)
seq(pip, "armL", [(57.36, -20, 0, 0), (58.1, -20, 0, 0), (58.35, -120, 0, -50), (59.22, -120, 0, -50)]); seq(pip, "armR", [(57.36, -20, 0, 0), (58.1, -20, 0, 0), (58.35, -60, 70, 0)])
seq(theo, "head", [(57.36, 0, 0, 0), (58.3, 0, 0, 0), (58.45, -15, 0, 30)]); set_expr(theo, 58.35, "O")
bkey(theo, 58.3); bkey(theo, 58.42, 0.15, 1.1); bkey(theo, 58.6, 0, 1)
sfx(58.29, "pop_big"); sfx(58.35, "rumble_s")

# ===== K1 59.22-61.58 our sandwich went right through the clouds =====
def mz(t): return PZ - (MEGAH - 6.5) * (1 - eio((t - 59.3) / 1.85))
track(mega, 59.22, 61.58, lambda t: ((SPX, SPY, mz(t)), (0, 0, 0), (1, 1, 1)))
props(59.22, mega=((SPX, SPY, mz(59.22)),))
track(mega, 59.22, 61.58, lambda t: ((SPX, SPY, mz(t)), (0, 0, 0), (1, 1, 1)))
stage(59.22, [(theo, (SPX - 0.5, SPY - 0.3, 0), face_dir(0, 0, 5, -6.5), "grin"), (pip, (SPX + 0.45, SPY - 0.45, 0), face_dir(0, 0, 5, -6.5), "grin")])
track(theo["root"], 59.22, 61.58, lambda t: ((SPX - 0.5, SPY - 0.3, mz(t) + MEGAH), (0, 0, face_dir(0, 0, 5, -6.5)), None))
track(pip["root"], 59.22, 61.58, lambda t: ((SPX + 0.45, SPY - 0.45, mz(t) + MEGAH), (0, 0, face_dir(0, 0, 5, -6.5)), (0.74,) * 3))
for p_, s in ((theo, 1), (pip, -1)):
    seq(p_, "armL", [(59.22, -40, 0, 0), (59.5, -170, 25, 0), (61.0, -170, 25, 0), (61.1, -150, 35, 0), (61.25, -175, 25, 0)])
    seq(p_, "armR", [(59.22, -40, 0, 0), (59.5, -170, -25, 0), (61.0, -170, -25, 0), (61.1, -150, -35, 0), (61.25, -175, -25, 0)])
    hop(p_, 61.1, 0.6, 0.45)
sfx(59.3, "rise"); sfx(61.1, "whoosh"); sfx(61.15, "cheer")

# ===== K2 61.58-63.76 the baby handed me her mayor sash =====
props(61.58, mega=((SPX, SPY, PZ),))
TK = (HC[0] + 1.45, HC[1] + 0.45, 1.06)
spots = [(theo, TK, face_dir(TK[0], TK[1], HC[0], HC[1]), "smile"), (pip, (HC[0] - 1.45, HC[1] + 0.7, 1.06), face_dir(HC[0] - 1.45, HC[1] + 0.7, HC[0] + 0.7, HC[1] + 4.6), "cry"), (baby, BABY_SEAT, math.pi, "grin")]
for i, q in enumerate(crowd[:6]): spots.append((q, ([27.5, 29.0, 30.4, 36.6, 38.0, 39.4][i], STG[1] + 3.6 + 0.4 * (i % 2), 0), math.pi, "grin"))
stage(61.58, spots); sit(baby, 61.58); tears(pip, 61.58, True); tears(pip, 63.76, False)
track(theo["root"], 63.4, 63.76, lambda t: (TK, (0, 0, face_dir(TK[0], TK[1], HC[0], HC[1]) + (math.radians(-20) - face_dir(TK[0], TK[1], HC[0], HC[1])) * eio((t - 63.4) / 0.3)), None))
show(cracker, 61.58, False)
for i, q in enumerate(crowd[:6]):
    seq(q, "armL", [(61.58, -160 + 10 * (i % 2), 15, 0)]); seq(q, "armR", [(61.58, -160, -15, 0)]); hop(q, 62.0 + 0.13 * i, 0.35, 0.4); hop(q, 63.4 + 0.1 * i, 0.45, 0.4)
seq(baby, "armL", [(61.58, -60, 0, 0), (62.1, -60, 0, 0), (62.3, -85, 0, 0), (62.9, -85, 0, 0), (63.1, -60, 0, 0)]); seq(baby, "armR", [(61.58, -60, 0, 0), (63.4, -60, 0, 0), (63.55, -160, 0, 0)])
dkey(bpy.data.objects["baby_sash"], F(61.58), None, None, (1, 1, 1))
for f in range(F(62.6), F(62.9) + 1): dkey(bpy.data.objects["baby_sash"], f, None, None, (max(1 - eio(((f - 1) / FPS - 62.6) / 0.3), 0.001),) * 3)
show(theo_sash, 61.58, False); popin(theo_sash, 63.37)
bkey(theo, 62.2); bkey(theo, 62.5, 0, 1, 20); bkey(theo, 63.2, 0, 1, 20); bkey(theo, 63.37, 0.1, 1.06); bkey(theo, 63.55, 0, 1)
seq(theo, "armL", [(61.58, 0, 0, 0), (63.3, 0, 0, 0), (63.5, -170, 25, 0)]); seq(theo, "armR", [(61.58, 0, 0, 0), (63.3, 0, 0, 0), (63.5, -170, -25, 0)])
set_expr(theo, 63.37, "grin"); sparkle("spkK2", 63.4, (TK[0], TK[1], 2.8), 1.3)
sfx(63.37, "chime"); sfx(63.4, "cheer")
dkey(bpy.data.objects["baby_sash"], F(63.76), None, None, (0.001,) * 3)

# ===== L1 63.76-67.25 "This isn't over! I'll be back... with toast!" =====
props(63.76, truck=((TX1, -2.5, 0),), mega=((SPX, SPY, PZ),))
BL = (40.0, -5.9, 0)
stage(63.76, [(baron, BL, face_dir(40.0, -5.9, 38.3, -8.6), "angry")]); show(cane, 63.76, False); show(theo_sash, 63.76)
talk(baron, 63.85, 66.91, 0.12, 1.8)
for t in (63.85, 64.25): bkey(baron, t); bkey(baron, t + 0.08, 0.25, 1.05); bkey(baron, t + 0.18, 0, 0.85); bkey(baron, t + 0.28, 0, 1)
seq(baron, "armR", [(63.76, -20, 0, 0), (64.2, -20, 0, 0), (64.4, -165, 0, 0), (64.55, -140, 0, 0), (64.7, -165, 0, 0), (64.85, -140, 0, 0), (65.0, -165, 0, 0), (65.4, -110, 0, -20), (65.6, -95, 0, -10), (66.4, -30, 0, 0)])
show(toast, 63.76, False); popin(toast, 66.47, 1.0)
seq(baron, "armL", [(63.76, -20, 0, 0), (66.3, -20, 0, 0), (66.47, -175, 10, 0), (66.62, -160, 10, 0), (66.77, -175, 10, 0), (67.25, -170, 10, 0)])
seq(baron, "head", [(63.76, 0, 0, 0), (64.4, -10, 0, 0), (66.47, -15, 0, 10)])
sfx(63.93, "stomp"); sfx(64.33, "stomp"); sfx(66.47, "pop")

# ===== M1 67.25-69.00 then the sky went dark =====
props(67.25, truck=((TX1, -2.5, 0),), mega=((SPX, SPY, PZ),))
spots = [(theo, (SPX - 1.2, SPY - 3.0, 0), 0, "O"), (pip, (SPX + 0.4, SPY - 3.2, 0), 0, "O")]
for i, q in enumerate(crowd): spots.append((q, (SPX - 6 + 1.7 * i, SPY - 6.0 - 0.8 * (i % 3), 0), math.radians(20 * (i % 3 - 1)), "O"))
stage(67.25, spots)
for q in [theo, pip] + crowd: seq(q, "head", [(67.25, 0, 0, 0), (67.9, 0, 0, 0), (68.3, -30, 0, 0)])
def dim(path_o, attr, a, b, t0=68.0, t1=68.6):
    for f in (1, F(t0)): setattr(path_o, attr, a); path_o.keyframe_insert(attr, frame=f)
    for f in range(F(t0), F(t1) + 1):
        u = eio(((f - 1) / FPS - t0) / (t1 - t0)); setattr(path_o, attr, a + (b - a) * u); path_o.keyframe_insert(attr, frame=f)
dim(SUNL, "energy", 2.7, 0.7); dim(FILLL, "energy", 0.6, 0.2); dim(RIML, "energy", 1.4, 0.3)
dim(WORLD_AMB, "default_value", 0.55, 0.18); dim(WORLD_SKY, "default_value", 1.0, 0.3)
sfx(68.31, "dark")

# ===== M2a 69.00-70.90 a giant fork came down from the clouds =====
props(69.00, mega=((SPX, SPY, PZ),))
FZ1 = PZ + MEGAH + 2.2 - 1.4
def fz(t):
    if t < 69.45: return 130.0
    u = (t - 69.45) / 1.15; return 130.0 + (FZ1 - 130.0) * eback(u, 1.2)
track(fork, 69.00, 70.90, lambda t: ((SPX - 0.1, SPY, fz(t)), (0, 0, math.radians(20)), (1, 1, 1)))
stage(69.00, [])
sfx(69.6, "whoosh_big"); sfx(70.55, "sting_big")

# ===== M2b 70.90-72.30 Theo and Pip look up, frozen =====
props(70.90, mega=((SPX, SPY, PZ),))
at(fork, 70.90, (SPX - 0.1, SPY, FZ1), (0, 0, math.radians(20)))
TM, PM = (SPX - 0.9, SPY - 2.4, 0), (SPX + 0.5, SPY - 2.6, 0)
stage(70.90, [(theo, TM, face_dir(TM[0], TM[1], SPX - 0.2, SPY - 5.6), "O"), (pip, PM, face_dir(PM[0], PM[1], SPX - 0.2, SPY - 5.6), "O")])
show(pip_jar, 70.90); show(pip_pk, 70.90, False)
for p_ in (theo, pip):
    seq(p_, "head", [(70.9, -38, 0, 0), (72.3, -40, 0, 0)])
    for f in range(F(70.9), F(72.3) + 1):
        b = p_["body"]; b.location = (0.02 * math.sin(f * 2.1), 0, 0); b.keyframe_insert("location", frame=f)
seq(pip, "armL", [(70.9, -45, 0, 30)]); seq(pip, "armR", [(70.9, -45, 0, -30)])
seq(theo, "armL", [(70.9, -20, 0, -10), (71.3, -35, 0, -30)]); seq(theo, "armR", [(70.9, -20, 0, 10), (71.3, -35, 0, 30)])
sfx(71.0, "gasp")
json.dump(sorted(EV, key=lambda e: e["t"]), open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])) if sys.argv[0].endswith(".py") else ".", "events.json"), "w"), indent=0)

# ---------- cameras: (start, end, keys[(t, loc, target)], lens) ----------
def kcam(t, loc, tgt): return (t, loc, tgt)
K1K = []
for f in range(F(59.22), F(61.58) + 1, 2):
    t = (f - 1) / FPS; top = mz(t) + MEGAH; ang = math.radians(-52) + math.radians(18) * eio((t - 59.22) / 2.36)
    K1K.append((t, (SPX + 6.0 * math.cos(ang), SPY + 6.0 * math.sin(ang), top + 1.0 + 0.6 * eio((t - 59.22) / 2.36)), (SPX, SPY, top + 1.7)))
F2K = []
for f in range(F(30.30), F(32.95) + 1, 3):
    t = (f - 1) / FPS; p_ = fly(min(t, 32.95))[0]; u = eio((t - 30.3) / 2.65)
    F2K.append((t, (p_[0] + 4.6, p_[1] - 7.0, max(2.0, p_[2] - 0.5)), (p_[0], p_[1], p_[2] + 0.9)))
SHOTS = {
    "A1": (0.0, 4.25, [(0, (SPX + 1.5, SPY - 7.4, 1.5), (SPX + 0.3, SPY - 2.0, 4.7)), (4.25, (SPX + 1.2, SPY - 6.7, 1.8), (SPX + 0.2, SPY - 2.0, 5.0))], 22),
    "B1": (4.25, 6.40, [(4.25, (HC[0] + 0.4, HC[1] + 7.2, 2.8), (HC[0], HC[1], 2.75)), (6.40, (HC[0] + 0.2, HC[1] + 4.8, 2.95), (HC[0], HC[1], 2.85))], 36),
    "B2": (6.40, 8.12, [(6.40, (HC[0] - 0.8, HC[1] + 2.9, 3.2), (HC[0], HC[1], 3.05)), (8.12, (HC[0] - 0.5, HC[1] + 2.5, 3.15), (HC[0], HC[1], 3.1))], 32),
    "B3": (8.12, 9.62, [(8.12, (27.0, -10.6, 1.3), (33.6, -24.0, 2.6)), (9.62, (27.4, -10.9, 1.35), (33.4, -24.0, 2.7))], 26),
    "C1": (9.62, 12.48, [(9.62, (13.9, 0.9, 2.0), (8.4, 1.2, 1.9)), (11.9, (18.0, 0.8, 2.0), (13.2, 1.15, 1.8)), (12.48, (18.1, 0.8, 1.95), (13.3, 1.15, 1.85))], 26),
    "C2": (12.48, 13.50, [(12.48, (16.1, -0.6, 0.8), (14.0, 0.75, 1.75)), (13.5, (15.8, -0.4, 0.85), (14.0, 0.75, 1.9))], 26),
    "C3": (13.50, 15.40, [(13.5, (13.7, -3.3, 2.1), (13.65, 1.4, 1.85)), (15.4, (13.7, -2.9, 2.1), (13.6, 1.4, 1.9))], 28),
    "D1": (15.40, 19.25, [(15.4, (SPX + 0.3, SPY - 8.2, 2.3), (SPX, SPY, 2.4)), (19.25, (SPX + 0.1, SPY - 7.4, 2.7), (SPX, SPY, 2.6))], 24),
    "D2": (19.25, 21.10, [(19.25, (SPX + 8.2, SPY + 2.3, 2.1), (SPX, SPY + 2.4, 2.0)), (21.1, (SPX + 7.6, SPY + 2.5, 1.9), (SPX, SPY + 2.6, 1.7))], 22),
    "D3": (21.10, 22.75, [(21.1, (25.3, -4.5, 2.1), (25.5, -8.0, 1.8)), (22.75, (25.5, -4.9, 2.05), (25.6, -8.0, 1.85))], 30),
    "E1": (22.75, 24.98, [(22.75, (SPX + 6.4, SPY - 4.8, 1.0), (SPX, SPY - 2.4, 2.0)), (24.98, (SPX + 5.9, SPY - 4.3, 1.6), (SPX, SPY - 1.9, 5.0))], 22),
    "E2": (24.98, 25.95, [(24.98, (SPX - 0.3, SPY - 6.3, 0.7), (SPX - 1.5, SPY - 3.7, 1.7)), (25.95, (SPX - 0.4, SPY - 6.0, 0.75), (SPX - 1.5, SPY - 3.7, 1.85))], 26),
    "E3": (25.95, 28.28, [(25.95, (SPX + 0.4, SPY - 10.6, 4.4), (SPX, SPY - 1.0, 5.2)), (28.28, (SPX - 0.2, SPY - 10.0, 4.8), (SPX - 0.8, SPY - 1.0, 5.8))], 26),
    "F1": (28.28, 30.30, [(28.28, (TRP[0] + 1.9, TRP[1] - 7.9, 1.8), (TRP[0] + 1.6, TRP[1], 2.5)), (30.3, (TRP[0] + 1.6, TRP[1] - 7.4, 2.1), (TRP[0] + 1.3, TRP[1], 3.2))], 24),
    "F2": (30.30, 32.95, F2K, 34),
    "F3": (32.95, 34.95, [(32.95, (CAFE[0] + 3.8, CAFE[1] - 1.6, ROOFZ + 1.3), (LANDP[0], LANDP[1], ROOFZ + 0.9)), (34.95, (CAFE[0] + 3.4, CAFE[1] - 1.4, ROOFZ + 1.4), (LANDP[0], LANDP[1], ROOFZ + 1.0))], 28),
    "G1": (34.95, 36.50, [(34.95, (SPX - 0.5, SPY - 8.4, 2.0), (SPX - 0.6, SPY - 2.2, 2.0)), (36.5, (SPX - 0.4, SPY - 7.7, 2.1), (SPX - 0.5, SPY - 2.2, 2.1))], 28),
    "G2": (36.50, 38.85, [(36.5, (34.0, -9.6, 0.7), (45.5, -2.5, 6.5)), (38.85, (34.3, -9.4, 0.8), (41.5, -2.5, 8.0))], 20),
    "G3": (38.85, 41.60, [(38.85, (36.2, -6.6, 2.0), (38.1, -2.5, 4.4)), (41.6, (36.5, -6.2, 2.1), (38.1, -2.5, 4.6))], 26),
    "G4": (41.60, 43.12, [(41.6, (35.6, -9.6, 2.6), (41.5, -2.5, 5.5)), (42.4, (35.5, -9.7, 2.5), (41.5, -2.5, 19.5)), (43.12, (35.45, -9.75, 2.5), (41.5, -2.5, 20.0))], 22),
    "H1": (43.12, 45.68, [(43.12, (31.6, -17.6, 1.4), (43.5, -7.6, 9.0)), (45.68, (31.9, -17.0, 1.6), (43.5, -7.6, 9.6))], 18),
    "H2": (45.68, 47.62, [(45.68, (36.8, -8.6, 3.8), (41.5, -2.5, 4.6)), (47.62, (39.4, -5.2, 4.8), (41.5, -2.5, 5.2))], 30),
    "H3": (47.62, 48.82, [(47.62, (34.0, -16.9, 2.55), (34.8, -13.6, 2.3)), (48.82, (34.1, -16.6, 2.5), (34.8, -13.6, 2.35))], 32),
    "I1": (48.82, 51.20, [(48.82, (35.55, -15.5, 1.95), (35.9, -13.0, 2.15)), (51.2, (35.6, -15.2, 1.95), (35.9, -13.0, 2.25))], 30),
    "I2": (51.20, 52.28, [(51.2, (36.1, -15.6, 0.8), (35.9, -13.0, 1.9)), (52.28, (36.15, -15.4, 0.85), (35.9, -13.0, 2.0))], 24),
    "J1": (52.28, 54.40, [(52.28, (29.5, -0.8, 7.6), (29.5, -14.0, 1.4)), (54.4, (29.4, -1.8, 7.0), (29.3, -14.0, 1.6))], 22),
    "J2": (54.40, 57.36, [(54.4, (SPX + 1.1, SPY - 6.3, 6.6), (SPX, SPY, 5.4)), (57.36, (SPX + 0.8, SPY - 5.7, 7.4), (SPX, SPY, 6.1))], 28),
    "J3": (57.36, 59.22, [(57.36, (SPX + 2.4, SPY - 9.4, 2.0), (SPX + 3.1, SPY - 1.6, 2.2)), (59.22, (SPX + 2.5, SPY - 8.7, 2.3), (SPX + 3.2, SPY - 1.6, 2.4))], 24),
    "K1": (59.22, 61.58, K1K, 26),
    "K2": (61.58, 63.76, [(61.58, (HC[0] + 0.05, HC[1] + 5.4, 2.75), (HC[0], HC[1] + 0.3, 2.55)), (63.76, (HC[0], HC[1] + 4.8, 2.8), (HC[0], HC[1] + 0.3, 2.65))], 22),
    "L1": (63.76, 67.25, [(63.76, (38.3, -8.7, 1.0), (40.0, -5.9, 2.7)), (67.25, (38.55, -8.35, 1.05), (40.0, -5.9, 2.8))], 26),
    "M1": (67.25, 69.00, [(67.25, (21.0, -41.0, 5.0), (29.0, -12.5, 25.0)), (69.0, (21.4, -40.3, 6.0), (29.0, -12.5, 26.0))], 20),
    "M2a": (69.00, 70.90, [(69.0, (SPX + 6.5, SPY - 7.6, PZ + MEGAH - 2.2), (SPX, SPY, PZ + MEGAH + 5.0)), (70.9, (SPX + 6.0, SPY - 7.0, PZ + MEGAH - 1.6), (SPX, SPY, PZ + MEGAH + 3.2))], 22),
    "M2b": (70.90, DUR, [(70.9, (SPX - 0.2, SPY - 5.2, 6.8), (SPX - 0.2, SPY - 2.5, 1.7)), (DUR, (SPX - 0.2, SPY - 4.9, 6.3), (SPX - 0.2, SPY - 2.5, 1.8))], 26),
}
# ================= TAIL: easing pass, bevels, cameras, render =================
def all_fcurves():
    out = []
    for o in list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.worlds):
        ad = getattr(o, "animation_data", None)
        holders = [(o, ad)]
        if hasattr(o, "node_tree") and o.node_tree and o.node_tree.animation_data: holders.append((o, o.node_tree.animation_data))
        for own, ad in holders:
            if not ad or not ad.action: continue
            for l in ad.action.layers:
                for st in l.strips:
                    cb = st.channelbag(ad.action_slot)
                    if cb:
                        for fc in cb.fcurves: out.append((own, fc))
    return out

CUTS = {F(v[0]) for v in SHOTS.values()}
for own, fc in all_fcurves():
    kps = fc.keyframe_points
    if len(kps) < 2 or fc.data_path == "hide_render" or (isinstance(own, bpy.types.Object) and own.get("dense") and fc.data_path in ("location", "rotation_euler", "scale")):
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
        if int(round(k1.co[0])) in CUTS or g <= 1.01 or abs(k1.co[1] - k0.co[1]) < 1e-9:
            k0.interpolation = "CONSTANT"
        else:
            k0.interpolation = "BEZIER"; k0.handle_right_type = "AUTO_CLAMPED"; k1.handle_left_type = "AUTO_CLAMPED"
    pts[-1].interpolation = "CONSTANT"
    fc.update()

# ---------- rounded toy bevels, applied into the meshes (no per-frame modifier cost) ----------
def mdims(o):
    vs = [v.co for v in o.data.vertices]
    return [max(v[i] for v in vs) - min(v[i] for v in vs) for i in range(3)]
targets = []
for o in bpy.data.objects:
    if o.type != "MESH": continue
    n = len(o.data.vertices)
    if n == 8:
        d = min(mdims(o))
        if d < 0.05: continue
        bv = o.modifiers.new("bev", "BEVEL"); bv.width = min(0.075, 0.2 * d); bv.segments = 3; bv.limit_method = "NONE"; bv.use_clamp_overlap = True
        try: bv.harden_normals = True
        except Exception: pass
        o.data.shade_smooth(); targets.append(o)
    elif o.get("layer"):
        bv = o.modifiers.new("bev", "BEVEL"); bv.width = 0.035; bv.segments = 2; bv.limit_method = "ANGLE"; bv.use_clamp_overlap = True
        try: bv.harden_normals = True
        except Exception: pass
        o.data.shade_smooth(); targets.append(o)
    elif o.get("cyl"):
        bv = o.modifiers.new("bev", "BEVEL"); bv.width = 0.03; bv.segments = 2; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(50); bv.use_clamp_overlap = True
        targets.append(o)
dg = bpy.context.evaluated_depsgraph_get()
for o in targets:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear(); o.data = me

# ---------- cameras ----------
def cam(name, keys, lens=28):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = 0.1; cd.clip_end = 900; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36 * 1.0
    o = bpy.data.objects.new(name, cd); S.collection.objects.link(o)
    prev = None
    for t, loc, tgt in keys:
        o.location = loc
        q = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
        prev = q.to_euler("XYZ", prev) if prev is not None else q.to_euler()
        o.rotation_euler = prev
        o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", frame=F(t))
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for fc in st.channelbag(o.animation_data.action_slot).fcurves:
                for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
                fc.update()
    return o

CULLED = []
NOHIDE = ("cloud", "hill", "ground", "sun", "fill", "rim")
def setup(shot, w, h, spp):
    t0, t1, keys, lens = SHOTS[shot]
    for o in CULLED: o.hide_render = False
    CULLED.clear()
    S.camera = cam("cam_" + shot, keys, lens)
    d = Vector(keys[0][2]) - Vector(keys[0][1]); light_for(d)
    for k_ in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try: S.render.engine = k_; break
        except Exception: pass
    S.eevee.taa_render_samples = spp
    for k, v in (("use_raytracing", False), ("shadow_ray_count", 1), ("shadow_step_count", 1), ("shadow_resolution_scale", 0.5), ("use_shadows", True)):
        try: setattr(S.eevee, k, v)
        except Exception as e: print("skip", k)
    S.render.resolution_x, S.render.resolution_y = w, h; S.render.resolution_percentage = 100
    S.view_settings.view_transform = "Standard"; S.view_settings.exposure = 0.0
    S.render.image_settings.file_format = "PNG"
    S.render.film_transparent = False
    # cull: everything that stays far below ground for the whole shot, and far-away clutter
    camp = [Vector(k[1]) for k in keys]
    fs = [F(t0), (F(t0) + F(t1)) // 2, F(t1) - 1]
    low = None
    for f in fs:
        S.frame_set(f)
        cur = {o.name for o in bpy.data.objects if o.type in ("MESH", "FONT") and o.matrix_world.translation.z < -20}
        low = cur if low is None else (low & cur)
    nh = 0
    for o in bpy.data.objects:
        if o.type not in ("MESH", "FONT") or o.name.startswith(NOHIDE): continue
        ad = o.animation_data
        if ad and ad.action and any(fc.data_path == "hide_render" for _, fc in [(o, f_) for l in ad.action.layers for st in l.strips for f_ in st.channelbag(ad.action_slot).fcurves]): continue
        far = min((o.matrix_world.translation - c).length for c in camp) > 140
        if o.name in low or far: o.hide_render = True; CULLED.append(o); nh += 1
    print("culled", nh, flush=True)
    return F(t0), F(t1) - 1

if __name__ == "__main__":
    # python3 scene.py SHOTS out_dir w h spp step [single_time]
    shots = sys.argv[1].split(","); out = sys.argv[2]
    w, h, spp, step = map(int, sys.argv[3:7])
    one = [float(x) for x in sys.argv[7].split("/")] if len(sys.argv) > 7 else None
    for shot in shots:
        a, b = setup(shot, w, h, spp)
        if one is not None:
            for tt in one:
                S.frame_set(F(tt)); S.render.filepath = f"{out}/{shot}_{tt}.png"; bpy.ops.render.render(write_still=True)
            continue
        S.frame_start, S.frame_end, S.frame_step = a, b, step; S.render.use_overwrite = False; S.render.use_placeholder = True
        os.makedirs(f"{out}/{shot}", exist_ok=True)
        S.render.filepath = f"{out}/{shot}/f_"
        bpy.ops.render.render(animation=True)
        print("DONE", shot, flush=True)
