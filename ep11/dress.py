
# ================= SET DRESSING (reference look: clouds, mountains, bunting, fences, cars, round trees) =================
def mesh_from(name, V, Fc, mats, fmat=None):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], Fc); me.update()
    for m in mats: me.materials.append(m)
    if fmat:
        for i, pg in enumerate(me.polygons): pg.material_index = fmat[i]
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o

def cube_into(V, Fc, c, size):
    sx, sy, sz = [s / 2 for s in size]; k = len(V)
    for dx, dy, dz in ((-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)):
        V.append((c[0] + dx, c[1] + dy, c[2] + dz))
    Fc += [(k, k + 3, k + 2, k + 1), (k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]

rd = random.Random(5)
# puffy low-poly clouds
CLOUD = mat("cloud", (1, 1, 1), emit=0.9, ecol=(1, 1, 1))
for i in range(26):
    cx, cy, cz = rd.uniform(-160, 200), rd.uniform(70, 170), rd.uniform(28, 60)
    for j in range(rd.randint(3, 5)):
        r = rd.uniform(3.5, 7.0)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(cx + j * r * 0.9 - 6, cy + rd.uniform(-2, 2), cz + rd.uniform(-1, 1.5)))
        o = bpy.context.active_object; o.scale.z = 0.7; o.data.materials.append(CLOUD); o.name = f"cloud{i}_{j}"; o.visible_shadow = False
# also a few clouds behind the camera side (south) for reverse shots
for i in range(10):
    cx, cy, cz = rd.uniform(-160, 200), rd.uniform(-160, -80), rd.uniform(28, 55)
    for j in range(3):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=5, location=(cx + j * 4.5, cy, cz))
        o = bpy.context.active_object; o.scale.z = 0.7; o.data.materials.append(CLOUD); o.visible_shadow = False
# low-poly mountains with snow caps on the horizon
MTN = mat("mtn", (0.35, 0.55, 0.75), rough=0.9); MTNS = mat("mtns", (0.95, 0.97, 1.0), rough=0.9)
for i in range(16):
    x = -190 + i * 26 + rd.uniform(-6, 6); y = rd.uniform(200, 260); h = rd.uniform(45, 85); r = rd.uniform(35, 55)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r, depth=h, location=(x, y, h / 2 - 2)); o = bpy.context.active_object; o.data.materials.append(MTN); o.visible_shadow = False
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r * 0.36, depth=h * 0.36, location=(x, y, h - h * 0.18 - 1.6)); o = bpy.context.active_object; o.data.materials.append(MTNS); o.visible_shadow = False
# rounded snowy trees behind the houses
LEAF = mat("leaf", (0.12, 0.45, 0.15), rough=0.8)
for x in range(-140, 190, 9):
    tx, ty = x + rd.uniform(-2, 2), rd.uniform(13, 18)
    box(f"rt{x}_t", (tx, ty, 1.5), (0.6, 0.6, 3.0), C["trunk"])
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=2.4, location=(tx, ty, 4.6)); o = bpy.context.active_object; o.data.materials.append(LEAF)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.7, location=(tx, ty, 5.6)); o = bpy.context.active_object; o.data.materials.append(C["snow"]); o.scale.z = 0.55
# bunting across the street (one mesh, 5 colors)
BUNT = [mat("b%d" % i, c) for i, c in enumerate([(0.95, 0.15, 0.15), (1.0, 0.8, 0.1), (0.15, 0.5, 0.95), (0.2, 0.8, 0.3), (0.9, 0.3, 0.8)])]
V = []; Fc = []; fm = []; Vs = []; Fs = []
SPANS = [(x, x + 18, y) for x in range(-126, 180, 18) for y in (1.6, -6.6)]
for xa, xb, y in SPANS:
    n = 26
    sag = lambda u: 5.6 - 1.0 * math.sin(math.pi * u)
    for i in range(n):
        u0, u1 = i / n, (i + 0.8) / n
        xa_, xb_ = xa + (xb - xa) * u0, xa + (xb - xa) * u1
        za, zb = sag(u0), sag(u1); zm = (za + zb) / 2 - 0.6
        k = len(V); V += [(xa_, y, za), (xb_, y, zb), ((xa_ + xb_) / 2, y, zm)]; Fc.append((k, k + 1, k + 2)); fm.append(i % 5)
        cube_into(Vs, Fs, ((xa_ + xb_) / 2 + 0.1, y, (sag(u0) + sag(u1 + 0.2 / n)) / 2), ((xb - xa) / n, 0.03, 0.03))
bo = mesh_from("bunting", V, Fc, BUNT, fm)
sol = bo.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.03
mesh_from("bunting_str", Vs, Fs, [mat("str", (0.15, 0.15, 0.15))])
# white picket fences in front yards (gap for the driveway and the front path)
V = []; Fc = []
for hx in NX:
    xa, xb = hx + 0.8, hx + 8.0
    x = xa
    while x <= xb:
        if not (hx + 1.05 < x < hx + 2.15): cube_into(V, Fc, (x, 0.9, 0.45), (0.14, 0.08, 0.9))
        x += 0.38
    for z in (0.3, 0.7):
        cube_into(V, Fc, ((xa + hx + 1.05) / 2, 0.92, z), (hx + 1.05 - xa, 0.05, 0.08))
        cube_into(V, Fc, ((hx + 2.15 + xb) / 2, 0.92, z), (xb - hx - 2.15, 0.05, 0.08))
mesh_from("fences", V, Fc, [mat("fence", (0.97, 0.97, 0.95), rough=0.6)])
# parked cars along the south curb
CARC = [(0.9, 0.1, 0.1), (0.1, 0.4, 0.9), (1.0, 0.75, 0.1), (0.2, 0.75, 0.35), (0.95, 0.95, 0.95), (0.6, 0.2, 0.8)]
GLS = mat("carglass", (0.2, 0.35, 0.5), rough=0.1)
for i, x in enumerate([-110, -88, -66, -48, -12, 52, 66, 120, 140, 178]):
    cm = mat(f"car{i}", CARC[i % 6], rough=0.3); y = -4.55
    box(f"car{i}_b", (x, y, 0.65), (3.8, 1.8, 0.8), cm); box(f"car{i}_c", (x - 0.2, y, 1.35), (2.2, 1.7, 0.65), cm)
    box(f"car{i}_w", (x - 0.2, y, 1.35), (2.25, 1.6, 0.5), GLS); box(f"car{i}_ws", (x + 0.92, y, 1.33), (0.05, 1.5, 0.48), GLS)
    box(f"car{i}_r", (x - 0.2, y, 1.72), (2.2, 1.7, 0.1), C["snow"])
    for dx in (-1.25, 1.25):
        for dy in (-0.85, 0.85): box(f"car{i}_wh{dx}{dy}", (x + dx, y + dy, 0.35), (0.7, 0.25, 0.7), C["black"])
    box(f"car{i}_hl", (x + 1.92, y, 0.8), (0.05, 1.3, 0.2), mat("hl", (1, 0.95, 0.7), emit=1.5))
