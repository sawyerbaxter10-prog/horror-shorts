
# ---------- palette ----------
TEAL = mat("jaceS", (0.05, 0.72, 0.78)); PURPP = mat("jaceP", (0.42, 0.18, 0.78)); BLKH = mat("blkh", (0.05, 0.04, 0.03))
RED = mat("red", (0.9, 0.08, 0.1)); WHT = mat("wht", (0.97, 0.97, 0.95)); BLK = mat("blkc", (0.04, 0.04, 0.05))
COACH = mat("beanS", (0.2, 0.32, 0.95)); BROWNH = mat("brownh", (0.35, 0.18, 0.06)); GINGER = mat("ginger", (0.95, 0.45, 0.1))
SUIT = mat("chewS", (0.08, 0.42, 0.28)); CAPER = mat("capeR", (0.85, 0.05, 0.12)); PALE = mat("pale", (1.0, 0.86, 0.75))
SKIN2 = mat("skin2", (0.68, 0.45, 0.3)); SKIN3 = mat("skin3", (0.42, 0.26, 0.16)); BLOND = mat("blond", (1.0, 0.82, 0.35))
GRAYH = mat("grayh", (0.86, 0.86, 0.9)); LAV = mat("lav", (0.7, 0.55, 0.95)); PINKC = mat("pinkc", (1.0, 0.6, 0.75))
GUM = mat("gum", (1.0, 0.36, 0.68), rough=0.16, emit=0.12, ecol=(1.0, 0.4, 0.7), spec=0.8)
GUM2 = mat("gum2", (0.98, 0.25, 0.58), rough=0.2, spec=0.7)
CHGUM = mat("chgum", (0.55, 0.25, 0.95), rough=0.16, emit=0.1, ecol=(0.6, 0.3, 1.0), spec=0.8)   # the Count's purple bubble

# ---------- cast ----------
jace = char("jace", TEAL, PURPP, SKIN2, shoe=mat("shoeW", (0.95, 0.95, 0.95))); face(jace, "smile"); hair(jace, BLKH, "short")
for k, (x, z) in enumerate([(-0.25, 0.9), (0.0, 0.95), (0.25, 0.9), (-0.12, 0.98), (0.14, 0.99)]):
    ball(f"jace_curl{k}", (x, 0.02, z), 0.17, BLKH, jace["head"], sub=1)
box("jace_band", (0, 0, 0.66), (0.78, 0.74, 0.1), RED, jace["head"])
box("jace_hood", (0, 0.33, 1.98), (0.9, 0.2, 0.3), TEAL, jace["body"]); box("jace_pocket", (0, -0.27, 1.25), (0.62, 0.04, 0.28), mat("jaceS2", (0.03, 0.6, 0.66)), jace["body"])
for sx in (-0.12, 0.12): box(f"jace_str{sx}", (sx, -0.27, 1.75), (0.04, 0.03, 0.3), WHT, jace["body"])

bean = char("bean", COACH, COACH, PALE, shoe=RED, scale=0.68, hs=1.18); face(bean, "grin", big=1.3); hair(bean, BROWNH, "fringe")
for sx in (-0.45, 0.45): ball(f"bean_bun{sx}", (sx, 0.08, 0.7), 0.2, BROWNH, bean["head"], sub=2)
box("bean_cap", (0, 0.03, 0.82), (0.8, 0.76, 0.14), RED, bean["head"]); box("bean_capb", (0, 0.5, 0.77), (0.55, 0.32, 0.05), RED, bean["head"])
for sx in (-0.52, 0.52): box(f"bean_stripe{sx}", (sx * 0.98, 0, 1.5), (0.04, 0.54, 1.0), WHT, bean["body"])
cyl("bean_whistle", (0.18, -0.3, 1.7), 0.08, 0.18, C["silver"], bean["body"], rot=R(0, 90, 0), n=10)
box("bean_cord", (0.0, -0.27, 1.88), (0.42, 0.03, 0.03), RED, bean["body"])
for sx in (-0.2, 0.2): box(f"bean_frk{sx}", (sx, -0.364, 0.33), (0.05, 0.01, 0.05), mat("freck", (0.85, 0.45, 0.35)), bean["head"])
clip = empty("clip", (0, 0, 0), bean["handL"]); box("clip_b", (0, -0.25, -0.1), (0.55, 0.06, 0.7), mat("clipB", (0.6, 0.38, 0.18)), clip)
box("clip_p", (0, -0.29, -0.12), (0.45, 0.02, 0.5), WHT, clip); box("clip_c", (0, -0.3, 0.22), (0.25, 0.05, 0.1), C["silver"], clip)

count = char("count", SUIT, BLK, PALE, shoe=BLK, scale=1.12); face(count, "smug"); hair(count, BLKH)
box("count_peak", (0, -0.33, 0.68), (0.16, 0.06, 0.22), BLKH, count["head"], rot=(0, math.radians(45), 0))
box("count_capeB", (0, 0.32, 1.15), (1.3, 0.1, 1.9), BLK, count["body"]); box("count_capeL", (0, 0.27, 1.15), (1.22, 0.04, 1.8), CAPER, count["body"])
for sx in (-0.42, 0.42): box(f"count_col{sx}", (sx, 0.1, 2.25), (0.3, 0.5, 0.6), CAPER, count["body"], rot=(0, math.radians(-20 if sx < 0 else 20), 0))
cyl("count_medal", (0, -0.29, 1.6), 0.16, 0.04, C["gold"], count["body"], rot=R(90, 0, 0)); box("count_chain", (0, -0.27, 1.82), (0.5, 0.03, 0.05), C["gold"], count["body"])
box("count_goat", (0, -0.37, 0.07), (0.14, 0.04, 0.16), BLKH, count["head"])

teach = char("teach", LAV, mat("teachP", (0.25, 0.2, 0.4)), SKIN3); face(teach, "neutral"); hair(teach, mat("teachH", (0.12, 0.07, 0.04)))
ball("teach_bun", (0, 0.25, 0.95), 0.22, mat("teachH", (0.12, 0.07, 0.04)), teach["head"], sub=2)
for sx in (-0.16, 0.16): box(f"teach_gl{sx}", (sx, -0.375, 0.45), (0.24, 0.02, 0.22), C["black"], teach["head"]); box(f"teach_gli{sx}", (sx, -0.385, 0.45), (0.18, 0.02, 0.16), mat("glass", (0.8, 0.95, 1.0), rough=0.05), teach["head"])
hw = empty("hw", (0, 0, 0), teach["handR"]); box("hw_p", (0, -0.25, -0.15), (0.6, 0.02, 0.8), WHT, hw)
for k in range(4): box(f"hw_l{k}", (0, -0.265, 0.1 - k * 0.15), (0.45, 0.01, 0.04), mat("ink", (0.2, 0.3, 0.8)), hw)

# shadowy stranger inside the cliffhanger bubble (no face, glowing eyes)
SHD = mat("shadowM", (0.02, 0.02, 0.03), rough=0.6)
stranger = char("strg", SHD, SHD, SHD, shoe=SHD, scale=1.0)
EYEG = mat("eyeglow", (1.0, 1.0, 0.85), emit=6.0)
strg_eyes = [box(f"strg_eye{sx}", (sx, -0.362, 0.45), (0.16, 0.03, 0.09), EYEG, stranger["head"]) for sx in (-0.16, 0.16)]
stranger["faces"] = {}; stranger["mouths"] = []

CR_S = [(0.95, 0.25, 0.55), (0.98, 0.85, 0.2), (0.55, 0.3, 0.9), (0.2, 0.8, 0.5), (0.95, 0.5, 0.15), (0.3, 0.45, 0.95), (0.9, 0.2, 0.25), (0.2, 0.7, 0.95)]
HAIRS = [BROWNH, BLOND, BLKH, GINGER]
SKINS = [C["skin"], SKIN2, SKIN3, PALE]
crowd = []
for i, sc in enumerate(CR_S):
    kind = "gran" if i in (1, 4) else ("baby" if i in (2, 6) else "adult")
    if kind == "baby":
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat(f"crS{i}", sc), SKINS[i % 4], shoe=mat(f"crS{i}", sc), scale=0.5, hs=1.4); face(q, "smile", big=1.2)
        box(f"cr{i}_tuft", (0, 0, 0.8), (0.14, 0.14, 0.22), BLOND, q["head"])
    elif kind == "gran":
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat("granP", (0.45, 0.35, 0.55)), SKINS[(i + 1) % 4], scale=0.9); face(q, "smile"); hair(q, GRAYH)
        ball(f"cr{i}_bun", (0, 0.2, 0.95), 0.24, GRAYH, q["head"], sub=2)
        for sx in (-0.16, 0.16):
            for dx, dz, ww, hh in ((0, 0.11, 0.24, 0.03), (0, -0.11, 0.24, 0.03), (-0.11, 0, 0.03, 0.22), (0.11, 0, 0.03, 0.22)):
                box(f"cr{i}_gl{sx}{dx}{dz}", (sx + dx, -0.38, 0.45 + dz), (ww, 0.02, hh), C["gold"], q["head"])
    else:
        q = char(f"cr{i}", mat(f"crS{i}", sc), mat(f"crP{i}", (0.15 + 0.1 * (i % 3), 0.15, 0.3)), SKINS[i % 4]); face(q, "smile"); hair(q, HAIRS[i % 4], "fringe" if i % 2 else "short")
    q["kind"] = kind; crowd.append(q)
GRANS = [q for q in crowd if q["kind"] == "gran"]; BABIES = [q for q in crowd if q["kind"] == "baby"]

# ---------- Mister Waffles (dog) ----------
TAN = mat("tan", (0.85, 0.58, 0.3)); TAN2 = mat("tan2", (0.6, 0.36, 0.16))
dog = dict(name="dog"); dog["root"] = empty("dog", OFF); dog["body"] = empty("dog_body", (0, 0, 0), dog["root"])
box("dog_torso", (0, 0, 0.75), (0.7, 1.4, 0.6), TAN, dog["body"])
dog["head"] = empty("dog_headp", (0, -0.75, 1.05), dog["body"])
box("dog_head", (0, -0.15, 0.15), (0.62, 0.6, 0.55), TAN, dog["head"]); box("dog_snout", (0, -0.5, 0.02), (0.36, 0.3, 0.28), mat("tan3", (0.97, 0.85, 0.65)), dog["head"])
box("dog_nose", (0, -0.66, 0.1), (0.14, 0.04, 0.1), C["black"], dog["head"])
for sx in (-0.15, 0.15):
    box(f"dog_eye{sx}", (sx, -0.452, 0.25), (0.09, 0.03, 0.12), C["black"], dog["head"]); box(f"dog_eyew{sx}", (sx + 0.02, -0.47, 0.28), (0.035, 0.01, 0.04), WHITE, dog["head"])
    box(f"dog_ear{sx}", (sx * 2.2, -0.05, 0.15), (0.12, 0.3, 0.45), TAN2, dog["head"], rot=(0, math.radians(-15 if sx < 0 else 15), 0))
dog_tongue = box("dog_tongue", (0.05, -0.62, -0.15), (0.13, 0.05, 0.18), mat("tongue", (0.95, 0.35, 0.4)), dog["head"])
dog["tail"] = empty("dog_tailp", (0, 0.68, 0.95), dog["body"]); box("dog_tail", (0, 0.15, 0.25), (0.14, 0.14, 0.55), TAN2, dog["tail"], rot=(math.radians(-30), 0, 0))
box("dog_collar", (0, -0.62, 0.92), (0.66, 0.2, 0.62), RED, dog["body"])
for k, (sx, sy) in enumerate([(-0.22, -0.5), (0.22, -0.5), (-0.22, 0.5), (0.22, 0.5)]):
    lp = empty(f"dog_leg{k}", (sx, sy, 0.55), dog["body"]); box(f"dog_legm{k}", (0, 0, -0.27), (0.2, 0.2, 0.55), TAN, lp); dog[f"leg{k}"] = lp
# pink gum coat (shown after bubble three)
dcoat = empty("dog_coat", (0, 0, 0), dog["body"]); dcoat["dense"] = 1
box("dogc_t", (0, 0, 0.78), (0.78, 1.48, 0.62), GUM, dcoat)
dcoat_h = empty("dog_coath", (0, 0, 0), dog["head"]); dcoat_h["dense"] = 1
box("dogc_h", (0, -0.1, 0.22), (0.68, 0.6, 0.45), GUM, dcoat_h)
for k in range(5): ball(f"dogc_d{k}", (-0.3 + 0.15 * k, -0.35 + 0.17 * (k % 3), 0.5), 0.12, GUM, dcoat, sub=1, scale=(1, 1, 1.6))
put_ = None
def dog_put(t, loc, rz=0.0): dkey(dog["root"], F(t), loc, (0, 0, rz))
def dog_trot(t0, t1, a, b, rz, step=0.18):
    T = t1 - t0
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; u = clamp01((t - t0) / T); s = u * u * (3 - 2 * u) if T > 0.8 else u
        dkey(dog["root"], f, lerp(a, b, s), (0, 0, rz))
        ph = (t - t0) / step * math.pi; w = min(1, (t - t0) / 0.2, (t1 - t) / 0.2); w = max(0, w)
        for k, sg in enumerate((1, -1, -1, 1)):
            o = dog[f"leg{k}"]; o.rotation_euler = R(35 * math.sin(ph) * sg * w, 0, 0); o.keyframe_insert("rotation_euler", frame=f)
        bd = dog["body"]; bd.location = (0, 0, 0.06 * abs(math.sin(ph)) * w); bd.keyframe_insert("location", frame=f)
def dog_wag(t0, t1, amp=35, per=0.22):
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; o = dog["tail"]; o.rotation_euler = R(0, amp * math.sin(2 * math.pi * t / per), 0); o.keyframe_insert("rotation_euler", frame=f)
osc(dog["head"], "rotation_euler", 2, 0.06, 2.7, 1.0); osc(dog["body"], "location", 2, 0.012, 1.1, 0.3)
dkey(dog["root"], 1, OFF, (0, 0, 0))

CAST = [jace, bean, count, teach, stranger] + crowd
for i, q in enumerate(CAST): put(q, 0, OFF); idle(q, i)
for i, q in enumerate([jace, bean, count, teach] + crowd): blinks(q, i * 7 + 1)

# ---------- bubbles ----------
def mouth_bubble(p, name, m=GUM):
    """empty on the mouth; scale s = bubble radius (sphere grows outward from the lips)"""
    e = empty(name, (0, -0.36, 0.22), p["head"]); e["dense"] = 1
    ball(name + "_m", (0, -0.92, 0), 1.0, m, e, sub=3); dkey(e, 1, None, None, (0.001,) * 3)
    return e
jb = mouth_bubble(jace, "jbub"); bb = mouth_bubble(bean, "bbub")
crowd_b = [mouth_bubble(q, f"cbub{i}") for i, q in enumerate(crowd)]
dog_b = empty("dbub", (0, -0.55, 0.0), dog["head"]); dog_b["dense"] = 1; ball("dbub_m", (0, -0.92, 0), 1.0, GUM, dog_b, sub=3); dkey(dog_b, 1, None, None, (0.001,) * 3)
# face splat + pink eyebrows on Jace
splat = empty("splat", (0, 0, 0), jace["head"]); splat["dense"] = 1
box("splat_f", (0, -0.385, 0.38), (0.8, 0.05, 0.62), GUM, splat)
for k, (x, z) in enumerate([(-0.3, 0.05), (0.05, 0.0), (0.28, 0.08), (-0.1, 0.72), (0.3, 0.7)]): ball(f"splat_b{k}", (x, -0.4, z), 0.12, GUM, splat, sub=1, scale=(1, 0.5, 1.5))
brows = empty("pbrows", (0, 0, 0), jace["head"]); brows["dense"] = 1
for sx in (-0.16, 0.16): box(f"pbrow{sx}", (sx, -0.37, 0.62), (0.22, 0.04, 0.08), GUM, brows)
# free bubbles (big ones): empty with unit sphere, scale = radius
def free_bubble(name, m=GUM):
    e = empty(name, OFF); e["dense"] = 1; ball(name + "_m", (0, 0, 0), 1.0, m, e, sub=4); return e
big1 = free_bubble("big1"); bigC = free_bubble("bigC", CHGUM); bigT = free_bubble("bigT")
GLASSG = mat("glassgum", (1.0, 0.45, 0.75), rough=0.08, spec=0.9)
nt_ = GLASSG.node_tree.nodes.get("Principled BSDF"); nt_.inputs["Alpha"].default_value = 0.42
nt_.inputs["Emission Color"].default_value = (1.0, 0.5, 0.8, 1); nt_.inputs["Emission Strength"].default_value = 0.25
try: GLASSG.surface_render_method = "BLENDED"
except Exception: GLASSG.blend_method = "BLEND"
try: GLASSG.use_backface_culling = False
except Exception: pass
bigX = free_bubble("bigX", GLASSG)
for o in bigX.children: o.visible_shadow = False
# gum ball everyone sticks together (held by Jace)
gball = empty("gball", (0, 0, 0), jace["handR"]); gball["dense"] = 1; ball("gball_m", (0.74, -0.35, 0.05), 0.55, GUM, gball, sub=2, scale=(1, 1, 0.9))
dkey(gball, 1, None, None, (0.001,) * 3)
# goo blobs on the Count + machine after his bubble pops
GOO = []
def goo_on(parent, pts, base="goo"):
    e = empty(base, (0, 0, 0), parent); e["dense"] = 1
    for k, (x, y, z, r) in enumerate(pts): ball(f"{base}_{k}", (x, y, z), r, CHGUM, e, sub=2, scale=(1, 1, 0.75))
    dkey(e, 1, None, None, (0.001,) * 3); GOO.append(e); return e
goo_c = goo_on(count["body"], [(0, -0.3, 1.5, 0.55), (0.4, -0.2, 2.0, 0.4), (-0.45, -0.2, 1.1, 0.42), (0.1, -0.25, 0.7, 0.45), (-0.3, -0.25, 2.1, 0.35)], "gooc")
goo_h = goo_on(count["head"], [(0.15, -0.3, 0.85, 0.4), (-0.25, -0.2, 0.75, 0.3), (0.3, -0.1, 0.3, 0.22)], "gooh")
goo_a = goo_on(count["armR"], [(0, -0.1, -0.6, 0.35)], "gooa")
# golden keys
keys = empty("keys", (0, 0, 0), jace["handR"]); keys["dense"] = 1
KG = mat("keygold", (1.0, 0.75, 0.15), rough=0.18, emit=0.25)
cyl("keys_ring", (0, -0.1, -0.25), 0.2, 0.05, KG, keys, rot=R(90, 0, 0), n=16)
for k, ax in enumerate((-0.12, 0.14)):
    kk = empty(f"key{k}", (ax, -0.12, -0.45), keys); kk.rotation_euler = R(0, math.radians(-20 + 40 * k), 0)
    box(f"key{k}_s", (0, 0, -0.35), (0.08, 0.05, 0.7), KG, kk); box(f"key{k}_t", (0.1, 0, -0.62), (0.14, 0.05, 0.08), KG, kk); box(f"key{k}_t2", (0.1, 0, -0.45), (0.1, 0.05, 0.07), KG, kk)
    cyl(f"key{k}_h", (0, 0, 0.05), 0.13, 0.05, KG, kk, rot=R(90, 0, 0), n=12)
dkey(keys, 1, None, None, (0.001,) * 3); dkey(clip, 1, None, None, (0.001,) * 3); dkey(hw, 1, None, None, (0.001,) * 3)
for o in (splat, brows, dcoat, dcoat_h): dkey(o, 1, None, None, (0.001,) * 3)

# sparkle star bursts (pop on big moments)
SPK = mat("spark", (1, 0.9, 0.3), emit=8)
def sparkle(name, t, loc, s=1.0, n=8):
    e = empty(name, OFF); e["dense"] = 1
    for k in range(n):
        a = 2 * math.pi * k / n; box(f"{name}_{k}", (math.cos(a) * 0.9, 0, math.sin(a) * 0.9), (0.18, 0.05, 0.18), SPK, e, rot=(0, a + 0.78, 0))
    dkey(e, F(t) - 1, OFF, None, (0.01,) * 3)
    for f in range(F(t), F(t + 0.45) + 1):
        u = ((f - 1) / FPS - t) / 0.45; dkey(e, f, loc, (0, math.radians(90 * u), 0), (s * (0.3 + 1.2 * eout(u)) * (1 - u ** 3),) * 3)
    dkey(e, F(t + 0.45) + 1, OFF, None, (0.01,) * 3)
# pink pop burst: little gum droplets flying out from a point
def burst(name, t, loc, s=1.0, n=10, m=GUM, dur=0.5):
    e = empty(name, OFF); e["dense"] = 1; rb = random.Random(len(name) * 7 + int(t * 10)); bl = []
    for k in range(n):
        d = Vector((rb.uniform(-1, 1), rb.uniform(-1, 1), rb.uniform(-0.3, 1))).normalized()
        o = ball(f"{name}_{k}", (0, 0, 0), 0.12 * rb.uniform(0.7, 1.4), m, e, sub=1); bl.append((o, d))
    dkey(e, F(t) - 1, OFF, None, (0.01,) * 3)
    for f in range(F(t), F(t + dur) + 1):
        u = ((f - 1) / FPS - t) / dur; dkey(e, f, loc, None, (s,) * 3)
    dkey(e, F(t + dur) + 1, OFF, None, (0.01,) * 3)
    for o, d in bl:
        o["dense"] = 1
        for f in range(F(t), F(t + dur) + 1):
            u = ((f - 1) / FPS - t) / dur; r = 2.2 * eout(u)
            dkey(o, f, (d.x * r, d.y * r, d.z * r - 1.2 * u * u), None, (max(0.001, 1 - u ** 2),) * 3)

def text3d(name, body, loc, size, m, rot=(90, 0, 0), parent=None, extrude=0.03):
    bpy.ops.object.text_add(location=loc); tx = bpy.context.active_object; tx.name = name
    tx.data.body = body; tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"; tx.data.size = size; tx.data.extrude = extrude
    tx.rotation_euler = R(*rot); tx.data.materials.append(m)
    if parent: tx.parent = parent; tx.location = loc
    return tx

# ---------- set: plaza + candy factory ----------
CP = (28.0, -14.5); FT = (36.5, -15.5); FAC = (33.0, -32.5); FRONT = -27.9; CAFE = (19.0, -11.5); WT = (52.5, -6.0)
box("plaza", (33, -17, 0.03), (30, 21, 0.06), C["plaza"])
V = []; Fc = []
for x in range(19, 48, 2):
    for y in range(-27, -7, 2): cube_into(V, Fc, (x, y, 0.065), (1.84, 1.84, 0.01))
mesh_from("plazatiles", V, Fc, [mat("tile", (0.97, 0.85, 0.62), rough=0.45)])
# factory: striped walls, big doors, lollipop + candy on the roof, chimneys
FW = mat("facW", (1.0, 0.75, 0.85)); FS = mat("facS", (0.98, 0.98, 0.98)); FR = mat("facR", (0.75, 0.15, 0.45), rough=0.3)
box("fac", (FAC[0], FAC[1], 4.5), (17, 9, 9), FW)
for i in range(9):
    x = FAC[0] - 8 + i * 2
    if abs(x - FAC[0]) > 2.2: box(f"facst{i}", (x, FRONT + 0.06, 4.5), (0.9, 0.12, 9.0), FS)
box("fac_roof", (FAC[0], FAC[1], 9.15), (17.6, 9.6, 0.3), FR)
for i in range(12): ball(f"fac_scal{i}", (FAC[0] - 8.25 + i * 1.5, FRONT + 0.25, 8.85), 0.75, FR, sub=2, scale=(1, 0.4, 0.6))
box("fac_doorframe", (FAC[0], FRONT + 0.08, 2.4), (4.6, 0.14, 4.8), mat("facDF", (0.55, 0.1, 0.35)))
box("fac_dark", (FAC[0], FRONT + 0.12, 2.1), (3.8, 0.1, 4.2), mat("facIn", (0.05, 0.02, 0.06), rough=0.9))
DOORS = []
for sx in (-1, 1):
    hg = empty(f"fdoor{sx}", (FAC[0] + 1.9 * sx, FRONT + 0.22, 0.0)); hg["dense"] = 1
    box(f"fdoor{sx}_m", (-0.95 * sx, 0, 2.1), (1.88, 0.16, 4.2), mat("facD", (0.95, 0.85, 0.2), rough=0.3), hg)
    for k in range(3): box(f"fdoor{sx}_r{k}", (-0.95 * sx, -0.09, 0.9 + k * 1.3), (1.6, 0.04, 0.14), mat("facDR", (0.85, 0.5, 0.1)), hg)
    cyl(f"fdoor{sx}_k", (-1.7 * sx, -0.14, 2.0), 0.12, 0.1, C["silver"], hg, rot=R(90, 0, 0), n=10)
    DOORS.append(hg); dkey(hg, 1, None, (0, 0, 0))
box("fac_lock", (FAC[0], FRONT + 0.34, 2.0), (0.5, 0.12, 0.6), C["gold"]); FLOCK = bpy.data.objects["fac_lock"]
GOLDT = mat("goldtext", (1.0, 0.8, 0.2), rough=0.2, emit=0.3)
box("fac_signb", (FAC[0], FRONT + 0.2, 6.6), (10.5, 0.2, 1.7), mat("signB", (0.12, 0.25, 0.75)))
box("fac_signr", (FAC[0], FRONT + 0.15, 6.6), (10.9, 0.12, 2.0), FS)
text3d("fac_txt", "CANDY FACTORY", (FAC[0], FRONT + 0.32, 6.6), 1.15, GOLDT, rot=(90, 0, 180))
for i, x in enumerate((FAC[0] - 7, FAC[0] + 7)):
    for k in range(3):
        box(f"facw{i}{k}", (x + (k - 1) * 1.6 + (0.8 if i == 0 else -0.8), FRONT + 0.1, 3.0), (1.1, 0.1, 1.3), C["win"])
        box(f"facwf{i}{k}", (x + (k - 1) * 1.6 + (0.8 if i == 0 else -0.8), FRONT + 0.07, 3.0), (1.3, 0.08, 1.5), FS)
# giant lollipop on the roof
cyl("lolli_s", (FAC[0] + 5.5, FAC[1] - 1, 12.0), 0.22, 6.0, FS, n=10)
LOLC = [mat("lol1", (1.0, 0.2, 0.45), rough=0.15), mat("lol2", (1.0, 0.95, 0.95), rough=0.15), mat("lol3", (0.2, 0.75, 1.0), rough=0.15)]
for k in range(4): cyl(f"lolli_d{k}", (FAC[0] + 5.5, FAC[1] - 1, 16.0), 2.6 - 0.62 * k, 0.6 + 0.02 * k, LOLC[k % 3], rot=R(90, 0, 0), n=28)
# wrapped candy on the roof
cyl("candy_c", (FAC[0] - 4.5, FAC[1] + 0.5, 10.6), 1.0, 2.4, mat("candyY", (1.0, 0.75, 0.1), rough=0.15), rot=R(0, 90, 0), n=20)
for sx in (-1, 1): bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.9, depth=1.0, location=(FAC[0] - 4.5 + sx * 1.7, FAC[1] + 0.5, 10.6), rotation=(0, math.radians(-90 * sx), 0)); bpy.context.active_object.data.materials.append(mat("candyY", (1.0, 0.75, 0.1)))
# chimneys with pink puff balls
for i, x in enumerate((FAC[0] - 1.5, FAC[0] + 1.5)):
    cyl(f"chim{i}", (x, FAC[1] + 2.5, 11.0), 0.6, 3.6, mat("chimM", (0.6, 0.5, 0.95)), n=14)
    for k in range(3):
        o = ball(f"puff{i}_{k}", (x + 0.3 * k, FAC[1] + 2.5, 13.4 + 1.1 * k), 0.6 + 0.25 * k, GUM, sub=2); o.visible_shadow = False
        osc(o, "location", 2, 0.25, 2.2 + 0.4 * k, i + k); osc(o, "location", 0, 0.2, 3.1, k)
# fountain
cyl("ft_basin", (FT[0], FT[1], 0.35), 2.3, 0.7, mat("ftS", (0.9, 0.9, 0.95)), n=28)
cyl("ft_water", (FT[0], FT[1], 0.62), 2.05, 0.1, mat("water", (0.25, 0.65, 1.0), rough=0.05, emit=0.15), n=28)
cyl("ft_col", (FT[0], FT[1], 1.3), 0.3, 1.6, mat("ftS", (0.9, 0.9, 0.95)), n=12)
cyl("ft_bowl", (FT[0], FT[1], 2.1), 0.95, 0.25, mat("ftS", (0.9, 0.9, 0.95)), n=20)
for k in range(6):
    a = k * math.pi / 3; o = ball(f"ft_jet{k}", (FT[0] + 0.9 * math.cos(a), FT[1] + 0.9 * math.sin(a), 1.6), 0.13, mat("water", (0.25, 0.65, 1.0)), sub=1, scale=(1, 1, 2.5))
    osc(o, "location", 2, 0.06, 0.6, k)
FTZ = 0.7
# contest podium spot with banner
cyl("cp_mat", (CP[0], CP[1], 0.09), 1.4, 0.06, mat("cpM", (0.95, 0.25, 0.55), rough=0.3), n=24)
for sx in (-3.2, 3.2): box(f"banp{sx}", (CP[0] + sx, -9.5, 2.6), (0.18, 0.18, 5.2), FS)
box("ban_b", (CP[0], -9.5, 4.6), (6.4, 0.12, 1.1), mat("banB", (1.0, 0.35, 0.6)))
text3d("ban_txt", "BUBBLE CONTEST", (CP[0], -9.6, 4.6), 0.62, mat("banT", (1, 1, 1), emit=0.3), rot=(90, 0, 180))
# cafe (dressing)
box("cafe", (CAFE[0], CAFE[1], 2.1), (5, 5, 4.2), mat("cafeW", (0.55, 0.9, 0.8)))
box("cafe_roof", (CAFE[0], CAFE[1], 4.25), (5.3, 5.3, 0.1), mat("cafeR", (0.95, 0.95, 0.9)))
for i in range(8): box(f"awn{i}", (CAFE[0] + 2.75, CAFE[1] - 2.1 + i * 0.6, 3.0), (0.8, 0.6, 0.08), RED if i % 2 else WHT, rot=(0, -0.35, 0))
box("cafe_door", (CAFE[0] + 2.53, CAFE[1] + 0.8, 1.1), (0.08, 1.2, 2.2), C["door"]); box("cafe_win", (CAFE[0] + 2.53, CAFE[1] - 1.0, 1.6), (0.08, 1.8, 1.4), C["win"])
text3d("cafe_txt", "CAFE", (CAFE[0] + 2.6, CAFE[1], 3.65), 0.55, GOLDT, rot=(90, 0, 90))
# market stalls, planters, balloons, benches
STR = [RED, mat("stY", (1, 0.8, 0.1)), mat("stB", (0.2, 0.5, 0.95)), mat("stG", (0.3, 0.8, 0.35))]
for i, (x, y) in enumerate([(22.5, -21.5), (44.0, -21.5), (44.5, -12.5)]):
    box(f"stall{i}", (x, y, 0.6), (2.6, 1.4, 1.2), C["wood"])
    for k in range(6): box(f"stalla{i}_{k}", (x - 1.3 + 0.26 + k * 0.52, y, 2.6), (0.52, 1.8, 0.1), STR[i] if k % 2 else WHT, rot=(0.2, 0, 0))
    for dx in (-1.2, 1.2): box(f"stallp{i}{dx}", (x + dx, y - 0.6, 1.3), (0.1, 0.1, 2.6), WHT)
    for k in range(4): ball(f"stgum{i}_{k}", (x - 0.9 + 0.6 * k, y - 0.3, 1.38), 0.22, [GUM, STR[1], STR[2], LOLC[0]][k], sub=1)
FLW = [mat("fl1", (1, 0.3, 0.5), emit=0.1), mat("fl2", (1, 0.85, 0.2)), mat("fl3", (0.6, 0.4, 1.0)), mat("fl4", (1, 1, 1))]
for i, (x, y) in enumerate([(19.2, -7.8), (47, -7.8), (19.2, -17), (47, -17.5), (24, -26.5), (42, -26.5)]):
    box(f"planter{i}", (x, y, 0.4), (1.6, 1.6, 0.8), mat("planter", (0.9, 0.6, 0.35)))
    ball(f"bush{i}", (x, y, 1.1), 0.75, C["leaf2"], sub=2, scale=(1, 1, 0.7))
    for k in range(5): ball(f"flw{i}_{k}", (x + 0.5 * math.cos(k * 1.3), y + 0.5 * math.sin(k * 1.3), 1.45), 0.16, FLW[(i + k) % 4], sub=1)
BAL = [RED, mat("balY", (1, 0.85, 0.1), rough=0.15), mat("balB", (0.2, 0.55, 1.0), rough=0.15), mat("balP", (0.95, 0.4, 0.8), rough=0.15), mat("balG", (0.3, 0.9, 0.4), rough=0.15)]
for i, (x, y) in enumerate([(FAC[0] - 3.2, FRONT + 0.8), (FAC[0] + 3.2, FRONT + 0.8), (20.5, -8.6), (45.5, -8.6)]):
    for k in range(5):
        bx, by, bz = x + 0.5 * math.cos(k * 1.26), y + 0.5 * math.sin(k * 1.26), 5.2 + 0.5 * (k % 2)
        ball(f"bal{i}_{k}", (bx, by, bz), 0.42, BAL[(k + i) % 5], sub=2, scale=(1, 1, 1.18))
        box(f"bals{i}_{k}", ((bx + x) / 2, (by + y) / 2, bz / 2), (0.02, 0.02, bz), WHT)
for i, (x, y) in enumerate([(23.5, -16.5), (41.0, -9.0)]):
    box(f"bench{i}", (x, y, 0.5), (2.4, 0.7, 0.12), C["wood"]); box(f"benchb{i}", (x, y + 0.32, 0.9), (2.4, 0.1, 0.6), C["wood"])
    for dx in (-1.0, 1.0): box(f"benchl{i}{dx}", (x + dx, y, 0.25), (0.12, 0.6, 0.5), C["post"])
BENCH = (23.5, -16.5)
# bunting from the factory to the plaza corners
BUNT = [mat("bu%d" % i, c) for i, c in enumerate([(0.95, 0.15, 0.15), (1.0, 0.8, 0.1), (0.15, 0.5, 0.95), (0.2, 0.8, 0.3), (0.9, 0.3, 0.8)])]
V = []; Fc = []; fm = []
for (xa, ya), (xb, yb) in [((19.5, -8.0), (46.5, -8.0)), ((FAC[0] - 8.4, FRONT + 0.2), (19.5, -8.0)), ((FAC[0] + 8.4, FRONT + 0.2), (46.5, -8.0))]:
    n = 30
    for i in range(n):
        u0, u1 = i / n, (i + 0.75) / n
        za, zb = 5.4 - 1.0 * math.sin(math.pi * u0), 5.4 - 1.0 * math.sin(math.pi * u1)
        pa = (xa + (xb - xa) * u0, ya + (yb - ya) * u0); pb = (xa + (xb - xa) * u1, ya + (yb - ya) * u1)
        k = len(V); V += [(pa[0], pa[1], za), (pb[0], pb[1], zb), ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2, (za + zb) / 2 - 0.55)]; Fc.append((k, k + 1, k + 2)); fm.append(i % 5)
bo = mesh_from("bunting", V, Fc, BUNT, fm); sol = bo.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.03
for sx in (19.5, 46.5): box(f"buntpole{sx}", (sx, -8.0, 2.8), (0.15, 0.15, 5.6), WHT)
# water tower on the skyline (pink)
for dx in (-2.2, 2.2):
    for dy in (-2.2, 2.2): box(f"wtl{dx}{dy}", (WT[0] + dx, WT[1] + dy, 6.5), (0.35, 0.35, 13.0), mat("wtleg", (0.55, 0.6, 0.68)))
cyl("wt_tank", (WT[0], WT[1], 15.0), 3.2, 4.2, mat("wtank", (1.0, 0.55, 0.75)), n=24)
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=3.5, depth=1.8, location=(WT[0], WT[1], 18.0)); o = bpy.context.active_object; o.name = "wt_roof"; o.data.materials.append(mat("wroof", (0.9, 0.25, 0.2)))

# ---------- school with the teacher's bay window ----------
SCH = (58.0, -24.0); SF = -28.0
box("school", (SCH[0], SCH[1], 5.5), (9, 8, 11), mat("schW", (0.95, 0.85, 0.55)))
box("school_roof", (SCH[0], SCH[1], 11.15), (9.6, 8.6, 0.3), mat("schR", (0.2, 0.45, 0.75)))
text3d("sch_txt", "SCHOOL", (SCH[0], SF - 0.12, 9.6), 1.0, mat("schT", (0.2, 0.3, 0.75)), rot=(90, 0, 0))
for k, (x, z) in enumerate([(-2.8, 2.2), (0, 2.2), (2.8, 2.2), (-2.8, 4.8), (2.8, 4.8)]):
    box(f"schw{k}", (SCH[0] + x, SF - 0.06, z), (1.6, 0.1, 1.5), C["win"]); box(f"schwf{k}", (SCH[0] + x, SF - 0.03, z), (1.8, 0.08, 1.7), WHT)
BAY = (SCH[0], SF - 0.7, 6.9)   # bay window: floor top z = 6.0, teacher stands inside
box("bay_floor", (BAY[0], SF - 0.7, 5.9), (2.8, 1.6, 0.2), WHT); box("bay_top", (BAY[0], SF - 0.7, 9.4), (2.8, 1.6, 0.2), WHT)
for sx in (-1.3, 1.3): box(f"bay_side{sx}", (BAY[0] + sx, SF - 0.7, 7.65), (0.2, 1.6, 3.4), WHT)
box("bay_back", (BAY[0], SF - 0.08, 7.65), (2.5, 0.1, 3.3), mat("classW", (0.9, 0.95, 0.75)))
box("bay_board", (BAY[0] + 0.3, SF - 0.15, 7.6), (1.6, 0.06, 0.9), mat("chalk", (0.1, 0.32, 0.2)))
for k in range(3): box(f"bay_chalk{k}", (BAY[0] + 0.1 + 0.2 * k, SF - 0.19, 7.75 - 0.25 * k), (0.8 - 0.2 * k, 0.02, 0.05), WHT)
box("bay_sill", (BAY[0], SF - 1.5, 6.05), (2.8, 0.25, 0.12), WHT)
box("door_sch", (SCH[0], SF - 0.06, 1.2), (1.8, 0.1, 2.4), C["door"])

# ---------- the Count's bubble machine ----------
MACH = empty("mach", OFF); MACH["dense"] = 1
MP = mat("machP", (0.35, 0.1, 0.55), rough=0.25)
box("m_cab", (-2.4, 0, 1.5), (2.0, 2.5, 1.9), MP, MACH); box("m_hood", (-3.8, 0, 1.0), (1.0, 2.4, 1.0), MP, MACH)
box("m_ws", (-3.42, 0, 1.95), (0.06, 2.2, 0.8), C["win"], MACH); box("m_bed", (1.0, 0, 0.95), (4.8, 2.6, 0.6), MP, MACH)
box("m_trim", (-0.5, 0, 0.65), (7.6, 2.66, 0.12), C["silver"], MACH); box("m_grill", (-4.32, 0, 0.95), (0.06, 1.8, 0.6), C["silver"], MACH)
for dy in (-0.8, 0.8): box(f"m_hl{dy}", (-4.33, dy, 1.2), (0.05, 0.35, 0.25), mat("hl", (1, 0.95, 0.7), emit=2))
WHEELS = []
for dx in (-3.2, 2.4):
    for dy in (-1.3, 1.3):
        wp = empty(f"mwp{dx}{dy}", (dx, dy, 0.55), MACH); WHEELS.append(wp)
        cyl(f"mw{dx}{dy}", (0, 0, 0), 0.55, 0.4, C["black"], wp, rot=R(90, 0, 0)); cyl(f"mwc{dx}{dy}", (0, -0.21 if dy < 0 else 0.21, 0), 0.25, 0.04, C["gold"], wp, rot=R(90, 0, 0), n=6)
cyl("m_tank", (1.2, 0, 2.3), 1.15, 2.2, mat("tankG", (0.75, 0.55, 1.0), rough=0.1), MACH, n=20)
cyl("m_tankc", (1.2, 0, 3.5), 1.25, 0.25, C["silver"], MACH, n=20)
ball("m_tankgum", (1.2, 0, 2.0), 0.95, CHGUM, MACH, sub=2, scale=(1, 1, 0.9))
cyl("m_pipe", (1.2, 0, 4.3), 0.28, 1.4, C["silver"], MACH, n=12)
NOZ = empty("m_noz", (1.2, 0, 5.0), MACH)
bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.35, radius2=0.8, depth=0.8, location=(0, 0, 0.35)); o = bpy.context.active_object; o.name = "m_funnel"; o.parent = NOZ; o.data.materials.append(C["gold"])
for k in range(3): cyl(f"m_gauge{k}", (-0.2 + 0.55 * k, -1.33, 1.05), 0.2, 0.06, WHT, MACH, rot=R(90, 0, 0), n=14); box(f"m_needle{k}", (-0.2 + 0.55 * k, -1.37, 1.1), (0.03, 0.02, 0.17), RED, MACH, rot=(0, 0.6 - 0.5 * k, 0))
lever = empty("m_lever", (-1.0, -0.9, 1.25), MACH); cyl("m_lev_s", (0, 0, 0.45), 0.05, 0.9, BLK, lever, n=8); ball("m_lev_k", (0, 0, 0.95), 0.14, RED, lever, sub=1)
text3d("m_txt", "BUBBLE-MATIC", (1.0, -1.32, 0.95), 0.36, mat("mtxt", (1, 0.85, 0.2), emit=0.4), rot=(90, 0, 0), parent=MACH)
CABZ = 2.45
dkey(MACH, 1, OFF, (0, 0, 0))
goo_m = goo_on(MACH, [(1.2, -1.0, 3.2, 0.7), (0.3, 0.9, 3.6, 0.6), (2.3, 0.5, 2.8, 0.65), (-2.3, -0.6, 2.6, 0.55), (3.0, -1.0, 1.4, 0.5), (-3.6, 0.4, 1.6, 0.45), (1.6, 0.2, 5.2, 0.5)], "goom")
