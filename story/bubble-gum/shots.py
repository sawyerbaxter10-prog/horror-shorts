# ================= TIMELINE (word-timed) =================
def at(o, t, loc, rot=(0, 0, 0), scl=None): dkey(o, F(t), loc, rot, scl)
PM = dict(mach=MACH, big1=big1, bigC=bigC, bigX=bigX, bigT=bigT)
for o in PM.values(): at(o, 0, OFF)
def props(t, **kw):
    """place listed props (loc, rot, scale), send every other prop off-stage at shot start t"""
    for k, o in PM.items():
        if k in kw: v = kw[k]; at(o, t, v[0], v[1] if len(v) > 1 else (0, 0, 0), v[2] if len(v) > 2 else (1, 1, 1))
        else: at(o, t, OFF)

def hide(o, t): dkey(o, F(t), None, None, (0.001,) * 3)
def show(o, t, on=True): dkey(o, F(t), None, None, (1, 1, 1) if on else (0.001, 0.001, 0.001))
def reset(t):
    """every shot start: hide transient bits; persistent gags (pink brows, pink dog, goo) follow the story"""
    for o in [jb, bb, dog_b, splat, gball, keys, clip, hw] + crowd_b: hide(o, t)
    show(brows, t, t >= 15.9); show(dcoat, t, t >= 28.0); show(dcoat_h, t, t >= 28.0)
    for o in GOO: show(o, t, t >= 57.5)
    for d in DOORS: dkey(d, F(t), None, (0, 0, 0))
    vis(strg_eyes, t, True); dog_put(t, OFF)

def stage(t, spots):
    reset(t)
    used = {id(s[0]) for s in spots}
    for q in CAST:
        if id(q) not in used: put(q, t, OFF)
    for s in spots: stand(s[0], t, s[1], s[2], s[3] if len(s) > 3 else None)

def popin(o, t, s=1.0, dur=0.3):
    dkey(o, F(t) - 1, None, None, (0.001,) * 3)
    for f in range(F(t), F(t + dur) + 1):
        u = ((f - 1) / FPS - t) / dur; v = s * eback(u, 2.4); dkey(o, f, None, None, (max(v, 0.001),) * 3)

def grow(o, t0, t1, s0, s1, wob=0.035, ease=None, per=0.33):
    """bubble inflates per frame with a soft wobble"""
    ease = ease or (lambda u: 1 - (1 - clamp01(u)) ** 2)
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; u = (t - t0) / max(1e-3, t1 - t0); s = s0 + (s1 - s0) * ease(u)
        w = wob * math.sin(2 * math.pi * t / per); dkey(o, f, None, None, (s * (1 + w), s * (1 + w), s * (1 - w)))

def popb(o, t, s, name, loc_fn=None, m=GUM, bs=1.0):
    """bubble bursts at t: tiny overshoot then gone, gum droplets fly"""
    dkey(o, F(t) - 1, None, None, (s * 1.08,) * 3); dkey(o, F(t), None, None, (0.001,) * 3)
    if loc_fn: burst(name, t, loc_fn, bs, 12, m)

def mouth_world(p, loc, rz, sc=1.0, head_rx=0.0):
    """approx world position of a character's mouth when standing at loc facing rz"""
    hz = (2.02 + 0.22) * sc
    return (loc[0] + 0.4 * sc * math.sin(rz), loc[1] - 0.4 * sc * math.cos(rz), loc[2] + hz)

EV = []   # (time, sfx kind)
def sfx(t, k): EV.append(dict(t=round(t, 3), k=k))
def chew(p, t0, t1): talk(p, t0, t1, 0.2, 1.5)
def dim(path_o, attr, a, b, t0, t1):
    setattr(path_o, attr, a); path_o.keyframe_insert(attr, frame=F(t0))
    for f in range(F(t0), F(t1) + 1):
        u = eio(((f - 1) / FPS - t0) / (t1 - t0)); setattr(path_o, attr, a + (b - a) * u); path_o.keyframe_insert(attr, frame=f)
def setl(t, sun_e, fill_e, rim_e, amb, sky):
    for o_, a_, v_ in ((SUNL, "energy", sun_e), (FILLL, "energy", fill_e), (RIML, "energy", rim_e), (WORLD_AMB, "default_value", amb), (WORLD_SKY, "default_value", sky)):
        setattr(o_, a_, v_); o_.keyframe_insert(a_, frame=F(t))
LIT = (2.7, 0.6, 1.4, 0.55, 1.0); SHADE = (1.0, 0.45, 0.6, 0.34, 0.55)
setl(0, *LIT)

J0 = (CP[0], CP[1], 0)
def to_cam(px, py, cx, cy): return face_dir(px, py, cx, cy)

# ===== A1 0-5.45 HOOK: Jace's bubble swells huge in front of the candy factory, Bean cheers =====
stage(0, [(jace, J0, to_cam(28, -14.5, 28.7, -8.6) - 1.05, "O"), (bean, (29.9, -13.4, 0), to_cam(29.9, -13.4, 28.7, -8.6), "grin"),
          (crowd[0], (25.2, -19.5, 0), math.pi, "O"), (crowd[3], (31.6, -20.0, 0), math.pi + 0.3, "grin"), (crowd[1], (23.8, -20.5, 0), math.pi - 0.3, "O")])
grow(jb, 0, 4.9, 0.55, 1.75, 0.05)
dkey(jb, F(4.9) + 1, None, None, (1.75,) * 3)
for f in range(F(4.9) + 1, F(5.45) + 1):
    t = (f - 1) / FPS; w = 0.06 * math.sin(2 * math.pi * t / 0.16); dkey(jb, f, None, None, (1.75 * (1 + w), 1.75 * (1 + w), 1.75 * (1 - w)))
bkey(jace, 0, 0, 1, -6); bkey(jace, 2.0, 0, 1, -10); bkey(jace, 4.0, 0, 1, -14, 6); bkey(jace, 4.9, 0, 1, -16, -6); bkey(jace, 5.45, 0, 1, -12, 4)
seq(jace, "armL", [(0, -40, 0, -30), (1.6, -50, 0, -40), (2.05, -150, 20, 0), (2.4, -120, 0, -20), (4.0, -130, 0, -30), (4.9, -165, 25, 0), (5.45, -150, 20, 0)])
seq(jace, "armR", [(0, -40, 0, 30), (1.6, -50, 0, 40), (2.05, -150, -20, 0), (2.4, -120, 0, 20), (4.0, -130, 0, 30), (4.9, -165, -25, 0), (5.45, -150, -20, 0)])
seq(jace, "head", [(0, -8, 0, 0), (5.45, -14, 0, 0)])
show(clip, 0)
seq(bean, "armR", [(0, -160, 0, 0), (0.6, -175, -20, 0), (1.2, -160, 0, 0), (1.8, -175, -20, 0), (2.4, -160, 0, 0), (3.75, -175, -25, 0)])
seq(bean, "armL", [(0, -70, 0, 20), (5.45, -70, 0, 20)])
hop(bean, 0.35, 0.5, 0.42); hop(bean, 1.55, 0.5, 0.42); hop(bean, 3.75, 0.85, 0.5)
seq(crowd[0], "armL", [(0, -20, 0, 0), (2.4, -20, 0, 0), (2.6, -160, 20, 0)]); seq(crowd[3], "armR", [(0, -20, 0, 0), (3.6, -20, 0, 0), (3.8, -170, -15, 0)])
seq(crowd[1], "armR", [(0, -60, 0, 30), (5.45, -60, 0, 30)])
set_expr(jace, 2.4, "worried"); set_expr(jace, 4.75, "O")
sparkle("spkA1", 3.75, (FAC[0], FRONT + 0.6, 2.2), 1.6); sparkle("spkA1b", 4.45, (FAC[0] - 3.5, FRONT + 0.6, 6.6), 1.4)
sfx(0.05, "stretch"); sfx(0.4, "boing_s"); sfx(1.6, "boing_s"); sfx(2.03, "squeak"); sfx(3.75, "chime"); sfx(3.8, "boing"); sfx(4.75, "stretch_s")

# ===== B1 5.45-7.62 one whole year of practice: small bubbles pop pop pop =====
B1P = (11.0, 3.4, 0)
stage(5.45, [(jace, B1P, -0.95, "smile")])
for k, (a, b) in enumerate([(5.5, 6.05), (6.2, 6.72), (6.85, 7.35)]):
    grow(jb, a, b, 0.05, 0.45 + 0.1 * k, 0.03); popb(jb, b, 0.45 + 0.1 * k, f"bstB1{k}", mouth_world(jace, B1P, -0.95), bs=0.35)
    hide(jb, b + 0.02); sfx(b, "pop_s"); sfx(a + 0.05, "stretch_s")
    bkey(jace, b - 0.08); bkey(jace, b, 0, 1, 8); bkey(jace, b + 0.15, 0, 1)
    set_expr(jace, b, "O"); set_expr(jace, b + 0.2, "smile")
chew(jace, 7.38, 7.62)
seq(jace, "armL", [(5.45, -10, 0, -5), (7.35, -10, 0, -5), (7.5, -165, 25, 0)]); seq(jace, "armR", [(5.45, -70, 0, 40), (7.35, -70, 0, 40), (7.5, -165, -25, 0)])
seq(jace, "head", [(5.45, 0, 0, 0), (7.62, -5, 0, 0)])

# ===== B2 7.62-9.92 little cousin Bean is my coach (whistle, clipboard, on a bench) =====
BB = (BENCH[0], BENCH[1], 0.56); JB2 = (21.6, -15.4, 0)
stage(7.62, [(bean, BB, to_cam(BENCH[0], BENCH[1], 23.0, -11.0), "smile"), (jace, JB2, face_dir(21.6, -15.4, 23.0, -11.0) - 0.5, "smile")])
show(clip, 7.62)
chew(jace, 7.62, 9.92)
seq(bean, "armR", [(7.62, -20, 0, 10), (8.75, -20, 0, 10), (8.9, -150, 0, -60), (9.25, -150, 0, -60), (9.45, -100, 0, 0), (9.6, -90, 0, 0)])
seq(bean, "armL", [(7.62, -70, 0, 20), (9.92, -70, 0, 20)])
seq(bean, "head", [(7.62, 0, 0, 0), (8.9, 10, 0, 0), (9.3, -5, 0, 0)])
hop(bean, 8.92, 0.45, 0.4); set_expr(bean, 8.9, "grin"); sfx(8.92, "whistle")
seq(jace, "armL", [(7.62, -40, 0, 50), (9.92, -40, 0, 50)]); seq(jace, "armR", [(7.62, -40, 0, -50), (9.92, -40, 0, -50)])
seq(jace, "head", [(7.62, 0, 0, 0), (8.7, 0, 0, 0), (9.0, 0, 0, -25), (9.92, 0, 0, -28)])
sfx(9.6, "pop_s")

# ===== C1 9.92-10.85 Bean: "Chew harder!" (low angle) =====
stage(9.92, [(bean, BB, to_cam(BENCH[0], BENCH[1], 23.6, -14.0), "grin")]); show(clip, 9.92)
talk(bean, 9.99, 10.71, 0.1, 2.0); hop(bean, 10.02, 0.75, 0.45)
seq(bean, "armR", [(9.92, -60, 0, 0), (10.0, -175, -20, 0), (10.85, -170, -15, 0)]); seq(bean, "armL", [(9.92, -70, 0, 20), (10.85, -80, 0, 20)])
sparkle("spkC1", 10.1, (BENCH[0] + 0.6, BENCH[1] + 0.2, 3.0), 0.8); sfx(10.0, "boing")

# ===== C2 10.85-13.05 that's the only tip Bean knows (Jace deadpan, Bean keeps yelling behind) =====
JC2 = (22.5, -14.6, 0)
stage(10.85, [(jace, JC2, to_cam(22.5, -14.6, 22.7, -11.6), "neutral"), (bean, BB, to_cam(BENCH[0], BENCH[1], 22.7, -11.6) + 0.3, "grin")]); show(clip, 10.85)
chew(jace, 10.85, 12.2)
for t in (11.0, 11.9, 12.6): talk(bean, t, t + 0.45, 0.1, 2.0); hop(bean, t + 0.05, 0.4, 0.35)
seq(bean, "armR", [(10.85, -170, -15, 0), (13.05, -170, -15, 0)])
seq(jace, "armL", [(10.85, -10, 0, 0), (12.3, -10, 0, 0), (12.5, -40, 0, 60), (13.05, -40, 0, 60)]); seq(jace, "armR", [(10.85, -10, 0, 0), (12.3, -10, 0, 0), (12.5, -40, 0, -60), (13.05, -40, 0, -60)])
bkey(jace, 12.3); bkey(jace, 12.47, 0.05, 1.04); bkey(jace, 12.65, 0, 1)
seq(jace, "head", [(10.85, 0, 0, 0), (12.3, 0, 0, 0), (12.5, 0, 12, 0), (13.05, 0, 12, 0)])
sfx(12.6, "cricket")

# ===== D1 13.05-15.90 bubble number one pops all over his face =====
stage(13.05, [(jace, J0, to_cam(28, -14.5, 28.5, -10.6) - 1.0, "smile"), (bean, (29.7, -13.8, 0), face_dir(29.7, -13.8, 28, -14.5), "grin")]); show(clip, 13.05)
grow(jb, 13.1, 14.38, 0.08, 1.15, 0.05); popb(jb, 14.40, 1.15, "bstD1", (28.2, -13.4, 2.4), bs=0.8); popin(splat, 14.40, 1.0, 0.22)
put(jace, 14.36, J0, to_cam(28, -14.5, 28.5, -10.6) - 1.0); track(jace["root"], 14.42, 14.75, lambda t: (J0, (0, 0, to_cam(28, -14.5, 28.5, -10.6) - 1.0 * (1 - eback((t - 14.42) / 0.33, 1.4))), None))
bkey(jace, 13.1); bkey(jace, 14.3, 0, 1, -10); bkey(jace, 14.42, 0, 0.9, 12); bkey(jace, 14.6, 0, 1.04, 4); bkey(jace, 14.8, 0, 1)
seq(jace, "armL", [(13.05, -20, 0, -10), (14.38, -40, 0, -30), (14.5, -165, 30, 0), (14.75, -140, 20, 0), (15.3, -100, 0, 20), (15.55, -150, 0, 30), (15.9, -110, 0, 20)])
seq(jace, "armR", [(13.05, -20, 0, 10), (14.38, -40, 0, 30), (14.5, -165, -30, 0), (14.75, -140, -20, 0), (15.3, -100, 0, -20), (15.55, -150, 0, -30), (15.9, -110, 0, -20)])
set_expr(jace, 13.9, "worried"); set_expr(jace, 14.4, "O")
seq(bean, "armR", [(13.05, -170, -15, 0), (14.3, -170, -15, 0), (14.45, -110, 0, -30)]); seq(bean, "armL", [(13.05, -70, 0, 20), (14.3, -70, 0, 20), (14.45, -110, 0, 30)])
bkey(bean, 14.38); bkey(bean, 14.48, 0, 0.88, 0, -12); bkey(bean, 14.7, 0, 1, 0, -4); bkey(bean, 14.9, 0, 1)
set_expr(bean, 14.45, "O")
sfx(13.1, "stretch"); sfx(14.40, "pop_big"); sfx(14.46, "splat")

# ===== D2 15.90-17.62 my eyebrows are still pink (close-up) =====
stage(15.9, [(jace, J0, to_cam(28, -14.5, 28.1, -12.5), "worried")])
seq(jace, "head", [(15.9, 0, 0, 0), (16.27, -10, 0, 0), (16.9, -14, 0, 6), (17.24, 4, 0, -4), (17.62, 2, 0, 0)])
seq(jace, "armR", [(15.9, -10, 0, 0), (16.3, -10, 0, 0), (16.55, -150, 0, -35), (16.8, -140, 0, -40), (17.05, -150, 0, -35), (17.3, -20, 0, 0)])
for f in range(F(17.24), F(17.62) + 1):
    u = ((f - 1) / FPS - 17.24) / 0.38; dkey(brows, f, (0, 0, 0.03 * math.sin(u * 3 * math.pi) * (1 - u)), None, (1, 1, 1 + 0.4 * math.sin(u * math.pi)))
chew(jace, 15.9, 16.2); sfx(17.24, "boop")

# ===== E1 17.62-18.58 Bean: "Chew harder!" (over the shoulder) =====
BE1 = (29.4, -13.4, 0)
stage(17.62, [(jace, J0, face_dir(28, -14.5, 29.4, -13.4), "worried"), (bean, BE1, face_dir(29.4, -13.4, 28.5, -11.0) - 0.5, "grin")]); show(clip, 17.62)
talk(bean, 17.72, 18.44, 0.1, 2.0); hop(bean, 17.75, 0.7, 0.45)
seq(bean, "armR", [(17.62, -60, 0, 0), (17.72, -175, -25, 0), (18.58, -170, -20, 0)]); seq(bean, "armL", [(17.62, -70, 0, 20), (17.75, -120, 0, 20)])
sfx(17.75, "boing")

# ===== E2 18.58-22.26 bubble number two lifts him off the ground =====
stage(18.58, [(jace, J0, to_cam(28, -14.5, 28.4, -6.8) - 0.95, "smile"), (bean, (28.9, -16.4, 0), face_dir(28.9, -16.4, 28, -14.5), "grin")]); show(clip, 18.58)
seq(jace, "head", [(18.58, 0, 0, 0), (19.2, -20, 0, 0), (20.1, -38, 0, 0), (22.26, -42, 0, 0)])
grow(jb, 18.65, 20.1, 0.08, 2.0, 0.04); grow(jb, 20.1 + 1 / 30, 22.26, 2.0, 2.4, 0.03)
LIFT = 21.0
for f in range(F(LIFT) - 6, F(22.26) + 1):
    t = (f - 1) / FPS
    z = -0.08 * eio((t - (LIFT - 0.2)) / 0.2) if t < LIFT else 3.0 * eio((t - LIFT) / 1.3) - 0.08 * (1 - eio((t - LIFT) / 0.15))
    dkey(jace["root"], f, (J0[0], J0[1], max(-0.08, z)), (0, 0, to_cam(28, -14.5, 28.4, -6.8) - 0.95))
for f in range(F(LIFT), F(22.26) + 1):
    t = (f - 1) / FPS; w = min(1, (t - LIFT) / 0.3)
    for side, sg in (("legL", 1), ("legR", -1)): o = jace[side]; o.rotation_euler = R(25 * math.sin((t - LIFT) * 11) * sg * w, 0, 0); o.keyframe_insert("rotation_euler", frame=f)
seq(jace, "armL", [(18.58, -20, 0, -10), (20.0, -40, 0, -40), (21.0, -60, 0, -60), (21.3, -150, 30, 0), (21.6, -120, 20, 0), (21.9, -150, 30, 0), (22.26, -130, 20, 0)])
seq(jace, "armR", [(18.58, -20, 0, 10), (20.0, -40, 0, 40), (21.0, -60, 0, 60), (21.3, -150, -30, 0), (21.6, -120, -20, 0), (21.9, -150, -30, 0), (22.26, -130, -20, 0)])
set_expr(jace, 20.1, "worried"); set_expr(jace, 21.05, "O")
seq(bean, "armR", [(18.58, -170, -15, 0), (21.2, -170, -15, 0), (21.4, -175, -10, 0)]); seq(bean, "armL", [(18.58, -70, 0, 20), (21.2, -70, 0, 20), (21.4, -175, 10, 0)])
hop(bean, 21.3, 0.6, 0.45); hop(bean, 21.85, 0.4, 0.35); set_expr(bean, 21.1, "O")
sfx(18.7, "stretch"); sfx(21.0, "boing_big"); sfx(21.5, "whoosh")

# ===== F1 22.26-26.70 floats past the teacher's window; she still hands him homework =====
TCH = (BAY[0] - 0.3, SF - 0.75, 6.0); JX, JY = BAY[0] + 2.7, SF - 2.6
stage(22.26, [(jace, (JX, JY, 2.5), face_dir(JX, JY, 57.0, -39.5), "O"), (teach, TCH, 0.0, "neutral")])
grow(jb, 22.26, 26.7, 2.4, 2.4, 0.03)
def jz(t):
    u = (t - 22.26) / 4.44; return 2.5 + 5.0 * (1 - (1 - u) ** 1.6)
for f in range(F(22.26), F(26.7) + 1):
    t = (f - 1) / FPS; rz = face_dir(JX, JY, 57.0, -39.5) + (0.0 if t < 23.6 else -0.9 * eio((t - 23.6) / 0.5))
    dkey(jace["root"], f, (JX + 0.15 * math.sin(t * 1.7), JY, jz(t)), (0, 0, rz))
    for side, sg in (("legL", 1), ("legR", -1)): o = jace[side]; o.rotation_euler = R(18 * math.sin(t * 6) * sg, 0, 0); o.keyframe_insert("rotation_euler", frame=f)
seq(jace, "head", [(22.26, -40, 0, 0), (26.7, -40, 0, 0)])
seq(jace, "armL", [(22.26, -100, 0, -40), (23.8, -100, 0, -40), (24.05, -170, 20, 0), (24.25, -150, 40, 0), (24.45, -170, 20, 0), (24.65, -150, 40, 0), (25.0, -100, 0, -40)])
seq(jace, "armR", [(22.26, -100, 0, 40), (26.7, -100, 0, 40)])
set_expr(jace, 23.9, "grin"); set_expr(jace, 26.1, "worried")
seq(teach, "head", [(22.26, 0, 0, 0), (23.5, 0, 0, 0), (23.9, 0, 0, 40), (26.7, -10, 0, 50)])
put(teach, 24.2, TCH, 0.0); track(teach["root"], 24.2, 24.7, lambda t: (TCH, (0, 0, 0.7 * eio((t - 24.2) / 0.5)), None))
set_expr(teach, 24.24, "O"); set_expr(teach, 25.0, "smug")
popin(hw, 25.9, 1.0, 0.25)
seq(teach, "armR", [(22.26, -10, 0, 0), (25.75, -10, 0, 0), (26.0, -110, 0, -10), (26.2, -100, 0, -10)])
sfx(22.4, "whoosh_s"); sfx(24.24, "ding"); sfx(26.07, "wah")

# ===== G1 26.70-29.47 bubble number three pops on Mister Waffles =====
DG = (27.5, -13.0, 0)
stage(26.7, [(jace, J0, to_cam(28, -14.5, 26.8, -9.8) + 1.1, "smile"), (bean, (30.0, -15.4, 0), face_dir(30, -15.4, 26.8, -9.8), "grin")]); show(clip, 26.7)
dog_trot(26.7, 27.75, (23.8, -13.0, 0), DG, math.pi / 2); dog_wag(26.7, 29.47, 30, 0.3)
dog_put(27.76, DG, math.pi / 2)
track(dog["root"], 28.1, 28.5, lambda t: (DG, (0, 0, math.pi / 2 + 0.6 * eio((t - 28.1) / 0.4)), None))
grow(jb, 26.85, 27.97, 0.08, 1.35, 0.05); popb(jb, 27.99, 1.35, "bstG1", (27.6, -13.4, 1.6), bs=1.0)
popin(dcoat, 28.0, 1.0, 0.2); popin(dcoat_h, 28.0, 1.0, 0.2)
d_ = dog["body"]
for t_, z_, sc_ in ((27.95, 0, 1), (28.02, 0.45, 1.1), (28.25, 0, 0.85), (28.4, 0, 1)):
    d_.location = (0, 0, z_); d_.scale = (1, 1, sc_); d_.keyframe_insert("location", frame=F(t_)); d_.keyframe_insert("scale", frame=F(t_))
seq(jace, "head", [(26.7, 0, 0, 0), (27.0, 20, 0, 0), (28.0, 25, 0, 0), (28.4, 25, 0, 0)])
bkey(jace, 27.9); bkey(jace, 28.0, 0, 0.92, 10); bkey(jace, 28.25, 0, 1)
set_expr(jace, 28.0, "O"); set_expr(bean, 28.0, "O")
seq(jace, "armL", [(26.7, -20, 0, -10), (27.95, -30, 0, -20), (28.05, -150, 25, 0), (29.47, -140, 20, 0)]); seq(jace, "armR", [(26.7, -20, 0, 10), (27.95, -30, 0, 20), (28.05, -150, -25, 0), (29.47, -140, -20, 0)])
sfx(26.85, "stretch"); sfx(27.99, "pop_big"); sfx(28.05, "splat")

# ===== G2 29.47-32.80 Mister Waffles is a dog... now he's a pink dog =====
DG2 = (27.4, -13.2, 0)
stage(29.47, [(jace, (26.2, -14.9, 0), face_dir(26.2, -14.9, 27.4, -13.2), "worried"), (bean, (28.9, -14.8, 0), face_dir(28.9, -14.8, 27.4, -13.2), "O")]); show(clip, 29.47)
dog_put(29.47, DG2, face_dir(27.4, -13.2, 27.6, -10.6)); dog_wag(29.47, 32.8, 40, 0.24)
for t_, z_ in ((31.9, 0), (32.0, 0.5), (32.2, 0.0), (32.3, 0)):
    d_.location = (0, 0, z_); d_.scale = (1, 1, 1); d_.keyframe_insert("location", frame=F(t_)); d_.keyframe_insert("scale", frame=F(t_))
d_.location = (0, 0, 0); d_.keyframe_insert("location", frame=F(29.47))
track(dog["root"], 32.0, 32.3, lambda t: (DG2, (0, 0, face_dir(27.4, -13.2, 27.6, -10.6) + 2 * math.pi * eio((t - 32.0) / 0.3)), None))
dog_put(32.31, DG2, face_dir(27.4, -13.2, 27.6, -10.6))
hop(bean, 32.0, 0.35, 0.35); set_expr(bean, 32.0, "grin")
seq(jace, "head", [(29.47, 0, 0, 0), (30.5, 0, 15, 0), (31.0, 0, 0, 0)])
sfx(30.59, "bark"); sfx(32.01, "boing_s"); sfx(32.26, "bark")

# ===== H1 32.80-34.70 then the whole street went quiet =====
spots = [(jace, (28.4, -14.2, 0), 0.3, "neutral"), (bean, (29.0, -15.6, 0), 0.2, "neutral")]
CRP = [(29.8, -12.8), (31.2, -14.6), (33.4, -13.6), (34.6, -16.2), (30.4, -17.6), (32.8, -18.8), (35.6, -19.4), (29.2, -17.0)]
for i, q in enumerate(crowd): spots.append((q, (CRP[i][0], CRP[i][1], 0), math.radians(40 * (i % 3) - 40), "smile"))
stage(32.8, spots); dog_put(32.8, (29.6, -15.6, 0), math.pi / 2)
for i, q in enumerate([jace, bean] + crowd):
    if q in crowd: chew(q, 32.8, 33.5)
    seq(q, "head", [(32.8, 0, 0, 0), (33.6 + 0.05 * i, 0, 0, 0), (34.0 + 0.05 * i, -5, 0, 70 if q[ "name"] != "cr6" else 60)])
    set_expr(q, 33.8, "O")
sfx(33.2, "wind")

# ===== H2 34.70-37.45 Count Chewla rolls in on the bubble machine =====
MX = (38.5, -3.4, 0)
def mach_x(t):
    if t < 34.75: return 64.0
    u = clamp01((t - 34.75) / 1.85); return 64.0 + (MX[0] - 64.0) * (1 - (1 - u) ** 3)
CNT_OFF = (-0.7, 0.0, 1.25)
def cnt_rz(t): return 0.0
stage(34.7, [(count, (64.0 + CNT_OFF[0], MX[1], CNT_OFF[2]), 0.0, "smug")])
for f in range(F(34.7), F(37.45) + 1):
    t = (f - 1) / FPS; x = mach_x(t); bounce = 0.04 * math.sin(t * 19) * (1 - clamp01((t - 36.3) / 0.3))
    dkey(MACH, f, (x, MX[1], bounce), (0, 0, 0)); dkey(count["root"], f, (x + CNT_OFF[0], MX[1], CNT_OFF[2] + bounce), (0, 0, 0))
    for wp in WHEELS: wp.rotation_euler = (0, -(x - 64.0) / 0.55, 0); wp.keyframe_insert("rotation_euler", frame=f)
dkey(MACH, F(34.7) - 1, (64.0, MX[1], 0), (0, 0, 0))
bkey(count, 36.45); bkey(count, 36.6, 0, 1, 12); bkey(count, 36.85, 0, 1, -4); bkey(count, 37.0, 0, 1)
seq(count, "armL", [(34.7, -20, 0, 0), (36.7, -20, 0, 0), (36.9, -150, 30, 0), (37.45, -145, 30, 0)]); seq(count, "armR", [(34.7, -20, 0, 0), (36.7, -20, 0, 0), (36.9, -150, -30, 0), (37.45, -145, -30, 0)])
set_expr(count, 36.85, "grin")
sfx(34.8, "engine"); sfx(36.35, "brake"); sfx(36.89, "horn")

# ===== H3 37.45-42.05 "Out of my way, tiny chewers. Machines always win!" =====
CW = (MX[0] + CNT_OFF[0], MX[1], CNT_OFF[2])
NOZW = (MX[0] + 1.2, MX[1], 5.75)
props(37.45, mach=(MX,))
stage(37.45, [(count, CW, 0.0, "smug")])
for wp in WHEELS: wp.rotation_euler = (0, -(MX[0] - 64.0) / 0.55, 0); wp.keyframe_insert("rotation_euler", frame=F(37.45))
talk(count, 37.57, 41.84, 0.12, 1.8)
seq(count, "armR", [(37.45, -20, 0, 0), (37.6, -100, 0, 0), (37.9, -90, 0, -70), (38.7, -90, 0, -80), (39.0, -60, 0, 0), (39.4, -70, 0, 0), (39.9, -30, 0, 0)])
seq(count, "armL", [(37.45, -20, 0, 0), (39.0, -20, 0, 0), (39.2, -40, 0, 30), (39.9, -40, 0, 30), (40.1, -80, 0, 30), (40.25, -50, 0, 30), (41.4, -60, 0, 20), (41.6, -165, 25, 0), (42.05, -160, 25, 0)])
seq(count, "head", [(37.45, 0, 0, 0), (39.05, 18, 0, 0), (39.6, 18, 0, 0), (40.0, 0, 0, 0), (41.45, -12, 0, 0)])
lever.rotation_euler = (0, 0, 0); lever.keyframe_insert("rotation_euler", frame=F(37.45)); lever.keyframe_insert("rotation_euler", frame=F(40.1))
lever.rotation_euler = R(55, 0, 0); lever.keyframe_insert("rotation_euler", frame=F(40.3))
set_expr(count, 40.25, "grin"); bkey(count, 41.4); bkey(count, 41.5, 0.15, 1.05); bkey(count, 41.7, 0, 0.92); bkey(count, 41.85, 0, 1)
props(40.3, mach=(MX,), bigC=((NOZW[0], NOZW[1], NOZW[2] + 0.3), (0, 0, 0), (0.3,) * 3))
for f in range(F(40.3), F(42.05) + 1):
    t = (f - 1) / FPS; s = 0.3 + 1.7 * eout((t - 40.3) / 1.75); w = 0.04 * math.sin(t * 18)
    dkey(bigC, f, (NOZW[0], NOZW[1], NOZW[2] + s * 0.95), None, (s * (1 + w), s * (1 + w), s * (1 - w)))
sfx(37.6, "stomp"); sfx(40.3, "clank"); sfx(40.4, "rise"); sfx(41.5, "stomp")

# ===== I1 42.05-45.25 his bubble was so big it blocked out the sun =====
CRP2 = [(29.5, -12.0), (31.0, -13.2), (34.0, -12.6), (35.5, -13.5), (30.2, -15.0), (33.0, -15.4), (36.2, -11.8), (32.4, -11.2)]
spots = [(jace, (32.0, -13.8, 0), face_dir(32, -13.8, 38, -3), "O"), (bean, (33.3, -14.2, 0), face_dir(33.3, -14.2, 38, -3), "O")]
for i, q in enumerate(crowd): spots.append((q, (CRP2[i][0], CRP2[i][1], 0), face_dir(CRP2[i][0], CRP2[i][1], 38, -3), "O"))
stage(42.05, spots); dog_put(42.05, (30.5, -14.0, 0), face_dir(30.5, -14, 38, -3))
props(42.05, mach=(MX,), bigC=((NOZW[0], NOZW[1], NOZW[2] + 2.0 * 0.95), (0, 0, 0), (2.0,) * 3))
RC = 7.0
def cpos(s): return (NOZW[0], NOZW[1], NOZW[2] + s * 0.97)
for f in range(F(42.05), F(45.25) + 1):
    t = (f - 1) / FPS; s = 2.0 + (RC - 2.0) * eio((t - 42.05) / 2.0); w = 0.03 * math.sin(t * 9)
    dkey(bigC, f, cpos(s), None, (s * (1 + w), s * (1 + w), s * (1 - w)))
for q in [jace, bean] + crowd: seq(q, "head", [(42.05, -15, 0, 0), (43.5, -35, 0, 0), (45.25, -40, 0, 0)])
for q in (jace, bean): seq(q, "armL", [(42.05, -10, 0, 0), (44.0, -10, 0, 0), (44.2, -90, 0, 30)]); seq(q, "armR", [(42.05, -10, 0, 0), (44.0, -10, 0, 0), (44.2, -90, 0, -30)])
setl(42.05, *LIT); dim(SUNL, "energy", LIT[0], SHADE[0], 43.9, 44.4); dim(FILLL, "energy", LIT[1], SHADE[1], 43.9, 44.4); dim(RIML, "energy", LIT[2], SHADE[2], 43.9, 44.4)
dim(WORLD_AMB, "default_value", LIT[3], SHADE[3], 43.9, 44.4); dim(WORLD_SKY, "default_value", LIT[4], SHADE[4], 43.9, 44.4)
sfx(42.1, "rise"); sfx(44.04, "dark"); sfx(44.4, "gasp")

# ===== J1 45.25-47.20 then Bean climbed on the fountain =====
setl(45.25, *SHADE)
BRIM = (FT[0], FT[1] + 2.15, FTZ)
stage(45.25, [(bean, (FT[0] - 1.4, FT[1] + 4.6, 0), face_dir(FT[0] - 1.4, FT[1] + 4.6, *BRIM[:2]), "angry"), (jace, (FT[0] - 3.2, FT[1] + 3.2, 0), face_dir(FT[0] - 3.2, FT[1] + 3.2, FT[0], FT[1] + 2.2), "worried")])
props(45.25, mach=(MX,), bigC=(cpos(RC), (0, 0, 0), (RC,) * 3))
walk(bean, 45.3, 46.25, (FT[0] - 1.4, FT[1] + 4.6, 0), (BRIM[0], BRIM[1] + 0.55, 0), face_dir(FT[0] - 1.4, FT[1] + 4.6, *BRIM[:2]), 0.22, 34, bob=0.12)
for f in range(F(46.3), F(46.75) + 1):
    t = (f - 1) / FPS; u = clamp01((t - 46.3) / 0.45)
    y = BRIM[1] + 0.55 - 0.55 * eio(u); z = BRIM[2] * eio(u) + 0.8 * math.sin(math.pi * u)
    rz = face_dir(FT[0] - 1.4, FT[1] + 4.6, *BRIM[:2]) + (math.pi - face_dir(FT[0] - 1.4, FT[1] + 4.6, *BRIM[:2])) * eio(u)
    dkey(bean["root"], f, (BRIM[0], y, z), (0, 0, rz))
dkey(bean["root"], F(46.75) + 1, BRIM, (0, 0, math.pi))
bkey(bean, 46.25); bkey(bean, 46.3, -0.05, 0.85); bkey(bean, 46.4, 0, 1.1); bkey(bean, 46.75, 0, 0.85); bkey(bean, 46.9, 0, 1.05); bkey(bean, 47.05, 0, 1)
seq(bean, "armL", [(46.25, -20, 0, 0), (46.4, -160, 20, 0), (46.8, -120, 0, 30)]); seq(bean, "armR", [(46.25, -20, 0, 0), (46.4, -160, -20, 0), (46.8, -120, 0, -30)])
seq(jace, "head", [(45.25, 0, 0, 0), (46.5, -15, 0, 0)])
sfx(46.4, "boing_s"); sfx(46.75, "stomp")

# ===== J2 47.20-48.20 Bean: "Chew harder!" (heroic low angle on the fountain) =====
stage(47.2, [(bean, BRIM, math.pi, "angry")])
props(47.2, mach=(MX,), bigC=(cpos(RC), (0, 0, 0), (RC,) * 3))
talk(bean, 47.29, 48.01, 0.1, 2.1); hop(bean, 47.3, 0.6, 0.45)
seq(bean, "armR", [(47.2, -120, 0, -30), (47.3, -178, -20, 0), (48.2, -172, -15, 0)]); seq(bean, "armL", [(47.2, -120, 0, 30), (47.3, -178, 20, 0), (48.2, -172, 15, 0)])
set_expr(bean, 47.4, "grin"); sparkle("spkJ2", 47.45, (BRIM[0], BRIM[1], BRIM[2] + 2.6), 1.1)
sfx(47.3, "boing"); sfx(47.35, "chime")

# ===== J3 48.20-52.88 the whole town chewed: grandmas, babies, even Mister Waffles =====
ROW = [(31.0, -12.5), (32.4, -12.8), (33.8, -12.4), (35.1, -12.8), (36.3, -12.3), (37.2, -12.6), (38.5, -12.4), (39.8, -12.8)]
order = [crowd[0], GRANS[0], crowd[3], GRANS[1], BABIES[0], BABIES[1], crowd[5], crowd[7]]
spots = [(bean, BRIM, math.pi, "grin")]
for i, q in enumerate(order): spots.append((q, (ROW[i][0], ROW[i][1], 0), math.pi + 0.15 * math.sin(i * 2.1), "smile"))
stage(48.2, spots); show(clip, 48.2, False)
props(48.2, mach=(MX,), bigC=(cpos(RC), (0, 0, 0), (RC,) * 3))
DG3 = (41.0, -13.2, 0); dog_put(48.2, DG3, math.pi - 0.3); dog_wag(48.2, 52.88, 35, 0.25)
for i, q in enumerate(order): chew(q, 48.35 + 0.07 * i, 52.88)
for i, q in enumerate(GRANS):
    b_ = crowd_b[crowd.index(q)]; grow(b_, 50.04 + 0.12 * i, 50.6 + 0.12 * i, 0.05, 0.55, 0.05); grow(b_, 50.6 + 0.12 * i + 1 / 30, 52.88, 0.55, 0.6, 0.04)
for i, q in enumerate(BABIES):
    b_ = crowd_b[crowd.index(q)]; grow(b_, 50.62 + 0.1 * i, 51.1 + 0.1 * i, 0.05, 0.5, 0.05); grow(b_, 51.1 + 0.1 * i + 1 / 30, 52.88, 0.5, 0.55, 0.04)
    hop(q, 51.15 + 0.1 * i, 0.3, 0.3)
grow(dog_b, 52.2, 52.6, 0.05, 0.42, 0.05); grow(dog_b, 52.6 + 1 / 30, 52.88, 0.42, 0.44, 0.04)
for q in order[:4]: seq(q, "armR", [(48.2, -10, 0, 0), (49.3, -10, 0, 0), (49.5, -165, -20, 0), (52.88, -160, -20, 0)])
hop(bean, 48.3, 0.35, 0.35); hop(bean, 49.4, 0.35, 0.35); seq(bean, "armR", [(48.2, -170, -15, 0), (52.88, -170, -15, 0)])
sfx(48.4, "chew"); sfx(50.04, "stretch_s"); sfx(50.62, "squeak"); sfx(50.8, "stretch_s"); sfx(52.26, "bark"); sfx(52.3, "stretch_s")

# ===== K1 52.88-55.40 we stuck it all together... and I blew =====
JK = (34.0, -12.0, 0)
spots = [(jace, JK, to_cam(34, -12, 34.0, -8.6), "smile"), (bean, (35.5, -12.6, 0), face_dir(35.5, -12.6, 34, -12), "grin")]
for i, q in enumerate(crowd[:6]): spots.append((q, (31.6 + 1.25 * i, -14.6 - 0.4 * (i % 2), 0), math.pi + 0.2 * (i - 2.5) * 0.3, "grin"))
stage(52.88, spots)
props(52.88, mach=(MX,), bigC=(cpos(RC), (0, 0, 0), (RC,) * 3))
popin(gball, 53.2, 0.65, 0.25); popin(gball, 53.8, 1.0, 0.25)
for f in range(F(54.75), F(54.98) + 1): dkey(gball, f, None, None, (max(0.001, 1 - eio(((f - 1) / FPS - 54.75) / 0.23)),) * 3)
seq(jace, "armR", [(52.88, -60, 0, 10), (53.15, -75, 0, 10), (54.4, -75, 0, 10), (54.7, -120, 0, 40), (54.98, -40, 0, 10)])
seq(jace, "armL", [(52.88, -50, 0, -10), (54.4, -50, 0, -10), (54.7, -110, 0, -30), (54.98, -40, 0, -10)])
seq(jace, "head", [(52.88, 0, 0, 0), (54.98, 0, 0, 0), (55.3, -25, 0, 0)])
grow(jb, 54.98, 55.4, 0.1, 1.0, 0.05)
bkey(jace, 54.8); bkey(jace, 54.92, 0, 1.08); bkey(jace, 55.05, 0, 0.94, -6); bkey(jace, 55.25, 0, 1, -4)
for i, q in enumerate(crowd[:6]): seq(q, "armL", [(52.88, -20, 0, 0), (53.1 + 0.1 * i, -100, 0, 10), (53.5 + 0.1 * i, -20, 0, 0)])
set_expr(jace, 53.9, "grin")
sfx(53.2, "squish"); sfx(53.8, "squish"); sfx(54.98, "stretch")

# ===== K2 55.40-58.10 our bubble bumps his... and his pops =====
JK2 = JK; MO = mouth_world(jace, JK2, math.pi)
CC = cpos(RC); RO = 5.0
dvec = Vector((-0.57, -0.684, -0.456)).normalized()
P1 = Vector(CC) + dvec * (RO + RC)
spots = [(jace, JK2, math.pi, "grin"), (bean, (35.6, -12.7, 0), math.pi - 0.4, "grin"), (count, CW, 0.0, "smug")]
for i, q in enumerate(crowd[:6]): spots.append((q, (31.6 + 1.25 * i, -14.6 - 0.4 * (i % 2), 0), math.pi, "O"))
stage(55.4, spots)
props(55.4, mach=(MX,), bigC=(CC, (0, 0, 0), (RC,) * 3), big1=(tuple(Vector(MO)), (0, 0, 0), (1.0,) * 3))
seq(jace, "head", [(55.4, -30, 0, 0), (58.1, -30, 0, 0)])
for f in range(F(55.4), F(58.1) + 1):
    t = (f - 1) / FPS
    r = 1.2 + (RO - 1.2) * eout((t - 55.4) / 0.6) if t < 56.0 else RO
    ctr = Vector(MO) + (P1 - Vector(MO)).normalized() * r
    if t >= 55.99:  # bump: push in, squish, rebound
        k = math.sin(math.pi * clamp01((t - 55.99) / 0.5)) * math.exp(-2 * max(0, t - 55.99))
        ctr = ctr + dvec * (-0.6 * k); sq = 1 - 0.08 * k
    else: sq = 1.0
    w = 0.03 * math.sin(t * 11); dkey(big1, f, tuple(ctr), None, (r * (1 + w) * (2 - sq), r * (1 + w) * (2 - sq), r * (1 - w) * sq))
    if t < 57.54:
        kk = math.sin(math.pi * clamp01((t - 56.05) / 0.6)) * (1 if t > 56.05 else 0) + 0.04 * math.sin(t * 25) * (t > 56.6)
        dkey(bigC, f, CC, None, (RC * (1 + 0.07 * kk), RC * (1 - 0.05 * kk), RC * (1 + 0.04 * kk)))
dkey(bigC, F(57.54), CC, None, (0.001,) * 3); burst("bstK2", 57.54, CC, 4.5, 16, CHGUM, 0.6)
for o in GOO: popin(o, 57.6, 1.0, 0.2)
set_expr(count, 56.1, "O"); set_expr(count, 57.6, "angry")
for i, q in enumerate(crowd[:6]): seq(q, "armR", [(55.4, -10, 0, 0), (57.5, -10, 0, 0), (57.7, -170, -20, 0)])
hop(bean, 57.65, 0.6, 0.4)
sfx(55.99, "boing_big"); sfx(57.54, "pop_huge"); sfx(57.6, "splat"); sfx(57.8, "cheer")
setl(55.4, *SHADE); dim(SUNL, "energy", SHADE[0], LIT[0], 57.54, 57.9); dim(FILLL, "energy", SHADE[1], LIT[1], 57.54, 57.9); dim(RIML, "energy", SHADE[2], LIT[2], 57.54, 57.9)
dim(WORLD_AMB, "default_value", SHADE[3], LIT[3], 57.54, 57.9); dim(WORLD_SKY, "default_value", SHADE[4], LIT[4], 57.54, 57.9)

# ===== L1 58.10-60.45 "Somebody... unstick me!" =====
setl(58.1, *LIT)
props(58.1, mach=(MX,))
stage(58.1, [(count, CW, 0.0, "angry")])
for o in GOO: show(o, 58.1)
talk(count, 58.2, 60.23, 0.12, 1.8)
for f in range(F(58.1), F(60.45) + 1):
    t = (f - 1) / FPS; a = 9 * math.sin(t * 13) * (0.6 + 0.4 * math.sin(t * 3)); b_ = count["body"]
    b_.rotation_euler = R(0, a, 0); b_.keyframe_insert("rotation_euler", frame=f)
seq(count, "armL", [(58.1, -60, 0, 20), (58.5, -75, 0, 25), (58.9, -60, 0, 20), (59.3, -80, 0, 25), (59.7, -60, 0, 20), (60.1, -80, 0, 25)])
seq(count, "armR", [(58.1, -60, 0, -20), (58.6, -80, 0, -25), (59.0, -60, 0, -20), (59.4, -80, 0, -25), (59.8, -60, 0, -20), (60.2, -80, 0, -25)])
set_expr(count, 59.21, "cry")
sfx(58.3, "squish"); sfx(59.21, "squish")

# ===== L2 60.45-62.15 I got the golden keys =====
JL = (33.3, -20.5, 0)
spots = [(jace, JL, to_cam(33.3, -20.5, 33.5, -15.8), "grin"), (bean, (34.8, -20.2, 0), face_dir(34.8, -20.2, 33.5, -15.8), "grin")]
for i, q in enumerate(crowd[:5]): spots.append((q, (30.2 + 1.6 * i + (1.5 if i > 1 else 0), -22.4 - 0.5 * (i % 2), 0), to_cam(30.2 + 1.6 * i, -22.4, 33.5, -15.8), "grin"))
stage(60.45, spots); dog_put(60.45, (31.8, -19.4, 0), face_dir(31.8, -19.4, 33.5, -15.8)); dog_wag(60.45, 62.15, 40, 0.22)
seq(jace, "armR", [(60.45, -30, 0, 10), (61.1, -30, 0, 10), (61.29, -175, -10, 0), (62.15, -170, -10, 0)]); seq(jace, "armL", [(60.45, -30, 0, -10), (61.35, -30, 0, -10), (61.5, -150, 30, 0)])
popin(keys, 61.29, 1.3, 0.3); sparkle("spkL2", 61.35, (JL[0] - 0.7, JL[1] + 0.6, 4.0), 1.2)
hop(jace, 61.3, 0.45, 0.4); hop(bean, 61.4, 0.7, 0.45)
for i, q in enumerate(crowd[:5]): seq(q, "armL", [(60.45, -20, 0, 0), (61.3, -20, 0, 0), (61.5 + 0.04 * i, -170, 20, 0)]); seq(q, "armR", [(60.45, -20, 0, 0), (61.3, -20, 0, 0), (61.5 + 0.04 * i, -170, -20, 0)])
sfx(61.29, "chime"); sfx(61.35, "cheer")

# ===== M1 62.15-64.30 when we opened the factory... =====
JM = (33.3, -26.4, 0); BM = (34.5, -26.1, 0)
stage(62.15, [(jace, JM, 0.0, "smile"), (bean, BM, 0.0, "grin")]); show(keys, 62.15)
seq(jace, "armR", [(62.15, -40, 0, 0), (62.45, -95, 0, 0), (62.75, -100, 0, 0), (62.9, -100, 50, 0), (63.15, -40, 0, 0)])
dkey(jace["root"], F(62.15), JM, (0, 0, 0)); track(jace["root"], 62.15, 62.75, lambda t: ((JM[0], JM[1] - 0.6 * eio((t - 62.15) / 0.6), 0), (0, 0, 0), None))
track(jace["root"], 63.1, 63.6, lambda t: ((JM[0] - 0.3 * eio((t - 63.1) / 0.5), JM[1] - 0.6 + 0.9 * eio((t - 63.1) / 0.5), 0), (0, 0, 0), None))
for d, sg in zip(DOORS, (-1, 1)):
    dkey(d, F(62.15), None, (0, 0, 0)); dkey(d, F(63.0), None, (0, 0, 0))
    for f in range(F(63.0), F(63.9) + 1):
        u = ((f - 1) / FPS - 63.0) / 0.9; dkey(d, f, None, (0, 0, math.radians(-105 * sg) * eback(u, 1.2)))
dkey(FLOCK, F(62.15), (FAC[0], FRONT + 0.34, 2.0), None, (1, 1, 1)); dkey(FLOCK, F(62.95), (FAC[0], FRONT + 0.34, 2.0), None, (1, 1, 1))
for f in range(F(62.95), F(63.4) + 1):
    u = ((f - 1) / FPS - 62.95) / 0.45; dkey(FLOCK, f, (FAC[0], FRONT + 0.34 - 0.6 * u, 2.0 - 2.0 * u * u), (u * 3, 0, 0), (1, 1, 1))
dkey(FLOCK, F(63.4) + 1, (FAC[0], FRONT + 1.0, 0.1), (3, 0, 0), (1, 1, 1))
dkey(FLOCK, F(62.15) - 1, (FAC[0], FRONT + 0.34, 2.0), (0, 0, 0), (1, 1, 1)); dkey(FLOCK, 1, (FAC[0], FRONT + 0.34, 2.0), (0, 0, 0), (1, 1, 1))
hop(bean, 62.5, 0.3, 0.3); set_expr(jace, 63.5, "worried"); set_expr(bean, 63.5, "O")
seq(bean, "head", [(62.15, 0, 0, 0), (63.4, 0, 0, 0), (63.7, 0, 0, -30)])
sfx(62.9, "clank"); sfx(63.0, "creak"); sfx(63.3, "creak")

# ===== M2 64.30-66.00 a giant bubble rolled out =====
RX = 1.9; BX0 = (FAC[0], FRONT + 0.3 + 1.0, RX); BX1 = (FAC[0] + 0.2, FRONT + 4.6, RX)   # + is toward the plaza? factory front faces +y
BX0 = (FAC[0], FRONT + 0.2, RX); BX1 = (FAC[0] + 0.2, FRONT + 4.7, RX)
stage(64.3, [(jace, (31.2, -23.6, 0), face_dir(31.2, -23.6, FAC[0], FRONT), "O"), (bean, (35.4, -23.2, 0), face_dir(35.4, -23.2, FAC[0], FRONT), "O")])
for d, sg in zip(DOORS, (-1, 1)): dkey(d, F(64.3), None, (0, 0, math.radians(-105 * sg)))
dkey(FLOCK, F(64.3), (FAC[0], FRONT + 1.0, 0.1), (3, 0, 0), (1, 1, 1))
def bxp(t):
    u = clamp01((t - 64.35) / 1.55); return lerp(BX0, BX1, eio(u))
props(64.3, bigX=(BX0, (0, 0, 0), (RX,) * 3))
for f in range(F(64.3), F(66.0) + 1):
    t = (f - 1) / FPS; p_ = bxp(t); dkey(bigX, f, p_, (0, 0, 0), (RX,) * 3)
    dkey(stranger["root"], f, (p_[0], p_[1], p_[2] - RX + 0.12), (0, 0, math.pi))
for f in range(F(64.35), F(65.9) + 1):
    t = (f - 1) / FPS; ph = (t - 64.35) / 0.3 * math.pi; w = min(1, (t - 64.35) / 0.25, (65.9 - t) / 0.25)
    for side, sg in (("legL", 1), ("legR", -1)): o = stranger[side]; o.rotation_euler = R(28 * math.sin(ph) * sg * w, 0, 0); o.keyframe_insert("rotation_euler", frame=f)
    for side, sg in (("armL", -1), ("armR", 1)): o = stranger[side]; o.rotation_euler = R(25 * math.sin(ph) * sg * w, 0, 0); o.keyframe_insert("rotation_euler", frame=f)
stranger["root"].scale = (0.62,) * 3; stranger["root"].keyframe_insert("scale", frame=1)
for p_, d_ in ((jace, (-1.0, 0.8)), (bean, (1.0, 0.8))):
    r0 = p_["root"]; st_ = (31.2, -23.6) if p_ is jace else (35.4, -23.2)
    track(r0, 64.9, 65.4, lambda t, st_=st_, d_=d_, p_=p_: ((st_[0] + d_[0] * eio((t - 64.9) / 0.5), st_[1] + d_[1] * eio((t - 64.9) / 0.5), 0.35 * math.sin(math.pi * clamp01((t - 64.9) / 0.5))), (0, 0, face_dir(st_[0], st_[1], FAC[0], FRONT)), None))
for q in (jace, bean): seq(q, "armL", [(64.3, -20, 0, 0), (64.9, -20, 0, 0), (65.05, -150, 30, 0)]); seq(q, "armR", [(64.3, -20, 0, 0), (64.9, -20, 0, 0), (65.05, -150, -30, 0)])
sfx(64.4, "rumble_s"); sfx(65.01, "whoosh"); sfx(65.05, "gasp")

# ===== M3 66.00-68.20 ...and someone was inside it =====
BXF = BX1
stage(66.0, [])
props(66.0, bigX=(BXF, (0, 0, 0), (RX,) * 3))
for f in range(F(66.0), F(DUR) + 1):
    t = (f - 1) / FPS; rock = 0.03 * math.sin((t - 66.0) * 4) * math.exp(-(t - 66.0) * 1.2)
    dkey(bigX, f, (BXF[0], BXF[1] + rock, BXF[2]), (0, 0, 0), (RX,) * 3)
put(stranger, 66.0, (BXF[0], BXF[1], BXF[2] - RX + 0.12), math.pi)
seq(stranger, "head", [(66.0, 0, 0, 0), (66.7, 0, 0, 0), (66.95, 0, 18, 0), (68.2, 0, 15, 0)])
seq(stranger, "armR", [(66.0, 0, 0, 0), (67.3, 0, 0, 0), (67.55, -160, 0, 10), (67.75, -150, 0, -20), (67.95, -160, 0, 10), (68.2, -150, 0, -20)])
vis(strg_eyes, 66.0, False); vis(strg_eyes, 66.1, True)
for f, sc in ((F(66.79) - 1, 1.0), (F(66.79), 0.1), (F(66.79) + 2, 0.1), (F(66.79) + 3, 1.0)):
    for o in strg_eyes: dkey(o, f, None, None, (1, 1, sc))
for o in strg_eyes: dkey(o, F(66.0), None, None, (1, 1, 1))
sfx(66.1, "hum"); sfx(66.82, "sting_big")
json.dump(sorted(EV, key=lambda e: e["t"]), open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])) if sys.argv[0].endswith(".py") else ".", "events.json"), "w"), indent=0)

# ---------- cameras: (start, end, keys[(t, loc, target)], lens) ----------
SHOTS = {
    "A1": (0.0, 5.45, [(0, (28.7, -10.2, 1.25), (28.3, -14.5, 2.4)), (2.6, (28.9, -9.2, 1.5), (28.4, -14.8, 2.9)), (5.45, (29.2, -7.6, 1.9), (28.6, -15.5, 3.6))], 24),
    "B1": (5.45, 7.62, [(5.45, (11.6, -1.6, 1.9), (11.0, 3.4, 2.2)), (7.62, (11.4, -0.8, 1.95), (11.0, 3.4, 2.25))], 30),
    "B2": (7.62, 9.92, [(7.62, (22.6, -10.6, 1.8), (22.8, -16.0, 1.75)), (9.92, (22.9, -11.3, 1.85), (23.0, -16.0, 1.9))], 28),
    "C1": (9.92, 10.85, [(9.92, (23.4, -13.0, 1.15), (23.5, -16.5, 2.05)), (10.85, (23.45, -13.25, 1.1), (23.5, -16.5, 2.15))], 26),
    "C2": (10.85, 13.05, [(10.85, (22.6, -11.4, 1.95), (22.9, -15.1, 1.8)), (13.05, (22.65, -11.9, 1.95), (22.9, -15.1, 1.85))], 30),
    "D1": (13.05, 15.90, [(13.05, (28.6, -10.1, 2.0), (28.2, -14.4, 2.2)), (14.4, (28.55, -10.6, 2.05), (28.2, -14.4, 2.25)), (15.9, (28.5, -10.9, 2.1), (28.1, -14.5, 2.3))], 28),
    "D2": (15.90, 17.62, [(15.9, (28.15, -11.9, 2.6), (28.0, -14.5, 2.45)), (17.62, (28.1, -12.15, 2.6), (28.0, -14.5, 2.48))], 32),
    "E1": (17.62, 18.58, [(17.62, (28.5, -11.0, 1.45), (29.4, -13.4, 1.4)), (18.58, (28.55, -11.2, 1.45), (29.4, -13.4, 1.5))], 28),
    "E2": (18.58, 22.26, [(18.58, (34.4, -15.9, 1.6), (28.2, -14.4, 2.8)), (20.5, (34.7, -16.0, 1.8), (28.2, -14.4, 3.6)), (22.26, (34.9, -16.1, 2.2), (28.2, -14.4, 5.4))], 24),
    "F1": (22.26, 26.70, [(22.26, (57.4, -41.5, 5.0), (59.4, -29.0, 6.6)), (24.4, (57.5, -41.2, 5.9), (59.4, -29.0, 7.6)), (26.7, (57.6, -40.9, 6.8), (59.3, -29.0, 8.7))], 26),
    "G1": (26.70, 29.47, [(26.7, (26.6, -9.4, 1.7), (27.0, -13.8, 1.4)), (29.47, (26.9, -9.9, 1.6), (27.4, -13.8, 1.4))], 26),
    "G2": (29.47, 32.80, [(29.47, (27.5, -10.3, 1.25), (27.4, -13.4, 1.15)), (32.8, (27.55, -10.8, 1.3), (27.4, -13.4, 1.2))], 30),
    "H1": (32.80, 34.70, [(32.8, (27.2, -10.4, 3.3), (31.5, -16.0, 1.2)), (34.7, (27.5, -10.7, 3.1), (31.8, -16.0, 1.25))], 22),
    "H2": (34.70, 37.45, [(34.7, (41.0, -8.2, 0.55), (52.0, -3.4, 2.6)), (36.6, (40.6, -8.0, 0.6), (40.0, -3.4, 3.0)), (37.45, (40.5, -7.9, 0.62), (39.2, -3.4, 3.1))], 22),
    "H3": (37.45, 42.05, [(37.45, (36.5, -7.4, 0.95), (37.9, -3.3, 3.6)), (40.2, (36.7, -7.6, 1.0), (38.2, -3.3, 4.0)), (42.05, (36.6, -8.6, 1.0), (38.6, -3.3, 5.8))], 24),
    "I1": (42.05, 45.25, [(42.05, (31.5, -19.5, 1.3), (36.5, -5.5, 6.0)), (45.25, (31.2, -20.2, 1.4), (36.8, -5.5, 9.5))], 20),
    "J1": (45.25, 47.20, [(45.25, (34.2, -8.6, 1.7), (35.8, -12.6, 1.3)), (47.2, (34.5, -9.1, 1.7), (36.4, -13.3, 1.5))], 26),
    "J2": (47.20, 48.20, [(47.2, (36.35, -10.7, 0.45), (36.5, -13.35, 2.2)), (48.2, (36.4, -10.9, 0.45), (36.5, -13.35, 2.3))], 24),
    "J3": (48.20, 52.88, [(48.2, (32.7, -9.0, 2.1), (32.4, -12.9, 1.6)), (50.3, (35.4, -9.0, 2.05), (35.4, -12.9, 1.5)), (52.88, (39.0, -9.1, 1.9), (39.9, -13.0, 1.2))], 22),
    "K1": (52.88, 55.40, [(52.88, (34.3, -8.5, 2.0), (34.0, -12.2, 1.9)), (55.4, (34.2, -8.9, 2.1), (34.0, -12.2, 2.3))], 30),
    "K2": (55.40, 58.10, [(55.4, (48.4, -17.4, 2.4), (36.0, -7.6, 9.6)), (58.1, (48.9, -17.9, 2.6), (36.1, -7.6, 9.6))], 20),
    "L1": (58.10, 60.45, [(58.1, (36.9, -7.0, 2.4), (37.8, -3.4, 2.7)), (60.45, (37.0, -6.6, 2.4), (37.8, -3.4, 2.8))], 28),
    "L2": (60.45, 62.15, [(60.45, (33.5, -15.6, 2.1), (33.4, -20.6, 2.5)), (62.15, (33.55, -16.0, 2.2), (33.4, -20.6, 2.7))], 26),
    "M1": (62.15, 64.30, [(62.15, (32.3, -21.0, 2.6), (33.2, -28.0, 2.4)), (64.3, (32.5, -21.6, 2.5), (33.1, -28.0, 2.3))], 26),
    "M2": (64.30, 66.00, [(64.3, (38.6, -18.6, 2.3), (33.4, -25.4, 2.0)), (66.0, (38.3, -18.3, 2.2), (33.3, -24.4, 2.0))], 24),
    "M3": (66.00, DUR, [(66.0, (33.25, -18.6, 2.15), (33.2, -23.2, 1.95)), (DUR, (33.25, -19.2, 2.05), (33.2, -23.2, 1.95))], 30),
}
