# ================= EPISODE: NEVER LOOK AT THE MIDNIGHT SNOWPLOW DRIVER =================
DUR = 32.0

def fill(t0, t1, loc, e=60, col=(0.75, 0.8, 1.0)):
    L = bpy.data.lights.new("fill", "POINT"); L.color = col; L.use_shadow = False; L.shadow_soft_size = 1.0
    o = bpy.data.objects.new("fill", L); S.collection.objects.link(o); o.location = loc
    setE(L, [(0, 0), (t0, e), (t1, 0)] if t0 > 0 else [(0, e), (t1, 0)])
    return L

def put(p, t, loc, rot):
    r = p["root"]; r.location = loc; r.rotation_euler = rot
    r.keyframe_insert("location", frame=F(t)); r.keyframe_insert("rotation_euler", frame=F(t))

def stand(p, t, loc, rz):
    put(p, t, loc, (0, 0, rz))
    for k in ("armL", "armR", "legL", "legR", "head"): pose(p, k, t, 0)

def show(name, t, on):
    vis([o for o in bpy.data.objects if o.name.startswith(name + "_") and o.type == "MESH"], t, on)

def turn_head(p, t0, t1, a, b):
    f0, f1 = F(t0), F(t1)
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0); e = u * u * (3 - 2 * u)
        key(p["head"], "rotation_euler", f, tuple(math.radians(a[i] + (b[i] - a[i]) * e) for i in range(3)))

# ---------- the plow truck (local forward = -y; world heading +x with rz = pi/2) ----------
ORANGE = mat("plowO", (0.85, 0.32, 0.02), rough=0.45)
YEL = mat("blade", (0.9, 0.7, 0.05), rough=0.4)
DARK = mat("cabin", (0.03, 0.03, 0.035))
TR = empty("truck", (0, 0, -60))
box("truck_chassis", (0, 0.6, 0.9), (2.6, 7.2, 0.5), DARK, TR)
for wx in (-1.45, 1.45):
    for wy in (-1.8, 2.6):
        box(f"truck_wh{wx}{wy}", (wx, wy, 0.6), (0.5, 1.2, 1.2), C["black"], TR)
box("truck_hood", (0, -2.45, 1.45), (2.6, 1.7, 0.9), ORANGE, TR)
box("truck_grille", (0, -3.31, 1.3), (1.6, 0.04, 0.6), DARK, TR)
box("truck_floor", (0, -0.75, 1.2), (3.0, 1.9, 0.12), DARK, TR)
box("truck_back", (0, 0.2, 2.15), (3.0, 0.15, 1.9), ORANGE, TR)
box("truck_roof", (0, -0.7, 3.15), (3.1, 2.0, 0.15), ORANGE, TR)
for sx in (-1.5, 1.5):
    box(f"truck_pf{sx}", (sx, -1.6, 2.4), (0.14, 0.14, 1.5), ORANGE, TR)
    box(f"truck_pb{sx}", (sx, 0.1, 2.4), (0.14, 0.14, 1.5), ORANGE, TR)
box("truck_sideL", (-1.5, -0.75, 1.55), (0.12, 1.75, 0.7), ORANGE, TR)
box("truck_dash", (0, -1.5, 1.85), (2.9, 0.35, 0.2), DARK, TR)
box("truck_wheel", (-0.75, -1.25, 2.05), (0.6, 0.08, 0.6), C["black"], TR, rot=(math.radians(-30), 0, 0))
DP = empty("truck_dp", (1.5, -1.6, 1.2), TR)  # driver-side door hinge (world north side)
box("truck_door", (0, 0.82, 0.38), (0.1, 1.64, 0.76), ORANGE, DP)
box("truck_body", (0, 2.6, 2.0), (2.9, 3.4, 1.7), ORANGE, TR)
box("truck_bodysnow", (0, 2.6, 2.9), (2.95, 3.45, 0.12), C["snow"], TR)
blade = box("truck_blade", (0, -4.1, 0.6), (4.4, 0.3, 1.1), YEL, TR, rot=(0, 0, 0.28))
box("truck_bladesnow", (0.3, -4.7, 0.35), (3.6, 0.9, 0.7), C["snow"], TR, rot=(0, 0, 0.28))
BEAC = mat("beacon", (1, 0.45, 0.02), emit=40)
box("truck_beacon", (0, -0.6, 3.35), (0.55, 0.55, 0.3), BEAC, TR)
SPOTS = []
HL = mat("headl", (1, 0.95, 0.8), emit=60)
for hx in (-0.9, 0.9):
    box(f"truck_hl{hx}", (hx, -3.32, 1.6), (0.5, 0.06, 0.32), HL, TR)
    sl = bpy.data.lights.new("hlS", "SPOT"); sl.energy = 1500; sl.spot_size = math.radians(70); sl.color = (1, 0.93, 0.8); sl.use_shadow = False
    so = bpy.data.objects.new("hlS", sl); S.collection.objects.link(so); so.parent = TR; so.location = (hx, -3.4, 1.6); so.rotation_euler = (math.radians(-95), 0, 0); SPOTS.append(sl)
bl = bpy.data.lights.new("beaconL", "POINT"); bl.color = (1, 0.45, 0.05); bl.use_shadow = False; bl.shadow_soft_size = 0.2
blo = bpy.data.objects.new("beaconL", bl); S.collection.objects.link(blo); blo.parent = TR; blo.location = (0, -0.6, 3.8)
for f in range(1, F(DUR) + 2, 2):
    t = (f - 1) / FPS; bl.energy = 600 * max(0, math.sin(2 * math.pi * 1.6 * t)) ** 2 + 30; bl.keyframe_insert("energy", frame=f)
dl = bpy.data.lights.new("dashL", "POINT"); dl.color = (0.6, 0.85, 1.0); dl.energy = 45; dl.use_shadow = False; dl.shadow_soft_size = 0.3
dlo = bpy.data.objects.new("dashL", dl); S.collection.objects.link(dlo); dlo.parent = TR; dlo.location = (0, -2.0, 2.4)

Y0 = -1.4
def truck(t, x, x1=None, t1=None):
    TR.rotation_euler = (0, 0, math.pi / 2)
    if x1 is None:
        TR.location = (x, Y0, 0); TR.keyframe_insert("location", frame=F(t)); TR.keyframe_insert("rotation_euler", frame=F(t)); return
    f0, f1 = F(t), F(t1)
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        TR.location = (x + (x1 - x) * u, Y0, 0); TR.keyframe_insert("location", frame=f); TR.keyframe_insert("rotation_euler", frame=f)
def door(t, opn):
    key(DP, "rotation_euler", F(t), (0, 0, math.radians(75) if opn else 0))
door(0, False)

def seat(p, t, lx, s=0.8):
    p["root"].parent = TR
    put(p, t, (lx, -0.62, 0.62), (0, 0, 0)); p["root"].scale = (s, s, s)
    pose(p, "legL", t, -90); pose(p, "legR", t, -90); pose(p, "armL", t, -55); pose(p, "armR", t, -55); pose(p, "head", t, 0)

# ---------- people ----------
PALE = mat("pale", (0.72, 0.72, 0.7), rough=0.9)
RED = mat("redeye", (1, 0.05, 0.02), emit=6, ecol=(1, 0.05, 0.02))
COAT = mat("tcoat", (0.03, 0.03, 0.035))
def driver(name):
    p = char(name, COAT, COAT, head=PALE)
    for sx in (-0.15, 0.15):
        box(f"{name}_eye{sx}", (sx, -0.335, 0.42), (0.15, 0.03, 0.17), C["black"], p["head"])
        box(f"{name}_pup{sx}", (sx, -0.352, 0.42), (0.05, 0.02, 0.05), RED, p["head"])
    box(f"{name}_mouth", (0, -0.335, 0.14), (0.26, 0.03, 0.06), C["black"], p["head"])
    box(f"{name}_cap", (0, 0, 0.74), (0.74, 0.7, 0.18), mat("capd", (0.06, 0.06, 0.07)), p["head"])
    box(f"{name}_brim", (0, -0.45, 0.68), (0.74, 0.3, 0.05), mat("capd", (0.06, 0.06, 0.07)), p["head"])
    for side in ("L", "R"): bpy.data.objects[f"{name}_hand{side}"].data.materials[0] = PALE
    return p
def hollow(name, shirt, pants, hairm, bun=False):
    p = char(name, shirt, pants, head=PALE)
    for sx in (-0.15, 0.15): box(f"{name}_eye{sx}", (sx, -0.335, 0.42), (0.15, 0.03, 0.17), C["black"], p["head"])
    box(f"{name}_mouth", (0, -0.335, 0.2), (0.2, 0.03, 0.04), C["black"], p["head"])
    hair(p, name, hairm, bun=bun); return p

drvC = driver("drvC"); drvS = driver("drvS")
DSH, DPA = mat("daleS", (0.15, 0.3, 0.6)), mat("daleP", (0.12, 0.12, 0.16))
BROWN = mat("brown", (0.18, 0.09, 0.03)); GRAY = mat("gray", (0.5, 0.5, 0.52))
dale = char("dale", DSH, DPA); face(dale, "dale"); hair(dale, "dale", BROWN)
daleC = hollow("daleC", DSH, DPA, BROWN)
RSH = mat("ruthS", (0.55, 0.12, 0.35))
ruth = char("ruth", RSH, mat("ruthP", (0.08, 0.08, 0.12))); face(ruth, "ruth"); hair(ruth, "ruth", GRAY, bun=True)
box("ruth_coat", (0, 0, 0.8), (1.1, 0.6, 0.7), RSH, ruth["root"])
ruthC = hollow("ruthC", RSH, mat("ruthP", (0.08, 0.08, 0.12)), GRAY, bun=True)
pa = char("pa", mat("paS", (0.35, 0.05, 0.08)), mat("paP", (0.2, 0.2, 0.22))); face(pa, "pa"); hair(pa, "pa", mat("dark", (0.03, 0.02, 0.02)))
pb = char("pb", mat("pbS", (0.15, 0.4, 0.15)), mat("pbP", (0.1, 0.1, 0.14))); face(pb, "pb"); hair(pb, "pb", mat("blond", (0.6, 0.45, 0.15)), bun=True)
# Milo (recurring): yellow raincoat w/ hood, red beanie, solid black face, two glowing white eyes, dark pants
MS = mat("miloS", (0.9, 0.7, 0.03), rough=0.25)
milo = char("milo", MS, mat("miloP", (0.04, 0.04, 0.05)), head=C["black"])
face(milo, "milo", eye=C["eye"], mouth=False)
box("milo_beanie", (0, 0, 0.78), (0.76, 0.72, 0.3), mat("red", (0.65, 0.02, 0.02)), milo["head"])
box("milo_hood", (0, 0.32, 0.35), (0.86, 0.3, 0.8), MS, milo["head"])
box("milo_coat", (0, 0, 0.8), (1.12, 0.62, 0.75), MS, milo["root"])
mL = bpy.data.lights.new("miloEyeL", "POINT"); mL.energy = 8; mL.color = (1, 0.95, 0.8); mL.shadow_soft_size = 0.05; mL.use_shadow = False
mlo = bpy.data.objects.new("miloEyeL", mL); S.collection.objects.link(mlo); mlo.parent = milo["head"]; mlo.location = (0, -0.6, 0.42)
PEOPLE = [drvS, dale, ruth, pa, pb, milo]
for p in PEOPLE: put(p, 0.0, OFF, (0, 0, 0))
CAB = [drvC, daleC, ruthC]
for p in CAB: seat(p, 0.0, -0.75)
for nm in ("daleC", "ruthC"): show(nm, 0, False)
show("drvC", 0, True)

YX, DL, RT, PK, ML = 0, -24, -12, 12, 36

# Dale's window: fake facade with a hole + blinds, warm room glow behind
WX = DL - 1.6
bpy.data.objects[f"hN{DL}_w1"].hide_render = True
WALLD = bpy.data.objects[f"hN{DL}"].data.materials[0]
box("dw_low", (WX, 4.25, 0.9), (2.6, 0.12, 1.8), WALLD); box("dw_top", (WX, 4.25, 3.6), (2.6, 0.12, 1.2), WALLD)
box("dw_l", (WX - 1.1, 4.25, 2.4), (0.4, 0.12, 1.2), WALLD); box("dw_r", (WX + 1.1, 4.25, 2.4), (0.4, 0.12, 1.2), WALLD)
box("dw_back", (WX, 4.98, 2.4), (1.8, 0.02, 1.6), mat("roomglow", (1, 0.5, 0.15), emit=1.2))
for z in (1.88, 2.02, 2.16, 2.66, 2.8, 2.94):
    box(f"dw_slat{z}", (WX, 4.3, z), (1.8, 0.05, 0.08), mat("slat", (0.75, 0.7, 0.6)))
rl = bpy.data.lights.new("roomL", "POINT"); rl.energy = 25; rl.color = (1, 0.6, 0.3); rl.use_shadow = False
rlo = bpy.data.objects.new("roomL", rl); S.collection.objects.link(rlo); rlo.location = (WX, 4.7, 3.0)

# A1 0-1.9 HOOK: driver close-up in the cab, red pinpoint eyes, beacon flashing (truck idling outside your house)
truck(0.0, YX - 1)
fill(0, 1.9, (YX + 3.6, Y0 - 1.6, 3.0), 50, (0.7, 0.8, 1.0))
# A2 1.9-3.85 the plow rolls down the street
truck(1.9, -34, -21, 3.85)
fill(1.9, 3.85, (-24, -5.0, 4.0), 120, (0.8, 0.85, 1.0))
# B1 3.85-5.9 Dale peeks through his blinds; headlights wash over the house
stand(dale, 3.85, (WX, 4.72, 0), 0)
truck(3.85, DL - 9)
hl = fill(3.85, 5.9, (WX - 3, 1.0, 2.0), 0, (1, 0.93, 0.8))
setE(hl, [(3.85, 30), (4.6, 160), (5.9, 160)])
fill(3.85, 5.9, (WX + 0.6, 2.4, 2.6), 25, (1, 0.45, 0.1))
put(dale, 5.9, OFF, (0, 0, 0))
# B2 5.9-8.5 By morning, Dale is driving the plow
show("drvC", 5.9, False); show("daleC", 5.9, True)
truck(5.9, 20, 21.5, 8.5)
fill(5.9, 8.5, (24.6, Y0 - 2.6, 3.2), 45, (0.75, 0.85, 1.0))
# C1 8.5-10.9 Ruth tries not to look... then glances
truck(8.5, -80)
stand(ruth, 8.5, (RT - 1.0, 3.0, 0), math.pi / 2)
pose(ruth, "head", 8.5, 0, 0, 70); turn_head(ruth, 9.55, 9.75, (0, 0, 70), (12, 0, -75))
hc = fill(8.5, 10.9, (RT - 1.0, -2.0, 1.8), 0, (1, 0.93, 0.8)); setE(hc, [(8.5, 20), (9.5, 30), (9.6, 220), (10.9, 220)])
fill(8.5, 10.9, (RT + 2.0, 0.5, 3.0), 30, (0.8, 0.85, 1.0))
put(ruth, 10.9, OFF, (0, 0, 0))
# C2 10.9-13.0 now there are two in the cab
seat(ruthC, 10.9, 0.75); show("ruthC", 10.9, True)
truck(10.9, 8)
fill(10.9, 13.0, (13.0, Y0, 3.4), 60, (0.75, 0.85, 1.0))
# D1 13.0-14.7 the Parkers never looked: eyes down, facing their house, plow passing behind
show("daleC", 13.0, False); show("ruthC", 13.0, False); show("drvC", 13.0, True)
stand(pa, 13.0, (PK + 0.6, 1.3, 0), math.pi); stand(pb, 13.0, (PK + 2.6, 1.3, 0), math.pi)
pose(pa, "head", 13.0, 28, 0, 0); pose(pb, "head", 13.0, 28, 0, 0)
truck(13.0, PK - 9, PK + 5, 14.7)
fill(13.0, 17.95, (PK + 1.6, 4.0, 3.0), 45, (1, 0.85, 0.7))
# D2 14.7-16.2 the plow stopped. door open. cab empty.
truck(14.7, PK + 1); door(14.7, True); show("drvC", 14.7, False)
fill(14.7, 16.2, (PK + 1.7, -0.5, 3.0), 40, (1, 0.6, 0.2))
# D3 16.2-17.95 the driver is standing right behind them
stand(drvS, 16.2, (PK + 1.6, 0.2, 0), math.pi); drvS["root"].scale = (1.12, 1.12, 1.12)
pose(drvS, "head", 16.2, 22, 0, 0)
fill(16.2, 17.95, (PK + 1.6, 2.8, 3.3), 40, (0.8, 0.85, 1.0))
put(pa, 17.95, OFF, (0, 0, 0)); put(pb, 17.95, OFF, (0, 0, 0)); put(drvS, 17.95, OFF, (0, 0, 0))
door(17.95, False); show("drvC", 17.95, True)
# E1 17.95-19.7 Milo stands in the middle of the road, plow coming at him
stand(milo, 17.95, (ML + 2, -2.4, 0), -math.pi / 2)
truck(17.95, ML - 24, ML - 9, 19.7)
fill(17.95, 19.7, (ML + 4, -4.5, 3.5), 40, (0.75, 0.8, 1.0))
# E2 19.7-21.5 Milo close-up, staring into the headlights
truck(19.7, ML - 9)
fill(19.7, 21.5, (ML - 2.5, -3.5, 3.0), 12, (1, 0.93, 0.8))
for sl in SPOTS: setE(sl, [(0, 1500), (19.7, 450), (21.5, 1500)])
# E3 21.5-24.4 the driver looks away first
fill(21.5, 24.4, (ML - 2.5, Y0 - 1.8, 3.0), 45, (0.7, 0.8, 1.0))
turn_head(drvC, 23.05, 23.35, (0, 0, 0), (8, 0, -70))
put(milo, 24.4, OFF, (0, 0, 0))
# F1 24.4-27.2 your house: the plow idles outside, driver looking up at your window
truck(24.4, YX - 1)
pose(drvC, "head", 24.4, -22, 0, 65)
fill(24.4, 27.2, (YX + 2.0, 1.5, 3.5), 40, (0.75, 0.8, 1.0))
# F2 27.2-32 back on the driver; he snaps to face you (loops into A1)
fill(27.2, DUR + 1, (YX + 3.6, Y0 - 1.6, 3.0), 50, (0.7, 0.8, 1.0))
turn_head(drvC, 27.34, 27.5, (-22, 0, 65), (0, 0, 0))

HX = YX - 1 + 0.7; HY = Y0 - 0.75; HZ = 2.5  # driver head when truck at YX-1
SHOTS = {
    "A1": (0.0, 1.9, [(0, (HX + 3.9, HY, 2.75), (HX, HY, 2.5)), (1.9, (HX + 3.5, HY, 2.72), (HX, HY, 2.5))], 40),
    "A2": (1.9, 3.85, [(1.9, (-15, -6.6, 1.3), (-27, -1.0, 2.0)), (3.85, (-15.5, -6.4, 1.4), (-22, -1.0, 2.0))], 24),
    "B1": (3.85, 5.9, [(3.85, (WX + 0.8, -1.4, 2.3), (WX, 4.6, 2.42)), (5.9, (WX + 0.3, 1.0, 2.38), (WX, 4.6, 2.42))], 34),
    "B2": (5.9, 8.5, [(5.9, (24.8, Y0 - 3.4, 3.0), (20.7, HY, 2.45)), (8.5, (25.4, Y0 - 2.8, 2.9), (22.2, HY, 2.45))], 36),
    "C1": (8.5, 10.9, [(8.5, (RT + 1.2, -1.0, 2.3), (RT - 1.0, 3.0, 2.3)), (10.9, (RT + 0.8, 0.0, 2.35), (RT - 1.0, 3.0, 2.35))], 36),
    "C2": (10.9, 13.0, [(10.9, (8 + 6.0, Y0, 2.95), (8.7, Y0, 2.4)), (13.0, (8 + 5.3, Y0, 2.9), (8.7, Y0, 2.4))], 34),
    "D1": (13.0, 14.7, [(13.0, (PK + 1.6, 4.6, 3.3), (PK + 1.6, -1.5, 1.4)), (14.7, (PK + 1.6, 4.4, 3.2), (PK + 1.6, -1.5, 1.4))], 22),
    "D2": (14.7, 16.2, [(14.7, (PK + 0.4, 4.6, 3.0), (PK + 1.9, -1.4, 1.9)), (16.2, (PK + 0.6, 4.3, 2.9), (PK + 1.9, -1.4, 1.9))], 24),
    "D3": (16.2, 17.95, [(16.2, (PK + 1.6, 4.6, 2.9), (PK + 1.6, 0.4, 2.3)), (17.95, (PK + 1.6, 4.3, 2.8), (PK + 1.6, 0.4, 2.4))], 24),
    "E1": (17.95, 19.7, [(17.95, (ML + 6.0, -4.4, 1.3), (ML - 10, -1.4, 1.8)), (19.7, (ML + 5.4, -4.2, 1.35), (ML - 8, -1.4, 1.8))], 24),
    "E2": (19.7, 21.5, [(19.7, (ML - 1.6, -2.5, 2.45), (ML + 2, -2.4, 2.4)), (21.5, (ML - 1.0, -2.5, 2.45), (ML + 2, -2.4, 2.4))], 36),
    "E3": (21.5, 24.4, [(21.5, (ML - 9 + 4.4, HY - 1.3, 2.8), (ML - 9 + 0.7, HY, 2.5)), (24.4, (ML - 9 + 4.0, HY - 1.0, 2.78), (ML - 9 + 0.7, HY, 2.5))], 40),
    "F1": (24.4, 27.2, [(24.4, (YX + 0.4, 4.3, 3.8), (YX - 0.5, Y0, 1.6)), (27.2, (YX + 0.3, 4.1, 3.7), (YX - 0.5, Y0, 1.8))], 30),
    "F2": (27.2, DUR, [(27.2, (HX + 3.3, HY, 2.7), (HX, HY, 2.5)), (DUR, (HX + 3.9, HY, 2.75), (HX, HY, 2.5))], 40),
}
