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
# ================= EPISODE: IN THIS TOWN, THE BIGGEST BUBBLE WINS THE CANDY FACTORY =================
import json
DUR = 68.20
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
TEAL = mat("jaceS", (0.05, 0.72, 0.78)); PURPP = mat("jaceP", (0.42, 0.18, 0.78)); BLKH = mat("blkh", (0.05, 0.04, 0.03))
RED = mat("red", (0.9, 0.08, 0.1)); WHT = mat("wht", (0.97, 0.97, 0.95)); BLK = mat("blkc", (0.04, 0.04, 0.05))
COACH = mat("beanS", (0.2, 0.32, 0.95)); BROWNH = mat("brownh", (0.35, 0.18, 0.06)); GINGER = mat("ginger", (0.95, 0.45, 0.1))
SUIT = mat("chewS", (0.08, 0.42, 0.28)); CAPER = mat("capeR", (0.85, 0.05, 0.12)); PALE = mat("pale", (1.0, 0.86, 0.75))
SKIN2 = mat("skin2", (0.68, 0.45, 0.3)); SKIN3 = mat("skin3", (0.42, 0.26, 0.16)); BLOND = mat("blond", (1.0, 0.82, 0.35))
GRAYH = mat("grayh", (0.86, 0.86, 0.9)); LAV = mat("lav", (0.7, 0.55, 0.95)); PINKC = mat("pinkc", (1.0, 0.6, 0.75))
GUM = mat("gum", (1.0, 0.36, 0.68), rough=0.16, emit=0.12, ecol=(1.0, 0.4, 0.7), spec=0.8)
GUM2 = mat("gum2", (0.98, 0.25, 0.58), rough=0.2, spec=0.7)
CHGUM = mat("chgum", (0.55, 0.25, 0.95), rough=0.16, emit=0.1, ecol=(0.6, 0.3, 1.0), spec=0.8)   # the Count's purple bubble

# ---------- cast ----------
jace = char("jace", TEAL, PURPP, SKIN2, shoe=mat("shoeW", (0.95, 0.95, 0.95))); face(jace, "smile"); hair(jace, BLKH, "short")
for k, (x, z) in enumerate([(-0.25, 0.9), (0.0, 0.95), (0.25, 0.9), (-0.12, 0.98), (0.14, 0.99)]):
    ball(f"jace_curl{k}", (x, 0.02, z), 0.17, BLKH, jace["head"], sub=1)
box("jace_band", (0, 0, 0.66), (0.78, 0.74, 0.1), RED, jace["head"])
box("jace_hood", (0, 0.33, 1.98), (0.9, 0.2, 0.3), TEAL, jace["body"]); box("jace_pocket", (0, -0.27, 1.25), (0.62, 0.04, 0.28), mat("jaceS2", (0.03, 0.6, 0.66)), jace["body"])
for sx in (-0.12, 0.12): box(f"jace_str{sx}", (sx, -0.27, 1.75), (0.04, 0.03, 0.3), WHT, jace["body"])

bean = char("bean", COACH, COACH, PALE, shoe=RED, scale=0.68, hs=1.18); face(bean, "grin", big=1.3); hair(bean, BROWNH, "fringe")
for sx in (-0.45, 0.45): ball(f"bean_bun{sx}", (sx, 0.08, 0.7), 0.2, BROWNH, bean["head"], sub=2)
box("bean_cap", (0, 0.03, 0.82), (0.8, 0.76, 0.14), RED, bean["head"]); box("bean_capb", (0, 0.5, 0.77), (0.55, 0.32, 0.05), RED, bean["head"])
for sx in (-0.52, 0.52): box(f"bean_stripe{sx}", (sx * 0.98, 0, 1.5), (0.04, 0.54, 1.0), WHT, bean["body"])
cyl("bean_whistle", (0.18, -0.3, 1.7), 0.08, 0.18, C["silver"], bean["body"], rot=R(0, 90, 0), n=10)
box("bean_cord", (0.0, -0.27, 1.88), (0.42, 0.03, 0.03), RED, bean["body"])
for sx in (-0.2, 0.2): box(f"bean_frk{sx}", (sx, -0.364, 0.33), (0.05, 0.01, 0.05), mat("freck", (0.85, 0.45, 0.35)), bean["head"])
clip = empty("clip", (0, 0, 0), bean["handL"]); box("clip_b", (0, -0.25, -0.1), (0.55, 0.06, 0.7), mat("clipB", (0.6, 0.38, 0.18)), clip)
box("clip_p", (0, -0.29, -0.12), (0.45, 0.02, 0.5), WHT, clip); box("clip_c", (0, -0.3, 0.22), (0.25, 0.05, 0.1), C["silver"], clip)

count = char("count", SUIT, BLK, PALE, shoe=BLK, scale=1.12); face(count, "smug"); hair(count, BLKH)
box("count_peak", (0, -0.33, 0.68), (0.16, 0.06, 0.22), BLKH, count["head"], rot=(0, math.radians(45), 0))
box("count_capeB", (0, 0.32, 1.15), (1.3, 0.1, 1.9), BLK, count["body"]); box("count_capeL", (0, 0.27, 1.15), (1.22, 0.04, 1.8), CAPER, count["body"])
for sx in (-0.42, 0.42): box(f"count_col{sx}", (sx, 0.1, 2.25), (0.3, 0.5, 0.6), CAPER, count["body"], rot=(0, math.radians(-20 if sx < 0 else 20), 0))
cyl("count_medal", (0, -0.29, 1.6), 0.16, 0.04, C["gold"], count["body"], rot=R(90, 0, 0)); box("count_chain", (0, -0.27, 1.82), (0.5, 0.03, 0.05), C["gold"], count["body"])
box("count_goat", (0, -0.37, 0.07), (0.14, 0.04, 0.16), BLKH, count["head"])

teach = char("teach", LAV, mat("teachP", (0.25, 0.2, 0.4)), SKIN3); face(teach, "neutral"); hair(teach, mat("teachH", (0.12, 0.07, 0.04)))
ball("teach_bun", (0, 0.25, 0.95), 0.22, mat("teachH", (0.12, 0.07, 0.04)), teach["head"], sub=2)
for sx in (-0.16, 0.16): box(f"teach_gl{sx}", (sx, -0.375, 0.45), (0.24, 0.02, 0.22), C["black"], teach["head"]); box(f"teach_gli{sx}", (sx, -0.385, 0.45), (0.18, 0.02, 0.16), mat("glass", (0.8, 0.95, 1.0), rough=0.05), teach["head"])
hw = empty("hw", (0, 0, 0), teach["handR"]); box("hw_p", (0, -0.25, -0.15), (0.6, 0.02, 0.8), WHT, hw)
for k in range(4): box(f"hw_l{k}", (0, -0.265, 0.1 - k * 0.15), (0.45, 0.01, 0.04), mat("ink", (0.2, 0.3, 0.8)), hw)

# shadowy stranger inside the cliffhanger bubble (no face, glowing eyes)
SHD = mat("shadowM", (0.02, 0.02, 0.03), rough=0.6)
stranger = char("strg", SHD, SHD, SHD, shoe=SHD, scale=1.0)
EYEG = mat("eyeglow", (1.0, 1.0, 0.85), emit=6.0)
strg_eyes = [box(f"strg_eye{sx}", (sx, -0.362, 0.45), (0.16, 0.03, 0.09), EYEG, stranger["head"]) for sx in (-0.16, 0.16)]
stranger["faces"] = {}; stranger["mouths"] = []

CR_S = [(0.95, 0.25, 0.55), (0.98, 0.85, 0.2), (0.55, 0.3, 0.9), (0.2, 0.8, 0.5), (0.95, 0.5, 0.15), (0.3, 0.45, 0.95), (0.9, 0.2, 0.25), (0.2, 0.7, 0.95)]
HAIRS = [BROWNH, BLOND, BLKH, GINGER]
SKINS = [C["skin"], SKIN2, SKIN3, PALE]
crowd = []
for i, sc in enumerate(CR_S):
    kind = "gran" if i in (1, 4) else ("baby" if i in (2, 6) else "adult")
    if kind == "baby":
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat(f"crS{i}", sc), SKINS[i % 4], shoe=mat(f"crS{i}", sc), scale=0.5, hs=1.4); face(q, "smile", big=1.2)
        box(f"cr{i}_tuft", (0, 0, 0.8), (0.14, 0.14, 0.22), BLOND, q["head"])
    elif kind == "gran":
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat("granP", (0.45, 0.35, 0.55)), SKINS[(i + 1) % 4], scale=0.9); face(q, "smile"); hair(q, GRAYH)
        ball(f"cr{i}_bun", (0, 0.2, 0.95), 0.24, GRAYH, q["head"], sub=2)
        for sx in (-0.16, 0.16):
            for dx, dz, ww, hh in ((0, 0.11, 0.24, 0.03), (0, -0.11, 0.24, 0.03), (-0.11, 0, 0.03, 0.22), (0.11, 0, 0.03, 0.22)):
                box(f"cr{i}_gl{sx}{dx}{dz}", (sx + dx, -0.38, 0.45 + dz), (ww, 0.02, hh), C["gold"], q["head"])
    else:
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat(f"crP{i}", (0.15 + 0.1 * (i % 3), 0.15, 0.3)), SKINS[i % 4]); face(q, "smile"); hair(q, HAIRS[i % 4], "fringe" if i % 2 else "short")
    q["kind"] = kind; crowd.append(q)
GRANS = [q for q in crowd if q["kind"] == "gran"]; BABIES = [q for q in crowd if q["kind"] == "baby"]

# ---------- Mister Waffles (dog) ----------
TAN = mat("tan", (0.85, 0.58, 0.3)); TAN2 = mat("tan2", (0.6, 0.36, 0.16))
dog = dict(name="dog"); dog["root"] = empty("dog", OFF); dog["body"] = empty("dog_body", (0, 0, 0), dog["root"])
box("dog_torso", (0, 0, 0.75), (0.7, 1.4, 0.6), TAN, dog["body"])
dog["head"] = empty("dog_headp", (0, -0.75, 1.05), dog["body"])
box("dog_head", (0, -0.15, 0.15), (0.62, 0.6, 0.55), TAN, dog["head"]); box("dog_snout", (0, -0.5, 0.02), (0.36, 0.3, 0.28), mat("tan3", (0.97, 0.85, 0.65)), dog["head"])
box("dog_nose", (0, -0.66, 0.1), (0.14, 0.04, 0.1), C["black"], dog["head"])
for sx in (-0.15, 0.15):
    box(f"dog_eye{sx}", (sx, -0.452, 0.25), (0.09, 0.03, 0.12), C["black"], dog["head"]); box(f"dog_eyew{sx}", (sx + 0.02, -0.47, 0.28), (0.035, 0.01, 0.04), WHITE, dog["head"])
    box(f"dog_ear{sx}", (sx * 2.2, -0.05, 0.15), (0.12, 0.3, 0.45), TAN2, dog["head"], rot=(0, math.radians(-15 if sx < 0 else 15), 0))
dog_tongue = box("dog_tongue", (0.05, -0.62, -0.15), (0.13, 0.05, 0.18), mat("tongue", (0.95, 0.35, 0.4)), dog["head"])
dog["tail"] = empty("dog_tailp", (0, 0.68, 0.95), dog["body"]); box("dog_tail", (0, 0.15, 0.25), (0.14, 0.14, 0.55), TAN2, dog["tail"], rot=(math.radians(-30), 0, 0))
box("dog_collar", (0, -0.62, 0.92), (0.66, 0.2, 0.62), RED, dog["body"])
for k, (sx, sy) in enumerate([(-0.22, -0.5), (0.22, -0.5), (-0.22, 0.5), (0.22, 0.5)]):
    lp = empty(f"dog_leg{k}", (sx, sy, 0.55), dog["body"]); box(f"dog_legm{k}", (0, 0, -0.27), (0.2, 0.2, 0.55), TAN, lp); dog[f"leg{k}"] = lp
# pink gum coat (shown after bubble three)
dcoat = empty("dog_coat", (0, 0, 0), dog["body"]); dcoat["dense"] = 1
box("dogc_t", (0, 0, 0.78), (0.78, 1.48, 0.62), GUM, dcoat)
dcoat_h = empty("dog_coath", (0, 0, 0), dog["head"]); dcoat_h["dense"] = 1
box("dogc_h", (0, -0.1, 0.22), (0.68, 0.6, 0.45), GUM, dcoat_h)
for k in range(5): ball(f"dogc_d{k}", (-0.3 + 0.15 * k, -0.35 + 0.17 * (k % 3), 0.5), 0.12, GUM, dcoat, sub=1, scale=(1, 1, 1.6))
put_ = None
def dog_put(t, loc, rz=0.0): dkey(dog["root"], F(t), loc, (0, 0, rz))
def dog_trot(t0, t1, a, b, rz, step=0.18):
    T = t1 - t0
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; u = clamp01((t - t0) / T); s = u * u * (3 - 2 * u) if T > 0.8 else u
        dkey(dog["root"], f, lerp(a, b, s), (0, 0, rz))
        ph = (t - t0) / step * math.pi; w = min(1, (t - t0) / 0.2, (t1 - t) / 0.2); w = max(0, w)
        for k, sg in enumerate((1, -1, -1, 1)):
            o = dog[f"leg{k}"]; o.rotation_euler = R(35 * math.sin(ph) * sg * w, 0, 0); o.keyframe_insert("rotation_euler", frame=f)
        bd = dog["body"]; bd.location = (0, 0, 0.06 * abs(math.sin(ph)) * w); bd.keyframe_insert("location", frame=f)
def dog_wag(t0, t1, amp=35, per=0.22):
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; o = dog["tail"]; o.rotation_euler = R(0, amp * math.sin(2 * math.pi * t / per), 0); o.keyframe_insert("rotation_euler", frame=f)
osc(dog["head"], "rotation_euler", 2, 0.06, 2.7, 1.0); osc(dog["body"], "location", 2, 0.012, 1.1, 0.3)
dkey(dog["root"], 1, OFF, (0, 0, 0))

CAST = [jace, bean, count, teach, stranger] + crowd
for i, q in enumerate(CAST): put(q, 0, OFF); idle(q, i)
for i, q in enumerate([jace, bean, count, teach] + crowd): blinks(q, i * 7 + 1)

# ---------- bubbles ----------
def mouth_bubble(p, name, m=GUM):
    """empty on the mouth; scale s = bubble radius (sphere grows outward from the lips)"""
    e = empty(name, (0, -0.36, 0.22), p["head"]); e["dense"] = 1
    ball(name + "_m", (0, -0.92, 0), 1.0, m, e, sub=3); dkey(e, 1, None, None, (0.001,) * 3)
    return e
jb = mouth_bubble(jace, "jbub"); bb = mouth_bubble(bean, "bbub")
crowd_b = [mouth_bubble(q, f"cbub{i}") for i, q in enumerate(crowd)]
dog_b = empty("dbub", (0, -0.55, 0.0), dog["head"]); dog_b["dense"] = 1; ball("dbub_m", (0, -0.92, 0), 1.0, GUM, dog_b, sub=3); dkey(dog_b, 1, None, None, (0.001,) * 3)
# face splat + pink eyebrows on Jace
splat = empty("splat", (0, 0, 0), jace["head"]); splat["dense"] = 1
box("splat_f", (0, -0.385, 0.38), (0.8, 0.05, 0.62), GUM, splat)
for k, (x, z) in enumerate([(-0.3, 0.05), (0.05, 0.0), (0.28, 0.08), (-0.1, 0.72), (0.3, 0.7)]): ball(f"splat_b{k}", (x, -0.4, z), 0.12, GUM, splat, sub=1, scale=(1, 0.5, 1.5))
brows = empty("pbrows", (0, 0, 0), jace["head"]); brows["dense"] = 1
for sx in (-0.16, 0.16): box(f"pbrow{sx}", (sx, -0.37, 0.62), (0.22, 0.04, 0.08), GUM, brows)
# free bubbles (big ones): empty with unit sphere, scale = radius
def free_bubble(name, m=GUM):
    e = empty(name, OFF); e["dense"] = 1; ball(name + "_m", (0, 0, 0), 1.0, m, e, sub=4); return e
big1 = free_bubble("big1"); bigC = free_bubble("bigC", CHGUM); bigT = free_bubble("bigT")
GLASSG = mat("glassgum", (1.0, 0.45, 0.75), rough=0.08, spec=0.9)
nt_ = GLASSG.node_tree.nodes.get("Principled BSDF"); nt_.inputs["Alpha"].default_value = 0.42
nt_.inputs["Emission Color"].default_value = (1.0, 0.5, 0.8, 1); nt_.inputs["Emission Strength"].default_value = 0.25
try: GLASSG.surface_render_method = "BLENDED"
except Exception: GLASSG.blend_method = "BLEND"
try: GLASSG.use_backface_culling = False
except Exception: pass
bigX = free_bubble("bigX", GLASSG)
for o in bigX.children: o.visible_shadow = False
# gum ball everyone sticks together (held by Jace)
gball = empty("gball", (0, 0, 0), jace["handR"]); gball["dense"] = 1; ball("gball_m", (0.74, -0.35, 0.05), 0.55, GUM, gball, sub=2, scale=(1, 1, 0.9))
dkey(gball, 1, None, None, (0.001,) * 3)
# goo blobs on the Count + machine after his bubble pops
GOO = []
def goo_on(parent, pts, base="goo"):
    e = empty(base, (0, 0, 0), parent); e["dense"] = 1
    for k, (x, y, z, r) in enumerate(pts): ball(f"{base}_{k}", (x, y, z), r, CHGUM, e, sub=2, scale=(1, 1, 0.75))
    dkey(e, 1, None, None, (0.001,) * 3); GOO.append(e); return e
goo_c = goo_on(count["body"], [(0, -0.3, 1.5, 0.55), (0.4, -0.2, 2.0, 0.4), (-0.45, -0.2, 1.1, 0.42), (0.1, -0.25, 0.7, 0.45), (-0.3, -0.25, 2.1, 0.35)], "gooc")
goo_h = goo_on(count["head"], [(0.15, -0.3, 0.85, 0.4), (-0.25, -0.2, 0.75, 0.3), (0.3, -0.1, 0.3, 0.22)], "gooh")
goo_a = goo_on(count["armR"], [(0, -0.1, -0.6, 0.35)], "gooa")
# golden keys
keys = empty("keys", (0, 0, 0), jace["handR"]); keys["dense"] = 1
KG = mat("keygold", (1.0, 0.75, 0.15), rough=0.18, emit=0.25)
cyl("keys_ring", (0, -0.1, -0.25), 0.2, 0.05, KG, keys, rot=R(90, 0, 0), n=16)
for k, ax in enumerate((-0.12, 0.14)):
    kk = empty(f"key{k}", (ax, -0.12, -0.45), keys); kk.rotation_euler = R(0, math.radians(-20 + 40 * k), 0)
    box(f"key{k}_s", (0, 0, -0.35), (0.08, 0.05, 0.7), KG, kk); box(f"key{k}_t", (0.1, 0, -0.62), (0.14, 0.05, 0.08), KG, kk); box(f"key{k}_t2", (0.1, 0, -0.45), (0.1, 0.05, 0.07), KG, kk)
    cyl(f"key{k}_h", (0, 0, 0.05), 0.13, 0.05, KG, kk, rot=R(90, 0, 0), n=12)
dkey(keys, 1, None, None, (0.001,) * 3); dkey(clip, 1, None, None, (0.001,) * 3); dkey(hw, 1, None, None, (0.001,) * 3)
for o in (splat, brows, dcoat, dcoat_h): dkey(o, 1, None, None, (0.001,) * 3)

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
# pink pop burst: little gum droplets flying out from a point
def burst(name, t, loc, s=1.0, n=10, m=GUM, dur=0.5):
    e = empty(name, OFF); e["dense"] = 1; rb = random.Random(len(name) * 7 + int(t * 10)); bl = []
    for k in range(n):
        d = Vector((rb.uniform(-1, 1), rb.uniform(-1, 1), rb.uniform(-0.3, 1))).normalized()
        o = ball(f"{name}_{k}", (0, 0, 0), 0.12 * rb.uniform(0.7, 1.4), m, e, sub=1); bl.append((o, d))
    dkey(e, F(t) - 1, OFF, None, (0.01,) * 3)
    for f in range(F(t), F(t + dur) + 1):
        u = ((f - 1) / FPS - t) / dur; dkey(e, f, loc, None, (s,) * 3)
    dkey(e, F(t + dur) + 1, OFF, None, (0.01,) * 3)
    for o, d in bl:
        o["dense"] = 1
        for f in range(F(t), F(t + dur) + 1):
            u = ((f - 1) / FPS - t) / dur; r = 2.2 * eout(u)
            dkey(o, f, (d.x * r, d.y * r, d.z * r - 1.2 * u * u), None, (max(0.001, 1 - u ** 2),) * 3)

def text3d(name, body, loc, size, m, rot=(90, 0, 0), parent=None, extrude=0.03):
    bpy.ops.object.text_add(location=loc); tx = bpy.context.active_object; tx.name = name
    tx.data.body = body; tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"; tx.data.size = size; tx.data.extrude = extrude
    tx.rotation_euler = R(*rot); tx.data.materials.append(m)
    if parent: tx.parent = parent; tx.location = loc
    return tx

# ---------- set: plaza + candy factory ----------
CP = (28.0, -14.5); FT = (36.5, -15.5); FAC = (33.0, -32.5); FRONT = -27.9; CAFE = (19.0, -11.5); WT = (52.5, -6.0)
box("plaza", (33, -17, 0.03), (30, 21, 0.06), C["plaza"])
V = []; Fc = []
for x in range(19, 48, 2):
    for y in range(-27, -7, 2): cube_into(V, Fc, (x, y, 0.065), (1.84, 1.84, 0.01))
mesh_from("plazatiles", V, Fc, [mat("tile", (0.97, 0.85, 0.62), rough=0.45)])
# factory: striped walls, big doors, lollipop + candy on the roof, chimneys
FW = mat("facW", (1.0, 0.75, 0.85)); FS = mat("facS", (0.98, 0.98, 0.98)); FR = mat("facR", (0.75, 0.15, 0.45), rough=0.3)
box("fac", (FAC[0], FAC[1], 4.5), (17, 9, 9), FW)
for i in range(9):
    x = FAC[0] - 8 + i * 2
    if abs(x - FAC[0]) > 2.2: box(f"facst{i}", (x, FRONT + 0.06, 4.5), (0.9, 0.12, 9.0), FS)
box("fac_roof", (FAC[0], FAC[1], 9.15), (17.6, 9.6, 0.3), FR)
for i in range(12): ball(f"fac_scal{i}", (FAC[0] - 8.25 + i * 1.5, FRONT + 0.25, 8.85), 0.75, FR, sub=2, scale=(1, 0.4, 0.6))
box("fac_doorframe", (FAC[0], FRONT + 0.08, 2.4), (4.6, 0.14, 4.8), mat("facDF", (0.55, 0.1, 0.35)))
box("fac_dark", (FAC[0], FRONT + 0.12, 2.1), (3.8, 0.1, 4.2), mat("facIn", (0.05, 0.02, 0.06), rough=0.9))
DOORS = []
for sx in (-1, 1):
    hg = empty(f"fdoor{sx}", (FAC[0] + 1.9 * sx, FRONT + 0.22, 0.0)); hg["dense"] = 1
    box(f"fdoor{sx}_m", (-0.95 * sx, 0, 2.1), (1.88, 0.16, 4.2), mat("facD", (0.95, 0.85, 0.2), rough=0.3), hg)
    for k in range(3): box(f"fdoor{sx}_r{k}", (-0.95 * sx, -0.09, 0.9 + k * 1.3), (1.6, 0.04, 0.14), mat("facDR", (0.85, 0.5, 0.1)), hg)
    cyl(f"fdoor{sx}_k", (-1.7 * sx, -0.14, 2.0), 0.12, 0.1, C["silver"], hg, rot=R(90, 0, 0), n=10)
    DOORS.append(hg); dkey(hg, 1, None, (0, 0, 0))
box("fac_lock", (FAC[0], FRONT + 0.34, 2.0), (0.5, 0.12, 0.6), C["gold"]); FLOCK = bpy.data.objects["fac_lock"]
GOLDT = mat("goldtext", (1.0, 0.8, 0.2), rough=0.2, emit=0.3)
box("fac_signb", (FAC[0], FRONT + 0.2, 6.6), (10.5, 0.2, 1.7), mat("signB", (0.12, 0.25, 0.75)))
box("fac_signr", (FAC[0], FRONT + 0.15, 6.6), (10.9, 0.12, 2.0), FS)
text3d("fac_txt", "CANDY FACTORY", (FAC[0], FRONT + 0.32, 6.6), 1.15, GOLDT, rot=(90, 0, 180))
for i, x in enumerate((FAC[0] - 7, FAC[0] + 7)):
    for k in range(3):
        box(f"facw{i}{k}", (x + (k - 1) * 1.6 + (0.8 if i == 0 else -0.8), FRONT + 0.1, 3.0), (1.1, 0.1, 1.3), C["win"])
        box(f"facwf{i}{k}", (x + (k - 1) * 1.6 + (0.8 if i == 0 else -0.8), FRONT + 0.07, 3.0), (1.3, 0.08, 1.5), FS)
# giant lollipop on the roof
cyl("lolli_s", (FAC[0] + 5.5, FAC[1] - 1, 12.0), 0.22, 6.0, FS, n=10)
LOLC = [mat("lol1", (1.0, 0.2, 0.45), rough=0.15), mat("lol2", (1.0, 0.95, 0.95), rough=0.15), mat("lol3", (0.2, 0.75, 1.0), rough=0.15)]
for k in range(4): cyl(f"lolli_d{k}", (FAC[0] + 5.5, FAC[1] - 1, 16.0), 2.6 - 0.62 * k, 0.6 + 0.02 * k, LOLC[k % 3], rot=R(90, 0, 0), n=28)
# wrapped candy on the roof
cyl("candy_c", (FAC[0] - 4.5, FAC[1] + 0.5, 10.6), 1.0, 2.4, mat("candyY", (1.0, 0.75, 0.1), rough=0.15), rot=R(0, 90, 0), n=20)
for sx in (-1, 1): bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.9, depth=1.0, location=(FAC[0] - 4.5 + sx * 1.7, FAC[1] + 0.5, 10.6), rotation=(0, math.radians(-90 * sx), 0)); bpy.context.active_object.data.materials.append(mat("candyY", (1.0, 0.75, 0.1)))
# chimneys with pink puff balls
for i, x in enumerate((FAC[0] - 1.5, FAC[0] + 1.5)):
    cyl(f"chim{i}", (x, FAC[1] + 2.5, 11.0), 0.6, 3.6, mat("chimM", (0.6, 0.5, 0.95)), n=14)
    for k in range(3):
        o = ball(f"puff{i}_{k}", (x + 0.3 * k, FAC[1] + 2.5, 13.4 + 1.1 * k), 0.6 + 0.25 * k, GUM, sub=2); o.visible_shadow = False
        osc(o, "location", 2, 0.25, 2.2 + 0.4 * k, i + k); osc(o, "location", 0, 0.2, 3.1, k)
# fountain
cyl("ft_basin", (FT[0], FT[1], 0.35), 2.3, 0.7, mat("ftS", (0.9, 0.9, 0.95)), n=28)
cyl("ft_water", (FT[0], FT[1], 0.62), 2.05, 0.1, mat("water", (0.25, 0.65, 1.0), rough=0.05, emit=0.15), n=28)
cyl("ft_col", (FT[0], FT[1], 1.3), 0.3, 1.6, mat("ftS", (0.9, 0.9, 0.95)), n=12)
cyl("ft_bowl", (FT[0], FT[1], 2.1), 0.95, 0.25, mat("ftS", (0.9, 0.9, 0.95)), n=20)
for k in range(6):
    a = k * math.pi / 3; o = ball(f"ft_jet{k}", (FT[0] + 0.9 * math.cos(a), FT[1] + 0.9 * math.sin(a), 1.6), 0.13, mat("water", (0.25, 0.65, 1.0)), sub=1, scale=(1, 1, 2.5))
    osc(o, "location", 2, 0.06, 0.6, k)
FTZ = 0.7
# contest podium spot with banner
cyl("cp_mat", (CP[0], CP[1], 0.09), 1.4, 0.06, mat("cpM", (0.95, 0.25, 0.55), rough=0.3), n=24)
for sx in (-3.2, 3.2): box(f"banp{sx}", (CP[0] + sx, -9.5, 2.6), (0.18, 0.18, 5.2), FS)
box("ban_b", (CP[0], -9.5, 4.6), (6.4, 0.12, 1.1), mat("banB", (1.0, 0.35, 0.6)))
text3d("ban_txt", "BUBBLE CONTEST", (CP[0], -9.6, 4.6), 0.62, mat("banT", (1, 1, 1), emit=0.3), rot=(90, 0, 180))
# cafe (dressing)
box("cafe", (CAFE[0], CAFE[1], 2.1), (5, 5, 4.2), mat("cafeW", (0.55, 0.9, 0.8)))
box("cafe_roof", (CAFE[0], CAFE[1], 4.25), (5.3, 5.3, 0.1), mat("cafeR", (0.95, 0.95, 0.9)))
for i in range(8): box(f"awn{i}", (CAFE[0] + 2.75, CAFE[1] - 2.1 + i * 0.6, 3.0), (0.8, 0.6, 0.08), RED if i % 2 else WHT, rot=(0, -0.35, 0))
box("cafe_door", (CAFE[0] + 2.53, CAFE[1] + 0.8, 1.1), (0.08, 1.2, 2.2), C["door"]); box("cafe_win", (CAFE[0] + 2.53, CAFE[1] - 1.0, 1.6), (0.08, 1.8, 1.4), C["win"])
text3d("cafe_txt", "CAFE", (CAFE[0] + 2.6, CAFE[1], 3.65), 0.55, GOLDT, rot=(90, 0, 90))
# market stalls, planters, balloons, benches
STR = [RED, mat("stY", (1, 0.8, 0.1)), mat("stB", (0.2, 0.5, 0.95)), mat("stG", (0.3, 0.8, 0.35))]
for i, (x, y) in enumerate([(22.5, -21.5), (44.0, -21.5), (44.5, -12.5)]):
    box(f"stall{i}", (x, y, 0.6), (2.6, 1.4, 1.2), C["wood"])
    for k in range(6): box(f"stalla{i}_{k}", (x - 1.3 + 0.26 + k * 0.52, y, 2.6), (0.52, 1.8, 0.1), STR[i] if k % 2 else WHT, rot=(0.2, 0, 0))
    for dx in (-1.2, 1.2): box(f"stallp{i}{dx}", (x + dx, y - 0.6, 1.3), (0.1, 0.1, 2.6), WHT)
    for k in range(4): ball(f"stgum{i}_{k}", (x - 0.9 + 0.6 * k, y - 0.3, 1.38), 0.22, [GUM, STR[1], STR[2], LOLC[0]][k], sub=1)
FLW = [mat("fl1", (1, 0.3, 0.5), emit=0.1), mat("fl2", (1, 0.85, 0.2)), mat("fl3", (0.6, 0.4, 1.0)), mat("fl4", (1, 1, 1))]
for i, (x, y) in enumerate([(19.2, -7.8), (47, -7.8), (19.2, -17), (47, -17.5), (24, -26.5), (42, -26.5)]):
    box(f"planter{i}", (x, y, 0.4), (1.6, 1.6, 0.8), mat("planter", (0.9, 0.6, 0.35)))
    ball(f"bush{i}", (x, y, 1.1), 0.75, C["leaf2"], sub=2, scale=(1, 1, 0.7))
    for k in range(5): ball(f"flw{i}_{k}", (x + 0.5 * math.cos(k * 1.3), y + 0.5 * math.sin(k * 1.3), 1.45), 0.16, FLW[(i + k) % 4], sub=1)
BAL = [RED, mat("balY", (1, 0.85, 0.1), rough=0.15), mat("balB", (0.2, 0.55, 1.0), rough=0.15), mat("balP", (0.95, 0.4, 0.8), rough=0.15), mat("balG", (0.3, 0.9, 0.4), rough=0.15)]
for i, (x, y) in enumerate([(FAC[0] - 3.2, FRONT + 0.8), (FAC[0] + 3.2, FRONT + 0.8), (20.5, -8.6), (45.5, -8.6)]):
    for k in range(5):
        bx, by, bz = x + 0.5 * math.cos(k * 1.26), y + 0.5 * math.sin(k * 1.26), 5.2 + 0.5 * (k % 2)
        ball(f"bal{i}_{k}", (bx, by, bz), 0.42, BAL[(k + i) % 5], sub=2, scale=(1, 1, 1.18))
        box(f"bals{i}_{k}", ((bx + x) / 2, (by + y) / 2, bz / 2), (0.02, 0.02, bz), WHT)
for i, (x, y) in enumerate([(23.5, -16.5), (41.0, -9.0)]):
    box(f"bench{i}", (x, y, 0.5), (2.4, 0.7, 0.12), C["wood"]); box(f"benchb{i}", (x, y + 0.32, 0.9), (2.4, 0.1, 0.6), C["wood"])
    for dx in (-1.0, 1.0): box(f"benchl{i}{dx}", (x + dx, y, 0.25), (0.12, 0.6, 0.5), C["post"])
BENCH = (23.5, -16.5)
# bunting from the factory to the plaza corners
BUNT = [mat("bu%d" % i, c) for i, c in enumerate([(0.95, 0.15, 0.15), (1.0, 0.8, 0.1), (0.15, 0.5, 0.95), (0.2, 0.8, 0.3), (0.9, 0.3, 0.8)])]
V = []; Fc = []; fm = []
for (xa, ya), (xb, yb) in [((19.5, -8.0), (46.5, -8.0)), ((FAC[0] - 8.4, FRONT + 0.2), (19.5, -8.0)), ((FAC[0] + 8.4, FRONT + 0.2), (46.5, -8.0))]:
    n = 30
    for i in range(n):
        u0, u1 = i / n, (i + 0.75) / n
        za, zb = 5.4 - 1.0 * math.sin(math.pi * u0), 5.4 - 1.0 * math.sin(math.pi * u1)
        pa = (xa + (xb - xa) * u0, ya + (yb - ya) * u0); pb = (xa + (xb - xa) * u1, ya + (yb - ya) * u1)
        k = len(V); V += [(pa[0], pa[1], za), (pb[0], pb[1], zb), ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2, (za + zb) / 2 - 0.55)]; Fc.append((k, k + 1, k + 2)); fm.append(i % 5)
bo = mesh_from("bunting", V, Fc, BUNT, fm); sol = bo.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.03
for sx in (19.5, 46.5): box(f"buntpole{sx}", (sx, -8.0, 2.8), (0.15, 0.15, 5.6), WHT)
# water tower on the skyline (pink)
for dx in (-2.2, 2.2):
    for dy in (-2.2, 2.2): box(f"wtl{dx}{dy}", (WT[0] + dx, WT[1] + dy, 6.5), (0.35, 0.35, 13.0), mat("wtleg", (0.55, 0.6, 0.68)))
cyl("wt_tank", (WT[0], WT[1], 15.0), 3.2, 4.2, mat("wtank", (1.0, 0.55, 0.75)), n=24)
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=3.5, depth=1.8, location=(WT[0], WT[1], 18.0)); o = bpy.context.active_object; o.name = "wt_roof"; o.data.materials.append(mat("wroof", (0.9, 0.25, 0.2)))

# ---------- school with the teacher's bay window ----------
SCH = (58.0, -24.0); SF = -28.0
box("school", (SCH[0], SCH[1], 5.5), (9, 8, 11), mat("schW", (0.95, 0.85, 0.55)))
box("school_roof", (SCH[0], SCH[1], 11.15), (9.6, 8.6, 0.3), mat("schR", (0.2, 0.45, 0.75)))
text3d("sch_txt", "SCHOOL", (SCH[0], SF - 0.12, 9.6), 1.0, mat("schT", (0.2, 0.3, 0.75)), rot=(90, 0, 0))
for k, (x, z) in enumerate([(-2.8, 2.2), (0, 2.2), (2.8, 2.2), (-2.8, 4.8), (2.8, 4.8)]):
    box(f"schw{k}", (SCH[0] + x, SF - 0.06, z), (1.6, 0.1, 1.5), C["win"]); box(f"schwf{k}", (SCH[0] + x, SF - 0.03, z), (1.8, 0.08, 1.7), WHT)
BAY = (SCH[0], SF - 0.7, 6.9)   # bay window: floor top z = 6.0, teacher stands inside
box("bay_floor", (BAY[0], SF - 0.7, 5.9), (2.8, 1.6, 0.2), WHT); box("bay_top", (BAY[0], SF - 0.7, 9.4), (2.8, 1.6, 0.2), WHT)
for sx in (-1.3, 1.3): box(f"bay_side{sx}", (BAY[0] + sx, SF - 0.7, 7.65), (0.2, 1.6, 3.4), WHT)
box("bay_back", (BAY[0], SF - 0.08, 7.65), (2.5, 0.1, 3.3), mat("classW", (0.9, 0.95, 0.75)))
box("bay_board", (BAY[0] + 0.3, SF - 0.15, 7.6), (1.6, 0.06, 0.9), mat("chalk", (0.1, 0.32, 0.2)))
for k in range(3): box(f"bay_chalk{k}", (BAY[0] + 0.1 + 0.2 * k, SF - 0.19, 7.75 - 0.25 * k), (0.8 - 0.2 * k, 0.02, 0.05), WHT)
box("bay_sill", (BAY[0], SF - 1.5, 6.05), (2.8, 0.25, 0.12), WHT)
box("door_sch", (SCH[0], SF - 0.06, 1.2), (1.8, 0.1, 2.4), C["door"])

# ---------- the Count's bubble machine ----------
MACH = empty("mach", OFF); MACH["dense"] = 1
MP = mat("machP", (0.35, 0.1, 0.55), rough=0.25)
box("m_cab", (-2.4, 0, 1.5), (2.0, 2.5, 1.9), MP, MACH); box("m_hood", (-3.8, 0, 1.0), (1.0, 2.4, 1.0), MP, MACH)
box("m_ws", (-3.42, 0, 1.95), (0.06, 2.2, 0.8), C["win"], MACH); box("m_bed", (1.0, 0, 0.95), (4.8, 2.6, 0.6), MP, MACH)
box("m_trim", (-0.5, 0, 0.65), (7.6, 2.66, 0.12), C["silver"], MACH); box("m_grill", (-4.32, 0, 0.95), (0.06, 1.8, 0.6), C["silver"], MACH)
for dy in (-0.8, 0.8): box(f"m_hl{dy}", (-4.33, dy, 1.2), (0.05, 0.35, 0.25), mat("hl", (1, 0.95, 0.7), emit=2))
WHEELS = []
for dx in (-3.2, 2.4):
    for dy in (-1.3, 1.3):
        wp = empty(f"mwp{dx}{dy}", (dx, dy, 0.55), MACH); WHEELS.append(wp)
        cyl(f"mw{dx}{dy}", (0, 0, 0), 0.55, 0.4, C["black"], wp, rot=R(90, 0, 0)); cyl(f"mwc{dx}{dy}", (0, -0.21 if dy < 0 else 0.21, 0), 0.25, 0.04, C["gold"], wp, rot=R(90, 0, 0), n=6)
cyl("m_tank", (1.2, 0, 2.3), 1.15, 2.2, mat("tankG", (0.75, 0.55, 1.0), rough=0.1), MACH, n=20)
cyl("m_tankc", (1.2, 0, 3.5), 1.25, 0.25, C["silver"], MACH, n=20)
ball("m_tankgum", (1.2, 0, 2.0), 0.95, CHGUM, MACH, sub=2, scale=(1, 1, 0.9))
cyl("m_pipe", (1.2, 0, 4.3), 0.28, 1.4, C["silver"], MACH, n=12)
NOZ = empty("m_noz", (1.2, 0, 5.0), MACH)
bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.35, radius2=0.8, depth=0.8, location=(0, 0, 0.35)); o = bpy.context.active_object; o.name = "m_funnel"; o.parent = NOZ; o.data.materials.append(C["gold"])
for k in range(3): cyl(f"m_gauge{k}", (-0.2 + 0.55 * k, -1.33, 1.05), 0.2, 0.06, WHT, MACH, rot=R(90, 0, 0), n=14); box(f"m_needle{k}", (-0.2 + 0.55 * k, -1.37, 1.1), (0.03, 0.02, 0.17), RED, MACH, rot=(0, 0.6 - 0.5 * k, 0))
lever = empty("m_lever", (-1.0, -0.9, 1.25), MACH); cyl("m_lev_s", (0, 0, 0.45), 0.05, 0.9, BLK, lever, n=8); ball("m_lev_k", (0, 0, 0.95), 0.14, RED, lever, sub=1)
text3d("m_txt", "BUBBLE-MATIC", (1.0, -1.32, 0.95), 0.36, mat("mtxt", (1, 0.85, 0.2), emit=0.4), rot=(90, 0, 0), parent=MACH)
CABZ = 2.45
dkey(MACH, 1, OFF, (0, 0, 0))
goo_m = goo_on(MACH, [(1.2, -1.0, 3.2, 0.7), (0.3, 0.9, 3.6, 0.6), (2.3, 0.5, 2.8, 0.65), (-2.3, -0.6, 2.6, 0.55), (3.0, -1.0, 1.4, 0.5), (-3.6, 0.4, 1.6, 0.45), (1.6, 0.2, 5.2, 0.5)], "goom")
# ================= TIMELINE (word-timed) =================
def at(o, t, loc, rot=(0, 0, 0), scl=None): dkey(o, F(t), loc, rot, scl)
PM = dict(mach=MACH, big1=big1, bigC=bigC, bigX=bigX, bigT=bigT)
for o in PM.values(): at(o, 0, OFF)
def props(t, **kw):
    """place listed props (loc, rot, scale), send every other prop off-stage at shot start t"""
    for k, o in PM.items():
        if k in kw: v = kw[k]; at(o, t, v[0], v[1] if len(v) > 1 else (0, 0, 0), v[2] if len(v) > 2 else (1, 1, 1))
        else: at(o, t, OFF)

def hide(o, t): dkey(o, F(t), None, None, (0.001,) * 3)
def show(o, t, on=True): dkey(o, F(t), None, None, (1, 1, 1) if on else (0.001, 0.001, 0.001))
def reset(t):
    """every shot start: hide transient bits; persistent gags (pink brows, pink dog, goo) follow the story"""
    for o in [jb, bb, dog_b, splat, gball, keys, clip, hw] + crowd_b: hide(o, t)
    show(brows, t, t >= 15.9); show(dcoat, t, t >= 28.0); show(dcoat_h, t, t >= 28.0)
    for o in GOO: show(o, t, t >= 57.5)
    for d in DOORS: dkey(d, F(t), None, (0, 0, 0))
    vis(strg_eyes, t, True); dog_put(t, OFF)

def stage(t, spots):
    reset(t)
    used = {id(s[0]) for s in spots}
    for q in CAST:
        if id(q) not in used: put(q, t, OFF)
    for s in spots: stand(s[0], t, s[1], s[2], s[3] if len(s) > 3 else None)

def popin(o, t, s=1.0, dur=0.3):
    dkey(o, F(t) - 1, None, None, (0.001,) * 3)
    for f in range(F(t), F(t + dur) + 1):
        u = ((f - 1) / FPS - t) / dur; v = s * eback(u, 2.4); dkey(o, f, None, None, (max(v, 0.001),) * 3)

def grow(o, t0, t1, s0, s1, wob=0.035, ease=None, per=0.33):
    """bubble inflates per frame with a soft wobble"""
    ease = ease or (lambda u: 1 - (1 - clamp01(u)) ** 2)
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; u = (t - t0) / max(1e-3, t1 - t0); s = s0 + (s1 - s0) * ease(u)
        w = wob * math.sin(2 * math.pi * t / per); dkey(o, f, None, None, (s * (1 + w), s * (1 + w), s * (1 - w)))

def popb(o, t, s, name, loc_fn=None, m=GUM, bs=1.0):
    """bubble bursts at t: tiny overshoot then gone, gum droplets fly"""
    dkey(o, F(t) - 1, None, None, (s * 1.08,) * 3); dkey(o, F(t), None, None, (0.001,) * 3)
    if loc_fn: burst(name, t, loc_fn, bs, 12, m)

def mouth_world(p, loc, rz, sc=1.0, head_rx=0.0):
    """approx world position of a character's mouth when standing at loc facing rz"""
    hz = (2.02 + 0.22) * sc
    return (loc[0] + 0.4 * sc * math.sin(rz), loc[1] - 0.4 * sc * math.cos(rz), loc[2] + hz)

EV = []   # (time, sfx kind)
def sfx(t, k): EV.append(dict(t=round(t, 3), k=k))
def chew(p, t0, t1): talk(p, t0, t1, 0.2, 1.5)
def dim(path_o, attr, a, b, t0, t1):
    setattr(path_o, attr, a); path_o.keyframe_insert(attr, frame=F(t0))
    for f in range(F(t0), F(t1) + 1):
        u = eio(((f - 1) / FPS - t0) / (t1 - t0)); setattr(path_o, attr, a + (b - a) * u); path_o.keyframe_insert(attr, frame=f)
def setl(t, sun_e, fill_e, rim_e, amb, sky):
    for o_, a_, v_ in ((SUNL, "energy", sun_e), (FILLL, "energy", fill_e), (RIML, "energy", rim_e), (WORLD_AMB, "default_value", amb), (WORLD_SKY, "default_value", sky)):
        setattr(o_, a_, v_); o_.keyframe_insert(a_, frame=F(t))
LIT = (2.7, 0.6, 1.4, 0.55, 1.0); SHADE = (1.0, 0.45, 0.6, 0.34, 0.55)
setl(0, *LIT)

J0 = (CP[0], CP[1], 0)
def to_cam(px, py, cx, cy): return face_dir(px, py, cx, cy)

# ===== A1 0-5.45 HOOK: Jace's bubble swells huge in front of the candy factory, Bean cheers =====
stage(0, [(jace, J0, to_cam(28, -14.5, 28.7, -8.6) - 1.05, "O"), (bean, (29.9, -13.4, 0), to_cam(29.9, -13.4, 28.7, -8.6), "grin"),
          (crowd[0], (25.2, -19.5, 0), math.pi, "O"), (crowd[3], (31.6, -20.0, 0), math.pi + 0.3, "grin"), (crowd[1], (23.8, -20.5, 0), math.pi - 0.3, "O")])
grow(jb, 0, 4.9, 0.55, 1.75, 0.05)
dkey(jb, F(4.9) + 1, None, None, (1.75,) * 3)
for f in range(F(4.9) + 1, F(5.45) + 1):
    t = (f - 1) / FPS; w = 0.06 * math.sin(2 * math.pi * t / 0.16); dkey(jb, f, None, None, (1.75 * (1 + w), 1.75 * (1 + w), 1.75 * (1 - w)))
bkey(jace, 0, 0, 1, -6); bkey(jace, 2.0, 0, 1, -10); bkey(jace, 4.0, 0, 1, -14, 6); bkey(jace, 4.9, 0, 1, -16, -6); bkey(jace, 5.45, 0, 1, -12, 4)
seq(jace, "armL", [(0, -40, 0, -30), (1.6, -50, 0, -40), (2.05, -150, 20, 0), (2.4, -120, 0, -20), (4.0, -130, 0, -30), (4.9, -165, 25, 0), (5.45, -150, 20, 0)])
seq(jace, "armR", [(0, -40, 0, 30), (1.6, -50, 0, 40), (2.05, -150, -20, 0), (2.4, -120, 0, 20), (4.0, -130, 0, 30), (4.9, -165, -25, 0), (5.45, -150, -20, 0)])
seq(jace, "head", [(0, -8, 0, 0), (5.45, -14, 0, 0)])
show(clip, 0)
seq(bean, "armR", [(0, -160, 0, 0), (0.6, -175, -20, 0), (1.2, -160, 0, 0), (1.8, -175, -20, 0), (2.4, -160, 0, 0), (3.75, -175, -25, 0)])
seq(bean, "armL", [(0, -70, 0, 20), (5.45, -70, 0, 20)])
hop(bean, 0.35, 0.5, 0.42); hop(bean, 1.55, 0.5, 0.42); hop(bean, 3.75, 0.85, 0.5)
seq(crowd[0], "armL", [(0, -20, 0, 0), (2.4, -20, 0, 0), (2.6, -160, 20, 0)]); seq(crowd[3], "armR", [(0, -20, 0, 0), (3.6, -20, 0, 0), (3.8, -170, -15, 0)])
seq(crowd[1], "armR", [(0, -60, 0, 30), (5.45, -60, 0, 30)])
set_expr(jace, 2.4, "worried"); set_expr(jace, 4.75, "O")
sparkle("spkA1", 3.75, (FAC[0], FRONT + 0.6, 2.2), 1.6); sparkle("spkA1b", 4.45, (FAC[0] - 3.5, FRONT + 0.6, 6.6), 1.4)
sfx(0.05, "stretch"); sfx(0.4, "boing_s"); sfx(1.6, "boing_s"); sfx(2.03, "squeak"); sfx(3.75, "chime"); sfx(3.8, "boing"); sfx(4.75, "stretch_s")

# ===== B1 5.45-7.62 one whole year of practice: small bubbles pop pop pop =====
B1P = (11.0, 3.4, 0)
stage(5.45, [(jace, B1P, -0.95, "smile")])
for k, (a, b) in enumerate([(5.5, 6.05), (6.2, 6.72), (6.85, 7.35)]):
    grow(jb, a, b, 0.05, 0.45 + 0.1 * k, 0.03); popb(jb, b, 0.45 + 0.1 * k, f"bstB1{k}", mouth_world(jace, B1P, -0.95), bs=0.35)
    hide(jb, b + 0.02); sfx(b, "pop_s"); sfx(a + 0.05, "stretch_s")
    bkey(jace, b - 0.08); bkey(jace, b, 0, 1, 8); bkey(jace, b + 0.15, 0, 1)
    set_expr(jace, b, "O"); set_expr(jace, b + 0.2, "smile")
chew(jace, 7.38, 7.62)
seq(jace, "armL", [(5.45, -10, 0, -5), (7.35, -10, 0, -5), (7.5, -165, 25, 0)]); seq(jace, "armR", [(5.45, -70, 0, 40), (7.35, -70, 0, 40), (7.5, -165, -25, 0)])
seq(jace, "head", [(5.45, 0, 0, 0), (7.62, -5, 0, 0)])

# ===== B2 7.62-9.92 little cousin Bean is my coach (whistle, clipboard, on a bench) =====
BB = (BENCH[0], BENCH[1], 0.56); JB2 = (21.6, -15.4, 0)
stage(7.62, [(bean, BB, to_cam(BENCH[0], BENCH[1], 23.0, -11.0), "smile"), (jace, JB2, face_dir(21.6, -15.4, 23.0, -11.0) - 0.5, "smile")])
show(clip, 7.62)
chew(jace, 7.62, 9.92)
seq(bean, "armR", [(7.62, -20, 0, 10), (8.75, -20, 0, 10), (8.9, -150, 0, -60), (9.25, -150, 0, -60), (9.45, -100, 0, 0), (9.6, -90, 0, 0)])
seq(bean, "armL", [(7.62, -70, 0, 20), (9.92, -70, 0, 20)])
seq(bean, "head", [(7.62, 0, 0, 0), (8.9, 10, 0, 0), (9.3, -5, 0, 0)])
hop(bean, 8.92, 0.45, 0.4); set_expr(bean, 8.9, "grin"); sfx(8.92, "whistle")
seq(jace, "armL", [(7.62, -40, 0, 50), (9.92, -40, 0, 50)]); seq(jace, "armR", [(7.62, -40, 0, -50), (9.92, -40, 0, -50)])
seq(jace, "head", [(7.62, 0, 0, 0), (8.7, 0, 0, 0), (9.0, 0, 0, -25), (9.92, 0, 0, -28)])
sfx(9.6, "pop_s")

# ===== C1 9.92-10.85 Bean: "Chew harder!" (low angle) =====
stage(9.92, [(bean, BB, to_cam(BENCH[0], BENCH[1], 23.6, -14.0), "grin")]); show(clip, 9.92)
talk(bean, 9.99, 10.71, 0.1, 2.0); hop(bean, 10.02, 0.75, 0.45)
seq(bean, "armR", [(9.92, -60, 0, 0), (10.0, -175, -20, 0), (10.85, -170, -15, 0)]); seq(bean, "armL", [(9.92, -70, 0, 20), (10.85, -80, 0, 20)])
sparkle("spkC1", 10.1, (BENCH[0] + 0.6, BENCH[1] + 0.2, 3.0), 0.8); sfx(10.0, "boing")

# ===== C2 10.85-13.05 that's the only tip Bean knows (Jace deadpan, Bean keeps yelling behind) =====
JC2 = (22.5, -14.6, 0)
stage(10.85, [(jace, JC2, to_cam(22.5, -14.6, 22.7, -11.6), "neutral"), (bean, BB, to_cam(BENCH[0], BENCH[1], 22.7, -11.6) + 0.3, "grin")]); show(clip, 10.85)
chew(jace, 10.85, 12.2)
for t in (11.0, 11.9, 12.6): talk(bean, t, t + 0.45, 0.1, 2.0); hop(bean, t + 0.05, 0.4, 0.35)
seq(bean, "armR", [(10.85, -170, -15, 0), (13.05, -170, -15, 0)])
seq(jace, "armL", [(10.85, -10, 0, 0), (12.3, -10, 0, 0), (12.5, -40, 0, 60), (13.05, -40, 0, 60)]); seq(jace, "armR", [(10.85, -10, 0, 0), (12.3, -10, 0, 0), (12.5, -40, 0, -60), (13.05, -40, 0, -60)])
bkey(jace, 12.3); bkey(jace, 12.47, 0.05, 1.04); bkey(jace, 12.65, 0, 1)
seq(jace, "head", [(10.85, 0, 0, 0), (12.3, 0, 0, 0), (12.5, 0, 12, 0), (13.05, 0, 12, 0)])
sfx(12.6, "cricket")

# ===== D1 13.05-15.90 bubble number one pops all over his face =====
stage(13.05, [(jace, J0, to_cam(28, -14.5, 28.5, -10.6) - 1.0, "smile"), (bean, (29.7, -13.8, 0), face_dir(29.7, -13.8, 28, -14.5), "grin")]); show(clip, 13.05)
grow(jb, 13.1, 14.38, 0.08, 1.15, 0.05); popb(jb, 14.40, 1.15, "bstD1", (28.2, -13.4, 2.4), bs=0.8); popin(splat, 14.40, 1.0, 0.22)
put(jace, 14.36, J0, to_cam(28, -14.5, 28.5, -10.6) - 1.0); track(jace["root"], 14.42, 14.75, lambda t: (J0, (0, 0, to_cam(28, -14.5, 28.5, -10.6) - 1.0 * (1 - eback((t - 14.42) / 0.33, 1.4))), None))
bkey(jace, 13.1); bkey(jace, 14.3, 0, 1, -10); bkey(jace, 14.42, 0, 0.9, 12); bkey(jace, 14.6, 0, 1.04, 4); bkey(jace, 14.8, 0, 1)
seq(jace, "armL", [(13.05, -20, 0, -10), (14.38, -40, 0, -30), (14.5, -165, 30, 0), (14.75, -140, 20, 0), (15.3, -100, 0, 20), (15.55, -150, 0, 30), (15.9, -110, 0, 20)])
seq(jace, "armR", [(13.05, -20, 0, 10), (14.38, -40, 0, 30), (14.5, -165, -30, 0), (14.75, -140, -20, 0), (15.3, -100, 0, -20), (15.55, -150, 0, -30), (15.9, -110, 0, -20)])
set_expr(jace, 13.9, "worried"); set_expr(jace, 14.4, "O")
seq(bean, "armR", [(13.05, -170, -15, 0), (14.3, -170, -15, 0), (14.45, -110, 0, -30)]); seq(bean, "armL", [(13.05, -70, 0, 20), (14.3, -70, 0, 20), (14.45, -110, 0, 30)])
bkey(bean, 14.38); bkey(bean, 14.48, 0, 0.88, 0, -12); bkey(bean, 14.7, 0, 1, 0, -4); bkey(bean, 14.9, 0, 1)
set_expr(bean, 14.45, "O")
sfx(13.1, "stretch"); sfx(14.40, "pop_big"); sfx(14.46, "splat")

# ===== D2 15.90-17.62 my eyebrows are still pink (close-up) =====
stage(15.9, [(jace, J0, to_cam(28, -14.5, 28.1, -12.5), "worried")])
seq(jace, "head", [(15.9, 0, 0, 0), (16.27, -10, 0, 0), (16.9, -14, 0, 6), (17.24, 4, 0, -4), (17.62, 2, 0, 0)])
seq(jace, "armR", [(15.9, -10, 0, 0), (16.3, -10, 0, 0), (16.55, -150, 0, -35), (16.8, -140, 0, -40), (17.05, -150, 0, -35), (17.3, -20, 0, 0)])
for f in range(F(17.24), F(17.62) + 1):
    u = ((f - 1) / FPS - 17.24) / 0.38; dkey(brows, f, (0, 0, 0.03 * math.sin(u * 3 * math.pi) * (1 - u)), None, (1, 1, 1 + 0.4 * math.sin(u * math.pi)))
chew(jace, 15.9, 16.2); sfx(17.24, "boop")

# ===== E1 17.62-18.58 Bean: "Chew harder!" (over the shoulder) =====
BE1 = (29.4, -13.4, 0)
stage(17.62, [(jace, J0, face_dir(28, -14.5, 29.4, -13.4), "worried"), (bean, BE1, face_dir(29.4, -13.4, 28.5, -11.0) - 0.5, "grin")]); show(clip, 17.62)
talk(bean, 17.72, 18.44, 0.1, 2.0); hop(bean, 17.75, 0.7, 0.45)
seq(bean, "armR", [(17.62, -60, 0, 0), (17.72, -175, -25, 0), (18.58, -170, -20, 0)]); seq(bean, "armL", [(17.62, -70, 0, 20), (17.75, -120, 0, 20)])
sfx(17.75, "boing")

# ===== E2 18.58-22.26 bubble number two lifts him off the ground =====
stage(18.58, [(jace, J0, to_cam(28, -14.5, 28.4, -6.8) - 0.95, "smile"), (bean, (28.9, -16.4, 0), face_dir(28.9, -16.4, 28, -14.5), "grin")]); show(clip, 18.58)
seq(jace, "head", [(18.58, 0, 0, 0), (19.2, -20, 0, 0), (20.1, -38, 0, 0), (22.26, -42, 0, 0)])
grow(jb, 18.65, 20.1, 0.08, 2.0, 0.04); grow(jb, 20.1 + 1 / 30, 22.26, 2.0, 2.4, 0.03)
LIFT = 21.0
for f in range(F(LIFT) - 6, F(22.26) + 1):
    t = (f - 1) / FPS
    z = -0.08 * eio((t - (LIFT - 0.2)) / 0.2) if t < LIFT else 3.0 * eio((t - LIFT) / 1.3) - 0.08 * (1 - eio((t - LIFT) / 0.15))
    dkey(jace["root"], f, (J0[0], J0[1], max(-0.08, z)), (0, 0, to_cam(28, -14.5, 28.4, -6.8) - 0.95))
for f in range(F(LIFT), F(22.26) + 1):
    t = (f - 1) / FPS; w = min(1, (t - LIFT) / 0.3)
    for side, sg in (("legL", 1), ("legR", -1)): o = jace[side]; o.rotation_euler = R(25 * math.sin((t - LIFT) * 11) * sg * w, 0, 0); o.keyframe_insert("rotation_euler", frame=f)
seq(jace, "armL", [(18.58, -20, 0, -10), (20.0, -40, 0, -40), (21.0, -60, 0, -60), (21.3, -150, 30, 0), (21.6, -120, 20, 0), (21.9, -150, 30, 0), (22.26, -130, 20, 0)])
seq(jace, "armR", [(18.58, -20, 0, 10), (20.0, -40, 0, 40), (21.0, -60, 0, 60), (21.3, -150, -30, 0), (21.6, -120, -20, 0), (21.9, -150, -30, 0), (22.26, -130, -20, 0)])
set_expr(jace, 20.1, "worried"); set_expr(jace, 21.05, "O")
seq(bean, "armR", [(18.58, -170, -15, 0), (21.2, -170, -15, 0), (21.4, -175, -10, 0)]); seq(bean, "armL", [(18.58, -70, 0, 20), (21.2, -70, 0, 20), (21.4, -175, 10, 0)])
hop(bean, 21.3, 0.6, 0.45); hop(bean, 21.85, 0.4, 0.35); set_expr(bean, 21.1, "O")
sfx(18.7, "stretch"); sfx(21.0, "boing_big"); sfx(21.5, "whoosh")

# ===== F1 22.26-26.70 floats past the teacher's window; she still hands him homework =====
TCH = (BAY[0] - 0.3, SF - 0.75, 6.0); JX, JY = BAY[0] + 2.7, SF - 2.6
stage(22.26, [(jace, (JX, JY, 2.5), face_dir(JX, JY, 57.0, -39.5), "O"), (teach, TCH, 0.0, "neutral")])
grow(jb, 22.26, 26.7, 2.4, 2.4, 0.03)
def jz(t):
    u = (t - 22.26) / 4.44; return 2.5 + 5.0 * (1 - (1 - u) ** 1.6)
for f in range(F(22.26), F(26.7) + 1):
    t = (f - 1) / FPS; rz = face_dir(JX, JY, 57.0, -39.5) + (0.0 if t < 23.6 else -0.9 * eio((t - 23.6) / 0.5))
    dkey(jace["root"], f, (JX + 0.15 * math.sin(t * 1.7), JY, jz(t)), (0, 0, rz))
    for side, sg in (("legL", 1), ("legR", -1)): o = jace[side]; o.rotation_euler = R(18 * math.sin(t * 6) * sg, 0, 0); o.keyframe_insert("rotation_euler", frame=f)
seq(jace, "head", [(22.26, -40, 0, 0), (26.7, -40, 0, 0)])
seq(jace, "armL", [(22.26, -100, 0, -40), (23.8, -100, 0, -40), (24.05, -170, 20, 0), (24.25, -150, 40, 0), (24.45, -170, 20, 0), (24.65, -150, 40, 0), (25.0, -100, 0, -40)])
seq(jace, "armR", [(22.26, -100, 0, 40), (26.7, -100, 0, 40)])
set_expr(jace, 23.9, "grin"); set_expr(jace, 26.1, "worried")
seq(teach, "head", [(22.26, 0, 0, 0), (23.5, 0, 0, 0), (23.9, 0, 0, 40), (26.7, -10, 0, 50)])
put(teach, 24.2, TCH, 0.0); track(teach["root"], 24.2, 24.7, lambda t: (TCH, (0, 0, 0.7 * eio((t - 24.2) / 0.5)), None))
set_expr(teach, 24.24, "O"); set_expr(teach, 25.0, "smug")
popin(hw, 25.9, 1.0, 0.25)
seq(teach, "armR", [(22.26, -10, 0, 0), (25.75, -10, 0, 0), (26.0, -110, 0, -10), (26.2, -100, 0, -10)])
sfx(22.4, "whoosh_s"); sfx(24.24, "ding"); sfx(26.07, "wah")

# ===== G1 26.70-29.47 bubble number three pops on Mister Waffles =====
DG = (27.5, -13.0, 0)
stage(26.7, [(jace, J0, to_cam(28, -14.5, 26.8, -9.8) + 1.1, "smile"), (bean, (30.0, -15.4, 0), face_dir(30, -15.4, 26.8, -9.8), "grin")]); show(clip, 26.7)
dog_trot(26.7, 27.75, (23.8, -13.0, 0), DG, math.pi / 2); dog_wag(26.7, 29.47, 30, 0.3)
dog_put(27.76, DG, math.pi / 2)
track(dog["root"], 28.1, 28.5, lambda t: (DG, (0, 0, math.pi / 2 + 0.6 * eio((t - 28.1) / 0.4)), None))
grow(jb, 26.85, 27.97, 0.08, 1.35, 0.05); popb(jb, 27.99, 1.35, "bstG1", (27.6, -13.4, 1.6), bs=1.0)
popin(dcoat, 28.0, 1.0, 0.2); popin(dcoat_h, 28.0, 1.0, 0.2)
d_ = dog["body"]
for t_, z_, sc_ in ((27.95, 0, 1), (28.02, 0.45, 1.1), (28.25, 0, 0.85), (28.4, 0, 1)):
    d_.location = (0, 0, z_); d_.scale = (1, 1, sc_); d_.keyframe_insert("location", frame=F(t_)); d_.keyframe_insert("scale", frame=F(t_))
seq(jace, "head", [(26.7, 0, 0, 0), (27.0, 20, 0, 0), (28.0, 25, 0, 0), (28.4, 25, 0, 0)])
bkey(jace, 27.9); bkey(jace, 28.0, 0, 0.92, 10); bkey(jace, 28.25, 0, 1)
set_expr(jace, 28.0, "O"); set_expr(bean, 28.0, "O")
seq(jace, "armL", [(26.7, -20, 0, -10), (27.95, -30, 0, -20), (28.05, -150, 25, 0), (29.47, -140, 20, 0)]); seq(jace, "armR", [(26.7, -20, 0, 10), (27.95, -30, 0, 20), (28.05, -150, -25, 0), (29.47, -140, -20, 0)])
sfx(26.85, "stretch"); sfx(27.99, "pop_big"); sfx(28.05, "splat")

# ===== G2 29.47-32.80 Mister Waffles is a dog... now he's a pink dog =====
DG2 = (27.4, -13.2, 0)
stage(29.47, [(jace, (26.2, -14.9, 0), face_dir(26.2, -14.9, 27.4, -13.2), "worried"), (bean, (28.9, -14.8, 0), face_dir(28.9, -14.8, 27.4, -13.2), "O")]); show(clip, 29.47)
dog_put(29.47, DG2, face_dir(27.4, -13.2, 27.6, -10.6)); dog_wag(29.47, 32.8, 40, 0.24)
for t_, z_ in ((31.9, 0), (32.0, 0.5), (32.2, 0.0), (32.3, 0)):
    d_.location = (0, 0, z_); d_.scale = (1, 1, 1); d_.keyframe_insert("location", frame=F(t_)); d_.keyframe_insert("scale", frame=F(t_))
d_.location = (0, 0, 0); d_.keyframe_insert("location", frame=F(29.47))
track(dog["root"], 32.0, 32.3, lambda t: (DG2, (0, 0, face_dir(27.4, -13.2, 27.6, -10.6) + 2 * math.pi * eio((t - 32.0) / 0.3)), None))
dog_put(32.31, DG2, face_dir(27.4, -13.2, 27.6, -10.6))
hop(bean, 32.0, 0.35, 0.35); set_expr(bean, 32.0, "grin")
seq(jace, "head", [(29.47, 0, 0, 0), (30.5, 0, 15, 0), (31.0, 0, 0, 0)])
sfx(30.59, "bark"); sfx(32.01, "boing_s"); sfx(32.26, "bark")

# ===== H1 32.80-34.70 then the whole street went quiet =====
spots = [(jace, (28.4, -14.2, 0), 0.3, "neutral"), (bean, (29.0, -15.6, 0), 0.2, "neutral")]
CRP = [(29.8, -12.8), (31.2, -14.6), (33.4, -13.6), (34.6, -16.2), (30.4, -17.6), (32.8, -18.8), (35.6, -19.4), (29.2, -17.0)]
for i, q in enumerate(crowd): spots.append((q, (CRP[i][0], CRP[i][1], 0), math.radians(40 * (i % 3) - 40), "smile"))
stage(32.8, spots); dog_put(32.8, (29.6, -15.6, 0), math.pi / 2)
for i, q in enumerate([jace, bean] + crowd):
    if q in crowd: chew(q, 32.8, 33.5)
    seq(q, "head", [(32.8, 0, 0, 0), (33.6 + 0.05 * i, 0, 0, 0), (34.0 + 0.05 * i, -5, 0, 70 if q[ "name"] != "cr6" else 60)])
    set_expr(q, 33.8, "O")
sfx(33.2, "wind")

# ===== H2 34.70-37.45 Count Chewla rolls in on the bubble machine =====
MX = (38.5, -3.4, 0)
def mach_x(t):
    if t < 34.75: return 64.0
    u = clamp01((t - 34.75) / 1.85); return 64.0 + (MX[0] - 64.0) * (1 - (1 - u) ** 3)
CNT_OFF = (-0.7, 0.0, 1.25)
def cnt_rz(t): return 0.0
stage(34.7, [(count, (64.0 + CNT_OFF[0], MX[1], CNT_OFF[2]), 0.0, "smug")])
for f in range(F(34.7), F(37.45) + 1):
    t = (f - 1) / FPS; x = mach_x(t); bounce = 0.04 * math.sin(t * 19) * (1 - clamp01((t - 36.3) / 0.3))
    dkey(MACH, f, (x, MX[1], bounce), (0, 0, 0)); dkey(count["root"], f, (x + CNT_OFF[0], MX[1], CNT_OFF[2] + bounce), (0, 0, 0))
    for wp in WHEELS: wp.rotation_euler = (0, -(x - 64.0) / 0.55, 0); wp.keyframe_insert("rotation_euler", frame=f)
dkey(MACH, F(34.7) - 1, (64.0, MX[1], 0), (0, 0, 0))
bkey(count, 36.45); bkey(count, 36.6, 0, 1, 12); bkey(count, 36.85, 0, 1, -4); bkey(count, 37.0, 0, 1)
seq(count, "armL", [(34.7, -20, 0, 0), (36.7, -20, 0, 0), (36.9, -150, 30, 0), (37.45, -145, 30, 0)]); seq(count, "armR", [(34.7, -20, 0, 0), (36.7, -20, 0, 0), (36.9, -150, -30, 0), (37.45, -145, -30, 0)])
set_expr(count, 36.85, "grin")
sfx(34.8, "engine"); sfx(36.35, "brake"); sfx(36.89, "horn")

# ===== H3 37.45-42.05 "Out of my way, tiny chewers. Machines always win!" =====
CW = (MX[0] + CNT_OFF[0], MX[1], CNT_OFF[2])
NOZW = (MX[0] + 1.2, MX[1], 5.75)
props(37.45, mach=(MX,))
stage(37.45, [(count, CW, 0.0, "smug")])
for wp in WHEELS: wp.rotation_euler = (0, -(MX[0] - 64.0) / 0.55, 0); wp.keyframe_insert("rotation_euler", frame=F(37.45))
talk(count, 37.57, 41.84, 0.12, 1.8)
seq(count, "armR", [(37.45, -20, 0, 0), (37.6, -100, 0, 0), (37.9, -90, 0, -70), (38.7, -90, 0, -80), (39.0, -60, 0, 0), (39.4, -70, 0, 0), (39.9, -30, 0, 0)])
seq(count, "armL", [(37.45, -20, 0, 0), (39.0, -20, 0, 0), (39.2, -40, 0, 30), (39.9, -40, 0, 30), (40.1, -80, 0, 30), (40.25, -50, 0, 30), (41.4, -60, 0, 20), (41.6, -165, 25, 0), (42.05, -160, 25, 0)])
seq(count, "head", [(37.45, 0, 0, 0), (39.05, 18, 0, 0), (39.6, 18, 0, 0), (40.0, 0, 0, 0), (41.45, -12, 0, 0)])
lever.rotation_euler = (0, 0, 0); lever.keyframe_insert("rotation_euler", frame=F(37.45)); lever.keyframe_insert("rotation_euler", frame=F(40.1))
lever.rotation_euler = R(55, 0, 0); lever.keyframe_insert("rotation_euler", frame=F(40.3))
set_expr(count, 40.25, "grin"); bkey(count, 41.4); bkey(count, 41.5, 0.15, 1.05); bkey(count, 41.7, 0, 0.92); bkey(count, 41.85, 0, 1)
props(40.3, mach=(MX,), bigC=((NOZW[0], NOZW[1], NOZW[2] + 0.3), (0, 0, 0), (0.3,) * 3))
for f in range(F(40.3), F(42.05) + 1):
    t = (f - 1) / FPS; s = 0.3 + 1.7 * eout((t - 40.3) / 1.75); w = 0.04 * math.sin(t * 18)
    dkey(bigC, f, (NOZW[0], NOZW[1], NOZW[2] + s * 0.95), None, (s * (1 + w), s * (1 + w), s * (1 - w)))
sfx(37.6, "stomp"); sfx(40.3, "clank"); sfx(40.4, "rise"); sfx(41.5, "stomp")

# ===== I1 42.05-45.25 his bubble was so big it blocked out the sun =====
CRP2 = [(29.5, -12.0), (31.0, -13.2), (34.0, -12.6), (35.5, -13.5), (30.2, -15.0), (33.0, -15.4), (36.2, -11.8), (32.4, -11.2)]
spots = [(jace, (32.0, -13.8, 0), face_dir(32, -13.8, 38, -3), "O"), (bean, (33.3, -14.2, 0), face_dir(33.3, -14.2, 38, -3), "O")]
for i, q in enumerate(crowd): spots.append((q, (CRP2[i][0], CRP2[i][1], 0), face_dir(CRP2[i][0], CRP2[i][1], 38, -3), "O"))
stage(42.05, spots); dog_put(42.05, (30.5, -14.0, 0), face_dir(30.5, -14, 38, -3))
props(42.05, mach=(MX,), bigC=((NOZW[0], NOZW[1], NOZW[2] + 2.0 * 0.95), (0, 0, 0), (2.0,) * 3))
RC = 7.0
def cpos(s): return (NOZW[0], NOZW[1], NOZW[2] + s * 0.97)
for f in range(F(42.05), F(45.25) + 1):
    t = (f - 1) / FPS; s = 2.0 + (RC - 2.0) * eio((t - 42.05) / 2.0); w = 0.03 * math.sin(t * 9)
    dkey(bigC, f, cpos(s), None, (s * (1 + w), s * (1 + w), s * (1 - w)))
for q in [jace, bean] + crowd: seq(q, "head", [(42.05, -15, 0, 0), (43.5, -35, 0, 0), (45.25, -40, 0, 0)])
for q in (jace, bean): seq(q, "armL", [(42.05, -10, 0, 0), (44.0, -10, 0, 0), (44.2, -90, 0, 30)]); seq(q, "armR", [(42.05, -10, 0, 0), (44.0, -10, 0, 0), (44.2, -90, 0, -30)])
setl(42.05, *LIT); dim(SUNL, "energy", LIT[0], SHADE[0], 43.9, 44.4); dim(FILLL, "energy", LIT[1], SHADE[1], 43.9, 44.4); dim(RIML, "energy", LIT[2], SHADE[2], 43.9, 44.4)
dim(WORLD_AMB, "default_value", LIT[3], SHADE[3], 43.9, 44.4); dim(WORLD_SKY, "default_value", LIT[4], SHADE[4], 43.9, 44.4)
sfx(42.1, "rise"); sfx(44.04, "dark"); sfx(44.4, "gasp")

# ===== J1 45.25-47.20 then Bean climbed on the fountain =====
setl(45.25, *SHADE)
BRIM = (FT[0], FT[1] + 2.15, FTZ)
stage(45.25, [(bean, (FT[0] - 1.4, FT[1] + 4.6, 0), face_dir(FT[0] - 1.4, FT[1] + 4.6, *BRIM[:2]), "angry"), (jace, (FT[0] - 3.2, FT[1] + 3.2, 0), face_dir(FT[0] - 3.2, FT[1] + 3.2, FT[0], FT[1] + 2.2), "worried")])
props(45.25, mach=(MX,), bigC=(cpos(RC), (0, 0, 0), (RC,) * 3))
walk(bean, 45.3, 46.25, (FT[0] - 1.4, FT[1] + 4.6, 0), (BRIM[0], BRIM[1] + 0.55, 0), face_dir(FT[0] - 1.4, FT[1] + 4.6, *BRIM[:2]), 0.22, 34, bob=0.12)
for f in range(F(46.3), F(46.75) + 1):
    t = (f - 1) / FPS; u = clamp01((t - 46.3) / 0.45)
    y = BRIM[1] + 0.55 - 0.55 * eio(u); z = BRIM[2] * eio(u) + 0.8 * math.sin(math.pi * u)
    rz = face_dir(FT[0] - 1.4, FT[1] + 4.6, *BRIM[:2]) + (math.pi - face_dir(FT[0] - 1.4, FT[1] + 4.6, *BRIM[:2])) * eio(u)
    dkey(bean["root"], f, (BRIM[0], y, z), (0, 0, rz))
dkey(bean["root"], F(46.75) + 1, BRIM, (0, 0, math.pi))
bkey(bean, 46.25); bkey(bean, 46.3, -0.05, 0.85); bkey(bean, 46.4, 0, 1.1); bkey(bean, 46.75, 0, 0.85); bkey(bean, 46.9, 0, 1.05); bkey(bean, 47.05, 0, 1)
seq(bean, "armL", [(46.25, -20, 0, 0), (46.4, -160, 20, 0), (46.8, -120, 0, 30)]); seq(bean, "armR", [(46.25, -20, 0, 0), (46.4, -160, -20, 0), (46.8, -120, 0, -30)])
seq(jace, "head", [(45.25, 0, 0, 0), (46.5, -15, 0, 0)])
sfx(46.4, "boing_s"); sfx(46.75, "stomp")

# ===== J2 47.20-48.20 Bean: "Chew harder!" (heroic low angle on the fountain) =====
stage(47.2, [(bean, BRIM, math.pi, "angry")])
props(47.2, mach=(MX,), bigC=(cpos(RC), (0, 0, 0), (RC,) * 3))
talk(bean, 47.29, 48.01, 0.1, 2.1); hop(bean, 47.3, 0.6, 0.45)
seq(bean, "armR", [(47.2, -120, 0, -30), (47.3, -178, -20, 0), (48.2, -172, -15, 0)]); seq(bean, "armL", [(47.2, -120, 0, 30), (47.3, -178, 20, 0), (48.2, -172, 15, 0)])
set_expr(bean, 47.4, "grin"); sparkle("spkJ2", 47.45, (BRIM[0], BRIM[1], BRIM[2] + 2.6), 1.1)
sfx(47.3, "boing"); sfx(47.35, "chime")

# ===== J3 48.20-52.88 the whole town chewed: grandmas, babies, even Mister Waffles =====
ROW = [(31.0, -12.5), (32.4, -12.8), (33.8, -12.4), (35.1, -12.8), (36.3, -12.3), (37.2, -12.6), (38.5, -12.4), (39.8, -12.8)]
order = [crowd[0], GRANS[0], crowd[3], GRANS[1], BABIES[0], BABIES[1], crowd[5], crowd[7]]
spots = [(bean, BRIM, math.pi, "grin")]
for i, q in enumerate(order): spots.append((q, (ROW[i][0], ROW[i][1], 0), math.pi + 0.15 * math.sin(i * 2.1), "smile"))
stage(48.2, spots); show(clip, 48.2, False)
props(48.2, mach=(MX,), bigC=(cpos(RC), (0, 0, 0), (RC,) * 3))
DG3 = (41.0, -13.2, 0); dog_put(48.2, DG3, math.pi - 0.3); dog_wag(48.2, 52.88, 35, 0.25)
for i, q in enumerate(order): chew(q, 48.35 + 0.07 * i, 52.88)
for i, q in enumerate(GRANS):
    b_ = crowd_b[crowd.index(q)]; grow(b_, 50.04 + 0.12 * i, 50.6 + 0.12 * i, 0.05, 0.55, 0.05); grow(b_, 50.6 + 0.12 * i + 1 / 30, 52.88, 0.55, 0.6, 0.04)
for i, q in enumerate(BABIES):
    b_ = crowd_b[crowd.index(q)]; grow(b_, 50.62 + 0.1 * i, 51.1 + 0.1 * i, 0.05, 0.5, 0.05); grow(b_, 51.1 + 0.1 * i + 1 / 30, 52.88, 0.5, 0.55, 0.04)
    hop(q, 51.15 + 0.1 * i, 0.3, 0.3)
grow(dog_b, 52.2, 52.6, 0.05, 0.42, 0.05); grow(dog_b, 52.6 + 1 / 30, 52.88, 0.42, 0.44, 0.04)
for q in order[:4]: seq(q, "armR", [(48.2, -10, 0, 0), (49.3, -10, 0, 0), (49.5, -165, -20, 0), (52.88, -160, -20, 0)])
hop(bean, 48.3, 0.35, 0.35); hop(bean, 49.4, 0.35, 0.35); seq(bean, "armR", [(48.2, -170, -15, 0), (52.88, -170, -15, 0)])
sfx(48.4, "chew"); sfx(50.04, "stretch_s"); sfx(50.62, "squeak"); sfx(50.8, "stretch_s"); sfx(52.26, "bark"); sfx(52.3, "stretch_s")

# ===== K1 52.88-55.40 we stuck it all together... and I blew =====
JK = (34.0, -12.0, 0)
spots = [(jace, JK, to_cam(34, -12, 34.0, -8.6), "smile"), (bean, (35.5, -12.6, 0), face_dir(35.5, -12.6, 34, -12), "grin")]
for i, q in enumerate(crowd[:6]): spots.append((q, (31.6 + 1.25 * i, -14.6 - 0.4 * (i % 2), 0), math.pi + 0.2 * (i - 2.5) * 0.3, "grin"))
stage(52.88, spots)
props(52.88, mach=(MX,), bigC=(cpos(RC), (0, 0, 0), (RC,) * 3))
popin(gball, 53.2, 0.65, 0.25); popin(gball, 53.8, 1.0, 0.25)
for f in range(F(54.75), F(54.98) + 1): dkey(gball, f, None, None, (max(0.001, 1 - eio(((f - 1) / FPS - 54.75) / 0.23)),) * 3)
seq(jace, "armR", [(52.88, -60, 0, 10), (53.15, -75, 0, 10), (54.4, -75, 0, 10), (54.7, -120, 0, 40), (54.98, -40, 0, 10)])
seq(jace, "armL", [(52.88, -50, 0, -10), (54.4, -50, 0, -10), (54.7, -110, 0, -30), (54.98, -40, 0, -10)])
seq(jace, "head", [(52.88, 0, 0, 0), (54.98, 0, 0, 0), (55.3, -25, 0, 0)])
grow(jb, 54.98, 55.4, 0.1, 1.0, 0.05)
bkey(jace, 54.8); bkey(jace, 54.92, 0, 1.08); bkey(jace, 55.05, 0, 0.94, -6); bkey(jace, 55.25, 0, 1, -4)
for i, q in enumerate(crowd[:6]): seq(q, "armL", [(52.88, -20, 0, 0), (53.1 + 0.1 * i, -100, 0, 10), (53.5 + 0.1 * i, -20, 0, 0)])
set_expr(jace, 53.9, "grin")
sfx(53.2, "squish"); sfx(53.8, "squish"); sfx(54.98, "stretch")

# ===== K2 55.40-58.10 our bubble bumps his... and his pops =====
JK2 = JK; MO = mouth_world(jace, JK2, math.pi)
CC = cpos(RC); RO = 5.0
dvec = Vector((-0.57, -0.684, -0.456)).normalized()
P1 = Vector(CC) + dvec * (RO + RC)
spots = [(jace, JK2, math.pi, "grin"), (bean, (35.6, -12.7, 0), math.pi - 0.4, "grin"), (count, CW, 0.0, "smug")]
for i, q in enumerate(crowd[:6]): spots.append((q, (31.6 + 1.25 * i, -14.6 - 0.4 * (i % 2), 0), math.pi, "O"))
stage(55.4, spots)
props(55.4, mach=(MX,), bigC=(CC, (0, 0, 0), (RC,) * 3), big1=(tuple(Vector(MO)), (0, 0, 0), (1.0,) * 3))
seq(jace, "head", [(55.4, -30, 0, 0), (58.1, -30, 0, 0)])
for f in range(F(55.4), F(58.1) + 1):
    t = (f - 1) / FPS
    r = 1.2 + (RO - 1.2) * eout((t - 55.4) / 0.6) if t < 56.0 else RO
    ctr = Vector(MO) + (P1 - Vector(MO)).normalized() * r
    if t >= 55.99:  # bump: push in, squish, rebound
        k = math.sin(math.pi * clamp01((t - 55.99) / 0.5)) * math.exp(-2 * max(0, t - 55.99))
        ctr = ctr + dvec * (-0.6 * k); sq = 1 - 0.08 * k
    else: sq = 1.0
    w = 0.03 * math.sin(t * 11); dkey(big1, f, tuple(ctr), None, (r * (1 + w) * (2 - sq), r * (1 + w) * (2 - sq), r * (1 - w) * sq))
    if t < 57.54:
        kk = math.sin(math.pi * clamp01((t - 56.05) / 0.6)) * (1 if t > 56.05 else 0) + 0.04 * math.sin(t * 25) * (t > 56.6)
        dkey(bigC, f, CC, None, (RC * (1 + 0.07 * kk), RC * (1 - 0.05 * kk), RC * (1 + 0.04 * kk)))
dkey(bigC, F(57.54), CC, None, (0.001,) * 3); burst("bstK2", 57.54, CC, 4.5, 16, CHGUM, 0.6)
for o in GOO: popin(o, 57.6, 1.0, 0.2)
set_expr(count, 56.1, "O"); set_expr(count, 57.6, "angry")
for i, q in enumerate(crowd[:6]): seq(q, "armR", [(55.4, -10, 0, 0), (57.5, -10, 0, 0), (57.7, -170, -20, 0)])
hop(bean, 57.65, 0.6, 0.4)
sfx(55.99, "boing_big"); sfx(57.54, "pop_huge"); sfx(57.6, "splat"); sfx(57.8, "cheer")
setl(55.4, *SHADE); dim(SUNL, "energy", SHADE[0], LIT[0], 57.54, 57.9); dim(FILLL, "energy", SHADE[1], LIT[1], 57.54, 57.9); dim(RIML, "energy", SHADE[2], LIT[2], 57.54, 57.9)
dim(WORLD_AMB, "default_value", SHADE[3], LIT[3], 57.54, 57.9); dim(WORLD_SKY, "default_value", SHADE[4], LIT[4], 57.54, 57.9)

# ===== L1 58.10-60.45 "Somebody... unstick me!" =====
setl(58.1, *LIT)
props(58.1, mach=(MX,))
stage(58.1, [(count, CW, 0.0, "angry")])
for o in GOO: show(o, 58.1)
talk(count, 58.2, 60.23, 0.12, 1.8)
for f in range(F(58.1), F(60.45) + 1):
    t = (f - 1) / FPS; a = 9 * math.sin(t * 13) * (0.6 + 0.4 * math.sin(t * 3)); b_ = count["body"]
    b_.rotation_euler = R(0, a, 0); b_.keyframe_insert("rotation_euler", frame=f)
seq(count, "armL", [(58.1, -60, 0, 20), (58.5, -75, 0, 25), (58.9, -60, 0, 20), (59.3, -80, 0, 25), (59.7, -60, 0, 20), (60.1, -80, 0, 25)])
seq(count, "armR", [(58.1, -60, 0, -20), (58.6, -80, 0, -25), (59.0, -60, 0, -20), (59.4, -80, 0, -25), (59.8, -60, 0, -20), (60.2, -80, 0, -25)])
set_expr(count, 59.21, "cry")
sfx(58.3, "squish"); sfx(59.21, "squish")

# ===== L2 60.45-62.15 I got the golden keys =====
JL = (33.3, -20.5, 0)
spots = [(jace, JL, to_cam(33.3, -20.5, 33.5, -15.8), "grin"), (bean, (34.8, -20.2, 0), face_dir(34.8, -20.2, 33.5, -15.8), "grin")]
for i, q in enumerate(crowd[:5]): spots.append((q, (30.2 + 1.6 * i + (1.5 if i > 1 else 0), -22.4 - 0.5 * (i % 2), 0), to_cam(30.2 + 1.6 * i, -22.4, 33.5, -15.8), "grin"))
stage(60.45, spots); dog_put(60.45, (31.8, -19.4, 0), face_dir(31.8, -19.4, 33.5, -15.8)); dog_wag(60.45, 62.15, 40, 0.22)
seq(jace, "armR", [(60.45, -30, 0, 10), (61.1, -30, 0, 10), (61.29, -175, -10, 0), (62.15, -170, -10, 0)]); seq(jace, "armL", [(60.45, -30, 0, -10), (61.35, -30, 0, -10), (61.5, -150, 30, 0)])
popin(keys, 61.29, 1.3, 0.3); sparkle("spkL2", 61.35, (JL[0] - 0.7, JL[1] + 0.6, 4.0), 1.2)
hop(jace, 61.3, 0.45, 0.4); hop(bean, 61.4, 0.7, 0.45)
for i, q in enumerate(crowd[:5]): seq(q, "armL", [(60.45, -20, 0, 0), (61.3, -20, 0, 0), (61.5 + 0.04 * i, -170, 20, 0)]); seq(q, "armR", [(60.45, -20, 0, 0), (61.3, -20, 0, 0), (61.5 + 0.04 * i, -170, -20, 0)])
sfx(61.29, "chime"); sfx(61.35, "cheer")

# ===== M1 62.15-64.30 when we opened the factory... =====
JM = (33.3, -26.4, 0); BM = (34.5, -26.1, 0)
stage(62.15, [(jace, JM, 0.0, "smile"), (bean, BM, 0.0, "grin")]); show(keys, 62.15)
seq(jace, "armR", [(62.15, -40, 0, 0), (62.45, -95, 0, 0), (62.75, -100, 0, 0), (62.9, -100, 50, 0), (63.15, -40, 0, 0)])
dkey(jace["root"], F(62.15), JM, (0, 0, 0)); track(jace["root"], 62.15, 62.75, lambda t: ((JM[0], JM[1] - 0.6 * eio((t - 62.15) / 0.6), 0), (0, 0, 0), None))
track(jace["root"], 63.1, 63.6, lambda t: ((JM[0] - 0.3 * eio((t - 63.1) / 0.5), JM[1] - 0.6 + 0.9 * eio((t - 63.1) / 0.5), 0), (0, 0, 0), None))
for d, sg in zip(DOORS, (-1, 1)):
    dkey(d, F(62.15), None, (0, 0, 0)); dkey(d, F(63.0), None, (0, 0, 0))
    for f in range(F(63.0), F(63.9) + 1):
        u = ((f - 1) / FPS - 63.0) / 0.9; dkey(d, f, None, (0, 0, math.radians(-105 * sg) * eback(u, 1.2)))
dkey(FLOCK, F(62.15), (FAC[0], FRONT + 0.34, 2.0), None, (1, 1, 1)); dkey(FLOCK, F(62.95), (FAC[0], FRONT + 0.34, 2.0), None, (1, 1, 1))
for f in range(F(62.95), F(63.4) + 1):
    u = ((f - 1) / FPS - 62.95) / 0.45; dkey(FLOCK, f, (FAC[0], FRONT + 0.34 - 0.6 * u, 2.0 - 2.0 * u * u), (u * 3, 0, 0), (1, 1, 1))
dkey(FLOCK, F(63.4) + 1, (FAC[0], FRONT + 1.0, 0.1), (3, 0, 0), (1, 1, 1))
dkey(FLOCK, F(62.15) - 1, (FAC[0], FRONT + 0.34, 2.0), (0, 0, 0), (1, 1, 1)); dkey(FLOCK, 1, (FAC[0], FRONT + 0.34, 2.0), (0, 0, 0), (1, 1, 1))
hop(bean, 62.5, 0.3, 0.3); set_expr(jace, 63.5, "worried"); set_expr(bean, 63.5, "O")
seq(bean, "head", [(62.15, 0, 0, 0), (63.4, 0, 0, 0), (63.7, 0, 0, -30)])
sfx(62.9, "clank"); sfx(63.0, "creak"); sfx(63.3, "creak")

# ===== M2 64.30-66.00 a giant bubble rolled out =====
RX = 1.9; BX0 = (FAC[0], FRONT + 0.3 + 1.0, RX); BX1 = (FAC[0] + 0.2, FRONT + 4.6, RX)   # + is toward the plaza? factory front faces +y
BX0 = (FAC[0], FRONT + 0.2, RX); BX1 = (FAC[0] + 0.2, FRONT + 4.7, RX)
stage(64.3, [(jace, (31.2, -23.6, 0), face_dir(31.2, -23.6, FAC[0], FRONT), "O"), (bean, (35.4, -23.2, 0), face_dir(35.4, -23.2, FAC[0], FRONT), "O")])
for d, sg in zip(DOORS, (-1, 1)): dkey(d, F(64.3), None, (0, 0, math.radians(-105 * sg)))
dkey(FLOCK, F(64.3), (FAC[0], FRONT + 1.0, 0.1), (3, 0, 0), (1, 1, 1))
def bxp(t):
    u = clamp01((t - 64.35) / 1.55); return lerp(BX0, BX1, eio(u))
props(64.3, bigX=(BX0, (0, 0, 0), (RX,) * 3))
for f in range(F(64.3), F(66.0) + 1):
    t = (f - 1) / FPS; p_ = bxp(t); dkey(bigX, f, p_, (0, 0, 0), (RX,) * 3)
    dkey(stranger["root"], f, (p_[0], p_[1], p_[2] - RX + 0.12), (0, 0, math.pi))
for f in range(F(64.35), F(65.9) + 1):
    t = (f - 1) / FPS; ph = (t - 64.35) / 0.3 * math.pi; w = min(1, (t - 64.35) / 0.25, (65.9 - t) / 0.25)
    for side, sg in (("legL", 1), ("legR", -1)): o = stranger[side]; o.rotation_euler = R(28 * math.sin(ph) * sg * w, 0, 0); o.keyframe_insert("rotation_euler", frame=f)
    for side, sg in (("armL", -1), ("armR", 1)): o = stranger[side]; o.rotation_euler = R(25 * math.sin(ph) * sg * w, 0, 0); o.keyframe_insert("rotation_euler", frame=f)
stranger["root"].scale = (0.62,) * 3; stranger["root"].keyframe_insert("scale", frame=1)
for p_, d_ in ((jace, (-1.0, 0.8)), (bean, (1.0, 0.8))):
    r0 = p_["root"]; st_ = (31.2, -23.6) if p_ is jace else (35.4, -23.2)
    track(r0, 64.9, 65.4, lambda t, st_=st_, d_=d_, p_=p_: ((st_[0] + d_[0] * eio((t - 64.9) / 0.5), st_[1] + d_[1] * eio((t - 64.9) / 0.5), 0.35 * math.sin(math.pi * clamp01((t - 64.9) / 0.5))), (0, 0, face_dir(st_[0], st_[1], FAC[0], FRONT)), None))
for q in (jace, bean): seq(q, "armL", [(64.3, -20, 0, 0), (64.9, -20, 0, 0), (65.05, -150, 30, 0)]); seq(q, "armR", [(64.3, -20, 0, 0), (64.9, -20, 0, 0), (65.05, -150, -30, 0)])
sfx(64.4, "rumble_s"); sfx(65.01, "whoosh"); sfx(65.05, "gasp")

# ===== M3 66.00-68.20 ...and someone was inside it =====
BXF = BX1
stage(66.0, [])
props(66.0, bigX=(BXF, (0, 0, 0), (RX,) * 3))
for f in range(F(66.0), F(DUR) + 1):
    t = (f - 1) / FPS; rock = 0.03 * math.sin((t - 66.0) * 4) * math.exp(-(t - 66.0) * 1.2)
    dkey(bigX, f, (BXF[0], BXF[1] + rock, BXF[2]), (0, 0, 0), (RX,) * 3)
put(stranger, 66.0, (BXF[0], BXF[1], BXF[2] - RX + 0.12), math.pi)
seq(stranger, "head", [(66.0, 0, 0, 0), (66.7, 0, 0, 0), (66.95, 0, 18, 0), (68.2, 0, 15, 0)])
seq(stranger, "armR", [(66.0, 0, 0, 0), (67.3, 0, 0, 0), (67.55, -160, 0, 10), (67.75, -150, 0, -20), (67.95, -160, 0, 10), (68.2, -150, 0, -20)])
vis(strg_eyes, 66.0, False); vis(strg_eyes, 66.1, True)
for f, sc in ((F(66.79) - 1, 1.0), (F(66.79), 0.1), (F(66.79) + 2, 0.1), (F(66.79) + 3, 1.0)):
    for o in strg_eyes: dkey(o, f, None, None, (1, 1, sc))
for o in strg_eyes: dkey(o, F(66.0), None, None, (1, 1, 1))
sfx(66.1, "hum"); sfx(66.82, "sting_big")
json.dump(sorted(EV, key=lambda e: e["t"]), open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])) if sys.argv[0].endswith(".py") else ".", "events.json"), "w"), indent=0)

# ---------- cameras: (start, end, keys[(t, loc, target)], lens) ----------
SHOTS = {
    "A1": (0.0, 5.45, [(0, (28.7, -10.2, 1.25), (28.3, -14.5, 2.4)), (2.6, (28.9, -9.2, 1.5), (28.4, -14.8, 2.9)), (5.45, (29.2, -7.6, 1.9), (28.6, -15.5, 3.6))], 24),
    "B1": (5.45, 7.62, [(5.45, (11.6, -1.6, 1.9), (11.0, 3.4, 2.2)), (7.62, (11.4, -0.8, 1.95), (11.0, 3.4, 2.25))], 30),
    "B2": (7.62, 9.92, [(7.62, (22.6, -10.6, 1.8), (22.8, -16.0, 1.75)), (9.92, (22.9, -11.3, 1.85), (23.0, -16.0, 1.9))], 28),
    "C1": (9.92, 10.85, [(9.92, (23.4, -13.0, 1.15), (23.5, -16.5, 2.05)), (10.85, (23.45, -13.25, 1.1), (23.5, -16.5, 2.15))], 26),
    "C2": (10.85, 13.05, [(10.85, (22.6, -11.4, 1.95), (22.9, -15.1, 1.8)), (13.05, (22.65, -11.9, 1.95), (22.9, -15.1, 1.85))], 30),
    "D1": (13.05, 15.90, [(13.05, (28.6, -10.1, 2.0), (28.2, -14.4, 2.2)), (14.4, (28.55, -10.6, 2.05), (28.2, -14.4, 2.25)), (15.9, (28.5, -10.9, 2.1), (28.1, -14.5, 2.3))], 28),
    "D2": (15.90, 17.62, [(15.9, (28.15, -11.9, 2.6), (28.0, -14.5, 2.45)), (17.62, (28.1, -12.15, 2.6), (28.0, -14.5, 2.48))], 32),
    "E1": (17.62, 18.58, [(17.62, (28.5, -11.0, 1.45), (29.4, -13.4, 1.4)), (18.58, (28.55, -11.2, 1.45), (29.4, -13.4, 1.5))], 28),
    "E2": (18.58, 22.26, [(18.58, (34.4, -15.9, 1.6), (28.2, -14.4, 2.8)), (20.5, (34.7, -16.0, 1.8), (28.2, -14.4, 3.6)), (22.26, (34.9, -16.1, 2.2), (28.2, -14.4, 5.4))], 24),
    "F1": (22.26, 26.70, [(22.26, (57.4, -41.5, 5.0), (59.4, -29.0, 6.6)), (24.4, (57.5, -41.2, 5.9), (59.4, -29.0, 7.6)), (26.7, (57.6, -40.9, 6.8), (59.3, -29.0, 8.7))], 26),
    "G1": (26.70, 29.47, [(26.7, (26.6, -9.4, 1.7), (27.0, -13.8, 1.4)), (29.47, (26.9, -9.9, 1.6), (27.4, -13.8, 1.4))], 26),
    "G2": (29.47, 32.80, [(29.47, (27.5, -10.3, 1.25), (27.4, -13.4, 1.15)), (32.8, (27.55, -10.8, 1.3), (27.4, -13.4, 1.2))], 30),
    "H1": (32.80, 34.70, [(32.8, (27.2, -10.4, 3.3), (31.5, -16.0, 1.2)), (34.7, (27.5, -10.7, 3.1), (31.8, -16.0, 1.25))], 22),
    "H2": (34.70, 37.45, [(34.7, (41.0, -8.2, 0.55), (52.0, -3.4, 2.6)), (36.6, (40.6, -8.0, 0.6), (40.0, -3.4, 3.0)), (37.45, (40.5, -7.9, 0.62), (39.2, -3.4, 3.1))], 22),
    "H3": (37.45, 42.05, [(37.45, (36.5, -7.4, 0.95), (37.9, -3.3, 3.6)), (40.2, (36.7, -7.6, 1.0), (38.2, -3.3, 4.0)), (42.05, (36.6, -8.6, 1.0), (38.6, -3.3, 5.8))], 24),
    "I1": (42.05, 45.25, [(42.05, (31.5, -19.5, 1.3), (36.5, -5.5, 6.0)), (45.25, (31.2, -20.2, 1.4), (36.8, -5.5, 9.5))], 20),
    "J1": (45.25, 47.20, [(45.25, (34.2, -8.6, 1.7), (35.8, -12.6, 1.3)), (47.2, (34.5, -9.1, 1.7), (36.4, -13.3, 1.5))], 26),
    "J2": (47.20, 48.20, [(47.2, (36.35, -10.7, 0.45), (36.5, -13.35, 2.2)), (48.2, (36.4, -10.9, 0.45), (36.5, -13.35, 2.3))], 24),
    "J3": (48.20, 52.88, [(48.2, (32.7, -9.0, 2.1), (32.4, -12.9, 1.6)), (50.3, (35.4, -9.0, 2.05), (35.4, -12.9, 1.5)), (52.88, (39.0, -9.1, 1.9), (39.9, -13.0, 1.2))], 22),
    "K1": (52.88, 55.40, [(52.88, (34.3, -8.5, 2.0), (34.0, -12.2, 1.9)), (55.4, (34.2, -8.9, 2.1), (34.0, -12.2, 2.3))], 30),
    "K2": (55.40, 58.10, [(55.4, (48.4, -17.4, 2.4), (36.0, -7.6, 9.6)), (58.1, (48.9, -17.9, 2.6), (36.1, -7.6, 9.6))], 20),
    "L1": (58.10, 60.45, [(58.1, (36.9, -7.0, 2.4), (37.8, -3.4, 2.7)), (60.45, (37.0, -6.6, 2.4), (37.8, -3.4, 2.8))], 28),
    "L2": (60.45, 62.15, [(60.45, (33.5, -15.6, 2.1), (33.4, -20.6, 2.5)), (62.15, (33.55, -16.0, 2.2), (33.4, -20.6, 2.7))], 26),
    "M1": (62.15, 64.30, [(62.15, (32.3, -21.0, 2.6), (33.2, -28.0, 2.4)), (64.3, (32.5, -21.6, 2.5), (33.1, -28.0, 2.3))], 26),
    "M2": (64.30, 66.00, [(64.3, (38.6, -18.6, 2.3), (33.4, -25.4, 2.0)), (66.0, (38.3, -18.3, 2.2), (33.3, -24.4, 2.0))], 24),
    "M3": (66.00, DUR, [(66.0, (33.25, -18.6, 2.15), (33.2, -23.2, 1.95)), (DUR, (33.25, -19.2, 2.05), (33.2, -23.2, 1.95))], 30),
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
