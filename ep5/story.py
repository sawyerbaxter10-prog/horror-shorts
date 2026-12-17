# ================= EPISODE: CHRISTMAS LIGHTS THAT SPELL WORDS =================
DUR = 32.0
GLYPH = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "G": ["01111", "10000", "10000", "10011", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    " ": ["000"] * 7,
}
BULB = [mat("bR", (1, 0.04, 0.02), emit=3.5), mat("bG", (0.05, 1, 0.12), emit=3.0), mat("bY", (1, 0.6, 0.05), emit=3.0),
        mat("bB", (0.1, 0.3, 1), emit=4.5), mat("bW", (1, 0.85, 0.6), emit=2.5)]
WIRE = mat("wire", (0.02, 0.05, 0.02))

def cubes_mesh(name, pts, s, m):
    me = bpy.data.meshes.new(name); V = []; Fc = []
    h = s / 2
    for (x, y, z) in pts:
        i = len(V)
        for dx, dy, dz in [(-h, -h, -h), (h, -h, -h), (h, h, -h), (-h, h, -h), (-h, -h, h), (h, -h, h), (h, h, h), (-h, h, h)]:
            V.append((x + dx, y + dy, z + dz))
        for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            Fc.append(tuple(i + q for q in f))
    me.from_pydata(V, [], Fc); me.update(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o

SIGNS = {}
def sign(name, hx, lines, pitch=0.18, fy=4.82, zc=None, lcol=(1, 0.75, 0.5)):
    """bulb letters on a house front; returns list of objects (one per color) + light"""
    zc = zc or ([3.55] if len(lines) == 1 else [3.95, 2.45])
    per = {i: [] for i in range(len(BULB))}; li = 0
    for line, z0 in zip(lines, zc):
        w = sum(len(GLYPH[c][0]) + 1 for c in line) - 1
        x = hx - w * pitch / 2
        for c in line:
            g = GLYPH[c]
            if c != " ":
                ci = li % len(BULB); li += 1
                for r, row in enumerate(g):
                    for k, ch in enumerate(row):
                        if ch == "1": per[ci].append((x + k * pitch, fy, z0 + (3 - r) * pitch))
            x += (len(g[0]) + 1) * pitch
    objs = [cubes_mesh(f"{name}_{i}", pts, pitch * 0.72, BULB[i]) for i, pts in per.items() if pts]
    L = bpy.data.lights.new(name + "_L", "POINT"); L.energy = 0; L.color = lcol; L.use_shadow = False; L.shadow_soft_size = 1.5
    lo = bpy.data.objects.new(name + "_L", L); S.collection.objects.link(lo); lo.location = (hx, fy - 2.2, 3.0)
    SIGNS[name] = (objs, L); vis(objs, 0, False); setE(L, [(0, 0)])
    return objs, L
def sig(name, t, on, e=120):
    objs, L = SIGNS[name]; vis(objs, t, on)
    L.energy = e if on else 0; L.keyframe_insert("energy", frame=F(t))
    L.keyframe_insert("energy", frame=F(t) - 1) if False else None
def flicker(name, t0, t1, rate=0.1, end_on=True):
    t = t0; on = True
    while t < t1:
        sig(name, t, on); on = not on; t += rate * random.uniform(0.6, 1.6)
    sig(name, t1, end_on)

# roof-edge string lights on every north house
EAVE = {}
for x in NX:
    fy = 5.0
    per = {i: [] for i in range(len(BULB))}
    for j, xx in enumerate([x - 3.6 + k * 0.4 for k in range(19)]):
        per[j % len(BULB)].append((xx, fy - 0.36, 4.1))
    box(f"wire{x}", (x, fy - 0.36, 4.13), (7.4, 0.03, 0.03), WIRE)
    EAVE[x] = [cubes_mesh(f"eave{x}_{i}", p, 0.13, BULB[i]) for i, p in per.items()]

# ---------- signs ----------
sign("sRead", -24, ["READ", "ME"])
sign("sHello", -12, ["HELLO"])
sign("sThanks", -12, ["THANKS"])
sign("sLook", 12, ["LOOK", "UP"])
sign("sGus", 24, ["GUS"], pitch=0.22)
sign("sLeave", 36, ["LEAVE"])
sign("sSorry", 36, ["SORRY", "MILO"])
sign("sBehind", 0, ["BEHIND", "YOU"])
for wn in ("hN-12_w1", "hN12_w1", "hN24_w1", "hN0_w1", "hN-24_w1"):
    bpy.data.objects[wn].data.materials[0] = C["windark"]
bpy.data.objects["hN36_w1"].data.materials[0] = C["win"]

def fill(t0, t1, loc, e=60, col=(0.75, 0.8, 1.0)):
    L = bpy.data.lights.new("fill", "POINT"); L.color = col; L.use_shadow = False; L.shadow_soft_size = 1.0
    o = bpy.data.objects.new("fill", L); S.collection.objects.link(o); o.location = loc
    setE(L, [(0, 0), (t0, e), (t1, 0)] if t0 > 0 else [(0, e), (t1, 0)])
    return L

def hide(members, t):
    for p in members: appear(p, t, OFF, 0)

# ---------- people ----------
GRAY = mat("gray", (0.45, 0.45, 0.47))
dale = char("dale", mat("daleS", (0.1, 0.25, 0.6)), mat("daleP", (0.35, 0.3, 0.2))); face(dale, "dale"); hair(dale, "dale", GRAY)
CAP = mat("cap", (0.55, 0.05, 0.05))
box("dale_cap", (0, -0.06, 0.76), (0.76, 0.8, 0.2), CAP, dale["head"])
cap = box("lostcap", (0, 0, -50), (0.76, 0.8, 0.2), CAP)
kim = char("kim", mat("kimS", (0.45, 0.12, 0.5)), mat("kimP", (0.08, 0.08, 0.12))); face(kim, "kim"); hair(kim, "kim", mat("dark", (0.03, 0.02, 0.02)), bun=True)
box("kim_coat", (0, 0, 0.8), (1.1, 0.6, 0.7), mat("kimS", (0.45, 0.12, 0.5)), kim["root"])
gus = char("gus", mat("gusS", (0.12, 0.35, 0.14)), mat("gusP", (0.25, 0.18, 0.1))); face(gus, "gus", mouth=False)
box("gus_beard", (0, -0.35, 0.18), (0.6, 0.06, 0.32), mat("white", (0.9, 0.9, 0.9)), gus["head"])
box("gus_hat", (0, 0, 0.78), (0.76, 0.72, 0.3), mat("orangehat", (0.85, 0.35, 0.02)), gus["head"])
plug = box("gus_plug", (0, -0.15, -1.2), (0.2, 0.3, 0.22), mat("plugm", (0.85, 0.85, 0.8)), gus["armR"])
cord = box("gus_cord", (0, 0.6, -1.25), (0.05, 1.3, 0.05), WIRE, gus["armR"])
PALE = mat("pale", (0.7, 0.7, 0.68), rough=0.9)
thing = char("thing", mat("tcoat", (0.02, 0.02, 0.025)), mat("tcoat", (0.02, 0.02, 0.025)), head=PALE)
thing["root"].scale = (1.15, 1.15, 1.35)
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
eyes(0, True)
PEOPLE = [dale, kim, gus, thing, milo]
for p in PEOPLE: appear(p, 0.0, OFF, 0)
def mouth_talk(name, t0, t1):
    m = bpy.data.objects[name + "_mouth"]; t = t0; k = 0
    while t < t1:
        m.scale = (1, 1, 1.0 if k % 2 else 3.5); m.keyframe_insert("scale", frame=F(t)); t += 0.13; k += 1
    m.scale = (1, 1, 1); m.keyframe_insert("scale", frame=F(t1))

HX = {"read": -24, "dale": -12, "you": 0, "kim": 12, "gus": 24, "milo": 36}
for x in NX:
    door_open(HOUSES[f"hN{x}"]["door"], 0, False, 0.01)

# A 0-3.9 READ ME, pale thing in the open doorway
sig("sRead", 0, True); sig("sRead", 3.9, False)
door_open(HOUSES["hN-24"]["door"], 0.0, True, 0.02, ang=95)
appear(thing, 0.0, (-24 + 1.6, 4.55, 0), 0)
thing["root"].scale = (1.0, 1.0, 1.05); thing["root"].keyframe_insert("scale", frame=1)
pose(thing, "head", 0, 0, 0, 0); pose(thing, "head", 1.4, 0, 0, 0); pose(thing, "head", 1.55, 8, 0, 18); pose(thing, "head", 3.0, 8, 0, 18)
hide([thing], 3.9)
fill(0, 3.9, (-24 + 1.6, 3.0, 2.6), 25)
# B1 3.9-7.15 Dale reads HELLO
sig("sHello", 3.9, True); sig("sHello", 7.15, False)
appear(dale, 3.9, (-12 + 1.9, 1.4, 0), math.pi + 0.35)
pose(dale, "head", 3.9, 0); pose(dale, "head", 5.5, -12, 0, 0)
mouth_talk("dale", 5.75, 6.85)
fill(3.9, 7.15, (-12 + 2.4, 3.2, 3.0), 45, (1, 0.8, 0.6))
hide([dale], 7.15)
# B2 7.15-10.14 THANKS, Dale gone, cap in the snow, door open
sig("sThanks", 7.15, True); sig("sThanks", 10.14, False)
key(cap, "location", F(7.15) - 1, (0, 0, -50)); key(cap, "location", F(7.15), (-12.2, 1.4, 0.1)); key(cap, "location", F(10.14), (0, 0, -50))
cap.rotation_euler = (0, 0, 0.5)
door_open(HOUSES["hN-12"]["door"], 7.1, True, 0.02, ang=80); door_open(HOUSES["hN-12"]["door"], 10.14, False, 0.02, ang=80)
flicker("sThanks", 9.0, 9.35)
# C1 10.14-12.46 Kim, LOOK UP ; C2 12.46-13.67 she looks up: thing on the roof
sig("sLook", 10.14, True); sig("sLook", 13.67, False)
appear(kim, 10.14, (12 - 0.4, 1.6, 0), math.pi)
pose(kim, "head", 10.14, 0); pose(kim, "head", 12.3, 0); pose(kim, "head", 12.6, -38, 0, 0)
fill(10.14, 13.67, (12 + 1.5, 0.2, 2.8), 40)
appear(thing, 12.46, (12 - 1.0, 5.3, 4.72), 0)
thing["root"].rotation_euler.x = math.radians(28); thing["root"].keyframe_insert("rotation_euler", frame=F(12.46))
for k in ("armL", "armR"): pose(thing, k, 12.46, -35)
pose(thing, "head", 12.46, -10, 0, 0); pose(thing, "head", 12.62, -25, 0, -22)
fill(12.46, 13.67, (12 - 1.0, 2.0, 5.5), 90, (0.8, 0.85, 1))
hide([kim, thing], 13.67)
key(thing["root"], "rotation_euler", F(13.67), (0, 0, 0))
# D1 13.67-15.82 Gus unplugs; D2 15.82-18.09 lights spell GUS anyway
appear(gus, 13.67, (24.5, 3.1, 0), 0)
pose(gus, "armR", 13.67, -50, 0, 10); pose(gus, "armR", 14.5, -50, 0, 10); pose(gus, "armR", 14.75, -85, 0, 25)
vis(EAVE[24], 0, True); vis(EAVE[24], 14.7, False); vis(EAVE[24], 18.09, True)
fill(13.67, 18.09, (24.5, 0.5, 3.0), 45)
sig("sGus", 16.45, True, e=220); sig("sGus", 18.09, False)
pose(gus, "head", 15.82, 0); pose(gus, "head", 16.45, 0); pose(gus, "head", 16.6, 6, 0, 18)
pose(gus, "armR", 16.45, -85, 0, 25); pose(gus, "armR", 16.6, -20, 0, 5)
hide([gus], 18.09)
# E1 18.09-21.09 Milo reads LEAVE out loud ; E2 21.09-24.98 lights flicker, then SORRY MILO
sig("sLeave", 18.09, True)
appear(milo, 18.09, (36 + 1.6, 1.4, 0), math.pi + 0.3)
pose(milo, "head", 18.09, 0); pose(milo, "head", 19.9, 0); pose(milo, "head", 20.1, -8, 0, 0)
eyes(20.15, True, 16); eyes(20.6, True, 9)
flicker("sLeave", 21.09, 22.5, rate=0.09, end_on=False)
vis(EAVE[36], 0, True); vis(EAVE[36], 21.5, False); vis(EAVE[36], 22.95, True)
sig("sSorry", 22.95, True, e=150); sig("sSorry", 24.98, False)
key(milo["root"], "location", F(22.95), (36 + 2.9, 0.9, 0)); key(milo["root"], "rotation_euler", F(22.95), (0, 0, math.pi + 0.3)); key(milo["root"], "rotation_euler", F(23.4), (0, 0, math.pi + 0.3)); key(milo["root"], "rotation_euler", F(23.9), (0, 0, 0.15))
key(milo["root"], "rotation_euler", F(24.98), (0, 0, 0.15))
fill(18.09, 24.98, (36 + 2.0, -0.5, 3.0), 50)
hide([milo], 24.98)
# F1 24.98-27.73 your house: BEHIND YOU flickers on ; F2 27.73-DUR reverse: Milo right behind you
flicker("sBehind", 25.35, 26.3, rate=0.12, end_on=True)
sig("sBehind", DUR + 1, True)
appear(milo, 27.73, (0.15, -0.6, 0), math.pi)
for k in ("armL", "armR"): pose(milo, k, 27.73, 0)
eyes(24.98, False); eyes(29.05, True, 14); eyes(29.6, True, 6)
pose(milo, "head", 27.73, 0); pose(milo, "head", 28.95, 0); pose(milo, "head", 29.1, 6, 0, -16)
fill(27.73, DUR + 1, (0.2, 2.5, 2.6), 35, (1, 0.8, 0.7))

def fcs_of(act):
    try: return list(act.fcurves)
    except AttributeError: return [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
for act in bpy.data.actions:
    for fc in fcs_of(act):
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"

# ---------- cameras ----------
def cam(name, keys, lens=28):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 600
    o = bpy.data.objects.new(name, cd); S.collection.objects.link(o)
    for t, loc, tgt in keys:
        o.location = loc
        o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", frame=F(t))
    return o

RD, DL, KM, GS, ML = -24, -12, 12, 24, 36
SHOTS = {
    "A1": (0.0, 1.9, [(0, (RD + 0.9, -1.2, 2.1), (RD + 0.4, 5, 3.0)), (1.9, (RD + 0.8, 0.2, 2.2), (RD + 0.5, 5, 3.0))], 22),
    "A2": (1.9, 3.9, [(1.9, (RD - 7.5, -6.0, 3.4), (RD, 5, 2.8)), (3.9, (RD - 5.5, -4.6, 3.0), (RD, 5, 2.9))], 24),
    "B1": (3.9, 5.5, [(3.9, (DL + 3.6, -3.0, 3.3), (DL - 0.3, 5, 3.2)), (5.5, (DL + 3.2, -2.2, 3.2), (DL - 0.3, 5, 3.25))], 22),
    "B2": (5.5, 7.15, [(5.5, (DL + 1.9 - 0.9, 4.0, 2.75), (DL + 1.9, 1.4, 2.45)), (7.15, (DL + 1.9 - 0.75, 3.6, 2.65), (DL + 1.9, 1.4, 2.45))], 26),
    "B3": (7.15, 10.14, [(7.15, (DL - 2.0, -6.5, 3.6), (DL, 4, 2.4)), (10.14, (DL - 1.2, -4.4, 3.0), (DL, 4, 2.2))], 24),
    "C1": (10.14, 12.46, [(10.14, (KM + 3.4, -2.8, 2.9), (KM - 0.8, 5, 3.2)), (12.46, (KM + 2.9, -2.0, 2.85), (KM - 0.8, 5, 3.3))], 22),
    "C2": (12.46, 13.67, [(12.46, (KM + 1.4, -0.6, 1.5), (KM - 1.0, 5.2, 5.6)), (13.67, (KM + 1.3, -0.1, 1.6), (KM - 1.0, 5.2, 5.7))], 22),
    "D1": (13.67, 15.82, [(13.67, (GS + 2.2, -0.6, 2.4), (GS + 0.4, 3.2, 2.2)), (15.82, (GS + 1.8, -0.1, 2.35), (GS + 0.4, 3.2, 2.2))], 26),
    "D2": (15.82, 18.09, [(15.82, (GS + 0.5, -3.6, 2.9), (GS + 0.2, 5, 3.3)), (18.09, (GS + 0.5, -2.7, 2.9), (GS + 0.2, 5, 3.35))], 22),
    "E1": (18.09, 21.09, [(18.09, (ML - 3.6, -2.6, 2.2), (ML + 0.6, 3.4, 3.1)), (21.09, (ML - 3.0, -1.9, 2.2), (ML + 0.6, 3.4, 3.15))], 22),
    "E2": (21.09, 22.95, [(21.09, (ML + 3.4, -2.4, 3.0), (ML - 0.2, 5, 3.3)), (22.95, (ML + 3.1, -1.7, 3.0), (ML - 0.2, 5, 3.3))], 22),
    "E3": (22.95, 24.98, [(22.95, (ML + 1.4, -4.6, 2.7), (ML + 1.1, 4, 3.0)), (24.98, (ML + 1.35, -3.7, 2.65), (ML + 1.1, 4, 2.95))], 20),
    "F1": (24.98, 27.73, [(24.98, (0.3, -4.6, 2.2), (0, 5, 3.1)), (27.73, (0.25, -3.0, 2.2), (0, 5, 3.15))], 22),
    "F2": (27.73, DUR, [(27.73, (0.2, 3.3, 2.4), (0.15, -6, 1.9)), (29.0, (0.2, 2.8, 2.4), (0.15, -6, 2.0)), (DUR, (0.2, 2.4, 2.4), (0.15, -6, 2.1))], 26),
}
