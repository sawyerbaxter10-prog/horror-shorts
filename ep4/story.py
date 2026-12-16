def setE(o, pairs, attr="energy"):
    for t, e in pairs:
        setattr(o, attr, e); o.keyframe_insert(attr, frame=F(t))
# ================= EPISODE: CAROLERS =================
C["pale"] = mat("pale", (0.62, 0.62, 0.6), rough=0.9)
C["coat"] = mat("ccoat", (0.03, 0.03, 0.04))
C["scarf"] = mat("scarf", (0.45, 0.02, 0.03))
C["scarf2"] = mat("scarf2", (0.03, 0.2, 0.08))
C["book"] = mat("book", (0.75, 0.7, 0.6))
C["wax"] = mat("wax", (0.9, 0.85, 0.7))
C["flame"] = mat("flame", (1, 0.6, 0.2), emit=60)
C["brick"] = mat("brick", (0.25, 0.08, 0.05))
C["soot"] = mat("soot", (0.01, 0.01, 0.01))
C["slat"] = mat("slat", (0.7, 0.68, 0.62))
MOUTHS = []; CANDLES = []
def caroler(name, scarf, hat="top", scale=1.0, head=None, hairm=None):
    p = char(name, C["coat"], C["coat"], head=head or C["pale"])
    p["root"].scale = (scale,) * 3
    box(name + "_skirt", (0, 0, 0.7), (1.12, 0.62, 0.85), C["coat"], p["root"])
    box(name + "_scarf", (0, -0.02, 1.98), (1.06, 0.58, 0.18), scarf, p["root"])
    box(name + "_scarft", (0.25, -0.3, 1.6), (0.22, 0.06, 0.6), scarf, p["root"])
    for sx in (-0.15, 0.15):
        box(f"{name}_eye{sx}", (sx, -0.335, 0.45), (0.09, 0.03, 0.09), C["black"], p["head"])
    m = box(name + "_mouth", (0, -0.34, 0.2), (0.16, 0.03, 0.2), C["black"], p["head"]); MOUTHS.append((m, name))
    if hairm: hair(p, name, hairm)
    elif hat == "top":
        box(name + "_brim", (0, 0, 0.72), (0.95, 0.9, 0.06), C["black"], p["head"])
        box(name + "_tophat", (0, 0, 1.0), (0.62, 0.6, 0.55), C["black"], p["head"])
    else:
        box(name + "_bonnet", (0, 0.06, 0.62), (0.82, 0.74, 0.5), scarf, p["head"])
    # arms forward holding candle (R) and book (L)
    cd = box(name + "_candle", (0, -0.12, -1.25), (0.14, 0.14, 0.4), C["wax"], p["armR"])
    fl = box(name + "_flame", (0, -0.12, -1.0), (0.08, 0.08, 0.14), C["flame"], p["armR"])
    L = bpy.data.lights.new(name + "_cl", "POINT"); L.energy = 14; L.color = (1, 0.6, 0.25); L.shadow_soft_size = 0.2; L.use_shadow = False; L.volume_factor = 0
    lo = bpy.data.objects.new(name + "_cl", L); S.collection.objects.link(lo); lo.parent = p["armR"]; lo.location = (0, -0.3, -0.85)
    CANDLES.append(L)
    box(name + "_book", (0, -0.15, -1.15), (0.5, 0.1, 0.38), C["book"], p["armL"])
    for k, a in (("armR", -62), ("armL", -55)): pose(p, k, 0, a)
    return p

CR = [caroler("cA", C["scarf"], "top", 1.08), caroler("cB", C["scarf2"], "bonnet", 0.94),
      caroler("cC", C["scarf"], "bonnet", 1.0), caroler("cD", C["scarf2"], "top", 0.98)]
GRAY = mat("gray", (0.3, 0.3, 0.32))
haleC = caroler("haleC", C["scarf"], scale=1.0, hairm=GRAY)

def mouths(t, on, who=None):
    objs = [m for m, n in MOUTHS if (who is None or n in who)]
    vis(objs, t, on)
def sing(t0, t1, who=None):
    for m, n in MOUTHS:
        if who and n not in who: continue
        t = t0; ph = hash(n) % 5 * 0.05; k = 0
        while t < t1:
            m.scale = (1, 1, 1.0 if k % 2 == 0 else 0.45); m.keyframe_insert("scale", frame=F(t)); t += 0.28 + ph; k += 1
def arc(t, cx, cy, rz, members, spread=1.25, prev=None):
    n = len(members)
    fx, fy = -math.sin(rz) * -1, -math.cos(rz)  # facing vector of rz: (sin rz, -cos rz)
    fx, fy = math.sin(rz), -math.cos(rz)
    px, py = -fy, fx
    for i, p in enumerate(members):
        o = (i - (n - 1) / 2) * spread; back = -abs(o) * 0.35
        loc = (cx + px * o + fx * back, cy + py * o + fy * back, 0)
        appear(p, t, loc, rz + random.uniform(-0.12, 0.12))
def hide(members, t):
    for p in members: appear(p, t, OFF, 0)
def heads(members, t, rx=0, rz=0, jitter=0):
    for p in members: pose(p, "head", t, rx + random.uniform(-jitter, jitter), random.uniform(-jitter, jitter), rz)

# people
hale = char("hale", mat("haleS", (0.08, 0.18, 0.45)), mat("haleP", (0.35, 0.3, 0.2))); face(hale, "hale"); hair(hale, "hale", GRAY)
ortiz = char("ortiz", mat("orS", (0.35, 0.08, 0.38)), mat("orP", (0.06, 0.06, 0.1))); face(ortiz, "ortiz"); hair(ortiz, "ortiz", mat("dark", (0.03, 0.02, 0.02)), bun=True)
box("ortiz_robe", (0, 0, 0.75), (1.1, 0.6, 0.6), mat("robe", (0.55, 0.5, 0.6)), ortiz["root"])
ray = char("ray", mat("rayS", (0.12, 0.25, 0.12)), mat("rayP", (0.2, 0.15, 0.1))); face(ray, "ray", mouth=False)
box("ray_beard", (0, -0.35, 0.18), (0.6, 0.06, 0.32), mat("white", (0.85, 0.85, 0.85)), ray["head"])
box("ray_hat", (0, 0, 0.78), (0.76, 0.72, 0.3), mat("orangehat", (0.8, 0.3, 0.02)), ray["head"])
# Milo (recurring): yellow raincoat, red beanie, black face, glowing eyes
MS = mat("miloS", (0.85, 0.65, 0.02), rough=0.25)
milo = char("milo", MS, mat("miloP", (0.04, 0.04, 0.05)), head=C["black"])
face(milo, "milo", eye=C["eye"], mouth=False)
box("milo_beanie", (0, 0, 0.78), (0.76, 0.72, 0.3), mat("red", (0.6, 0.02, 0.02)), milo["head"])
box("milo_hood", (0, 0.32, 0.35), (0.86, 0.3, 0.8), MS, milo["head"])
box("milo_coat", (0, 0, 0.8), (1.12, 0.62, 0.75), MS, milo["root"])
meyes = [o for o in bpy.data.objects if o.name.startswith("milo_eye")]
mL = bpy.data.lights.new("miloEyeL", "POINT"); mL.energy = 0; mL.volume_factor = 0; mL.color = (1, 0.95, 0.8); mL.shadow_soft_size = 0.05; mL.use_shadow = False
mlo = bpy.data.objects.new("miloEyeL", mL); S.collection.objects.link(mlo); mlo.parent = milo["head"]; mlo.location = (0, -0.6, 0.42)
def eyes(t, on):
    vis(meyes, t, on); mL.energy = 9 if on else 0; mL.keyframe_insert("energy", frame=F(t))
eyes(0, False)
for p in CR + [haleC, hale, ortiz, ray, milo]: appear(p, 0.0, OFF, 0)

# Ortiz house own window materials
for wn in ("hN0_w1", "hN0_w2"):
    o = bpy.data.objects[wn]; mm = mat("ow_" + wn, (1, 0.45, 0.12), emit=1.3, ecol=(1, 0.42, 0.1)); o.data.materials[0] = mm
for wn in ("hN-24_w1", "hN36_w1", "hN12_w1"):
    bpy.data.objects[wn].data.materials[0] = C["win"]
mouths(0, True); sing(0, 6.9); sing(7.41, 12.35); sing(12.35, 15.11, ["cExtra"]); sing(20.46, 32.5)
mouths(0, False, ["haleC"])

# A1 0-2.2 carolers walk down the street
for i, p in enumerate(CR):
    walk(p, 0, 2.2, (-16 - i * 1.6, -1.2 + (i % 2) * 0.9, 0), (-12.5 - i * 1.6, -1.2 + (i % 2) * 0.9, 0), math.pi / 2, step=0.4)
    appear(p, 0.0, (-16 - i * 1.6, -1.2 + (i % 2) * 0.9, 0), math.pi / 2)
# A2 2.2-4.66 at Hale's door; B1 Hale opens 4.66-7.41
HD = -22.4
arc(2.2, HD, 2.0, math.pi, CR)
for p in CR:
    for k in ("legL", "legR"): pose(p, k, 2.2, 0)
    for k, a in (("armR", -62), ("armL", -55)): pose(p, k, 2.2, a)
heads(CR, 2.2, rx=-8, jitter=6)
door_open(HOUSES["hN-24"]["door"], 0, False, 0.01)
door_open(HOUSES["hN-24"]["door"], 5.2, True, 0.7, ang=100)
appear(hale, 5.3, (HD, 4.55, 0), math.pi * 0)
pose(hale, "armL", 5.2, 0); pose(hale, "armL", 5.5, -40, 0, 20); pose(hale, "armL", 6.4, -20)
mouths(6.9, False); heads(CR, 6.8, rx=-8, jitter=6); heads(CR, 6.95, rx=4, rz=0)
for i, p in enumerate(CR): pose(p, "head", 6.95, 6, 14 if i % 2 else -14, 0)
hide([hale], 7.41)
# B2 7.41-9.98 next night: one more caroler (Hale) at another door, facing camera
mouths(7.41, True); mouths(7.41, False, ["haleC"])
B2 = [CR[0], CR[1], haleC, CR[2], CR[3]]
arc(7.41, 13.6, 0.3, math.pi, B2, spread=1.15)
heads(B2, 7.41, rx=-6, jitter=5); pose(haleC, "head", 7.41, 0); pose(haleC, "head", 8.85, 0); pose(haleC, "head", 9.0, 8, 22, 0)
# C1 9.98-12.35 Ortiz house, lights go off one by one
hide([haleC], 9.98)
arc(9.98, 1.6, 1.9, math.pi, CR); heads(CR, 9.98, rx=-10, jitter=6)
for wn, tt in (("hN0_w2", 10.55), ("hN0_w1", 11.05)):
    es = bpy.data.objects[wn].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    es.default_value = 1.3; es.keyframe_insert("default_value", frame=F(tt) - 1); es.default_value = 0; es.keyframe_insert("default_value", frame=F(tt))
pl = HOUSES["hN0"]["light"]; setE(pl, [(0, 35), (11.5, 35), (11.55, 0)])
lb = bpy.data.objects["hN0_plb"]; vis([lb], 11.55, False); vis([lb], 12.35, True)
hide(CR, 12.35)

# ---------- interior room (RX) ----------
RX = 400
iw = mat("inwall", (0.2, 0.17, 0.15)); fl2 = mat("floor2", (0.14, 0.08, 0.04), rough=0.5)
for n, loc, sz in [("r_wt", (RX, 5, 3.4), (12, 0.2, 1.6)), ("r_wb", (RX, 5, 0.55), (12, 0.2, 1.1)),
                   ("r_wl", (RX - 3.8, 5, 2), (5.6, 0.2, 4)), ("r_wr", (RX + 3.8, 5, 2), (5.6, 0.2, 4))]:
    box(n, loc, sz, iw)
box("r_floor", (RX, 0, 0), (12, 14, 0.1), fl2); box("r_ceil", (RX, 0, 4.2), (12, 14, 0.2), iw)
box("r_wsl", (RX - 3, 0, 2), (0.2, 14, 4), iw); box("r_wsr", (RX + 4.5, 0, 2), (0.2, 14, 4), iw)
box("r_wback", (RX, -3.5, 2), (12, 0.2, 4), iw)
box("r_sill", (RX, 4.75, 1.12), (2.2, 0.5, 0.08), mat("wframe", (0.6, 0.6, 0.62)))
box("r_ground", (RX, 30, -0.1), (60, 50, 0.2), C["snow"])
for i in range(-2, 3): tree(f"r_tr{i}", RX + i * 9 + 3, 26, 1.0)
house("r_hx", RX + 14, 30, 1, 2, lit=True); house("r_hy", RX - 14, 30, 1, 4, lit=False)
streetlight("r_sl", RX + 6, 18, 1)
inl = bpy.data.lights.new("r_amb", "POINT"); inl.energy = 25; inl.color = (0.5, 0.6, 1); inl.use_shadow = False
ilo = bpy.data.objects.new("r_amb", inl); S.collection.objects.link(ilo); ilo.location = (RX + 0.5, 1.0, 3.5)
# fireplace on left wall
for n, loc, sz, m in [("fp_back", (RX - 2.85, 1.5, 1.0), (0.1, 2.4, 2.0), C["soot"]), ("fp_l", (RX - 2.6, 0.55, 0.6), (0.6, 0.5, 1.2), C["brick"]),
                      ("fp_r", (RX - 2.6, 2.45, 0.6), (0.6, 0.5, 1.2), C["brick"]), ("fp_top", (RX - 2.6, 1.5, 1.7), (0.6, 2.4, 1.0), C["brick"]),
                      ("fp_mantel", (RX - 2.4, 1.5, 2.25), (0.9, 2.8, 0.12), C["wood"]), ("fp_ash", (RX - 2.6, 1.5, 0.06), (0.5, 1.4, 0.08), C["soot"])]:
    box(n, loc, sz, m)
for i, sx in enumerate((-0.8, 0, 0.8)):  # stockings
    box(f"fp_st{i}", (RX - 1.98, 1.5 + sx, 1.95), (0.06, 0.25, 0.45), C["scarf"] if i != 1 else C["scarf2"])
ch_head = empty("chH", (RX - 2.6, 1.5, 2.6))
box("chH_h", (0, 0, 0), (0.62, 0.62, 0.62), C["pale"], ch_head)
for sx in (-0.14, 0.14): box(f"chH_e{sx}", (0.315, sx, 0.08), (0.03, 0.09, 0.09), C["black"], ch_head)
chm = box("chH_m", (0.315, 0, -0.12), (0.03, 0.15, 0.2), C["black"], ch_head); MOUTHS.append((chm, "cExtra"))
box("chH_hat", (0, 0, 0.45), (0.56, 0.56, 0.4), C["black"], ch_head)
box("chH_c", (0.12, 0.25, -0.5), (0.12, 0.12, 0.35), C["wax"], ch_head); box("chH_f", (0.12, 0.25, -0.27), (0.07, 0.07, 0.12), C["flame"], ch_head)
fpl = bpy.data.lights.new("fpL", "POINT"); fpl.energy = 0; fpl.color = (1, 0.55, 0.2); fpl.use_shadow = False
fpo = bpy.data.objects.new("fpL", fpl); S.collection.objects.link(fpo); fpo.location = (RX - 2.2, 1.5, 0.6)
key(ch_head, "location", F(12.35), (RX - 2.6, 1.5, 2.6)); key(ch_head, "location", F(13.2), (RX - 2.6, 1.5, 2.6)); key(ch_head, "location", F(13.6), (RX - 2.6, 1.5, 0.85))
key(ch_head, "location", F(15.1), (RX - 2.6, 1.5, 0.8))
setE(fpl, [(0, 0), (13.15, 0), (13.3, 40), (15.1, 30)])
# C2 Ortiz watches fireplace
appear(ortiz, 12.35, (RX + 0.4, 2.9, 0.05), -math.pi / 2)
pose(ortiz, "head", 12.35, 0); pose(ortiz, "head", 13.3, 0); pose(ortiz, "head", 13.45, 10, 0, 0)
pose(ortiz, "armL", 13.3, 0); pose(ortiz, "armL", 13.5, -60, 0, -20); pose(ortiz, "armR", 13.3, 0); pose(ortiz, "armR", 13.5, -60, 0, 20)
move(ortiz, 13.4, 14.2, (RX + 0.4, 2.9, 0.05), (RX + 1.0, 3.1, 0.05), -math.pi / 2)
hide([ortiz], 15.11)
# blinds
SL = []
for i in range(12):
    s = box(f"bl{i}", (RX, 4.82, 1.18 + i * 0.12), (2.3, 0.1, 0.035), C["slat"]); s.rotation_euler.x = math.radians(78); SL.append(s)
vis(SL, 0, False); vis(SL, 15.11, True); vis(SL, 20.46, False)
for i in (5, 6):
    s = SL[i]; z0 = s.location.z
    key(s, "location", F(15.8), (RX, 4.82, z0)); key(s, "location", F(16.1), (RX, 4.78, z0 - 0.09 * (i - 4)))
# D1 15.11-17.27 Ray peeks; carolers outside facing window
appear(ray, 15.11, (RX - 0.55, 3.85, 0.05), math.pi)
pose(ray, "armR", 15.11, 0); pose(ray, "armR", 15.7, -125, 0, 10); pose(ray, "head", 15.11, 0); pose(ray, "head", 16.1, 6)
hide([ray], 17.27)
arc(15.11, RX, 8.0, 0, CR, spread=1.3); heads(CR, 15.11, rx=6, jitter=3)
mouths(15.11, False)
# D2 17.27-20.46 close faces, no mouths, heads tilt together
heads(CR, 17.27, rx=4, jitter=2); heads(CR, 19.2, rx=4, jitter=2)
for p in CR: pose(p, "head", 19.45, 4, 0, 0); pose(p, "head", 19.55, 6, -24, 0)
for L in CANDLES: setE(L, [(0, 14), (15.0, 14), (15.11, 30), (17.27, 14), (18.1, 14), (18.15, 45), (18.5, 14)])
# E1 20.46-23.83 Milo opens his door
MD = 37.6
arc(20.46, MD, 1.6, math.pi, CR); heads(CR, 20.46, rx=-8, jitter=5); mouths(20.46, True)
door_open(HOUSES["hN36"]["door"], 0, False, 0.01); door_open(HOUSES["hN36"]["door"], 21.1, True, 0.5, ang=100)
appear(milo, 21.15, (MD, 4.75, 0), 0)
walk(milo, 21.6, 22.6, (MD, 4.75, 0), (MD, 3.45, 0), 0, step=0.33)
# E2 23.83-27.44 Milo conducts
arc(23.83, MD, 0.6, math.pi, CR, spread=1.1)
for t, r, l in [(23.9, -40, -40), (24.3, -150, -150), (24.7, -120, -165), (25.1, -165, -120), (25.5, -120, -165), (25.9, -170, -170), (27.4, -170, -170)]:
    pose(milo, "armR", t, r, 0, 15); pose(milo, "armL", t, l, 0, -15)
pose(milo, "head", 23.83, 0); pose(milo, "head", 25.8, 0); pose(milo, "head", 25.95, 12, 0, 0)
eyes(25.95, True)
heads(CR, 23.83, rx=-12, jitter=4); heads(CR, 25.9, rx=-12, jitter=4); heads(CR, 26.0, rx=-20)
hide(CR + [milo], 27.44)
# F1 27.44-29.65 through your window: they walk up the yard, Milo leading
FPL = [(RX - 2.2, 21.5), (RX - 0.8, 22.2), (RX + 0.8, 22.0), (RX + 2.2, 21.4)]
for p, (x, y) in zip(CR, FPL):
    appear(p, 27.44, (x, y, 0), 0); walk(p, 27.44, 29.6, (x, y, 0), (x * 0.4 + RX * 0.6, y - 10.5, 0), 0, step=0.42)
appear(milo, 27.44, (RX, 19.5, 0), 0); walk(milo, 27.44, 29.6, (RX, 19.5, 0), (RX, 9.5, 0), 0, step=0.4)
for k in ("armL", "armR"): pose(milo, k, 27.44, 0)
# F2 29.65-32.9 at your window
arc(29.65, RX, 8.0, 0, CR, spread=1.25); heads(CR, 29.65, rx=4, jitter=3)
for p in CR:
    for k in ("legL", "legR"): pose(p, k, 29.65, 0)
    for k, a in (("armR", -62), ("armL", -55)): pose(p, k, 29.65, a)
appear(milo, 29.65, (RX, 5.9, 0), 0); stand(milo, 29.65) if 'stand' in dir() else None
for k in ("armL", "armR", "legL", "legR"): pose(milo, k, 29.65, 0)
pose(milo, "head", 29.65, 0); pose(milo, "head", 31.6, 0); pose(milo, "head", 31.72, 8, 0, 14)
eyes(27.44, False); eyes(31.7, True)
for m, n in MOUTHS:
    if n.startswith("c") and n != "cExtra":
        key(m, "scale", F(31.6), (1, 1, 0.5)); key(m, "scale", F(31.72), (1.3, 1, 1.6))
for L in CANDLES: setE(L, [(31.65, 14), (31.72, 60), (32.9, 40)])

for ch in CR + [haleC, hale, ortiz, ray, milo]:
    ad = ch["root"].animation_data
    if ad and ad.action:
        try: fcs = ad.action.fcurves
        except AttributeError: fcs = [fc for l in ad.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
        for fc in fcs:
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

SHOTS = {
    "A1": (0.0, 2.2, [(0, (-2, -12, 7.5), (-16, 0, 1.5)), (2.2, (-4, -10.5, 6.5), (-15, 0, 1.5))], 22),
    "A2": (2.2, 4.66, [(2.2, (HD + 2.5, -4.5, 1.6), (HD, 4, 2.2)), (4.66, (HD + 1.9, -3.2, 1.7), (HD, 4, 2.2))], 24),
    "B1": (4.66, 7.41, [(4.66, (HD + 4.2, 4.2, 2.6), (HD - 1.2, 3.5, 1.7)), (7.41, (HD + 3.6, 4.1, 2.5), (HD - 1.2, 3.5, 1.8))], 24),
    "B2": (7.41, 9.98, [(7.41, (13.6, 4.5, 2.5), (13.6, 0.5, 2.0)), (9.98, (13.6, 3.9, 2.45), (13.6, 0.8, 2.25))], 26),
    "C1": (9.98, 12.35, [(9.98, (-4.5, -7.5, 3.2), (0.6, 4.5, 2.4)), (12.35, (-3.6, -6.4, 3.0), (0.6, 4.5, 2.5))], 24),
    "C2": (12.35, 15.11, [(12.35, (RX + 2.6, -1.6, 1.9), (RX - 2.6, 1.5, 0.9)), (15.11, (RX + 1.7, -0.6, 1.5), (RX - 2.6, 1.5, 0.8))], 24),
    "D1": (15.11, 17.27, [(15.11, (RX + 1.9, 0.2, 2.3), (RX - 0.1, 10, 2.0)), (17.27, (RX + 1.6, 0.8, 2.25), (RX - 0.1, 10, 2.05))], 26),
    "D2": (17.27, 20.46, [(17.27, (RX + 0.4, 5.0, 2.45), (RX, 8.0, 2.35)), (20.46, (RX + 0.3, 5.6, 2.42), (RX, 8.0, 2.35))], 28),
    "E1": (20.46, 23.83, [(20.46, (MD + 4.4, 0.2, 2.3), (MD - 0.6, 4.0, 1.8)), (23.83, (MD + 3.8, 0.6, 2.25), (MD - 0.6, 4.0, 1.9))], 24),
    "E2": (23.83, 27.44, [(23.83, (MD + 3.4, 1.0, 2.5), (MD - 0.3, 3.3, 2.5)), (27.44, (MD + 2.8, 1.5, 2.5), (MD - 0.3, 3.3, 2.6))], 24),
    "F1": (27.44, 29.65, [(27.44, (RX + 0.4, 2.7, 1.9), (RX, 14, 1.5)), (29.65, (RX + 0.3, 3.1, 1.9), (RX, 12, 1.6))], 24),
    "F2": (29.65, 32.9, [(29.65, (RX + 0.1, 2.2, 2.0), (RX, 8, 2.2)), (32.9, (RX + 0.05, 3.5, 2.15), (RX, 8, 2.35))], 26),
}
