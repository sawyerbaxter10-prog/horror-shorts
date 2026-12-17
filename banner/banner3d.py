import sys, os, math
os.chdir('/home/claude/horror-shorts/ep4'); sys.argv=['x']
exec(open('scene.py').read().split('if __name__')[0])
def clear(o):
    if o.animation_data: o.animation_data_clear()
for o in bpy.data.objects: clear(o)
for L in bpy.data.lights: clear(L)
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.animation_data: m.node_tree.animation_data_clear()
for o in bpy.data.objects:
    if o.name.startswith(("bl","chH")): o.hide_render=True
    else: o.hide_render=False
def put(p, loc, rz, armR=-62, armL=-55, head=(0,0,0)):
    p["root"].location=loc; p["root"].rotation_euler=(0,0,rz)
    for k in ("legL","legR"): p[k].rotation_euler=(0,0,0)
    p["armR"].rotation_euler=(math.radians(armR),0,0); p["armL"].rotation_euler=(math.radians(armL),0,0)
    p["head"].rotation_euler=tuple(math.radians(h) for h in head)
for p in (hale, ortiz, ray, haleC): p["root"].location=(0,0,-50)
put(milo, (2.5, -3.0, 0), math.radians(-12), 0, 0, (2, 0, -8))
mL.energy=12
for i,(p,x) in enumerate(zip(CR,(-3.6,-2.3,-1.0,0.2))):
    p['root'].location=(0,0,-50); continue
    put(p,(x, 1.6+0.3*(i%2), 0), math.radians(random.uniform(-10,10)), head=(6, random.uniform(-14,14), 0))
cam_o = cam("cam_banner", [(0, (0.6, -10.5, 2.7), (0.6, 4, 2.75))], 30)
S.camera = cam_o; S.frame_set(1)
S.render.engine = "BLENDER_EEVEE"
S.eevee.taa_render_samples = 8
S.render.resolution_x, S.render.resolution_y = 2560, 1440
S.view_settings.view_transform = "Standard"; S.view_settings.exposure = 0.7
S.render.filepath = "/home/claude/horror-shorts/banner/raw.png"
bpy.ops.render.render(write_still=True)
