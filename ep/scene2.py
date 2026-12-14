"""Phone-call episode. Reuses town + character kit from scene.py. Global timeline frame=t*30+1."""
import bpy, math, sys, os
from mathutils import Vector
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scene.py')).read()
exec(_src.split('# Dale: blue shirt')[0])

def phone(name, hand_parent, scr):
    o = box(name, (0, 0, 0), (0.18, 0.06, 0.34), C["black"], hand_parent); o.location = (0, -0.05, -1.15)
    s = box(name + "_scr", (0, 0, 0), (0.14, 0.01, 0.26), scr, o); s.location = (0, -0.035, 0)
    return o

def scrmat(n, e=6): return mat(n, (0.6, 0.85, 1.0), emit=e, ecol=(0.55, 0.8, 1.0))

def double(name, shirt, pants, eyecol=(1, 0.2, 0.15), e=30):
    p = char(name, shirt, pants, head=C["black"])
    face(p, name, eye=mat(name + "_eye", eyecol, emit=e), mouth=False)
    L = bpy.data.lights.new(name + "_eL", "POINT"); L.energy = 0; L.color = eyecol; L.shadow_soft_size = 0.05
    lo = bpy.data.objects.new(name + "_eL", L); S.collection.objects.link(lo); lo.parent = p["head"]; lo.location = (0, -0.6, 0.42)
    p["eL"] = L; return p

def ekey(light, t, e):
    light.energy = e; light.keyframe_insert("energy", frame=F(t))

def to_ear(p, t, dur=0.35, side="R"):
    pose(p, "arm" + side, t, 0); pose(p, "arm" + side, t + dur, -140, 0, -30 if side == "R" else 30)

def room(x0, wall, floor, h=4.4, back=None):
    """open room centered at x0; back wall y=+4, front wall y=-7. back: list of (x0off, zc, w, hh) holes."""
    box(f"r{x0}_floor", (x0, -1, 0), (14, 12, 0.1), floor)
    box(f"r{x0}_ceil", (x0, -1, h), (14, 12, 0.1), wall)
    box(f"r{x0}_wW", (x0 - 6, -1, h / 2), (0.2, 12, h), wall); box(f"r{x0}_wE", (x0 + 6, -1, h / 2), (0.2, 12, h), wall)
    box(f"r{x0}_wS", (x0, -7, h / 2), (14, 0.2, h), wall)
    # back wall with one rectangular hole
    if back:
        hx, hz, hw, hh = back
        l, r_ = -7, 7
        box(f"r{x0}_bL", (x0 + (l + hx - hw / 2) / 2, 4, h / 2), (hx - hw / 2 - l, 0.2, h), wall)
        box(f"r{x0}_bR", (x0 + (r_ + hx + hw / 2) / 2, 4, h / 2), (r_ - hx - hw / 2, 0.2, h), wall)
        zb, zt = hz - hh / 2, hz + hh / 2
        if zb > 0.01: box(f"r{x0}_bB", (x0 + hx, 4, zb / 2), (hw, 0.2, zb), wall)
        box(f"r{x0}_bT", (x0 + hx, 4, (zt + h) / 2), (hw, 0.2, h - zt), wall)
    else:
        box(f"r{x0}_wN", (x0, 4, h / 2), (14, 0.2, h), wall)
    box(f"r{x0}_base", (x0, 3.88, 0.15), (12, 0.05, 0.3), mat("trim", (0.05, 0.04, 0.03)))
    # frame on wall
    box(f"r{x0}_pic", (x0 - 3.6, 3.86, 2.6), (1.3, 0.05, 1.0), mat("picfr", (0.08, 0.05, 0.03)))
    box(f"r{x0}_picin", (x0 - 3.6, 3.83, 2.6), (1.05, 0.03, 0.75), mat("picin", (0.12, 0.14, 0.1)))

def lamp(name, loc, e=220, col=(1, 0.6, 0.3)):
    l = bpy.data.lights.new(name, "POINT"); l.energy = e; l.color = col; l.shadow_soft_size = 0.15
    o = bpy.data.objects.new(name, l); S.collection.objects.link(o); o.location = loc; return l

def couch(n, x, y, col):
    m = mat(n, col)
    box(n + "_s", (x, y, 0.45), (3.2, 1.3, 0.6), m); box(n + "_b", (x, y + 0.55, 1.1), (3.2, 0.3, 1.0), m)
    box(n + "_aL", (x - 1.6, y, 0.8), (0.3, 1.3, 0.7), m); box(n + "_aR", (x + 1.6, y, 0.8), (0.3, 1.3, 0.7), m)

def floorlamp(n, x, y):
    box(n + "_p", (x, y, 0.9), (0.1, 0.1, 1.8), C["post"]); box(n + "_sh", (x, y, 1.95), (0.55, 0.55, 0.45), C["win"])

def sit(p, t, loc, rz):
    place(p, t, loc, rz)
    for s in ("L", "R"): pose(p, "leg" + s, t, -90)

def door_hinge(n, x, y, w=1.5, hh=3.0, col=None):
    hp = empty(n + "_hinge", (x - w / 2, y, 0))
    box(n, (0, 0, 0), (w, 0.12, hh), col or C["door"], hp).location = (w / 2, 0, hh / 2)
    box(n + "_knob", (0, 0, 0), (0.12, 0.2, 0.12), mat("brass", (0.6, 0.45, 0.1), rough=0.3), hp).location = (w - 0.2, -0.1, 1.4)
    return hp

FLOOR = mat("floorw", (0.13, 0.08, 0.05))
ROOMS = {}
# ---------------- Hale room x=200: doorway behind him ----------------
H0 = 200
room(H0, mat("wHale", (0.22, 0.2, 0.17)), FLOOR, back=(2.2, 1.6, 1.7, 3.2))
box("hall_dark", (H0 + 2.2, 7, 2), (4, 0.2, 4), C["black"])
box("hall_wl", (H0 + 1.2, 5.5, 2), (0.2, 3, 4), mat("wHaleD", (0.05, 0.045, 0.04))); box("hall_wr", (H0 + 3.2, 5.5, 2), (0.2, 3, 4), mat("wHaleD", (0.05, 0.045, 0.04)))
couch("hcouch", H0 - 2.6, 2.6, (0.25, 0.1, 0.08)); floorlamp("hfl", H0 - 4.6, 3.0)
lamp("hL", (H0 - 4.3, 2.5, 2.4), 260); lamp("hL2", (H0 + 0.5, -3.5, 3.6), 70, (0.5, 0.6, 1.0))
hale = char("hale", mat("haleS", (0.12, 0.25, 0.35)), mat("haleP", (0.2, 0.18, 0.15)))
face(hale, "hale"); box("hale_hair", (0, 0, 0), (0.74, 0.7, 0.14), mat("dkhair", (0.08, 0.05, 0.03)), hale["head"]).location = (0, 0.02, 0.72)
hph = phone("hale_ph", hale["armR"], scrmat("scrH"))
haleX = double("haleX", mat("haleS", (0.12, 0.25, 0.35)), mat("haleP", (0.2, 0.18, 0.15)))
box("haleX_hair", (0, 0, 0), (0.74, 0.7, 0.14), mat("dkhair", (0.08, 0.05, 0.03)), haleX["head"]).location = (0, 0.02, 0.72)
phone("haleX_ph", haleX["armR"], scrmat("scrHX", 3))
# ---------------- Ortiz room x=240: staircase up to landing ----------------
O0 = 240
room(O0, mat("wOrtiz", (0.17, 0.2, 0.22)), FLOOR, h=9.0)
stm = mat("stair", (0.14, 0.09, 0.06))
for i in range(12):
    box(f"st_{i}", (O0 - 2.5 + i * 0.55, 3.0, 0.32 + i * 0.32), (0.55, 1.6, 0.64 + i * 0.64 * 0 + 0.0), stm).scale.z = 1
    box(f"stf_{i}", (O0 - 2.5 + i * 0.55, 3.0, (0.32 + i * 0.32) / 2), (0.55, 1.6, 0.32 + i * 0.32), stm)
box("landing", (O0 + 5.0, 2.6, 3.9), (2.2, 2.6, 0.25), stm)
box("rail", (O0 + 1.0, 2.15, 4.4), (7.5, 0.1, 0.1), stm).rotation_euler = (0, -math.atan(0.32 / 0.55), 0)
box("landing_rail", (O0 + 3.95, 1.35, 4.6), (0.1, 0.1, 1.2), stm)
lamp("oL", (O0 - 2.5, -1.5, 3.0), 200); lamp("oRed", (O0 + 5.0, 2.5, 6.4), 140, (1, 0.12, 0.08))
ortiz = char("ortiz", mat("ortS", (0.45, 0.2, 0.3)), mat("ortP", (0.15, 0.15, 0.2)))
face(ortiz, "ortiz"); box("ortiz_hair", (0, 0, 0), (0.76, 0.72, 0.16), mat("blk_hair", (0.03, 0.02, 0.02)), ortiz["head"]).location = (0, 0.02, 0.72)
box("ortiz_hairb", (0, 0, 0), (0.76, 0.2, 0.8), mat("blk_hair", (0.03, 0.02, 0.02)), ortiz["head"]).location = (0, 0.3, 0.3)
phone("ortiz_ph", ortiz["armR"], scrmat("scrO"))
ortizX = double("ortizX", mat("ortS", (0.45, 0.2, 0.3)), mat("ortP", (0.15, 0.15, 0.2)))
box("ortizX_hair", (0, 0, 0), (0.76, 0.72, 0.16), mat("blk_hair", (0.03, 0.02, 0.02)), ortizX["head"]).location = (0, 0.02, 0.72)
box("ortizX_hairb", (0, 0, 0), (0.76, 0.2, 0.8), mat("blk_hair", (0.03, 0.02, 0.02)), ortizX["head"]).location = (0, 0.3, 0.3)
# ---------------- Burt room x=280: front door ----------------
B0 = 280
room(B0, mat("wBurt", (0.2, 0.16, 0.12)), FLOOR, back=(2.0, 1.5, 1.5, 3.0))
bdoor = door_hinge("bdoor", B0 + 2.0, 4.0)
box("porch", (B0 + 2, 5.6, 0.05), (4, 3, 0.1), C["walk"]); box("porch_dark", (B0 + 2, 9, 2), (8, 0.2, 5), mat("nightbg", (0.01, 0.015, 0.04)))
porchL = lamp("porchL", (B0 + 2.9, 4.6, 3.3), 0, (0.55, 0.7, 1.0))
couch("bcouch", B0 - 2.2, 1.2, (0.12, 0.18, 0.12)); floorlamp("bfl", B0 - 4.4, 2.0)
box("btable", (B0 - 2.2, -0.6, 0.3), (1.8, 0.9, 0.6), mat("wood", (0.15, 0.08, 0.04)))
bscr = scrmat("scrB", 0)
bph = box("burt_ph", (B0 - 2.3, -0.6, 0.63), (0.18, 0.34, 0.05), C["black"]); box("burt_scr", (B0 - 2.3, -0.6, 0.66), (0.14, 0.26, 0.01), bscr)
lamp("bL", (B0 - 4.1, 1.6, 2.3), 230); lamp("bFill", (B0 - 1.8, -2.8, 2.0), 90, (0.5, 0.65, 1.0))
burt = char("burt", mat("burtS", (0.3, 0.28, 0.2)), mat("burtP", (0.12, 0.12, 0.15)))
face(burt, "burt", mouth=False)
box("burt_beard", (0, 0, 0), (0.6, 0.06, 0.3), mat("white", (0.85, 0.85, 0.85)), burt["head"]).location = (0, -0.35, 0.18)
box("burt_bald", (0, 0, 0), (0.74, 0.5, 0.1), mat("white", (0.85, 0.85, 0.85)), burt["head"]).location = (0, 0.12, 0.6)
burtX = double("burtX", mat("burtS", (0.3, 0.28, 0.2)), mat("burtP", (0.12, 0.12, 0.15)), eyecol=(0.85, 0.95, 1))
box("burtX_beard", (0, 0, 0), (0.6, 0.06, 0.3), mat("white", (0.85, 0.85, 0.85)), burtX["head"]).location = (0, -0.35, 0.18)
# ---------------- Milo room x=320: window ----------------
M0 = 320
room(M0, mat("wMilo", (0.12, 0.14, 0.2)), FLOOR, back=(0.0, 2.2, 3.0, 1.9))
box("m_sill", (M0, 3.8, 1.2), (3.4, 0.5, 0.12), mat("trim", (0.05, 0.04, 0.03)))
box("m_mull", (M0, 4.0, 2.2), (0.08, 0.1, 1.9), mat("trim", (0.05, 0.04, 0.03))); box("m_mullh", (M0, 4.0, 2.2), (3.0, 0.1, 0.08), mat("trim", (0.05, 0.04, 0.03)))
box("m_curL", (M0 - 2.0, 3.75, 2.4), (0.9, 0.12, 3.0), mat("curtain", (0.25, 0.05, 0.06))); box("m_curR", (M0 + 2.0, 3.75, 2.4), (0.9, 0.12, 3.0), mat("curtain", (0.25, 0.05, 0.06)))
box("m_yard", (M0, 8, -0.05), (20, 8, 0.1), C["grass"]); box("m_fence", (M0, 11.5, 0.6), (20, 0.15, 1.2), C["trunk"])
box("m_bg", (M0, 16, 4), (40, 0.2, 12), mat("nightbg", (0.01, 0.015, 0.04)))
lamp("mOut", (M0 + 1.0, 6.4, 3.4), 260, (0.5, 0.65, 1.0))
couch("mcouch", M0 + 1.3, 1.0, (0.2, 0.12, 0.18))
lamp("mL", (M0 - 4.0, -3.0, 2.5), 90)
def make_milo(n, eye_e=40):
    m = char(n, mat("miloS", (0.85, 0.65, 0.02), rough=0.25), mat("miloP", (0.04, 0.04, 0.05)), head=C["black"])
    face(m, n, eye=mat(n + "eye", (1, 0.95, 0.8), emit=eye_e), mouth=False)
    box(n + "_beanie", (0, 0, 0), (0.76, 0.72, 0.3), mat("red", (0.6, 0.02, 0.02)), m["head"]).location = (0, 0, 0.78)
    box(n + "_hood", (0, 0, 0), (0.86, 0.3, 0.8), mat("miloS", (0.85, 0.65, 0.02)), m["head"]).location = (0, 0.32, 0.35)
    box(n + "_coat", (0, 0, 0), (1.12, 0.62, 0.75), mat("miloS", (0.85, 0.65, 0.02)), m["root"]).location = (0, 0, 0.8)
    L = bpy.data.lights.new(n + "_eL", "POINT"); L.energy = 0; L.color = (1, 0.95, 0.8); L.shadow_soft_size = 0.05
    lo = bpy.data.objects.new(n + "_eL", L); S.collection.objects.link(lo); lo.parent = m["head"]; lo.location = (0, -0.6, 0.42)
    m["eL"] = L; return m
milo = make_milo("milo"); phone("milo_ph", milo["armR"], scrmat("scrM"))
miloX = make_milo("miloX", 25); phone("miloX_ph", miloX["armR"], scrmat("scrMX", 3))

# ================= animation =================
for p in (hale, haleX, ortiz, ortizX, burt, burtX, milo, miloX): place(p, 0, OFF, 0)
# A 0-4.43 town. B 4.43-10.44 Hale
appear(hale, 4.4, (H0 - 0.3, 0.2, 0), 0)
pose(hale, "armR", 4.4, 0); to_ear(hale, 4.95, 0.4)
pose(hale, "head", 4.4, 0); pose(hale, "head", 6.5, 0); pose(hale, "head", 7.6, 6, 0, 0)
# turn around 8.95-9.45
r = hale["root"]; r.rotation_euler.z = 0; r.keyframe_insert("rotation_euler", frame=F(8.95))
r.rotation_euler.z = math.pi; r.keyframe_insert("rotation_euler", frame=F(9.5))
appear(haleX, 6.13, (H0 + 2.2, 4.9, 0), 0)
r = hale["root"]; r.location = (H0 - 0.3, 0.2, 0); r.keyframe_insert("location", frame=F(8.83) - 1); r.location = (H0 - 1.1, 0.4, 0); r.keyframe_insert("location", frame=F(8.83)); to_ear(haleX, 6.1, 0.01)
ekey(haleX["eL"], 6.13, 0); ekey(haleX["eL"], 9.55, 0); ekey(haleX["eL"], 9.85, 8)
for o in bpy.data.objects:
    if o.name.startswith("haleX_eye"): o.hide_render = True; o.keyframe_insert("hide_render", frame=F(0)); o.hide_render = False; o.keyframe_insert("hide_render", frame=F(9.85))
appear(hale, 10.44, OFF, 0, prev=(H0 - 1.1, 0.4, 0), prz=math.pi); appear(haleX, 10.44, OFF, 0, prev=(H0 + 2.2, 4.9, 0))
# C 10.44-15.55 Ortiz
OL = (O0 - 2.0, -0.6, 0)
appear(ortiz, 10.44, OL, 0.25); pose(ortiz, "armR", 10.4, 0); to_ear(ortiz, 10.9, 0.4)
pose(ortiz, "head", 12.3, 0); pose(ortiz, "head", 13.9, 22, 0, -25)
appear(ortizX, 10.44, (O0 + 5.0, 2.7, 4.03), -0.9); to_ear(ortizX, 10.4, 0.01)
ekey(ortizX["eL"], 10.44, 0); ekey(ortizX["eL"], 14.6, 0); ekey(ortizX["eL"], 14.85, 6)
appear(ortiz, 15.55, OFF, 0, prev=OL); appear(ortizX, 15.55, OFF, 0, prev=(O0 + 5.0, 2.7, 4.03))
# D 15.55-21.29 Burt
sit(burt, 15.5, (B0 - 2.2, 0.85, 0.5), 0)
r = burt["root"]; r.location = OFF; r.keyframe_insert("location", frame=F(15.5) - 1)
for t in [15.55 + i * 0.25 for i in range(10)]:
    bscr.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 8 if int((t - 15.55) / 0.25) % 2 == 0 else 1
    bscr.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert("default_value", frame=F(t))
bscr.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0
bscr.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert("default_value", frame=F(18.0))
pose(burt, "head", 15.55, 0); pose(burt, "head", 17.2, 0); pose(burt, "head", 17.9, -10, 0, 0)
# D2 18.05: Burt standing at door, back to camera
BD = (B0 + 1.6, 2.6, 0)
r.location = BD; r.keyframe_insert("location", frame=F(18.05)); r.rotation_euler.z = math.pi; r.keyframe_insert("rotation_euler", frame=F(18.05))
r.location = (B0 - 2.2, 0.85, 0.5); r.keyframe_insert("location", frame=F(18.05) - 1); r.rotation_euler.z = 0; r.keyframe_insert("rotation_euler", frame=F(18.05) - 1)
for s in ("L", "R"): pose(burt, "leg" + s, 18.0, -90); pose(burt, "leg" + s, 18.05, 0)
pose(burt, "armL", 18.05, 0); pose(burt, "armL", 18.9, -70); pose(burt, "armL", 19.6, -40)
bdoor.rotation_euler.z = 0; bdoor.keyframe_insert("rotation_euler", frame=F(18.9))
bdoor.rotation_euler.z = math.radians(-105); bdoor.keyframe_insert("rotation_euler", frame=F(19.5))
ekey(porchL, 18.9, 0); ekey(porchL, 19.15, 200)
appear(burtX, 18.05, (B0 + 2.0, 5.3, 0.1), 0)
ekey(burtX["eL"], 18.05, 0); ekey(burtX["eL"], 20.55, 0); ekey(burtX["eL"], 20.75, 6)
pose(burtX, "head", 19.8, 0); pose(burtX, "head", 20.6, 0); pose(burtX, "head", 20.75, 0, 0, 0)
pose(burtX, "armR", 18.05, 0); pose(burtX, "armR", 20.5, 0); pose(burtX, "armR", 20.8, -100)
appear(burt, 21.29, OFF, 0, prev=BD, prz=math.pi); appear(burtX, 21.29, OFF, 0, prev=(B0 + 2.0, 5.3, 0.1))
# E1 21.29-23.65 Milo walks on north sidewalk, phone at ear (town); E2 close
appear(milo, 21.29, (-31, 1.9, 0), math.pi / 2)
walk(milo, 21.29, 23.6, (-31, 1.9, 0), (-22.5, 1.9, 0), math.pi / 2, step=0.4)
for k in ("armR",): pass
# override arm after walk keys: keep phone at ear
for t in [21.29 + i * 0.4 for i in range(7)]: pose(milo, "armR", t, -140, 0, -30)
ekey(milo["eL"], 21.29, 2)
appear(milo, 23.65, (-14.0, 1.9, 0), 0, prev=(-22.5, 1.9, 0), prz=math.pi / 2)
for s in ("L", "R"): pose(milo, "leg" + s, 23.65, 0); pose(milo, "arm" + s, 23.65, 0)
pose(milo, "armR", 23.65, -140, 0, -30)
ekey(milo["eL"], 23.65, 1); ekey(milo["eL"], 25.4, 1); ekey(milo["eL"], 25.9, 6)
pose(milo, "head", 23.65, 0); pose(milo, "head", 25.5, 8, 0, 0)
# E3 26.12-27.93 + G 27.93-31.0 Milo room
MS = (M0 + 1.3, 0.75, 0.5)
appear(milo, 26.12, MS, math.pi, prev=(-14.0, 1.9, 0), prz=0)
for s in ("L", "R"): pose(milo, "leg" + s, 26.1, 0); pose(milo, "leg" + s, 26.12, -90)
pose(milo, "armR", 26.12, -140, 0, -30); pose(milo, "head", 26.12, 0); ekey(milo["eL"], 26.12, 0)
appear(miloX, 26.12, OFF, 0)
appear(miloX, 27.93, (M0 - 0.7, 5.2, 0), 0, prev=OFF)
pose(miloX, "armR", 27.9, -140, 0, -30); pose(miloX, "armL", 27.9, -95, 0, 0)
ekey(miloX["eL"], 27.93, 3)
# inside milo head turns slowly to camera 29.0-29.6 (owl turn), eyes flare
pose(milo, "head", 28.9, 0); pose(milo, "head", 29.55, 0, 0, 180)
ekey(milo["eL"], 29.3, 0); ekey(milo["eL"], 29.6, 10)
appear(milo, 31.0, OFF, 0, prev=MS, prz=math.pi); appear(miloX, 31.0, OFF, 0, prev=(M0 - 0.7, 5.2, 0))

def cam(name, keys, lens=28):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 600
    o = bpy.data.objects.new(name, cd); S.collection.objects.link(o)
    for t, loc, tgt in keys:
        o.location = loc; d = Vector(tgt) - Vector(loc)
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", frame=F(t))
    for fc in (o.animation_data.action.fcurves if hasattr(o.animation_data.action,'fcurves') else []):
        for kp in fc.keyframe_points: kp.interpolation = 'SINE'; kp.easing = 'EASE_IN_OUT'
    return o
# ================= shots =================
SHOTS = {
 "A": (0.0, 4.43, [(0, (-30, -5.5, 2.2), (-8, 4, 2.6)), (4.43, (-18.5, -1.5, 1.9), (-12, 6, 2.4))], 24),
 "B1": (4.43, 6.13, [(4.43, (H0 - 0.3, -5.5, 2.4), (H0 - 0.3, 0, 2.2)), (6.13, (H0 - 0.3, -4.6, 2.4), (H0 - 0.1, 0, 2.3))], 30),
 "B2": (6.13, 8.83, [(6.13, (H0 - 1.4, -3.4, 2.5), (H0 + 0.2, 1.0, 2.2)), (8.83, (H0 - 1.0, -2.5, 2.5), (H0 + 0.3, 1.0, 2.25))], 32),
 "B3": (8.83, 10.44, [(8.83, (H0 - 0.2, -3.8, 2.5), (H0 + 1.8, 4.6, 2.0)), (10.44, (H0 + 0.1, -3.0, 2.5), (H0 + 2.1, 4.6, 2.2))], 32),
 "C1": (10.44, 12.37, [(10.44, (O0 - 3.0, -5.5, 2.2), (O0 - 1.6, 0, 2.0)), (12.37, (O0 - 2.8, -4.7, 2.2), (O0 - 1.7, 0, 2.1))], 30),
 "C2": (12.37, 14.14, [(12.37, (O0 - 3.6, -3.0, 2.4), (O0 - 2.0, -0.6, 2.4)), (14.14, (O0 - 3.4, -2.5, 2.3), (O0 - 2.0, -0.6, 2.6))], 36),
 "C3": (14.14, 15.55, [(14.14, (O0 - 2.4, -3.2, 2.2), (O0 + 1.5, 2.5, 3.0)), (15.55, (O0 - 0.5, -2.0, 2.6), (O0 + 5.0, 2.7, 6.3))], 34),
 "D1": (15.55, 18.05, [(15.55, (B0 - 2.2, -5.3, 1.8), (B0 - 2.2, 0.5, 1.4)), (18.05, (B0 - 2.2, -4.2, 1.7), (B0 - 2.2, 0.5, 1.3))], 28),
 "D2": (18.05, 19.83, [(18.05, (B0 + 0.3, -2.6, 2.8), (B0 + 2.0, 4.0, 2.0)), (19.83, (B0 + 0.6, -1.9, 2.7), (B0 + 2.0, 4.0, 2.0))], 28),
 "D3": (19.83, 21.29, [(19.83, (B0 + 3.3, 0.4, 2.6), (B0 + 2.0, 5.3, 2.2)), (21.29, (B0 + 3.0, 1.0, 2.6), (B0 + 2.0, 5.3, 2.3))], 34),
 "E1": (21.29, 23.65, [(21.29, (-33, -4.0, 2.6), (-29, 2, 1.8)), (23.65, (-25.5, -4.0, 2.6), (-22.5, 2, 1.8))], 26),
 "E2": (23.65, 26.12, [(23.65, (-14.0, -2.8, 2.4), (-14.0, 1.9, 2.3)), (26.12, (-14.0, -1.3, 2.4), (-14.0, 1.9, 2.4))], 32),
 "E3": (26.12, 27.93, [(26.12, (M0 - 0.6, -6.5, 2.7), (M0 + 0.4, 3.0, 1.9)), (27.93, (M0 - 0.5, -5.9, 2.65), (M0 + 0.4, 3.0, 1.9))], 26),
 "G": (27.93, 31.0, [(27.93, (M0 - 0.6, -5.6, 2.6), (M0 + 0.3, 4.0, 2.1)), (31.0, (M0 - 0.4, -4.4, 2.55), (M0 + 0.4, 4.0, 2.15))], 30),
}
ORDER = ["A", "B1", "B2", "B3", "C1", "C2", "C3", "D1", "D2", "D3", "E1", "E2", "E3", "G"]

def setup(w, h, spp):
    S.render.engine = "BLENDER_EEVEE"; S.eevee.taa_render_samples = spp
    for k, v in (("volumetric_tile_size", "8"), ("volumetric_samples", 32), ("use_shadows", True), ("shadow_ray_count", 1), ("shadow_step_count", 4), ("use_raytracing", False)):
        try: setattr(S.eevee, k, v)
        except Exception as e: print("skip", k, e)
    S.render.resolution_x, S.render.resolution_y = w, h
    S.view_settings.view_transform = "Standard"; S.view_settings.exposure = 0.6
    S.render.image_settings.file_format = "PNG"

if __name__ == "__main__":
    # python3 scene2.py out_dir w h spp [shots...] [--at t]
    out = sys.argv[1]; w, h, spp = map(int, sys.argv[2:5]); args = sys.argv[5:]
    setup(w, h, spp)
    at = None
    if "--at" in args: i = args.index("--at"); at = [float(x) for x in args[i + 1].split(",")]; args = args[:i]
    shots = args or ORDER
    for sh in shots:
        t0, t1, keys, lens = SHOTS[sh]
        S.camera = cam("cam_" + sh, keys, lens)
        os.makedirs(f"{out}/{sh}", exist_ok=True)
        if at:
            for t in at:
                if t0 <= t < t1:
                    S.frame_set(F(t)); S.render.filepath = f"{out}/{sh}/t{t:05.2f}.png"; bpy.ops.render.render(write_still=True)
        else:
            S.frame_start, S.frame_end = F(t0), F(t1) - 1; S.frame_step = int(os.environ.get("STEP", "2"))
            S.render.filepath = f"{out}/{sh}/f_"; bpy.ops.render.render(animation=True)
        print("DONE", sh, flush=True)
