"""Episode: 'never wave back' — blocky town, one global timeline (frame = t*30+1).
Usage: python3 scene2.py SHOT out_dir [w h spp] [t0:t1]"""
exec(open(__file__.replace('scene2.py', 'assets_base.py')).read())

def F2(t0, dur): return F(t0) + max(1, int(round(dur * FPS)))
def vis(objs, t, on):
    for o in objs:
        o.hide_render = not on; o.keyframe_insert("hide_render", frame=F(t))
def tree_of(o):
    out = [o]
    for c in o.children: out += tree_of(c)
    return out

HOUSES = {}
def house(name, x, y, side=1, wi=0, lit=True):
    wcol = mat("wall%d" % (wi % 6), WALLS[wi % 6]); rcol = mat("roof%d" % (wi % 3), ROOFS[wi % 3])
    w, d, h = 7, 6, 4.2
    box(name, (x, y, h / 2), (w, d, h), wcol)
    prism(name + "_roof", (x, y, h), w + 0.6, d + 0.6, 2.6, rcol)
    fy = y - side * (d / 2 + 0.02)
    box(name + "_door", (x + 1.6, fy, 1.1), (1.1, 0.08, 2.2), C["door"])
    wl = box(name + "_w1", (x - 1.6, fy, 2.4), (1.4, 0.08, 1.2), C["win"])
    wd = box(name + "_w1d", (x - 1.6, fy, 2.4), (1.4, 0.08, 1.2), C["windark"])
    ul = box(name + "_w2", (x, fy, 3.7), (1.0, 0.08, 0.5), C["win"])
    ud = box(name + "_w2d", (x, fy, 3.7), (1.0, 0.08, 0.5), C["windark"])
    sill = box(name + "_sill", (x - 1.6, fy - side * 0.08, 1.75), (1.7, 0.2, 0.1), mat("sill", (0.3, 0.3, 0.3)))
    box(name + "_chim", (x - 2, y + 1, h + 2.2), (0.7, 0.7, 1.6), wcol)
    hs = dict(lit=[wl, ul], dark=[wd, ud], win=(x - 1.6, fy, 2.4), side=side)
    set_lit(hs, 0, lit)
    HOUSES[name] = hs; return hs

def set_lit(hs, t, on):
    vis(hs["lit"], t, on); vis(hs["dark"], t, not on)

def streetlight(name, x, y, side=1):
    box(name + "_pole", (x, y, 2.6), (0.18, 0.18, 5.2), C["post"])
    box(name + "_arm", (x, y - side * 0.6, 5.2), (0.12, 1.3, 0.12), C["post"])
    box(name + "_bulb", (x, y - side * 1.2, 5.05), (0.45, 0.45, 0.2), C["lamp"])
    L = bpy.data.lights.new(name + "_L", "POINT"); L.energy = 260; L.color = (1, 0.62, 0.3); L.shadow_soft_size = 0.0
    o = bpy.data.objects.new(name + "_L", L); S.collection.objects.link(o)
    o.location = (x, y - side * 1.2, 4.8); return o

def tree(name, x, y, s=1.0):
    box(name + "_t", (x, y, 1.2 * s), (0.5 * s, 0.5 * s, 2.4 * s), C["trunk"])
    box(name + "_c1", (x, y, 3.2 * s), (2.6 * s, 2.6 * s, 1.8 * s), C["tree"])
    box(name + "_c2", (x, y, 4.6 * s), (1.6 * s, 1.6 * s, 1.2 * s), C["tree"])

NX = [-48, -36, -24, -12, 0, 12, 24, 36, 48]
LITN = [True, False, True, False, True, True, True, False, True]
for i, x in enumerate(NX):
    house(f"hN{i}", x, 8, 1, i, LITN[i]); tree(f"trN{i}", x + 6, 9, 0.9 + 0.2 * (i % 2))
    box(f"fenceN{i}", (x + 4.5, 5.6, 0.5), (2.0, 0.12, 1.0), mat("fence", (0.2, 0.18, 0.16)))
for i, x in enumerate(NX):
    house(f"hS{i}", x + 6, -14, -1, i + 3, i % 3 != 1)
LIGHTS = {}
for x in range(-54, 60, 18):
    LIGHTS[x] = streetlight(f"sl{x}", x, 1.0, 1); streetlight(f"slS{x}", x + 9, -6.0, -1)
moonl = bpy.data.lights.new("moonL", "SUN"); moonl.energy = 0.6; moonl.color = (0.55, 0.65, 1)
mo = bpy.data.objects.new("moonL", moonl); S.collection.objects.link(mo); moonl.angle = 0.0
mo.rotation_euler = (math.radians(55), 0, math.radians(200))

# ---------- characters ----------
def char(name, shirt, pants, head=None):
    hm = head or C["skin"]; r = empty(name, (0, 0, -50)); parts = {}
    for side, sx in (("L", -0.25), ("R", 0.25)):
        p = empty(f"{name}_leg{side}", (sx, 0, 1.0), r)
        box(f"{name}_legm{side}", (0, 0, 0), (0.46, 0.48, 1.0), pants, p).location = (0, 0, -0.5); parts["leg" + side] = p
    box(f"{name}_torso", (0, 0, 0), (1.0, 0.5, 1.0), shirt, r).location = (0, 0, 1.5)
    for side, sx in (("L", -0.73), ("R", 0.73)):
        p = empty(f"{name}_arm{side}", (sx, 0, 1.95), r)
        box(f"{name}_armm{side}", (0, 0, 0), (0.44, 0.46, 1.0), shirt, p).location = (0, 0, -0.45)
        box(f"{name}_hand{side}", (0, 0, 0), (0.4, 0.42, 0.2), hm, p).location = (0, 0, -1.02); parts["arm" + side] = p
    hp = empty(f"{name}_headp", (0, 0, 2.0), r); parts["head"] = hp
    box(f"{name}_head", (0, 0, 0), (0.7, 0.66, 0.66), hm, hp).location = (0, 0, 0.36)
    parts["root"] = r; return parts

def face(p, name, eye=None, mouth=True):
    em = eye or C["black"]
    for sx in (-0.15, 0.15):
        box(f"{name}_eye{sx}", (0, 0, 0), (0.1, 0.03, 0.12), em, p["head"]).location = (sx, -0.335, 0.42)
    if mouth: box(f"{name}_mouth", (0, 0, 0), (0.22, 0.03, 0.04), C["black"], p["head"]).location = (0, -0.335, 0.22)

OFF = (0, 0, -50)
def at(p, t, loc, rz):
    """hard cut placement: hold previous pose until frame before, then jump"""
    r = p["root"]
    r.keyframe_insert("location", frame=F(t) - 1); r.keyframe_insert("rotation_euler", frame=F(t) - 1)
    r.location = loc; r.rotation_euler.z = rz
    r.keyframe_insert("location", frame=F(t)); r.keyframe_insert("rotation_euler", frame=F(t))
def mv(p, t, loc, rz=None):
    r = p["root"]; r.location = loc
    if rz is not None: r.rotation_euler.z = rz; r.keyframe_insert("rotation_euler", frame=F(t))
    r.keyframe_insert("location", frame=F(t))
def pose(p, part, t, rx=0, ry=0, rz=0):
    o = p[part]; o.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz)); o.keyframe_insert("rotation_euler", frame=F(t))
def walk(p, t0, t1, a, b, rz, step=0.33, arms=True):
    n = max(2, int((t1 - t0) / 0.2))
    for i in range(n + 1):
        u = i / n; mv(p, t0 + (t1 - t0) * u, tuple(a[j] + (b[j] - a[j]) * u for j in range(3)), rz)
    t = t0; s = 1
    while t <= t1 + 1e-6:
        for k, sg in (("legL", 1), ("legR", -1)) + ((("armL", -1), ("armR", 1)) if arms else ()):
            pose(p, k, t, 30 * s * sg)
        t += step; s = -s
    for k in ("legL", "legR") + (("armL", "armR") if arms else ()): pose(p, k, t1 + 0.2)
def wave(p, part, t0, t1, per=0.45, base=-165, amp=22, side=1):
    t = t0; s = 1; pose(p, part, t0 - 0.25, 0)
    while t <= t1:
        pose(p, part, t, base, side * s * amp * 0.0, side * s * amp); t += per / 2; s = -s
    pose(p, part, t1 + 0.3, 0)

hale = char("hale", mat("haleS", (0.08, 0.18, 0.45)), mat("haleP", (0.35, 0.3, 0.2)))
face(hale, "hale"); box("hale_hair", (0, 0, 0), (0.74, 0.7, 0.14), mat("gray", (0.5, 0.5, 0.5)), hale["head"]).location = (0, 0.02, 0.72)
ortiz = char("ortiz", mat("ortS", (0.35, 0.1, 0.4)), mat("ortP", (0.25, 0.08, 0.3)))
face(ortiz, "ortiz"); box("ort_hair", (0, 0, 0), (0.76, 0.72, 0.5), mat("dkhair", (0.04, 0.02, 0.02)), ortiz["head"]).location = (0, 0.06, 0.6)
box("ort_skirt", (0, 0, 0), (1.1, 0.6, 0.5), mat("ortS", (0.35, 0.1, 0.4)), ortiz["root"]).location = (0, 0, 0.8)
earl = char("earl", mat("earlS", (0.45, 0.06, 0.05)), mat("earlP", (0.1, 0.15, 0.3)))
face(earl, "earl", mouth=False)
box("earl_beard", (0, 0, 0), (0.6, 0.06, 0.3), mat("white", (0.85, 0.85, 0.85)), earl["head"]).location = (0, -0.35, 0.18)
box("earl_cap", (0, 0, 0), (0.76, 0.72, 0.18), mat("earlP", (0.1, 0.15, 0.3)), earl["head"]).location = (0, 0, 0.74)
# Milo (recurring): yellow raincoat, red beanie, black face, glowing eyes
eyeg = mat("miloeye", (1, 0.95, 0.8), emit=40)
milo = char("milo", mat("miloS", (0.85, 0.65, 0.02), rough=0.25), mat("miloP", (0.04, 0.04, 0.05)), head=C["black"])
face(milo, "milo", eye=eyeg, mouth=False)
box("milo_beanie", (0, 0, 0), (0.76, 0.72, 0.3), mat("red", (0.6, 0.02, 0.02)), milo["head"]).location = (0, 0, 0.78)
box("milo_hood", (0, 0, 0), (0.86, 0.3, 0.8), mat("miloS", (0.85, 0.65, 0.02)), milo["head"]).location = (0, 0.32, 0.35)
box("milo_coat", (0, 0, 0), (1.12, 0.62, 0.75), mat("miloS", (0.85, 0.65, 0.02)), milo["root"]).location = (0, 0, 0.8)
mL = bpy.data.lights.new("miloEyeL", "POINT"); mL.energy = 3; mL.color = (1, 0.95, 0.8); mL.shadow_soft_size = 0.05
mlo = bpy.data.objects.new("miloEyeL", mL); S.collection.objects.link(mlo); mlo.parent = milo["head"]; mlo.location = (0, -0.6, 0.42)

# ---------- the Waver: pale faceless bust pressed to a window ----------
pale = mat("pale", (0.75, 0.74, 0.7), emit=0.25, ecol=(0.7, 0.75, 0.8))
shadow = mat("shadowfig", (0.0, 0.0, 0.0), rough=1)
def waver(name, m=None):
    m = m or pale; r = empty(name, OFF)
    box(name + "_sh", (0, 0, 0), (0.95, 0.04, 0.35), m, r).location = (0.05, 0, -0.5)
    box(name + "_hd", (0, 0, 0), (0.46, 0.04, 0.56), m, r).location = (0, 0, -0.05)
    for sx in (-0.1, 0.1):
        box(f"{name}_e{sx}", (0, 0, 0), (0.08, 0.02, 0.13), C["black"] if m is pale else eyeg, r).location = (sx, -0.03, 0.0)
    ap = empty(name + "_ap", (0.42, 0, -0.45), r)
    box(name + "_arm", (0, 0, 0), (0.13, 0.04, 0.55), m, ap).location = (0, 0, 0.27)
    box(name + "_hand", (0, 0, 0), (0.26, 0.04, 0.24), m, ap).location = (0, 0, 0.62)
    for i, fx in enumerate((-0.09, -0.03, 0.03, 0.09)):
        box(f"{name}_f{i}", (0, 0, 0), (0.045, 0.04, 0.2 - 0.03 * abs(i - 1.5)), m, ap).location = (fx, 0, 0.82)
    return dict(root=r, arm=ap)
def wv_at(w, hs, t, t_end=None):
    x, y, z = hs["win"]; side = hs["side"]
    r = w["root"]; r.keyframe_insert("location", frame=F(t) - 1); r.keyframe_insert("rotation_euler", frame=F(t) - 1)
    r.location = (x, y - side * 0.07, z); r.rotation_euler.z = 0 if side == 1 else math.pi
    r.keyframe_insert("location", frame=F(t)); r.keyframe_insert("rotation_euler", frame=F(t))
    if t_end is not None:
        r.location = OFF; r.keyframe_insert("location", frame=F(t_end))
def wv_wave(w, t0, t1, per=0.9, amp=28):
    t = t0; s = 1
    while t <= t1:
        w["arm"].rotation_euler = (0, math.radians(s * amp), 0); w["arm"].keyframe_insert("rotation_euler", frame=F(t)); t += per / 2; s = -s
W1 = waver("wv1"); W2 = waver("wv2"); W3 = waver("wv3"); WS = waver("wvS", shadow)
for w in (W1, W2, W3, WS):
    w["root"].keyframe_insert("location", frame=1)
    wv_wave(w, 0, 34, per=0.9 + 0.1 * random.random())

# ---------- story ----------
H3 = HOUSES["hN3"]; H4 = HOUSES["hN4"]; H5 = HOUSES["hN5"]; H6 = HOUSES["hN6"]
# A 0-4.9 : waver in dark window hN3
wv_at(W1, H3, 0.0)
# B 4.9-6.7 : Hale on road waves back at hN3
at(hale, 4.9, (-10.6, -2.4, 0), math.pi + 0.35); wave(hale, "armR", 5.25, 6.7, per=0.5, base=-160, amp=20)
# C1 6.7-8.85 : Hale's house hN4 lit -> dark at 8.2
at(hale, 6.7, (0.4, 2.0, 0), math.pi); pose(hale, "armR", 6.7, 0)
set_lit(H4, 8.25, False)
# C2 8.85-11.7 : waver in Hale's dark window, Hale gone
at(hale, 8.85, OFF, 0)
wv_at(W1, H4, 8.85)
# D1 11.7-14.0 : Ortiz on north sidewalk (back to cam), waver across street in hS5; she turns head away 12.6
HS5 = HOUSES["hS5"]; set_lit(HS5, 0, False); wv_at(W2, HS5, 11.7)
at(ortiz, 11.7, (15.4, -0.8, 0), 0.05); pose(ortiz, "head", 11.7, 0); pose(ortiz, "head", 12.5, 0); pose(ortiz, "head", 12.85, 0, 0, -70)
pose(ortiz, "head", 13.9, 0, 0, -75)
# D2 14.0-16.9 : waver hops one house closer each beat along north row toward Ortiz's house hN6
wv_at(W1, H3, 14.0); set_lit(H3, 14.0, False)
wv_at(W1, H4, 14.85); wv_at(W1, H5, 15.65); set_lit(H5, 15.65, False)
at(ortiz, 14.0, (26.5, 1.7, 0), 0)
# D3 16.9-19.4 : Ortiz's lit kitchen window, shadow figure appears 17.6
wv_at(WS, H6, 17.6); vis([], 0, True)
at(ortiz, 16.9, OFF, 0)
# E 19.4-23.9 : interior room at BX
BX = 200
bm = mat("bwall", (0.16, 0.13, 0.15)); fm = mat("floor", (0.12, 0.07, 0.04))
box("r_floor", (BX, 0, 0), (14, 14, 0.1), fm)
box("r_wallN_l", (BX - 4.25, 5, 3), (5.5, 0.2, 6), bm); box("r_wallN_r", (BX + 4.25, 5, 3), (5.5, 0.2, 6), bm)
box("r_wallN_t", (BX, 5, 5.0), (3.0, 0.2, 2.0), bm); box("r_wallN_b", (BX, 5, 0.6), (3.0, 0.2, 1.2), bm)
box("r_wallW", (BX - 5, 0, 3), (0.2, 14, 6), bm); box("r_wallE", (BX + 5, 0, 3), (0.2, 14, 6), bm)
box("r_night", (BX, 5.6, 2.6), (3.2, 0.05, 3.0), mat("nightglass", (0.05, 0.08, 0.2), emit=0.6, ecol=(0.08, 0.12, 0.3)))
box("r_mullion", (BX, 5.05, 2.6), (0.12, 0.1, 2.8), mat("wframe", (0.03, 0.025, 0.02)))
box("r_mullh", (BX, 5.05, 2.6), (3.0, 0.1, 0.12), mat("wframe", (0.03, 0.025, 0.02)))
curm = mat("curtain", (0.32, 0.06, 0.07))
cL = box("r_curL", (BX - 2.4, 4.75, 2.8), (1.7, 0.12, 4.2), curm); cR = box("r_curR", (BX + 2.4, 4.75, 2.8), (1.7, 0.12, 4.2), curm)
box("r_rod", (BX, 4.75, 4.95), (6.5, 0.1, 0.1), mat("post", (0.08, 0.08, 0.09)))
box("r_lamp", (BX + 3.6, 2.5, 1.2), (0.5, 0.5, 0.6), C["win"]); box("r_tbl", (BX + 3.6, 2.5, 0.45), (0.9, 0.9, 0.9), mat("wood", (0.15, 0.08, 0.04)))
rl = bpy.data.lights.new("roomL", "POINT"); rl.energy = 350; rl.shadow_soft_size = 0; rl.color = (1, 0.6, 0.3)
rlo = bpy.data.objects.new("roomL", rl); S.collection.objects.link(rlo); rlo.location = (BX + 3.4, 2.2, 2.4)
for o, x0, x1 in ((cL, BX - 2.4, BX - 0.8), (cR, BX + 2.4, BX + 0.8)):
    o.location = (0, 0, 0); o.keyframe_insert("location", frame=F(19.9))
    o.location = (x1 - x0, 0, 0); o.keyframe_insert("location", frame=F(20.9))
at(earl, 19.4, (BX + 0.1, 3.4, 0), math.pi)
pose(earl, "armL", 19.4, 0); pose(earl, "armR", 19.4, 0)
pose(earl, "armL", 19.8, -100, 0, -35); pose(earl, "armR", 19.8, -100, 0, 35)
pose(earl, "armL", 20.9, -100, 0, 0); pose(earl, "armR", 20.9, -100, 0, 0)
pose(earl, "armL", 21.3, 0); pose(earl, "armR", 21.3, 0)
# E2: Earl steps back, pale hand rises in front of the curtains (room side) and waves
at(earl, 21.3, (BX + 2.4, 3.0, 0), math.pi + 0.6); pose(earl, "head", 21.3, 0); pose(earl, "head", 22.3, 0); pose(earl, "head", 22.55, 0, 0, 55)
HND = waver("wvH"); hr = HND["root"]; hr.keyframe_insert("location", frame=1)
for p_ in tree_of(hr):
    if p_.name in ("wvH_sh", "wvH_hd") or p_.name.startswith("wvH_e"): p_.hide_render = True
hr.rotation_euler.z = math.pi; hr.scale = (1.5, 1.5, 1.5)
hr.keyframe_insert("rotation_euler", frame=1); hr.keyframe_insert("scale", frame=1)
hr.location = OFF; hr.keyframe_insert("location", frame=F(21.85) - 1)
hr.location = (BX - 0.3, 4.55, 0.2); hr.keyframe_insert("location", frame=F(21.85))
hr.location = (BX - 0.3, 4.55, 1.55); hr.keyframe_insert("location", frame=F(22.26))
hr.keyframe_insert("location", frame=F(23.9) - 1); hr.location = OFF; hr.keyframe_insert("location", frame=F(23.9))
wv_wave(HND, 22.3, 23.9, per=0.7, amp=25)
at(earl, 23.9, OFF, 0)
# F1 23.9-27.0 : Milo walks the north sidewalk waving at windows
wv_at(W1, H3, 23.9); wv_at(W2, H5, 23.9); set_lit(H3, 23.9, False)
wv_at(WS, H6, 23.9, 23.9 + 0.01)
set_lit(H5, 23.9, False)
at(milo, 23.9, (-22, 1.6, 0), math.pi / 2)
walk(milo, 23.9, 27.0, (-22, 1.6, 0), (-12.5, 1.6, 0), math.pi / 2, step=0.4, arms=False)
pose(milo, "armR", 23.9, 0); pose(milo, "armL", 23.9, 0)
wave(milo, "armR", 24.4, 26.8, per=0.55, base=-155, amp=18)
pose(milo, "head", 23.9, 0, 0, 0); pose(milo, "head", 24.3, 0, 0, 60)
# waver1 in hN3 stops waving & vanishes as Milo waves at it
wv_at(W1, H3, 26.4, 26.45)
# F2 27.0-29.6 : wide street, every lit window goes dark one after another
at(milo, 27.0, (6, -2.5, 0), math.pi); pose(milo, "head", 27.0, 0)
pose(milo, "armL", 27.0, 0); pose(milo, "armR", 27.0, 0)
north = sorted([n for n in HOUSES if n.startswith("hN")], key=lambda n: -abs(NX[int(n[2:])] - 6))
for i, n in enumerate(north):
    set_lit(HOUSES[n], 27.3 + 1.6 * i / (len(north) - 1), False)
for n in HOUSES:
    if n.startswith("hS") and n != "hS4": set_lit(HOUSES[n], 28.95, False)
wv_at(W2, H5, 27.0, 27.01)
# G 29.6-33.0 : POV from inside your house (hS4 hidden), Milo in street facing you, waves slowly
YOUR = HOUSES["hS4"]; set_lit(YOUR, 0, True)
at(milo, 29.6, (7.6, -3.4, 0), -0.08); pose(milo, "head", 29.6, 0)
pose(milo, "armR", 29.6, 0); pose(milo, "armR", 31.5, 0); pose(milo, "armR", 31.95, -165, 0, 18)
pose(milo, "armR", 32.4, -165, 0, -18); pose(milo, "armR", 32.85, -165, 0, 18)
mL.energy = 3; mL.keyframe_insert("energy", frame=F(29.6)); mL.energy = 3; mL.keyframe_insert("energy", frame=F(31.7))
mL.energy = 14; mL.keyframe_insert("energy", frame=F(31.9))
at(milo, 33.0, OFF, 0)
# window frame you look through
WF = []; wm = mat("wframe", (0.03, 0.025, 0.02)); iw = mat("inwall", (0.05, 0.045, 0.05))
for n, loc, sz in [("wf_top", (8.6, -10.7, 3.6), (4, 0.1, 0.25)), ("wf_bot", (8.6, -10.7, 1.15), (4, 0.1, 0.25)),
                   ("wf_l", (7.0, -10.7, 2.4), (0.25, 0.1, 2.6)), ("wf_r", (10.2, -10.7, 2.4), (0.25, 0.1, 2.6)),
                   ("cur_l", (6.7, -10.8, 2.5), (1.0, 0.1, 3.4)), ("cur_r", (10.7, -10.8, 2.5), (0.9, 0.1, 3.4)),
                   ("ww_t", (8.6, -10.72, 4.85), (14, 0.08, 2.3)), ("ww_b", (8.6, -10.72, 0.5), (14, 0.08, 1.2)),
                   ("ww_l", (3.3, -10.72, 2.4), (7.0, 0.08, 2.6)), ("ww_r", (13.9, -10.72, 2.4), (7.0, 0.08, 2.6))]:
    WF.append(box(n, loc, sz, curm if n.startswith("cur") else (iw if n.startswith("ww") else wm)))
WF_NAMES = [o.name for o in WF]
# lamp inside your room so frame reads
yl = bpy.data.lights.new("yourL", "POINT"); yl.energy = 60; yl.color = (1, 0.6, 0.35); yl.shadow_soft_size = 0
ylo = bpy.data.objects.new("yourL", yl); S.collection.objects.link(ylo); ylo.location = (6.0, -13.6, 3.2)

# ---------- cameras ----------
def cam(name, keys, lens=28):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 600
    o = bpy.data.objects.new(name, cd); S.collection.objects.link(o)
    for t, loc, tgt in keys:
        o.location = loc; d = Vector(tgt) - Vector(loc)
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", frame=F(t))
    for fc in (o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []):
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"
    return o

SHOTS = {
    "A": (0.0, 4.9, [(0, (-30, -5.5, 2.4), (-12, 5, 2.6)), (4.9, (-16.5, -0.6, 2.2), (-13.6, 5, 2.4))], 26),
    "B": (4.9, 6.7, [(4.9, (-6.6, -9.6, 1.8), (-12.2, 3, 2.4)), (6.7, (-7.1, -8.6, 1.9), (-12.4, 3, 2.4))], 30),
    "C1": (6.7, 8.85, [(6.7, (4.5, -6.5, 2.0), (-0.5, 5, 3.0)), (8.85, (3.6, -5.2, 2.0), (-0.5, 5, 3.0))], 24),
    "C2": (8.85, 11.7, [(8.85, (-1.6, 0.6, 2.35), (-1.6, 5, 2.35)), (11.7, (-1.6, 2.1, 2.4), (-1.6, 5, 2.4))], 32),
    "D1": (11.7, 14.0, [(11.7, (15.0, 4.4, 2.9), (15.9, -10, 1.8)), (14.0, (15.1, 3.9, 2.8), (15.9, -10, 1.8))], 22),
    "D2": (14.0, 16.9, [(14.0, (30.5, -2.2, 2.0), (6, 5.5, 2.4)), (16.9, (29.0, -1.4, 2.1), (6, 5.5, 2.4))], 30),
    "D3": (16.9, 19.4, [(16.9, (22.4, -1.0, 2.2), (22.4, 5, 2.4)), (19.4, (22.4, 1.2, 2.35), (22.4, 5, 2.4))], 30),
    "E1": (19.4, 21.3, [(19.4, (BX - 0.6, -2.8, 2.6), (BX, 5, 2.4)), (21.3, (BX - 0.4, -2.0, 2.5), (BX, 5, 2.3))], 24),
    "E2": (21.3, 23.9, [(21.3, (BX + 0.9, 0.4, 2.4), (BX - 0.2, 4.7, 1.9)), (23.9, (BX + 0.75, 1.3, 2.3), (BX - 0.2, 4.7, 2.0))], 28),
    "F1": (23.9, 27.0, [(23.9, (-25.5, -3.4, 2.2), (-21, 3, 2.0)), (27.0, (-15.5, -3.4, 2.2), (-11.5, 3, 2.0))], 24),
    "F2": (27.0, 29.6, [(27.0, (6, -12, 4.5), (6, 5, 3.0)), (29.6, (6, -10.0, 4.0), (6, 5, 3.0))], 22),
    "G": (29.6, 33.0, [(29.6, (8.3, -14.6, 2.4), (7.6, -3.4, 1.9)), (33.0, (8.2, -13.4, 2.4), (7.6, -3.4, 2.2))], 32),
}

def setup(shot, w=450, h=800, spp=1):
    t0, t1, keys, lens = SHOTS[shot]
    c = cam("cam_" + shot, keys, lens); S.camera = c
    for n in WF_NAMES: bpy.data.objects[n].hide_render = (shot != "G")
    for o in bpy.data.objects:
        if o.name.startswith("hS4") and not o.name.startswith("hS4_w"): o.hide_render = shot in ("G", "F2")
    for n in ("hS4_w1", "hS4_w1d", "hS4_w2", "hS4_w2d"):
        o = bpy.data.objects[n]
        if shot in ("G", "F2"):
            o.animation_data_clear(); o.hide_render = True
    S.render.engine = "BLENDER_EEVEE"; S.eevee.taa_render_samples = spp
    try: S.eevee.volumetric_tile_size = "2"; S.eevee.volumetric_samples = 48
    except Exception as e: print(e)
    S.render.resolution_x, S.render.resolution_y = w, h
    S.view_settings.view_transform = "Standard"; S.view_settings.exposure = 0.6
    S.render.image_settings.file_format = "PNG"
    return F(t0), F(t1) - 1

if __name__ == "__main__":
    import os, time
    mode = sys.argv[1]
    if mode == "stills":   # stills: shot:t,shot:t ...
        for it in sys.argv[2].split(","):
            sh, tt = it.split(":"); setup(sh)
            S.frame_set(F(float(tt))); S.render.filepath = f"test/{sh}_{tt}.png"
            t = time.time(); bpy.ops.render.render(write_still=True); print("STILL", sh, tt, round(time.time() - t, 1), flush=True)
    else:                 # anim: shot list
        step = int(os.environ.get("STEP", "1"))
        for sh in mode.split(","):
            a, b = setup(sh); os.makedirs(f"fr/{sh}", exist_ok=True)
            S.frame_start, S.frame_end, S.frame_step = a, b, step
            S.render.filepath = f"fr/{sh}/f_"; t = time.time()
            bpy.ops.render.render(animation=True); print("DONE", sh, round(time.time() - t), flush=True)
