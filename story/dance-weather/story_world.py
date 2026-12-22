# ---------- palette ----------
ORNG = mat("leoS", (1.0, 0.42, 0.05)); GRNP = mat("leoP", (0.1, 0.55, 0.3)); BLOND = mat("blond", (1.0, 0.8, 0.25))
RED = mat("red", (0.9, 0.08, 0.1)); WHT = mat("wht", (0.97, 0.97, 0.95)); BLK = mat("blkc", (0.04, 0.04, 0.05))
YEL = mat("yel", (1.0, 0.85, 0.1)); NAVY = mat("navy", (0.12, 0.1, 0.35)); PLUM = mat("plum", (0.42, 0.12, 0.5))
GRAYH = mat("grayh", (0.86, 0.86, 0.9)); PALE = mat("pale", (1.0, 0.86, 0.75)); SKIN2 = mat("skin2", (0.68, 0.45, 0.3)); SKIN3 = mat("skin3", (0.42, 0.26, 0.16))
BROWNH = mat("brownh", (0.35, 0.18, 0.06)); BLKH = mat("blkh", (0.05, 0.04, 0.03)); GINGER = mat("ginger", (0.95, 0.45, 0.1))
PUFFW = mat("puffW", (0.98, 0.99, 1.0), rough=0.3, emit=0.25, ecol=(0.9, 0.95, 1.0)); PINKC = mat("cheek", (1.0, 0.45, 0.6), emit=0.2)
PUFFB = mat("puffB", (0.35, 0.7, 1.0)); STORM = mat("storm", (0.32, 0.34, 0.42), rough=0.7); STORM2 = mat("storm2", (0.24, 0.25, 0.32), rough=0.7)
GOLD = mat("gold2", (1.0, 0.75, 0.12), rough=0.18, emit=0.2); DROP = mat("drop", (0.6, 0.85, 1.0), rough=0.05, emit=0.6)
CAKE = mat("cake", (0.85, 0.55, 0.22), rough=0.45); CAKE2 = mat("cake2", (0.62, 0.36, 0.12), rough=0.45); BUTTER = mat("butter", (1.0, 0.92, 0.45), emit=0.15)
MAILB = mat("mailB", (0.2, 0.35, 0.75)); SPK = mat("spark", (1, 0.9, 0.3), emit=8)

# ---------- cast ----------
leo = char("leo", ORNG, GRNP, C["skin"], shoe=RED); face(leo, "smile"); hair(leo, BLOND, "short")
for k, (x, rz) in enumerate([(-0.28, 25), (-0.1, 8), (0.1, -8), (0.28, -25)]):
    box(f"leo_spike{k}", (x, -0.05, 0.92), (0.2, 0.5, 0.32), BLOND, leo["head"], rot=(math.radians(-15), math.radians(rz), 0))
for sx in (-0.17, 0.17): box(f"leo_sg{sx}", (sx, -0.3, 0.8), (0.26, 0.06, 0.15), BLK, leo["head"])
box("leo_sgb", (0, -0.31, 0.83), (0.2, 0.05, 0.04), BLK, leo["head"])
for k, (x, z, r) in enumerate([(0.08, 1.75, -30), (-0.06, 1.5, 30), (0.08, 1.25, -30)]):
    box(f"leo_bolt{k}", (x, -0.27, z), (0.12, 0.04, 0.34), YEL, leo["body"], rot=(0, math.radians(r), 0))
box("leo_hood", (0, 0.3, 1.98), (0.9, 0.2, 0.28), ORNG, leo["body"])
for side in ("L", "R"): box(f"leo_cuff{side}", (0, 0, -0.85), (0.47, 0.51, 0.12), YEL, leo["arm" + side])

# Puff: a tiny cloud with a face and stubby blue arms (same face/talk/blink rig)
def puff_rig():
    root = empty("puff", OFF); body = empty("puff_body", (0, 0, 0), root); head = empty("puff_headp", (0, 0, 0), body)
    p = dict(root=root, body=body, head=head, name="puff", sc=1.0)
    ball("puff_main", (0, 0, 0.4), 0.55, PUFFW, head, sub=3, scale=(1.2, 0.66, 0.9))
    for k, (x, y, z, r) in enumerate([(-0.55, 0.05, 0.3, 0.36), (0.55, 0.05, 0.3, 0.36), (-0.25, 0.08, 0.82, 0.34), (0.22, 0.1, 0.86, 0.38), (0, 0.2, 0.55, 0.5), (-0.78, 0.1, 0.12, 0.24), (0.8, 0.1, 0.14, 0.24)]):
        ball(f"puff_b{k}", (x, y, z), r, PUFFW, head, sub=2)
    for sx in (-0.32, 0.32): ball(f"puff_ch{sx}", (sx, -0.3, 0.28), 0.09, PINKC, head, sub=2, scale=(1, 0.3, 0.7))
    for side, sx in (("L", -0.62), ("R", 0.62)):
        ap = empty(f"puff_arm{side}", (sx, -0.05, 0.25), body)
        cyl(f"puff_armm{side}", (0, 0, -0.16), 0.07, 0.32, PUFFB, ap, n=8); ball(f"puff_hand{side}", (0, 0, -0.34), 0.12, PUFFB, ap, sub=2)
        p["arm" + side] = ap; p["hand" + side] = empty(f"puff_hnd{side}", (0, 0, -0.36), ap)
    for side in ("L", "R"): p["leg" + side] = empty(f"puff_leg{side}", (0, 0, 0), body)
    return p
puff = puff_rig(); face(puff, "grin", big=1.35)

baron = char("baron", NAVY, BLK, PALE, shoe=BLK, scale=1.14); face(baron, "smug"); hair(baron, GRAYH)
cyl("baron_brim", (0, 0, 0.8), 0.56, 0.06, BLK, baron["head"], n=20); cyl("baron_hat", (0, 0, 1.22), 0.36, 0.8, BLK, baron["head"], n=20)
cyl("baron_band", (0, 0, 0.92), 0.37, 0.14, PLUM, baron["head"], n=20)
for sx, r in ((-0.15, 20), (0.15, -20)): box(f"baron_mus{sx}", (sx, -0.375, 0.29), (0.22, 0.04, 0.07), GRAYH, baron["head"], rot=(0, math.radians(r), 0))
for sx in (-0.27, 0.27): ball(f"baron_curl{sx}", (sx, -0.375, 0.35), 0.05, GRAYH, baron["head"], sub=1)
for dx, dz, ww, hh in ((0, 0.11, 0.24, 0.03), (0, -0.11, 0.24, 0.03), (-0.11, 0, 0.03, 0.22), (0.11, 0, 0.03, 0.22)):
    box(f"baron_mono{dx}{dz}", (0.16 + dx, -0.385, 0.44 + dz), (ww, 0.02, hh), C["gold"], baron["head"])
box("baron_coat", (0, 0.02, 1.0), (1.08, 0.58, 0.5), NAVY, baron["body"]); box("baron_vest", (0, -0.27, 1.55), (0.42, 0.04, 0.9), PLUM, baron["body"])
for z in (1.3, 1.55, 1.8): ball(f"baron_btn{z}", (0, -0.3, z), 0.05, C["gold"], baron["body"], sub=1)
box("baron_tie", (0, -0.29, 1.93), (0.3, 0.04, 0.14), RED, baron["body"])

mail = char("mail", MAILB, mat("mailP", (0.15, 0.2, 0.45)), SKIN2); face(mail, "smile"); hair(mail, BLKH)
box("mail_cap", (0, 0.0, 0.84), (0.8, 0.76, 0.16), MAILB, mail["head"]); box("mail_capb", (0, -0.5, 0.78), (0.6, 0.32, 0.05), BLK, mail["head"])
box("mail_bag", (0.55, -0.05, 1.2), (0.35, 0.6, 0.55), mat("bag", (0.55, 0.35, 0.15)), mail["body"]); box("mail_strap", (0, -0.27, 1.6), (0.12, 0.04, 1.0), mat("bag", (0.55, 0.35, 0.15)), mail["body"], rot=(0, math.radians(40), 0))
for k, x in enumerate((0.55,)): box(f"mail_env{k}", (x, -0.15, 1.5), (0.3, 0.02, 0.2), WHT, mail["body"])

CR_S = [(0.95, 0.25, 0.55), (0.98, 0.85, 0.2), (0.55, 0.3, 0.9), (0.2, 0.8, 0.5), (0.95, 0.5, 0.15), (0.3, 0.45, 0.95), (0.9, 0.2, 0.25), (0.2, 0.7, 0.95)]
HAIRS = [BROWNH, BLOND, BLKH, GINGER]; SKINS = [C["skin"], SKIN2, SKIN3, PALE]
crowd = []
for i, sc in enumerate(CR_S):
    kind = "gpa" if i in (1, 5) else ("kid" if i in (2, 4, 7) else "adult")
    if kind == "kid":
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat(f"crP{i}", (0.2, 0.25, 0.6)), SKINS[i % 4], shoe=mat(f"crS{i}", sc), scale=0.66, hs=1.2); face(q, "grin", big=1.2); hair(q, HAIRS[i % 4], "tuft")
    elif kind == "gpa":
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat("gpaP", (0.4, 0.33, 0.25)), SKINS[(i + 1) % 4], scale=0.95); face(q, "smile")
        box(f"cr{i}_bald", (0, 0.03, 0.74), (0.76, 0.72, 0.06), GRAYH, q["head"]); box(f"cr{i}_side", (0, 0.32, 0.5), (0.8, 0.12, 0.3), GRAYH, q["head"])
        box(f"cr{i}_mus", (0, -0.375, 0.29), (0.34, 0.04, 0.08), GRAYH, q["head"])
        for sx in (-0.16, 0.16):
            for dx, dz, ww, hh in ((0, 0.11, 0.24, 0.03), (0, -0.11, 0.24, 0.03), (-0.11, 0, 0.03, 0.22), (0.11, 0, 0.03, 0.22)):
                box(f"cr{i}_gl{sx}{dx}{dz}", (sx + dx, -0.38, 0.45 + dz), (ww, 0.02, hh), BLK, q["head"])
        box(f"cr{i}_bow", (0, -0.27, 1.95), (0.3, 0.04, 0.12), RED, q["body"])
    else:
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat(f"crP{i}", (0.15 + 0.1 * (i % 3), 0.15, 0.3)), SKINS[i % 4]); face(q, "smile"); hair(q, HAIRS[i % 4], "fringe" if i % 2 else "short")
    q["kind"] = kind; crowd.append(q)
KIDS = [q for q in crowd if q["kind"] == "kid"]; GPAS = [q for q in crowd if q["kind"] == "gpa"]

# ---------- helpers ----------
def text3d(name, body, loc, size, m, rot=(90, 0, 0), parent=None, extrude=0.03):
    bpy.ops.object.text_add(location=loc); tx = bpy.context.active_object; tx.name = name
    tx.data.body = body; tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"; tx.data.size = size; tx.data.extrude = extrude
    tx.rotation_euler = R(*rot); tx.data.materials.append(m)
    if parent: tx.parent = parent; tx.location = loc
    return tx

def cone(name, loc, r, h, mats, parent=None, n=12, base=0.0):
    """umbrella-like cone: ring at z=base, apex at z=h; faces alternate between mats"""
    V = [(0, 0, h)] + [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), base) for i in range(n)]
    Fc = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]; fm = [i % len(mats) for i in range(n)]
    o = mesh_from(name, V, Fc, mats, fm)
    sol = o.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.03
    bpy.context.view_layer.objects.active = o
    if parent: o.parent = parent
    o.location = loc; return o

def cyl_into(V, Fc, c, r, h, n=12, rot=None, fm=None, mi=0):
    k = len(V); M = Euler(rot).to_matrix() if rot else None
    for z in (-h / 2, h / 2):
        for i in range(n):
            a = 2 * math.pi * i / n; p = Vector((r * math.cos(a), r * math.sin(a), z))
            if M: p = M @ p
            V.append((c[0] + p.x, c[1] + p.y, c[2] + p.z))
    for i in range(n): j = (i + 1) % n; Fc.append((k + i, k + j, k + n + j, k + n + i))
    Fc.append(tuple(k + i for i in range(n - 1, -1, -1))); Fc.append(tuple(k + n + i for i in range(n)))
    if fm is not None: fm += [mi] * (n + 2)

def arc_into(V, Fc, c, R0, rt, n=40, m=8, fm=None, mi=0):
    """half torus in the xz plane (rainbow band)"""
    k = len(V)
    for i in range(n + 1):
        a = math.pi * i / n; ca, sa = math.cos(a), math.sin(a)
        for j in range(m):
            b = 2 * math.pi * j / m; rr = R0 + rt * math.cos(b)
            V.append((c[0] + rr * ca, c[1] + rt * math.sin(b), c[2] + rr * sa))
    for i in range(n):
        for j in range(m):
            j2 = (j + 1) % m; Fc.append((k + i * m + j, k + i * m + j2, k + (i + 1) * m + j2, k + (i + 1) * m + j))
    if fm is not None: fm += [mi] * (n * m)

def cycle(o, t0, period, path, idx, v0, v1):
    """linear repeating channel (Cycles modifier) -- tail skips objects marked cyc"""
    o["cyc"] = 1
    for f, v in ((1 + t0 * FPS, v0), (1 + (t0 + period) * FPS, v1)):
        getattr(o, path)[idx] = v; o.keyframe_insert(path, index=idx, frame=f)
    fc = fc_of(o, path, idx)
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    fc.modifiers.new("CYCLES")

def umbrella(name, mats, parent=None, loc=(0, 0, 0), r=0.75):
    """pivot at the handle; canopy child (scale z -> negative = inside out)"""
    e = empty(name, loc, parent)
    cyl(name + "_sh", (0, 0, 0.55), 0.025, 1.1, BLK, e, n=6)
    box(name + "_hd", (0.06, 0, 0.02), (0.14, 0.05, 0.05), BLK, e)
    can = empty(name + "_can", (0, 0, 1.0), e); cone(name + "_cone", (0, 0, 0), r, 0.38, mats, can, n=10)
    ball(name + "_tip", (0, 0, 0.42), 0.05, BLK, can, sub=1)
    return e, can

# ---------- sparkles / bursts ----------
def sparkle(name, t, loc, s=1.0, n=8):
    e = empty(name, OFF); e["dense"] = 1
    for k in range(n):
        a = 2 * math.pi * k / n; box(f"{name}_{k}", (math.cos(a) * 0.9, 0, math.sin(a) * 0.9), (0.18, 0.05, 0.18), SPK, e, rot=(0, a + 0.78, 0))
    dkey(e, F(t) - 1, OFF, None, (0.01,) * 3)
    for f in range(F(t), F(t + 0.45) + 1):
        u = ((f - 1) / FPS - t) / 0.45; dkey(e, f, loc, (0, math.radians(90 * u), 0), (s * (0.3 + 1.2 * eout(u)) * (1 - u ** 3),) * 3)
    dkey(e, F(t + 0.45) + 1, OFF, None, (0.01,) * 3)
    return e
def burst(name, t, loc, s=1.0, n=10, ms=None, dur=0.5, r=0.12):
    e = empty(name, OFF); e["dense"] = 1; rb = random.Random(len(name) * 7 + int(t * 10)); bl = []
    ms = ms or [YEL]
    for k in range(n):
        d = Vector((rb.uniform(-1, 1), rb.uniform(-1, 1), rb.uniform(-0.3, 1))).normalized()
        o = ball(f"{name}_{k}", (0, 0, 0), r * rb.uniform(0.7, 1.4), ms[k % len(ms)], e, sub=1); bl.append((o, d))
    dkey(e, F(t) - 1, OFF, None, (0.01,) * 3)
    for f in range(F(t), F(t + dur) + 1): dkey(e, f, loc, None, (s,) * 3)
    dkey(e, F(t + dur) + 1, OFF, None, (0.01,) * 3)
    for o, d in bl:
        o["dense"] = 1
        for f in range(F(t), F(t + dur) + 1):
            u = ((f - 1) / FPS - t) / dur; rr = 2.2 * eout(u)
            dkey(o, f, (d.x * rr, d.y * rr, d.z * rr - 1.2 * u * u), None, (max(0.001, 1 - u ** 2),) * 3)

# ---------- set: dance plaza, stage, umbrella shop ----------
PZ = (32.0, -15.0); STG = (32.0, -22.0); SZ = 0.7; SFRONT = STG[1] + 4.2
cyl("plaza", (PZ[0], PZ[1], 0.03), 13.0, 0.06, mat("plazaT", (0.95, 0.78, 0.55), rough=0.5), n=48)
cyl("plaza_ring", (PZ[0], PZ[1], 0.035), 9.5, 0.07, mat("plazaR", (0.98, 0.9, 0.75), rough=0.5), n=48)
cyl("plaza_in", (PZ[0], PZ[1], 0.04), 6.0, 0.08, mat("plazaI", (0.95, 0.55, 0.45), rough=0.5), n=40)
# stage: round glossy platform with light tiles, back wall, truss, bulbs, disco ball
cyl("stage", (STG[0], STG[1], SZ / 2), 4.4, SZ, mat("stageS", (0.55, 0.2, 0.85), rough=0.3), n=40)
cyl("stage_top", (STG[0], STG[1], SZ + 0.02), 4.1, 0.05, mat("stageT", (0.98, 0.95, 1.0), rough=0.25), n=40)
TILE = [mat("tl1", (1, 0.3, 0.55), emit=0.5), mat("tl2", (0.3, 0.8, 1.0), emit=0.5), mat("tl3", (1, 0.85, 0.2), emit=0.5), mat("tl4", (0.4, 0.95, 0.45), emit=0.5)]
V = []; Fc = []; fm = []
for ix in range(-3, 4):
    for iy in range(-3, 4):
        x, y = ix * 1.05, iy * 1.05
        if x * x + y * y < 3.5 ** 2: cube_into(V, Fc, (STG[0] + x, STG[1] + y, SZ + 0.06), (0.95, 0.95, 0.04), fm, (ix + iy) % 4)
mesh_from("stage_tiles", V, Fc, TILE, fm)
for k in range(3): box(f"stage_step{k}", (STG[0], SFRONT + 0.3 + k * 0.45, SZ * (3 - k) / 3 / 2), (3.0, 0.5, SZ * (3 - k) / 3), mat("stepS", (0.98, 0.95, 1.0)))
box("stage_wall", (STG[0], STG[1] - 4.3, 3.2), (11.0, 0.5, 6.4), mat("stageW", (0.2, 0.35, 0.95), rough=0.3))
text3d("stage_title", "DANCE-OFF", (STG[0], STG[1] - 4.0, 5.4), 1.25, GOLD, rot=(90, 0, 180), extrude=0.08)
ball("stage_sun", (STG[0] - 3.6, STG[1] - 4.0, 3.2), 0.9, mat("emSun", (1, 0.8, 0.1), emit=1.2), sub=2, scale=(1, 0.3, 1))
for k in range(8):
    a = 2 * math.pi * k / 8; box(f"stage_ray{k}", (STG[0] - 3.6 + 1.3 * math.cos(a), STG[1] - 4.02, 3.2 + 1.3 * math.sin(a)), (0.45, 0.08, 0.18), mat("emSun", (1, 0.8, 0.1), emit=1.2), rot=(0, -a, 0))
for k, (x, z, r) in enumerate([(3.2, 3.1, 0.75), (3.9, 3.3, 0.6), (2.6, 3.3, 0.55)]): ball(f"stage_cl{k}", (STG[0] + x, STG[1] - 4.0, z), r, WHT, sub=2, scale=(1, 0.35, 0.8))
for sx in (-5.2, 5.2):
    box(f"truss{sx}", (STG[0] + sx, STG[1] - 3.6, 3.9), (0.35, 0.35, 7.8), C["silver"])
    box(f"spk{sx}", (STG[0] + sx * 0.92, STG[1] - 2.6, 1.3), (1.3, 1.1, 2.6), BLK)
    for z in (0.75, 1.75): cyl(f"spkc{sx}{z}", (STG[0] + sx * 0.92, STG[1] - 2.03, z), 0.38, 0.06, mat("cone", (0.3, 0.3, 0.32)), rot=(math.pi / 2, 0, 0), n=16)
box("truss_top", (STG[0], STG[1] - 3.6, 7.8), (10.8, 0.35, 0.35), C["silver"])
BULB = [mat("bl1", (1, 0.9, 0.5), emit=3), mat("bl2", (1, 0.4, 0.6), emit=3), mat("bl3", (0.4, 0.8, 1.0), emit=3)]
for k in range(19): ball(f"bulb{k}", (STG[0] - 5.0 + k * 10.0 / 18, STG[1] - 3.35, 7.55), 0.13, BULB[k % 3], sub=1)
disco = empty("disco", (STG[0], STG[1] - 1.5, 7.0)); ball("disco_b", (0, 0, 0), 0.5, mat("mirror", (0.9, 0.92, 1.0), rough=0.05), disco, sub=1)
cyl("disco_s", (STG[0], STG[1] - 1.5, 7.55), 0.02, 0.7, BLK, n=6)
osc(disco, "rotation_euler", 2, 2.5, 6.0)
PED = (STG[0] + 2.9, STG[1] + 2.0, SZ)
cyl("ped", (PED[0], PED[1], PED[2] + 0.6), 0.38, 1.2, mat("pedW", (0.98, 0.97, 0.95)), n=16); cyl("ped_cap", (PED[0], PED[1], PED[2] + 1.22), 0.5, 0.08, GOLD, n=16)
REMZ = PED[2] + 1.26
def remote_rig(name, parent=None, loc=(0, 0, 0)):
    e = empty(name, loc, parent)
    box(name + "_b", (0, 0, 0.55), (0.55, 0.3, 1.1), GOLD, e)
    box(name + "_scr", (0, 0.16, 0.75), (0.4, 0.02, 0.3), mat("scr", (0.1, 0.2, 0.5), emit=0.6), e)
    ball(name + "_sun", (-0.08, 0.175, 0.78), 0.07, mat("emSun", (1, 0.8, 0.1), emit=1.2), e, sub=1, scale=(1, 0.3, 1))
    ball(name + "_cld", (0.08, 0.175, 0.72), 0.07, WHT, e, sub=1, scale=(1.3, 0.3, 0.8))
    btn = empty(name + "_btnp", (0, 0.16, 0.33), e); ball(name + "_btn", (0, 0, 0), 0.14, mat("btnR", (1, 0.08, 0.1), rough=0.15, emit=0.3), btn, sub=2, scale=(1, 0.55, 1))
    cyl(name + "_ant", (0.18, 0, 1.3), 0.025, 0.4, BLK, e, n=6); ball(name + "_antb", (0.18, 0, 1.52), 0.06, RED, e, sub=1)
    return e, btn
remote, rbtn = remote_rig("remote", None, (PED[0], PED[1], REMZ))
remoteH, rbtnH = remote_rig("remoteH", leo["handR"], (0, 0, 0)); remoteH.rotation_euler = R(90, 0, 0); remoteH.scale = (0.001,) * 3; remoteH.location = (0, 0.16, -0.05)
# bunting from the truss to the lamp posts
BUNT = [mat("bu%d" % i, c) for i, c in enumerate([(0.95, 0.15, 0.15), (1.0, 0.8, 0.1), (0.15, 0.5, 0.95), (0.2, 0.8, 0.3), (0.9, 0.3, 0.8)])]
V = []; Fc = []; fm = []
for (ax, ay, az), (bx, by, bz) in [((STG[0] - 5.2, STG[1] - 3.6, 7.6), (21.0, -9.0, 4.4)), ((STG[0] + 5.2, STG[1] - 3.6, 7.6), (43.0, -9.0, 4.4)), ((21.0, -9.0, 4.4), (43.0, -9.0, 4.4))]:
    n = 16
    for i in range(n):
        u = (i + 0.5) / n; x = ax + (bx - ax) * u; y = ay + (by - ay) * u; z = az + (bz - az) * u - 1.4 * math.sin(math.pi * u)
        k = len(V); V += [(x - 0.25, y, z), (x + 0.25, y, z), (x, y, z - 0.5)]; Fc.append((k, k + 1, k + 2)); fm.append(i % 5)
bo = mesh_from("bunting", V, Fc, BUNT, fm); sol = bo.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.03
for x in (21.0, 43.0): lamppost(f"lpz{x}", x, -9.0)
# umbrella shop (east side, front faces -x toward the plaza)
SHOP = (46.5, -15.0); SFX = SHOP[0] - 3.0
box("shop", (SHOP[0], SHOP[1], 2.9), (6.0, 8.0, 5.8), mat("shopW", (0.55, 0.6, 0.7), rough=0.4))
box("shop_roof", (SHOP[0], SHOP[1], 6.0), (6.6, 8.6, 0.45), mat("shopR", (0.25, 0.2, 0.45)))
box("shop_door", (SFX + 0.02, SHOP[1], 1.3), (0.1, 1.6, 2.6), mat("shopD", (0.25, 0.15, 0.4)))
shop_door = empty("shop_doorp", (SFX - 0.1, SHOP[1] - 0.8, 0)); box("shop_doorL", (0, 0.8, 1.3), (0.08, 1.6, 2.6), mat("shopDL", (0.42, 0.25, 0.6)), shop_door)
ball("shop_knob", (SFX - 0.15, SHOP[1] + 0.5, 1.3), 0.07, C["gold"], sub=1)
for sy in (-2.6, 2.6):
    box(f"shop_win{sy}", (SFX - 0.03, SHOP[1] + sy, 2.0), (0.08, 2.0, 2.0), C["win"]); box(f"shop_winf{sy}", (SFX - 0.02, SHOP[1] + sy, 2.0), (0.06, 2.2, 2.2), WHT)
AWN = [mat("awn1", (0.4, 0.2, 0.6)), mat("awn2", (0.95, 0.95, 0.98))]
V = []; Fc = []; fm = []
for i in range(10):
    y0 = SHOP[1] - 4.0 + i * 0.8; k = len(V)
    V += [(SFX, y0, 4.0), (SFX, y0 + 0.8, 4.0), (SFX - 1.4, y0 + 0.8, 3.3), (SFX - 1.4, y0, 3.3)]; Fc.append((k, k + 1, k + 2, k + 3)); fm.append(i % 2)
aw = mesh_from("awning", V, Fc, AWN, fm); sol = aw.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.06
text3d("shop_sign", "DRIZZLE'S UMBRELLAS", (SFX - 0.1, SHOP[1], 4.85), 0.62, mat("signT", (0.85, 0.9, 1.0), emit=0.6), rot=(90, 0, -90), extrude=0.05)
for k, sy in enumerate((-2.6, 2.6)):
    for j, dz in enumerate((0, 0.5)):
        u, c_ = umbrella(f"winU{k}{j}", [mat("u%d" % ((k + j) % 4), [(0.4, 0.2, 0.6), (0.2, 0.3, 0.8), (0.3, 0.3, 0.35), (0.55, 0.15, 0.4)][(k + j) % 4]), WHT], None, (SFX - 0.4, SHOP[1] + sy + (j - 0.5) * 0.9, 1.0 + dz), 0.5)
bigU, bigUc = umbrella("bigU", [PLUM, WHT], None, (SHOP[0], SHOP[1], 6.2), 2.2); bigU.scale = (1.3, 1.3, 1.3)
# clothesline with socks (west of the plaza)
CL = (25.0, -21.5)
for dy in (0, 5.0): cyl(f"clp{dy}", (CL[0], CL[1] + dy, 1.3), 0.07, 2.6, C["wood"], n=8)
cyl("clrope", (CL[0], CL[1] + 2.5, 2.45), 0.015, 5.0, WHT, rot=(math.pi / 2, 0, 0), n=6)
SOCKM = [mat("sk%d" % i, c) for i, c in enumerate([(1, 0.3, 0.5), (0.3, 0.8, 1.0), (1, 0.85, 0.2), (0.5, 0.9, 0.4), (0.8, 0.4, 1.0), (1, 1, 1)])]
def sock_into(V, Fc, fm, c, rz, mi, s=1.0):
    M = Euler((0, 0, rz)).to_matrix()
    for off, size in (((0, 0, 0), (0.18, 0.12, 0.5)), ((0, -0.12, -0.2), (0.18, 0.3, 0.14))):
        k = len(V); sx, sy, sz = [q * s / 2 for q in size]
        for dx, dy, dz in ((-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)):
            p = M @ Vector((off[0] * s + dx, off[1] * s + dy, off[2] * s + dz)); V.append((c[0] + p.x, c[1] + p.y, c[2] + p.z))
        Fc += [(k, k + 3, k + 2, k + 1), (k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
        fm += [mi] * 6
V = []; Fc = []; fm = []
for i in range(9): sock_into(V, Fc, fm, (CL[0], CL[1] + 0.4 + i * 0.52, 2.2), math.pi / 2, i % 6)
line_socks = mesh_from("line_socks", V, Fc, SOCKM, fm)
# dressing: trees, benches, planters, balloons, mailbox, ice-cream cart
for i, (x, y) in enumerate([(18.5, -24), (46, -24.5), (17.5, -12), (49.5, -7.5), (24, -29), (40, -29.5), (14.5, -18), (52, -21)]): tree(f"trP{i}", x, y, 0.95 + 0.15 * (i % 3))
for i, (x, y, r) in enumerate([(24.0, -10.6, 0), (40.0, -10.6, 0)]):
    box(f"bench{i}", (x, y, 0.5), (2.4, 0.7, 0.12), C["wood"]); box(f"benchb{i}", (x, y + 0.35, 0.85), (2.4, 0.1, 0.6), C["wood"])
    for sx in (-1.0, 1.0): box(f"benchl{i}{sx}", (x + sx, y, 0.25), (0.12, 0.6, 0.5), BLK)
FLW = [mat("fl1", (1, 0.3, 0.5), emit=0.1), mat("fl2", (1, 0.85, 0.2)), mat("fl3", (0.6, 0.4, 1.0)), mat("fl4", (1, 1, 1))]
for i, (x, y) in enumerate([(23.6, -14.0), (37.8, -18.0), (20.5, -14.5), (43.5, -20.5)]):
    cyl(f"pl{i}", (x, y, 0.35), 0.6, 0.7, mat("pot", (0.85, 0.4, 0.25)), n=12); ball(f"plb{i}", (x, y, 0.85), 0.55, C["leaf2"], sub=2, scale=(1, 1, 0.6))
    for j in range(5): ball(f"plf{i}{j}", (x + 0.35 * math.cos(j * 1.26), y + 0.35 * math.sin(j * 1.26), 1.12), 0.12, FLW[(i + j) % 4], sub=1)
BAL = [RED, mat("balY", (1, 0.85, 0.1), rough=0.15), mat("balB", (0.2, 0.55, 1.0), rough=0.15), mat("balP", (0.95, 0.4, 0.8), rough=0.15), mat("balG", (0.3, 0.9, 0.4), rough=0.15)]
for i, (x, y) in enumerate([(STG[0] - 4.6, SFRONT - 0.5), (STG[0] + 4.6, SFRONT - 0.5)]):
    for j in range(5):
        bx, by, bz = x + 0.5 * math.cos(j * 1.3), y + 0.3 * math.sin(j * 1.3), SZ + 3.2 + 0.4 * (j % 2)
        o = ball(f"bal{i}{j}", (bx, by, bz), 0.42, BAL[(i + j) % 5], sub=2, scale=(1, 1, 1.18)); osc(o, "location", 2, 0.08, 2.4 + 0.3 * j, j)
        cyl(f"bals{i}{j}", ((x + bx) / 2, (y + by) / 2, (SZ + bz) / 2), 0.01, bz - SZ, WHT, n=4)
MBX = (39.5, -9.6)
cyl("mbox_l", (MBX[0], MBX[1], 0.4), 0.08, 0.8, BLK, n=6); box("mbox", (MBX[0], MBX[1], 1.15), (0.7, 0.9, 0.7), MAILB); cyl("mbox_t", (MBX[0], MBX[1], 1.5), 0.35, 0.9, MAILB, rot=(math.pi / 2, 0, 0), n=16)
cart = (19.5, -21.5)
box("cart", (cart[0], cart[1], 1.0), (2.0, 1.1, 1.1), WHT); box("cart_s", (cart[0], cart[1] - 0.56, 1.0), (2.02, 0.02, 0.4), mat("cartP", (1, 0.5, 0.7)))
for sx in (-0.7, 0.7): cyl(f"cartw{sx}", (cart[0] + sx, cart[1] - 0.6, 0.35), 0.32, 0.12, BLK, rot=(math.pi / 2, 0, 0), n=12)
cyl("cart_p", (cart[0], cart[1], 2.2), 0.04, 2.2, C["silver"], n=6)
cu, _ = umbrella("cartU", [mat("cU1", (1, 0.5, 0.7)), WHT], None, (cart[0], cart[1], 2.0), 1.3)

# ---------- weather props ----------
# Leo's personal rain cloud (cycling drops)
pcl = empty("pcloud", OFF); pcl["dense"] = 1
for k, (x, z, r) in enumerate([(0, 0, 0.7), (-0.6, -0.1, 0.5), (0.6, -0.08, 0.55), (0.25, 0.3, 0.5), (-0.3, 0.25, 0.45)]):
    ball(f"pcl{k}", (x, 0, z), r, STORM, pcl, sub=2, scale=(1, 0.8, 0.8))
pface = []
for sx in (-0.2, 0.2): pface.append(box(f"pclf{sx}", (sx, -0.56, 0.0), (0.18, 0.03, 0.05), BLK, pcl, rot=(0, math.radians(25 if sx < 0 else -25), 0)))
rd2 = random.Random(9)
for k in range(26):
    d = box(f"pdrop{k}", (rd2.uniform(-0.8, 0.8), rd2.uniform(-0.5, 0.5), 0), (0.04, 0.04, 0.28), DROP, pcl)
    ph = rd2.uniform(0, 0.4); cycle(d, -ph, 0.4, "location", 2, -0.3, -2.6)
# plaza-wide rain: periodic layer (each drop duplicated at z and z+H so the wrap is invisible)
rainG = empty("rainG", OFF); rainG["dense"] = 1
RAINH = 16.0; V = []; Fc = []
for k in range(420):
    x, y, z = rd2.uniform(-20, 20), rd2.uniform(-20, 16), rd2.uniform(0, RAINH)
    for dz in (0, RAINH): cube_into(V, Fc, (x, y, z + dz), (0.035, 0.035, 0.6))
rain = mesh_from("rain", V, Fc, [DROP]); rain.parent = rainG; rain.visible_shadow = False
cycle(rain, 0, 1.0, "location", 2, 0.0, -RAINH)
# pancake rain over the stage
cakeG = empty("cakeG", OFF); cakeG["dense"] = 1
CH = 12.0; V = []; Fc = []; fm = []
for k in range(34):
    x, y, z = rd2.uniform(-6.5, 6.5), rd2.uniform(-4, 7), rd2.uniform(0, CH); rot = (rd2.uniform(-0.5, 0.5), rd2.uniform(-0.5, 0.5), 0)
    for dz in (0, CH):
        cyl_into(V, Fc, (x, y, z + dz), 0.36, 0.09, 12, rot, fm, 0)
        cube_into(V, Fc, (x, y, z + dz + 0.08), (0.14, 0.14, 0.06), fm, 1)
cakes = mesh_from("cakes", V, Fc, [CAKE, BUTTER], fm); cakes.parent = cakeG
cycle(cakes, 0, 2.2, "location", 2, 0.0, -CH)
# pancake that hits the mailman (falling) + the one stuck to his face
cake1 = empty("cake1", OFF); cake1["dense"] = 1; cyl("cake1_c", (0, 0, 0), 0.36, 0.09, CAKE, cake1, n=16); box("cake1_b", (0, 0, 0.07), (0.14, 0.14, 0.06), BUTTER, cake1)
cakeF = empty("cakeF", (0, -0.42, 0.38), mail["head"]); cakeF["dense"] = 1
cyl("cakeF_c", (0, 0, 0), 0.4, 0.09, CAKE, cakeF, rot=(math.pi / 2, 0, 0), n=16); box("cakeF_b", (0, -0.07, 0.05), (0.14, 0.06, 0.14), BUTTER, cakeF)
cakeF.scale = (0.001,) * 3
# tornado: open swirl bands + flying socks, spins as one group
torn = empty("torn", OFF); torn["dense"] = 1
TW = [mat("tw1", (0.78, 0.84, 0.92), rough=0.6, emit=0.15), mat("tw2", (0.62, 0.68, 0.8), rough=0.6, emit=0.1)]
for k in range(8):
    z = 0.4 + k * 0.85; r = 0.9 + 0.33 * k
    o = cyl(f"torn_r{k}", (0.12 * math.sin(k * 1.7), 0.12 * math.cos(k * 1.3), z), r, 0.32, TW[k % 2], torn, rot=(math.radians(6 * math.sin(k)), math.radians(5 * math.cos(k)), 0), n=14)
    o.data.polygons[-1].select = False
    # open the bands: delete the caps
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); caps = [f for f in bm.faces if len(f.verts) > 4]; bmesh.ops.delete(bm, geom=caps, context="FACES"); bm.to_mesh(o.data); bm.free()
    o.modifiers.new("sol", "SOLIDIFY").thickness = 0.06
V = []; Fc = []; fm = []
for k in range(24):
    a = k * 2.4; z = 0.8 + (k % 8) * 0.8; r = 1.2 + 0.3 * (k % 8) + 0.3
    sock_into(V, Fc, fm, (r * math.cos(a), r * math.sin(a), z), a, k % 6, 1.3)
torn_socks = mesh_from("torn_socks", V, Fc, SOCKM, fm); torn_socks.parent = torn
# storm clouds over the plaza
storm = empty("storm", OFF); storm["dense"] = 1; STB = []
rs = random.Random(3)
for k in range(26):
    x, y = rs.uniform(-26, 26), rs.uniform(-34, 18); r = rs.uniform(4, 7)
    STB.append(ball(f"storm{k}", (x, y, rs.uniform(17, 22)), r, STORM if k % 2 else STORM2, storm, sub=2, scale=(1.3, 1.0, 0.6)))
for o in STB: o.visible_shadow = False
bolt = []
for k, (x, z, r) in enumerate([(0, 0, 25), (0.6, -1.6, -30), (0.1, -3.2, 28), (0.7, -4.8, -25), (0.2, -6.4, 20)]):
    bolt.append(box(f"bolt{k}", (STG[0] - 6 + x, STG[1] - 12, 16 + z), (0.35, 0.2, 1.9), mat("boltM", (1, 1, 0.8), emit=12), rot=(0, math.radians(r), 0)))
vis(bolt, 0, False)
# sun burst (sky)
sunb = empty("sunb", OFF); sunb["dense"] = 1
ball("sunb_d", (0, 0, 0), 4.0, mat("sunD", (1, 0.85, 0.3), emit=4), sunb, sub=3, scale=(1, 0.3, 1))
for k in range(12):
    a = 2 * math.pi * k / 12; box(f"sunb_r{k}", (6.2 * math.cos(a), 0, 6.2 * math.sin(a)), (2.6, 0.2, 0.7), mat("sunR", (1, 0.9, 0.4), emit=3), sunb, rot=(0, -a, 0))
for o in sunb.children: o.visible_shadow = False
# rainbow over the stage
rbow = empty("rbow", OFF); rbow["dense"] = 1
RBC = [mat("rb%d" % i, c, emit=1.2, rough=0.3) for i, c in enumerate([(1, 0.15, 0.15), (1, 0.55, 0.1), (1, 0.9, 0.15), (0.2, 0.85, 0.3), (0.2, 0.5, 1.0), (0.6, 0.3, 0.95)])]
V = []; Fc = []; fm = []
for i in range(6): arc_into(V, Fc, (0, 0, 0), 9.6 - i * 0.42, 0.22, 48, 8, fm, i)
rb_o = mesh_from("rainbow", V, Fc, RBC, fm); rb_o.parent = rbow; rb_o.visible_shadow = False
for pg in rb_o.data.polygons: pg.use_smooth = True
# Baron's ten spinning umbrellas (ring) + the one he holds
UMC = [[mat("um%d" % i, c), WHT] for i, c in enumerate([(0.4, 0.2, 0.6), (0.2, 0.3, 0.8), (0.55, 0.15, 0.4), (0.25, 0.25, 0.3), (0.15, 0.45, 0.6)])]
uring = empty("uring", OFF); uring["dense"] = 1; UR = []
for k in range(10):
    a = 2 * math.pi * k / 10
    u, c_ = umbrella(f"ur{k}", UMC[k % 5], uring, (2.3 * math.cos(a), 2.3 * math.sin(a), 1.2), 0.75); u.rotation_euler = (math.radians(-18) * math.cos(a), math.radians(18) * math.sin(a), 0); UR.append((u, c_))
handU, handUc = umbrella("handU", UMC[0], baron["handR"], (0, 0, 0), 0.85); handU.rotation_euler = R(180, 0, 0); handU.location = (0, 0, 0.05)
# the sky opening + giant eye (cliffhanger)
EYE = (32.0, -55.0, 30.0)
eyeG = empty("eyeG", OFF); eyeG["dense"] = 1
eyeb = empty("eyeb", (0, 0, 0), eyeG); eyeb["dense"] = 1
ball("eye_w", (0, 0, 0), 5.5, mat("eyeW", (1, 1, 1), emit=1.4), eyeb, sub=3)
ball("eye_i", (0, 4.75, 0), 2.6, mat("eyeI", (0.25, 0.75, 1.0), emit=1.6), eyeb, sub=3, scale=(1, 0.38, 1))
ball("eye_p", (0, 5.55, 0), 1.25, mat("eyeP", (0.01, 0.01, 0.02)), eyeb, sub=3, scale=(1, 0.3, 1))
ball("eye_hl", (0.9, 5.9, 0.9), 0.4, mat("eyeH", (1, 1, 1), emit=6), eyeb, sub=2, scale=(1, 0.3, 1))
hole = empty("hole", OFF); hole["dense"] = 1; HOLE = []
for k in range(14):
    a = 2 * math.pi * k / 14; o = empty(f"hole{k}", (0, 0, 0), hole); o["dense"] = 1
    ball(f"holeb{k}", (0, 0, 0), 5.0 + 1.5 * (k % 3), mat("holeC", (0.85, 0.85, 0.95), rough=0.8, emit=0.3), o, sub=2, scale=(1.2, 0.7, 0.9)); HOLE.append((o, a))

CAST = [leo, puff, baron, mail] + crowd
for i, q in enumerate(CAST): blinks(q, 11 + i); idle(q, 31 + i)
