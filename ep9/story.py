# ================= EPISODE: IF A SNOW GLOBE SHOWS YOUR HOUSE, NEVER SHAKE IT =================
DUR = 32.0

def fill(t0, t1, loc, e=60, col=(0.75, 0.8, 1.0)):
    L = bpy.data.lights.new("fill", "POINT"); L.color = col; L.use_shadow = False; L.shadow_soft_size = 1.0
    o = bpy.data.objects.new("fill", L); S.collection.objects.link(o); o.location = loc
    setE(L, [(0, 0), (t0, e), (t1, 0)] if t0 > 0 else [(0, e), (t1, 0)])
    return L

def plight(loc, e, col=(1, 0.7, 0.45), parent=None, size=0.5):
    L = bpy.data.lights.new("pl", "POINT"); L.energy = e; L.color = col; L.use_shadow = False; L.shadow_soft_size = size
    o = bpy.data.objects.new("pl", L); S.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return L

def put(p, t, loc, rot):
    r = p["root"]; r.location = loc; r.rotation_euler = rot
    r.keyframe_insert("location", frame=F(t)); r.keyframe_insert("rotation_euler", frame=F(t))

def stand(p, t, loc, rz):
    put(p, t, loc, (0, 0, rz))
    for k in ("armL", "armR", "legL", "legR", "head"): pose(p, k, t, 0)

def arms(p, t, rx, ry=0):
    pose(p, "armL", t, rx, -ry); pose(p, "armR", t, rx, ry)

def shake_arms(p, t0, t1, per=0.1, a=-55, b=-100, rest=-75):
    t = t0; s = 0
    while t < t1:
        arms(p, t, a if s % 2 == 0 else b); t += per; s += 1
    arms(p, t1, rest)

def walk_legs(p, t0, t1, a, b, rz, step=0.33):
    move(p, t0, t1, a, b, rz, smooth=False)
    t = t0; s = 1
    while t <= t1 + 1e-6:
        pose(p, "legL", t, 28 * s); pose(p, "legR", t, -28 * s); t += step; s = -s
    pose(p, "legL", t1 + 0.2, 0); pose(p, "legR", t1 + 0.2, 0)

def face_dir(px, py, tx, ty):
    """rz so a character (face = local -y) looks from p toward t"""
    return math.atan2(-(tx - px), ty - py) + math.pi

def objs_of(prefix):
    return [o for o in bpy.data.objects if o.name.startswith(prefix) and o.type == "MESH"]

from mathutils import Matrix
# ---------- snow globe ----------
GLASS = bpy.data.materials.new("glass"); GLASS.use_nodes = True
_n = GLASS.node_tree.nodes; _l = GLASS.node_tree.links
_b = _n["Principled BSDF"]; _b.inputs["Base Color"].default_value = (0.75, 0.85, 1.0, 1); _b.inputs["Roughness"].default_value = 0.04
_lw = _n.new("ShaderNodeLayerWeight"); _lw.inputs["Blend"].default_value = 0.35
_mr = _n.new("ShaderNodeMapRange"); _mr.inputs["To Min"].default_value = 0.05; _mr.inputs["To Max"].default_value = 0.6
_l.new(_lw.outputs["Facing"], _mr.inputs["Value"]); _l.new(_mr.outputs["Result"], _b.inputs["Alpha"])
try: GLASS.surface_render_method = "BLENDED"
except Exception: GLASS.blend_method = "BLEND"
GLASS.use_backface_culling = False
FLAKE = mat("flake", (0.9, 0.93, 1.0), emit=1.2, ecol=(0.85, 0.9, 1.0))

def cloud(name, parent, n, size, seed):
    rnd = random.Random(seed); me = bpy.data.meshes.new(name); V = []; Fc = []
    for i in range(n):
        while True:
            x, y, z = rnd.uniform(-0.85, 0.85), rnd.uniform(-0.85, 0.85), rnd.uniform(-0.45, 0.85)
            if x * x + y * y + z * z < 0.8: break
        s = size * rnd.uniform(0.6, 1.3) / 2; k = len(V)
        for dx, dy, dz in ((-s, -s, -s), (s, -s, -s), (s, s, -s), (-s, s, -s), (-s, -s, s), (s, -s, s), (s, s, s), (-s, s, s)):
            V.append((x + dx, y + dy, z + dz))
        Fc += [(k, k + 3, k + 2, k + 1), (k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
    me.from_pydata(V, [], Fc); me.update(); me.materials.append(FLAKE)
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.parent = parent
    return o

def mini_house(name, parent, wi, y=0.18, lit2=False):
    wall = mat("wall%d" % (wi % 6), WALLS[wi % 6])
    out = [box(name + "_b", (0, y, -0.34), (0.62, 0.5, 0.38), wall, parent)]
    r = prism(name + "_r", (0, y, -0.15), 0.72, 0.6, 0.26, C["roofsnow"]); r.parent = parent; out.append(r)
    out.append(box(name + "_w1", (-0.14, y - 0.256, -0.3), (0.14, 0.01, 0.12), C["win"], parent))
    out.append(box(name + "_w2", (0.13, y - 0.256, -0.24), (0.1, 0.01, 0.08), C["win"] if lit2 else C["windark"], parent))
    out.append(box(name + "_d", (0.13, y - 0.256, -0.44), (0.1, 0.01, 0.18), C["door"], parent))
    return out

def globe(name, loc, R, wi=0, parent=None, n=90, lightE=2.0, house=True, flake=0.03):
    g = empty(name, loc, parent); g.scale = (R, R, R)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1, location=(0, 0, 0))
    sp = bpy.context.active_object; sp.name = name + "_glass"; sp.data.materials.append(GLASS); sp.parent = g; sp.location = (0, 0, 0)
    for pg in sp.data.polygons: pg.use_smooth = True
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.87, depth=0.08, location=(0, 0, -0.57))
    fl = bpy.context.active_object; fl.name = name + "_floor"; fl.data.materials.append(C["snow"]); fl.parent = g; fl.location = (0, 0, -0.57)
    box(name + "_base", (0, 0, -0.98), (1.55, 1.55, 0.34), C["wood"], g)
    box(name + "_rim", (0, 0, -0.8), (1.25, 1.25, 0.06), C["brass"], g)
    box(name + "_trt", (-0.48, 0.3, -0.45), (0.06, 0.06, 0.16), C["trunk"], g)
    box(name + "_trc", (-0.48, 0.3, -0.3), (0.24, 0.24, 0.2), C["tree"], g)
    box(name + "_trs", (-0.48, 0.3, -0.19), (0.25, 0.25, 0.03), C["snow"], g)
    box(name + "_trc2", (-0.48, 0.3, -0.12), (0.14, 0.14, 0.14), C["tree"], g)
    hs = mini_house(name + "_mh", g, wi) if house else []
    cl = [cloud(name + "_cl%d" % i, g, n // 2, flake, hash(name) % 1000 + i) for i in range(2)]
    plight((0, -0.45, 0.35), lightE, parent=g, size=0.2)
    return dict(root=g, cloud=cl, houses=hs)

def swirl(gl, t0, t1, spd=1.0, wob=0.0):
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS
        for i, c in enumerate(gl["cloud"]):
            c.rotation_euler = (0.25 * math.sin(t * 1.3 + i) * spd, 0.2 * math.cos(t * 1.1 + i) * spd, (t * (0.7 if i else -0.5) * spd) + i)
            c.location = (0, 0, 0.06 * math.sin(t * 2.0 + i * 2))
            c.keyframe_insert("rotation_euler", frame=f); c.keyframe_insert("location", frame=f)
        if wob:
            r = gl["root"]; r.rotation_euler = (math.radians(wob) * math.sin(t * 31), math.radians(wob) * math.cos(t * 23), 0)
            r.keyframe_insert("rotation_euler", frame=f)
    if wob:
        r = gl["root"]; r.rotation_euler = (0, 0, 0); r.keyframe_insert("rotation_euler", frame=F(t1) + 1)

def jitter(o, t0, t1, amp, base, ramp=0.0, seed=1):
    rnd = random.Random(seed)
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; a = amp * min(1, (t - t0) / ramp) if ramp else amp
        o.location = (base[0] + rnd.uniform(-a, a), base[1] + rnd.uniform(-a, a), base[2] + rnd.uniform(0, a * 0.6))
        o.rotation_euler = (rnd.uniform(-a, a) * 0.3, rnd.uniform(-a, a) * 0.3, rnd.uniform(-a, a) * 0.5)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    o.location = base; o.rotation_euler = (0, 0, 0)
    o.keyframe_insert("location", frame=F(t1) + 1); o.keyframe_insert("rotation_euler", frame=F(t1) + 1)

def hand_globe(p, name, wi, R=0.34, e=3.0):
    """globe held in front of a character with both arms raised (parented to right arm)"""
    return globe(name, (-0.73, -0.4, -0.94), R, wi, parent=p["armR"], n=70, lightE=e)

# ---------- characters ----------
def person(name, shirt, pants, hairm, bun=False, extra=None):
    p = char(name, shirt, pants); face(p, name); hair(p, name, hairm, bun)
    return p

DARK = mat("dark", (0.03, 0.02, 0.02)); GRAY = mat("gray", (0.55, 0.55, 0.57)); BROWN = mat("brown", (0.2, 0.1, 0.04))
REDH = mat("redh", (0.45, 0.1, 0.03)); BLOND = mat("blond", (0.6, 0.45, 0.15))
ted = person("ted", mat("tedS", (0.12, 0.35, 0.2)), mat("tedP", (0.15, 0.15, 0.2)), BROWN)
box("ted_beard", (0, -0.34, 0.14), (0.62, 0.04, 0.2), BROWN, ted["head"])
rachel = person("rachel", mat("rachS", (0.45, 0.12, 0.45)), mat("rachP", (0.08, 0.08, 0.12)), REDH, bun=True)
pk1 = person("pk1", mat("pk1S", (0.4, 0.06, 0.08)), mat("pk1P", (0.2, 0.2, 0.22)), DARK)
box("pk1_must", (0, -0.34, 0.27), (0.36, 0.04, 0.07), DARK, pk1["head"])
pk2 = person("pk2", mat("pk2S", (0.15, 0.25, 0.5)), mat("pk2P", (0.1, 0.1, 0.14)), BLOND, bun=True)
pk3 = person("pk3", mat("pk3S", (0.45, 0.38, 0.25)), mat("pk3P", (0.12, 0.1, 0.08)), GRAY)

MS = mat("miloS", (0.9, 0.7, 0.03), rough=0.25); MP = mat("miloP", (0.04, 0.04, 0.05)); MRED = mat("red", (0.65, 0.02, 0.02))
def make_milo(name, eyeE=8):
    m = char(name, MS, MP, head=C["black"])
    face(m, name, eye=C["eye"], mouth=False)
    box(name + "_beanie", (0, 0, 0.78), (0.76, 0.72, 0.3), MRED, m["head"])
    box(name + "_hood", (0, 0.32, 0.35), (0.86, 0.3, 0.8), MS, m["head"])
    box(name + "_coat", (0, 0, 0.8), (1.12, 0.62, 0.75), MS, m["root"])
    L = plight((0, -0.6, 0.42), eyeE, (1, 0.95, 0.8), parent=m["head"], size=0.05)
    return m
milo = make_milo("milo")

# ---------- interiors ----------
FLOOR = mat("floorw", (0.2, 0.12, 0.07), rough=0.6); NIGHTWIN = mat("nightwin", (0.05, 0.1, 0.25), emit=0.8, ecol=(0.08, 0.14, 0.35))
def room(name, ox, wi, lampE=260):
    wall = mat("rw%d" % wi, [(0.45, 0.36, 0.28), (0.3, 0.38, 0.42), (0.42, 0.3, 0.3), (0.12, 0.1, 0.12)][wi])
    box(name + "_floor", (ox, 0, -0.05), (16, 14, 0.1), FLOOR)
    box(name + "_back", (ox, 4.1, 3), (16, 0.2, 6.2), wall)
    box(name + "_left", (ox - 7, 0, 3), (0.2, 14, 6.2), wall)
    box(name + "_right", (ox + 7, 0, 3), (0.2, 14, 6.2), wall)
    box(name + "_win", (ox + 3.2, 3.98, 3.1), (2.4, 0.05, 2.0), NIGHTWIN)
    box(name + "_wf1", (ox + 3.2, 3.94, 3.1), (2.5, 0.06, 0.1), C["wood"]); box(name + "_wf2", (ox + 3.2, 3.94, 3.1), (0.1, 0.06, 2.1), C["wood"])
    box(name + "_shelf", (ox - 2.6, 3.65, 2.6), (3.2, 0.7, 0.12), C["wood"])
    box(name + "_tbl", (ox - 4.2, 1.0, 0.9), (1.6, 1.6, 0.12), C["wood"])
    box(name + "_lampb", (ox - 4.2, 1.0, 1.25), (0.3, 0.3, 0.6), C["brass"]); box(name + "_lamps", (ox - 4.2, 1.0, 1.8), (0.7, 0.7, 0.5), mat("shade", (1, 0.8, 0.5), emit=2.0))
    box(name + "_pic", (ox - 0.2, 3.98, 3.9), (1.2, 0.05, 0.9), mat("pic", (0.15, 0.12, 0.08)))
    plight((ox - 4.2, 0.6, 2.3), lampE, (1, 0.72, 0.45), size=0.6)
    plight((ox + 1.0, -4.5, 3.2), lampE * 0.35, (0.8, 0.85, 1.0), size=1.5)

TX, RX_, PKX = 200, 230, 260
room("rT", TX, 0); room("rR", RX_, 1); room("rP", PKX, 2)

# ===== A1 0-1.85 HOOK: macro snow globe with your house inside, Milo peering over it =====
MX0, MZ = 300, 4.36
box("mtable", (MX0, 0, 0.5), (16, 10, 1.0), C["wood"])
box("mwall", (MX0, 14, 6), (40, 0.4, 14), mat("mwall", (0.04, 0.05, 0.09)))
box("mwin", (MX0, 13.7, 8), (14, 0.1, 9), mat("mwin", (0.03, 0.06, 0.16), emit=0.25, ecol=(0.06, 0.1, 0.28)))
MG = globe("MG", (MX0, 0, MZ), 3.0, wi=4, n=260, lightE=140, flake=0.022)
MHOUSE = MG["houses"]
mh_ted = mini_house("MG_mht", MG["root"], 1, lit2=True); mh_pk = mini_house("MG_mhp", MG["root"], 3, lit2=True)
vis(MHOUSE, 0, True); vis(mh_ted + mh_pk, 0, False)
plight((MX0 - 6, -6, 8), 260, (0.7, 0.8, 1.0), size=2)
plight((MX0 + 7, -3, 3), 120, (1, 0.7, 0.45), size=2)
miloG = make_milo("miloG", eyeE=300)
miloG["root"].scale = (3, 3, 3)
put(miloG, 0, (MX0, 7.5, 1.34), (0, 0, 0))
swirl(MG, 0, 1.85, 0.6)
rimA = fill(0, 1.85, (MX0 + 3, 11, 11), 900, (0.5, 0.6, 1.0))
# ===== A2 1.85-3.85 Milo outside your window, your globe glowing on the sill =====
YX = 0
box("sill", (YX - 1.6, 4.82, 1.76), (1.7, 0.35, 0.08), C["wood"])
YG = globe("YG", (YX - 1.6, 4.82, 1.8 + 0.3 * 1.12), 0.3, wi=4, n=60, lightE=6)
swirl(YG, 1.85, 3.85, 0.6)
put(milo, 0, OFF, (0, 0, 0))
stand(milo, 1.85, (YX - 3.5, 3.7, 0), face_dir(YX - 3.5, 3.7, YX - 1.0, -3.0))
pose(milo, "head", 1.85, 12)
fill(1.85, 3.85, (YX - 2.2, 1.2, 2.6), 90, (0.8, 0.85, 1.0))
fill(1.85, 3.85, (YX + 2.6, 1.0, 2.2), 45, (0.6, 0.7, 1.0))
put(milo, 3.85, OFF, (0, 0, 0))
# ===== B1 3.85-6.03 Ted shook his once. Just to see. =====
stand(ted, 0, (TX, 0.6, 0), 0)
arms(ted, 0, -78)
pose(ted, "head", 0, 18)
TG = hand_globe(ted, "TG", 1)
shake_arms(ted, 4.55, 5.25, 0.1, -60, -98, -78)
pose(ted, "head", 5.4, 8, 0, 0); pose(ted, "head", 5.6, 22, 0, 0)
swirl(TG, 3.85, 6.03, 0.6); swirl(TG, 4.55, 6.03, 2.5)
# ===== B2 6.03-8.19 Now Ted lives inside it (macro globe, tiny Ted pounding the glass) =====
vis(MHOUSE, 6.03, False); vis(mh_ted, 6.03, True)
tiny_t = person("tt", mat("tedS", (0, 0, 0)), mat("tedP", (0, 0, 0)), BROWN)
box("tt_beard", (0, -0.34, 0.14), (0.62, 0.04, 0.2), BROWN, tiny_t["head"])
box("tt_mouthO", (0, -0.34, 0.2), (0.2, 0.03, 0.14), C["black"], tiny_t["head"])
tiny_t["root"].parent = MG["root"]; tiny_t["root"].scale = (0.14, 0.14, 0.14)
put(tiny_t, 0, (0, 0, -50), (0, 0, 0)); put(tiny_t, 6.03, (0.08, -0.58, -0.53), (0, 0, 0))
for tk in [6.45, 6.8, 7.15, 7.5, 7.85]:
    arms(tiny_t, tk - 0.14, -150); arms(tiny_t, tk, -120)
put(tiny_t, 8.19, (0, 0, -50), (0, 0, 0))
put(miloG, 1.85, OFF, (0, 0, 0))
swirl(MG, 6.03, 8.19, 0.4)
fill(6.03, 8.19, (MX0, -7, 4), 160, (1, 0.8, 0.6))
# ===== C1 8.19-9.94 Rachel shook hers hard =====
stand(rachel, 0, (RX_, 0.6, 0), 0); arms(rachel, 0, -78); pose(rachel, "head", 0, 15)
RG = hand_globe(rachel, "RG", 2)
shake_arms(rachel, 8.75, 9.94, 0.066, -50, -92, -72)
pose(rachel, "head", 8.75, 5, 0, 0)
swirl(RG, 8.19, 8.75, 0.6); swirl(RG, 8.75, 9.94, 4.0)
# ===== C2 9.94-12.49 her house hasn't stopped shaking since =====
RHo = HOUSES["hN12"]; hx = RHo["x"]
hp = empty("rhp", (hx, 8, 0))
for o in bpy.data.objects:
    if (o.name == "hN12" or o.name.startswith("hN12_")) and o.parent is None:
        o.parent = hp; o.matrix_parent_inverse = Matrix.Translation((-hx, -8, 0))
jitter(hp, 9.94, 12.49, 0.09, (hx, 8, 0), ramp=0.3, seed=4)
fill(9.94, 12.49, (hx + 1.5, -1.0, 4.0), 260, (0.8, 0.85, 1.0))
# ===== D1 12.49-14.61 the Parkers never touched theirs =====
PG = globe("PG", (PKX - 2.6, 3.5, 2.66 + 0.3 * 1.12), 0.3, wi=3, n=60, lightE=5)
for i, p in enumerate((pk1, pk2, pk3)):
    walk(p, 12.49, 14.61, (PKX - 5.2 - i * 1.6, 1.2 - 0.25 * i, 0), (PKX + 1.4 - i * 1.6, 1.2 - 0.25 * i, 0), -math.pi / 2 + math.pi, step=0.36)
    pose(p, "head", 12.49, 25); pose(p, "head", 14.61, 25)
# ===== D2 14.61-16.3 so it shook itself =====
jitter(PG["root"], 14.75, 16.3, 0.035, tuple(PG["root"].location), ramp=0.4, seed=9)
swirl(PG, 14.61, 16.3, 3.0)
fill(14.61, 16.3, (PKX - 2.6, 1.6, 3.4), 18, (1, 0.8, 0.6))
# ===== D3 16.3-18.5 now there are three new people inside (macro) =====
vis(mh_ted, 16.3, False); vis(mh_pk, 16.3, True)
tiny_p = []
for i, (sm, pm, hm, bun) in enumerate([("pk1S", "pk1P", DARK, False), ("pk2S", "pk2P", BLOND, True), ("pk3S", "pk3P", GRAY, False)]):
    tp = person(f"tp{i}", mat(sm, (0, 0, 0)), mat(pm, (0, 0, 0)), hm, bun)
    tp["root"].parent = MG["root"]; tp["root"].scale = (0.14, 0.14, 0.14)
    x = (-0.3, 0.0, 0.3)[i]; y = -0.6 + abs(x) * 0.25
    put(tp, 0, (0, 0, -50), (0, 0, 0)); put(tp, 16.3, (x, y, -0.53), (0, 0, x * -0.6))
    arms(tp, 16.3, -165); pose(tp, "head", 16.3, -8)
    put(tp, 18.5, (0, 0, -50), (0, 0, 0)); tiny_p.append(tp)
swirl(MG, 16.3, 18.5, 0.3)
fill(16.3, 18.5, (MX0, -7, 4), 160, (1, 0.8, 0.6))
# ===== E1 18.5-20.5 Milo walks down the street, a globe glowing in his hands =====
EX = 30
walk_legs(milo, 18.5, 20.5, (EX + 0.5, -0.6, 0), (EX - 2.2, -1.6, 0), face_dir(EX, -1, EX - 6, -3), step=0.36)
arms(milo, 18.5, -48)
MGh = hand_globe(milo, "MGh", 0, e=5)
swirl(MGh, 18.5, 20.5, 0.6)
fill(18.5, 20.5, (EX - 4.5, -3.5, 2.6), 120, (0.8, 0.85, 1.0))
# ===== E2 20.5-22.49 Milo shakes it, hard =====
stand(milo, 20.5, (EX - 2.4, -1.7, 0), face_dir(EX - 2.4, -1.7, EX - 5, -4.2))
arms(milo, 20.5, -45); pose(milo, "head", 20.5, 6)
shake_arms(milo, 20.65, 22.3, 0.075, -30, -62, -45)
swirl(MGh, 20.5, 22.49, 4.5)
fill(20.5, 22.49, (EX - 4.3, -3.9, 2.4), 70, (0.8, 0.85, 1.0))
put(milo, 22.49, OFF, (0, 0, 0))
# ===== E3 22.49-24.87 the long shelf =====
SX = 500
box("sh_floor", (SX, 0, -0.05), (60, 14, 0.1), FLOOR)
box("sh_back", (SX, 4.0, 4), (60, 0.2, 8), mat("shwall", (0.05, 0.045, 0.06)))
SHELVES = []
for lv, z in enumerate((1.4, 2.8, 4.2)):
    box(f"shb{lv}", (SX, 3.3, z), (34, 1.2, 0.12), C["wood"])
for i in range(13):
    for lv, z in enumerate((1.4, 2.8, 4.2)):
        x = SX - 15 + i * 2.4 + (lv % 2) * 0.6
        if lv == 2 and i == 12: continue  # the empty spot
        g = globe(f"sg{i}_{lv}", (x, 3.25, z + 0.06 + 0.42 * 1.12), 0.42, wi=(i + lv) % 6, n=40, lightE=4)
        SHELVES.append(g)
EMPTY_SPOT = (SX - 15 + 12 * 2.4, 3.25, 4.2 + 0.06 + 0.42 * 1.12)
plight((SX - 6, -3, 5), 260, (0.6, 0.7, 1.0), size=3); plight((SX + 9, -3, 5), 200, (0.6, 0.7, 1.0), size=3)
stand(milo, 22.49, (SX + 14.2, 1.2, 0), face_dir(SX + 14.2, 1.2, SX + 6, -3))
pose(milo, "head", 22.49, 0)
fill(22.49, 24.87, (SX + 13, -1.0, 3), 70, (0.8, 0.85, 1.0))
# ===== F1 24.87-26.6 and tonight, he got a new one (he sets it in the empty spot) =====
stand(milo, 24.87, (EMPTY_SPOT[0] + 0.7, 1.6, 0), -0.72 * math.pi)
NG = globe("NG", EMPTY_SPOT, 0.42, wi=4, n=40, lightE=5)
ngr = NG["root"]
for f in range(F(24.87), F(26.6) + 1):
    t = (f - 1) / FPS; u = min(1, max(0, (t - 24.95) / 1.1)); e = u * u * (3 - 2 * u)
    ngr.location = (EMPTY_SPOT[0], EMPTY_SPOT[1] - 1.1 * (1 - e), EMPTY_SPOT[2] - 1.3 * (1 - e)); ngr.keyframe_insert("location", frame=f)
    arms(milo, t, -60 - 55 * e)
swirl(NG, 24.87, 26.6, 0.5)
fill(24.87, 26.6, (EMPTY_SPOT[0] - 2.0, -0.6, 4.8), 110, (0.8, 0.85, 1.0))
put(milo, 26.6, OFF, (0, 0, 0))
# ===== F2 26.6-28.7 silence: inside the globe, your house behind you; giant Milo leans in =====
vis(mh_pk, 26.6, False); vis(MHOUSE, 26.6, True)
for f in range(F(26.6), F(DUR) + 1):
    t = (f - 1) / FPS; u = min(1, max(0, (t - 26.6) / 2.1)); e = u * u * (3 - 2 * u)
    put(miloG, t, (MX0 + 0.2, -9.5 + 4.3 * e, -3.2), (0, 0, math.pi))
arms(miloG, 0, 0); arms(miloG, 28.55, 0); arms(miloG, 28.7, -62, 8)
swirl(MG, 26.6, 28.7, 0.25)
vis([MG["cloud"][0]], 0, True); vis([MG["cloud"][0]], 26.6, False)
fill(26.6, DUR + 1, (MX0, -1.0, 3.6), 60, (1, 0.8, 0.6))
fill(26.6, DUR + 1, (MX0 + 4, -11, 9), 300, (0.6, 0.7, 1.0))
# ===== F3 28.7-32 "Hold still." he shakes it =====
swirl(MG, 28.7, DUR, 5.0, wob=7)

HZ = 2.25
SHOTS = {
    "A1": (0.0, 1.85, [(0, (MX0, -13.5, 5.4), (MX0, 0, 5.6)), (1.85, (MX0, -12.3, 5.35), (MX0, 0, 5.55))], 35),
    "A2": (1.85, 3.85, [(1.85, (YX - 0.6, -3.4, 2.0), (YX - 2.5, 4.3, 2.1)), (3.85, (YX - 0.9, -2.6, 2.0), (YX - 2.5, 4.3, 2.1))], 30),
    "B1": (3.85, 6.03, [(3.85, (TX + 1.0, -4.6, 2.5), (TX - 0.2, 0.6, 1.9)), (6.03, (TX + 0.6, -3.7, 2.4), (TX - 0.2, 0.6, 1.95))], 30),
    "B2": (6.03, 8.19, [(6.03, (MX0 + 0.4, -9.0, 3.3), (MX0, 0, 3.6)), (8.19, (MX0 + 0.3, -7.6, 3.2), (MX0, 0, 3.5))], 35),
    "C1": (8.19, 9.94, [(8.19, (RX_ - 1.0, -4.4, 2.5), (RX_ + 0.2, 0.6, 1.9)), (9.94, (RX_ - 0.7, -3.6, 2.4), (RX_ + 0.2, 0.6, 1.95))], 30),
    "C2": (9.94, 12.49, [(9.94, (hx + 4, -7.5, 2.2), (hx, 6.5, 3.2)), (12.49, (hx + 3.2, -6.5, 2.0), (hx, 6.5, 3.2))], 26),
    "D1": (12.49, 14.61, [(12.49, (PKX - 0.5, -7.5, 2.6), (PKX - 1.8, 1.5, 2.2)), (14.61, (PKX - 1.0, -6.8, 2.5), (PKX - 1.8, 1.5, 2.3))], 24),
    "D2": (14.61, 16.3, [(14.61, (PKX - 2.6, 1.2, 3.4), (PKX - 2.6, 3.5, 3.0)), (16.3, (PKX - 2.6, 1.6, 3.3), (PKX - 2.6, 3.5, 3.0))], 40),
    "D3": (16.3, 18.5, [(16.3, (MX0 - 0.4, -9.0, 3.3), (MX0, 0, 3.6)), (18.5, (MX0 - 0.3, -7.6, 3.2), (MX0, 0, 3.5))], 35),
    "E1": (18.5, 20.5, [(18.5, (EX - 5.8, -4.4, 1.6), (EX - 0.5, -1.0, 2.0)), (20.5, (EX - 5.4, -4.2, 1.65), (EX - 1.4, -1.3, 2.0))], 30),
    "E2": (20.5, 22.49, [(20.5, (EX - 5.6, -5.4, 2.1), (EX - 2.4, -1.7, 1.9)), (22.49, (EX - 5.1, -4.9, 2.15), (EX - 2.4, -1.7, 1.95))], 30),
    "E3": (22.49, 24.87, [(22.49, (SX - 8, -3.5, 3.0), (SX - 2, 3.2, 2.9)), (24.87, (SX + 7, -3.5, 3.0), (SX + 13, 3.0, 2.9))], 26),
    "F1": (24.87, 26.6, [(24.87, (EMPTY_SPOT[0] - 4.6, -4.6, 3.0), (EMPTY_SPOT[0] + 0.2, 2.2, 3.0)), (26.6, (EMPTY_SPOT[0] - 4.3, -4.2, 3.05), (EMPTY_SPOT[0] + 0.2, 2.2, 3.05))], 28),
    "F2": (26.6, 28.7, [(26.6, (MX0 + 0.2, 0.9, 5.05), (MX0 + 0.2, -10, 3.9)), (28.7, (MX0 + 0.2, 0.5, 5.0), (MX0 + 0.2, -10, 3.95))], 22),
    "F3": (28.7, DUR, [(28.7, (MX0 + 0.2, 0.5, 5.0), (MX0 + 0.2, -10, 3.95)), (DUR, (MX0 + 0.2, 0.3, 4.95), (MX0 + 0.2, -10, 3.95))], 22),
}
