# ================= EPISODE: IF THE FROZEN POND KNOCKS, NEVER KNOCK BACK =================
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

def kneel(p, t, x, y, rz):
    put(p, t, (x, y, -0.72), (0, 0, rz))
    pose(p, "legL", t, 90); pose(p, "legR", t, 90); pose(p, "armL", t, -10); pose(p, "armR", t, -10); pose(p, "head", t, 22)

def knock_arm(p, times, part="armR", up=-75, down=-25, rest=-10):
    for tk in times:
        pose(p, part, tk - 0.18, up); pose(p, part, tk, down); pose(p, part, tk + 0.12, up)
    pose(p, part, times[-1] + 0.3, rest)

def show(name, t, on):
    vis([o for o in bpy.data.objects if o.name.startswith(name + "_") and o.type == "MESH"], t, on)

def turn_head(p, t0, t1, a, b):
    f0, f1 = F(t0), F(t1)
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0); e = u * u * (3 - 2 * u)
        key(p["head"], "rotation_euler", f, tuple(math.radians(a[i] + (b[i] - a[i]) * e) for i in range(3)))

def face_to(px, py, tx, ty):
    """rz so a drowned figure's head (local +y) points from p toward t"""
    return math.atan2(-(tx - px), ty - py)

# ---------- the pond: hole in the ground, dark basin, translucent ice ----------
PX, PY, PR = 86, 16, 11
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=PR, depth=3, location=(PX, PY, 0))
cut = bpy.context.active_object; cut.name = "pondcut"; cut.hide_render = True; cut.hide_viewport = True
gnd = bpy.data.objects["ground"]
mod = gnd.modifiers.new("hole", "BOOLEAN"); mod.operation = "DIFFERENCE"; mod.object = cut; mod.solver = "EXACT"
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=PR, depth=1.6, location=(PX, PY, -0.85), end_fill_type="NOTHING")
bpy.context.active_object.name = "pond_wall"; bpy.context.active_object.data.materials.append(mat("murk", (0.01, 0.02, 0.03)))
bpy.ops.mesh.primitive_circle_add(vertices=24, radius=PR, fill_type="NGON", location=(PX, PY, -1.6))
bpy.context.active_object.name = "pond_bed"; bpy.context.active_object.data.materials.append(mat("murk", (0.01, 0.02, 0.03)))
ICE = mat("ice", (0.2, 0.32, 0.48), rough=0.06)
ICE.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.3
try: ICE.surface_render_method = "BLENDED"
except Exception: ICE.blend_method = "BLEND"
try: ICE.use_transparent_shadow = True
except Exception: pass
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=PR + 0.05, depth=0.08, location=(PX, PY, -0.01))
bpy.context.active_object.name = "pond_ice"; bpy.context.active_object.data.materials.append(ICE)
random.seed(5)
for i in range(0):  # snow dusting + cracks on the ice
    a = random.uniform(0, 2 * math.pi); r = PR * math.sqrt(random.uniform(0.05, 0.9))
    box(f"pdust{i}", (PX + r * math.cos(a), PY + r * math.sin(a), 0.035), (random.uniform(0.8, 2.4), random.uniform(0.5, 1.4), 0.01), C["snow"], rot=(0, 0, random.uniform(0, 3)))
CRK = mat("crack", (0.85, 0.92, 1.0), emit=0.4)
for i in range(22):
    a = random.uniform(0, 2 * math.pi); r = PR * math.sqrt(random.uniform(0.02, 0.85))
    box(f"pcrk{i}", (PX + r * math.cos(a), PY + r * math.sin(a), 0.036), (random.uniform(0.6, 1.8), 0.035, 0.01), CRK, rot=(0, 0, random.uniform(0, 3)))
for i in range(20):  # snowbank rim
    a = i / 20 * 2 * math.pi
    box(f"prim{i}", (PX + (PR + 0.6) * math.cos(a), PY + (PR + 0.6) * math.sin(a), 0.15), (3.8, 1.2, 0.35), C["snow"], rot=(0, 0, a + math.pi / 2))
for i, (tx, ty, s) in enumerate([(PX + 15, PY - 2, 1.1), (PX + 13, PY + 9, 1.0), (PX + 4, PY + 15, 1.2), (PX - 8, PY + 14, 0.9), (PX + 16, PY + 4, 1.3), (PX - 14, PY + 9, 1.0)]):
    tree(f"trP{i}", tx, ty, s)
streetlight("slP1", PX - 7, PY - 12.2, 1); streetlight("slP2", PX + 7, PY - 12.2, 1)
box("bench", (PX + 3, PY - 12.6, 0.45), (2.4, 0.7, 0.12), C["wood"]); box("benchb", (PX + 3, PY - 12.95, 0.85), (2.4, 0.1, 0.7), C["wood"])

# ---------- people ----------
PALE = mat("pale", (0.6, 0.66, 0.68), rough=0.9)
RED = mat("redeye", (1, 0.05, 0.02), emit=14, ecol=(1, 0.05, 0.02))
SOAK = mat("soak", (0.05, 0.07, 0.09), rough=0.2); SOAKP = mat("soakp", (0.03, 0.035, 0.045), rough=0.2)
WEEDH = mat("weedh", (0.03, 0.045, 0.035))

def thing(name, shirt=SOAK, hairm=WEEDH):
    p = char(name, shirt, SOAKP, head=PALE)
    for sx in (-0.15, 0.15):
        box(f"{name}_eye{sx}", (sx, -0.335, 0.42), (0.16, 0.03, 0.18), C["black"], p["head"])
        box(f"{name}_pup{sx}", (sx, -0.352, 0.42), (0.05, 0.02, 0.05), RED, p["head"])
    box(f"{name}_mouth", (0, -0.335, 0.15), (0.2, 0.03, 0.12), C["black"], p["head"])
    hair(p, name, hairm)
    box(f"{name}_strand", (0.3, -0.05, 0.25), (0.1, 0.6, 0.5), hairm, p["head"])
    return p

def drowned(name, shirt=SOAK, hairm=WEEDH):
    """lying face-up under the ice; local +y = head direction"""
    r = empty(name, (0, 0, -60))
    box(f"{name}_legs", (0, -1.55, -0.05), (0.9, 1.7, 0.45), SOAKP, r)
    box(f"{name}_torso", (0, -0.2, 0), (1.0, 1.1, 0.5), shirt, r)
    hp = empty(f"{name}_hp", (0, 0.72, 0.02), r)
    box(f"{name}_head", (0, 0, 0), (0.7, 0.66, 0.66), PALE, hp)
    for sx in (-0.15, 0.15):
        box(f"{name}_eye{sx}", (sx, 0.05, 0.335), (0.16, 0.18, 0.03), C["black"], hp)
        box(f"{name}_pup{sx}", (sx, 0.05, 0.352), (0.08, 0.08, 0.02), RED, hp)
    box(f"{name}_mouth", (0, -0.16, 0.335), (0.2, 0.1, 0.03), C["black"], hp)
    box(f"{name}_hair", (0, 0.33, 0.0), (0.74, 0.14, 0.7), hairm, hp)
    parts = dict(root=r, head=hp)
    for side, sx in (("L", -0.62), ("R", 0.62)):
        box(f"{name}_arm{side}", (sx, 0.45, 0.06), (0.38, 0.8, 0.38), shirt, r)
        he = empty(f"{name}_h{side}", (sx, 0.98, 0.15), r)
        box(f"{name}_hand{side}", (0, 0, 0), (0.42, 0.42, 0.2), PALE, he)
        parts["h" + side] = he
    return parts

def hand_knock(d, times, side="R"):
    h = d["h" + side]
    for tk in times:
        key(h, "location", F(tk - 0.1), (h.location[0], h.location[1], 0.12)); key(h, "location", F(tk), (h.location[0], h.location[1], 0.3))
        key(h, "location", F(tk + 0.1), (h.location[0], h.location[1], 0.12))

UZ = -0.5
# Gus
GUSJ = mat("gusJ", (0.62, 0.3, 0.06)); GUSP = mat("gusP", (0.12, 0.12, 0.16)); BROWN = mat("brown", (0.18, 0.09, 0.03))
gus = char("gus", GUSJ, GUSP); face(gus, "gus"); hair(gus, "gus", BROWN)
box("gus_beard", (0, -0.34, 0.14), (0.62, 0.04, 0.22), BROWN, gus["head"])
box("gus_cap", (0, 0, 0.78), (0.74, 0.7, 0.2), mat("gcap", (0.1, 0.3, 0.12)), gus["head"])
gusU = drowned("gusU", GUSJ, BROWN)
# Ruth
GRAY = mat("gray", (0.5, 0.5, 0.52)); RSH = mat("ruthS", (0.55, 0.12, 0.35))
ruth = char("ruth", RSH, mat("ruthP", (0.08, 0.08, 0.12))); face(ruth, "ruth"); hair(ruth, "ruth", GRAY, bun=True)
box("ruth_coat", (0, 0, 0.8), (1.1, 0.6, 0.7), RSH, ruth["root"])
# the Hendersons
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
# pond things
TH = [thing("thA"), thing("thB", mat("soak2", (0.07, 0.06, 0.08), rough=0.2)), thing("thC"), thing("thD", mat("soak3", (0.05, 0.08, 0.07), rough=0.2)), thing("thE")]
hk = drowned("hk")
UW = [drowned(f"uw{i}", [SOAK, mat("soak2", (0, 0, 0)), mat("soak3", (0, 0, 0))][i % 3]) for i in range(16)]
for p in [gus, gusU, ruth, pa, pb, milo, hk] + TH + UW: put(p, 0.0, OFF, (0, 0, 0))

# ===== A1 0-1.9 HOOK: a face right under the ice, hand knocking up at you =====
put(hk, 0.0, (PX + 4, PY + 5, UZ), (0, 0, 0))
key(hk["hL"], "location", F(0), (-0.62, 0.98, 0.3))
hand_knock(hk, [0.15, 0.45, 1.55])
fill(0, 1.9, (PX + 4, PY + 5.6, -1.1), 70, (0.45, 0.7, 1.0))
fill(0, 1.9, (PX + 4, PY + 4.5, 2.5), 12, (0.7, 0.8, 1.0))
# ===== A2 1.9-3.87 the pond at night, town behind =====
fill(1.9, 3.87, (PX, PY, 7), 250, (0.7, 0.8, 1.0))
fill(1.9, 3.87, (PX + 4, PY + 5.6, -1.1), 30, (0.45, 0.7, 1.0))
# ===== B1 3.87-6.25 Gus knocks back once. As a joke. =====
GX, GY = PX - 3, PY - 5
kneel(gus, 3.87, GX, GY, 0)
knock_arm(gus, [5.0])
pose(gus, "head", 5.3, -8, 0, 10)  # laughs, looks up at camera
fill(3.87, 6.25, (GX + 1.5, GY - 2.5, 2.5), 45, (0.8, 0.85, 1.0))
put(gus, 6.25, OFF, (0, 0, 0))
# ===== B2 6.25-8.55 Now Gus knocks from underneath =====
put(gusU, 6.25, (GX, GY - 0.6, UZ), (0, 0, 0))
hand_knock(gusU, [7.0, 7.35, 7.7], "R"); hand_knock(gusU, [7.15, 7.5], "L")
fill(6.25, 8.55, (GX, GY + 0.2, -1.1), 45, (0.45, 0.7, 1.0))
fill(6.25, 8.55, (GX, GY - 1.0, 2.5), 10, (0.7, 0.8, 1.0))
# ===== C1 8.55-10.45 Ruth knocked back twice =====
RX, RY = PX + 3, PY + 1
kneel(ruth, 8.55, RX, RY, 0)
knock_arm(ruth, [9.95, 10.2])
fill(8.55, 12.45, (RX + 1.5, RY - 2.5, 2.5), 45, (0.8, 0.85, 1.0))
# ===== C2 10.45-12.45 the whole pond knocked back =====
random.seed(21)
KN = [10.7, 10.95, 11.1, 11.3, 11.45, 11.6, 11.8, 11.95, 12.15]
for i, d in enumerate(UW):
    a = i / len(UW) * 2 * math.pi + random.uniform(-0.15, 0.15); r = random.uniform(2.6, 5.4)
    x, y = RX + r * math.cos(a), RY - 0.5 + r * math.sin(a)
    put(d, 10.45, (x, y, UZ), (0, 0, face_to(x, y, RX, RY - 0.5)))
    hand_knock(d, sorted(random.sample(KN, 3)), "R"); hand_knock(d, sorted(random.sample(KN, 2)), "L")
    put(d, 12.45, OFF, (0, 0, 0))
fill(10.45, 12.45, (RX, RY, -1.15), 160, (0.45, 0.7, 1.0))
put(ruth, 12.45, OFF, (0, 0, 0))
# ===== D1 12.45-14.85 the Hendersons never knocked: eyes down, hurrying past =====
walk(pa, 12.45, 14.85, (79.5, 2.7, 0), (75.6, 2.7, 0), -math.pi / 2)
walk(pb, 12.45, 14.85, (81.0, 3.5, 0), (77.1, 3.5, 0), -math.pi / 2)
pose(pa, "head", 12.45, 28, 0, 0); pose(pb, "head", 12.45, 28, 0, 0)
pose(pa, "head", 14.0, 20, 0, 35)  # glances back at the pond
put(UW[0], 12.45, (78.5, 7.2, UZ), (0, 0, face_to(78.5, 7.2, 76, 3)))
put(UW[0], 14.85, OFF, (0, 0, 0))
fill(12.45, 14.85, (75.5, -0.5, 3.0), 50, (0.9, 0.85, 0.8))
fill(12.45, 14.85, (78.5, 7.5, -1.1), 35, (0.45, 0.7, 1.0))
put(pa, 14.85, OFF, (0, 0, 0)); put(pb, 14.85, OFF, (0, 0, 0))
# ===== D2 14.85-16.4 so it followed them home (wet prints to their door) =====
HD = 48; DX = HD + 1.6
trail("wetprints", [(77, 4.6), (66, 3.2), (55, 3.0), (DX, 3.5), (DX, 4.2)], C["wet"], z=0.02)
thA = TH[0]
walk(thA, 14.85, 16.4, (56.5, 3.0, 0), (DX + 0.6, 3.4, 0), -math.pi / 2, step=0.42)
fill(14.85, 16.4, (54.5, 1.5, 3.0), 45, (0.8, 0.85, 1.0))
# ===== D3 16.4-17.9 and knocked on their door =====
stand(thA, 16.4, (DX, 3.75, 0), math.pi)
knock_arm(thA, [16.55, 16.85, 17.15], part="armL", up=-70, down=-90, rest=0)
pose(thA, "head", 16.4, 0); turn_head(thA, 17.3, 17.45, (0, 0, 0), (0, 0, -135))
fill(16.4, 17.9, (DX + 1.8, 2.0, 3.0), 40, (0.8, 0.85, 1.0))
put(thA, 17.9, OFF, (0, 0, 0))
# ===== E1 17.9-19.9 Milo walks out onto the ice =====
MX, MY = 81, 11.5
walk(milo, 17.9, 19.9, (73.5, 11.8, 0), (79.8, MY, 0), math.pi / 2, step=0.36)
fill(17.9, 19.9, (80, 8.5, 2.5), 45, (0.8, 0.85, 1.0))
# ===== E2 19.9-21.1 Milo kneels =====
kneel(milo, 19.9, MX, MY, 0)
pose(milo, "head", 19.9, 0)
fill(19.9, 21.1, (MX + 0.8, MY - 2.4, 1.8), 14, (0.8, 0.85, 1.0))
# ===== E3 21.1-22.6 three knocks; everything under the ice comes to him =====
pose(milo, "head", 21.1, 30)
knock_arm(milo, [21.2, 21.5, 21.8])
random.seed(33)
for i, d in enumerate(UW):
    a = i / len(UW) * 2 * math.pi; r = 1.9 + (i % 3) * 1.1
    x, y = MX + r * math.cos(a), MY - 1.3 + r * math.sin(a)
    put(d, 21.1, (x, y, UZ), (0, 0, face_to(x, y, MX, MY - 1.3)))
    put(d, 22.6, OFF, (0, 0, 0))
fill(21.1, 22.6, (MX, MY - 1.3, -1.15), 160, (0.45, 0.7, 1.0))
fill(21.1, 24.3, (MX + 1.5, MY - 3.0, 3.0), 40, (0.8, 0.85, 1.0))
# ===== E4 22.6-24.3 that's how he lets them out =====
HX, HY = MX, MY - 1.9
hole = [box("hole_w", (HX, HY, 0.04), (1.9, 1.7, 0.02), C["black"], rot=(0, 0, 0.3))]
for i in range(7):
    a = i / 7 * 2 * math.pi
    hole.append(box(f"hole_c{i}", (HX + 1.05 * math.cos(a), HY + 0.95 * math.sin(a), 0.09), (0.7, 0.4, 0.14), mat("icechunk", (0.55, 0.7, 0.85), rough=0.1), rot=(random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), a)))
vis(hole, 0, False); vis(hole, 22.6, True)
riser = thing("riser")
rr = riser["root"]
for p in ("armL", "armR"): pose(riser, p, 0, -165)
pose(riser, "head", 0, -15)
for f in range(F(22.6), F(24.3) + 1):
    u = min(1, max(0, ((f - 1) / FPS - 22.75) / 1.3)); e = u * u * (3 - 2 * u)
    rr.location = (HX, HY + 0.1, -2.8 + 0.9 * e); rr.rotation_euler = (0, 0, math.pi * 0.95); rr.keyframe_insert("location", frame=f); rr.keyframe_insert("rotation_euler", frame=f)
put(riser, 0, OFF, (0, 0, 0)); put(riser, 24.3, OFF, (0, 0, 0))
fill(22.6, 24.3, (HX, HY - 0.5, 1.2), 30, (0.55, 0.75, 1.0))
put(milo, 24.3, OFF, (0, 0, 0))
# ===== F1 24.3-26.1 and tonight, they found your door =====
YX = 0; YDX = YX + 1.6
SPOTS_F = [(YDX, 3.75), (YDX - 2.3, 2.5), (YDX + 2.2, 2.3), (YDX - 4.3, 0.9), (YDX + 4.0, 0.7)]
for p, (x, y) in zip(TH, SPOTS_F): stand(p, 24.3, (x, y, 0), math.pi)
fill(24.3, 26.1, (YDX, 0.5, 2.8), 140, (0.75, 0.8, 1.0))
# ===== F2 26.1-28.2 silence. three knocks on your door =====
knock_arm(thA, [26.4, 26.9, 27.4], part="armL", up=-70, down=-90, rest=0)
fill(26.1, 28.2, (YDX + 1.8, 3.0, 2.6), 30, (0.8, 0.85, 1.0))
# ===== F3 28.2-32 "Don't knock back." it turns to you =====
pose(thA, "head", 28.2, 0); turn_head(thA, 28.28, 28.42, (0, 0, 0), (0, 0, -130))
fill(28.2, DUR + 1, (YDX + 1.3, 2.7, 2.6), 30, (0.8, 0.85, 1.0))

HZ = 2.36
SHOTS = {
    "A1": (0.0, 1.9, [(0, (PX + 4, PY + 5.15, 2.0), (PX + 4, PY + 5.8, -0.2)), (1.9, (PX + 4, PY + 5.3, 1.65), (PX + 4, PY + 5.8, -0.2))], 32),
    "A2": (1.9, 3.87, [(1.9, (PX + 14, PY + 1, 4.2), (PX - 10, PY - 5, 0.8)), (3.87, (PX + 13, PY + 0.5, 4.0), (PX - 10, PY - 5, 0.8))], 24),
    "B1": (3.87, 6.25, [(3.87, (GX + 3.6, GY - 1.6, 1.35), (GX, GY + 0.2, 0.75)), (6.25, (GX + 3.0, GY - 1.3, 1.3), (GX, GY + 0.2, 0.75))], 30),
    "B2": (6.25, 8.55, [(6.25, (GX, GY - 0.55, 2.6), (GX, GY + 0.3, -0.2)), (8.55, (GX, GY - 0.3, 2.0), (GX, GY + 0.3, -0.2))], 30),
    "C1": (8.55, 10.45, [(8.55, (RX - 3.6, RY - 1.6, 1.35), (RX, RY + 0.2, 0.75)), (10.45, (RX - 3.0, RY - 1.3, 1.3), (RX, RY + 0.2, 0.75))], 30),
    "C2": (10.45, 12.45, [(10.45, (RX, RY - 4.5, 6.8), (RX, RY - 0.5, 0)), (12.45, (RX, RY - 4.2, 8.0), (RX, RY - 0.5, 0))], 24),
    "D1": (12.45, 14.85, [(12.45, (76.5, -3.0, 1.9), (78.8, 3.2, 1.3)), (14.85, (75.5, -2.6, 1.85), (77.2, 3.2, 1.3))], 28),
    "D2": (14.85, 16.4, [(14.85, (60.0, 2.0, 1.2), (DX, 4.2, 1.6)), (16.4, (58.5, 2.2, 1.25), (DX, 4.2, 1.6))], 28),
    "D3": (16.4, 17.9, [(16.4, (DX + 2.1, 2.2, 2.2), (DX, 4.2, 2.1)), (17.9, (DX + 1.7, 2.5, 2.25), (DX, 4.0, 2.2))], 30),
    "E1": (17.9, 19.9, [(17.9, (84.5, 9.2, 0.7), (77.5, 11.8, 1.7)), (19.9, (84.0, 9.4, 0.75), (79.0, 11.6, 1.7))], 28),
    "E2": (19.9, 21.1, [(19.9, (MX, MY - 2.4, 1.35), (MX, MY, 1.55)), (21.1, (MX, MY - 1.9, 1.4), (MX, MY, 1.55))], 38),
    "E3": (21.1, 22.6, [(21.1, (MX, MY - 6.0, 7.0), (MX, MY - 1.2, 0)), (22.6, (MX, MY - 5.6, 6.4), (MX, MY - 1.2, 0))], 26),
    "E4": (22.6, 24.3, [(22.6, (HX + 2.4, HY - 4.4, 1.5), (HX, HY + 0.6, 0.5)), (24.3, (HX + 2.1, HY - 4.0, 1.45), (HX, HY + 0.6, 0.6))], 28),
    "F1": (24.3, 26.1, [(24.3, (YDX - 0.6, -5.0, 1.7), (YDX, 5.0, 2.2)), (26.1, (YDX - 0.4, -4.2, 1.75), (YDX, 5.0, 2.2))], 28),
    "F2": (26.1, 28.2, [(26.1, (YDX + 3.0, 3.7, 2.1), (YDX, 4.4, 1.9)), (28.2, (YDX + 2.7, 3.75, 2.1), (YDX, 4.4, 1.9))], 26),
    "F3": (28.2, DUR, [(28.2, (YDX + 1.6, 2.4, 2.45), (YDX, 3.75, HZ)), (DUR, (YDX + 1.1, 2.85, 2.42), (YDX, 3.75, HZ))], 34),
}
