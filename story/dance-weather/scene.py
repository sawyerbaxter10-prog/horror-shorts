"""Sunny glossy blocky summer town with a town square (bubble-gum episode). Global timeline: frame = round(t*30)+1."""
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
# ================= EPISODE: IN THIS TOWN, THE BEST DANCER CONTROLS THE WEATHER =================
import json
DUR = 71.52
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
ORNG = mat("leoS", (1.0, 0.42, 0.05)); GRNP = mat("leoP", (0.1, 0.55, 0.3)); BLOND = mat("blond", (1.0, 0.8, 0.25))
RED = mat("red", (0.9, 0.08, 0.1)); WHT = mat("wht", (0.97, 0.97, 0.95)); BLK = mat("blkc", (0.04, 0.04, 0.05))
YEL = mat("yel", (1.0, 0.85, 0.1)); NAVY = mat("navy", (0.12, 0.1, 0.35)); PLUM = mat("plum", (0.42, 0.12, 0.5))
GRAYH = mat("grayh", (0.86, 0.86, 0.9)); PALE = mat("pale", (1.0, 0.86, 0.75)); SKIN2 = mat("skin2", (0.68, 0.45, 0.3)); SKIN3 = mat("skin3", (0.42, 0.26, 0.16))
BROWNH = mat("brownh", (0.35, 0.18, 0.06)); BLKH = mat("blkh", (0.05, 0.04, 0.03)); GINGER = mat("ginger", (0.95, 0.45, 0.1))
PUFFW = mat("puffW", (0.98, 0.99, 1.0), rough=0.3, emit=0.25, ecol=(0.9, 0.95, 1.0)); PINKC = mat("cheek", (1.0, 0.45, 0.6), emit=0.2)
PUFFB = mat("puffB", (0.35, 0.7, 1.0)); STORM = mat("storm", (0.32, 0.34, 0.42), rough=0.7); STORM2 = mat("storm2", (0.24, 0.25, 0.32), rough=0.7)
GOLD = mat("gold2", (1.0, 0.75, 0.12), rough=0.18, emit=0.2); DROP = mat("drop", (0.6, 0.85, 1.0), rough=0.05, emit=0.6)
CAKE = mat("cake", (0.85, 0.55, 0.22), rough=0.45); CAKE2 = mat("cake2", (0.62, 0.36, 0.12), rough=0.45); BUTTER = mat("butter", (1.0, 0.92, 0.45), emit=0.15)
MAILB = mat("mailB", (0.2, 0.35, 0.75)); SPK = mat("spark", (1, 0.9, 0.3), emit=8)

# ---------- cast ----------
leo = char("leo", ORNG, GRNP, C["skin"], shoe=RED); face(leo, "smile"); hair(leo, BLOND, "short")
for k, (x, rz) in enumerate([(-0.28, 25), (-0.1, 8), (0.1, -8), (0.28, -25)]):
    box(f"leo_spike{k}", (x, -0.05, 0.92), (0.2, 0.5, 0.32), BLOND, leo["head"], rot=(math.radians(-15), math.radians(rz), 0))
for sx in (-0.17, 0.17): box(f"leo_sg{sx}", (sx, -0.3, 0.8), (0.26, 0.06, 0.15), BLK, leo["head"])
box("leo_sgb", (0, -0.31, 0.83), (0.2, 0.05, 0.04), BLK, leo["head"])
for k, (x, z, r) in enumerate([(0.08, 1.75, -30), (-0.06, 1.5, 30), (0.08, 1.25, -30)]):
    box(f"leo_bolt{k}", (x, -0.27, z), (0.12, 0.04, 0.34), YEL, leo["body"], rot=(0, math.radians(r), 0))
box("leo_hood", (0, 0.3, 1.98), (0.9, 0.2, 0.28), ORNG, leo["body"])
for side in ("L", "R"): box(f"leo_cuff{side}", (0, 0, -0.85), (0.47, 0.51, 0.12), YEL, leo["arm" + side])

# Puff: a tiny cloud with a face and stubby blue arms (same face/talk/blink rig)
def puff_rig():
    root = empty("puff", OFF); body = empty("puff_body", (0, 0, 0), root); head = empty("puff_headp", (0, 0, 0), body)
    p = dict(root=root, body=body, head=head, name="puff", sc=1.0)
    ball("puff_main", (0, 0, 0.4), 0.55, PUFFW, head, sub=3, scale=(1.2, 0.66, 0.9))
    for k, (x, y, z, r) in enumerate([(-0.55, 0.05, 0.3, 0.36), (0.55, 0.05, 0.3, 0.36), (-0.25, 0.08, 0.82, 0.34), (0.22, 0.1, 0.86, 0.38), (0, 0.2, 0.55, 0.5), (-0.78, 0.1, 0.12, 0.24), (0.8, 0.1, 0.14, 0.24)]):
        ball(f"puff_b{k}", (x, y, z), r, PUFFW, head, sub=2)
    for sx in (-0.32, 0.32): ball(f"puff_ch{sx}", (sx, -0.3, 0.28), 0.09, PINKC, head, sub=2, scale=(1, 0.3, 0.7))
    for side, sx in (("L", -0.62), ("R", 0.62)):
        ap = empty(f"puff_arm{side}", (sx, -0.05, 0.25), body)
        cyl(f"puff_armm{side}", (0, 0, -0.16), 0.07, 0.32, PUFFB, ap, n=8); ball(f"puff_hand{side}", (0, 0, -0.34), 0.12, PUFFB, ap, sub=2)
        p["arm" + side] = ap; p["hand" + side] = empty(f"puff_hnd{side}", (0, 0, -0.36), ap)
    for side in ("L", "R"): p["leg" + side] = empty(f"puff_leg{side}", (0, 0, 0), body)
    return p
puff = puff_rig(); face(puff, "grin", big=1.35)

baron = char("baron", NAVY, BLK, PALE, shoe=BLK, scale=1.14); face(baron, "smug"); hair(baron, GRAYH)
cyl("baron_brim", (0, 0, 0.8), 0.56, 0.06, BLK, baron["head"], n=20); cyl("baron_hat", (0, 0, 1.22), 0.36, 0.8, BLK, baron["head"], n=20)
cyl("baron_band", (0, 0, 0.92), 0.37, 0.14, PLUM, baron["head"], n=20)
for sx, r in ((-0.15, 20), (0.15, -20)): box(f"baron_mus{sx}", (sx, -0.375, 0.29), (0.22, 0.04, 0.07), GRAYH, baron["head"], rot=(0, math.radians(r), 0))
for sx in (-0.27, 0.27): ball(f"baron_curl{sx}", (sx, -0.375, 0.35), 0.05, GRAYH, baron["head"], sub=1)
for dx, dz, ww, hh in ((0, 0.11, 0.24, 0.03), (0, -0.11, 0.24, 0.03), (-0.11, 0, 0.03, 0.22), (0.11, 0, 0.03, 0.22)):
    box(f"baron_mono{dx}{dz}", (0.16 + dx, -0.385, 0.44 + dz), (ww, 0.02, hh), C["gold"], baron["head"])
box("baron_coat", (0, 0.02, 1.0), (1.08, 0.58, 0.5), NAVY, baron["body"]); box("baron_vest", (0, -0.27, 1.55), (0.42, 0.04, 0.9), PLUM, baron["body"])
for z in (1.3, 1.55, 1.8): ball(f"baron_btn{z}", (0, -0.3, z), 0.05, C["gold"], baron["body"], sub=1)
box("baron_tie", (0, -0.29, 1.93), (0.3, 0.04, 0.14), RED, baron["body"])

mail = char("mail", MAILB, mat("mailP", (0.15, 0.2, 0.45)), SKIN2); face(mail, "smile"); hair(mail, BLKH)
box("mail_cap", (0, 0.0, 0.84), (0.8, 0.76, 0.16), MAILB, mail["head"]); box("mail_capb", (0, -0.5, 0.78), (0.6, 0.32, 0.05), BLK, mail["head"])
box("mail_bag", (0.55, -0.05, 1.2), (0.35, 0.6, 0.55), mat("bag", (0.55, 0.35, 0.15)), mail["body"]); box("mail_strap", (0, -0.27, 1.6), (0.12, 0.04, 1.0), mat("bag", (0.55, 0.35, 0.15)), mail["body"], rot=(0, math.radians(40), 0))
for k, x in enumerate((0.55,)): box(f"mail_env{k}", (x, -0.15, 1.5), (0.3, 0.02, 0.2), WHT, mail["body"])

CR_S = [(0.95, 0.25, 0.55), (0.98, 0.85, 0.2), (0.55, 0.3, 0.9), (0.2, 0.8, 0.5), (0.95, 0.5, 0.15), (0.3, 0.45, 0.95), (0.9, 0.2, 0.25), (0.2, 0.7, 0.95)]
HAIRS = [BROWNH, BLOND, BLKH, GINGER]; SKINS = [C["skin"], SKIN2, SKIN3, PALE]
crowd = []
for i, sc in enumerate(CR_S):
    kind = "gpa" if i in (1, 5) else ("kid" if i in (2, 4, 7) else "adult")
    if kind == "kid":
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat(f"crP{i}", (0.2, 0.25, 0.6)), SKINS[i % 4], shoe=mat(f"crS{i}", sc), scale=0.66, hs=1.2); face(q, "grin", big=1.2); hair(q, HAIRS[i % 4], "tuft")
    elif kind == "gpa":
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat("gpaP", (0.4, 0.33, 0.25)), SKINS[(i + 1) % 4], scale=0.95); face(q, "smile")
        box(f"cr{i}_bald", (0, 0.03, 0.74), (0.76, 0.72, 0.06), GRAYH, q["head"]); box(f"cr{i}_side", (0, 0.32, 0.5), (0.8, 0.12, 0.3), GRAYH, q["head"])
        box(f"cr{i}_mus", (0, -0.375, 0.29), (0.34, 0.04, 0.08), GRAYH, q["head"])
        for sx in (-0.16, 0.16):
            for dx, dz, ww, hh in ((0, 0.11, 0.24, 0.03), (0, -0.11, 0.24, 0.03), (-0.11, 0, 0.03, 0.22), (0.11, 0, 0.03, 0.22)):
                box(f"cr{i}_gl{sx}{dx}{dz}", (sx + dx, -0.38, 0.45 + dz), (ww, 0.02, hh), BLK, q["head"])
        box(f"cr{i}_bow", (0, -0.27, 1.95), (0.3, 0.04, 0.12), RED, q["body"])
    else:
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat(f"crP{i}", (0.15 + 0.1 * (i % 3), 0.15, 0.3)), SKINS[i % 4]); face(q, "smile"); hair(q, HAIRS[i % 4], "fringe" if i % 2 else "short")
    q["kind"] = kind; crowd.append(q)
KIDS = [q for q in crowd if q["kind"] == "kid"]; GPAS = [q for q in crowd if q["kind"] == "gpa"]

# ---------- helpers ----------
def text3d(name, body, loc, size, m, rot=(90, 0, 0), parent=None, extrude=0.03):
    bpy.ops.object.text_add(location=loc); tx = bpy.context.active_object; tx.name = name
    tx.data.body = body; tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"; tx.data.size = size; tx.data.extrude = extrude
    tx.rotation_euler = R(*rot); tx.data.materials.append(m)
    if parent: tx.parent = parent; tx.location = loc
    return tx

def cone(name, loc, r, h, mats, parent=None, n=12, base=0.0):
    """umbrella-like cone: ring at z=base, apex at z=h; faces alternate between mats"""
    V = [(0, 0, h)] + [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), base) for i in range(n)]
    Fc = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]; fm = [i % len(mats) for i in range(n)]
    o = mesh_from(name, V, Fc, mats, fm)
    sol = o.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.03
    bpy.context.view_layer.objects.active = o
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

def arc_into(V, Fc, c, R0, rt, n=40, m=8, fm=None, mi=0):
    """half torus in the xz plane (rainbow band)"""
    k = len(V)
    for i in range(n + 1):
        a = math.pi * i / n; ca, sa = math.cos(a), math.sin(a)
        for j in range(m):
            b = 2 * math.pi * j / m; rr = R0 + rt * math.cos(b)
            V.append((c[0] + rr * ca, c[1] + rt * math.sin(b), c[2] + rr * sa))
    for i in range(n):
        for j in range(m):
            j2 = (j + 1) % m; Fc.append((k + i * m + j, k + i * m + j2, k + (i + 1) * m + j2, k + (i + 1) * m + j))
    if fm is not None: fm += [mi] * (n * m)

def cycle(o, t0, period, path, idx, v0, v1):
    """linear repeating channel (Cycles modifier) -- tail skips objects marked cyc"""
    o["cyc"] = 1
    for f, v in ((1 + t0 * FPS, v0), (1 + (t0 + period) * FPS, v1)):
        getattr(o, path)[idx] = v; o.keyframe_insert(path, index=idx, frame=f)
    fc = fc_of(o, path, idx)
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    fc.modifiers.new("CYCLES")

def umbrella(name, mats, parent=None, loc=(0, 0, 0), r=0.75):
    """pivot at the handle; canopy child (scale z -> negative = inside out)"""
    e = empty(name, loc, parent)
    cyl(name + "_sh", (0, 0, 0.55), 0.025, 1.1, BLK, e, n=6)
    box(name + "_hd", (0.06, 0, 0.02), (0.14, 0.05, 0.05), BLK, e)
    can = empty(name + "_can", (0, 0, 1.0), e); cone(name + "_cone", (0, 0, 0), r, 0.38, mats, can, n=10)
    ball(name + "_tip", (0, 0, 0.42), 0.05, BLK, can, sub=1)
    return e, can

# ---------- sparkles / bursts ----------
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

# ---------- set: dance plaza, stage, umbrella shop ----------
PZ = (32.0, -15.0); STG = (32.0, -22.0); SZ = 0.7; SFRONT = STG[1] + 4.2
cyl("plaza", (PZ[0], PZ[1], 0.03), 13.0, 0.06, mat("plazaT", (0.95, 0.78, 0.55), rough=0.5), n=48)
cyl("plaza_ring", (PZ[0], PZ[1], 0.035), 9.5, 0.07, mat("plazaR", (0.98, 0.9, 0.75), rough=0.5), n=48)
cyl("plaza_in", (PZ[0], PZ[1], 0.04), 6.0, 0.08, mat("plazaI", (0.95, 0.55, 0.45), rough=0.5), n=40)
# stage: round glossy platform with light tiles, back wall, truss, bulbs, disco ball
cyl("stage", (STG[0], STG[1], SZ / 2), 4.4, SZ, mat("stageS", (0.55, 0.2, 0.85), rough=0.3), n=40)
cyl("stage_top", (STG[0], STG[1], SZ + 0.02), 4.1, 0.05, mat("stageT", (0.98, 0.95, 1.0), rough=0.25), n=40)
TILE = [mat("tl1", (1, 0.3, 0.55), emit=0.5), mat("tl2", (0.3, 0.8, 1.0), emit=0.5), mat("tl3", (1, 0.85, 0.2), emit=0.5), mat("tl4", (0.4, 0.95, 0.45), emit=0.5)]
V = []; Fc = []; fm = []
for ix in range(-3, 4):
    for iy in range(-3, 4):
        x, y = ix * 1.05, iy * 1.05
        if x * x + y * y < 3.5 ** 2: cube_into(V, Fc, (STG[0] + x, STG[1] + y, SZ + 0.06), (0.95, 0.95, 0.04), fm, (ix + iy) % 4)
mesh_from("stage_tiles", V, Fc, TILE, fm)
for k in range(3): box(f"stage_step{k}", (STG[0], SFRONT + 0.3 + k * 0.45, SZ * (3 - k) / 3 / 2), (3.0, 0.5, SZ * (3 - k) / 3), mat("stepS", (0.98, 0.95, 1.0)))
box("stage_wall", (STG[0], STG[1] - 4.3, 3.2), (11.0, 0.5, 6.4), mat("stageW", (0.2, 0.35, 0.95), rough=0.3))
text3d("stage_title", "DANCE-OFF", (STG[0], STG[1] - 4.0, 5.4), 1.25, GOLD, rot=(90, 0, 180), extrude=0.08)
ball("stage_sun", (STG[0] - 3.6, STG[1] - 4.0, 3.2), 0.9, mat("emSun", (1, 0.8, 0.1), emit=1.2), sub=2, scale=(1, 0.3, 1))
for k in range(8):
    a = 2 * math.pi * k / 8; box(f"stage_ray{k}", (STG[0] - 3.6 + 1.3 * math.cos(a), STG[1] - 4.02, 3.2 + 1.3 * math.sin(a)), (0.45, 0.08, 0.18), mat("emSun", (1, 0.8, 0.1), emit=1.2), rot=(0, -a, 0))
for k, (x, z, r) in enumerate([(3.2, 3.1, 0.75), (3.9, 3.3, 0.6), (2.6, 3.3, 0.55)]): ball(f"stage_cl{k}", (STG[0] + x, STG[1] - 4.0, z), r, WHT, sub=2, scale=(1, 0.35, 0.8))
for sx in (-5.2, 5.2):
    box(f"truss{sx}", (STG[0] + sx, STG[1] - 3.6, 3.9), (0.35, 0.35, 7.8), C["silver"])
    box(f"spk{sx}", (STG[0] + sx * 0.92, STG[1] - 2.6, 1.3), (1.3, 1.1, 2.6), BLK)
    for z in (0.75, 1.75): cyl(f"spkc{sx}{z}", (STG[0] + sx * 0.92, STG[1] - 2.03, z), 0.38, 0.06, mat("cone", (0.3, 0.3, 0.32)), rot=(math.pi / 2, 0, 0), n=16)
box("truss_top", (STG[0], STG[1] - 3.6, 7.8), (10.8, 0.35, 0.35), C["silver"])
BULB = [mat("bl1", (1, 0.9, 0.5), emit=3), mat("bl2", (1, 0.4, 0.6), emit=3), mat("bl3", (0.4, 0.8, 1.0), emit=3)]
for k in range(19): ball(f"bulb{k}", (STG[0] - 5.0 + k * 10.0 / 18, STG[1] - 3.35, 7.55), 0.13, BULB[k % 3], sub=1)
disco = empty("disco", (STG[0], STG[1] - 1.5, 7.0)); ball("disco_b", (0, 0, 0), 0.5, mat("mirror", (0.9, 0.92, 1.0), rough=0.05), disco, sub=1)
cyl("disco_s", (STG[0], STG[1] - 1.5, 7.55), 0.02, 0.7, BLK, n=6)
osc(disco, "rotation_euler", 2, 2.5, 6.0)
PED = (STG[0] + 2.9, STG[1] + 2.0, SZ)
cyl("ped", (PED[0], PED[1], PED[2] + 0.6), 0.38, 1.2, mat("pedW", (0.98, 0.97, 0.95)), n=16); cyl("ped_cap", (PED[0], PED[1], PED[2] + 1.22), 0.5, 0.08, GOLD, n=16)
REMZ = PED[2] + 1.26
def remote_rig(name, parent=None, loc=(0, 0, 0)):
    e = empty(name, loc, parent)
    box(name + "_b", (0, 0, 0.55), (0.55, 0.3, 1.1), GOLD, e)
    box(name + "_scr", (0, 0.16, 0.75), (0.4, 0.02, 0.3), mat("scr", (0.1, 0.2, 0.5), emit=0.6), e)
    ball(name + "_sun", (-0.08, 0.175, 0.78), 0.07, mat("emSun", (1, 0.8, 0.1), emit=1.2), e, sub=1, scale=(1, 0.3, 1))
    ball(name + "_cld", (0.08, 0.175, 0.72), 0.07, WHT, e, sub=1, scale=(1.3, 0.3, 0.8))
    btn = empty(name + "_btnp", (0, 0.16, 0.33), e); ball(name + "_btn", (0, 0, 0), 0.14, mat("btnR", (1, 0.08, 0.1), rough=0.15, emit=0.3), btn, sub=2, scale=(1, 0.55, 1))
    cyl(name + "_ant", (0.18, 0, 1.3), 0.025, 0.4, BLK, e, n=6); ball(name + "_antb", (0.18, 0, 1.52), 0.06, RED, e, sub=1)
    return e, btn
remote, rbtn = remote_rig("remote", None, (PED[0], PED[1], REMZ))
remoteH, rbtnH = remote_rig("remoteH", leo["handR"], (0, 0, 0)); remoteH.rotation_euler = R(90, 0, 0); remoteH.scale = (0.001,) * 3; remoteH.location = (0, 0.16, -0.05)
# bunting from the truss to the lamp posts
BUNT = [mat("bu%d" % i, c) for i, c in enumerate([(0.95, 0.15, 0.15), (1.0, 0.8, 0.1), (0.15, 0.5, 0.95), (0.2, 0.8, 0.3), (0.9, 0.3, 0.8)])]
V = []; Fc = []; fm = []
for (ax, ay, az), (bx, by, bz) in [((STG[0] - 5.2, STG[1] - 3.6, 7.6), (21.0, -9.0, 4.4)), ((STG[0] + 5.2, STG[1] - 3.6, 7.6), (43.0, -9.0, 4.4)), ((21.0, -9.0, 4.4), (43.0, -9.0, 4.4))]:
    n = 16
    for i in range(n):
        u = (i + 0.5) / n; x = ax + (bx - ax) * u; y = ay + (by - ay) * u; z = az + (bz - az) * u - 1.4 * math.sin(math.pi * u)
        k = len(V); V += [(x - 0.25, y, z), (x + 0.25, y, z), (x, y, z - 0.5)]; Fc.append((k, k + 1, k + 2)); fm.append(i % 5)
bo = mesh_from("bunting", V, Fc, BUNT, fm); sol = bo.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.03
for x in (21.0, 43.0): lamppost(f"lpz{x}", x, -9.0)
# umbrella shop (east side, front faces -x toward the plaza)
SHOP = (46.5, -15.0); SFX = SHOP[0] - 3.0
box("shop", (SHOP[0], SHOP[1], 2.9), (6.0, 8.0, 5.8), mat("shopW", (0.55, 0.6, 0.7), rough=0.4))
box("shop_roof", (SHOP[0], SHOP[1], 6.0), (6.6, 8.6, 0.45), mat("shopR", (0.25, 0.2, 0.45)))
box("shop_door", (SFX + 0.02, SHOP[1], 1.3), (0.1, 1.6, 2.6), mat("shopD", (0.25, 0.15, 0.4)))
shop_door = empty("shop_doorp", (SFX - 0.1, SHOP[1] - 0.8, 0)); box("shop_doorL", (0, 0.8, 1.3), (0.08, 1.6, 2.6), mat("shopDL", (0.42, 0.25, 0.6)), shop_door)
ball("shop_knob", (SFX - 0.15, SHOP[1] + 0.5, 1.3), 0.07, C["gold"], sub=1)
for sy in (-2.6, 2.6):
    box(f"shop_win{sy}", (SFX - 0.03, SHOP[1] + sy, 2.0), (0.08, 2.0, 2.0), C["win"]); box(f"shop_winf{sy}", (SFX - 0.02, SHOP[1] + sy, 2.0), (0.06, 2.2, 2.2), WHT)
AWN = [mat("awn1", (0.4, 0.2, 0.6)), mat("awn2", (0.95, 0.95, 0.98))]
V = []; Fc = []; fm = []
for i in range(10):
    y0 = SHOP[1] - 4.0 + i * 0.8; k = len(V)
    V += [(SFX, y0, 4.0), (SFX, y0 + 0.8, 4.0), (SFX - 1.4, y0 + 0.8, 3.3), (SFX - 1.4, y0, 3.3)]; Fc.append((k, k + 1, k + 2, k + 3)); fm.append(i % 2)
aw = mesh_from("awning", V, Fc, AWN, fm); sol = aw.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.06
text3d("shop_sign", "DRIZZLE'S UMBRELLAS", (SFX - 0.1, SHOP[1], 4.85), 0.62, mat("signT", (0.85, 0.9, 1.0), emit=0.6), rot=(90, 0, -90), extrude=0.05)
for k, sy in enumerate((-2.6, 2.6)):
    for j, dz in enumerate((0, 0.5)):
        u, c_ = umbrella(f"winU{k}{j}", [mat("u%d" % ((k + j) % 4), [(0.4, 0.2, 0.6), (0.2, 0.3, 0.8), (0.3, 0.3, 0.35), (0.55, 0.15, 0.4)][(k + j) % 4]), WHT], None, (SFX - 0.4, SHOP[1] + sy + (j - 0.5) * 0.9, 1.0 + dz), 0.5)
bigU, bigUc = umbrella("bigU", [PLUM, WHT], None, (SHOP[0], SHOP[1], 6.2), 2.2); bigU.scale = (1.3, 1.3, 1.3)
# clothesline with socks (west of the plaza)
CL = (25.0, -21.5)
for dy in (0, 5.0): cyl(f"clp{dy}", (CL[0], CL[1] + dy, 1.3), 0.07, 2.6, C["wood"], n=8)
cyl("clrope", (CL[0], CL[1] + 2.5, 2.45), 0.015, 5.0, WHT, rot=(math.pi / 2, 0, 0), n=6)
SOCKM = [mat("sk%d" % i, c) for i, c in enumerate([(1, 0.3, 0.5), (0.3, 0.8, 1.0), (1, 0.85, 0.2), (0.5, 0.9, 0.4), (0.8, 0.4, 1.0), (1, 1, 1)])]
def sock_into(V, Fc, fm, c, rz, mi, s=1.0):
    M = Euler((0, 0, rz)).to_matrix()
    for off, size in (((0, 0, 0), (0.18, 0.12, 0.5)), ((0, -0.12, -0.2), (0.18, 0.3, 0.14))):
        k = len(V); sx, sy, sz = [q * s / 2 for q in size]
        for dx, dy, dz in ((-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)):
            p = M @ Vector((off[0] * s + dx, off[1] * s + dy, off[2] * s + dz)); V.append((c[0] + p.x, c[1] + p.y, c[2] + p.z))
        Fc += [(k, k + 3, k + 2, k + 1), (k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
        fm += [mi] * 6
V = []; Fc = []; fm = []
for i in range(9): sock_into(V, Fc, fm, (CL[0], CL[1] + 0.4 + i * 0.52, 2.2), math.pi / 2, i % 6)
line_socks = mesh_from("line_socks", V, Fc, SOCKM, fm)
# dressing: trees, benches, planters, balloons, mailbox, ice-cream cart
for i, (x, y) in enumerate([(18.5, -24), (46, -24.5), (17.5, -12), (49.5, -7.5), (24, -29), (40, -29.5), (14.5, -18), (52, -21)]): tree(f"trP{i}", x, y, 0.95 + 0.15 * (i % 3))
for i, (x, y, r) in enumerate([(24.0, -10.6, 0), (40.0, -10.6, 0)]):
    box(f"bench{i}", (x, y, 0.5), (2.4, 0.7, 0.12), C["wood"]); box(f"benchb{i}", (x, y + 0.35, 0.85), (2.4, 0.1, 0.6), C["wood"])
    for sx in (-1.0, 1.0): box(f"benchl{i}{sx}", (x + sx, y, 0.25), (0.12, 0.6, 0.5), BLK)
FLW = [mat("fl1", (1, 0.3, 0.5), emit=0.1), mat("fl2", (1, 0.85, 0.2)), mat("fl3", (0.6, 0.4, 1.0)), mat("fl4", (1, 1, 1))]
for i, (x, y) in enumerate([(23.6, -14.0), (37.8, -18.0), (20.5, -14.5), (43.5, -20.5)]):
    cyl(f"pl{i}", (x, y, 0.35), 0.6, 0.7, mat("pot", (0.85, 0.4, 0.25)), n=12); ball(f"plb{i}", (x, y, 0.85), 0.55, C["leaf2"], sub=2, scale=(1, 1, 0.6))
    for j in range(5): ball(f"plf{i}{j}", (x + 0.35 * math.cos(j * 1.26), y + 0.35 * math.sin(j * 1.26), 1.12), 0.12, FLW[(i + j) % 4], sub=1)
BAL = [RED, mat("balY", (1, 0.85, 0.1), rough=0.15), mat("balB", (0.2, 0.55, 1.0), rough=0.15), mat("balP", (0.95, 0.4, 0.8), rough=0.15), mat("balG", (0.3, 0.9, 0.4), rough=0.15)]
for i, (x, y) in enumerate([(STG[0] - 4.6, SFRONT - 0.5), (STG[0] + 4.6, SFRONT - 0.5)]):
    for j in range(5):
        bx, by, bz = x + 0.5 * math.cos(j * 1.3), y + 0.3 * math.sin(j * 1.3), SZ + 3.2 + 0.4 * (j % 2)
        o = ball(f"bal{i}{j}", (bx, by, bz), 0.42, BAL[(i + j) % 5], sub=2, scale=(1, 1, 1.18)); osc(o, "location", 2, 0.08, 2.4 + 0.3 * j, j)
        cyl(f"bals{i}{j}", ((x + bx) / 2, (y + by) / 2, (SZ + bz) / 2), 0.01, bz - SZ, WHT, n=4)
MBX = (39.5, -9.6)
cyl("mbox_l", (MBX[0], MBX[1], 0.4), 0.08, 0.8, BLK, n=6); box("mbox", (MBX[0], MBX[1], 1.15), (0.7, 0.9, 0.7), MAILB); cyl("mbox_t", (MBX[0], MBX[1], 1.5), 0.35, 0.9, MAILB, rot=(math.pi / 2, 0, 0), n=16)
cart = (19.5, -21.5)
box("cart", (cart[0], cart[1], 1.0), (2.0, 1.1, 1.1), WHT); box("cart_s", (cart[0], cart[1] - 0.56, 1.0), (2.02, 0.02, 0.4), mat("cartP", (1, 0.5, 0.7)))
for sx in (-0.7, 0.7): cyl(f"cartw{sx}", (cart[0] + sx, cart[1] - 0.6, 0.35), 0.32, 0.12, BLK, rot=(math.pi / 2, 0, 0), n=12)
cyl("cart_p", (cart[0], cart[1], 2.2), 0.04, 2.2, C["silver"], n=6)
cu, _ = umbrella("cartU", [mat("cU1", (1, 0.5, 0.7)), WHT], None, (cart[0], cart[1], 2.0), 1.3)

# ---------- weather props ----------
# Leo's personal rain cloud (cycling drops)
pcl = empty("pcloud", OFF); pcl["dense"] = 1
for k, (x, z, r) in enumerate([(0, 0, 0.7), (-0.6, -0.1, 0.5), (0.6, -0.08, 0.55), (0.25, 0.3, 0.5), (-0.3, 0.25, 0.45)]):
    ball(f"pcl{k}", (x, 0, z), r, STORM, pcl, sub=2, scale=(1, 0.8, 0.8))
pface = []
for sx in (-0.2, 0.2): pface.append(box(f"pclf{sx}", (sx, -0.56, 0.0), (0.18, 0.03, 0.05), BLK, pcl, rot=(0, math.radians(25 if sx < 0 else -25), 0)))
rd2 = random.Random(9)
for k in range(26):
    d = box(f"pdrop{k}", (rd2.uniform(-0.8, 0.8), rd2.uniform(-0.5, 0.5), 0), (0.04, 0.04, 0.28), DROP, pcl)
    ph = rd2.uniform(0, 0.4); cycle(d, -ph, 0.4, "location", 2, -0.3, -2.6)
# plaza-wide rain: periodic layer (each drop duplicated at z and z+H so the wrap is invisible)
rainG = empty("rainG", OFF); rainG["dense"] = 1
RAINH = 16.0; V = []; Fc = []
for k in range(420):
    x, y, z = rd2.uniform(-20, 20), rd2.uniform(-20, 16), rd2.uniform(0, RAINH)
    for dz in (0, RAINH): cube_into(V, Fc, (x, y, z + dz), (0.035, 0.035, 0.6))
rain = mesh_from("rain", V, Fc, [DROP]); rain.parent = rainG; rain.visible_shadow = False
cycle(rain, 0, 1.0, "location", 2, 0.0, -RAINH)
# pancake rain over the stage
cakeG = empty("cakeG", OFF); cakeG["dense"] = 1
CH = 12.0; V = []; Fc = []; fm = []
for k in range(34):
    x, y, z = rd2.uniform(-6.5, 6.5), rd2.uniform(-4, 7), rd2.uniform(0, CH); rot = (rd2.uniform(-0.5, 0.5), rd2.uniform(-0.5, 0.5), 0)
    for dz in (0, CH):
        cyl_into(V, Fc, (x, y, z + dz), 0.36, 0.09, 12, rot, fm, 0)
        cube_into(V, Fc, (x, y, z + dz + 0.08), (0.14, 0.14, 0.06), fm, 1)
cakes = mesh_from("cakes", V, Fc, [CAKE, BUTTER], fm); cakes.parent = cakeG
cycle(cakes, 0, 2.2, "location", 2, 0.0, -CH)
# pancake that hits the mailman (falling) + the one stuck to his face
cake1 = empty("cake1", OFF); cake1["dense"] = 1; cyl("cake1_c", (0, 0, 0), 0.36, 0.09, CAKE, cake1, n=16); box("cake1_b", (0, 0, 0.07), (0.14, 0.14, 0.06), BUTTER, cake1)
cakeF = empty("cakeF", (0, -0.42, 0.38), mail["head"]); cakeF["dense"] = 1
cyl("cakeF_c", (0, 0, 0), 0.4, 0.09, CAKE, cakeF, rot=(math.pi / 2, 0, 0), n=16); box("cakeF_b", (0, -0.07, 0.05), (0.14, 0.06, 0.14), BUTTER, cakeF)
cakeF.scale = (0.001,) * 3
# tornado: open swirl bands + flying socks, spins as one group
torn = empty("torn", OFF); torn["dense"] = 1
TW = [mat("tw1", (0.78, 0.84, 0.92), rough=0.6, emit=0.15), mat("tw2", (0.62, 0.68, 0.8), rough=0.6, emit=0.1)]
for k in range(8):
    z = 0.4 + k * 0.85; r = 0.9 + 0.33 * k
    o = cyl(f"torn_r{k}", (0.12 * math.sin(k * 1.7), 0.12 * math.cos(k * 1.3), z), r, 0.32, TW[k % 2], torn, rot=(math.radians(6 * math.sin(k)), math.radians(5 * math.cos(k)), 0), n=14)
    o.data.polygons[-1].select = False
    # open the bands: delete the caps
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); caps = [f for f in bm.faces if len(f.verts) > 4]; bmesh.ops.delete(bm, geom=caps, context="FACES"); bm.to_mesh(o.data); bm.free()
    o.modifiers.new("sol", "SOLIDIFY").thickness = 0.06
V = []; Fc = []; fm = []
for k in range(24):
    a = k * 2.4; z = 0.8 + (k % 8) * 0.8; r = 1.2 + 0.3 * (k % 8) + 0.3
    sock_into(V, Fc, fm, (r * math.cos(a), r * math.sin(a), z), a, k % 6, 1.3)
torn_socks = mesh_from("torn_socks", V, Fc, SOCKM, fm); torn_socks.parent = torn
# storm clouds over the plaza
storm = empty("storm", OFF); storm["dense"] = 1; STB = []
rs = random.Random(3)
for k in range(26):
    x, y = rs.uniform(-26, 26), rs.uniform(-34, 18); r = rs.uniform(4, 7)
    STB.append(ball(f"storm{k}", (x, y, rs.uniform(17, 22)), r, STORM if k % 2 else STORM2, storm, sub=2, scale=(1.3, 1.0, 0.6)))
for o in STB: o.visible_shadow = False
bolt = []
for k, (x, z, r) in enumerate([(0, 0, 25), (0.6, -1.6, -30), (0.1, -3.2, 28), (0.7, -4.8, -25), (0.2, -6.4, 20)]):
    bolt.append(box(f"bolt{k}", (STG[0] - 6 + x, STG[1] - 12, 16 + z), (0.35, 0.2, 1.9), mat("boltM", (1, 1, 0.8), emit=12), rot=(0, math.radians(r), 0)))
vis(bolt, 0, False)
# sun burst (sky)
sunb = empty("sunb", OFF); sunb["dense"] = 1
ball("sunb_d", (0, 0, 0), 4.0, mat("sunD", (1, 0.85, 0.3), emit=4), sunb, sub=3, scale=(1, 0.3, 1))
for k in range(12):
    a = 2 * math.pi * k / 12; box(f"sunb_r{k}", (6.2 * math.cos(a), 0, 6.2 * math.sin(a)), (2.6, 0.2, 0.7), mat("sunR", (1, 0.9, 0.4), emit=3), sunb, rot=(0, -a, 0))
for o in sunb.children: o.visible_shadow = False
# rainbow over the stage
rbow = empty("rbow", OFF); rbow["dense"] = 1
RBC = [mat("rb%d" % i, c, emit=1.2, rough=0.3) for i, c in enumerate([(1, 0.15, 0.15), (1, 0.55, 0.1), (1, 0.9, 0.15), (0.2, 0.85, 0.3), (0.2, 0.5, 1.0), (0.6, 0.3, 0.95)])]
V = []; Fc = []; fm = []
for i in range(6): arc_into(V, Fc, (0, 0, 0), 9.6 - i * 0.42, 0.22, 48, 8, fm, i)
rb_o = mesh_from("rainbow", V, Fc, RBC, fm); rb_o.parent = rbow; rb_o.visible_shadow = False
for pg in rb_o.data.polygons: pg.use_smooth = True
# Baron's ten spinning umbrellas (ring) + the one he holds
UMC = [[mat("um%d" % i, c), WHT] for i, c in enumerate([(0.4, 0.2, 0.6), (0.2, 0.3, 0.8), (0.55, 0.15, 0.4), (0.25, 0.25, 0.3), (0.15, 0.45, 0.6)])]
uring = empty("uring", OFF); uring["dense"] = 1; UR = []
for k in range(10):
    a = 2 * math.pi * k / 10
    u, c_ = umbrella(f"ur{k}", UMC[k % 5], uring, (2.3 * math.cos(a), 2.3 * math.sin(a), 1.2), 0.75); u.rotation_euler = (math.radians(-18) * math.cos(a), math.radians(18) * math.sin(a), 0); UR.append((u, c_))
handU, handUc = umbrella("handU", UMC[0], baron["handR"], (0, 0, 0), 0.85); handU.rotation_euler = R(180, 0, 0); handU.location = (0, 0, 0.05)
# the sky opening + giant eye (cliffhanger)
EYE = (32.0, -55.0, 30.0)
eyeG = empty("eyeG", OFF); eyeG["dense"] = 1
eyeb = empty("eyeb", (0, 0, 0), eyeG); eyeb["dense"] = 1
ball("eye_w", (0, 0, 0), 5.5, mat("eyeW", (1, 1, 1), emit=1.4), eyeb, sub=3)
ball("eye_i", (0, 4.75, 0), 2.6, mat("eyeI", (0.25, 0.75, 1.0), emit=1.6), eyeb, sub=3, scale=(1, 0.38, 1))
ball("eye_p", (0, 5.55, 0), 1.25, mat("eyeP", (0.01, 0.01, 0.02)), eyeb, sub=3, scale=(1, 0.3, 1))
ball("eye_hl", (0.9, 5.9, 0.9), 0.4, mat("eyeH", (1, 1, 1), emit=6), eyeb, sub=2, scale=(1, 0.3, 1))
hole = empty("hole", OFF); hole["dense"] = 1; HOLE = []
for k in range(14):
    a = 2 * math.pi * k / 14; o = empty(f"hole{k}", (0, 0, 0), hole); o["dense"] = 1
    ball(f"holeb{k}", (0, 0, 0), 5.0 + 1.5 * (k % 3), mat("holeC", (0.85, 0.85, 0.95), rough=0.8, emit=0.3), o, sub=2, scale=(1.2, 0.7, 0.9)); HOLE.append((o, a))

CAST = [leo, puff, baron, mail] + crowd
for i, q in enumerate(CAST): blinks(q, 11 + i); idle(q, 31 + i)
# ================= TIMELINE (word-timed) =================
def at(o, t, loc, rot=(0, 0, 0), scl=None): dkey(o, F(t), loc, rot, scl)
def hide(o, t): dkey(o, F(t), None, None, (0.001,) * 3)
def show(o, t, on=True, s=1.0): dkey(o, F(t), None, None, (s, s, s) if on else (0.001, 0.001, 0.001))
def kf(o, f, path, val): setattr(o, path, val); o.keyframe_insert(path, frame=f)
EV = []
def sfx(t, k): EV.append(dict(t=round(t, 3), k=k))
def to_cam(px, py, cx, cy): return face_dir(px, py, cx, cy)

GROUP = [pcl, rainG, cakeG, torn, sunb, rbow, uring, eyeG, hole, cake1]
def reset(t):
    for o in GROUP:
        if not (t >= 67.0 and o in (eyeG, hole)): at(o, t, OFF)
    hide(cakeF, t); hide(remoteH, t); vis(bolt, t, False)
    show(line_socks, t, t < 22.3); show(torn_socks, t, t >= 22.3)
    if t < 62.7: at(remote, t, (PED[0], PED[1], REMZ))
    else: at(remote, t, OFF)
    dkey(rbtnH, F(t), (0, 0.16, 0.33)); dkey(handUc, F(t), None, None, (0.22, 0.22, 1.5) if t < 38.8 else ((1, 1, 1) if t < 59.0 else (1, 1, -0.75)))
    for u, c_ in UR: dkey(c_, F(t), None, None, (1, 1, 1) if t < 59.0 else (1, 1, -0.75))
    dkey(shop_door, F(t), None, (0, 0, 0) if t < 31.5 else (0, 0, math.radians(-100)))
    dkey(bigUc, F(t), None, None, (1, 1, 1) if t < 59.0 else (1, 1, -0.75))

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
DARK = (1.05, 0.5, 0.55, 0.34, 0.45, (0.25, 0.3, 0.42))
FLASH = (5.0, 2.0, 2.0, 1.4, 2.2, (0.7, 0.75, 1.0))

def env(t, t0, t1, e=0.2): return eio(min(1, (t - t0) / e, (t1 - t) / e)) if t1 > t0 else 0
def groove(p, t0, t1, per=0.5, amp=1.0, arms=True, head=True, seed=0):
    """per-frame party dance: bounce on the beat, hip sway, pumping arms, head bob"""
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; w = env(t, t0, t1) * amp; ph = 2 * math.pi * (t - t0) / per + seed
        b = p["body"]; b.location = (0, 0, 0.09 * w * abs(math.sin(ph))); b.rotation_euler = (math.radians(3 * w), math.radians(9 * w * math.sin(ph / 2)), math.radians(6 * w * math.sin(ph / 2)))
        b.scale = (1, 1, 1 - 0.04 * w * math.cos(ph)); [b.keyframe_insert(x, frame=f) for x in ("location", "rotation_euler", "scale")]
        if arms:
            kf(p["armL"], f, "rotation_euler", R(-30 * w - 95 * w * max(0, math.sin(ph / 2)), 0, 0)); kf(p["armR"], f, "rotation_euler", R(-30 * w - 95 * w * max(0, -math.sin(ph / 2)), 0, 0))
        if head: kf(p["head"], f, "rotation_euler", R(8 * w * math.sin(ph), 0, 6 * w * math.sin(ph / 2)))
        kf(p["legL"], f, "rotation_euler", R(-14 * w * max(0, math.sin(ph / 2)), 0, 0)); kf(p["legR"], f, "rotation_euler", R(-14 * w * max(0, -math.sin(ph / 2)), 0, 0))

def wiggle(p, t0, t1, per=0.42, amp=1.0, arms=True, seed=0.0):
    """the town wiggle: side-to-side hip wiggle with both arms up waving"""
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; w = env(t, t0, t1) * amp; ph = 2 * math.pi * (t - t0) / per + seed
        b = p["body"]; b.location = (0, 0, 0.05 * w * abs(math.sin(ph))); b.rotation_euler = (0, math.radians(14 * w * math.sin(ph)), math.radians(10 * w * math.sin(ph + 0.6)))
        b.scale = (1, 1, 1); [b.keyframe_insert(x, frame=f) for x in ("location", "rotation_euler", "scale")]
        if arms:
            kf(p["armL"], f, "rotation_euler", R(-165 * w, 0, 18 * w * math.sin(ph + 1))); kf(p["armR"], f, "rotation_euler", R(-165 * w, 0, 18 * w * math.sin(ph + 1)))
        kf(p["head"], f, "rotation_euler", R(4 * w * math.sin(2 * ph), -9 * w * math.sin(ph), 0))

def spin(p, t0, t1, loc, rz0, turns, acc=0.6):
    T = t1 - t0
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; x = t - t0
        s = (0.5 * x * x / acc) if x < acc else (0.5 * acc + (x - acc))
        s /= (0.5 * acc + (T - acc)); dkey(p["root"], f, loc, (0, 0, rz0 + 2 * math.pi * turns * s))

def track_to(o, t0, t1, a, b, ez=eio, rot=None, scl=None):
    for f in range(F(t0), F(t1) + 1):
        u = ez(((f - 1) / FPS - t0) / max(1e-3, t1 - t0)); dkey(o, f, lerp(a, b, u), rot, scl)

def float_path(p, t0, t1, a, b, rz, ez=eio, arc=0.0):
    for f in range(F(t0), F(t1) + 1):
        u = ez(((f - 1) / FPS - t0) / max(1e-3, t1 - t0)); q = lerp(a, b, u)
        dkey(p["root"], f, (q[0], q[1], q[2] + arc * math.sin(math.pi * u)), (0, 0, rz))

setl(0, *LIT)
osc(puff["body"], "location", 2, 0.1, 1.7)
osc(puff["body"], "rotation_euler", 1, 0.05, 2.3)
LS = (STG[0], STG[1] + 1.0, SZ); FACE_N = math.pi       # on stage, facing the audience (+y)

# ===== global weather tracks =====
SD = (PZ[0], PZ[1], 0)
for f in range(F(29.6), F(58.6) + 1):
    t = (f - 1) / FPS
    if t < 29.75: dkey(storm, f, OFF, (0, 0, 0), (1, 1, 1)); continue
    if t < 31.2: u = eio((t - 29.75) / 1.45); dkey(storm, f, (SD[0] - 18 * (1 - u), SD[1], 26 * (1 - u)), (0, 0, 0), (1, 1, 1)); continue
    if t < 55.4: dkey(storm, f, (SD[0] + 0.6 * math.sin(t * 0.4), SD[1], 0), (0, 0, 0), (1, 1, 1)); continue
    if t < 57.41:
        w = min(1, (t - 55.4) / 0.4); s = 1 + 0.07 * w * math.sin((t - 55.4) * 14)
        dkey(storm, f, (SD[0] + 0.6 * math.sin(t * 0.4), SD[1], 0.4 * w * math.sin((t - 55.4) * 9)), (0, math.radians(2.5 * w * math.sin((t - 55.4) * 11)), 0), (s, 2 - s, 1 + 0.6 * (s - 1))); continue
    u = eout((t - 57.41) / 0.9)
    if u < 1: dkey(storm, f, (SD[0], SD[1], 30 * u), (0, 0, 0), (1 + 2.2 * u, 1 + 2.2 * u, 1)); continue
    dkey(storm, f, OFF, (0, 0, 0), (1, 1, 1))
setl(29.7, *LIT); setl(31.1, *DARK)
setl(57.3, *DARK); setl(57.9, *LIT)

# ===== A1 0-3.40 HOOK: Leo dances under his own little rain cloud... strikes a pose, rainbow bursts =====
CR_A = [(crowd[0], (26.4, -15.6, 0), face_dir(26.4, -15.6, 32, -21), "grin"), (crowd[3], (37.6, -15.4, 0), face_dir(37.6, -15.4, 32, -21), "smile"),
        (crowd[2], (27.6, -14.2, 0), face_dir(27.6, -14.2, 32, -21), "grin"), (crowd[6], (36.3, -14.0, 0), face_dir(36.3, -14.0, 32, -21), "smile")]
stage(0, [(leo, LS, FACE_N, "worried"), (puff, (29.6, -19.6, SZ + 1.2), FACE_N + 0.4, "grin")] + CR_A)
groove(leo, 0, 2.6, 0.46, 1.0)
track(pcl, 0, 2.76, lambda t: ((LS[0] + 0.15 * math.sin(t * 5), LS[1] - 0.1, SZ + 4.6), (0, 0, 0), (1, 1, 1)))
popb_t = 2.79
dkey(pcl, F(popb_t) - 1, None, None, (1.15, 1.15, 1.15)); hide(pcl, popb_t); at(pcl, popb_t + 0.05, OFF)
burst("bstA1", popb_t, (LS[0], LS[1], SZ + 4.6), 1.2, 12, [WHT, DROP])
bkey(leo, 2.62); bkey(leo, 2.72, -0.12, 0.85); bkey(leo, 2.84, 0.18, 1.12); bkey(leo, 3.0, 0, 0.97); bkey(leo, 3.4, 0, 1.0)
seq(leo, "armL", [(2.62, -40, 0, 0), (2.79, -160, 35, 0), (2.95, -150, 25, 0), (3.4, -155, 30, 0)])
seq(leo, "armR", [(2.62, -40, 0, 0), (2.79, -160, -35, 0), (2.95, -150, -25, 0), (3.4, -155, -30, 0)])
seq(leo, "head", [(2.6, 0, 0, 0), (2.79, -14, 0, 0), (3.4, -10, 0, 0)])
seq(leo, "legL", [(2.6, 0, 0, 0), (2.79, 0, 0, -12)]); seq(leo, "legR", [(2.6, 0, 0, 0), (2.79, 0, 0, 12)])
set_expr(leo, 2.79, "grin")
popin(rbow, 2.79, 1.0, 0.45, (STG[0], STG[1] - 4.8, 0.2)); at(rbow, 3.4, (STG[0], STG[1] - 4.8, 0.2), (0, 0, 0), (1, 1, 1))
sparkle("spkA1", 2.82, (LS[0] - 1.2, LS[1] + 0.5, SZ + 3.6), 1.2); sparkle("spkA1b", 3.0, (LS[0] + 1.4, LS[1] + 0.5, SZ + 3.0), 1.0)
for q, d in ((puff, 0.0), (crowd[0], 0.05), (crowd[2], 0.12), (crowd[6], 0.08)): hop(q, 2.86 + d, 0.6 if q is puff else 0.45, 0.42)
for q in (crowd[0], crowd[2], crowd[3], crowd[6]):
    seq(q, "armL", [(0, -10, 0, 0), (2.8, -10, 0, 0), (2.98, -165, 20, 0), (3.4, -160, 15, 0)]); seq(q, "armR", [(0, -10, 0, 0), (2.8, -10, 0, 0), (2.98, -165, -20, 0), (3.4, -160, -15, 0)])
    set_expr(q, 2.85, "O" if q is crowd[3] else "grin")
seq(puff, "armL", [(0, -60, 0, 0), (0.5, -150, 0, 0), (1.0, -60, 0, 0), (1.5, -150, 0, 0), (2.0, -60, 0, 0), (2.9, -170, 20, 0)])
seq(puff, "armR", [(0, -150, 0, 0), (0.5, -60, 0, 0), (1.0, -150, 0, 0), (1.5, -60, 0, 0), (2.0, -150, 0, 0), (2.9, -170, -20, 0)])
for t in (0.02, 0.48, 0.94, 1.40, 1.86, 2.32): sfx(t, "boop")
sfx(0.0, "rain_s"); sfx(2.79, "pop_big"); sfx(2.82, "chime"); sfx(2.95, "cheer")

# ===== A2 3.40-7.20 the golden weather remote on its pedestal =====
JA2 = (PED[0] - 1.6, PED[1] + 0.3, SZ)
stage(3.4, [(leo, (PED[0] - 4.5, PED[1] + 0.5, SZ), math.pi / 2 + 0.3, "smile")] + CR_A[:2])
at(rbow, 3.4, (STG[0], STG[1] - 4.8, 0.2), (0, 0, 0), (1, 1, 1))
walk(leo, 3.9, 5.3, (PED[0] - 4.5, PED[1] + 0.5, SZ), JA2, -math.pi / 2 + math.pi, 0.3, 28)
for f in range(F(5.3), F(7.2) + 1):
    t = (f - 1) / FPS; u = eio((t - 5.3) / 0.45); dkey(leo["root"], f, JA2, (0, 0, math.pi / 2 + (face_dir(JA2[0], JA2[1], 36.6, -15.9) - math.pi / 2) * u))
seq(leo, "head", [(3.4, 0, 0, 0), (4.9, 0, 0, -30), (5.3, -8, 0, -18), (6.0, -10, 0, -25), (7.2, -12, 0, -28)])
seq(leo, "armL", [(5.3, 0, 0, 0), (6.05, -10, 0, 0), (6.25, -110, 0, -40), (7.2, -115, 0, -45)]); seq(leo, "armR", [(5.3, 0, 0, 0), (6.05, -10, 0, 0), (6.25, -110, 0, 40), (7.2, -115, 0, 45)])
set_expr(leo, 6.15, "grin"); bkey(leo, 6.1); bkey(leo, 6.22, 0.12, 1.06); bkey(leo, 6.4, 0, 0.97); bkey(leo, 6.6, 0, 1)
for f in range(F(3.4), F(7.2) + 1):
    t = (f - 1) / FPS; spinr = 2 * math.pi * eio((t - 6.05) / 0.9)
    dkey(remote, f, (PED[0], PED[1], REMZ + 0.08 * math.sin(t * 2.2) + 0.25 * env(t, 6.0, 7.2, 0.35)), (0, 0, 0.35 * math.sin(t * 0.8) + spinr))
sparkle("spkA2", 6.12, (PED[0] + 0.3, PED[1] + 0.3, REMZ + 1.3), 0.9); sparkle("spkA2b", 6.75, (PED[0] - 0.4, PED[1] + 0.3, REMZ + 0.5), 0.7)
sfx(3.95, "slide"); sfx(6.12, "chime"); sfx(6.75, "ding_big")

# ===== B1 7.20-9.60 my best friend Puff is a tiny cloud =====
LB = (30.0, -12.0, 0); PB = (31.45, -12.25, 1.55)
stage(7.2, [(leo, LB, to_cam(30, -12, 30.6, -7.6) - 0.15, "smile"), (puff, PB, to_cam(31.45, -12.25, 30.6, -7.6), "grin")])
put(puff, 7.2, (PB[0] + 0.3, PB[1], 7.0), to_cam(31.45, -12.25, 30.6, -7.6))
for f in range(F(7.6), F(8.25) + 1):
    t = (f - 1) / FPS; u = eback((t - 7.6) / 0.65, 1.6); dkey(puff["root"], f, (PB[0] + 0.3 * (1 - u), PB[1], 7.0 + (PB[2] - 7.0) * u), (0, 0, to_cam(31.45, -12.25, 30.6, -7.6)))
put(puff, 7.4, (PB[0] + 0.3, PB[1], 7.0), to_cam(31.45, -12.25, 30.6, -7.6))
seq(leo, "armL", [(7.2, 0, 0, 0), (7.9, 0, 0, 0), (8.1, -25, 75, 0), (8.9, -20, 70, 0), (9.2, 0, 0, 0)])
seq(leo, "head", [(7.2, 0, 0, 0), (7.9, 0, 0, 0), (8.1, 0, 0, -25), (8.9, -5, 0, -22), (9.25, 0, 0, 0)])
bkey(puff, 8.7); bkey(puff, 8.85, 0, 0.62); bkey(puff, 9.0, 0, 0.62); bkey(puff, 9.12, 0.15, 1.15); bkey(puff, 9.3, 0, 1)
seq(puff, "armL", [(7.2, -20, 0, 0), (8.1, -170, 30, 0), (8.5, -150, 20, 0), (8.85, -40, 0, 0), (9.27, -170, 20, 0), (9.6, -160, 15, 0)])
seq(puff, "armR", [(7.2, -20, 0, 0), (8.1, -60, 0, 0), (9.27, -170, -20, 0), (9.6, -160, -15, 0)])
set_expr(puff, 8.85, "O"); set_expr(puff, 9.1, "grin")
sfx(7.6, "whoosh_s"); sfx(8.08, "boing"); sfx(8.85, "squish"); sfx(9.27, "boing_s")

# ===== B2 9.60-10.55 Puff: "Wiggle wiggle!" (low angle) =====
stage(9.6, [(puff, PB, to_cam(31.45, -12.25, 31.6, -9.6), "grin"), (leo, LB, face_dir(30, -12, 31.45, -12.25), "smile")])
wiggle(puff, 9.62, 10.55, 0.36, 1.25); talk(puff, 9.68, 10.41, 0.09, 2.1)
sparkle("spkB2", 9.75, (PB[0] + 0.7, PB[1] + 0.3, PB[2] + 1.4), 0.6); sparkle("spkB2b", 10.1, (PB[0] - 0.8, PB[1] + 0.3, PB[2] + 1.1), 0.5)
sfx(9.68, "boing_s"); sfx(10.04, "boing_s")

# ===== B3 10.55-12.90 that's the only dance tip Puff knows (Leo deadpan, Puff wiggles behind) =====
PB3 = (31.7, -13.7, 1.8)
stage(10.55, [(leo, LB, to_cam(30, -12, 30.2, -9.3), "neutral"), (puff, PB3, to_cam(31.7, -13.7, 30.2, -9.3), "grin")])
for a, b in ((10.6, 11.5), (11.7, 12.9)): wiggle(puff, a, b, 0.36, 1.0); talk(puff, a + 0.05, a + 0.6, 0.09, 2.0)
seq(leo, "armL", [(10.55, 0, 0, 0), (12.25, 0, 0, 0), (12.45, -45, 55, 0), (12.9, -45, 55, 0)]); seq(leo, "armR", [(10.55, 0, 0, 0), (12.25, 0, 0, 0), (12.45, -45, -55, 0), (12.9, -45, -55, 0)])
seq(leo, "head", [(10.55, 0, 0, 0), (12.25, 0, 0, 0), (12.45, 0, 14, 0), (12.9, 0, 12, 0)])
bkey(leo, 12.25); bkey(leo, 12.42, 0.05, 1.04); bkey(leo, 12.6, 0, 1)
sfx(12.45, "cricket")

# ===== C1 12.90-15.00 dance move number one... the worm =====
stage(12.9, [(leo, LS, FACE_N, "smile"), (puff, (30.2, -23.0, SZ + 1.4), FACE_N - 0.5, "grin")])
seq(leo, "armL", [(12.9, -20, 0, 0), (13.6, -150, 25, 0), (13.9, -140, 20, 0), (14.3, -150, 25, 0)]); seq(leo, "armR", [(12.9, -20, 0, 0), (13.6, -150, -25, 0), (13.9, -140, -20, 0), (14.3, -150, -25, 0)])
bkey(leo, 13.75); bkey(leo, 13.91, 0.1, 1.05); bkey(leo, 14.1, 0, 1); bkey(leo, 14.3, -0.12, 0.86); bkey(leo, 14.45, 0, 1)
set_expr(leo, 13.9, "grin")
WD = (LS[0], LS[1] + 0.9, SZ)
for f in range(F(14.42), F(15.0) + 1):
    t = (f - 1) / FPS; u = eio((t - 14.42) / 0.24)
    if t < 14.66: dkey(leo["root"], f, (LS[0], LS[1] + 0.9 * u, SZ + 0.3 * math.sin(math.pi * u) + 0.3 * u), (math.radians(90 * u), 0, FACE_N)); continue
    x = t - 14.66; dkey(leo["root"], f, (WD[0], WD[1] + 0.25 * x, SZ + 0.3 + 0.22 * abs(math.sin(x * 9))), (math.radians(90 - 10 * math.sin(x * 9)), 0, FACE_N))
    for side, sg in (("legL", 1), ("legR", 1)): kf(leo[side], f, "rotation_euler", R(-25 * max(0, math.sin(x * 9 - 1.2)), 0, 0))
seq(leo, "armL", [(14.42, -150, 25, 0), (14.66, -170, 10, 0)]); seq(leo, "armR", [(14.42, -150, -25, 0), (14.66, -170, -10, 0)])
hop(puff, 14.7, 0.4, 0.35); set_expr(puff, 14.66, "O")
sfx(13.91, "boing_s"); sfx(14.66, "thud"); sfx(14.8, "boop"); sfx(14.92, "boop")

# ===== C2 15.00-16.85 it rained... but only on me =====
stage(15.0, [(leo, LS, FACE_N, "grin"), (puff, (29.2, -19.8, SZ + 1.2), FACE_N + 0.6, "O")] + CR_A[:2])
for f in range(F(15.0), F(16.85) + 1):
    t = (f - 1) / FPS
    if t < 15.55:
        x = t - 14.66; dkey(leo["root"], f, (WD[0], WD[1] + 0.25 * x, SZ + 0.3 + 0.22 * abs(math.sin(x * 9)) * (1 - eio((t - 15.3) / 0.25))), (math.radians(90 - 10 * math.sin(x * 9) * (1 - eio((t - 15.3) / 0.25))), 0, FACE_N))
    else:
        u = eback((t - 15.55) / 0.45, 1.3); y0 = WD[1] + 0.25 * 0.89
        dkey(leo["root"], f, (WD[0], y0, SZ + 0.3 * (1 - u)), (math.radians(90 * (1 - u)), 0, FACE_N))
popin(pcl, 15.3, 1.0, 0.3, (WD[0], WD[1] + 0.2, SZ + 3.2))
for f in range(F(15.62), F(16.85) + 1):
    t = (f - 1) / FPS; u = eio((t - 15.62) / 0.4); dkey(pcl, f, (WD[0] + 0.1 * math.sin(t * 4), WD[1] + 0.2, SZ + 3.2 + 1.4 * u), None, (1, 1, 1))
set_expr(leo, 15.35, "O"); set_expr(leo, 15.95, "worried"); set_expr(leo, 16.45, "cry"); vis(leo["tears"], 16.45, True); vis(leo["tears"], 16.85, False)
seq(leo, "armL", [(15.55, -170, 10, 0), (15.9, -20, 0, 0), (16.45, -40, 40, 0), (16.85, -40, 45, 0)]); seq(leo, "armR", [(15.55, -170, -10, 0), (15.9, -20, 0, 0), (16.45, -40, -40, 0), (16.85, -40, -45, 0)])
for s_ in ("legL", "legR"): seq(leo, s_, [(15.5, 0, 0, 0)])
seq(leo, "head", [(15.95, 0, 0, 0), (16.2, -20, 0, 0), (16.45, 5, 0, 0), (16.85, 8, 0, 0)])
bkey(leo, 16.4); bkey(leo, 16.5, 0, 0.9); bkey(leo, 16.85, 0, 0.93)
for q in CR_A[:2]: set_expr(q[0], 15.4, "O"); seq(q[0], "armR", [(15.0, -10, 0, 0), (15.5, -10, 0, 0), (15.7, -100, 0, 0)])
sfx(15.32, "fwump"); sfx(15.35, "rain_s"); sfx(16.48, "wah")

# ===== C3 16.85-17.80 Puff: "Wiggle wiggle!" (over the shoulder) =====
PC3 = (33.3, -18.7, SZ + 1.3)
stage(16.85, [(leo, (32.0, -21.0, SZ), face_dir(32, -21, 32.9, -18.9), "worried"), (puff, PC3, face_dir(32.9, -18.9, 32, -21) + 0.35, "grin")])
track(pcl, 16.85, 17.8, lambda t: ((32.0 + 0.1 * math.sin(t * 4), -21.0, SZ + 4.6), (0, 0, 0), (1, 1, 1)))
wiggle(puff, 16.87, 17.8, 0.36, 1.25); talk(puff, 16.93, 17.67, 0.09, 2.1)
sfx(16.93, "boing_s"); sfx(17.3, "boing_s")

# ===== D1 17.80-21.62 dance move number two... I spun so fast I made a tornado =====
stage(17.8, [(leo, LS, FACE_N, "smile"), (puff, (29.4, -19.9, SZ + 1.2), FACE_N + 0.5, "grin")])
seq(leo, "armL", [(17.8, -20, 0, 0), (18.6, -80, 70, 0), (19.2, -85, 80, 0)]); seq(leo, "armR", [(17.8, -20, 0, 0), (18.6, -80, -70, 0), (19.2, -85, -80, 0)])
for f in range(F(17.8), F(19.6) + 1):
    t = (f - 1) / FPS; dkey(leo["root"], f, LS, (0, 0, FACE_N + 0.6 * eio((t - 18.8) / 0.8)))
spin(leo, 19.6 + 1 / 30, 21.62, LS, FACE_N + 0.6, 6.5, 0.7)
bkey(leo, 19.4); bkey(leo, 19.6, -0.08, 0.88); bkey(leo, 19.8, 0.1, 1.06); bkey(leo, 20.1, 0.25, 1.0); bkey(leo, 21.62, 0.35, 1.0)
set_expr(leo, 19.55, "grin"); set_expr(leo, 20.98, "O")
for f in range(F(20.15), F(21.62) + 1):
    t = (f - 1) / FPS; s = 1.0 * eback((t - 20.15) / 0.85, 1.4)
    dkey(torn, f, (LS[0], LS[1], SZ - 0.2), (0, 0, -(t - 20.15) * 9.0), (max(0.001, s), max(0.001, s), max(0.001, s)))
for f in range(F(20.98), F(21.62) + 1):
    t = (f - 1) / FPS; u = eio((t - 20.98) / 0.6); dkey(puff["root"], f, (29.4 - 2.6 * u, -19.9 + 0.5 * u, SZ + 1.2 + 0.8 * math.sin(math.pi * u)), (0, 0, FACE_N + 0.5 + 3.0 * u))
set_expr(puff, 20.98, "O")
seq(puff, "armL", [(20.98, -20, 0, 0), (21.1, -170, 30, 0)]); seq(puff, "armR", [(20.98, -20, 0, 0), (21.1, -170, -30, 0)])
sfx(18.6, "slide"); sfx(19.64, "whoosh"); sfx(20.2, "whoosh_big"); sfx(20.98, "wind"); sfx(21.0, "boing_big")

# ===== D2 21.62-23.65 it stole every sock in town =====
GP = GPAS[0]
stage(21.62, [(GP, (27.0, -16.0, 0), face_dir(27.0, -16.0, 25, -19), "smile"), (KIDS[0], (29.6, -15.6, 0), face_dir(29.6, -15.6, 32, -21), "O")])
put(leo, 21.62, LS); spin(leo, 21.62, 23.65, LS, 0.0, 5.0, 0.01)
bkey(leo, 21.62, 0.35, 1.0); bkey(leo, 23.65, 0.4, 1.0); seq(leo, "armL", [(21.62, -85, 80, 0)]); seq(leo, "armR", [(21.62, -85, -80, 0)]); set_expr(leo, 21.62, "O")
for f in range(F(21.62), F(23.65) + 1):
    t = (f - 1) / FPS; dkey(torn, f, (LS[0], LS[1], SZ - 0.2), (0, 0, -(t - 20.15) * 9.0), (1 + 0.03 * math.sin(t * 13), 1 + 0.03 * math.sin(t * 13), 1))
hide(line_socks, 22.3); show(torn_socks, 22.3)
burst("bstD2", 22.3, (CL[0], CL[1] + 2.5, 2.2), 1.6, 14, SOCKM, 0.6, 0.16)
seq(GP, "head", [(21.62, 0, 0, 0), (22.3, 0, 0, 0), (22.5, 25, 0, 0), (22.85, 30, 0, 0), (23.1, -5, 0, 0)])
set_expr(GP, 22.35, "O"); hop(GP, 22.85, 0.45, 0.4)
seq(GP, "armL", [(21.62, -10, 0, 0), (22.8, -10, 0, 0), (22.95, -160, 25, 0)]); seq(GP, "armR", [(21.62, -10, 0, 0), (22.8, -10, 0, 0), (22.95, -160, -25, 0)])
for q in (KIDS[0],): seq(q, "armL", [(21.62, -150, 20, 0), (23.65, -150, 20, 0)]); seq(q, "armR", [(21.62, -150, -20, 0), (23.65, -150, -20, 0)])
sfx(21.62, "wind"); sfx(22.3, "snatch"); sfx(22.8, "gasp"); sfx(23.25, "boing_s")

# ===== E1 23.65-27.35 dance move number three... the moonwalk. And it rained pancakes =====
MA = (STG[0] + 2.0, STG[1] + 0.9, SZ); MB = (STG[0] - 2.0, STG[1] + 0.9, SZ)
stage(23.65, [(leo, MA, math.pi / 2, "smile"), (puff, (STG[0] + 2.6, STG[1] + 2.6, SZ + 1.2), FACE_N - 0.3, "grin")] + CR_A[:2])
seq(leo, "head", [(23.65, 0, 0, 0), (24.3, 0, 0, 0), (24.6, 0, 0, -45), (25.4, 0, 0, -55), (26.4, 0, 0, -50), (26.6, -30, 0, -20)])
for f in range(F(24.75), F(26.45) + 1):
    t = (f - 1) / FPS; x = (t - 24.75) / 1.7; s = x  # constant glide (moonwalk is smooth)
    s = 0.5 * (x * x / 0.15) if x < 0.15 else (0.075 + (x - 0.15)) if x < 0.85 else 0.775 + (x - 0.85) - 0.5 * (x - 0.85) ** 2 / 0.15
    s /= 0.85; w = env(t, 24.75, 26.45, 0.15); ph = (t - 24.75) / 0.42 * math.pi
    dkey(leo["root"], f, lerp(MA, MB, clamp01(s)), (0, 0, math.pi / 2))
    kf(leo["legL"], f, "rotation_euler", R(-22 * w * max(0, math.sin(ph)), 0, 0)); kf(leo["legR"], f, "rotation_euler", R(-22 * w * max(0, -math.sin(ph)), 0, 0))
    b = leo["body"]; b.location = (0, 0, 0.05 * w * abs(math.sin(ph))); b.rotation_euler = (math.radians(-6 * w), 0, 0); b.scale = (1, 1, 1)
    [b.keyframe_insert(k_, frame=f) for k_ in ("location", "rotation_euler", "scale")]
seq(leo, "armL", [(23.65, -10, 0, 0), (24.6, -40, 20, 0), (26.4, -40, 20, 0), (26.6, -150, 30, 0)]); seq(leo, "armR", [(23.65, -10, 0, 0), (24.6, -25, -15, 0), (26.4, -25, -15, 0), (26.6, -150, -30, 0)])
set_expr(leo, 24.75, "smug"); set_expr(leo, 26.55, "O"); set_expr(leo, 27.0, "grin")
for f in range(F(26.5), F(27.35) + 1): t = (f - 1) / FPS; dkey(cakeG, f, (STG[0], STG[1], 13.0 * (1 - eout((t - 26.5) / 0.5))), None, (1, 1, 1))
hop(puff, 26.85, 0.5, 0.4); set_expr(puff, 26.85, "O"); set_expr(puff, 27.1, "grin")
sfx(24.75, "slide"); sfx(25.2, "slide"); sfx(25.49, "boop"); sfx(26.54, "whoosh_s"); sfx(26.82, "boing")
for k, t in enumerate((26.9, 27.05, 27.2)): sfx(t, "squish")

# ===== E2 27.35-29.60 the mailman caught one with his face =====
MS = (38.4, -10.4, 0); MR = to_cam(38.4, -10.4, 38.6, -6.0)
stage(27.35, [(mail, (35.8, -10.6, 0), math.pi / 2 - 0.0, "smile")])
walk(mail, 27.35, 28.3, (35.8, -10.6, 0), MS, -math.pi / 2 + math.pi * 0 + math.pi, 0.32, 28)
for f in range(F(28.3), F(29.6) + 1):
    t = (f - 1) / FPS; u = eio((t - 28.3) / 0.35); r0 = math.pi / 2
    back = 0.35 * eout((t - 29.02) / 0.25) * (1 - eio((t - 29.3) / 0.3)) if t > 29.02 else 0
    dkey(mail["root"], f, (MS[0], MS[1] - back * math.cos(MR) * 0, MS[2]), (0, 0, r0 + (MR - r0) * u))
seq(mail, "head", [(27.35, 0, 0, 0), (28.15, 0, 0, 0), (28.3, 0, 0, -25), (28.55, -30, 0, 0), (29.0, -32, 0, 0), (29.1, 12, 0, 0), (29.3, -4, 0, 0)])
bkey(mail, 29.0); bkey(mail, 29.06, 0, 0.88, 14); bkey(mail, 29.25, 0, 1.02, -4); bkey(mail, 29.45, 0, 1)
set_expr(mail, 28.55, "O"); set_expr(mail, 29.3, "grin")
seq(mail, "armR", [(28.3, 0, 0, 0), (29.05, 0, 0, 0), (29.15, -60, 0, 20), (29.35, -150, 0, -10), (29.6, -145, 0, -10)])
seq(mail, "armL", [(28.3, 0, 0, 0), (29.05, 0, 0, 0), (29.15, -60, 30, 0), (29.6, -50, 30, 0)])
HW = (MS[0] + 0.42 * math.sin(MR), MS[1] - 0.42 * math.cos(MR), 2.42)
for f in range(F(28.35), F(29.02) + 1):
    t = (f - 1) / FPS; u = ein((t - 28.35) / 0.67); dkey(cake1, f, (HW[0] + 0.3 * (1 - u), HW[1] + 0.2 * (1 - u), HW[2] + 0.35 + 7.0 * (1 - u)), (math.radians(30 * (1 - u)), math.radians(360 * (1 - u)), 0), (1, 1, 1))
at(cake1, 29.02 + 1 / 30, OFF); show(cakeF, 29.02 + 1 / 30)
sfx(28.35, "whoosh_s"); sfx(29.02, "splat"); sfx(29.4, "ding")

# ===== F1 29.60-31.30 then the sky turned gray =====
spotsF = [(leo, (31.0, -12.8, 0), 0.25, "smile"), (puff, (32.6, -13.0, 1.6), -0.15, "grin"), (crowd[0], (27.0, -15.8, 0), 0.6, "smile"), (crowd[3], (36.4, -16.4, 0), -0.5, "smile"),
          (KIDS[0], (29.0, -16.6, 0), 0.2, "grin"), (GPAS[0], (34.6, -17.6, 0), -0.3, "smile"), (crowd[6], (25.4, -18.6, 0), 0.8, "smile")]
stage(29.6, spotsF)
for q, *_ in spotsF:
    seq(q, "head", [(29.6, 0, 0, 0), (30.0, 0, 0, 0), (30.4, -28, 0, 0), (31.3, -32, 0, 0)])
    set_expr(q, 30.75, "O" if q is not leo else "worried")
seq(leo, "armL", [(29.6, 0, 0, 0), (30.7, 0, 0, 0), (30.95, -40, 30, 0)]); seq(leo, "armR", [(29.6, 0, 0, 0), (30.7, 0, 0, 0), (30.95, -40, -30, 0)])
bkey(puff, 30.7); bkey(puff, 30.85, 0, 0.8); bkey(puff, 31.1, 0, 0.9)
sfx(29.75, "scratch"); sfx(30.26, "rumble_s"); sfx(30.81, "dark")

# ===== F2 31.30-34.55 Baron Von Drizzle stepped out of his umbrella shop =====
BX0 = (SFX + 0.9, SHOP[1], 0); BX1 = (SFX - 2.2, SHOP[1], 0)
stage(31.3, [(baron, BX0, -math.pi / 2, "smug"), (crowd[3], (38.6, -18.6, 0), face_dir(38.6, -18.6, 42, -15), "O")])
for f in range(F(31.3), F(32.45) + 1):
    t = (f - 1) / FPS; dkey(shop_door, f, None, (0, 0, math.radians(-100) * eback((t - 31.5) / 0.5, 1.2)))
walk(baron, 32.45, 33.9, BX0, BX1, -math.pi / 2, 0.42, 26, False, 0.35, 0.07)
seq(baron, "armL", [(31.3, 0, 0, 0), (32.45, 0, 0, 0), (32.9, -10, 0, 0), (33.6, 10, 0, 0), (33.9, 0, 0, 0)])
seq(baron, "armR", [(31.3, -15, 0, 0), (33.9, -15, 0, 0), (34.1, -40, 0, 0), (34.3, -15, 0, 0)])
seq(baron, "head", [(31.3, 0, 0, 0), (33.9, 0, 0, 0), (34.1, -12, 0, 15), (34.55, -14, 0, 18)])
set_expr(baron, 34.0, "smug")
seq(crowd[3], "armL", [(31.3, -10, 0, 0), (32.1, -10, 0, 0), (32.3, -120, 0, 30)]); hop(crowd[3], 32.15, 0.3, 0.3)
setl(32.0, *DARK); setl(32.06, *FLASH); setl(32.16, *DARK)
sfx(31.5, "creak"); sfx(32.06, "sting"); sfx(32.5, "stomp"); sfx(32.95, "stomp"); sfx(33.4, "stomp"); sfx(33.85, "stomp")

# ===== F3 34.55-39.80 "When I win, it rains forever... and everyone buys my umbrellas!" =====
stage(34.55, [(baron, BX1, face_dir(BX1[0], BX1[1], 38.9, -14.1), "smug")])
talk(baron, 34.67, 36.9, 0.12, 1.8); talk(baron, 37.08, 39.55, 0.12, 1.8)
seq(baron, "head", [(34.55, -8, 0, 0), (35.3, -4, 0, 8), (36.3, -12, 0, -6), (37.4, -2, 0, 10), (38.8, -18, 0, 0), (39.8, -15, 0, 0)])
seq(baron, "armL", [(34.55, 0, 0, 0), (35.2, -80, 10, 0), (35.6, -70, 0, 0), (37.3, -40, 0, 0), (37.6, -90, 60, 0), (38.3, -90, 70, 0), (38.7, -20, 0, 0)])
seq(baron, "armR", [(34.55, -15, 0, 0), (36.1, -15, 0, 0), (36.35, -60, 0, 0), (36.6, -30, 0, 0), (38.55, -40, 0, 0), (38.83, -175, -10, 0), (39.1, -165, -5, 0), (39.8, -168, -8, 0)])
for f in range(F(36.3), F(37.0) + 1):
    t = (f - 1) / FPS; dkey(handU, f, (0, 0, 0.05), (math.radians(180), 0, 2 * math.pi * eio((t - 36.3) / 0.7)))
for f in range(F(38.8), F(39.2) + 1):
    t = (f - 1) / FPS; u = eback((t - 38.8) / 0.3, 2.0); dkey(handUc, f, None, None, (0.22 + 0.78 * u, 0.22 + 0.78 * u, 1.5 - 0.5 * clamp01(u)))
bkey(baron, 38.6); bkey(baron, 38.75, -0.06, 0.9); bkey(baron, 38.9, 0.08, 1.06); bkey(baron, 39.1, 0, 1)
set_expr(baron, 36.3, "grin"); set_expr(baron, 37.1, "smug"); set_expr(baron, 38.83, "grin")
for f in range(F(38.83), F(39.8) + 1): dkey(rainG, f, (PZ[0], PZ[1], 0), None, (1, 1, 1))
setl(38.8, *DARK); setl(38.86, *FLASH); setl(38.98, *DARK)
sfx(36.33, "whoosh_s"); sfx(38.83, "fwump"); sfx(38.86, "sting_s"); sfx(38.9, "rain")

# ===== G1 39.80-43.62 he danced with ten spinning umbrellas. Honestly? Amazing. =====
stage(39.8, [(baron, LS, FACE_N, "grin"), (leo, (30.8, -14.0, 0), 0.15, "worried"), (puff, (32.9, -13.9, 1.5), -0.2, "O")])
at(rainG, 39.8, (PZ[0], PZ[1], 0))
groove(baron, 39.85, 43.62, 0.5, 1.0, arms=False)
seq(baron, "armL", [(39.8, -90, 60, 0), (43.62, -90, 60, 0)]); seq(baron, "armR", [(39.8, -168, -8, 0), (43.62, -168, -8, 0)])
for f in range(F(39.8), F(43.62) + 1):
    t = (f - 1) / FPS; s = eback((t - 40.4) / 0.5, 1.8) if t > 40.4 else 0.001
    dkey(uring, f, (LS[0], LS[1], LS[2] + 0.3 * math.sin(t * 4)), (0, 0, (t - 39.8) * 3.2), (max(0.001, s),) * 3)
for k, (u, c_) in enumerate(UR):
    for f in range(F(39.8), F(43.62) + 1): t = (f - 1) / FPS; dkey(c_, f, (0, 0, 1.0 + 0.35 * math.sin(t * 6 + k)))
seq(leo, "head", [(39.8, 0, 0, 0), (41.9, -5, 0, 0), (42.1, 0, 0, -35), (42.7, 0, 0, -38), (42.95, -10, 0, 0)])
seq(leo, "armL", [(39.8, 0, 0, 0), (42.8, 0, 0, 0), (42.95, -80, 0, -35), (43.1, -80, 0, -10), (43.25, -80, 0, -35), (43.4, -80, 0, -10)])
seq(leo, "armR", [(39.8, 0, 0, 0), (42.8, 0, 0, 0), (42.95, -80, 0, 35), (43.1, -80, 0, 10), (43.25, -80, 0, 35), (43.4, -80, 0, 10)])
set_expr(leo, 42.1, "neutral"); set_expr(leo, 42.87, "O")
seq(puff, "head", [(39.8, 0, 0, 0), (42.1, 0, 0, 0), (42.3, 0, 0, 30), (42.85, 0, 0, 30), (43.0, 0, 0, 0)])
for f in range(F(39.8), F(43.62) + 1): dkey(rainG, f, (PZ[0], PZ[1], 0), None, (1, 1, 1))
sfx(40.0, "boop"); sfx(40.85, "fwump"); sfx(40.9, "whoosh"); sfx(41.5, "whoosh"); sfx(42.1, "whoosh"); sfx(42.95, "clap"); sfx(43.25, "clap")

# ===== G2 43.62-46.22 thunder boomed... and everybody ran =====
RUN = [(crowd[0], (28.6, -14.0, 0), (21.0, -8.0, 0)), (crowd[3], (35.2, -14.4, 0), (43.0, -8.5, 0)), (KIDS[0], (30.4, -12.6, 0), (26.0, -4.0, 0)),
       (GPAS[0], (33.6, -12.4, 0), (37.6, -3.5, 0)), (crowd[6], (26.6, -16.2, 0), (18.0, -14.0, 0)), (KIDS[1], (37.4, -16.4, 0), (45.0, -18.0, 0))]
stage(43.62, [(q, a, face_dir(a[0], a[1], 32, -21), "worried") for q, a, b in RUN] + [(baron, LS, FACE_N, "smug")])
for f in range(F(43.62), F(46.22) + 1): dkey(rainG, f, (PZ[0], PZ[1], 0), None, (1, 1, 1))
dkey(uring, F(43.62), (LS[0], LS[1], LS[2]), (0, 0, 0), (1, 1, 1))
for f in range(F(43.62), F(46.22) + 1): t = (f - 1) / FPS; dkey(uring, f, (LS[0], LS[1], LS[2] + 0.2 * math.sin(t * 3)), (0, 0, (t - 39.8) * 3.2), (1, 1, 1))
seq(baron, "armL", [(43.62, -90, 60, 0)]); seq(baron, "armR", [(43.62, -168, -8, 0)]); set_expr(baron, 44.4, "grin")
vis(bolt, 44.29, True); vis(bolt, 44.29 + 0.1, False); vis(bolt, 44.29 + 0.2, True); vis(bolt, 44.29 + 0.27, False)
setl(44.25, *DARK); setl(44.3, *FLASH); setl(44.38, *DARK); setl(44.48, *FLASH); setl(44.6, *DARK)
for i, (q, a, b) in enumerate(RUN):
    rz0 = face_dir(a[0], a[1], 32, -21); rz1 = face_dir(a[0], a[1], b[0], b[1])
    set_expr(q, 44.32, "O"); hop(q, 44.36 + 0.03 * i, 0.5, 0.35)
    seq(q, "armL", [(43.62, -10, 0, 0), (44.3, -10, 0, 0), (44.42, -170, 25, 0)]); seq(q, "armR", [(43.62, -10, 0, 0), (44.3, -10, 0, 0), (44.42, -170, -25, 0)])
    seq(q, "head", [(43.62, 0, 0, 0), (44.75, 0, 0, 0), (44.9, 0, 0, math.degrees(rz1 - rz0) * 0.4)])
    for f in range(F(44.85), F(45.1) + 1):
        t = (f - 1) / FPS; dkey(q["root"], f, a, (0, 0, rz0 + (rz1 - rz0) * eio((t - 44.85) / 0.25)))
    walk(q, 45.1 + 0.04 * i, 46.22, a, lerp(a, b, 0.55), rz1, 0.18, 45, False, 0.2, 0.15)
sfx(44.29, "thunder"); sfx(44.4, "gasp"); sfx(45.1, "scramble")

# ===== H1 46.22-48.38 then Puff floated up onto the stage =====
stage(46.22, [(puff, (32.0, -15.2, 1.4), 0.0, "neutral"), (leo, (30.6, -13.8, 0), 0.25, "worried"), (baron, (STG[0] + 3.0, STG[1] + 0.2, SZ), FACE_N - 0.6, "smug")])
for f in range(F(46.22), F(48.38) + 1): dkey(rainG, f, (PZ[0], PZ[1], 0), None, (1, 1, 1))
dkey(uring, F(46.22), (STG[0] + 3.0, STG[1] + 0.2, SZ), (0, 0, 0), (0.8, 0.8, 0.8))
float_path(puff, 46.22, 46.8, (32.0, -15.2, 1.4), (32.0, -15.2, 1.4), 0.0)
float_path(puff, 46.81, 48.1, (32.0, -15.2, 1.4), (32.0, -20.6, SZ + 1.5), 0.0, eio, 1.6)
for f in range(F(48.1) + 1, F(48.38) + 1): dkey(puff["root"], f, (32.0, -20.6, SZ + 1.5), (0, 0, FACE_N * eio(((f - 1) / FPS - 48.0) / 0.3) if False else math.pi * eio(((f - 1) / FPS - 48.05) / 0.3)))
set_expr(puff, 46.9, "angry"); set_expr(puff, 48.2, "grin")
seq(puff, "armL", [(46.22, -10, 0, 0), (46.8, -10, 0, 0), (47.1, -90, 0, 0), (48.0, -100, 0, 0)]); seq(puff, "armR", [(46.22, -10, 0, 0), (46.8, -10, 0, 0), (47.1, -90, 0, 0), (48.0, -100, 0, 0)])
seq(leo, "head", [(46.22, 0, 0, 0), (46.8, 0, 0, 0), (47.3, -18, 0, 0), (48.38, -10, 0, 0)])
seq(baron, "armL", [(46.22, -10, 0, 0)]); seq(baron, "armR", [(46.22, -168, -8, 0)]); seq(baron, "head", [(46.22, 0, 0, 0), (47.6, 0, 0, 0), (47.9, 0, 0, -30)])
sfx(46.81, "rise")

# ===== H2 48.38-49.38 Puff: "Wiggle wiggle!" (heroic low angle on the stage) =====
PH = (32.0, -20.6, SZ + 1.5)
stage(48.38, [(puff, PH, math.pi, "grin")])
for f in range(F(48.38), F(49.38) + 1): dkey(rainG, f, (PZ[0], PZ[1], 0), None, (1, 1, 1))
wiggle(puff, 48.4, 49.38, 0.34, 1.35); talk(puff, 48.44, 49.17, 0.09, 2.2)
sparkle("spkH2", 48.5, (PH[0] + 1.0, PH[1] + 0.3, PH[2] + 1.6), 0.9); sparkle("spkH2b", 48.85, (PH[0] - 1.1, PH[1] + 0.3, PH[2] + 1.0), 0.8)
sfx(48.44, "boing"); sfx(48.8, "boing"); sfx(48.5, "chime")

# ===== H3 49.38-53.42 so the whole town wiggled: kids, grandpas, even the mailman =====
ROW = [(KIDS[0], (27.2, -13.6, 0)), (KIDS[1], (28.4, -13.2, 0)), (KIDS[2], (29.6, -13.7, 0)), (crowd[0], (31.0, -13.2, 0)), (GPAS[0], (32.6, -13.6, 0)), (GPAS[1], (34.0, -13.2, 0)),
       (crowd[3], (35.4, -13.6, 0)), (leo, (36.8, -13.3, 0)), (mail, (38.4, -13.5, 0))]
stage(49.38, [(q, p_, face_dir(p_[0], p_[1], 33.0, -19.6), "grin") for q, p_ in ROW])
show(cakeF, 49.38)
for f in range(F(49.38), F(53.42) + 1): dkey(rainG, f, (PZ[0], PZ[1], 0), None, (1, 1, 1))
for i, (q, p_) in enumerate(ROW):
    st = 49.5 + 0.08 * i
    if q in KIDS: st = 49.5; wiggle(q, st, 53.42, 0.36, 1.2, True, i)
    elif q in GPAS: wiggle(q, 49.5, 51.55, 0.5, 0.5, False, i); wiggle(q, 51.6, 53.42, 0.4, 1.3, True, i)
    elif q is mail: wiggle(q, 49.5, 52.7, 0.5, 0.4, False, i); wiggle(q, 52.72, 53.42, 0.36, 1.4, True, i)
    else: wiggle(q, st, 53.42, 0.42, 1.0, True, i)
for q in GPAS: set_expr(q, 51.62, "grin")
sfx(51.02, "boing_s"); sfx(51.62, "boing"); sfx(52.76, "boing_big"); sfx(49.6, "cheer")

# ===== I1 53.42-58.02 we wiggled so hard the clouds wiggled too... and the sun burst out =====
spotsI = [(leo, (30.2, -11.6, 0), 0.1, "grin"), (puff, (33.6, -11.8, 1.5), -0.1, "grin"), (KIDS[0], (28.4, -12.6, 0), 0.3, "grin"), (GPAS[0], (35.4, -12.4, 0), -0.2, "grin"), (crowd[0], (31.9, -13.2, 0), 0.0, "grin")]
stage(53.42, spotsI)
for f in range(F(53.42), F(57.41) + 1): dkey(rainG, f, (PZ[0], PZ[1], 0), None, (1, 1, 1))
for i, (q, *_r) in enumerate(spotsI): wiggle(q, 53.45, 58.02, 0.4, 1.1, True, i * 0.7)
SUNP = (STG[0], STG[1] - 26.0, 19.0)
popin(sunb, 57.41, 1.0, 0.5, SUNP)
for f in range(F(57.41) + 15, F(58.02) + 1): t = (f - 1) / FPS; dkey(sunb, f, SUNP, (0, (t - 57.9) * 0.6, 0), (1, 1, 1))
for q, *_r in spotsI: set_expr(q, 57.45, "O"); set_expr(q, 57.75, "grin")
sfx(55.65, "wobble"); sfx(57.41, "pop_huge"); sfx(57.45, "chime"); sfx(57.6, "cheer")

# ===== I2 58.02-60.05 every umbrella flipped inside out =====
BI = (37.2, -16.6, 0)
stage(58.02, [(baron, BI, face_dir(BI[0], BI[1], 35.2, -12.8), "smug")])
at(sunb, 58.02, OFF)
dkey(uring, F(58.02), BI, (0, 0, 0), (1, 1, 1))
for f in range(F(58.02), F(60.05) + 1): t = (f - 1) / FPS; dkey(uring, f, BI, (0, 0, (t - 58.02) * 0.8), (1, 1, 1))
seq(baron, "armR", [(58.02, -168, -8, 0), (60.05, -168, -8, 0)]); seq(baron, "armL", [(58.02, -20, 0, 0), (58.9, -20, 0, 0), (59.1, -60, 40, 0)])
for f in range(F(58.95), F(59.45) + 1):
    t = (f - 1) / FPS; u = eback((t - 58.95) / 0.35, 2.2); z = 1 - 1.75 * u
    dkey(handUc, f, None, None, (1, 1, z))
    for k, (u_, c_) in enumerate(UR): dkey(c_, f, None, None, (1, 1, 1 - 1.75 * eback((t - 58.95 - 0.02 * (k % 4)) / 0.35, 2.2)))
hat = [o for o in bpy.data.objects if o.name in ("baron_brim", "baron_hat", "baron_band")]
for o in hat:
    for f in range(F(58.02), F(60.05) + 1):
        t = (f - 1) / FPS; h = 0.9 * math.sin(math.pi * clamp01((t - 59.05) / 0.55)); base = {"baron_brim": 0.8, "baron_hat": 1.22, "baron_band": 0.92}[o.name]
        dkey(o, f, (0, 0, base + h), (0, math.radians(25) * math.sin(math.pi * clamp01((t - 59.05) / 0.55)), 0))
set_expr(baron, 59.08, "O")
bkey(baron, 59.0); bkey(baron, 59.1, 0, 1.1, -8); bkey(baron, 59.35, 0, 0.95, 3); bkey(baron, 59.6, 0, 1)
sfx(58.9, "whoosh"); sfx(59.05, "flip"); sfx(59.12, "boing_s")

# ===== I3 60.05-62.78 "My beautiful umbrellas!" =====
stage(60.05, [(baron, BI, face_dir(BI[0], BI[1], 36.6, -13.9), "cry")])
for f in range(F(60.05), F(62.78) + 1): t = (f - 1) / FPS; dkey(uring, f, BI, (0, 0, (t - 58.02) * 0.8), (1, 1, 1))
for o in hat: base = {"baron_brim": 0.8, "baron_hat": 1.22, "baron_band": 0.92}[o.name]; dkey(o, F(60.05), (0, 0, base), (0, 0, 0))
vis(baron["tears"], 60.05, True); vis(baron["tears"], 62.78, False)
talk(baron, 60.13, 62.52, 0.13, 1.6)
seq(baron, "armR", [(60.05, -150, -8, 0), (62.78, -140, -8, 0)]); seq(baron, "armL", [(60.05, -40, 30, 0), (61.0, -120, 20, 0), (61.6, -100, 20, 0), (62.78, -110, 25, 0)])
seq(baron, "head", [(60.05, -10, 0, 0), (60.6, -24, 0, 6), (61.5, -20, 0, -6), (62.3, 10, 0, 0), (62.78, 12, 0, 0)])
bkey(baron, 60.05); bkey(baron, 61.5, -0.05, 0.94, 4); bkey(baron, 62.2, -0.1, 0.9, 8); bkey(baron, 62.78, -0.12, 0.9, 10)
for f in range(F(60.05), F(62.78) + 1):
    t = (f - 1) / FPS
    for o in baron["tears"]: dkey(o, f, (o.location.x, -0.367, 0.3 - 0.06 * ((t * 2.2) % 1)), None, (1, 1, 1 + 0.5 * ((t * 2.2) % 1)))
sfx(60.13, "wah")

# ===== J1 62.78-64.88 I won the golden weather remote =====
CR_J = [(crowd[0], (29.4, -15.4, 0), face_dir(29.4, -15.4, 32, -21), "grin"), (crowd[3], (35.0, -15.6, 0), face_dir(35, -15.6, 32, -21), "grin"), (KIDS[0], (27.6, -16.6, 0), face_dir(27.6, -16.6, 32, -21), "grin"), (GPAS[1], (36.6, -16.8, 0), face_dir(36.6, -16.8, 32, -21), "grin")]
stage(62.78, [(leo, LS, FACE_N, "grin"), (puff, (29.6, -19.8, SZ + 1.3), FACE_N + 0.4, "grin")] + CR_J)
show(remoteH, 62.78)
at(rbow, 62.78, (STG[0], STG[1] - 4.8, 0.2), (0, 0, 0), (1, 1, 1))
seq(leo, "armR", [(62.78, -70, 0, 0), (63.3, -70, 0, 0), (63.53, -178, -5, 0), (63.8, -165, -5, 0), (64.88, -170, -5, 0)])
seq(leo, "armL", [(62.78, -20, 0, 0), (63.4, -20, 0, 0), (63.6, -150, 35, 0), (64.88, -150, 30, 0)])
bkey(leo, 63.3); bkey(leo, 63.42, -0.1, 0.86); bkey(leo, 63.56, 0.3, 1.1); bkey(leo, 63.85, 0, 0.95); bkey(leo, 64.05, 0, 1)
for q, *_r in CR_J: hop(q, 63.6 + 0.07 * CR_J.index((q, *_r)), 0.5, 0.4); seq(q, "armL", [(62.78, -10, 0, 0), (63.5, -10, 0, 0), (63.7, -165, 20, 0)]); seq(q, "armR", [(62.78, -10, 0, 0), (63.5, -10, 0, 0), (63.7, -165, -20, 0)])
hop(puff, 63.6, 0.7, 0.45)
sparkle("spkJ1", 63.6, (LS[0] - 0.7, LS[1] + 0.3, SZ + 4.4), 1.3); sparkle("spkJ1b", 64.25, (LS[0] + 1.2, LS[1] + 0.3, SZ + 3.4), 1.0)
burst("bstJ1", 63.6, (LS[0], LS[1], SZ + 4.0), 1.6, 16, BAL[1:] + [SPK], 0.8, 0.1)
sfx(63.53, "chime"); sfx(63.6, "cheer"); sfx(64.25, "ding_big")

# ===== K1 64.88-67.15 but when I pressed the big red button... (over the shoulder) =====
stage(64.88, [(leo, LS, FACE_N, "smile")])
show(remoteH, 64.88)
seq(leo, "armR", [(64.88, -80, 0, 0), (67.15, -82, 0, 0)])
seq(leo, "armL", [(64.88, -30, 0, 0), (65.4, -30, 0, 0), (65.75, -82, 0, 32), (66.3, -84, 0, 36), (66.46, -86, 0, 40), (66.7, -84, 0, 36)])
seq(leo, "head", [(64.88, -20, 0, 0), (67.15, -24, 0, 0)])
for f, y in ((F(66.40), 0.16), (F(66.46), 0.08), (F(66.62), 0.11), (F(66.8), 0.16)): dkey(rbtnH, f, (0, y, 0.33))
for f in range(F(66.40), F(66.8) + 1):
    t = (f - 1) / FPS; y = 0.16 - 0.08 * math.sin(math.pi * clamp01((t - 66.4) / 0.4)); dkey(rbtnH, f, (0, y, 0.33))
set_expr(leo, 66.0, "grin"); set_expr(leo, 66.7, "O")
sparkle("spkK1", 66.48, (LS[0] - 0.8, LS[1] + 1.2, SZ + 1.9), 0.5)
sfx(65.6, "boop"); sfx(66.46, "click"); sfx(66.55, "rise")

# ===== K2 67.15-68.65 the clouds opened =====
CAM_K = (32.0, -10.0, 1.2)
dvec = (Vector(CAM_K) - Vector(EYE)).normalized(); QR = dvec.to_track_quat("Y", "Z").to_euler()
stage(67.15, [(leo, (31.0, -12.6, 0), 0.0, "O"), (puff, (33.1, -12.8, 1.6), 0.0, "O")])
for q in (leo, puff): seq(q, "head", [(67.15, -30, 0, 0), (68.65, -35, 0, 0)])
seq(leo, "armL", [(67.15, -20, 0, 0), (67.8, -20, 0, 0), (68.0, -60, 40, 0)]); seq(leo, "armR", [(67.15, -40, 0, 0), (68.65, -40, 0, 0)])
show(remoteH, 67.15)
HC = Vector(EYE) + dvec * 6.0
for f in range(F(67.15), F(71.52) + 1):
    t = (f - 1) / FPS; r = 3.0 + 13.0 * eout((t - 67.7) / 0.9) if t > 67.7 else 3.0 + 0.4 * math.sin(t * 9) * (t > 67.3)
    dkey(hole, f, tuple(HC), QR, (1, 1, 1))
    for k, (o, a) in enumerate(HOLE): dkey(o, f, (r * math.cos(a + 0.05 * t), 0.4 * math.sin(k), r * math.sin(a + 0.05 * t)), None, None)
    dkey(eyeG, f, EYE, QR, (1.55, 1.55, 1.55))
setl(67.2, *LIT); setl(67.8, 1.6, 0.6, 1.8, 0.45, 0.6, (0.2, 0.25, 0.6))
sfx(67.2, "rumble_s"); sfx(67.76, "whoosh_big")

# ===== K3 68.65-71.52 and a giant eye looked down at us =====
stage(68.65, [(leo, (31.0, -12.6, 0), 0.0, "O"), (puff, (33.1, -12.8, 1.6), 0.0, "O")])
for q in (leo, puff): seq(q, "head", [(68.65, -35, 0, 0), (71.52, -38, 0, 0)])
seq(leo, "armL", [(68.65, -60, 40, 0)]); seq(leo, "armR", [(68.65, -40, 0, 0)]); show(remoteH, 68.65)
for f in range(F(67.15), F(71.52) + 1):
    t = (f - 1) / FPS
    look = math.radians(38) * (1 - eio((t - 70.0) / 0.3)) if t < 70.3 else 0.0
    sweep = math.radians(10) * math.sin((t - 68.6) * 1.5) * (t < 70.0)
    rx = math.radians(-12) * (1 - eio((t - 70.0) / 0.3)) if t < 70.3 else 0.0
    blink = 1.0
    for bt in (69.55,):
        if bt <= t < bt + 0.2: blink = 0.08 + 0.92 * abs((t - bt) / 0.1 - 1)
    dkey(eyeb, f, (0, 0, 0), (rx, 0, look + sweep), (1, 1, blink))
set_expr(leo, 70.1, "worried"); set_expr(puff, 70.1, "worried")
bkey(leo, 70.05); bkey(leo, 70.15, 0, 0.9); bkey(leo, 70.4, 0, 0.95)
sfx(69.5, "sting_s"); sfx(70.07, "sting_big")
json.dump(sorted(EV, key=lambda e: e["t"]), open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])) if sys.argv[0].endswith(".py") else ".", "events.json"), "w"), indent=0)

# ---------- cameras: (start, end, keys[(t, loc, target)], lens) ----------
SHOTS = {
    "A1": (0.0, 3.40, [(0, (32.55, -16.3, 2.3), (32.0, -21.0, 3.15)), (1.7, (32.45, -16.55, 2.3), (32.0, -21.0, 3.25)), (3.4, (32.4, -16.2, 2.2), (32.0, -21.0, 4.0))], 26),
    "A2": (3.40, 7.20, [(3.4, (36.7, -15.1, 2.8), (34.0, -20.0, 2.3)), (5.3, (36.5, -15.4, 2.7), (34.0, -20.0, 2.3)), (7.2, (36.2, -15.8, 2.7), (34.2, -20.1, 2.5))], 26),
    "B1": (7.20, 9.60, [(7.2, (30.9, -7.0, 2.4), (30.75, -12.1, 2.7)), (8.2, (30.9, -7.2, 2.25), (30.75, -12.1, 2.25)), (9.6, (30.95, -7.5, 2.2), (30.75, -12.1, 2.2))], 26),
    "B2": (9.60, 10.55, [(9.6, (31.65, -9.8, 0.9), (31.45, -12.25, 2.05)), (10.55, (31.7, -10.0, 0.95), (31.45, -12.25, 2.15))], 26),
    "B3": (10.55, 12.90, [(10.55, (30.25, -9.4, 2.45), (30.2, -12.2, 2.35)), (12.9, (30.3, -9.8, 2.45), (30.3, -12.2, 2.4))], 30),
    "C1": (12.90, 15.00, [(12.9, (33.4, -15.0, 2.5), (32.0, -20.6, 2.2)), (14.4, (33.3, -15.3, 2.3), (32.0, -19.6, 1.3)), (15.0, (33.2, -15.5, 2.2), (32.0, -19.3, 1.1))], 24),
    "C2": (15.00, 16.85, [(15.0, (33.6, -13.9, 2.3), (32.0, -20.5, 2.4)), (16.85, (33.3, -14.6, 2.5), (32.0, -20.6, 3.0))], 24),
    "C3": (16.85, 17.80, [(16.85, (33.7, -23.3, 3.1), (33.2, -18.7, 2.2)), (17.8, (33.65, -23.1, 3.05), (33.2, -18.7, 2.25))], 26),
    "D1": (17.80, 21.62, [(17.8, (32.4, -14.8, 1.1), (32.0, -21.0, 2.6)), (19.6, (32.5, -14.4, 1.2), (32.0, -21.0, 3.0)), (21.62, (32.7, -13.3, 1.4), (32.0, -21.0, 4.0))], 22),
    "D2": (21.62, 23.65, [(21.62, (28.0, -9.8, 4.2), (27.7, -19.5, 2.4)), (23.65, (28.4, -10.2, 4.4), (27.8, -19.5, 2.6))], 20),
    "E1": (23.65, 27.35, [(23.65, (32.6, -14.6, 1.9), (32.4, -21.0, 2.4)), (25.5, (32.2, -14.9, 1.95), (32.0, -21.0, 2.5)), (27.35, (31.8, -15.0, 2.1), (31.5, -21.0, 3.2))], 24),
    "E2": (27.35, 29.60, [(27.35, (37.4, -5.6, 2.4), (37.5, -10.5, 2.4)), (28.4, (38.3, -5.8, 2.5), (38.4, -10.4, 2.6)), (29.6, (38.45, -6.2, 2.5), (38.4, -10.4, 2.5))], 26),
    "F1": (29.60, 31.30, [(29.6, (30.6, -7.0, 1.2), (31.8, -18.0, 4.8)), (31.3, (30.9, -6.6, 1.1), (31.8, -18.0, 6.2))], 20),
    "F2": (31.30, 34.55, [(31.3, (38.8, -13.4, 0.6), (43.2, -15.0, 2.7)), (32.9, (38.6, -13.6, 0.6), (42.4, -15.0, 2.9)), (34.55, (38.4, -13.9, 0.65), (41.2, -15.0, 3.1))], 22),
    "F3": (34.55, 39.80, [(34.55, (38.5, -14.3, 1.5), (40.9, -15.0, 3.1)), (37.2, (38.7, -14.1, 1.4), (40.9, -15.0, 3.2)), (39.8, (38.3, -14.5, 1.2), (40.9, -15.0, 3.9))], 26),
    "G1": (39.80, 43.62, [(39.8, (31.2, -11.2, 2.6), (32.1, -21.0, 2.7)), (41.8, (31.6, -11.5, 2.7), (32.1, -21.0, 2.7)), (43.62, (31.4, -11.9, 2.6), (31.9, -20.0, 2.5))], 24),
    "G2": (43.62, 46.22, [(43.62, (32.0, -6.4, 3.7), (32.0, -16.0, 2.6)), (44.4, (32.05, -6.3, 3.75), (32.0, -16.0, 2.65)), (46.22, (32.2, -5.6, 4.0), (32.0, -15.0, 2.3))], 22),
    "H1": (46.22, 48.38, [(46.22, (32.7, -11.2, 2.0), (32.0, -15.5, 2.0)), (47.3, (32.6, -11.6, 2.4), (32.0, -18.0, 2.6)), (48.38, (32.5, -12.4, 2.7), (32.0, -20.6, 2.6))], 26),
    "H2": (48.38, 49.38, [(48.38, (32.0, -17.4, 1.0), (32.0, -20.6, 2.5)), (49.38, (32.05, -17.2, 0.95), (32.0, -20.6, 2.65))], 22),
    "H3": (49.38, 53.42, [(49.38, (28.6, -19.0, 2.4), (28.6, -13.4, 1.5)), (51.4, (32.4, -19.2, 2.5), (32.4, -13.4, 1.6)), (53.42, (37.0, -19.0, 2.5), (37.6, -13.4, 1.8))], 24),
    "I1": (53.42, 58.02, [(53.42, (32.0, -7.4, 1.0), (32.0, -18.0, 9.0)), (55.6, (32.2, -7.6, 0.95), (32.0, -18.0, 10.0)), (58.02, (32.4, -7.8, 1.0), (32.0, -20.0, 12.0))], 18),
    "I2": (58.02, 60.05, [(58.02, (34.4, -11.3, 2.9), (37.1, -16.6, 2.6)), (60.05, (34.7, -11.6, 3.0), (37.1, -16.6, 2.9))], 24),
    "I3": (60.05, 62.78, [(60.05, (36.55, -14.15, 3.0), (37.15, -16.6, 2.85)), (62.78, (36.5, -14.4, 2.85), (37.15, -16.6, 2.65))], 30),
    "J1": (62.78, 64.88, [(62.78, (32.6, -14.0, 1.6), (32.0, -21.0, 3.0)), (64.88, (32.4, -14.9, 1.9), (32.0, -21.2, 3.6))], 22),
    "K1": (64.88, 67.15, [(64.88, (30.85, -22.75, 3.35), (31.3, -19.9, 2.55)), (66.4, (30.95, -22.55, 3.25), (31.3, -19.9, 2.5)), (67.15, (31.0, -22.4, 3.2), (31.3, -19.9, 2.5))], 30),
    "K2": (67.15, 68.65, [(67.15, CAM_K, (32.0, -55.0, 22.0)), (68.65, (32.1, -10.4, 1.15), tuple(EYE))], 26),
    "K3": (68.65, DUR, [(68.65, (32.2, -10.6, 1.4), tuple(EYE)), (DUR, (32.1, -11.2, 1.35), tuple(Vector(EYE) + Vector((0, 0, -1.5))))], 34),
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
