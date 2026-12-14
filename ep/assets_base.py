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
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0) if parent else loc, rotation=rot)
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
    win=mat("win", (1, 0.45, 0.12), emit=1.3, ecol=(1, 0.42, 0.1)), windark=mat("windark", (0.01, 0.01, 0.02)),
    door=mat("door", (0.15, 0.07, 0.03)), paper=mat("paper", (0.45, 0.42, 0.36)),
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

