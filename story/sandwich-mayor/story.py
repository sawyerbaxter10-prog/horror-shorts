# ================= EPISODE: IN THIS TOWN, THE TALLEST SANDWICH IS MAYOR =================
import json
DUR = 72.30
OFF = (0, 0, -60)

def fc_of(o, path, idx):
    ad = o.animation_data
    if not ad or not ad.action: return None
    for l in ad.action.layers:
        for st in l.strips:
            cb = st.channelbag(ad.action_slot)
            if cb:
                f = cb.fcurves.find(path, index=idx)
                if f: return f
    return None

def osc(o, path, idx, amp, period, phase=0.0):
    """continuous additive sine on a channel (idle breathing / sway)"""
    if fc_of(o, path, idx) is None:
        o.keyframe_insert(path, index=idx, frame=1)
    fc = fc_of(o, path, idx)
    m = fc.modifiers.new("FNGENERATOR"); m.function_type = "SIN"; m.amplitude = amp
    m.phase_multiplier = 2 * math.pi / (period * FPS); m.phase_offset = phase; m.use_additive = True

def dkey(o, f, loc=None, rot=None, scl=None):
    """dense/placement key: these channels end up CONSTANT (exact per-frame values)"""
    o["dense"] = 1
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)
    if scl is not None: o.scale = scl; o.keyframe_insert("scale", frame=f)

def track(o, t0, t1, fn):
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; r = fn(t)
        dkey(o, f, *r)

def clamp01(u): return max(0.0, min(1.0, u))
def eio(u): u = clamp01(u); return u * u * u * (u * (6 * u - 15) + 10)
def eout(u): u = clamp01(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp01(u); return u * u * u
def eback(u, s=1.7): u = clamp01(u); u -= 1; return 1 + u * u * ((s + 1) * u + s)
def lerp(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))
def face_dir(px, py, tx, ty): return math.atan2(tx - px, -(ty - py))
def R(*d): return tuple(math.radians(x) for x in d)

def vis(objs, t, on):
    for o in objs: o.hide_render = not on; o.keyframe_insert("hide_render", frame=F(t))

# ---------- characters ----------
WHITE = mat("eyewhite", (1, 1, 1), emit=2.0); TEAR = mat("tear", (0.35, 0.75, 1.0), emit=0.8, rough=0.1)
def char(name, shirt, pants, skin, shoe=None, scale=1.0, hs=1.0):
    root = empty(name, OFF); root.scale = (scale,) * 3
    body = empty(name + "_body", (0, 0, 0), root); p = dict(root=root, body=body, name=name, sc=scale)
    for side, sx in (("L", -0.25), ("R", 0.25)):
        lp = empty(f"{name}_leg{side}", (sx, 0, 1.0), body)
        box(f"{name}_legm{side}", (0, 0, -0.47), (0.46, 0.5, 0.94), pants, lp)
        box(f"{name}_shoe{side}", (0, -0.06, -0.92), (0.5, 0.64, 0.18), shoe or C["black"], lp)
        p["leg" + side] = lp
    box(f"{name}_torso", (0, 0, 1.5), (1.0, 0.52, 1.02), shirt, body)
    for side, sx in (("L", -0.74), ("R", 0.74)):
        ap = empty(f"{name}_arm{side}", (sx, 0, 1.94), body)
        box(f"{name}_armm{side}", (0, 0, -0.44), (0.44, 0.48, 0.96), shirt, ap)
        box(f"{name}_hand{side}", (0, 0, -1.0), (0.42, 0.44, 0.22), skin, ap)
        p["arm" + side] = ap; p["hand" + side] = empty(f"{name}_hnd{side}", (0, 0, -1.08), ap)
    hp = empty(f"{name}_headp", (0, 0, 2.02), body); hp.scale = (hs,) * 3; p["head"] = hp
    box(f"{name}_head", (0, 0, 0.37), (0.74, 0.7, 0.7), skin, hp)
    return p

def face(p, expr="smile", big=1.0):
    n = p["name"]; h = p["head"]; B = C["black"]; Y = -0.362
    for sx in (-0.16, 0.16):
        box(f"{n}_eye{sx}", (sx, Y, 0.43), (0.12 * big, 0.03, 0.16 * big), B, h)
        box(f"{n}_eyew{sx}", (sx + 0.03 * big, Y - 0.017, 0.47), (0.045 * big, 0.01, 0.05 * big), WHITE, h)
    fs = {}
    fs["neutral"] = [box(f"{n}_mn", (0, Y, 0.22), (0.2, 0.03, 0.045), B, h)]
    fs["smile"] = [box(f"{n}_ms", (0, Y, 0.21), (0.26, 0.03, 0.05), B, h)] + \
        [box(f"{n}_mc{sx}", (sx, Y, 0.245), (0.055, 0.03, 0.065), B, h) for sx in (-0.14, 0.14)]
    fs["grin"] = [box(f"{n}_gr", (0, Y, 0.2), (0.4, 0.03, 0.13), B, h), box(f"{n}_grt", (0, Y - 0.012, 0.245), (0.34, 0.01, 0.04), WHITE, h),
                  box(f"{n}_grg", (0, Y - 0.012, 0.165), (0.2, 0.01, 0.04), mat("tongue", (0.95, 0.35, 0.4)), h)]
    fs["worried"] = [box(f"{n}_mw", (0, Y, 0.2), (0.16, 0.03, 0.045), B, h)] + \
        [box(f"{n}_bw{sx}", (sx, Y, 0.6), (0.17, 0.03, 0.045), B, h, rot=(0, r, 0)) for sx, r in ((-0.15, -0.35), (0.15, 0.35))]
    fs["O"] = [box(f"{n}_mo", (0, Y, 0.2), (0.14, 0.03, 0.16), B, h)] + \
        [box(f"{n}_bo{sx}", (sx, Y, 0.63), (0.17, 0.03, 0.045), B, h, rot=(0, r, 0)) for sx, r in ((-0.15, -0.25), (0.15, 0.25))]
    fs["smug"] = [box(f"{n}_sm", (0.04, Y, 0.22), (0.24, 0.03, 0.045), B, h, rot=(0, 0.2, 0)), box(f"{n}_smc", (0.15, Y, 0.25), (0.05, 0.03, 0.06), B, h),
                  box(f"{n}_sb", (-0.16, Y, 0.6), (0.17, 0.03, 0.045), B, h, rot=(0, 0.25, 0)), box(f"{n}_sb2", (0.16, Y, 0.55), (0.17, 0.03, 0.045), B, h)]
    fs["angry"] = [box(f"{n}_ma", (0, Y, 0.19), (0.22, 0.03, 0.06), B, h)] + \
        [box(f"{n}_ba{sx}", (sx, Y, 0.57), (0.2, 0.03, 0.06), B, h, rot=(0, r, 0)) for sx, r in ((-0.14, 0.45), (0.14, -0.45))]
    fs["cry"] = [box(f"{n}_cs", (0, Y, 0.2), (0.34, 0.03, 0.1), B, h)] + \
        [box(f"{n}_cb{sx}", (sx, Y, 0.6), (0.17, 0.03, 0.045), B, h, rot=(0, r, 0)) for sx, r in ((-0.15, -0.3), (0.15, 0.3))]
    p["faces"] = fs
    p["tears"] = [box(f"{n}_tear{sx}", (sx, Y - 0.005, 0.3), (0.06, 0.02, 0.2), TEAR, h) for sx in (-0.16, 0.16)]
    p["mouths"] = [o for k in fs for o in fs[k] if "_m" in o.name or "_gr" in o.name or "_cs" in o.name or "_sm" in o.name and "_smc" not in o.name]
    set_expr(p, 0, expr); vis(p["tears"], 0, False)

def set_expr(p, t, expr):
    for e, objs in p["faces"].items(): vis(objs, t, e == expr)

def hair(p, m, style="short"):
    n = p["name"]; h = p["head"]
    box(n + "_hair", (0, 0.03, 0.77), (0.8, 0.76, 0.18), m, h)
    box(n + "_hairb", (0, 0.34, 0.45), (0.8, 0.12, 0.62), m, h)
    if style == "tuft": box(n + "_tuft", (0.05, 0.0, 0.92), (0.16, 0.16, 0.2), m, h, rot=(0, 0.3, 0))
    if style == "fringe": box(n + "_fr", (0.1, -0.33, 0.66), (0.5, 0.08, 0.14), m, h)

def ppose(p, part, t, rx=0, ry=0, rz=0):
    if part in ("armL", "armR") and rx < -95: ry = -ry   # raised arms: positive ry on armL / negative on armR spread outward
    o = p[part]; o.rotation_euler = R(rx, ry, rz); o.keyframe_insert("rotation_euler", frame=F(t))

def seq(p, part, keys):
    for k in keys: ppose(p, part, *k)

def bkey(p, t, z=0.0, sq=1.0, rx=0.0, ry=0.0):
    """body reaction key: hop height, squash, lean"""
    b = p["body"]; b.location = (0, 0, z); s2 = 1 / math.sqrt(sq); b.scale = (s2, s2, sq); b.rotation_euler = R(rx, ry, 0)
    for path in ("location", "scale", "rotation_euler"): b.keyframe_insert(path, frame=F(t))

def hop(p, t, h=0.7, dur=0.5):
    """anticipation squash -> jump -> land squash -> settle (lands at t+dur)"""
    bkey(p, t - 0.14); bkey(p, t - 0.02, -0.08, 0.82); bkey(p, t + 0.06, 0.15, 1.12)
    bkey(p, t + dur * 0.5, h, 1.02); bkey(p, t + dur, 0, 0.84); bkey(p, t + dur + 0.1, 0, 1.06); bkey(p, t + dur + 0.2, 0, 1.0)

def neutral(p, t):
    for k in ("armL", "armR", "legL", "legR", "head"): ppose(p, k, t)
    bkey(p, t)

def put(p, t, loc, rz=0.0):
    dkey(p["root"], F(t), loc, (0, 0, rz))

def stand(p, t, loc, rz=0.0, expr=None):
    put(p, t, loc, rz); neutral(p, t)
    if expr: set_expr(p, t, expr)

def talk(p, t0, t1, per=0.11, big=1.9):
    objs = p["mouths"]; rnd = random.Random(int(t0 * 100))
    for o in objs: o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=F(t0) - 1)
    t = t0; k = 0
    while t < t1:
        for o in objs: o.scale = (1, 1, big if k % 2 == 0 else 0.55); o.keyframe_insert("scale", frame=F(t))
        t += per * rnd.uniform(0.8, 1.3); k += 1
    for o in objs: o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=F(t1) + 1)

def blinks(p, seed=0):
    n = p["name"]; objs = [o for o in bpy.data.objects if o.name.startswith(n + "_eye")]
    rnd = random.Random(seed); t = rnd.uniform(0.4, 1.6)
    while t < DUR:
        f = F(t)
        for o in objs:
            for ff, sc in ((f - 1, 1.0), (f, 0.1), (f + 2, 0.1), (f + 3, 1.0)):
                o.scale = (o.scale[0], 1, sc); o.keyframe_insert("scale", frame=ff)
        t += rnd.uniform(1.9, 3.6)

def idle(p, seed):
    rnd = random.Random(seed)
    osc(p["body"], "rotation_euler", 1, 0.028, rnd.uniform(2.3, 3.0), rnd.uniform(0, 6))
    osc(p["body"], "location", 2, 0.012, rnd.uniform(2.6, 3.3), rnd.uniform(0, 6))
    osc(p["head"], "rotation_euler", 0, 0.035, rnd.uniform(3.2, 4.0), rnd.uniform(0, 6))
    osc(p["head"], "rotation_euler", 2, 0.05, rnd.uniform(4.5, 6.0), rnd.uniform(0, 6))
    for a in ("armL", "armR"): osc(p[a], "rotation_euler", 1, 0.035 * (1 if a == "armR" else -1), rnd.uniform(2.6, 3.2), rnd.uniform(0, 6))

def walk(p, t0, t1, a, b, rz, step=0.34, amp=30, arms=True, ease=0.3, bob=0.09):
    """per-frame walk: eased start/stop along a->b, sine leg/arm swing, bob, sway"""
    T = t1 - t0; e = min(ease, T / 2)
    def s_of(t):  # trapezoid velocity: accelerate, cruise, decelerate (normalised distance 0..1)
        x = t - t0; vmax = 1 / (T - e)
        if x < e: return 0.5 * vmax * x * x / e
        if x > T - e: y = T - x; return 1 - 0.5 * vmax * y * y / e
        return vmax * (x - e / 2)
    r = p["root"]; r["dense"] = 1
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; s = clamp01(s_of(t))
        w = min(1, (t - t0) / e, (t1 - t) / e) if e > 0 else 1; w = eio(max(0, w))
        ph = (t - t0) / step * math.pi
        dkey(r, f, (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, a[2] + (b[2] - a[2]) * s), (0, 0, rz))
        sw = math.sin(ph) * amp * w
        p["legL"].rotation_euler = R(sw, 0, 0); p["legR"].rotation_euler = R(-sw, 0, 0)
        p["legL"].keyframe_insert("rotation_euler", frame=f); p["legR"].keyframe_insert("rotation_euler", frame=f)
        if arms:
            p["armL"].rotation_euler = R(-sw * 0.9, 0, -3); p["armR"].rotation_euler = R(sw * 0.9, 0, 3)
            p["armL"].keyframe_insert("rotation_euler", frame=f); p["armR"].keyframe_insert("rotation_euler", frame=f)
        bd = p["body"]; bd.location = (0, 0, bob * abs(math.sin(ph)) * w); bd.rotation_euler = (math.radians(4 * w), math.radians(3 * math.sin(ph) * w), 0)
        bd.scale = (1, 1, 1); bd.keyframe_insert("location", frame=f); bd.keyframe_insert("rotation_euler", frame=f); bd.keyframe_insert("scale", frame=f)

def sit(p, t):
    ppose(p, "legL", t, -88); ppose(p, "legR", t, -88)

# ---------- palette ----------
ORANGE = mat("theoS", (1.0, 0.42, 0.08)); JEANS = mat("jeans", (0.12, 0.25, 0.62)); BROWNH = mat("brownh", (0.35, 0.18, 0.06))
CAPB = mat("capb", (0.1, 0.45, 0.95)); LIME = mat("pipS", (0.5, 0.9, 0.15)); DKG = mat("pipP", (0.12, 0.38, 0.12))
GINGER = mat("ginger", (0.95, 0.45, 0.1)); PURP = mat("baronS", (0.45, 0.1, 0.62)); BLK = mat("blkc", (0.04, 0.04, 0.05))
PINK = mat("pink", (1.0, 0.6, 0.75)); BLOND = mat("blond", (1.0, 0.82, 0.35)); LBLUE = mat("mailS", (0.55, 0.75, 0.95)); NAVY = mat("navy", (0.08, 0.12, 0.35))
SKIN2 = mat("skin2", (0.68, 0.45, 0.3)); SKIN3 = mat("skin3", (0.42, 0.26, 0.16)); PALE = mat("pale", (1.0, 0.86, 0.75))
RED = mat("red", (0.9, 0.08, 0.1)); WHT = mat("wht", (0.97, 0.97, 0.95))

theo = char("theo", ORANGE, JEANS, C["skin"], shoe=mat("shoeW", (0.95, 0.95, 0.95))); face(theo, "smile"); hair(theo, BROWNH, "fringe")
box("theo_cap", (0, 0.05, 0.8), (0.8, 0.76, 0.2), CAPB, theo["head"]); box("theo_capb", (0, 0.5, 0.74), (0.6, 0.35, 0.06), CAPB, theo["head"])
box("theo_pocket", (0, -0.27, 1.32), (0.6, 0.04, 0.3), mat("theoS2", (0.9, 0.32, 0.05)), theo["body"])

pip = char("pip", LIME, DKG, C["skin"], shoe=RED, scale=0.74, hs=1.12); face(pip, "grin", big=1.25); hair(pip, GINGER, "tuft")
box("pip_hood", (0, 0.36, 0.3), (0.84, 0.16, 0.62), LIME, pip["head"])
for sx in (-0.24, 0.0, 0.24): box(f"pip_dot{sx}", (sx, -0.27, 1.55 + abs(sx) * 0.3), (0.12, 0.04, 0.12), DKG, pip["body"])
for sx in (-0.2, 0.2): box(f"pip_frk{sx}", (sx, -0.364, 0.33), (0.05, 0.01, 0.05), mat("freck", (0.75, 0.4, 0.2)), pip["head"])

baron = char("baron", PURP, BLK, PALE, shoe=BLK, scale=1.08); face(baron, "smug"); hair(baron, mat("grayh", (0.8, 0.8, 0.82)))
box("baron_hat", (0, 0, 1.15), (0.62, 0.6, 0.75), BLK, baron["head"]); box("baron_hatb", (0, 0, 0.84), (0.95, 0.92, 0.06), BLK, baron["head"])
box("baron_band", (0, 0, 0.93), (0.64, 0.62, 0.14), mat("bandP", (0.75, 0.2, 0.95)), baron["head"])
box("baron_must", (0, -0.375, 0.3), (0.44, 0.04, 0.07), BLK, baron["head"])
for sx in (-0.25, 0.25): box(f"baron_curl{sx}", (sx, -0.375, 0.35), (0.08, 0.04, 0.1), BLK, baron["head"])
cyl("baron_mono", (0.16, -0.385, 0.43), 0.11, 0.025, C["gold"], baron["head"], rot=R(90, 0, 0))
box("baron_tail", (0, 0.1, 0.72), (1.02, 0.36, 0.55), PURP, baron["body"])
for z in (1.25, 1.55, 1.85): box(f"baron_btn{z}", (0, -0.275, z), (0.1, 0.04, 0.1), C["gold"], baron["body"])
cane = empty("cane", (0, 0, 0), baron["handR"]); cyl("cane_s", (0, -0.5, 0.0), 0.05, 1.6, BLK, cane, rot=R(90, 0, 0), n=8); ball("cane_k", (0, -1.3, 0.0), 0.12, C["gold"], cane, sub=1)

baby = char("baby", PINK, PINK, C["skin"], shoe=PINK, scale=0.52, hs=1.4); face(baby, "smile", big=1.2); box("baby_tuft", (0, 0, 0.8), (0.14, 0.14, 0.22), BLOND, baby["head"])
SASH = mat("sash", (0.85, 0.08, 0.12), rough=0.3)
box("baby_sash", (0, 0, 1.5), (1.06, 0.58, 0.2), SASH, baby["body"], rot=R(0, 40, 0))

mail = char("mail", LBLUE, NAVY, SKIN2); face(mail, "smile"); hair(mail, BROWNH)
box("mail_cap", (0, -0.05, 0.8), (0.8, 0.8, 0.18), NAVY, mail["head"]); box("mail_capb", (0, -0.45, 0.73), (0.7, 0.3, 0.05), NAVY, mail["head"])
box("mail_bag", (0.6, 0, 1.25), (0.25, 0.7, 0.6), mat("bagb", (0.55, 0.32, 0.12)), mail["body"])

CR_S = [(0.95, 0.25, 0.55), (0.2, 0.7, 0.95), (0.98, 0.85, 0.2), (0.55, 0.3, 0.9), (0.2, 0.8, 0.5), (0.95, 0.5, 0.15), (0.3, 0.45, 0.95), (0.9, 0.2, 0.25)]
HAIRS = [BROWNH, BLOND, mat("blkh", (0.05, 0.04, 0.03)), GINGER, mat("grayh2", (0.75, 0.75, 0.78))]
SKINS = [C["skin"], SKIN2, SKIN3, PALE]
crowd = []
for i, sc in enumerate(CR_S):
    q = char(f"cr{i}", mat(f"crS{i}", sc), mat(f"crP{i}", (0.15 + 0.1 * (i % 3), 0.15, 0.3)), SKINS[i % 4]); face(q, "smile"); hair(q, HAIRS[i % 5], "fringe" if i % 2 else "short")
    crowd.append(q)

CAST = [theo, pip, baron, baby, mail] + crowd
for i, q in enumerate(CAST): put(q, 0, OFF); idle(q, i); blinks(q, i * 7 + 1)

# ---------- sandwich parts ----------
CRUST = mat("crust", (0.8, 0.38, 0.08), rough=0.45); CRUMB = mat("crumb", (1.0, 0.78, 0.4), rough=0.5)
HAM = mat("ham", (1.0, 0.5, 0.58), rough=0.3); CHEESE = mat("cheese", (1.0, 0.8, 0.1), rough=0.3)
LETT = mat("lettuce", (0.35, 0.85, 0.15), rough=0.35); TOM = mat("tomato", (0.95, 0.12, 0.08), rough=0.2)
PICK = mat("pickle", (0.32, 0.6, 0.1), rough=0.3); PICK2 = mat("pickle2", (0.55, 0.8, 0.25), rough=0.3); TOAST = mat("toast", (0.55, 0.28, 0.08), rough=0.5)
TH = dict(toast=0.36, bread=0.36, ham=0.12, cheese=0.08, lettuce=0.1, tomato=0.15, pickles=0.12, wheel=0.7)

def cyl_into(V, Fc, fm, mi, c, r, h, n=10, axis="z", ang=0.0):
    k = len(V)
    for zz in (-h / 2, h / 2):
        for i in range(n):
            a = 2 * math.pi * i / n; u, v = r * math.cos(a), r * math.sin(a)
            if axis == "z": p = (u, v, zz)
            else: p = (zz, u, v)
            ca, sa = math.cos(ang), math.sin(ang)
            V.append((c[0] + p[0] * ca - p[1] * sa, c[1] + p[0] * sa + p[1] * ca, c[2] + p[2]))
    for i in range(n): j = (i + 1) % n; Fc.append((k + i, k + j, k + n + j, k + n + i)); fm.append(mi)
    Fc.append(tuple(k + i for i in range(n - 1, -1, -1))); Fc.append(tuple(k + n + i for i in range(n))); fm += [mi, mi]

def layer_geo(kind, V, Fc, fm, z0, w=2.3, rnd=None):
    """append one layer to a mesh; materials: 0 crust 1 crumb 2 ham 3 cheese 4 lettuce 5 tomato 6 pickle 7 toast"""
    rnd = rnd or random
    if kind == "bread":
        cube_into(V, Fc, (0, 0, z0 + 0.18), (w, w, 0.34), fm, 0); cube_into(V, Fc, (0, 0, z0 + 0.18), (w - 0.14, w - 0.14, 0.36), fm, 1)
    elif kind == "toast":
        cube_into(V, Fc, (0, 0, z0 + 0.18), (w, w, 0.34), fm, 7)
    elif kind == "ham":
        cyl_into(V, Fc, fm, 2, (0.1, -0.05, z0 + 0.06), w * 0.6, 0.12, n=14)
    elif kind == "cheese":
        k = len(V); cube_into(V, Fc, (0, 0, z0 + 0.04), (w * 0.95, w * 0.95, 0.08), fm, 3)
        a = rnd.uniform(0.6, 0.9)
        for i in range(k, len(V)):
            x, y, z = V[i]; V[i] = (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)
    elif kind == "lettuce":
        for i in range(6):
            a = i * math.pi / 3 + rnd.uniform(-0.2, 0.2)
            cube_into(V, Fc, (math.cos(a) * w * 0.36, math.sin(a) * w * 0.36, z0 + 0.05 + 0.02 * (i % 2)), (w * 0.55, w * 0.55, 0.08), fm, 4)
    elif kind == "tomato":
        for dx, dy in ((-0.55, -0.4), (0.5, -0.35), (0.0, 0.5)): cyl_into(V, Fc, fm, 5, (dx, dy, z0 + 0.075), 0.5, 0.15, n=12)
    elif kind == "pickles":
        for i in range(6):
            a = i * math.pi / 3 + 0.3; cyl_into(V, Fc, fm, 6, (math.cos(a) * 0.65, math.sin(a) * 0.65, z0 + 0.06), 0.3, 0.12, n=10)
    elif kind == "wheel":
        cyl_into(V, Fc, fm, 3, (0, 0, z0 + 0.35), 1.45, 0.7, n=20)
    return z0 + TH[kind]

SMATS = [CRUST, CRUMB, HAM, CHEESE, LETT, TOM, PICK, TOAST]
def layer_obj(name, kind, parent, z, w=2.3, seed=0):
    V = []; Fc = []; fm = []; layer_geo(kind, V, Fc, fm, 0.0, w, random.Random(seed))
    o = mesh_from(name, V, Fc, SMATS, fm); o.parent = parent; o.location = (0, 0, z); o["layer"] = 1
    return o

def stack(name, kinds, loc, w=2.3):
    root = empty(name, OFF); root["dense"] = 1
    z = 0.0; L = []
    for i, k in enumerate(kinds):
        L.append((layer_obj(f"{name}_{i}", k, root, z, w, i), z)); z += TH[k]
    return dict(root=root, layers=L, h=z, home=loc)

def drop_in(o, z, t, h=2.2, dur=0.22):
    """layer falls in from above, lands at t with a squash"""
    o["dense"] = 1
    dkey(o, F(t - dur) - 1, (0, 0, z + h), None, (0.001, 0.001, 0.001))
    for f in range(F(t - dur), F(t) + 1):
        u = clamp01(((f - 1) / FPS - (t - dur)) / dur); dkey(o, f, (0, 0, z + h * (1 - u * u)), None, (1, 1, 1))
    for dt, s in ((0.04, (1.12, 1.12, 0.6)), (0.1, (0.96, 0.96, 1.15)), (0.16, (1, 1, 1))): dkey(o, F(t + dt), (0, 0, z), None, s)

def show_all(S_, t, on=True):
    for o, z in S_["layers"]: dkey(o, F(t), (0, 0, z), None, (1, 1, 1) if on else (0.001, 0.001, 0.001))

def wobble(o, t0, t1, a0, a1, per=0.9, base=(0, 0, 0), loc=None):
    def fn(t):
        u = clamp01((t - t0) / max(1e-3, t1 - t0)); a = a0 + (a1 - a0) * u
        return (loc, (base[0] + math.radians(a) * math.sin(2 * math.pi * t / per), base[1] + math.radians(a * 0.6) * math.sin(2 * math.pi * t / (per * 1.37) + 1), base[2]), None)
    track(o, t0, t1, fn)

# ---------- set: town square ----------
SP = (29.0, -12.5); TRP = (25.0, -12.2); CAFE = (19.0, -11.5); STG = (33.0, -25.5); WT = (46.5, -10.5)
box("plaza", (33, -17, 0.03), (30, 21, 0.06), C["plaza"])
V = []; Fc = []
for x in range(19, 48, 2):
    for y in range(-27, -7, 2): cube_into(V, Fc, (x, y, 0.065), (1.84, 1.84, 0.01))
mesh_from("plazatiles", V, Fc, [mat("tile", (0.97, 0.85, 0.62), rough=0.45)])
cyl("plate", (SP[0], SP[1], 0.1), 1.7, 0.12, WHT)
# stage
box("stage", (STG[0], STG[1], 0.5), (8, 4, 1.0), mat("stageR", (0.85, 0.12, 0.15)))
box("stage_top", (STG[0], STG[1], 1.02), (8.2, 4.2, 0.08), C["wood"])
for i in range(3): box(f"step{i}", (STG[0], STG[1] + 2.2 + i * 0.4, 0.17 + 0.33 * (2 - i) / 2), (2.4, 0.4, 0.34 + 0.33 * (2 - i)), C["wood"])
for sx in (-3.6, 3.6): box(f"stpole{sx}", (STG[0] + sx, STG[1] - 1.7, 3.0), (0.25, 0.25, 4.0), C["gold"])
box("stboard", (STG[0], STG[1] - 1.7, 4.6), (7.6, 0.2, 1.3), mat("stboardB", (0.15, 0.35, 0.85)))
MAYT = mat("goldtext", (1.0, 0.8, 0.2), rough=0.2, emit=0.3)
def text3d(name, body, loc, size, m, rot=(90, 0, 0), parent=None, extrude=0.03):
    bpy.ops.object.text_add(location=loc); tx = bpy.context.active_object; tx.name = name
    tx.data.body = body; tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"; tx.data.size = size; tx.data.extrude = extrude
    tx.rotation_euler = R(*rot); tx.data.materials.append(m)
    if parent: tx.parent = parent; tx.location = loc
    return tx
text3d("st_txt", "MAYOR", (STG[0], STG[1] - 1.58, 4.6), 1.0, MAYT, rot=(90, 0, 180))
# high chair
HC = (STG[0], STG[1] - 0.3)
for dx in (-0.45, 0.45):
    for dy in (-0.45, 0.45): box(f"hcl{dx}{dy}", (HC[0] + dx, HC[1] + dy, 1.5), (0.1, 0.1, 1.0), WHT)
box("hc_seat", (HC[0], HC[1], 2.03), (1.1, 1.1, 0.1), WHT); box("hc_back", (HC[0], HC[1] - 0.55, 2.6), (1.1, 0.1, 1.1), WHT)
box("hc_tray", (HC[0], HC[1] + 0.62, 2.45), (1.2, 0.3, 0.06), mat("trayp", (0.6, 0.85, 1.0)))
SEATZ = 2.08
# water tower
for dx in (-2.2, 2.2):
    for dy in (-2.2, 2.2): box(f"wtl{dx}{dy}", (WT[0] + dx, WT[1] + dy, 6.5), (0.35, 0.35, 13.0), mat("wtleg", (0.55, 0.6, 0.68)))
cyl("wt_tank", (WT[0], WT[1], 15.0), 3.2, 4.2, mat("wtank", (0.45, 0.75, 0.95)), n=24)
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=3.5, depth=1.8, location=(WT[0], WT[1], 18.0)); o = bpy.context.active_object; o.name = "wt_roof"; o.data.materials.append(mat("wroof", (0.9, 0.25, 0.2)))
cyl("wt_band", (WT[0], WT[1], 13.2), 3.25, 0.3, WHT, n=24)
WT_TOP = 18.9
# cafe (Pip lands on its roof)
box("cafe", (CAFE[0], CAFE[1], 2.1), (5, 5, 4.2), mat("cafeW", (0.55, 0.9, 0.8)))
box("cafe_roof", (CAFE[0], CAFE[1], 4.25), (5.3, 5.3, 0.1), mat("cafeR", (0.95, 0.95, 0.9)))
for sx, sy, w, d in ((0, -2.6, 5.4, 0.25), (0, 2.6, 5.4, 0.25), (-2.6, 0, 0.25, 5.4), (2.6, 0, 0.25, 5.4)): box(f"cafe_par{sx}{sy}", (CAFE[0] + sx, CAFE[1] + sy, 4.45), (w, d, 0.4), mat("cafeR", (0.95, 0.95, 0.9)))
ROOFZ = 4.3
for i in range(8): box(f"awn{i}", (CAFE[0] + 2.75, CAFE[1] - 2.1 + i * 0.6, 3.0), (0.8, 0.6, 0.08), RED if i % 2 else WHT, rot=(0, -0.35, 0))
box("cafe_door", (CAFE[0] + 2.53, CAFE[1] + 0.8, 1.1), (0.08, 1.2, 2.2), C["door"]); box("cafe_win", (CAFE[0] + 2.53, CAFE[1] - 1.0, 1.6), (0.08, 1.8, 1.4), C["win"])
text3d("cafe_txt", "CAFE", (CAFE[0] + 2.6, CAFE[1], 3.65), 0.55, MAYT, rot=(90, 0, 90))
# market stalls, planters, balloons, benches
STR = [RED, mat("stY", (1, 0.8, 0.1)), mat("stB", (0.2, 0.5, 0.95)), mat("stG", (0.3, 0.8, 0.35))]
for i, (x, y) in enumerate([(22.5, -20.5), (43.5, -20.5), (41.5, -15.5)]):
    box(f"stall{i}", (x, y, 0.6), (2.6, 1.4, 1.2), C["wood"])
    for k in range(6): box(f"stalla{i}_{k}", (x - 1.3 + 0.26 + k * 0.52, y, 2.6), (0.52, 1.8, 0.1), STR[i] if k % 2 else WHT, rot=(0.2, 0, 0))
    for dx in (-1.2, 1.2): box(f"stallp{i}{dx}", (x + dx, y - 0.6, 1.3), (0.1, 0.1, 2.6), WHT)
FLW = [mat("fl1", (1, 0.3, 0.5), emit=0.1), mat("fl2", (1, 0.85, 0.2)), mat("fl3", (0.6, 0.4, 1.0)), mat("fl4", (1, 1, 1))]
for i, (x, y) in enumerate([(19.2, -7.8), (47, -7.8), (19.2, -16), (47, -18), (24, -27), (42, -27)]):
    box(f"planter{i}", (x, y, 0.4), (1.6, 1.6, 0.8), mat("planter", (0.9, 0.6, 0.35)))
    ball(f"bush{i}", (x, y, 1.1), 0.75, C["leaf2"], sub=2, scale=(1, 1, 0.7))
    for k in range(5): ball(f"flw{i}_{k}", (x + 0.5 * math.cos(k * 1.3), y + 0.5 * math.sin(k * 1.3), 1.45), 0.16, FLW[(i + k) % 4], sub=1)
BAL = [RED, mat("balY", (1, 0.85, 0.1), rough=0.15), mat("balB", (0.2, 0.55, 1.0), rough=0.15), mat("balP", (0.95, 0.4, 0.8), rough=0.15), mat("balG", (0.3, 0.9, 0.4), rough=0.15)]
for i, (x, y) in enumerate([(STG[0] - 4.3, STG[1] - 1.5), (STG[0] + 4.3, STG[1] - 1.5), (20.5, -8.6), (45.5, -8.6)]):
    for k in range(5):
        bx, by, bz = x + 0.5 * math.cos(k * 1.26), y + 0.5 * math.sin(k * 1.26), 5.6 + 0.5 * (k % 2)
        ball(f"bal{i}_{k}", (bx, by, bz), 0.42, BAL[(k + i) % 5], sub=2, scale=(1, 1, 1.18))
        box(f"bals{i}_{k}", ((bx + x) / 2, (by + y) / 2, bz / 2), (0.02, 0.02, bz), WHT)
for i, (x, y) in enumerate([(37, -9.0), (22, -16.5)]):
    box(f"bench{i}", (x, y, 0.5), (2.4, 0.7, 0.12), C["wood"]); box(f"benchb{i}", (x, y + 0.32, 0.9), (2.4, 0.1, 0.6), C["wood"])
    for dx in (-1.0, 1.0): box(f"benchl{i}{dx}", (x + dx, y, 0.25), (0.12, 0.6, 0.5), C["post"])
# bunting over the plaza
BUNT = [mat("bu%d" % i, c) for i, c in enumerate([(0.95, 0.15, 0.15), (1.0, 0.8, 0.1), (0.15, 0.5, 0.95), (0.2, 0.8, 0.3), (0.9, 0.3, 0.8)])]
V = []; Fc = []; fm = []; Vs = []; Fs = []
for (xa, ya), (xb, yb) in [((19.5, -8.0), (46.5, -8.0)), ((STG[0] - 3.6, STG[1] - 1.7), (19.5, -8.0)), ((STG[0] + 3.6, STG[1] - 1.7), (46.5, -8.0))]:
    n = 30
    for i in range(n):
        u0, u1 = i / n, (i + 0.75) / n
        za, zb = 5.4 - 1.0 * math.sin(math.pi * u0), 5.4 - 1.0 * math.sin(math.pi * u1)
        pa = (xa + (xb - xa) * u0, ya + (yb - ya) * u0); pb = (xa + (xb - xa) * u1, ya + (yb - ya) * u1)
        k = len(V); V += [(pa[0], pa[1], za), (pb[0], pb[1], zb), ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2, (za + zb) / 2 - 0.55)]; Fc.append((k, k + 1, k + 2)); fm.append(i % 5)
bo = mesh_from("bunting", V, Fc, BUNT, fm); sol = bo.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.03
for sx in (19.5, 46.5): box(f"buntpole{sx}", (sx, -8.0, 2.8), (0.15, 0.15, 5.6), WHT)
# mailbox (plain red, no logos)
MB = (25.0, -8.0)
box("mb_post", (MB[0], MB[1], 0.55), (0.14, 0.14, 1.1), C["post"]); box("mb_box", (MB[0], MB[1], 1.35), (0.55, 0.8, 0.55), RED)
box("mb_slot", (MB[0] + 0.28, MB[1], 1.45), (0.02, 0.45, 0.07), C["black"]); box("mb_flag", (MB[0] - 0.3, MB[1] + 0.2, 1.6), (0.04, 0.08, 0.35), mat("flagY", (1, 0.8, 0.1)))
# trampoline
cyl("tr_frame", (TRP[0], TRP[1], 0.8), 1.6, 0.16, mat("trframe", (0.15, 0.5, 1.0)), n=24)
trmat = cyl("tr_mat", (TRP[0], TRP[1], 0.82), 1.42, 0.06, C["black"], n=24)
for k in range(6): box(f"trleg{k}", (TRP[0] + 1.45 * math.cos(k * 1.047), TRP[1] + 1.45 * math.sin(k * 1.047), 0.4), (0.1, 0.1, 0.8), mat("trframe", (0.15, 0.5, 1.0)))
TRZ = 0.85
# ladder (leans on the tower's west side)
LAD = empty("ladder", OFF); LAD["dense"] = 1
V = []; Fc = []
for sx in (-0.42, 0.42): cube_into(V, Fc, (sx, 0, 2.8), (0.12, 0.12, 5.6))
for i in range(12): cube_into(V, Fc, (0, 0, 0.35 + i * 0.44), (0.84, 0.08, 0.08))
lo = mesh_from("ladder_m", V, Fc, [mat("ladderM", (0.95, 0.65, 0.1))]); lo.parent = LAD
LADB = (SP[0], SP[1] - 2.55, 0.0); LADANG = math.radians(13)   # south side, leans toward +y
def on_ladder(s, back=0.42):  # feet position at height s along the ladder
    return (LADB[0], LADB[1] + s * math.sin(LADANG) - back, s * math.cos(LADANG))

# ---------- sandwiches ----------
T1K = ["bread", "ham", "cheese"] + ["bread"] * 12
tw1 = stack("tw1", T1K, SP)
T2K = ["bread", "lettuce", "ham", "cheese", "tomato", "bread", "ham", "pickles", "cheese", "bread", "lettuce", "tomato", "ham", "bread", "cheese",
       "bread", "pickles", "ham", "lettuce", "bread", "cheese", "tomato", "ham", "bread", "lettuce", "cheese", "pickles", "bread"]
tw2 = stack("tw2", T2K, SP)
CUTI = 14  # gull steals layers CUTI..end
t2top = empty("t2top", (0, 0, tw2["layers"][CUTI][1]), tw2["root"]); t2top["dense"] = 1
for o, z in tw2["layers"][CUTI:]: o.parent = t2top; o.location = (0, 0, z - tw2["layers"][CUTI][1])
TW2H = tw2["h"]
# mega tower: one mesh, ~48 m
MK = []; rr = random.Random(9); z = 0.0
FILL = ["ham", "cheese", "lettuce", "tomato", "pickles"]
V = []; Fc = []; fm = []
while z < 47.5:
    k = "bread" if len(MK) % 3 == 0 else ("wheel" if rr.random() < 0.06 else rr.choice(FILL))
    MK.append(k); z = layer_geo(k, V, Fc, fm, z, 2.3, rr)
MEGAH = z
mega_o = mesh_from("mega_m", V, Fc, SMATS, fm); mega = empty("mega", OFF); mega["dense"] = 1; mega_o.parent = mega
cyl("mega_pick", (0.85, 0.85, MEGAH + 1.0), 0.05, 2.0, C["wood"], mega, n=6); box("mega_flag", (1.2, 0.85, MEGAH + 1.7), (0.7, 0.03, 0.45), RED, mega)
ball("mega_olive", (0.85, 0.85, MEGAH + 0.25), 0.3, PICK, mega, sub=2)
# crumb tower: all bread, on the baron's truck
V = []; Fc = []; fm = []; z = 0.0
for i in range(52): z = layer_geo("bread", V, Fc, fm, z, 2.2)
CRUMBH = z
# ---------- baron's truck ----------
TRUCK = empty("truck", OFF); TRUCK["dense"] = 1
TP = mat("truckP", (0.5, 0.12, 0.7), rough=0.25)
box("tr_cab", (-2.4, 0, 1.5), (2.0, 2.5, 1.9), TP, TRUCK); box("tr_hood", (-3.8, 0, 1.0), (1.0, 2.4, 1.0), TP, TRUCK)
box("tr_ws", (-3.42, 0, 1.95), (0.06, 2.2, 0.8), C["win"], TRUCK); box("tr_bed", (1.0, 0, 0.95), (4.8, 2.6, 0.6), TP, TRUCK)
box("tr_trim", (-0.5, 0, 0.65), (7.6, 2.66, 0.12), C["gold"], TRUCK); box("tr_grill", (-4.32, 0, 0.95), (0.06, 1.8, 0.6), C["silver"], TRUCK)
for dy in (-0.8, 0.8): box(f"tr_hl{dy}", (-4.33, dy, 1.2), (0.05, 0.35, 0.25), mat("hl", (1, 0.95, 0.7), emit=2))
WHEELS = []
for dx in (-3.2, 2.4):
    for dy in (-1.3, 1.3):
        wp = empty(f"whp{dx}{dy}", (dx, dy, 0.55), TRUCK); WHEELS.append(wp)
        cyl(f"wh{dx}{dy}", (0, 0, 0), 0.55, 0.4, C["black"], wp, rot=R(90, 0, 0)); cyl(f"whc{dx}{dy}", (0, -0.21 if dy < 0 else 0.21, 0), 0.25, 0.04, C["gold"], wp, rot=R(90, 0, 0), n=6)
CRUMBT = empty("crumbt", (1.0, 0, 1.25), TRUCK)
co = mesh_from("crumb_m", V, Fc, SMATS, fm); co.parent = CRUMBT
box("crumb_flag", (0.4, 0, CRUMBH + 1.4), (0.8, 0.03, 0.5), PURP, CRUMBT); cyl("crumb_pick", (0, 0, CRUMBH + 0.9), 0.05, 1.8, C["gold"], CRUMBT, n=6)
CABZ = 2.45
# ---------- small props ----------
def prop_pickle(name, parent, loc=(0, 0, 0), s=1.0, rot=(90, 0, 0)):
    o = cyl(name, loc, 0.16 * s, 0.75 * s, PICK, parent, rot=R(*rot), n=10)
    for k in range(4): ball(f"{name}_b{k}", (0.15 * s * math.cos(k * 1.6), 0.15 * s * math.sin(k * 1.6), -0.25 * s + k * 0.17 * s), 0.05 * s, PICK2, o, sub=1)
    return o
def jar(name, parent, loc):
    j = empty(name, loc, parent)
    cyl(name + "_g", (0, 0, 0), 0.32, 0.65, mat("jarg", (0.7, 0.9, 0.75), rough=0.08), j); cyl(name + "_l", (0, 0, 0.38), 0.34, 0.12, RED, j)
    box(name + "_lab", (0, -0.31, 0.0), (0.42, 0.05, 0.3), mat("jarlab", (1, 0.9, 0.3)), j)
    return j
pip_pk = empty("pip_pk", (0, 0, 0), pip["handR"]); prop_pickle("pip_pickle", pip_pk, (0, -0.15, -0.1), 1.3, rot=(0, 0, 0))
pip_jar = jar("pip_jar", pip["handL"], (0.0, -0.3, -0.15))
theo_bread = empty("theo_bread", (0, 0, 0), theo["handR"]); layer_obj("theo_bread_m", "bread", theo_bread, -0.1, 1.2)
mail_bread = layer_obj("mail_hatbread", "bread", mail["head"], 0.95, 0.9)
mail_slice = empty("mail_slice", (0, 0, 0), mail["handR"]); layer_obj("mail_slice_m", "bread", mail_slice, 0.0, 0.7).rotation_euler = R(90, 0, 0)
cracker = empty("cracker", (0, 0, 0), baby["handR"])
for z_, m_ in ((0.0, mat("crk", (0.95, 0.6, 0.2))), (0.12, CHEESE), (0.2, mat("crk", (0.95, 0.6, 0.2)))): box(f"crk{z_}", (0, -0.4, z_ - 0.2), (1.0, 1.0, 0.12), m_, cracker)
toast = empty("toast", (0, 0, 0), baron["handL"]); layer_obj("toast_m", "toast", toast, -0.1, 0.9)
theo_sash = box("theo_sash", (0, 0, 1.5), (1.08, 0.58, 0.22), SASH, theo["body"], rot=R(0, -40, 0))
bulb = empty("bulb", OFF); ball("bulb_g", (0, 0, 0.25), 0.3, mat("bulbY", (1, 0.85, 0.2), emit=1.6), bulb, sub=2); cyl("bulb_b", (0, 0, -0.2), 0.17, 0.3, C["silver"], bulb, n=10); bulb["dense"] = 1
for o in (theo_bread, mail_slice, cracker, toast, pip_pk, pip_jar): o["dense"] = 1; dkey(o, 1, None, None, (0.001, 0.001, 0.001))
dkey(theo_sash, 1, None, None, (0.001, 0.001, 0.001)); vis([mail_bread], 0, False)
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
# seagull
gull = empty("gull", OFF); gull["dense"] = 1
ball("gull_b", (0, 0, 0), 0.45, WHT, gull, sub=2, scale=(1.6, 0.8, 0.75)); ball("gull_h", (-0.7, 0, 0.3), 0.28, WHT, gull, sub=2)
box("gull_bk", (-1.0, 0, 0.25), (0.3, 0.1, 0.1), mat("beak", (1, 0.6, 0.05)), gull)
for sx in (-0.12, 0.12): box(f"gull_e{sx}", (-0.82, sx * 2, 0.38), (0.06, 0.04, 0.06), C["black"], gull)
GW = []
for sy in (-1, 1):
    wp = empty(f"gull_wp{sy}", (0, 0.25 * sy, 0.15), gull); GW.append(wp)
    box(f"gull_w{sy}", (0, 0.75 * sy, 0), (0.7, 1.5, 0.08), mat("gwing", (0.75, 0.78, 0.82)), wp)
# tumbleweed
tumble = empty("tumble", OFF); tumble["dense"] = 1
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.55); tw_ = bpy.context.active_object; tw_.name = "tumble_m"; tw_.parent = tumble
tw_.data.materials.append(mat("tumbleM", (0.65, 0.45, 0.2), rough=0.8)); wf = tw_.modifiers.new("wf", "WIREFRAME"); wf.thickness = 0.06
# pickle mountain (one mesh)
V = []; Fc = []; fm = []; rp = random.Random(4)
for i in range(110):
    h = rp.uniform(0, 1) ** 1.6; ang = rp.uniform(0, 2 * math.pi); rad = (1 - h) * 2.3 * rp.uniform(0.2, 1)
    cyl_into(V, Fc, fm, i % 2, (math.cos(ang) * rad, math.sin(ang) * rad, 0.2 + h * 3.6), 0.2, 0.8, n=8, axis="x", ang=rp.uniform(0, 3.14))
pile = empty("pile", OFF); pile["dense"] = 1; po = mesh_from("pile_m", V, Fc, [PICK, PICK2], fm); po.parent = pile
# giant fork
fork = empty("fork", OFF); fork["dense"] = 1; FM = mat("forkM", (0.9, 0.92, 0.95), rough=0.12)
box("fork_h", (0, 0, 16), (1.1, 0.35, 16), FM, fork); box("fork_n", (0, 0, 7.4), (2.6, 0.4, 1.4), FM, fork)
for k in range(4): box(f"fork_t{k}", (-1.05 + k * 0.7, 0, 4.2), (0.32, 0.32, 5.6), FM, fork)
# cloud ring the mega tower punches through
for k, a in enumerate([-10, 40, 100, 160, 220, 270]):
    a = math.radians(a); cloud(f"ring{k}", SP[0] + math.cos(a) * 9.5, SP[1] + math.sin(a) * 9.5, 40 + (k % 3), n=3, r0=3, r1=4.3)
# townsfolk items
ITEMS = {}
def item(name, kind):
    e = empty(name, OFF); e["dense"] = 1
    if kind == "lettuce": ball(name + "_m", (0, 0, 0), 0.5, LETT, e, sub=2)
    elif kind == "tomato": ball(name + "_m", (0, 0, 0), 0.45, TOM, e, sub=2); box(name + "_st", (0, 0, 0.45), (0.15, 0.15, 0.12), C["leaf"], e)
    elif kind == "wheel": cyl(name + "_m", (0, 0, 0), 0.9, 0.55, CHEESE, e, n=20)
    elif kind == "loaf": box(name + "_m", (0, 0, 0), (0.9, 0.5, 0.5), CRUST, e)
    ITEMS[name] = e; return e
