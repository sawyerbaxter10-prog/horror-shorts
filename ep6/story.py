# ================= EPISODE: SNOW ANGELS YOU DIDN'T MAKE =================
DUR = 32.0
IMPR = mat("imprint", (0.07, 0.09, 0.19), rough=0.95)

def angel(name, x, y, rz=0.0, s=1.0, z=0.014):
    """flat snow-angel imprint; origin at the feet, head toward local +y"""
    rects = [((0, 2.45), 0.8, 0.78, 0), ((0, 1.5), 1.1, 1.15, 0), ((0, 0.9), 0.75, 0.5, 0)]
    for a in range(-26, 27, 9):  # legs fan
        r = math.radians(a); rects.append(((math.sin(r) * 0.55, 0.95 - math.cos(r) * 0.55), 0.5, 1.15, a))
    for sd in (-1, 1):  # wings fan
        for a in range(-10, 95, 12):
            r = math.radians(a); cx = sd * (0.55 + math.cos(r) * 0.6); cy = 1.95 + math.sin(r) * 0.6
            rects.append(((cx, cy), 1.25, 0.5, sd * a))
    me = bpy.data.meshes.new(name); V = []; Fc = []
    for (cx, cy), w, h, a in rects:
        r = math.radians(a); c, sn = math.cos(r), math.sin(r); i = len(V)
        for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
            V.append(((cx + c * dx - sn * dy) * s, (cy + sn * dx + c * dy) * s, z + 0.0004 * (i % 7)))
        Fc.append((i, i + 1, i + 2, i + 3))
    me.from_pydata(V, [], Fc); me.update(); me.materials.append(IMPR)
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    o.location = (x, y, 0); o.rotation_euler.z = rz
    return o

AX = 2.2; AY = 1.1  # yard angel offset from house x, feet y
ANG = {}
for x in NX:
    ANG[x] = angel(f"ang{x}", x + AX, AY); vis([ANG[x]], 0, True)
for x in NX:  # south yards (head toward south houses)
    angel(f"angS{x}", x + 6 + 2.2, -6.6, rz=math.pi)
ang_hank2 = angel("angHank2", -24 + 5.0, AY + 0.1, rz=0.12)
ang_door = angel("angDoor", -12 + 1.6, 4.75, rz=math.pi)  # head at Ruth's doorstep
vis([ang_hank2, ang_door], 0, False)

def fill(t0, t1, loc, e=60, col=(0.75, 0.8, 1.0)):
    L = bpy.data.lights.new("fill", "POINT"); L.color = col; L.use_shadow = False; L.shadow_soft_size = 1.0
    o = bpy.data.objects.new("fill", L); S.collection.objects.link(o); o.location = loc
    setE(L, [(0, 0), (t0, e), (t1, 0)] if t0 > 0 else [(0, e), (t1, 0)])
    return L

def put(p, t, loc, rot):
    r = p["root"]; r.location = loc; r.rotation_euler = rot
    r.keyframe_insert("location", frame=F(t)); r.keyframe_insert("rotation_euler", frame=F(t))

def hide(members, t):
    for p in members: put(p, t, OFF, (0, 0, 0))

def stand(p, t, loc, rz):
    put(p, t, loc, (0, 0, rz))
    for k in ("armL", "armR", "legL", "legR", "head"): pose(p, k, t, 0)

def lie(p, t, x, y, rz=0.0):
    """lying face-up, feet at (x,y), head toward +y (rotated by rz)"""
    put(p, t, (x, y, 0.3), (-math.pi / 2, 0, rz))
    for k in ("armL", "armR", "legL", "legR", "head"): pose(p, k, t, 0)

def flap(p, t0, t1, per=0.9, arm=(8, 150), leg=(0, 26), ph=0.0):
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; u = 0.5 - 0.5 * math.cos(2 * math.pi * (t - t0) / per + ph)
        a = math.radians(arm[0] + (arm[1] - arm[0]) * u); l = math.radians(leg[0] + (leg[1] - leg[0]) * u)
        key(p["armL"], "rotation_euler", f, (0, a, 0)); key(p["armR"], "rotation_euler", f, (0, -a, 0))
        key(p["legL"], "rotation_euler", f, (0, l, 0)); key(p["legR"], "rotation_euler", f, (0, -l, 0))

def mouth_talk(name, t0, t1):
    m = bpy.data.objects[name + "_mouth"]; t = t0; k = 0
    while t < t1:
        m.scale = (1, 1, 1.0 if k % 2 else 3.5); m.keyframe_insert("scale", frame=F(t)); t += 0.13; k += 1
    m.scale = (1, 1, 1); m.keyframe_insert("scale", frame=F(t1))

# ---------- people ----------
hank = char("hank", mat("hankS", (0.65, 0.25, 0.05)), mat("hankP", (0.12, 0.16, 0.35))); face(hank, "hank"); hair(hank, "hank", mat("brown", (0.18, 0.09, 0.03)))
CAP = mat("cap", (0.05, 0.25, 0.6))
box("hank_cap", (0, -0.06, 0.76), (0.76, 0.8, 0.2), CAP, hank["head"])
cap = box("lostcap", (0, 0, -50), (0.76, 0.8, 0.2), CAP)
ruth = char("ruth", mat("ruthS", (0.2, 0.45, 0.45)), mat("ruthP", (0.08, 0.08, 0.12))); face(ruth, "ruth"); hair(ruth, "ruth", mat("gray", (0.5, 0.5, 0.52)), bun=True)
box("ruth_coat", (0, 0, 0.8), (1.1, 0.6, 0.7), mat("ruthS", (0.2, 0.45, 0.45)), ruth["root"])
broom = box("broom_h", (0, -0.55, -1.15), (0.08, 1.4, 0.08), C["wood"], ruth["armR"]); broom.rotation_euler.x = math.radians(-35)
box("broom_b", (0, -0.62, 0.0), (0.5, 0.18, 0.12), mat("straw", (0.7, 0.55, 0.2)), broom)
pa = char("pa", mat("paS", (0.35, 0.05, 0.08)), mat("paP", (0.2, 0.2, 0.22))); face(pa, "pa"); hair(pa, "pa", mat("dark", (0.03, 0.02, 0.02)))
pb = char("pb", mat("pbS", (0.15, 0.4, 0.15)), mat("pbP", (0.1, 0.1, 0.14))); face(pb, "pb"); hair(pb, "pb", mat("blond", (0.6, 0.45, 0.15)), bun=True)
PALE = mat("pale", (0.7, 0.7, 0.68), rough=0.9)
thing = char("thing", mat("tcoat", (0.02, 0.02, 0.025)), mat("tcoat", (0.02, 0.02, 0.025)), head=PALE)
for sx in (-0.15, 0.15): box(f"thing_eye{sx}", (sx, -0.335, 0.42), (0.13, 0.03, 0.17), C["black"], thing["head"])
box("thing_mouth", (0, -0.335, 0.14), (0.3, 0.03, 0.16), C["black"], thing["head"])
for side in ("L", "R"): bpy.data.objects[f"thing_hand{side}"].data.materials[0] = PALE
# Milo (recurring): yellow raincoat w/ hood, red beanie, solid black face, two glowing white eyes, dark pants
MS = mat("miloS", (0.9, 0.7, 0.03), rough=0.25)
milo = char("milo", MS, mat("miloP", (0.04, 0.04, 0.05)), head=C["black"])
face(milo, "milo", eye=C["eye"], mouth=False)
box("milo_beanie", (0, 0, 0.78), (0.76, 0.72, 0.3), mat("red", (0.65, 0.02, 0.02)), milo["head"])
box("milo_hood", (0, 0.32, 0.35), (0.86, 0.3, 0.8), MS, milo["head"])
box("milo_coat", (0, 0, 0.8), (1.12, 0.62, 0.75), MS, milo["root"])
meyes = [o for o in bpy.data.objects if o.name.startswith("milo_eye")]
mL = bpy.data.lights.new("miloEyeL", "POINT"); mL.energy = 0; mL.color = (1, 0.95, 0.8); mL.shadow_soft_size = 0.05; mL.use_shadow = False
mlo = bpy.data.objects.new("miloEyeL", mL); S.collection.objects.link(mlo); mlo.parent = milo["head"]; mlo.location = (0, -0.6, 0.42)
def eyes(t, on, e=9):
    vis(meyes, t, on); mL.energy = e if on else 0; mL.keyframe_insert("energy", frame=F(t))
eyes(0, True, 8)
PEOPLE = [hank, ruth, pa, pb, thing, milo]
for p in PEOPLE: put(p, 0.0, OFF, (0, 0, 0))

YX = 0  # "your" house
HK, RT, PK, ML = -24, -12, 12, 36

# A1 0-1.8 top-down: Milo lying in the angel in YOUR yard, eyes glowing, sweeping
lie(milo, 0.0, YX + AX, AY)
flap(milo, 0.0, 1.8, per=1.3, ph=math.pi * 0.6)
fill(0, 1.8, (YX + AX, AY + 1.6, 4.2), 70, (0.8, 0.85, 1.0))
hide([milo], 1.8)
# A2 1.8-3.69 street: an angel in every yard
fill(1.8, 3.69, (YX + 1, -1.5, 4.5), 90, (0.75, 0.8, 1.0))
# B1 3.69-5.99 Hank lies down in one, laughing
lie(hank, 3.69, HK + AX, AY)
flap(hank, 3.69, 5.99, per=0.75)
pose(hank, "head", 3.69, 0, 0, 0)
mouth_talk("hank", 4.9, 5.9)
fill(3.69, 5.99, (HK + AX + 1.0, AY + 0.6, 3.4), 80, (1, 0.85, 0.7))
hide([hank], 5.99)
# B2 5.99-8.6 two angels, his cap, no Hank (Milo far back by the house corner)
vis([ang_hank2], 5.99, True); vis([ang_hank2], 8.6, False)
key(cap, "location", F(5.99) - 1, (0, 0, -50)); key(cap, "location", F(5.99), (HK + AX + 0.1, AY + 2.5, 0.1)); key(cap, "location", F(8.6), (0, 0, -50))
cap.rotation_euler = (0.25, 0, 0.6)
stand(milo, 5.99, (HK + 5.0, 7.2, 0), -0.25); eyes(5.99, True, 3)
hide([milo], 8.6)
fill(5.99, 8.6, (HK + AX + 1.5, AY - 0.5, 3.2), 70)
# C1 8.6-10.53 Ruth sweeps her angel away
stand(ruth, 8.6, (RT + AX - 0.9, AY + 1.6, 0), math.pi / 2)
for f in range(F(8.6), F(10.53) + 1):
    t = (f - 1) / FPS; s = math.sin(2 * math.pi * (t - 8.6) / 0.7)
    key(ruth["armR"], "rotation_euler", f, (math.radians(-40), 0, math.radians(25 * s)))
    key(ruth["armL"], "rotation_euler", f, (math.radians(-30), 0, math.radians(20 * s)))
pose(ruth, "head", 8.6, -20, 0, 0)
fill(8.6, 10.53, (RT + AX - 2.0, AY - 1.0, 3.2), 70, (1, 0.85, 0.7))
vis([ANG[RT]], 10.53, False)
# C2 10.53-13.05 it came back: right at her front door
vis([ang_door], 10.53, True)
door_open(HOUSES[f"hN{RT}"]["door"], 0, False, 0.01)
door_open(HOUSES[f"hN{RT}"]["door"], 10.6, True, 0.5, ang=95)
stand(ruth, 10.53, (RT + 1.6, 4.62, 0), 0)
pose(ruth, "head", 10.53, 0); pose(ruth, "head", 11.2, -28, 0, 0)
for k in ("armL", "armR"): pose(ruth, k, 10.53, 0)
pose(ruth, "armR", 12.0, -20, 0, 0)
fill(10.53, 13.05, (RT + 1.6, 1.5, 3.0), 70, (0.8, 0.85, 1))
hide([ruth], 13.05)
# D1 13.05-15.17 the Parkers never touched theirs (on the porch, staring at it)
stand(pa, 13.05, (PK + 0.4, 4.3, 0), 0.1); stand(pb, 13.05, (PK + 2.9, 4.3, 0), -0.1)
fill(13.05, 18.19, (PK + 1.6, 1.8, 3.4), 60, (1, 0.85, 0.7))
# D2 15.17-18.19 something else lay down in it. And waved.
lie(thing, 15.17, PK + AX, AY)
pose(thing, "armL", 15.17, 0, 10, 0); pose(thing, "armR", 15.17, 0, -10, 0)
flap(thing, 16.85, 18.19, per=1.6, arm=(10, 120), leg=(0, 0))
pose(thing, "head", 15.17, 0); pose(thing, "head", 17.27, 0, 0, 0)
for f in range(F(17.27), F(17.5) + 1):
    u = (f - F(17.27)) / (F(17.5) - F(17.27)); key(thing["head"], "rotation_euler", f, (math.radians(10 * u), 0, math.radians(-40 * u)))
fill(15.17, 18.19, (PK + AX - 0.5, AY + 1.0, 2.6), 60, (0.8, 0.85, 1))
hide([pa, pb, thing], 18.19)
# E1 18.19-21.37 Milo stands over one, then falls straight back into it
stand(milo, 18.19, (ML + AX, AY, 0), 0); eyes(18.19, True, 8)
f0, f1 = F(19.35), F(19.75)
for f in range(f0, f1 + 1):
    u = ((f - f0) / (f1 - f0)) ** 2
    key(milo["root"], "rotation_euler", f, (-math.pi / 2 * u, 0, 0)); key(milo["root"], "location", f, (ML + AX, AY, 0.3 * u))
flap(milo, 20.0, 21.37, per=0.9)
eyes(19.5, True, 16); eyes(19.9, True, 8)
fill(18.19, 21.37, (ML + AX - 0.5, AY - 1.5, 3.2), 70, (0.85, 0.85, 1))
hide([milo], 21.37)
# E2 21.37-23.0 he walks on down the street
for k in ("armL", "armR", "legL", "legR"): pose(milo, k, 21.37, 0)
milo["root"].rotation_euler = (0, 0, math.pi / 2)
walk(milo, 21.37, 24.57, (ML + 3.5, -0.2, 0), (ML + 11.5, -0.2, 0), math.pi / 2)
fill(21.37, 23.0, (ML + 5.5, -3.0, 3.0), 70, (0.85, 0.85, 1))
# E3 23.0-24.57 from above: one in every yard, Milo walking away
eyes(23.0, True, 20)
fill(23.0, 24.57, (ML + 6, -2.0, 8.0), 220, (0.8, 0.85, 1))
hide([milo], 24.57)
# F1 24.57-27.2 your yard from your upstairs window
fill(24.57, 27.2, (YX + AX, AY + 1.0, 3.0), 60, (0.8, 0.85, 1))
# F2 27.2-32 top-down on the angel. Empty... then Milo in it (loops into A1)
fill(27.2, DUR + 1, (YX + AX, AY + 1.6, 4.2), 70, (0.8, 0.85, 1))
eyes(24.57, False)
lie(milo, 28.85, YX + AX, AY)
eyes(28.85, True, 16); eyes(29.3, True, 8)
flap(milo, 29.3, DUR + 0.1, per=1.3, ph=math.pi)

RD = None
SHOTS = {
    "A1": (0.0, 1.8, [(0, (YX + AX, AY + 1.55, 5.4), (YX + AX, AY + 2.35, 0)), (1.8, (YX + AX, AY + 1.55, 5.0), (YX + AX, AY + 2.3, 0))], 24),
    "A2": (1.8, 3.69, [(1.8, (YX - 3.5, -5.2, 2.4), (YX + 1.5, 4, 1.0)), (3.69, (YX - 2.6, -4.6, 2.2), (YX + 1.5, 4, 1.0))], 18),
    "B1": (3.69, 5.99, [(3.69, (HK + AX + 0.2, AY - 1.4, 3.3), (HK + AX, AY + 1.6, 0.2)), (5.99, (HK + AX + 0.2, AY - 0.9, 3.0), (HK + AX, AY + 1.6, 0.2))], 22),
    "B2": (5.99, 8.6, [(5.99, (HK + 3.6, -4.2, 2.6), (HK + 2.6, 4, 0.9)), (8.6, (HK + 3.6, -3.2, 2.4), (HK + 2.6, 4, 0.9))], 20),
    "C1": (8.6, 10.53, [(8.6, (RT + AX + 0.6, -2.4, 3.6), (RT + AX - 0.2, AY + 1.6, 0.6)), (10.53, (RT + AX + 0.6, -1.8, 3.4), (RT + AX - 0.2, AY + 1.6, 0.6))], 22),
    "C2": (10.53, 13.05, [(10.53, (RT + 1.1, -1.0, 2.9), (RT + 1.6, 3.9, 1.0)), (13.05, (RT + 1.2, -0.3, 2.8), (RT + 1.6, 3.9, 1.1))], 22),
    "D1": (13.05, 15.17, [(13.05, (PK + 2.6, -2.8, 1.2), (PK + 1.7, 4.5, 1.8)), (15.17, (PK + 2.5, -2.1, 1.25), (PK + 1.7, 4.5, 1.8))], 20),
    "D2": (15.17, 18.19, [(15.17, (PK + AX + 0.4, AY - 2.6, 3.6), (PK + AX, AY + 1.9, 0.4)), (18.19, (PK + AX + 0.4, AY - 1.9, 3.3), (PK + AX, AY + 1.9, 0.4))], 22),
    "E1": (18.19, 21.37, [(18.19, (ML + AX - 0.3, -3.2, 2.2), (ML + AX, AY + 1.0, 1.2)), (19.5, (ML + AX - 0.3, -2.7, 2.6), (ML + AX, AY + 1.3, 0.6)), (21.37, (ML + AX - 0.2, -1.9, 3.4), (ML + AX, AY + 1.6, 0.2))], 22),
    "E2": (21.37, 23.0, [(21.37, (ML + 3.0, -4.6, 1.7), (ML + 4.5, 1.5, 1.4)), (23.0, (ML + 6.8, -4.6, 1.7), (ML + 8.3, 1.5, 1.4))], 20),
    "E3": (23.0, 24.57, [(23.0, (ML + 9.5, -13.0, 13.0), (ML + 9.5, 1.5, 0)), (24.57, (ML + 9.5, -12.0, 12.0), (ML + 9.5, 1.5, 0))], 22),
    "F1": (24.57, 27.2, [(24.57, (YX + 0.3, 4.55, 3.9), (YX + AX, AY + 1.0, 0)), (27.2, (YX + 0.6, 4.3, 3.6), (YX + AX, AY + 1.2, 0))], 22),
    "F2": (27.2, DUR, [(27.2, (YX + AX, AY + 1.45, 6.4), (YX + AX, AY + 2.35, 0)), (DUR, (YX + AX, AY + 1.55, 5.4), (YX + AX, AY + 2.35, 0))], 24),
}
