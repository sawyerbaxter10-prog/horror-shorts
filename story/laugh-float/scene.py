"""Sunny glossy blocky summer town (laugh-float episode). Global timeline: frame = round(t*30)+1."""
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
for i, (x, y) in enumerate([(-4, -24), (8, -26), (68, -31), (70, -20), (47, -42), (22, -40), (-10, -30), (6, -40)]):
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
# ================= EPISODE: IN THIS TOWN, EVERY TIME YOU LAUGH, YOU FLOAT =================
import json
DUR = 72.2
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
TEAL = mat("ollieS", (0.05, 0.68, 0.72)); DENIM = mat("ollieP", (0.15, 0.22, 0.55)); BROWNH = mat("brownh", (0.35, 0.18, 0.06))
RED = mat("red", (0.9, 0.08, 0.1)); WHT = mat("wht", (0.97, 0.97, 0.95)); BLK = mat("blkc", (0.04, 0.04, 0.05))
YEL = mat("yel", (1.0, 0.85, 0.1)); PLUM = mat("plum", (0.42, 0.12, 0.5)); GRAYH = mat("grayh", (0.88, 0.88, 0.92))
PALE = mat("pale", (1.0, 0.86, 0.75)); SKIN2 = mat("skin2", (0.68, 0.45, 0.3)); SKIN3 = mat("skin3", (0.42, 0.26, 0.16))
BLKH = mat("blkh", (0.05, 0.04, 0.03)); BLOND = mat("blond", (1.0, 0.8, 0.25)); GINGER = mat("ginger", (0.95, 0.45, 0.1))
BOOT = mat("boot", (0.42, 0.45, 0.52), rough=0.25); BOOT2 = mat("boot2", (0.25, 0.27, 0.32), rough=0.3)
HAM = mat("ham", (1.0, 0.62, 0.28), rough=0.4); CREAM = mat("cream", (1.0, 0.93, 0.8), rough=0.4); PINKC = mat("cheek", (1.0, 0.45, 0.6), emit=0.2)
PINK = mat("pink", (1.0, 0.55, 0.72)); MINT = mat("mint", (0.55, 0.95, 0.75)); LAV = mat("lav", (0.68, 0.55, 0.92))
GRUMP = mat("grump", (0.35, 0.33, 0.45), rough=0.3); GRUMP2 = mat("grump2", (0.22, 0.2, 0.3), rough=0.35); GLOW = mat("glowR", (1.0, 0.25, 0.15), emit=4)
SPK = mat("spark", (1, 0.9, 0.3), emit=8); MOON = mat("moon", (1.0, 0.93, 0.62), emit=0.45, rough=0.6); MOON2 = mat("moon2", (0.9, 0.82, 0.55), emit=0.6, rough=0.7)
GIG = [mat("gg%d" % i, c, emit=1.2, rough=0.15) for i, c in enumerate([(1, 0.35, 0.6), (1, 0.85, 0.15), (0.35, 0.8, 1.0), (0.45, 1.0, 0.45), (0.8, 0.45, 1.0), (1, 0.55, 0.2)])]

def boots(p, m=BOOT):
    for side in ("L", "R"):
        box(f"{p['name']}_boot{side}", (0, -0.06, -0.8), (0.58, 0.74, 0.34), m, p["leg" + side])
        box(f"{p['name']}_bootb{side}", (0, -0.06, -0.62), (0.6, 0.66, 0.08), BOOT2, p["leg" + side])

# ---------- cast ----------
ollie = char("ollie", TEAL, DENIM, C["skin"], shoe=BOOT2); face(ollie, "smile"); hair(ollie, BROWNH, "fringe"); boots(ollie)
box("ollie_cap", (0, 0.02, 0.8), (0.8, 0.76, 0.2), RED, ollie["head"]); box("ollie_capb", (0, 0.5, 0.74), (0.6, 0.34, 0.05), RED, ollie["head"])
box("ollie_hood", (0, 0.3, 1.98), (0.9, 0.2, 0.28), TEAL, ollie["body"]); box("ollie_pocket", (0, -0.27, 1.25), (0.62, 0.04, 0.3), mat("ollieK", (0.04, 0.55, 0.6)), ollie["body"])
ball("ollie_star", (0, -0.28, 1.68), 0.12, YEL, ollie["body"], sub=1, scale=(1, 0.3, 1))
for side in ("L", "R"): box(f"ollie_cuff{side}", (0, 0, -0.85), (0.47, 0.51, 0.12), YEL, ollie["arm" + side])

def hamster_rig():
    root = empty("bis", OFF); body = empty("bis_body", (0, 0, 0), root); head = empty("bis_headp", (0, 0, 0), body)
    p = dict(root=root, body=body, head=head, name="bis", sc=1.0)
    ball("bis_main", (0, 0, 0.4), 0.55, HAM, head, sub=3, scale=(1.08, 0.66, 0.95))
    ball("bis_back", (0, 0.22, 0.36), 0.56, HAM, head, sub=3, scale=(1.05, 0.9, 0.92))
    ball("bis_tum", (0, -0.13, -0.02), 0.32, CREAM, head, sub=2, scale=(1.2, 0.7, 0.62))
    for sx in (-0.36, 0.36):
        ball(f"bis_ear{sx}", (sx, 0.02, 0.88), 0.17, HAM, head, sub=2, scale=(1, 0.5, 1))
        ball(f"bis_eari{sx}", (sx, -0.06, 0.88), 0.1, PINK, head, sub=2, scale=(1, 0.3, 1))
        ball(f"bis_ch{sx}", (sx, -0.3, 0.25), 0.1, PINKC, head, sub=2, scale=(1, 0.35, 0.7))
        ball(f"bis_ft{sx}", (sx * 0.7, -0.18, -0.14), 0.13, PINK, body, sub=2, scale=(1, 1.3, 0.6))
    ball("bis_nose", (0, -0.39, 0.33), 0.05, PINK, head, sub=1)
    for k, sx in enumerate((-0.06, 0.06)): box(f"bis_tooth{k}", (sx, -0.367, 0.14), (0.06, 0.02, 0.07), WHT, head)
    for side, sx in (("L", -0.5), ("R", 0.5)):
        ap = empty(f"bis_arm{side}", (sx, -0.12, 0.18), body)
        cyl(f"bis_armm{side}", (0, 0, -0.1), 0.06, 0.2, HAM, ap, n=8); ball(f"bis_hand{side}", (0, 0, -0.22), 0.1, PINK, ap, sub=2)
        p["arm" + side] = ap; p["hand" + side] = empty(f"bis_hnd{side}", (0, 0, -0.24), ap)
    for side in ("L", "R"): p["leg" + side] = empty(f"bis_leg{side}", (0, 0, 0), body)
    root.scale = (0.85,) * 3
    return p
bis = hamster_rig(); face(bis, "grin", big=1.35)

doc = char("doc", mat("coat", (0.96, 0.96, 0.98)), mat("docP", (0.25, 0.12, 0.35)), PALE, shoe=BOOT2, scale=1.14); face(doc, "angry"); boots(doc, BOOT2)
box("doc_bald", (0, 0.03, 0.74), (0.76, 0.72, 0.06), PALE, doc["head"]); box("doc_side", (0, 0.32, 0.5), (0.8, 0.12, 0.3), GRAYH, doc["head"])
for sx in (-0.38, 0.38): box(f"doc_tuft{sx}", (sx, 0.0, 0.62), (0.1, 0.5, 0.26), GRAYH, doc["head"])
box("doc_brow", (0, -0.38, 0.6), (0.6, 0.06, 0.1), BLKH, doc["head"])
for sx in (-0.16, 0.16):
    for dx, dz, ww, hh in ((0, 0.11, 0.26, 0.04), (0, -0.11, 0.26, 0.04), (-0.12, 0, 0.04, 0.24), (0.12, 0, 0.04, 0.24)):
        box(f"doc_gl{sx}{dx}{dz}", (sx + dx, -0.385, 0.44 + dz), (ww, 0.02, hh), BLK, doc["head"])
box("doc_coatL", (0, 0.02, 0.95), (1.08, 0.58, 0.55), mat("coat", (0.96, 0.96, 0.98)), doc["body"])
box("doc_tie", (0, -0.28, 1.6), (0.14, 0.04, 0.7), mat("docT", (0.3, 0.6, 0.2)), doc["body"])
box("doc_badge", (0.3, -0.28, 1.75), (0.22, 0.03, 0.14), RED, doc["body"])

ice = char("ice", WHT, mat("iceP", (0.95, 0.55, 0.72)), SKIN2); face(ice, "smile"); hair(ice, BLKH); boots(ice)
box("ice_hat", (0, 0.03, 0.86), (0.72, 0.6, 0.22), WHT, ice["head"]); box("ice_hatb", (0, 0.03, 0.75), (0.8, 0.74, 0.06), PINK, ice["head"])
box("ice_mus", (0, -0.375, 0.3), (0.34, 0.04, 0.08), BLKH, ice["head"]); box("ice_apron", (0, -0.27, 1.35), (0.7, 0.04, 0.8), PINK, ice["body"])

gma = char("gma", LAV, mat("gmaP", (0.45, 0.35, 0.6)), PALE, shoe=BOOT2, scale=0.95); face(gma, "smile"); hair(gma, GRAYH); boots(gma)
ball("gma_bun", (0, 0.2, 0.95), 0.24, GRAYH, gma["head"], sub=2)
for sx in (-0.16, 0.16):
    for dx, dz, ww, hh in ((0, 0.1, 0.24, 0.03), (0, -0.1, 0.24, 0.03), (-0.11, 0, 0.03, 0.2), (0.11, 0, 0.03, 0.2)):
        box(f"gma_gl{sx}{dx}{dz}", (sx + dx, -0.38, 0.45 + dz), (ww, 0.02, hh), C["gold"], gma["head"])
for z in (1.3, 1.6, 1.85): ball(f"gma_btn{z}", (0, -0.28, z), 0.05, WHT, gma["body"], sub=1)
for side, r in (("L", 25), ("R", -25)): cyl(f"gma_needle{side}", (0, -0.15, -1.25), 0.025, 0.7, C["silver"], gma["arm" + side], rot=(math.radians(60), 0, math.radians(r)), n=6)
scarf = empty("scarf", (0, -0.75, -1.15), gma["armL"]); box("scarf_b", (0.3, 0, -0.25), (0.5, 0.08, 0.6), mat("scarf", (1, 0.4, 0.3)), scarf)
for k in range(3): box(f"scarf_s{k}", (0.3, -0.045, -0.05 - 0.18 * k), (0.5, 0.02, 0.06), YEL, scarf)
ball("yarn", (0.0, -0.4, 0.62), 0.25, mat("scarf", (1, 0.4, 0.3)), gma["body"], sub=2)
# rocking chair parented to grandma's root (floats with her)
chair = empty("chair", (0, 0, 0), gma["root"])
box("chair_seat", (0, 0.05, 0.62), (1.4, 1.2, 0.14), C["wood"], chair); box("chair_back", (0, 0.62, 1.5), (1.4, 0.14, 1.7), C["wood"], chair)
for sx in (-0.62, 0.62):
    box(f"chair_leg{sx}", (sx, 0.05, 0.3), (0.12, 1.0, 0.6), C["wood"], chair); box(f"chair_rock{sx}", (sx, 0.05, 0.04), (0.14, 1.6, 0.1), mat("woodD", (0.45, 0.26, 0.12)), chair)
    box(f"chair_arm{sx}", (sx, 0.0, 1.05), (0.14, 1.1, 0.12), C["wood"], chair)
box("chair_cush", (0, 0.05, 0.72), (1.2, 1.0, 0.1), mat("cush", (0.95, 0.35, 0.45)), chair)

CR_S = [(0.95, 0.25, 0.55), (0.98, 0.85, 0.2), (0.55, 0.3, 0.9), (0.2, 0.8, 0.5), (0.95, 0.5, 0.15), (0.3, 0.45, 0.95)]
HAIRS = [BROWNH, BLOND, BLKH, GINGER]; SKINS = [C["skin"], SKIN2, SKIN3, PALE]
crowd = []
for i, sc in enumerate(CR_S):
    kind = "kid" if i in (1, 3) else ("big" if i == 4 else "adult")
    if kind == "kid":
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat(f"crP{i}", (0.2, 0.25, 0.6)), SKINS[i % 4], shoe=BOOT2, scale=0.66, hs=1.2); face(q, "grin", big=1.2); hair(q, HAIRS[i % 4], "tuft")
    else:
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat(f"crP{i}", (0.15 + 0.1 * (i % 3), 0.15, 0.3)), SKINS[i % 4], shoe=BOOT2, scale=1.1 if kind == "big" else 1.0); face(q, "smile"); hair(q, HAIRS[i % 4], "fringe" if i % 2 else "short")
        if kind == "big":
            box(f"cr{i}_belly", (0, -0.2, 1.3), (1.2, 0.8, 0.95), mat(f"crS{i}", sc), q["body"]); box(f"cr{i}_beard", (0, -0.38, 0.17), (0.6, 0.06, 0.3), GINGER, q["head"])
            box(f"cr{i}_suspL", (-0.3, -0.61, 1.5), (0.1, 0.03, 1.0), RED, q["body"]); box(f"cr{i}_suspR", (0.3, -0.61, 1.5), (0.1, 0.03, 1.0), RED, q["body"])
    boots(q); q["kind"] = kind; crowd.append(q)
KIDS = [q for q in crowd if q["kind"] == "kid"]; BIG = crowd[4]

# ---------- helpers ----------
def text3d(name, body, loc, size, m, rot=(90, 0, 0), parent=None, extrude=0.03):
    bpy.ops.object.text_add(location=loc); tx = bpy.context.active_object; tx.name = name
    tx.data.body = body; tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"; tx.data.size = size; tx.data.extrude = extrude
    tx.rotation_euler = R(*rot); tx.data.materials.append(m)
    if parent: tx.parent = parent; tx.location = loc
    return tx

def cone(name, loc, r, h, mats, parent=None, n=12, base=0.0, r2=0.0, solid=0.03):
    """cone/frustum shell: ring r at z=base, ring r2 (0 = apex) at z=h"""
    if r2 <= 0:
        V = [(0, 0, h)] + [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), base) for i in range(n)]
        Fc = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    else:
        V = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), base) for i in range(n)] + [(r2 * math.cos(2 * math.pi * i / n), r2 * math.sin(2 * math.pi * i / n), h) for i in range(n)]
        Fc = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    fm = [i % len(mats) for i in range(n)]
    o = mesh_from(name, V, Fc, mats, fm)
    for pg in o.data.polygons: pg.use_smooth = True
    if solid: o.modifiers.new("sol", "SOLIDIFY").thickness = solid
    if parent: o.parent = parent
    o.location = loc; return o

def cyl_into(V, Fc, c, r, h, n=12, rot=None, fm=None, mi=0):
    k = len(V); M = Euler(rot).to_matrix() if rot else None
    for z in (-h / 2, h / 2):
        for i in range(n):
            a = 2 * math.pi * i / n; p = Vector((r * math.cos(a), r * math.sin(a), z))
            if M: p = M @ p
            V.append((c[0] + p.x, c[1] + p.y, c[2] + p.z))
    for i in range(n): j = (i + 1) % n; Fc.append((k + i, k + j, k + n + j, k + n + i))
    Fc.append(tuple(k + i for i in range(n - 1, -1, -1))); Fc.append(tuple(k + n + i for i in range(n)))
    if fm is not None: fm += [mi] * (n + 2)

def ring_into(V, Fc, c, R0, rt, n=14, m=6, rot=None, fm=None, mi=0):
    """torus (cereal ring)"""
    k = len(V); M = Euler(rot).to_matrix() if rot else None
    for i in range(n):
        a = 2 * math.pi * i / n
        for j in range(m):
            b = 2 * math.pi * j / m; rr = R0 + rt * math.cos(b); p = Vector((rr * math.cos(a), rr * math.sin(a), rt * math.sin(b)))
            if M: p = M @ p
            V.append((c[0] + p.x, c[1] + p.y, c[2] + p.z))
    for i in range(n):
        for j in range(m):
            i2, j2 = (i + 1) % n, (j + 1) % m; Fc.append((k + i * m + j, k + i2 * m + j, k + i2 * m + j2, k + i * m + j2))
    if fm is not None: fm += [mi] * (n * m)

def sparkle(name, t, loc, s=1.0, n=8):
    e = empty(name, OFF); e["dense"] = 1
    for k in range(n):
        a = 2 * math.pi * k / n; box(f"{name}_{k}", (math.cos(a) * 0.9, 0, math.sin(a) * 0.9), (0.18, 0.05, 0.18), SPK, e, rot=(0, a + 0.78, 0))
    dkey(e, F(t) - 1, OFF, None, (0.01,) * 3)
    for f in range(F(t), F(t + 0.45) + 1):
        u = ((f - 1) / FPS - t) / 0.45; dkey(e, f, loc, (0, math.radians(90 * u), 0), (s * (0.3 + 1.2 * eout(u)) * (1 - u ** 3),) * 3)
    dkey(e, F(t + 0.45) + 1, OFF, None, (0.01,) * 3)
    return e
def burst(name, t, loc, s=1.0, n=10, ms=None, dur=0.5, r=0.12):
    e = empty(name, OFF); e["dense"] = 1; rb = random.Random(len(name) * 7 + int(t * 10)); bl = []
    ms = ms or [YEL]
    for k in range(n):
        d = Vector((rb.uniform(-1, 1), rb.uniform(-1, 1), rb.uniform(-0.3, 1))).normalized()
        o = ball(f"{name}_{k}", (0, 0, 0), r * rb.uniform(0.7, 1.4), ms[k % len(ms)], e, sub=1); bl.append((o, d))
    dkey(e, F(t) - 1, OFF, None, (0.01,) * 3)
    for f in range(F(t), F(t + dur) + 1): dkey(e, f, loc, None, (s,) * 3)
    dkey(e, F(t + dur) + 1, OFF, None, (0.01,) * 3)
    for o, d in bl:
        o["dense"] = 1
        for f in range(F(t), F(t + dur) + 1):
            u = ((f - 1) / FPS - t) / dur; rr = 2.2 * eout(u)
            dkey(o, f, (d.x * rr, d.y * rr, d.z * rr - 1.2 * u * u), None, (max(0.001, 1 - u ** 2),) * 3)

# ---------- set: park with picnic table, playground dressing (south side gap x 18..48) ----------
TAB = (24.0, -9.4)
box("tab_top", (TAB[0], TAB[1], 1.15), (3.2, 1.5, 0.14), mat("tabT", (0.9, 0.3, 0.25)))
for sx in (-1.3, 1.3): box(f"tab_leg{sx}", (TAB[0] + sx, TAB[1], 0.55), (0.14, 1.3, 1.1), C["wood"])
for dy in (-1.25, 1.25): box(f"tab_bench{dy}", (TAB[0], TAB[1] + dy, 0.58), (3.0, 0.55, 0.12), C["wood"]); [box(f"tab_bl{dy}{sx}", (TAB[0] + sx, TAB[1] + dy, 0.28), (0.12, 0.45, 0.56), C["wood"]) for sx in (-1.2, 1.2)]
V = []; Fc = []; fm = []
for k in range(6): cube_into(V, Fc, (TAB[0] - 1.5 + k * 0.6, TAB[1], 1.23), (0.6, 1.5, 0.012), fm, k % 2)
mesh_from("tab_cloth", V, Fc, [WHT, mat("clothR", (1, 0.35, 0.35))], fm)
box("tab_juice", (TAB[0] + 0.9, TAB[1] - 0.2, 1.45), (0.25, 0.25, 0.42), mat("juice", (1, 0.6, 0.1), rough=0.1))
box("tab_box", (TAB[0] - 1.0, TAB[1] + 0.15, 1.6), (0.5, 0.25, 0.75), YEL); box("tab_boxl", (TAB[0] - 1.0, TAB[1] - 0.0, 1.65), (0.36, 0.02, 0.3), RED)
# cereal bowl + rings + milk (group floats)
bowl = empty("bowl", (TAB[0] + 0.05, TAB[1] - 0.25, 1.24)); bowl["dense"] = 1
cone("bowl_c", (0, 0, 0), 0.25, 0.32, [mat("bowlM", (0.3, 0.6, 1.0), rough=0.2)], bowl, n=20, r2=0.45, solid=0.04)
cyl("bowl_milk", (0, 0, 0.26), 0.41, 0.03, WHT, bowl, n=20)
RINGC = [mat("rg%d" % i, c, rough=0.4) for i, c in enumerate([(1, 0.3, 0.3), (1, 0.8, 0.1), (0.3, 0.8, 0.3), (0.6, 0.35, 1.0), (1, 0.5, 0.1)])]
V = []; Fc = []; fm = []; rr_ = random.Random(4)
for k in range(9): ring_into(V, Fc, (rr_.uniform(-0.25, 0.25), rr_.uniform(-0.25, 0.25), 0.3), 0.07, 0.03, 10, 6, (rr_.uniform(-0.4, 0.4), rr_.uniform(-0.4, 0.4), 0), fm, k % 5)
mesh_from("bowl_rings", V, Fc, RINGC, fm).parent = bowl
spoon = empty("spoon", OFF); spoon["dense"] = 1; cyl("spoon_h", (0, 0, 0), 0.03, 0.6, C["silver"], spoon, rot=(0, math.radians(90), 0), n=6); ball("spoon_b", (0.34, 0, 0), 0.08, C["silver"], spoon, sub=1, scale=(1.3, 1, 0.4))
# floating cereal cloud (released rings + milk blobs)
cer = empty("cer", OFF); cer["dense"] = 1; CER = []
for k in range(16):
    o = empty(f"cer{k}", (0, 0, 0), cer); o["dense"] = 1; V = []; Fc = []; fm = []
    if k % 4 == 3: ball(f"cerm{k}", (0, 0, 0), 0.09, WHT, o, sub=2, scale=(1, 1, 0.8))
    else: ring_into(V, Fc, (0, 0, 0), 0.08, 0.035, 10, 6, None, fm, k % 5); mesh_from(f"cerr{k}", V, Fc, RINGC, fm).parent = o
    CER.append((o, (rr_.uniform(-0.6, 0.6), rr_.uniform(-0.5, 0.5), rr_.uniform(0.2, 1.2)), rr_.uniform(0, 6)))
for i, (x, y) in enumerate([(19.0, -16), (30.0, -17.5), (44.0, -15), (21.5, -24), (35.5, -25), (47.0, -22), (16.5, -11), (49.5, -9.5)]): tree(f"trP{i}", x, y, 0.95 + 0.15 * (i % 3))
FLW = [mat("fl1", (1, 0.3, 0.5), emit=0.1), mat("fl2", (1, 0.85, 0.2)), mat("fl3", (0.6, 0.4, 1.0)), mat("fl4", (1, 1, 1))]
for i, (x, y) in enumerate([(20.0, -8.4), (28.6, -8.4), (41.0, -8.4), (45.0, -12.5)]):
    cyl(f"pl{i}", (x, y, 0.35), 0.6, 0.7, mat("pot", (0.85, 0.4, 0.25)), n=12); ball(f"plb{i}", (x, y, 0.85), 0.55, C["leaf2"], sub=2, scale=(1, 1, 0.6))
    for j in range(5): ball(f"plf{i}{j}", (x + 0.35 * math.cos(j * 1.26), y + 0.35 * math.sin(j * 1.26), 1.12), 0.12, FLW[(i + j) % 4], sub=1)
# flower beds along the north fences
V = []; Fc = []; fm = []
rf = random.Random(8)
for hx in range(-36, 84, 12):
    for k in range(14): cube_into(V, Fc, (hx - 3.3 + k * 0.5 + rf.uniform(-0.1, 0.1), 3.1 + rf.uniform(-0.15, 0.15), 0.25), (0.22, 0.22, 0.22), fm, k % 4)
mesh_from("flowerbeds", V, Fc, FLW, fm)
# bench + balloons + "LAUGH ZONE"-free signage: a fountain in the park
FN = (37.5, -17.5)
cyl("fount", (FN[0], FN[1], 0.35), 2.2, 0.7, mat("fstone", (0.85, 0.85, 0.9)), n=32); cyl("fount_w", (FN[0], FN[1], 0.66), 2.0, 0.06, mat("water", (0.35, 0.75, 1.0), rough=0.05, emit=0.2), n=32)
cyl("fount_p", (FN[0], FN[1], 1.3), 0.3, 1.4, mat("fstone", (0.85, 0.85, 0.9)), n=12); ball("fount_t", (FN[0], FN[1], 2.1), 0.45, mat("water", (0.35, 0.75, 1.0), rough=0.05, emit=0.2), sub=2, scale=(1, 1, 0.6))
BAL = [RED, mat("balY", (1, 0.85, 0.1), rough=0.15), mat("balB", (0.2, 0.55, 1.0), rough=0.15), mat("balP", (0.95, 0.4, 0.8), rough=0.15), mat("balG", (0.3, 0.9, 0.4), rough=0.15)]
for i, (x, y) in enumerate([(29.8, -7.6), (42.6, -7.6)]):
    box(f"bench{i}", (x, y, 0.5), (2.4, 0.7, 0.12), C["wood"]); box(f"benchb{i}", (x, y - 0.35, 0.85), (2.4, 0.1, 0.6), C["wood"])
    for sx in (-1.0, 1.0): box(f"benchl{i}{sx}", (x + sx, y, 0.25), (0.12, 0.6, 0.5), BLK)

# ---------- ice cream truck (group; the ice cream man rides inside) ----------
TRK = (34.5, -4.0, 0.0)
truck = empty("truck", TRK); truck["dense"] = 1
box("trk_body", (0.4, 0, 1.95), (4.6, 2.5, 2.7), WHT, truck); box("trk_cab", (-2.6, 0, 1.45), (1.6, 2.4, 1.9), mat("trkP", (1, 0.55, 0.75)), truck)
box("trk_ws", (-3.38, 0, 1.85), (0.06, 2.0, 0.8), C["win"], truck); box("trk_sw", (-2.6, -1.22, 1.85), (1.1, 0.06, 0.7), C["win"], truck)
box("trk_stripe", (0.4, -1.26, 1.0), (4.6, 0.04, 0.4), mat("trkP", (1, 0.55, 0.75)), truck); box("trk_stripe2", (0.4, -1.27, 0.75), (4.6, 0.04, 0.12), MINT, truck)
box("trk_hatch", (0.6, -1.255, 2.25), (2.6, 0.04, 1.3), mat("hatchD", (0.18, 0.12, 0.2)), truck)
box("trk_skirt", (0.6, -2.0, 1.05), (2.8, 0.5, 0.85), MINT, truck); box("trk_counter", (0.6, -2.0, 1.5), (2.9, 0.6, 0.12), mat("trkP", (1, 0.55, 0.75)), truck)
box("trk_awn", (0.6, -1.75, 3.45), (3.0, 0.9, 0.08), MINT, truck, rot=(math.radians(-14), 0, 0))
box("trk_bump", (-3.45, 0, 0.55), (0.2, 2.5, 0.3), C["silver"], truck)
for sx in (-2.6, 1.7):
    for sy in (-1.2, 1.2): cyl(f"trk_w{sx}{sy}", (sx, sy, 0.48), 0.48, 0.34, BLK, truck, rot=(math.pi / 2, 0, 0), n=16); cyl(f"trk_hub{sx}{sy}", (sx, sy * 1.15, 0.48), 0.2, 0.06, C["silver"], truck, rot=(math.pi / 2, 0, 0), n=12)
cone("trk_cone", (0.6, 0, 4.4), 0.75, -1.7, [mat("wafer", (0.85, 0.6, 0.3))], truck, n=14, base=0.0, solid=0.05)
ball("trk_scoop", (0.6, 0, 4.65), 0.85, PINK, truck, sub=3); ball("trk_cherry", (0.6, 0, 5.55), 0.2, RED, truck, sub=2)
for k, c in enumerate([PINK, MINT, YEL]): ball(f"trk_dot{k}", (-0.9 + k * 1.3, -1.27, 0.0 + 2.5 if False else 1.35), 0.16, c, truck, sub=1, scale=(1, 0.2, 1))
ice["root"].parent = truck                       # ice cream man: placed in truck-local coords
ICE_IN = (0.6, -1.5, 0.4)
handcone = empty("handcone", (0, 0, 0), ice["handR"]); cone("hc_c", (0, 0, 0), 0.16, -0.45, [mat("wafer", (0.85, 0.6, 0.3))], handcone, n=10, solid=0.02); ball("hc_s", (0, 0, 0.1), 0.2, MINT, handcone, sub=2)
handcone.rotation_euler = R(180, 0, 0); handcone.location = (0, 0, -0.05)

# ---------- grandma's porch (north house at x=36) ----------
PORCH = (36.0 - 1.6, 3.9, 0.0)
box("porch_deck", (36.0, 4.0, 0.12), (6.6, 2.2, 0.24), C["wood"])
for sx in (-3.0, 3.0): box(f"porch_post{sx}", (36.0 + sx, 3.1, 1.8), (0.2, 0.2, 3.4), WHT)
box("porch_roof", (36.0, 3.9, 3.55), (7.0, 2.6, 0.18), mat("roof1", ROOFS[1], rough=0.45))
box("porch_mat", (37.6, 3.6, 0.25), (1.0, 0.7, 0.03), mat("mat", (0.8, 0.3, 0.2)))
cyl("porch_pot", (38.9, 3.5, 0.55), 0.35, 0.6, mat("pot", (0.85, 0.4, 0.25)), n=12); ball("porch_potb", (38.9, 3.5, 1.0), 0.4, C["leaf2"], sub=2)

# ---------- the Grump Machine (group; Doctor Frown stands on top) ----------
grump = empty("grump", OFF); grump["dense"] = 1
gb = empty("grump_b", (0, 0, 0), grump)                 # body (shakes / tilts)
box("gm_body", (0, 0, 2.0), (5.2, 3.4, 2.6), GRUMP, gb); box("gm_top", (0.4, 0, 3.45), (3.6, 2.8, 0.3), GRUMP2, gb)
box("gm_face", (-2.62, 0, 2.0), (0.06, 3.0, 2.2), GRUMP2, gb)
for sy in (-0.75, 0.75):
    box(f"gm_eye{sy}", (-2.68, sy, 2.55), (0.06, 0.7, 0.32), GLOW, gb, rot=(math.radians(-22 if sy < 0 else 22), 0, 0))
V = []; Fc = []
for k in range(9):
    a = math.pi * (k / 8); cube_into(V, Fc, (-2.69, 1.1 * math.cos(a), 1.25 + 0.35 * math.sin(a)), (0.06, 0.3, 0.14))
mesh_from("gm_frown", V, Fc, [GLOW]).parent = gb
for sy in (-1.8, 1.8):
    box(f"gm_tread{sy}", (0, sy, 0.6), (5.6, 0.7, 1.2), BLK, grump)
    for k in range(5): cyl(f"gm_wh{sy}{k}", (-2.2 + k * 1.1, sy * 1.2, 0.6), 0.45, 0.1, BOOT, grump, rot=(math.pi / 2, 0, 0), n=12)
cyl("gm_pipe", (1.6, 0, 4.5), 0.35, 2.0, BOOT, gb, n=14)
funnel = empty("funnel", (1.6, 0, 5.5), gb)
cone("gm_fun", (0, 0, 0), 0.4, 1.6, [mat("funM", (0.55, 0.5, 0.65), rough=0.2), GRUMP2], funnel, n=16, r2=1.6, solid=0.08)
cyl("gm_funin", (0, 0, 1.2), 1.15, 0.05, BLK, funnel, n=16)
for sx in (-1.6, -0.4): cyl(f"gm_ex{sx}", (sx, 1.2, 4.0), 0.2, 1.0, BOOT2, gb, n=10)
text3d("gm_sign", "GRUMP-O-MATIC", (0.2, -1.73, 2.2), 0.45, mat("gmS", (1, 0.85, 0.2), emit=0.5), rot=(90, 0, 0), parent=gb, extrude=0.04)
box("gm_seat", (1.0, 0, 3.75), (1.2, 1.4, 0.3), RED, gb)
box("gm_lever", (0.3, 1.0, 4.2), (0.1, 0.1, 0.9), BLK, gb, rot=(0, math.radians(20), 0)); ball("gm_knob", (0.15, 1.0, 4.65), 0.13, RED, gb, sub=1)
doc["root"].parent = gb                              # Doctor Frown: placed in machine-local coords
DOC_ON = (-0.2, 0, 3.6)

# ---------- giggle bubbles (sucked into the funnel / burst back out) ----------
gig = empty("gig", OFF); gig["dense"] = 1; GIGS = []
rg = random.Random(12)
for k in range(30):
    o = ball(f"gig{k}", (0, 0, 0), rg.uniform(0.22, 0.42), GIG[k % 6], gig, sub=2); o["dense"] = 1; o.visible_shadow = False
    for sx in (-0.35, 0.35): box(f"gige{k}{sx}", (sx * o.dimensions.x, -0.9 * o.dimensions.x / 2, 0.12 * o.dimensions.x), (0.08 * o.dimensions.x, 0.02, 0.16 * o.dimensions.x), BLK, o)
    box(f"gigm{k}", (0, -0.9 * o.dimensions.x / 2, -0.12 * o.dimensions.x), (0.36 * o.dimensions.x, 0.02, 0.07 * o.dimensions.x), BLK, o)
    GIGS.append((o, (rg.uniform(-12, 12), rg.uniform(-6, 8), rg.uniform(0.8, 7)), rg.uniform(0, 6)))

# ---------- the moon (daytime moon over the south sky) ----------
MOONP = (32.0, -150.0, 62.0)
moon = empty("moon", MOONP); moon["dense"] = 1
ball("moon_b", (0, 0, 0), 15.0, MOON, moon, sub=4)
for k, (x, z, r) in enumerate([(-8, 7, 2.6), (7, 9, 1.8), (9, -6, 2.4), (-10, -5, 1.6), (2, 12, 1.2), (-4, -11, 1.9)]):
    ball(f"moon_cr{k}", (x, 15.0 - 0.9 - 0.25 * r * 0 - (x * x + z * z) / 30.0, z), r, MOON2, moon, sub=2, scale=(1, 0.25, 1))
MF = {}
MF["sleep"] = [box(f"moon_se{sx}", (sx, 14.75, 2.0), (3.0, 0.4, 0.5), BLK, moon) for sx in (-4.2, 4.2)] + [box("moon_sm", (0, 14.9, -3.6), (2.4, 0.4, 0.45), BLK, moon)]
MF["laugh"] = [box(f"moon_le{sx}{j}", (sx + d, 14.7, 2.3 + 0.6 * abs(d) * -0.5), (1.6, 0.4, 0.45), BLK, moon, rot=(0, math.radians(r), 0)) for sx in (-4.2, 4.2) for j, (d, r) in enumerate(((-0.75, -28), (0.75, 28)))] + \
    [box("moon_lm", (0, 14.6, -3.9), (5.2, 0.5, 3.2), mat("moonM", (0.35, 0.05, 0.1)), moon), box("moon_lt", (0, 14.65, -4.9), (3.2, 0.6, 1.0), mat("tongue", (0.95, 0.35, 0.4)), moon),
     box("moon_ltt", (0, 14.6, -2.55), (4.6, 0.6, 0.5), WHT, moon)]
for o in MF["sleep"] + MF["laugh"]: o.visible_shadow = False
for o in moon.children: o.visible_shadow = False
mcheek = [ball(f"moon_ch{sx}", (sx, 13.0, -1.2), 1.6, PINKC, moon, sub=2, scale=(1, 0.25, 0.7)) for sx in (-7.5, 7.5)]
vis(MF["laugh"], 0, False); vis(MF["sleep"], 0, True)

CAST = [ollie, bis, doc, ice, gma] + crowd
for i, q in enumerate(CAST): blinks(q, 11 + i); idle(q, 31 + i)
# ================= TIMELINE (word-timed) =================
def at(o, t, loc, rot=(0, 0, 0), scl=None): dkey(o, F(t), loc, rot, scl)
def hide(o, t): dkey(o, F(t), None, None, (0.001,) * 3)
def show(o, t, on=True, s=1.0): dkey(o, F(t), None, None, (s, s, s) if on else (0.001, 0.001, 0.001))
def kf(o, f, path, val): setattr(o, path, val); o.keyframe_insert(path, frame=f)
EV = []
def sfx(t, k): EV.append(dict(t=round(t, 3), k=k))
def tt(f): return (f - 1) / FPS
def frames(t0, t1): return range(F(t0), F(t1) + 1)

BOWL0 = (TAB[0] + 0.95, TAB[1] + 0.35, 1.24)
TRK_DOWN = (29.0, -3.4, 0.0)
def reset(t):
    at(bowl, t, BOWL0, (0, 0, 0), (1, 1, 1)); at(cer, t, OFF); at(spoon, t, OFF); at(gig, t, OFF)
    if 18.7 < t < 25.4: at(truck, t, TRK, (0, 0, 0), (1, 1, 1))
    elif t < 18.7: at(truck, t, OFF)
    elif t < 42.3: at(truck, t, OFF)
    elif t < 66.0: at(truck, t, TRK_DOWN, (0, 0, math.radians(8)), (1, 1, 1))
    else: at(truck, t, OFF)
    at(grump, t, OFF); dkey(gb, F(t), (0, 0, 0), (0, 0, 0), (1, 1, 1)); dkey(funnel, F(t), None, (0, 0, 0), (1, 1, 1))
    at(moon, t, MOONP, (0, 0, 0), (1, 1, 1)); dkey(chair, F(t), None, (0, 0, 0), (0.001,) * 3)
    vis(MF["laugh"], t, False); vis(MF["sleep"], t, True)
    dkey(handcone, F(t), None, None, (0.001,) * 3)

def stage(t, spots):
    reset(t)
    used = {id(s[0]) for s in spots}
    for q in CAST:
        if id(q) not in used: put(q, t, OFF)
    for s in spots: stand(s[0], t, s[1], s[2], s[3] if len(s) > 3 else None)

def popin(o, t, s=1.0, dur=0.3, loc=None):
    dkey(o, F(t) - 1, loc, None, (0.001,) * 3)
    for f in range(F(t), F(t + dur) + 1):
        u = ((f - 1) / FPS - t) / dur; v = s * eback(u, 2.4); dkey(o, f, loc, None, (max(v, 0.001),) * 3)

def setl(t, sun_e, fill_e, rim_e, amb, sky, col=None):
    for o_, a_, v_ in ((SUNL, "energy", sun_e), (FILLL, "energy", fill_e), (RIML, "energy", rim_e), (WORLD_AMB, "default_value", amb), (WORLD_SKY, "default_value", sky)):
        setattr(o_, a_, v_); o_.keyframe_insert(a_, frame=F(t))
    if col is not None:
        _sky.inputs[0].default_value = (*col, 1); _sky.inputs[0].keyframe_insert("default_value", frame=F(t))
LIT = (2.7, 0.6, 1.4, 0.55, 1.0, (0.12, 0.42, 1.0))
DARK = (1.3, 0.55, 0.75, 0.38, 0.5, (0.28, 0.3, 0.42))
def env(t, t0, t1, e=0.2): return eio(min(1, (t - t0) / e, (t1 - t) / e)) if t1 > t0 else 0

def track_to(o, t0, t1, a, b, ez=eio, rot=None, scl=None):
    for f in frames(t0, t1):
        u = ez((tt(f) - t0) / max(1e-3, t1 - t0)); dkey(o, f, lerp(a, b, u), rot, scl)

def hold(p, t0, t1, loc, rz=0.0, rx=0.0):
    for f in frames(t0, t1): dkey(p["root"], f, loc, (rx, 0, rz))

def laughshake(p, t0, t1, amp=1.0, lean=-9.0, rate=6.5):
    """per-frame belly laugh: fast bounce, lean back, side wobble (eased in/out)"""
    for f in frames(t0, t1):
        t = tt(f); w = env(t, t0, t1, 0.18) * amp; ph = 2 * math.pi * rate * (t - t0)
        b = p["body"]; b.location = (0, 0, 0.05 * w * abs(math.sin(ph))); b.rotation_euler = (math.radians(lean * w + 2.5 * w * math.sin(ph)), math.radians(4 * w * math.sin(ph * 0.5)), 0)
        b.scale = (1, 1, 1 + 0.03 * w * math.sin(ph)); [b.keyframe_insert(x, frame=f) for x in ("location", "rotation_euler", "scale")]

def headlaugh(p, t0, t1, amp=1.0, back=-14):
    for f in frames(t0, t1):
        t = tt(f); w = env(t, t0, t1, 0.2) * amp
        kf(p["head"], f, "rotation_euler", R(back * w + 5 * w * math.sin(2 * math.pi * 6.5 * (t - t0)), 0, 6 * w * math.sin(2 * math.pi * 0.9 * (t - t0))))

def flail(p, t0, t1, amp=1.0, seed=0.0, up=-120, spread=35, rate=2.2):
    for f in frames(t0, t1):
        t = tt(f); w = env(t, t0, t1, 0.25) * amp; ph = 2 * math.pi * rate * (t - t0) + seed
        kf(p["armL"], f, "rotation_euler", R((up + 35 * math.sin(ph)) * w, 0, -spread * w * (0.6 + 0.4 * math.sin(ph * 1.3))))
        kf(p["armR"], f, "rotation_euler", R((up + 35 * math.sin(ph + 2.1)) * w, 0, spread * w * (0.6 + 0.4 * math.sin(ph * 1.3 + 1))))

def bellyhold(p, t0, t1, amp=1.0):
    for f in frames(t0, t1):
        t = tt(f); w = env(t, t0, t1, 0.2) * amp; j = 6 * math.sin(2 * math.pi * 6.5 * (t - t0))
        kf(p["armL"], f, "rotation_euler", R((-48 + j) * w, 0, 38 * w)); kf(p["armR"], f, "rotation_euler", R((-48 - j) * w, 0, -38 * w))

def dangle(p, t0, t1, amp=1.0, seed=0.0, rate=1.6):
    for f in frames(t0, t1):
        t = tt(f); w = env(t, t0, t1, 0.25) * amp; ph = 2 * math.pi * rate * (t - t0) + seed
        kf(p["legL"], f, "rotation_euler", R((-12 + 22 * math.sin(ph)) * w, 0, -6 * w)); kf(p["legR"], f, "rotation_euler", R((-12 + 22 * math.sin(ph + 2.4)) * w, 0, 6 * w))

def fly(p, t0, t1, fn, rz=0.0, tumble=4.0, seed=0.0):
    """per-frame float path with soft bob + tumble"""
    for f in frames(t0, t1):
        t = tt(f); x, y, z = fn(t)
        dkey(p["root"], f, (x, y, z + 0.08 * math.sin(2 * math.pi * 0.7 * t + seed)),
             (math.radians(tumble * math.sin(1.3 * t + seed)), math.radians(tumble * 1.4 * math.sin(0.9 * t + seed * 2)), rz + math.radians(tumble * 0.8 * math.sin(0.7 * t + seed))))

def laugh(p, t0, t1, amp=1.0, mouth=True, arms="belly", seed=0.0):
    set_expr(p, t0, "grin"); laughshake(p, t0, t1, amp); headlaugh(p, t0, t1, amp)
    if mouth: talk(p, t0 + 0.05, t1 - 0.1, 0.085, 1.7)
    if arms == "belly": bellyhold(p, t0, t1, amp)
    elif arms == "flail": flail(p, t0, t1, amp, seed)

def tickle(p, t0, t1, up=-75, rate=9.0):
    """hamster tickle attack: both paws wiggle fast"""
    for f in frames(t0, t1):
        t = tt(f); w = env(t, t0, t1, 0.12); ph = 2 * math.pi * rate * (t - t0)
        kf(p["armL"], f, "rotation_euler", R((up + 30 * math.sin(ph)) * w, 0, (-20 + 15 * math.sin(ph * 1.5)) * w))
        kf(p["armR"], f, "rotation_euler", R((up + 30 * math.sin(ph + 3.1)) * w, 0, (20 + 15 * math.sin(ph * 1.5 + 2)) * w))
        b = p["body"]; b.location = (0, 0, 0.04 * w * abs(math.sin(ph * 0.5))); b.rotation_euler = (0, math.radians(6 * w * math.sin(ph * 0.5)), 0); b.scale = (1, 1, 1)
        [b.keyframe_insert(x, frame=f) for x in ("location", "rotation_euler", "scale")]

def hopto(p, t0, t1, a, b, rz, h=0.9, rz1=None):
    """arc hop with anticipation squash and landing squash (per-frame root + body)"""
    rz1 = rz if rz1 is None else rz1
    bkey(p, t0 - 0.12); bkey(p, t0 - 0.02, 0, 0.78); bkey(p, t0 + 0.06, 0, 1.15)
    for f in frames(t0, t1):
        u = clamp01((tt(f) - t0) / (t1 - t0)); q = lerp(a, b, eio(u) * 0.3 + u * 0.7)
        dkey(p["root"], f, (q[0], q[1], q[2] + h * 4 * u * (1 - u)), (math.radians(-10 * math.sin(math.pi * u)), 0, rz + (rz1 - rz) * eio(u)))
    bkey(p, t1 - 0.08, 0, 1.08); bkey(p, t1 + 0.02, 0, 0.8); bkey(p, t1 + 0.14, 0, 1.06); bkey(p, t1 + 0.26, 0, 1.0)

def turnto(p, t0, t1, loc, rz0, rz1):
    """head leads, body follows: head turns over the first half, root eases"""
    for f in frames(t0, t1):
        u = eio((tt(f) - t0) / (t1 - t0)); dkey(p["root"], f, loc, (0, 0, rz0 + (rz1 - rz0) * u))

def squash_obj(o, t, loc, rot=(0, 0, 0), s=1.0, amt=0.35, dur=0.45):
    for f in frames(t, t + dur):
        u = (tt(f) - t) / dur; k = amt * math.exp(-5 * u) * math.cos(14 * u)
        dkey(o, f, loc, rot, (s * (1 + k * 0.6), s * (1 + k * 0.6), s * (1 - k)))

setl(0, *LIT)
dkey(bis["root"], 1, None, None, (0.85,) * 3)
FN_ = lambda x, y, z: (lambda t: (x, y, z))

# ===== A1 0-3.00 HOOK: Ollie floats laughing over the sidewalk, Biscuit tickles a neighbor who pops up =====
O1 = (30.4, 0.9, 2.1)
stage(0, [(ollie, O1, 0.15, "grin"), (bis, (28.3, 0.6, 0), 0.35, "grin"), (crowd[0], (32.3, 1.1, 0), -0.25, "smile"), (crowd[1], (33.9, 1.6, 4.6), -0.3, "grin"),
          (crowd[2], (26.4, 1.6, 0), 0.3, "smile")])
fly(ollie, 0, 3.0, lambda t: (O1[0] - 0.12 * t, O1[1], O1[2] + 0.18 * t), 0.15, 9, 0.5)
laugh(ollie, 0, 3.0, 1.0, True, "flail", 0.3); dangle(ollie, 0, 3.0, 1.0)
fly(crowd[1], 0, 3.0, lambda t: (33.9, 1.6, 4.6 + 0.25 * t), -0.3, 7, 2.0); laugh(crowd[1], 0, 3.0, 0.8, False, "flail", 1.0); dangle(crowd[1], 0, 3.0)
tickle(bis, 0, 1.2)
hopto(bis, 1.25, 1.75, (28.3, 0.6, 0), (31.4, 0.9, 0), 0.35, 0.8, -0.9)
tickle(bis, 1.8, 2.5, -40)
seq(crowd[0], "head", [(0, 0, 0, 0), (1.5, 0, 0, 25), (2.0, -10, 0, 18)])
set_expr(crowd[0], 1.95, "O")
hold(crowd[0], 0, 2.0, (32.3, 1.1, 0), -0.25)
fly(crowd[0], 2.03, 3.0, lambda t: (32.3, 1.1, 2.2 * eback(clamp01((t - 2.03) / 0.55), 1.4)), -0.25, 6, 1.2)
laugh(crowd[0], 2.03, 3.0, 1.0, True, "flail", 2.0); dangle(crowd[0], 2.05, 3.0)
seq(crowd[2], "head", [(0, 0, 0, 0), (1.0, -18, 0, -10), (3.0, -22, 0, -12)]); set_expr(crowd[2], 2.1, "O")
seq(crowd[2], "armL", [(0, 0, 0, 0), (2.1, 0, 0, 0), (2.35, -95, 0, -20), (3.0, -90, 0, -20)])
sparkle("spkA1", 2.15, (32.3, 1.2, 3.2), 0.9)
sfx(0.05, "giggle"); sfx(0.4, "squeak"); sfx(1.25, "boing_s"); sfx(1.8, "tickle"); sfx(2.03, "laugh_m"); sfx(2.1, "rise"); sfx(2.49, "pop")

# ===== A2 3.00-6.45 a little giggle floats you a little... a big belly laugh: bye-bye =====
K2 = (23.0, 0.9, 0); BG2 = (25.6, 1.3, 0)
stage(3.0, [(crowd[3], K2, 0.2, "smile"), (BIG, BG2, -0.2, "smile"), (crowd[5], (27.6, 1.5, 0), -0.4, "smile"), (bis, (24.3, 0.2, 0), 0.0, "grin")])
tickle(bis, 3.05, 3.5)
set_expr(crowd[3], 3.45, "grin"); talk(crowd[3], 3.5, 4.6, 0.08, 1.4)
fly(crowd[3], 3.45, 6.45, lambda t: (K2[0], K2[1], 0.7 * eback(clamp01((t - 3.45) / 0.6), 1.6) + 0.1 * math.sin((t - 3.45) * 3)), 0.2, 5, 0.4)
laughshake(crowd[3], 3.45, 6.45, 0.5); dangle(crowd[3], 3.5, 6.45, 0.7)
hold(BIG, 3.0, 5.0, BG2, -0.2)
hopto(bis, 4.5, 4.95, (24.3, 0.2, 0), (25.1, 0.4, 0), 0.0, 0.6, -0.5); tickle(bis, 5.0, 5.6, -55)
set_expr(BIG, 5.1, "O"); seq(BIG, "head", [(3.0, 0, 0, 0), (5.0, 0, 0, 0), (5.15, 10, 0, 0)])
laugh(BIG, 5.4, 6.45, 1.3, True, "flail", 0.5)
fly(BIG, 5.0, 6.45, lambda t: (BG2[0], BG2[1], 0 if t < 5.55 else 13 * ein(clamp01((t - 5.55) / 0.9)) - 0.25 * math.sin(clamp01((t - 5.55) / 0.15) * math.pi)), -0.2, 4, 0.3)
dangle(BIG, 5.6, 6.45, 1.2, 0, 3.0)
set_expr(crowd[5], 5.9, "O"); seq(crowd[5], "head", [(3.0, 0, 0, 0), (5.7, 0, 0, 0), (5.95, -35, 0, 15), (6.45, -40, 0, 15)])
sfx(3.45, "giggle"); sfx(3.5, "rise"); sfx(5.1, "tickle"); sfx(5.5, "laugh_big"); sfx(5.73, "whoosh_big"); sfx(5.95, "pop_s")

# ===== A3 6.45-9.30 that's why everybody here wears heavy boots (low close on stomping boots) =====
stage(6.45, [(ollie, (17.0, 1.2, 0), -math.pi / 2), (crowd[2], (15.6, 1.6, 0), -math.pi / 2), (gma, (18.6, 1.4, 0), -math.pi / 2, "smile"), (crowd[3], (14.4, 1.0, 0), -math.pi / 2, "smile")])
for q, a, b, ph in ((ollie, (17.0, 1.2, 0), (21.4, 1.2, 0), 0.0), (crowd[2], (15.6, 1.6, 0), (20.0, 1.6, 0), 0.1), (gma, (18.6, 1.6, 0), (22.8, 1.6, 0), 0.05), (crowd[3], (14.4, 0.9, 0), (18.7, 0.9, 0), 0.15)):
    walk(q, 6.45 + ph, 8.7, a, b, -math.pi / 2, 0.36, 30, True, 0.35, 0.12)
for q, d in ((ollie, 0.0), (crowd[2], 0.03), (gma, 0.05), (crowd[3], 0.02)):
    seq(q, "legR", [(8.62 + d, 0, 0, 0), (8.74 + d, -45, 0, 0), (8.86 + d, 2, 0, 0), (9.0 + d, 0, 0, 0)])
    bkey(q, 8.7 + d); bkey(q, 8.8 + d, 0.12, 1.06); bkey(q, 8.88 + d, -0.05, 0.86); bkey(q, 9.05 + d, 0, 1.03); bkey(q, 9.25, 0, 1.0)
for x in (20.0, 21.6, 23.0): burst(f"dustA3{x}", 8.88, (x, 1.3, 0.1), 0.7, 8, [mat("dust", (0.85, 0.8, 0.72), rough=0.8)], 0.45, 0.14)
for k in range(5): sfx(6.55 + k * 0.36, "clank")
sfx(8.88, "stomp"); sfx(8.9, "clank")

# ===== B1 9.30-12.40 I'm Ollie... and this is Biscuit, my tiny hamster =====
OB = (21.8, -11.0, 0)
stage(9.3, [(ollie, OB, 0.25, "smile"), (bis, (23.75, -9.6, 0.5), 0.0, "grin")])
hide(bis["root"], 9.3)
seq(ollie, "armR", [(9.3, 0, 0, 0), (9.5, -10, 0, 0), (9.66, -170, 0, 8), (9.9, -158, 0, -10), (10.15, -170, 0, 8), (10.4, -160, 0, -6), (10.7, -15, 0, 0)])
seq(ollie, "head", [(9.3, 0, 0, 0), (9.64, -6, 0, 8), (10.6, -4, 0, 0), (10.9, 0, 0, -25), (12.4, -4, 0, -22)])
bkey(ollie, 9.55); bkey(ollie, 9.66, 0.08, 1.05); bkey(ollie, 9.8, 0, 0.98); bkey(ollie, 10.0, 0, 1.0)
set_expr(ollie, 9.6, "grin"); set_expr(ollie, 10.9, "smile")
for f in frames(9.3, 12.4):
    t = tt(f)
    if t < 10.85: dkey(bis["root"], f, (23.75, -9.6, 0.5), (0, 0, 0), (0.001,) * 3)
    else:
        u = clamp01((t - 10.85) / 0.45); z = 1.24 + 1.0 * 4 * u * (1 - u) if u < 1 else 1.24
        dkey(bis["root"], f, (23.75, -9.65 - 0.2 * u, z if u > 0 else 0.9), (0, 0, 0), (0.85 * eback(clamp01((t - 10.85) / 0.25), 2.0),) * 3)
bkey(bis, 11.28); bkey(bis, 11.34, 0, 0.8); bkey(bis, 11.46, 0, 1.08); bkey(bis, 11.6, 0, 1.0)
seq(bis, "armR", [(10.85, 0, 0, 0), (11.45, -160, 0, 10), (11.65, -150, 0, -15), (11.85, -160, 0, 10), (12.05, -150, 0, -15), (12.4, -155, 0, 5)])
seq(ollie, "armL", [(9.3, 0, 0, 0), (11.7, 0, 0, 0), (11.95, -78, 0, 28), (12.4, -80, 0, 30)])
sparkle("spkB1", 11.0, (23.75, -9.85, 1.9), 0.6)
sfx(9.64, "pop_s"); sfx(10.92, "boing"); sfx(11.0, "chime"); sfx(11.35, "squeak")

# ===== B2 12.40-13.45 Biscuit: "Tickle time!" (low angle on the table) =====
BIS_T = (23.75, -9.85, 1.24)
stage(12.4, [(bis, BIS_T, 0.0, "grin")])
talk(bis, 12.5, 13.2, 0.09, 1.9)
tickle(bis, 12.45, 13.45, -100, 10)
hopto(bis, 12.9, 13.25, BIS_T, BIS_T, 0.0, 0.45)
sparkle("spkB2", 12.95, (BIS_T[0] - 0.7, BIS_T[1] - 0.2, 2.4), 0.6); sparkle("spkB2b", 13.05, (BIS_T[0] + 0.7, BIS_T[1] - 0.2, 2.2), 0.5)
sfx(12.5, "squeak"); sfx(12.95, "boing_s"); sfx(13.0, "chime")

# ===== C1 13.45-15.45 tickle number one... at breakfast (Biscuit sneaks up behind) =====
OS = (24.0, -8.05, -0.11); BOWLC = (24.05, -9.05, 1.24)
stage(13.45, [(ollie, OS, 0.0, "smile"), (bis, (27.0, -7.6, 0), -math.pi / 2, "smug")])
sit(ollie, 13.45); at(bowl, 13.45, BOWLC, (0, 0, 0), (1, 1, 1))
for f in frames(13.45, 15.45):
    t = tt(f); s = math.sin(2 * math.pi * 1.1 * (t - 13.45))
    kf(ollie["armR"], f, "rotation_euler", R(-62 - 16 * max(0, s), 0, 6)); kf(ollie["armL"], f, "rotation_euler", R(-50, 0, -18))
    kf(ollie["head"], f, "rotation_euler", R(14 - 6 * max(0, s), 0, 0))
    talk_ = None
BSN = (25.45, -7.85, 0.64)
walk(bis, 13.55, 14.3, (27.0, -7.6, 0), (26.1, -7.7, 0), -math.pi / 2, 0.17, 22, False, 0.25, 0.05)
hopto(bis, 14.35, 14.72, (26.1, -7.7, 0), BSN, -math.pi / 2, 0.6, -math.pi / 2 + 0.5)
seq(bis, "armL", [(13.45, -30, 0, 0), (14.85, -30, 0, 0), (14.95, -150, 0, -20)]); seq(bis, "armR", [(13.45, -30, 0, 0), (14.85, -30, 0, 0), (14.95, -150, 0, 20)])
for t_ in (13.7, 14.0, 14.3, 14.6): sfx(t_, "tiptoe")
sfx(14.24, "boop"); sfx(14.93, "sting_s")

# ===== C2 15.45-18.75 I floated straight up... my cereal floated with me =====
stage(15.45, [(ollie, OS, 0.0, "O"), (bis, BSN, -math.pi / 2 + 0.5, "grin")])
at(bowl, 15.45, BOWLC, (0, 0, 0), (1, 1, 1))
tickle(bis, 15.45, 16.1, -60, 11)
def oz(t): return -0.11 + (0 if t < 15.72 else 3.6 * eback(clamp01((t - 15.72) / 0.75), 1.2) + 0.5 * clamp01((t - 16.5) / 2.2))
fly(ollie, 15.45, 18.75, lambda t: (OS[0], OS[1] + 0.45 * eout(clamp01((t - 15.72) / 0.35)), oz(t)), 0.0, 5, 0.8)
seq(ollie, "legL", [(15.45, -88, 0, 0), (15.72, -88, 0, 0), (16.1, -40, 0, 0)]); seq(ollie, "legR", [(15.45, -88, 0, 0), (15.72, -88, 0, 0), (16.1, -40, 0, 0)])
dangle(ollie, 16.15, 18.75, 0.8, 1.0)
laugh(ollie, 15.6, 18.75, 1.1, True, "flail", 0.0)
# bowl lifts on "cereal", rings spill upward on "floated"
for f in frames(15.45, 18.75):
    t = tt(f); u = clamp01((t - 17.15) / 0.9)
    bz = BOWLC[2] + eio(u) * (oz(t) + 1.9 - BOWLC[2]) if t > 17.15 else BOWLC[2]
    dkey(bowl, f, (BOWLC[0] + 0.4 * eio(u), BOWLC[1] + 0.6 * eio(u), bz + 0.06 * math.sin(t * 4) * u), (math.radians(10 * math.sin(t * 2.2) * u), math.radians(14 * math.sin(t * 1.7) * u), 0), (1, 1, 1))
    v = clamp01((t - 17.65) / 1.0)
    dkey(cer, f, (BOWLC[0] + 0.4 * eio(u), BOWLC[1] + 0.6 * eio(u), bz + 0.3) if t > 17.6 else OFF, None, (1, 1, 1))
    for o, (dx, dy, dz), ph in CER: dkey(o, f, (dx * eout(v) * 1.6, dy * eout(v) * 1.6, dz * eout(v) * 1.5 + 0.08 * math.sin(t * 3 + ph)), (t * 1.5 + ph, t + ph, 0), (eout(clamp01(v * 3)),) * 3)
hopto(bis, 16.3, 16.75, BSN, (25.3, -9.5, 1.24), -math.pi / 2 + 0.5, 0.7, 0.35)
seq(bis, "head", [(16.8, 0, 0, 0), (17.0, -30, 0, 0), (18.75, -35, 0, 0)])
seq(bis, "armL", [(16.8, -20, 0, 0), (17.1, -150, 0, -20), (18.75, -150, 0, -10)]); seq(bis, "armR", [(16.8, -20, 0, 0), (17.1, -150, 0, 20), (18.75, -150, 0, 10)])
sfx(15.5, "tickle"); sfx(15.6, "laugh_m"); sfx(15.75, "rise"); sfx(16.33, "boing"); sfx(17.23, "pop_s"); sfx(17.73, "bubbles"); sfx(17.75, "chime")

# ===== C3 18.75-19.75 Biscuit: "Tickle time!" (low angle, the ice cream truck behind) =====
BC3 = (32.2, -6.7, 0)
stage(18.75, [(bis, BC3, -0.15, "grin")])
talk(bis, 18.86, 19.55, 0.09, 1.9); tickle(bis, 18.8, 19.75, -105, 10)
hopto(bis, 19.2, 19.55, BC3, BC3, -0.15, 0.5)
sparkle("spkC3", 19.3, (BC3[0] + 0.8, BC3[1], 1.5), 0.55)
sfx(18.86, "squeak"); sfx(19.25, "boing_s")

# ===== D1 19.75-22.30 tickle number two... the ice cream man =====
CNT = (TRK[0] + 0.9, TRK[1] - 2.0, 1.56)
stage(19.75, [(ice, ICE_IN, 0.0, "smile"), (bis, (33.2, -7.2, 0), -0.6, "smug")])
show(handcone, 19.75)
seq(ice, "armR", [(19.75, -60, 0, 0), (20.4, -75, 0, 0), (20.9, -95, 0, 5), (21.4, -85, 0, 0), (22.3, -90, 0, 0)])
seq(ice, "armL", [(19.75, -40, 0, -10), (21.0, -45, 0, -10), (21.6, -150, 0, -20), (21.9, -140, 0, -10), (22.3, -150, 0, -20)])
seq(ice, "head", [(19.75, 0, 0, 0), (20.8, 10, 0, 10), (21.5, 14, 0, -5), (22.3, 16, 0, 0)])
talk(ice, 20.0, 20.9, 0.12, 1.4)
walk(bis, 19.85, 21.0, (33.2, -7.2, 0), (34.6, -6.9, 0), -0.6, 0.17, 22, False, 0.25, 0.05)
hopto(bis, 21.5, 21.93, (34.6, -6.9, 0), (CNT[0] + 0.4, CNT[1] - 0.05, CNT[2]), -0.6, 1.0, 0.0)
set_expr(ice, 21.95, "O")
sfx(20.58, "boop"); sfx(21.6, "boing"); sfx(21.93, "pop"); sfx(21.95, "gasp")

# ===== D2 22.30-25.42 he laughed so hard his whole truck floated away =====
stage(22.3, [(ice, ICE_IN, 0.0, "O"), (bis, (CNT[0] + 0.4, CNT[1] - 0.05, CNT[2]), 0.0, "grin"), (ollie, (30.6, -8.2, 0), face_dir(30.6, -8.2, 34.5, -4), "smile"), (crowd[3], (29.0, -9.0, 0), face_dir(29.0, -9.0, 34.5, -4), "smile")])
show(handcone, 22.3)
tickle(bis, 22.3, 23.3, -60, 11)
laugh(ice, 22.55, 25.42, 1.3, True, "flail", 0.4)
hopto(bis, 23.4, 23.85, (CNT[0] + 0.4, CNT[1] - 0.05, CNT[2]), (33.4, -7.3, 0), 0.0, 0.9, 0.4)
def trk(t):
    u = clamp01((t - 24.15) / 1.3); sh = 0.04 * math.sin(t * 40) * clamp01((t - 22.7) / 0.3) * (t < 24.3)
    return (TRK[0] + 2.0 * ein(u) + sh, TRK[1], 6.5 * (eio(u) * 0.6 + ein(u) * 0.4) - 0.12 * math.sin(math.pi * clamp01((t - 24.0) / 0.2)))
for f in frames(22.3, 25.42):
    t = tt(f); u = clamp01((t - 24.15) / 1.3)
    dkey(truck, f, trk(t), (math.radians(4 * math.sin(t * 2.3) * u), math.radians(-6 * u + 1.2 * math.sin(t * 30) * (0.7 < t - 22.0 < 2.3)), math.radians(5 * u)), (1, 1, 1))
for q, d in ((ollie, 0.0), (crowd[3], 0.08)):
    set_expr(q, 24.25 + d, "O")
    seq(q, "head", [(22.3, 0, 0, 0), (24.0 + d, 0, 0, 0), (24.6 + d, -22, 0, 0), (25.42, -30, 0, 0)])
    seq(q, "armL", [(22.3, 0, 0, 0), (24.2 + d, 0, 0, 0), (24.4 + d, -100, 0, -30), (25.42, -95, 0, -25)]); seq(q, "armR", [(22.3, 0, 0, 0), (24.2 + d, 0, 0, 0), (24.4 + d, -100, 0, 30), (25.42, -95, 0, 25)])
    bkey(q, 24.2 + d); bkey(q, 24.3 + d, 0.06, 1.05, -6); bkey(q, 24.5 + d, 0, 0.97, -4); bkey(q, 24.7 + d, 0, 1.0, -3)
sfx(22.4, "tickle"); sfx(22.61, "laugh_m"); sfx(23.5, "boing_s"); sfx(24.2, "rise"); sfx(24.44, "whoosh"); sfx(24.9, "horn")

# ===== E1 25.42-27.05 tickle number three... Grandma (porch, rocking and knitting) =====
GP = (PORCH[0], PORCH[1], 0.24)
stage(25.42, [(gma, GP, 0.0, "smile"), (bis, (GP[0] + 1.6, GP[1] - 1.4, 0.24), -0.9, "smug")])
sit(gma, 25.42); show(chair, 25.42)
def knit(p, t0, t1, amp=1.0):
    for f in frames(t0, t1):
        t = tt(f); s = math.sin(2 * math.pi * 2.2 * t)
        kf(p["armL"], f, "rotation_euler", R(-62 + 8 * s * amp, 0, -22)); kf(p["armR"], f, "rotation_euler", R(-62 - 8 * s * amp, 0, 22))
def rock(p, t0, t1, loc, amp=5.0, rz=0.0, zfn=None):
    for f in frames(t0, t1):
        t = tt(f); z = zfn(t) if zfn else 0
        dkey(p["root"], f, (loc[0], loc[1], loc[2] + z), (math.radians(amp * math.sin(2 * math.pi * 0.55 * t)), 0, rz))
knit(gma, 25.42, 27.05); rock(gma, 25.42, 27.05, GP)
seq(gma, "head", [(25.42, 16, 0, 0), (27.05, 16, 0, 0)])
hopto(bis, 25.6, 26.05, (GP[0] + 1.6, GP[1] - 1.4, 0.24), (GP[0] + 0.85, GP[1] - 0.35, 1.2), -0.9, 0.7, -0.5)
tickle(bis, 26.15, 27.05, -65, 11)
set_expr(gma, 26.7, "O"); set_expr(gma, 26.85, "grin"); talk(gma, 26.85, 27.0, 0.07, 1.4)
laughshake(gma, 26.82, 27.05, 0.6)
sfx(26.0, "boing_s"); sfx(26.2, "tickle"); sfx(26.82, "giggle_o")

# ===== E2 27.05-30.25 she floated over the rooftops... and kept knitting =====
stage(27.05, [(gma, GP, 0.0, "grin"), (bis, (GP[0] + 0.85, GP[1] - 0.35, 1.2), -0.5, "grin")])
sit(gma, 27.05); show(chair, 27.05)
gz = lambda t: 0 if t < 27.3 else 9.4 * eio(clamp01((t - 27.3) / 2.1)) + 0.25 * math.sin((t - 27.3) * 2.0) * clamp01((t - 27.3) / 0.5)
for f in frames(27.05, 30.25):
    t = tt(f); dkey(gma["root"], f, (GP[0] + 1.2 * eio(clamp01((t - 27.3) / 2.6)), GP[1] + 0.5 * eio(clamp01((t - 27.3) / 2.6)), GP[2] + gz(t)), (math.radians(5 * math.sin(2 * math.pi * 0.55 * t)), math.radians(3 * math.sin(t * 1.3)), 0))
knit(gma, 27.05, 30.25)
laughshake(gma, 27.05, 28.6, 0.6); talk(gma, 27.1, 28.3, 0.08, 1.4)
set_expr(gma, 28.6, "smile")
seq(gma, "head", [(27.05, 10, 0, 0), (28.6, 10, 0, 0), (29.0, 18, 0, 0), (29.6, 22, 0, -8), (30.25, 20, 0, 6)])
hopto(bis, 27.5, 27.95, (GP[0] + 0.85, GP[1] - 0.35, 1.2), (GP[0] + 1.6, GP[1] - 1.6, 0.24), -0.5, 0.6, -0.2)
seq(bis, "head", [(28.0, 0, 0, 0), (28.4, -35, 0, 0), (30.25, -45, 0, 0)])
seq(bis, "armL", [(28.0, 0, 0, 0), (28.3, -160, 0, -20), (28.6, -140, 0, -10), (28.9, -160, 0, -20), (30.25, -150, 0, -15)])
seq(bis, "armR", [(28.0, 0, 0, 0), (28.3, -160, 0, 20), (28.6, -140, 0, 10), (28.9, -160, 0, 20), (30.25, -150, 0, 15)])
sparkle("spkE2", 29.6, (GP[0] + 1.0, GP[1] - 0.6, GP[2] + 10.6), 0.7)
sfx(27.1, "giggle_o"); sfx(27.37, "rise"); sfx(28.49, "whoosh_s"); sfx(29.58, "knit"); sfx(29.7, "chime")

# ===== F1 30.25-31.85 then the giggles stopped (sky darkens, everyone looks) =====
OF = (29.0, 0.9, 0); BF = (30.4, 0.5, 0)
stage(30.25, [(ollie, OF, 0.1, "grin"), (bis, BF, -0.1, "grin"), (crowd[3], (27.2, 1.8, 2.4), 0.2, "grin"), (crowd[0], (32.4, 1.9, 3.2), -0.2, "grin")])
setl(30.25, *LIT); setl(31.2, *DARK)
laughshake(ollie, 30.25, 30.95, 0.5); laughshake(bis, 30.25, 30.95, 0.5)
for q, z0, sd in ((crowd[3], 2.4, 0.3), (crowd[0], 3.2, 1.1)):
    q0 = [s for s in [(crowd[3], (27.2, 1.8)), (crowd[0], (32.4, 1.9))] if s[0] is q][0][1]
    fly(q, 30.25, 31.85, lambda t, q0=q0, z0=z0: (q0[0], q0[1], z0 if t < 31.0 else z0 - 0.7 * eio(clamp01((t - 31.0) / 0.85))), 0.0, 4, sd)
    set_expr(q, 31.05, "worried"); dangle(q, 30.25, 31.85, 0.6, sd)
for q, d in ((ollie, 0.0), (bis, 0.06)):
    set_expr(q, 30.95 + d, "neutral"); set_expr(q, 31.36 + d, "worried")
    seq(q, "head", [(30.25, 0, 0, 0), (31.18 + d, 4, 0, 0), (31.3 + d, -6, 0, -55), (31.42 + d, -6, 0, -46), (31.85, -6, 0, -48)])
    turnto(q, 31.36 + d, 31.85, OF if q is ollie else BF, 0.1 if q is ollie else -0.1, -0.5)
    bkey(q, 31.25 + d); bkey(q, 31.34 + d, 0, 0.9); bkey(q, 31.45 + d, 0.05, 1.06); bkey(q, 31.6 + d, 0, 1.0)
sfx(31.0, "dark"); sfx(31.34, "thud"); sfx(31.4, "rumble_s")

# ===== F2 31.85-35.05 Doctor Frown rolled in on his giant Grump Machine (low angle) =====
GM = (40.5, -2.5, 0)
stage(31.85, [(doc, DOC_ON, -math.pi / 2, "angry")])
setl(31.85, *DARK)
gx = lambda t: 64.0 - (64.0 - GM[0]) * (0.0 if t < 31.85 else eout(clamp01((t - 31.85) / 2.5)))
for f in frames(31.85, 35.05):
    t = tt(f); dkey(grump, f, (gx(t), GM[1], 0.05 * abs(math.sin(t * 14)) * (t < 34.3)), (0, 0, 0), (1, 1, 1))
    k = 0 if t < 34.3 else math.exp(-5 * (t - 34.3)) * math.sin(11 * (t - 34.3))
    dkey(gb, f, (0, 0, 0), (0, math.radians(-5 * k), 0), (1, 1, 1))
seq(doc, "armL", [(31.85, -20, 0, 20), (33.3, -20, 0, 20), (33.6, -100, 0, 30), (34.45, -105, 0, 30), (35.05, -100, 0, 30)])
seq(doc, "armR", [(31.85, -60, 0, -10), (35.05, -60, 0, -10)])
seq(doc, "head", [(31.85, -8, 0, 0), (34.2, -8, 0, 0), (34.45, -14, 0, 18), (35.05, -14, 0, 14)])
set_expr(doc, 34.4, "smug")
for f in [F(30.0), F(34.29)]: GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4; GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
for f in frames(34.3, 34.9):
    t = tt(f); g = 4 + 8 * math.exp(-6 * (t - 34.3))
    GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = g; GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
sfx(31.9, "engine"); sfx(32.67, "rumble_s"); sfx(34.3, "brake"); sfx(34.46, "sting")

# ===== F3 35.05-39.80 "No more laughing! Everyone stays on the ground... forever!" =====
stage(35.05, [(doc, DOC_ON, -math.pi / 2, "angry")])
for f in frames(35.05, 39.8): dkey(grump, f, GM, (0, 0, 0), (1, 1, 1))
talk(doc, 35.25, 39.45, 0.11, 1.7)
seq(doc, "armR", [(35.05, -40, 0, -10), (35.7, -40, 0, -10), (35.86, -95, 0, -5), (36.4, -92, 0, -5), (36.6, -150, 0, -40), (37.7, -145, 0, -35), (38.0, -45, 0, -10), (38.14, -30, 0, -5), (38.7, -120, 0, 0), (38.83, -20, 0, 0), (39.8, -25, 0, 0)])
seq(doc, "armL", [(35.05, -30, 0, 10), (36.4, -30, 0, 10), (36.6, -150, 0, 40), (37.7, -145, 0, 35), (38.0, -40, 0, 10), (39.8, -40, 0, 10)])
seq(doc, "head", [(35.05, -10, 0, 0), (35.86, -4, 0, 0), (36.61, -14, 0, 10), (37.4, -14, 0, -10), (38.14, 12, 0, 0), (38.8, -6, 0, 0), (39.8, -10, 0, 0)])
bkey(doc, 35.7); bkey(doc, 35.86, 0, 1.04, 6); bkey(doc, 36.2, 0, 1.0, 3); bkey(doc, 38.7, 0, 1.0, 0); bkey(doc, 38.78, 0.1, 1.06, -4); bkey(doc, 38.88, -0.05, 0.9, 8); bkey(doc, 39.1, 0, 1.0, 3)
set_expr(doc, 38.83, "angry")
for f in frames(38.83, 39.8):
    t = tt(f); k = math.exp(-6 * (t - 38.83)) * math.sin(16 * (t - 38.83))
    dkey(gb, f, (0, 0, 0.06 * k), (math.radians(1.5 * k), 0, 0), (1, 1, 1)); dkey(funnel, f, None, (0, 0, (t - 38.83) * 5), (1 + 0.1 * k, 1 + 0.1 * k, 1))
sfx(35.86, "sting_s"); sfx(38.83, "clank"); sfx(38.85, "sting_big"); sfx(39.0, "vacuum_on")

# ===== G1 39.80-42.33 his machine sucked every giggle out of town =====
FUN_W = (GM[0] + 1.6, GM[1], 5.5 + 1.4)
spotsG = [(ollie, (31.6, 1.2, 0), -0.6, "grin"), (bis, (32.9, 0.8, 0), -0.6, "grin"), (KIDS[0], (29.6, 1.7, 1.6), -0.3, "grin"), (BIG, (35.0, 1.8, 0), -0.4, "grin"), (crowd[0], (33.5, -7.0, 0), -2.6, "grin"), (crowd[5], (31.0, -7.4, 0), -2.3, "grin")]
stage(39.8, spotsG)
for f in frames(39.8, 42.33): t = tt(f); dkey(grump, f, GM, (0, 0, 0), (1, 1, 1)); dkey(funnel, f, None, (0, 0, (t - 38.83) * 5), (1, 1, 1))
fly(KIDS[0], 39.8, 42.33, lambda t: (29.6, 1.7, 1.6 if t < 40.5 else 1.6 * (1 - eio(clamp01((t - 40.5) / 1.0)))), -0.3, 4, 0.7)
for i, (q, *_r) in enumerate(spotsG):
    laughshake(q, 39.8, 40.6 + 0.12 * i, 0.5)
    set_expr(q, 40.6 + 0.12 * i, "worried")
    seq(q, "head", [(39.8, 0, 0, 0), (40.5 + 0.1 * i, 0, 0, 0), (40.75 + 0.1 * i, -8, 0, 0), (42.33, -12, 0, 0)])
GS = [((31.6, 1.2, 2.6), 0), ((32.9, 0.8, 1.2), 1), ((29.6, 1.7, 3.2), 2), ((35.0, 1.8, 3.0), 3), ((33.5, -7.0, 2.6), 4), ((31.0, -7.4, 2.6), 5)]
gig_dense = []
for f in frames(39.8, 42.33):
    t = tt(f); dkey(gig, f, (0, 0, 0), None, (1, 1, 1))
    for k, (o, off, ph) in enumerate(GIGS):
        src = Vector(GS[k % 6][0]) + Vector((math.sin(k) * 0.6, math.cos(k) * 0.4, (k // 6) * 0.5))
        t0 = 40.45 + 0.06 * k; u = clamp01((t - t0) / 1.2)
        if t < t0: dkey(o, f, src, None, (0.001,) * 3); continue
        sw = 1.4 * math.sin(math.pi * u); p_ = src.lerp(Vector(FUN_W), ein(u) * 0.7 + u * 0.3) + Vector((sw * math.cos(k + 6 * u), sw * math.sin(k + 6 * u), 1.5 * math.sin(math.pi * u)))
        dkey(o, f, tuple(p_), (0, 0, 0), ((max(0.001, eback(clamp01((t - t0) / 0.2), 2) * (1 - u ** 4))),) * 3)
for k in range(6): sfx(40.45 + 0.36 * k, "pop_s")
sfx(40.45, "vacuum"); sfx(41.98, "slurp")

# ===== G2 42.33-45.00 even the ice cream truck came crashing down =====
stage(42.33, [(ollie, (30.2, -7.2, 0), face_dir(30.2, -7.2, 29.0, -3.4), "worried"), (bis, (31.0, -7.7, 0), face_dir(31.0, -7.7, 29.0, -3.4), "worried"), (ice, ICE_IN, 0.0, "worried")])
show(handcone, 42.33, False)
TZ = lambda t: 15.0 * (1 - ein(clamp01((t - 43.15) / 0.9)))
for f in frames(42.33, 45.0):
    t = tt(f)
    if t < 43.15: dkey(truck, f, OFF, (0, 0, 0), (1, 1, 1)); continue
    if t < 44.05: dkey(truck, f, (TRK_DOWN[0], TRK_DOWN[1], TZ(t)), (math.radians(6 * math.sin(t * 5)), math.radians(-8), math.radians(8 * (t - 43.15))), (1, 1, 1)); continue
    u = t - 44.05; k = math.exp(-5 * u) * math.cos(13 * u); hb = 0.6 * abs(math.sin(u * 7)) * math.exp(-6 * u)
    dkey(truck, f, (TRK_DOWN[0], TRK_DOWN[1], hb), (math.radians(2 * k), math.radians(-3 * k), math.radians(8)), (1 + 0.12 * k, 1 + 0.12 * k, 1 - 0.2 * k))
flail(ice, 43.15, 44.05, 1.0, 0.5, -150, 30, 4); set_expr(ice, 44.1, "O"); set_expr(ice, 44.6, "angry")
burst("dustG2", 44.06, (TRK_DOWN[0], TRK_DOWN[1] - 1.5, 0.3), 1.8, 14, [mat("dust", (0.85, 0.8, 0.72), rough=0.8), PINK, MINT], 0.6, 0.2)
burst("dustG2b", 44.08, (TRK_DOWN[0] - 2, TRK_DOWN[1] + 1.0, 0.3), 1.4, 10, [mat("dust", (0.85, 0.8, 0.72), rough=0.8)], 0.55, 0.2)
for q, d in ((ollie, 0.0), (bis, 0.04)):
    seq(q, "head", [(42.33, -20, 0, 0), (43.0, -30, 0, 0), (43.6, -10, 0, 0), (44.05, 0, 0, 0)])
    set_expr(q, 44.06 + d, "O"); hop(q, 44.08 + d, 0.5 if q is ollie else 0.7, 0.4)
    seq(q, "armL", [(42.33, 0, 0, 0), (44.0, 0, 0, 0), (44.15, -150, 0, -35), (45.0, -140, 0, -30)]); seq(q, "armR", [(42.33, 0, 0, 0), (44.0, 0, 0, 0), (44.15, -150, 0, 35), (45.0, -140, 0, 30)])
sfx(43.2, "whistle"); sfx(44.05, "crash"); sfx(44.1, "thud"); sfx(44.45, "boing_big")

# ===== H1 45.00-47.22 then Biscuit climbed up onto the machine... (Doctor doesn't notice) =====
B_H1 = [(38.6, -5.4, 0), (40.2, -4.35, 1.2), (41.3, -3.5, 3.6)]
stage(45.0, [(doc, DOC_ON, -math.pi / 2, "smug"), (bis, B_H1[0], -0.4, "smug")])
for f in frames(45.0, 47.22): t = tt(f); dkey(grump, f, GM, (0, 0, 0), (1, 1, 1)); dkey(funnel, f, None, (0, 0, (t - 38.83) * 5), (1, 1, 1))
seq(doc, "armL", [(45.0, -70, 0, 50), (47.22, -70, 0, 50)]); seq(doc, "armR", [(45.0, -70, 0, -50), (47.22, -70, 0, -50)])
seq(doc, "head", [(45.0, -12, 0, 0), (46.0, -12, 0, 8), (47.22, -12, 0, -6)])
hopto(bis, 45.55, 45.95, B_H1[0], B_H1[1], -0.4, 0.9, 0.3)
hopto(bis, 46.3, 46.8, B_H1[1], B_H1[2], 0.3, 1.5, 0.6)
sfx(45.6, "boing_s"); sfx(45.95, "clank"); sfx(46.35, "boing"); sfx(46.8, "clank")

# ===== H2 47.22-48.25 Biscuit: "Tickle time!" (heroic low angle on top of the machine) =====
stage(47.22, [(bis, B_H1[2], 0.25, "grin"), (doc, DOC_ON, -math.pi / 2, "smug")])
for f in frames(47.22, 48.25): t = tt(f); dkey(grump, f, GM, (0, 0, 0), (1, 1, 1)); dkey(funnel, f, None, (0, 0, (t - 38.83) * 5), (1, 1, 1))
talk(bis, 47.33, 48.0, 0.09, 1.9); tickle(bis, 47.25, 48.25, -110, 10)
hopto(bis, 47.72, 48.05, B_H1[2], B_H1[2], 0.25, 0.55)
seq(doc, "armL", [(47.22, -70, 0, 50)]); seq(doc, "armR", [(47.22, -70, 0, -50)])
sparkle("spkH2", 47.8, (B_H1[2][0] + 0.9, B_H1[2][1] - 0.3, 5.2), 0.7)
sfx(47.33, "squeak"); sfx(47.8, "boing_s"); sfx(47.85, "ding_big")

# ===== H3 48.25-50.85 he tickled Doctor Frown, right on his feet =====
DOCW = (GM[0] - 0.2, GM[1], 3.6)
B_F = (40.05, -3.15, 3.6)
stage(48.25, [(doc, DOC_ON, -math.pi / 2, "smug"), (bis, B_H1[2], 0.25, "smug")])
for f in frames(48.25, 50.85): t = tt(f); dkey(grump, f, GM, (0, 0, 0), (1, 1, 1)); dkey(funnel, f, None, (0, 0, (t - 38.83) * 5), (1, 1, 1))
walk(bis, 48.3, 49.2, B_H1[2], B_F, math.radians(70), 0.15, 22, False, 0.25, 0.05)
for f in frames(49.2, 49.5): u = eio((tt(f) - 49.2) / 0.3); dkey(bis["root"], f, B_F, (0, 0, math.radians(70 + 40 * u)))
tickle(bis, 49.5, 50.85, -70, 12)
seq(doc, "armL", [(48.25, -70, 0, 50), (50.4, -70, 0, 50), (50.6, -40, 0, 20), (50.85, -60, 0, 30)]); seq(doc, "armR", [(48.25, -70, 0, -50), (50.4, -70, 0, -50), (50.6, -40, 0, -20), (50.85, -60, 0, -30)])
seq(doc, "legR", [(48.25, 0, 0, 0), (50.45, 0, 0, 0), (50.56, -35, 0, 0), (50.7, -10, 0, 0), (50.85, -20, 0, 0)])
seq(doc, "head", [(48.25, -12, 0, 0), (50.4, -12, 0, 0), (50.55, 10, 0, 0), (50.85, 16, 0, 0)])
set_expr(doc, 50.5, "O")
bkey(doc, 50.42); bkey(doc, 50.52, 0.1, 1.08); bkey(doc, 50.68, 0, 0.95); bkey(doc, 50.85, 0, 1.0)
sfx(49.5, "tickle"); sfx(50.51, "boing_s"); sfx(50.55, "gasp")

# ===== I1 50.85-55.55 snorted... giggled... laughed his biggest laugh ever (close on the Doctor) =====
stage(50.85, [(doc, DOC_ON, -math.pi / 2, "O")])
for f in frames(50.85, 55.55): t = tt(f); dkey(grump, f, GM, (0, 0, 0), (1, 1, 1)); dkey(funnel, f, None, (0, 0, (t - 38.83) * 5), (1, 1, 1))
set_expr(doc, 51.6, "worried")
seq(doc, "head", [(50.85, 8, 0, 0), (51.6, 6, 0, 0), (51.7, -16, 0, 0), (51.85, 4, 0, 0), (52.6, 0, 0, 0)])
bkey(doc, 51.6); bkey(doc, 51.7, 0.06, 1.06, -6); bkey(doc, 51.85, 0, 0.97, 2); bkey(doc, 52.1, 0, 1.0)
set_expr(doc, 52.8, "smile"); laughshake(doc, 52.8, 53.75, 0.35, -3, 8); talk(doc, 52.85, 53.6, 0.08, 1.2)
seq(doc, "armL", [(50.85, -40, 0, 20), (52.7, -40, 0, 20), (52.9, -60, 0, 35), (53.75, -60, 0, 35)]); seq(doc, "armR", [(50.85, -40, 0, -20), (52.7, -40, 0, -20), (52.9, -60, 0, -35), (53.75, -60, 0, -35)])
laugh(doc, 53.85, 55.55, 1.4, True, "flail", 0.2)
sparkle("spkI1", 54.8, (DOCW[0] - 0.6, DOCW[1] - 0.8, 7.4), 0.8)
sfx(51.7, "snort"); sfx(52.8, "giggle"); sfx(53.88, "laugh_big"); sfx(55.0, "laugh_m")

# ===== I2 55.55-59.70 he floated up, machine and all... every giggle burst back out =====
spotsI = [(ollie, (32.2, -7.8, 0), face_dir(32.2, -7.8, 40.5, -2.5), "worried"), (bis, (33.4, -8.3, 0), face_dir(33.4, -8.3, 40.5, -2.5), "worried"),
          (KIDS[0], (30.7, -8.6, 0), face_dir(30.7, -8.6, 40.5, -2.5), "worried"), (BIG, (34.9, -9.4, 0), face_dir(34.9, -9.4, 40.5, -2.5), "worried"), (doc, DOC_ON, -math.pi / 2, "grin")]
stage(55.55, spotsI)
gz2 = lambda t: 0 if t < 55.8 else 7.5 * eio(clamp01((t - 55.8) / 2.8))
for f in frames(55.55, 59.7):
    t = tt(f); dkey(grump, f, (GM[0], GM[1], gz2(t) + 0.2 * math.sin((t - 55.8) * 2.4) * (t > 56.5)), (math.radians(3 * math.sin(t * 1.7)) * (t > 55.8), math.radians(4 * math.sin(t * 1.3)) * (t > 55.8), 0), (1, 1, 1))
    k = math.exp(-5 * max(0, t - 58.84)) * math.sin(14 * max(0, t - 58.84))
    dkey(funnel, f, None, (0, 0, (t - 38.83) * 5), (1 + 0.35 * k, 1 + 0.35 * k, 1 - 0.25 * k))
laugh(doc, 55.55, 59.7, 1.2, True, "flail", 0.6); dangle(doc, 55.9, 59.7, 0.8)
FUN_I = lambda t: Vector((GM[0] + 1.6, GM[1], gz2(t) + 7.0))
GD = [(30.7, -8.6, 2.0), (32.2, -7.8, 2.6), (33.4, -8.3, 1.2), (34.9, -9.4, 2.8), (26.0, 5.0, 4.0), (38.0, 5.0, 5.0)]
for f in frames(55.55, 59.7):
    t = tt(f); dkey(gig, f, (0, 0, 0), None, (1, 1, 1))
    for k, (o, off, ph) in enumerate(GIGS):
        t0 = 58.82 + 0.015 * k; u = clamp01((t - t0) / 0.85)
        if t < t0: dkey(o, f, tuple(FUN_I(t)), None, (0.001,) * 3); continue
        dst = Vector(GD[k % 6]) + Vector((math.sin(k * 2) * 1.0, math.cos(k) * 0.6, (k // 6) * 0.4))
        p_ = FUN_I(t).lerp(dst, eout(u)) + Vector((0, 0, 3.0 * math.sin(math.pi * u)))
        dkey(o, f, tuple(p_), (0, 0, t * 2), ((eback(clamp01((t - t0) / 0.2), 2) * (1 - 0.6 * clamp01((u - 0.85) / 0.15))),) * 3)
for i, (q, *_r) in enumerate(spotsI[:4]):
    seq(q, "head", [(55.55, -10, 0, 0), (56.0, -20, 0, 0), (57.0, -35, 0, 0), (58.8, -30, 0, 0), (59.3, -5, 0, 0)])
    set_expr(q, 56.1, "O"); set_expr(q, 59.25 + 0.05 * i, "grin")
    laughshake(q, 59.3 + 0.05 * i, 59.7, 0.7)
sparkle("spkI2", 58.86, tuple(FUN_I(58.86) + Vector((0, 0, 0.6))), 1.4)
setl(58.85, *DARK); setl(59.55, *LIT)
sfx(55.83, "rise"); sfx(56.4, "laugh_m"); sfx(57.14, "boing"); sfx(58.84, "pop_huge"); sfx(58.9, "bubbles"); sfx(59.3, "cheer")

# ===== I3 59.70-63.15 "Put me down! This is... actually fun!" =====
GMH = (GM[0], GM[1], 7.6)
stage(59.7, [(doc, DOC_ON, -math.pi / 2, "O")])
for f in frames(59.7, 63.15):
    t = tt(f); dkey(grump, f, (GMH[0] - 0.3 * (t - 59.7), GMH[1], GMH[2] + 0.4 * (t - 59.7) + 0.2 * math.sin((t - 55.8) * 2.4)), (math.radians(3 * math.sin(t * 1.7)), math.radians(4 * math.sin(t * 1.3)), 0), (1, 1, 1))
talk(doc, 59.82, 62.95, 0.1, 1.7)
flail(doc, 59.7, 61.0, 1.0, 0.1, -130, 30, 3.0); dangle(doc, 59.7, 63.15, 1.0, 0.2, 2.2)
set_expr(doc, 60.85, "neutral"); seq(doc, "head", [(59.7, 10, 0, 0), (60.9, 10, 0, 0), (61.2, -6, 0, 18), (61.9, -6, 0, -12), (62.5, -16, 0, 0), (63.15, -18, 0, 0)])
seq(doc, "armL", [(61.0, -40, 0, 20), (61.8, -40, 0, 20), (62.6, -40, 0, 20), (62.72, -175, 0, -30), (63.15, -168, 0, -25)])
seq(doc, "armR", [(61.0, -40, 0, -20), (62.6, -40, 0, -20), (62.72, -175, 0, 30), (63.15, -168, 0, 25)])
set_expr(doc, 62.62, "grin"); laughshake(doc, 62.68, 63.15, 0.9)
bkey(doc, 62.55); bkey(doc, 62.64, 0, 0.88); bkey(doc, 62.75, 0.1, 1.1); bkey(doc, 62.95, 0, 1.0)
sparkle("spkI3", 62.75, (GMH[0] - 0.8, GMH[1] - 0.8, GMH[2] + 6.6), 0.9)
sfx(60.52, "boing_s"); sfx(61.18, "boop"); sfx(62.68, "chime"); sfx(62.75, "laugh_m")

# ===== J1 63.15-66.25 the whole town laughed... and floated, all together =====
spotsJ = [(ollie, (29.6, -0.6, 1.0), 0.05), (bis, (31.1, -1.0, 1.8), -0.1), (gma, (33.4, 0.4, 4.2), -0.2), (ice, ICE_IN, 0.0), (KIDS[0], (27.4, 0.2, 2.2), 0.25), (KIDS[1], (32.0, 1.6, 5.6), -0.1),
          (BIG, (26.0, 1.5, 4.6), 0.3), (crowd[0], (34.4, 1.8, 2.0), -0.3), (crowd[2], (28.6, 2.6, 6.2), 0.15)]
stage(63.15, [(q, l, r, "grin") for q, l, r in spotsJ])
sit(gma, 63.15); show(chair, 63.15)
for f in frames(63.15, 66.25): t = tt(f); dkey(truck, f, (TRK_DOWN[0] + 7.5, 3.2, 2.0 + 1.2 * eio(clamp01((t - 64.8) / 1.5))), (math.radians(3 * math.sin(t)), math.radians(-6), math.radians(-10)), (1, 1, 1))
for i, (q, l, r) in enumerate(spotsJ):
    if q is ice:
        laugh(ice, 63.2, 66.25, 1.0, True, "flail", 1.0); continue
    rise = 1.4 + 0.3 * (i % 3)
    fly(q, 63.15, 66.25, lambda t, l=l, rise=rise: (l[0], l[1], l[2] + 0.15 * (t - 63.15) + rise * eio(clamp01((t - 64.7) / 1.4))), r, 8, i * 0.9)
    if q is gma:
        knit(gma, 63.15, 66.25); laughshake(gma, 63.2, 66.25, 0.6); set_expr(gma, 63.15, "grin"); talk(gma, 63.3, 66.0, 0.09, 1.4)
    else:
        laugh(q, 63.2 + 0.05 * i, 66.25, 1.0, i % 2 == 0, "flail", i * 0.8); dangle(q, 63.2, 66.25, 1.0, i * 0.5)
burst("bstJ1", 64.9, (30.5, -0.2, 5.0), 2.0, 18, GIG + [SPK], 0.9, 0.14)
sparkle("spkJ1", 65.4, (28.6, -0.8, 3.4), 1.0); sparkle("spkJ1b", 65.6, (32.6, -0.8, 4.6), 0.9)
for f in frames(63.15, 66.25):
    t = tt(f); dkey(gig, f, (0, 0, 0), None, (1, 1, 1))
    for k, (o, off, ph) in enumerate(GIGS[:18]):
        dkey(o, f, (30.5 + off[0] * 0.7 + 0.4 * math.sin(t + ph), off[1] * 0.4 + 0.3 * math.cos(t * 1.3 + ph), 1.5 + off[2] * 0.9 + 0.5 * (t - 63.15)), (0, 0, t + ph), (0.8,) * 3)
    for o, off, ph in GIGS[18:]: dkey(o, f, OFF, None, (0.001,) * 3)
sfx(63.3, "cheer"); sfx(64.16, "laugh_big"); sfx(64.9, "rise"); sfx(64.92, "pop_big"); sfx(65.4, "chime")

# ===== K1 66.25-69.82 Doctor Frown floated so high... he bumped the moon =====
MOONV = Vector(MOONP); CAMK = Vector((33.0, -6.0, 3.0))
HIT = MOONV + (Vector((40.5, -2.5, 12.0)) - MOONV).normalized() * 15.8
stage(66.25, [(doc, DOC_ON, -math.pi / 2, "grin")])
setl(66.25, *LIT)
def gmk(t):
    u = clamp01((t - 66.25) / (68.97 - 66.25)); a = Vector((40.5, -2.5, 12.0))
    if t < 68.97: return a.lerp(HIT, eio(u) * 0.35 + u * 0.65)
    v = t - 68.97; back = (a - HIT).normalized()
    return HIT + back * (4.0 * eout(clamp01(v / 0.6))) + Vector((0, 0, -1.5 * clamp01(v / 0.85) ** 2))
for f in frames(66.25, 69.82):
    t = tt(f); p_ = gmk(t); spin = 0 if t < 68.97 else math.radians(160) * eout(clamp01((t - 68.97) / 0.85))
    dkey(grump, f, tuple(p_), (math.radians(4 * math.sin(t * 1.7)), math.radians(4 * math.sin(t * 1.3)) + spin * 0.3, math.radians(90) + spin), (1, 1, 1))
    k = math.exp(-4 * max(0, t - 68.97)) * math.sin(10 * max(0, t - 68.97))
    dkey(moon, f, MOONP, (math.radians(4 * k), 0, math.radians(3 * k)), (1 + 0.04 * k, 1 + 0.04 * k, 1 - 0.04 * k))
laugh(doc, 66.25, 68.9, 1.0, True, "flail", 0.3)
set_expr(doc, 68.98, "O"); flail(doc, 68.98, 69.82, 1.0, 1.0, -150, 40, 4)
sparkle("spkK1", 68.97, tuple(HIT + (CAMK - HIT).normalized() * 2.0), 3.0)
sfx(66.3, "laugh_m"); sfx(67.2, "whoosh"); sfx(68.97, "bonk"); sfx(69.0, "boing_big")

# ===== K2 69.82-72.20 and the moon... started laughing =====
O_K = (29.7, -3.6, 2.0); B_K = (33.2, -3.4, 2.4)
stage(69.82, [(ollie, O_K, 0.15, "O"), (bis, B_K, -0.2, "O")])
for q, l, sd in ((ollie, O_K, 0.4), (bis, B_K, 1.3)):
    fly(q, 69.82, 72.2, lambda t, l=l: (l[0], l[1], l[2] + 0.1 * (t - 69.82)), (0.15 if q is ollie else -0.2), 3, sd); dangle(q, 69.82, 72.2, 0.5, sd)
    seq(q, "head", [(69.82, -28, 0, 0), (71.0, -30, 0, 0), (71.5, -24, 0, 0), (71.75, -10, 0, -110 if q is ollie else 110), (72.2, -10, 0, -100 if q is ollie else 100)])
vis(MF["sleep"], 71.05, False); vis(MF["laugh"], 71.05, True)
for f in frames(69.82, 72.2):
    t = tt(f); w = clamp01((t - 71.05) / 0.25); ph = 2 * math.pi * 3.2 * (t - 71.05)
    pre = 0.04 * math.sin(math.pi * clamp01((t - 70.85) / 0.2)) * (t < 71.05)
    dkey(moon, f, (MOONP[0], MOONP[1], MOONP[2] + 0.6 * w * abs(math.sin(ph))), (math.radians(3 * w * math.sin(ph)), 0, math.radians(5 * w * math.sin(ph * 0.5))), tuple(1.8 * v for v in (1 - pre + 0.03 * w * math.sin(ph), 1 - pre + 0.03 * w * math.sin(ph), 1 + pre - 0.04 * w * math.sin(ph))))
lm = [o for o in MF["laugh"] if o.name in ("moon_lm", "moon_lt", "moon_ltt")]
for f in frames(71.05, 72.2):
    t = tt(f); s = 1 + 0.35 * math.sin(2 * math.pi * 6 * (t - 71.05))
    for o in lm: o["dense"] = 1; dkey(o, f, None, None, (1, 1, s))
for q in (ollie, bis): set_expr(q, 71.75, "worried"); bkey(q, 71.7); bkey(q, 71.8, 0, 0.9); bkey(q, 71.95, 0, 1.03); bkey(q, 72.1, 0, 1.0)
sfx(70.34, "sting_s"); sfx(71.1, "moon_laugh"); sfx(71.75, "sting_big")
json.dump(sorted(EV, key=lambda e: e["t"]), open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])) if sys.argv[0].endswith(".py") else ".", "events.json"), "w"), indent=0)

# ---------- cameras: (start, end, keys[(t, loc, target)], lens) ----------
MT = tuple(MOONP)
SHOTS = {
    "A1": (0.0, 3.00, [(0, (30.6, -7.4, 2.6), (30.6, 1.0, 2.9)), (1.5, (30.9, -7.1, 2.7), (30.9, 1.0, 3.0)), (3.0, (31.2, -6.9, 2.9), (31.4, 1.0, 3.3))], 26),
    "A2": (3.00, 6.45, [(3.0, (24.6, -6.2, 1.8), (24.6, 1.0, 2.2)), (5.5, (24.7, -6.0, 1.8), (24.8, 1.0, 2.4)), (6.45, (24.8, -5.6, 1.7), (25.1, 1.0, 6.4))], 26),
    "A3": (6.45, 9.30, [(6.45, (16.4, -3.3, 0.4), (16.8, 1.3, 0.75)), (7.8, (18.5, -3.2, 0.38), (18.9, 1.3, 0.72)), (9.3, (20.6, -3.0, 0.36), (20.9, 1.3, 0.72))], 38),
    "B1": (9.30, 12.40, [(9.3, (22.4, -16.4, 2.4), (22.6, -9.8, 2.1)), (12.4, (22.7, -16.0, 2.3), (22.8, -9.8, 2.0))], 28),
    "B2": (12.40, 13.45, [(12.4, (23.6, -11.9, 1.25), (23.75, -9.85, 1.85)), (13.45, (23.65, -11.75, 1.2), (23.75, -9.85, 1.9))], 28),
    "C1": (13.45, 15.45, [(13.45, (24.6, -14.0, 3.1), (24.5, -8.2, 2.1)), (15.45, (24.5, -13.5, 3.0), (24.5, -8.2, 2.1))], 28),
    "C2": (15.45, 18.75, [(15.45, (24.4, -14.4, 2.2), (24.3, -8.4, 2.4)), (16.4, (24.4, -14.6, 2.5), (24.2, -8.4, 4.0)), (18.75, (24.6, -15.0, 2.9), (24.3, -8.6, 4.7))], 26),
    "C3": (18.75, 19.75, [(18.75, (32.0, -9.1, 0.55), (32.3, -6.4, 1.35)), (19.75, (32.05, -8.95, 0.55), (32.3, -6.4, 1.4))], 26),
    "D1": (19.75, 22.30, [(19.75, (34.3, -11.6, 2.5), (34.9, -5.4, 2.1)), (22.3, (34.6, -10.9, 2.5), (35.2, -5.6, 2.3))], 28),
    "D2": (22.30, 25.42, [(22.3, (32.4, -15.2, 2.0), (34.2, -4.5, 2.6)), (24.1, (32.3, -15.5, 2.0), (34.4, -4.5, 3.2)), (25.42, (32.2, -15.9, 2.0), (35.8, -4.5, 6.8))], 30),
    "E1": (25.42, 27.05, [(25.42, (34.8, 0.4, 2.7), (34.8, 3.8, 1.75)), (27.05, (34.85, 0.7, 2.65), (34.8, 3.8, 1.8))], 22),
    "E2": (27.05, 30.25, [(27.05, (33.6, -4.6, 2.2), (34.8, 3.6, 2.4)), (28.0, (33.6, -4.6, 3.4), (35.0, 3.8, 5.6)), (30.25, (34.0, -2.4, 8.0), (35.6, 4.3, 10.4))], 26),
    "F1": (30.25, 31.85, [(30.25, (29.7, -5.0, 2.2), (29.7, 1.0, 2.2)), (31.85, (29.8, -4.6, 2.1), (29.9, 1.0, 2.1))], 26),
    "F2": (31.85, 35.05, [(31.85, (33.4, -1.2, 0.5), (43.0, -2.6, 3.6)), (33.4, (33.6, -1.0, 0.5), (41.8, -2.6, 3.8)), (35.05, (33.8, -0.9, 0.55), (40.6, -2.6, 4.2))], 24),
    "F3": (35.05, 39.80, [(35.05, (35.0, -3.4, 4.3), (40.3, -2.5, 5.7)), (37.4, (35.2, -3.2, 4.3), (40.3, -2.5, 5.7)), (39.8, (34.9, -3.4, 4.2), (40.3, -2.5, 6.0))], 26),
    "G1": (39.80, 42.33, [(39.8, (30.6, -16.5, 6.0), (36.2, -2.0, 3.6)), (42.33, (31.4, -16.0, 6.3), (37.5, -2.0, 4.0))], 22),
    "G2": (42.33, 45.00, [(42.33, (25.2, -13.4, 2.0), (29.4, -3.6, 5.0)), (43.6, (25.3, -13.2, 1.9), (29.4, -3.6, 3.6)), (45.0, (25.4, -12.8, 2.0), (29.2, -3.6, 2.6))], 24),
    "H1": (45.00, 47.22, [(45.0, (39.6, -13.2, 2.8), (40.3, -2.5, 3.2)), (47.22, (39.9, -12.6, 3.1), (40.5, -2.5, 3.6))], 26),
    "H2": (47.22, 48.25, [(47.22, (41.6, -6.6, 3.2), (41.3, -3.5, 4.45)), (48.25, (41.65, -6.45, 3.15), (41.3, -3.5, 4.5))], 28),
    "H3": (48.25, 50.85, [(48.25, (37.2, -6.8, 5.2), (40.4, -2.8, 5.0)), (50.85, (37.5, -6.4, 5.1), (40.3, -2.7, 5.2))], 28),
    "I1": (50.85, 55.55, [(50.85, (37.3, -3.0, 6.3), (40.3, -2.5, 6.15)), (53.8, (37.6, -2.9, 6.25), (40.3, -2.5, 6.2)), (55.55, (37.4, -3.1, 6.3), (40.3, -2.5, 6.3))], 32),
    "I2": (55.55, 59.70, [(55.55, (32.6, -15.0, 2.4), (38.6, -3.5, 5.0)), (57.5, (32.5, -15.3, 2.6), (38.6, -3.5, 8.0)), (59.7, (32.4, -15.6, 2.8), (37.6, -4.0, 8.0))], 22),
    "I3": (59.70, 63.15, [(59.7, (35.3, -5.0, 13.0), (40.0, -2.5, 13.6)), (63.15, (34.9, -5.2, 14.2), (39.0, -2.5, 15.0))], 28),
    "J1": (63.15, 66.25, [(63.15, (32.0, -9.8, 1.8), (30.6, 0.0, 5.0)), (66.25, (32.1, -10.2, 1.9), (30.6, 0.0, 6.4))], 22),
    "K1": (66.25, 69.82, [(66.25, (34.5, 4.0, 9.0), (40.0, -8.0, 14.0)), (67.6, (35.0, 0.0, 12.0), (38.0, -40.0, 28.0)), (69.82, (35.0, -4.0, 14.0), (34.0, -80.0, 42.0))], 34),
    "K2": (69.82, DUR, [(69.82, (31.4, 1.5, 1.2), (31.6, -60.0, 40.0)), (DUR, (31.4, 1.9, 1.15), (31.7, -60.0, 38.5))], 28),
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
    if isinstance(own, bpy.types.Object) and own.get("cyc"): continue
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
NOHIDE = ("cloud", "hill", "ground", "sun", "fill", "rim", "moon")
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

open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])) if sys.argv[0].endswith(".py") else ".", "shots_list.py"), "w").write("SH = " + repr([(k, v[0], v[1]) for k, v in SHOTS.items()]) + "\n")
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
