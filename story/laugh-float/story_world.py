# ---------- palette ----------
TEAL = mat("ollieS", (0.05, 0.68, 0.72)); DENIM = mat("ollieP", (0.15, 0.22, 0.55)); BROWNH = mat("brownh", (0.35, 0.18, 0.06))
RED = mat("red", (0.9, 0.08, 0.1)); WHT = mat("wht", (0.97, 0.97, 0.95)); BLK = mat("blkc", (0.04, 0.04, 0.05))
YEL = mat("yel", (1.0, 0.85, 0.1)); PLUM = mat("plum", (0.42, 0.12, 0.5)); GRAYH = mat("grayh", (0.88, 0.88, 0.92))
PALE = mat("pale", (1.0, 0.86, 0.75)); SKIN2 = mat("skin2", (0.68, 0.45, 0.3)); SKIN3 = mat("skin3", (0.42, 0.26, 0.16))
BLKH = mat("blkh", (0.05, 0.04, 0.03)); BLOND = mat("blond", (1.0, 0.8, 0.25)); GINGER = mat("ginger", (0.95, 0.45, 0.1))
BOOT = mat("boot", (0.42, 0.45, 0.52), rough=0.25); BOOT2 = mat("boot2", (0.25, 0.27, 0.32), rough=0.3)
HAM = mat("ham", (1.0, 0.62, 0.28), rough=0.4); CREAM = mat("cream", (1.0, 0.93, 0.8), rough=0.4); PINKC = mat("cheek", (1.0, 0.45, 0.6), emit=0.2)
PINK = mat("pink", (1.0, 0.55, 0.72)); MINT = mat("mint", (0.55, 0.95, 0.75)); LAV = mat("lav", (0.68, 0.55, 0.92))
GRUMP = mat("grump", (0.35, 0.33, 0.45), rough=0.3); GRUMP2 = mat("grump2", (0.22, 0.2, 0.3), rough=0.35); GLOW = mat("glowR", (1.0, 0.25, 0.15), emit=4)
SPK = mat("spark", (1, 0.9, 0.3), emit=8); MOON = mat("moon", (1.0, 0.93, 0.62), emit=0.45, rough=0.6); MOON2 = mat("moon2", (0.9, 0.82, 0.55), emit=0.6, rough=0.7)
GIG = [mat("gg%d" % i, c, emit=1.2, rough=0.15) for i, c in enumerate([(1, 0.35, 0.6), (1, 0.85, 0.15), (0.35, 0.8, 1.0), (0.45, 1.0, 0.45), (0.8, 0.45, 1.0), (1, 0.55, 0.2)])]

def boots(p, m=BOOT):
    for side in ("L", "R"):
        box(f"{p['name']}_boot{side}", (0, -0.06, -0.8), (0.58, 0.74, 0.34), m, p["leg" + side])
        box(f"{p['name']}_bootb{side}", (0, -0.06, -0.62), (0.6, 0.66, 0.08), BOOT2, p["leg" + side])

# ---------- cast ----------
ollie = char("ollie", TEAL, DENIM, C["skin"], shoe=BOOT2); face(ollie, "smile"); hair(ollie, BROWNH, "fringe"); boots(ollie)
box("ollie_cap", (0, 0.02, 0.8), (0.8, 0.76, 0.2), RED, ollie["head"]); box("ollie_capb", (0, 0.5, 0.74), (0.6, 0.34, 0.05), RED, ollie["head"])
box("ollie_hood", (0, 0.3, 1.98), (0.9, 0.2, 0.28), TEAL, ollie["body"]); box("ollie_pocket", (0, -0.27, 1.25), (0.62, 0.04, 0.3), mat("ollieK", (0.04, 0.55, 0.6)), ollie["body"])
ball("ollie_star", (0, -0.28, 1.68), 0.12, YEL, ollie["body"], sub=1, scale=(1, 0.3, 1))
for side in ("L", "R"): box(f"ollie_cuff{side}", (0, 0, -0.85), (0.47, 0.51, 0.12), YEL, ollie["arm" + side])

def hamster_rig():
    root = empty("bis", OFF); body = empty("bis_body", (0, 0, 0), root); head = empty("bis_headp", (0, 0, 0), body)
    p = dict(root=root, body=body, head=head, name="bis", sc=1.0)
    ball("bis_main", (0, 0, 0.4), 0.55, HAM, head, sub=3, scale=(1.08, 0.66, 0.95))
    ball("bis_back", (0, 0.22, 0.36), 0.56, HAM, head, sub=3, scale=(1.05, 0.9, 0.92))
    ball("bis_tum", (0, -0.13, -0.02), 0.32, CREAM, head, sub=2, scale=(1.2, 0.7, 0.62))
    for sx in (-0.36, 0.36):
        ball(f"bis_ear{sx}", (sx, 0.02, 0.88), 0.17, HAM, head, sub=2, scale=(1, 0.5, 1))
        ball(f"bis_eari{sx}", (sx, -0.06, 0.88), 0.1, PINK, head, sub=2, scale=(1, 0.3, 1))
        ball(f"bis_ch{sx}", (sx, -0.3, 0.25), 0.1, PINKC, head, sub=2, scale=(1, 0.35, 0.7))
        ball(f"bis_ft{sx}", (sx * 0.7, -0.18, -0.14), 0.13, PINK, body, sub=2, scale=(1, 1.3, 0.6))
    ball("bis_nose", (0, -0.39, 0.33), 0.05, PINK, head, sub=1)
    for k, sx in enumerate((-0.06, 0.06)): box(f"bis_tooth{k}", (sx, -0.367, 0.14), (0.06, 0.02, 0.07), WHT, head)
    for side, sx in (("L", -0.5), ("R", 0.5)):
        ap = empty(f"bis_arm{side}", (sx, -0.12, 0.18), body)
        cyl(f"bis_armm{side}", (0, 0, -0.1), 0.06, 0.2, HAM, ap, n=8); ball(f"bis_hand{side}", (0, 0, -0.22), 0.1, PINK, ap, sub=2)
        p["arm" + side] = ap; p["hand" + side] = empty(f"bis_hnd{side}", (0, 0, -0.24), ap)
    for side in ("L", "R"): p["leg" + side] = empty(f"bis_leg{side}", (0, 0, 0), body)
    root.scale = (0.85,) * 3
    return p
bis = hamster_rig(); face(bis, "grin", big=1.35)

doc = char("doc", mat("coat", (0.96, 0.96, 0.98)), mat("docP", (0.25, 0.12, 0.35)), PALE, shoe=BOOT2, scale=1.14); face(doc, "angry"); boots(doc, BOOT2)
box("doc_bald", (0, 0.03, 0.74), (0.76, 0.72, 0.06), PALE, doc["head"]); box("doc_side", (0, 0.32, 0.5), (0.8, 0.12, 0.3), GRAYH, doc["head"])
for sx in (-0.38, 0.38): box(f"doc_tuft{sx}", (sx, 0.0, 0.62), (0.1, 0.5, 0.26), GRAYH, doc["head"])
box("doc_brow", (0, -0.38, 0.6), (0.6, 0.06, 0.1), BLKH, doc["head"])
for sx in (-0.16, 0.16):
    for dx, dz, ww, hh in ((0, 0.11, 0.26, 0.04), (0, -0.11, 0.26, 0.04), (-0.12, 0, 0.04, 0.24), (0.12, 0, 0.04, 0.24)):
        box(f"doc_gl{sx}{dx}{dz}", (sx + dx, -0.385, 0.44 + dz), (ww, 0.02, hh), BLK, doc["head"])
box("doc_coatL", (0, 0.02, 0.95), (1.08, 0.58, 0.55), mat("coat", (0.96, 0.96, 0.98)), doc["body"])
box("doc_tie", (0, -0.28, 1.6), (0.14, 0.04, 0.7), mat("docT", (0.3, 0.6, 0.2)), doc["body"])
box("doc_badge", (0.3, -0.28, 1.75), (0.22, 0.03, 0.14), RED, doc["body"])

ice = char("ice", WHT, mat("iceP", (0.95, 0.55, 0.72)), SKIN2); face(ice, "smile"); hair(ice, BLKH); boots(ice)
box("ice_hat", (0, 0.03, 0.86), (0.72, 0.6, 0.22), WHT, ice["head"]); box("ice_hatb", (0, 0.03, 0.75), (0.8, 0.74, 0.06), PINK, ice["head"])
box("ice_mus", (0, -0.375, 0.3), (0.34, 0.04, 0.08), BLKH, ice["head"]); box("ice_apron", (0, -0.27, 1.35), (0.7, 0.04, 0.8), PINK, ice["body"])

gma = char("gma", LAV, mat("gmaP", (0.45, 0.35, 0.6)), PALE, shoe=BOOT2, scale=0.95); face(gma, "smile"); hair(gma, GRAYH); boots(gma)
ball("gma_bun", (0, 0.2, 0.95), 0.24, GRAYH, gma["head"], sub=2)
for sx in (-0.16, 0.16):
    for dx, dz, ww, hh in ((0, 0.1, 0.24, 0.03), (0, -0.1, 0.24, 0.03), (-0.11, 0, 0.03, 0.2), (0.11, 0, 0.03, 0.2)):
        box(f"gma_gl{sx}{dx}{dz}", (sx + dx, -0.38, 0.45 + dz), (ww, 0.02, hh), C["gold"], gma["head"])
for z in (1.3, 1.6, 1.85): ball(f"gma_btn{z}", (0, -0.28, z), 0.05, WHT, gma["body"], sub=1)
for side, r in (("L", 25), ("R", -25)): cyl(f"gma_needle{side}", (0, -0.15, -1.25), 0.025, 0.7, C["silver"], gma["arm" + side], rot=(math.radians(60), 0, math.radians(r)), n=6)
scarf = empty("scarf", (0, -0.75, -1.15), gma["armL"]); box("scarf_b", (0.3, 0, -0.25), (0.5, 0.08, 0.6), mat("scarf", (1, 0.4, 0.3)), scarf)
for k in range(3): box(f"scarf_s{k}", (0.3, -0.045, -0.05 - 0.18 * k), (0.5, 0.02, 0.06), YEL, scarf)
ball("yarn", (0.0, -0.4, 0.62), 0.25, mat("scarf", (1, 0.4, 0.3)), gma["body"], sub=2)
# rocking chair parented to grandma's root (floats with her)
chair = empty("chair", (0, 0, 0), gma["root"])
box("chair_seat", (0, 0.05, 0.62), (1.4, 1.2, 0.14), C["wood"], chair); box("chair_back", (0, 0.62, 1.5), (1.4, 0.14, 1.7), C["wood"], chair)
for sx in (-0.62, 0.62):
    box(f"chair_leg{sx}", (sx, 0.05, 0.3), (0.12, 1.0, 0.6), C["wood"], chair); box(f"chair_rock{sx}", (sx, 0.05, 0.04), (0.14, 1.6, 0.1), mat("woodD", (0.45, 0.26, 0.12)), chair)
    box(f"chair_arm{sx}", (sx, 0.0, 1.05), (0.14, 1.1, 0.12), C["wood"], chair)
box("chair_cush", (0, 0.05, 0.72), (1.2, 1.0, 0.1), mat("cush", (0.95, 0.35, 0.45)), chair)

CR_S = [(0.95, 0.25, 0.55), (0.98, 0.85, 0.2), (0.55, 0.3, 0.9), (0.2, 0.8, 0.5), (0.95, 0.5, 0.15), (0.3, 0.45, 0.95)]
HAIRS = [BROWNH, BLOND, BLKH, GINGER]; SKINS = [C["skin"], SKIN2, SKIN3, PALE]
crowd = []
for i, sc in enumerate(CR_S):
    kind = "kid" if i in (1, 3) else ("big" if i == 4 else "adult")
    if kind == "kid":
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat(f"crP{i}", (0.2, 0.25, 0.6)), SKINS[i % 4], shoe=BOOT2, scale=0.66, hs=1.2); face(q, "grin", big=1.2); hair(q, HAIRS[i % 4], "tuft")
    else:
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat(f"crP{i}", (0.15 + 0.1 * (i % 3), 0.15, 0.3)), SKINS[i % 4], shoe=BOOT2, scale=1.1 if kind == "big" else 1.0); face(q, "smile"); hair(q, HAIRS[i % 4], "fringe" if i % 2 else "short")
        if kind == "big":
            box(f"cr{i}_belly", (0, -0.2, 1.3), (1.2, 0.8, 0.95), mat(f"crS{i}", sc), q["body"]); box(f"cr{i}_beard", (0, -0.38, 0.17), (0.6, 0.06, 0.3), GINGER, q["head"])
            box(f"cr{i}_suspL", (-0.3, -0.61, 1.5), (0.1, 0.03, 1.0), RED, q["body"]); box(f"cr{i}_suspR", (0.3, -0.61, 1.5), (0.1, 0.03, 1.0), RED, q["body"])
    boots(q); q["kind"] = kind; crowd.append(q)
KIDS = [q for q in crowd if q["kind"] == "kid"]; BIG = crowd[4]

# ---------- helpers ----------
def text3d(name, body, loc, size, m, rot=(90, 0, 0), parent=None, extrude=0.03):
    bpy.ops.object.text_add(location=loc); tx = bpy.context.active_object; tx.name = name
    tx.data.body = body; tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"; tx.data.size = size; tx.data.extrude = extrude
    tx.rotation_euler = R(*rot); tx.data.materials.append(m)
    if parent: tx.parent = parent; tx.location = loc
    return tx

def cone(name, loc, r, h, mats, parent=None, n=12, base=0.0, r2=0.0, solid=0.03):
    """cone/frustum shell: ring r at z=base, ring r2 (0 = apex) at z=h"""
    if r2 <= 0:
        V = [(0, 0, h)] + [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), base) for i in range(n)]
        Fc = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    else:
        V = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), base) for i in range(n)] + [(r2 * math.cos(2 * math.pi * i / n), r2 * math.sin(2 * math.pi * i / n), h) for i in range(n)]
        Fc = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    fm = [i % len(mats) for i in range(n)]
    o = mesh_from(name, V, Fc, mats, fm)
    for pg in o.data.polygons: pg.use_smooth = True
    if solid: o.modifiers.new("sol", "SOLIDIFY").thickness = solid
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

def ring_into(V, Fc, c, R0, rt, n=14, m=6, rot=None, fm=None, mi=0):
    """torus (cereal ring)"""
    k = len(V); M = Euler(rot).to_matrix() if rot else None
    for i in range(n):
        a = 2 * math.pi * i / n
        for j in range(m):
            b = 2 * math.pi * j / m; rr = R0 + rt * math.cos(b); p = Vector((rr * math.cos(a), rr * math.sin(a), rt * math.sin(b)))
            if M: p = M @ p
            V.append((c[0] + p.x, c[1] + p.y, c[2] + p.z))
    for i in range(n):
        for j in range(m):
            i2, j2 = (i + 1) % n, (j + 1) % m; Fc.append((k + i * m + j, k + i2 * m + j, k + i2 * m + j2, k + i * m + j2))
    if fm is not None: fm += [mi] * (n * m)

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

# ---------- set: park with picnic table, playground dressing (south side gap x 18..48) ----------
TAB = (24.0, -9.4)
box("tab_top", (TAB[0], TAB[1], 1.15), (3.2, 1.5, 0.14), mat("tabT", (0.9, 0.3, 0.25)))
for sx in (-1.3, 1.3): box(f"tab_leg{sx}", (TAB[0] + sx, TAB[1], 0.55), (0.14, 1.3, 1.1), C["wood"])
for dy in (-1.25, 1.25): box(f"tab_bench{dy}", (TAB[0], TAB[1] + dy, 0.58), (3.0, 0.55, 0.12), C["wood"]); [box(f"tab_bl{dy}{sx}", (TAB[0] + sx, TAB[1] + dy, 0.28), (0.12, 0.45, 0.56), C["wood"]) for sx in (-1.2, 1.2)]
V = []; Fc = []; fm = []
for k in range(6): cube_into(V, Fc, (TAB[0] - 1.5 + k * 0.6, TAB[1], 1.23), (0.6, 1.5, 0.012), fm, k % 2)
mesh_from("tab_cloth", V, Fc, [WHT, mat("clothR", (1, 0.35, 0.35))], fm)
box("tab_juice", (TAB[0] + 0.9, TAB[1] - 0.2, 1.45), (0.25, 0.25, 0.42), mat("juice", (1, 0.6, 0.1), rough=0.1))
box("tab_box", (TAB[0] - 1.0, TAB[1] + 0.15, 1.6), (0.5, 0.25, 0.75), YEL); box("tab_boxl", (TAB[0] - 1.0, TAB[1] - 0.0, 1.65), (0.36, 0.02, 0.3), RED)
# cereal bowl + rings + milk (group floats)
bowl = empty("bowl", (TAB[0] + 0.05, TAB[1] - 0.25, 1.24)); bowl["dense"] = 1
cone("bowl_c", (0, 0, 0), 0.25, 0.32, [mat("bowlM", (0.3, 0.6, 1.0), rough=0.2)], bowl, n=20, r2=0.45, solid=0.04)
cyl("bowl_milk", (0, 0, 0.26), 0.41, 0.03, WHT, bowl, n=20)
RINGC = [mat("rg%d" % i, c, rough=0.4) for i, c in enumerate([(1, 0.3, 0.3), (1, 0.8, 0.1), (0.3, 0.8, 0.3), (0.6, 0.35, 1.0), (1, 0.5, 0.1)])]
V = []; Fc = []; fm = []; rr_ = random.Random(4)
for k in range(9): ring_into(V, Fc, (rr_.uniform(-0.25, 0.25), rr_.uniform(-0.25, 0.25), 0.3), 0.07, 0.03, 10, 6, (rr_.uniform(-0.4, 0.4), rr_.uniform(-0.4, 0.4), 0), fm, k % 5)
mesh_from("bowl_rings", V, Fc, RINGC, fm).parent = bowl
spoon = empty("spoon", OFF); spoon["dense"] = 1; cyl("spoon_h", (0, 0, 0), 0.03, 0.6, C["silver"], spoon, rot=(0, math.radians(90), 0), n=6); ball("spoon_b", (0.34, 0, 0), 0.08, C["silver"], spoon, sub=1, scale=(1.3, 1, 0.4))
# floating cereal cloud (released rings + milk blobs)
cer = empty("cer", OFF); cer["dense"] = 1; CER = []
for k in range(16):
    o = empty(f"cer{k}", (0, 0, 0), cer); o["dense"] = 1; V = []; Fc = []; fm = []
    if k % 4 == 3: ball(f"cerm{k}", (0, 0, 0), 0.09, WHT, o, sub=2, scale=(1, 1, 0.8))
    else: ring_into(V, Fc, (0, 0, 0), 0.08, 0.035, 10, 6, None, fm, k % 5); mesh_from(f"cerr{k}", V, Fc, RINGC, fm).parent = o
    CER.append((o, (rr_.uniform(-0.6, 0.6), rr_.uniform(-0.5, 0.5), rr_.uniform(0.2, 1.2)), rr_.uniform(0, 6)))
for i, (x, y) in enumerate([(19.0, -16), (30.0, -17.5), (44.0, -15), (21.5, -24), (35.5, -25), (47.0, -22), (16.5, -11), (49.5, -9.5)]): tree(f"trP{i}", x, y, 0.95 + 0.15 * (i % 3))
FLW = [mat("fl1", (1, 0.3, 0.5), emit=0.1), mat("fl2", (1, 0.85, 0.2)), mat("fl3", (0.6, 0.4, 1.0)), mat("fl4", (1, 1, 1))]
for i, (x, y) in enumerate([(20.0, -8.4), (28.6, -8.4), (41.0, -8.4), (45.0, -12.5)]):
    cyl(f"pl{i}", (x, y, 0.35), 0.6, 0.7, mat("pot", (0.85, 0.4, 0.25)), n=12); ball(f"plb{i}", (x, y, 0.85), 0.55, C["leaf2"], sub=2, scale=(1, 1, 0.6))
    for j in range(5): ball(f"plf{i}{j}", (x + 0.35 * math.cos(j * 1.26), y + 0.35 * math.sin(j * 1.26), 1.12), 0.12, FLW[(i + j) % 4], sub=1)
# flower beds along the north fences
V = []; Fc = []; fm = []
rf = random.Random(8)
for hx in range(-36, 84, 12):
    for k in range(14): cube_into(V, Fc, (hx - 3.3 + k * 0.5 + rf.uniform(-0.1, 0.1), 3.1 + rf.uniform(-0.15, 0.15), 0.25), (0.22, 0.22, 0.22), fm, k % 4)
mesh_from("flowerbeds", V, Fc, FLW, fm)
# bench + balloons + "LAUGH ZONE"-free signage: a fountain in the park
FN = (37.5, -17.5)
cyl("fount", (FN[0], FN[1], 0.35), 2.2, 0.7, mat("fstone", (0.85, 0.85, 0.9)), n=32); cyl("fount_w", (FN[0], FN[1], 0.66), 2.0, 0.06, mat("water", (0.35, 0.75, 1.0), rough=0.05, emit=0.2), n=32)
cyl("fount_p", (FN[0], FN[1], 1.3), 0.3, 1.4, mat("fstone", (0.85, 0.85, 0.9)), n=12); ball("fount_t", (FN[0], FN[1], 2.1), 0.45, mat("water", (0.35, 0.75, 1.0), rough=0.05, emit=0.2), sub=2, scale=(1, 1, 0.6))
BAL = [RED, mat("balY", (1, 0.85, 0.1), rough=0.15), mat("balB", (0.2, 0.55, 1.0), rough=0.15), mat("balP", (0.95, 0.4, 0.8), rough=0.15), mat("balG", (0.3, 0.9, 0.4), rough=0.15)]
for i, (x, y) in enumerate([(29.8, -7.6), (42.6, -7.6)]):
    box(f"bench{i}", (x, y, 0.5), (2.4, 0.7, 0.12), C["wood"]); box(f"benchb{i}", (x, y - 0.35, 0.85), (2.4, 0.1, 0.6), C["wood"])
    for sx in (-1.0, 1.0): box(f"benchl{i}{sx}", (x + sx, y, 0.25), (0.12, 0.6, 0.5), BLK)

# ---------- ice cream truck (group; the ice cream man rides inside) ----------
TRK = (34.5, -4.0, 0.0)
truck = empty("truck", TRK); truck["dense"] = 1
box("trk_body", (0.4, 0, 1.95), (4.6, 2.5, 2.7), WHT, truck); box("trk_cab", (-2.6, 0, 1.45), (1.6, 2.4, 1.9), mat("trkP", (1, 0.55, 0.75)), truck)
box("trk_ws", (-3.38, 0, 1.85), (0.06, 2.0, 0.8), C["win"], truck); box("trk_sw", (-2.6, -1.22, 1.85), (1.1, 0.06, 0.7), C["win"], truck)
box("trk_stripe", (0.4, -1.26, 1.0), (4.6, 0.04, 0.4), mat("trkP", (1, 0.55, 0.75)), truck); box("trk_stripe2", (0.4, -1.27, 0.75), (4.6, 0.04, 0.12), MINT, truck)
box("trk_hatch", (0.6, -1.255, 2.25), (2.6, 0.04, 1.3), mat("hatchD", (0.18, 0.12, 0.2)), truck)
box("trk_skirt", (0.6, -2.0, 1.05), (2.8, 0.5, 0.85), MINT, truck); box("trk_counter", (0.6, -2.0, 1.5), (2.9, 0.6, 0.12), mat("trkP", (1, 0.55, 0.75)), truck)
box("trk_awn", (0.6, -1.75, 3.45), (3.0, 0.9, 0.08), MINT, truck, rot=(math.radians(-14), 0, 0))
box("trk_bump", (-3.45, 0, 0.55), (0.2, 2.5, 0.3), C["silver"], truck)
for sx in (-2.6, 1.7):
    for sy in (-1.2, 1.2): cyl(f"trk_w{sx}{sy}", (sx, sy, 0.48), 0.48, 0.34, BLK, truck, rot=(math.pi / 2, 0, 0), n=16); cyl(f"trk_hub{sx}{sy}", (sx, sy * 1.15, 0.48), 0.2, 0.06, C["silver"], truck, rot=(math.pi / 2, 0, 0), n=12)
cone("trk_cone", (0.6, 0, 4.4), 0.75, -1.7, [mat("wafer", (0.85, 0.6, 0.3))], truck, n=14, base=0.0, solid=0.05)
ball("trk_scoop", (0.6, 0, 4.65), 0.85, PINK, truck, sub=3); ball("trk_cherry", (0.6, 0, 5.55), 0.2, RED, truck, sub=2)
for k, c in enumerate([PINK, MINT, YEL]): ball(f"trk_dot{k}", (-0.9 + k * 1.3, -1.27, 0.0 + 2.5 if False else 1.35), 0.16, c, truck, sub=1, scale=(1, 0.2, 1))
ice["root"].parent = truck                       # ice cream man: placed in truck-local coords
ICE_IN = (0.6, -1.5, 0.4)
handcone = empty("handcone", (0, 0, 0), ice["handR"]); cone("hc_c", (0, 0, 0), 0.16, -0.45, [mat("wafer", (0.85, 0.6, 0.3))], handcone, n=10, solid=0.02); ball("hc_s", (0, 0, 0.1), 0.2, MINT, handcone, sub=2)
handcone.rotation_euler = R(180, 0, 0); handcone.location = (0, 0, -0.05)

# ---------- grandma's porch (north house at x=36) ----------
PORCH = (36.0 - 1.6, 3.9, 0.0)
box("porch_deck", (36.0, 4.0, 0.12), (6.6, 2.2, 0.24), C["wood"])
for sx in (-3.0, 3.0): box(f"porch_post{sx}", (36.0 + sx, 3.1, 1.8), (0.2, 0.2, 3.4), WHT)
box("porch_roof", (36.0, 3.9, 3.55), (7.0, 2.6, 0.18), mat("roof1", ROOFS[1], rough=0.45))
box("porch_mat", (37.6, 3.6, 0.25), (1.0, 0.7, 0.03), mat("mat", (0.8, 0.3, 0.2)))
cyl("porch_pot", (38.9, 3.5, 0.55), 0.35, 0.6, mat("pot", (0.85, 0.4, 0.25)), n=12); ball("porch_potb", (38.9, 3.5, 1.0), 0.4, C["leaf2"], sub=2)

# ---------- the Grump Machine (group; Doctor Frown stands on top) ----------
grump = empty("grump", OFF); grump["dense"] = 1
gb = empty("grump_b", (0, 0, 0), grump)                 # body (shakes / tilts)
box("gm_body", (0, 0, 2.0), (5.2, 3.4, 2.6), GRUMP, gb); box("gm_top", (0.4, 0, 3.45), (3.6, 2.8, 0.3), GRUMP2, gb)
box("gm_face", (-2.62, 0, 2.0), (0.06, 3.0, 2.2), GRUMP2, gb)
for sy in (-0.75, 0.75):
    box(f"gm_eye{sy}", (-2.68, sy, 2.55), (0.06, 0.7, 0.32), GLOW, gb, rot=(math.radians(-22 if sy < 0 else 22), 0, 0))
V = []; Fc = []
for k in range(9):
    a = math.pi * (k / 8); cube_into(V, Fc, (-2.69, 1.1 * math.cos(a), 1.25 + 0.35 * math.sin(a)), (0.06, 0.3, 0.14))
mesh_from("gm_frown", V, Fc, [GLOW]).parent = gb
for sy in (-1.8, 1.8):
    box(f"gm_tread{sy}", (0, sy, 0.6), (5.6, 0.7, 1.2), BLK, grump)
    for k in range(5): cyl(f"gm_wh{sy}{k}", (-2.2 + k * 1.1, sy * 1.2, 0.6), 0.45, 0.1, BOOT, grump, rot=(math.pi / 2, 0, 0), n=12)
cyl("gm_pipe", (1.6, 0, 4.5), 0.35, 2.0, BOOT, gb, n=14)
funnel = empty("funnel", (1.6, 0, 5.5), gb)
cone("gm_fun", (0, 0, 0), 0.4, 1.6, [mat("funM", (0.55, 0.5, 0.65), rough=0.2), GRUMP2], funnel, n=16, r2=1.6, solid=0.08)
cyl("gm_funin", (0, 0, 1.2), 1.15, 0.05, BLK, funnel, n=16)
for sx in (-1.6, -0.4): cyl(f"gm_ex{sx}", (sx, 1.2, 4.0), 0.2, 1.0, BOOT2, gb, n=10)
text3d("gm_sign", "GRUMP-O-MATIC", (0.2, -1.73, 2.2), 0.45, mat("gmS", (1, 0.85, 0.2), emit=0.5), rot=(90, 0, 0), parent=gb, extrude=0.04)
box("gm_seat", (1.0, 0, 3.75), (1.2, 1.4, 0.3), RED, gb)
box("gm_lever", (0.3, 1.0, 4.2), (0.1, 0.1, 0.9), BLK, gb, rot=(0, math.radians(20), 0)); ball("gm_knob", (0.15, 1.0, 4.65), 0.13, RED, gb, sub=1)
doc["root"].parent = gb                              # Doctor Frown: placed in machine-local coords
DOC_ON = (-0.2, 0, 3.6)

# ---------- giggle bubbles (sucked into the funnel / burst back out) ----------
gig = empty("gig", OFF); gig["dense"] = 1; GIGS = []
rg = random.Random(12)
for k in range(30):
    o = ball(f"gig{k}", (0, 0, 0), rg.uniform(0.22, 0.42), GIG[k % 6], gig, sub=2); o["dense"] = 1; o.visible_shadow = False
    for sx in (-0.35, 0.35): box(f"gige{k}{sx}", (sx * o.dimensions.x, -0.9 * o.dimensions.x / 2, 0.12 * o.dimensions.x), (0.08 * o.dimensions.x, 0.02, 0.16 * o.dimensions.x), BLK, o)
    box(f"gigm{k}", (0, -0.9 * o.dimensions.x / 2, -0.12 * o.dimensions.x), (0.36 * o.dimensions.x, 0.02, 0.07 * o.dimensions.x), BLK, o)
    GIGS.append((o, (rg.uniform(-12, 12), rg.uniform(-6, 8), rg.uniform(0.8, 7)), rg.uniform(0, 6)))

# ---------- the moon (daytime moon over the south sky) ----------
MOONP = (32.0, -150.0, 62.0)
moon = empty("moon", MOONP); moon["dense"] = 1
ball("moon_b", (0, 0, 0), 15.0, MOON, moon, sub=4)
for k, (x, z, r) in enumerate([(-8, 7, 2.6), (7, 9, 1.8), (9, -6, 2.4), (-10, -5, 1.6), (2, 12, 1.2), (-4, -11, 1.9)]):
    ball(f"moon_cr{k}", (x, 15.0 - 0.9 - 0.25 * r * 0 - (x * x + z * z) / 30.0, z), r, MOON2, moon, sub=2, scale=(1, 0.25, 1))
MF = {}
MF["sleep"] = [box(f"moon_se{sx}", (sx, 14.75, 2.0), (3.0, 0.4, 0.5), BLK, moon) for sx in (-4.2, 4.2)] + [box("moon_sm", (0, 14.9, -3.6), (2.4, 0.4, 0.45), BLK, moon)]
MF["laugh"] = [box(f"moon_le{sx}{j}", (sx + d, 14.7, 2.3 + 0.6 * abs(d) * -0.5), (1.6, 0.4, 0.45), BLK, moon, rot=(0, math.radians(r), 0)) for sx in (-4.2, 4.2) for j, (d, r) in enumerate(((-0.75, -28), (0.75, 28)))] + \
    [box("moon_lm", (0, 14.6, -3.9), (5.2, 0.5, 3.2), mat("moonM", (0.35, 0.05, 0.1)), moon), box("moon_lt", (0, 14.65, -4.9), (3.2, 0.6, 1.0), mat("tongue", (0.95, 0.35, 0.4)), moon),
     box("moon_ltt", (0, 14.6, -2.55), (4.6, 0.6, 0.5), WHT, moon)]
for o in MF["sleep"] + MF["laugh"]: o.visible_shadow = False
for o in moon.children: o.visible_shadow = False
mcheek = [ball(f"moon_ch{sx}", (sx, 13.0, -1.2), 1.6, PINKC, moon, sub=2, scale=(1, 0.25, 0.7)) for sx in (-7.5, 7.5)]
vis(MF["laugh"], 0, False); vis(MF["sleep"], 0, True)

CAST = [ollie, bis, doc, ice, gma] + crowd
for i, q in enumerate(CAST): blinks(q, 11 + i); idle(q, 31 + i)
