# ================= TIMELINE (word-timed) =================
def at(o, t, loc, rot=(0, 0, 0), scl=None): dkey(o, F(t), loc, rot, scl)
def hide(o, t): dkey(o, F(t), None, None, (0.001,) * 3)
def show(o, t, on=True, s=1.0): dkey(o, F(t), None, None, (s, s, s) if on else (0.001, 0.001, 0.001))
def kf(o, f, path, val): setattr(o, path, val); o.keyframe_insert(path, frame=f)
EV = []
def sfx(t, k): EV.append(dict(t=round(t, 3), k=k))
def to_cam(px, py, cx, cy): return face_dir(px, py, cx, cy)

GROUP = [pcl, rainG, cakeG, torn, sunb, rbow, uring, eyeG, hole, cake1]
def reset(t):
    for o in GROUP:
        if not (t >= 67.0 and o in (eyeG, hole)): at(o, t, OFF)
    hide(cakeF, t); hide(remoteH, t); vis(bolt, t, False)
    show(line_socks, t, t < 22.3); show(torn_socks, t, t >= 22.3)
    if t < 62.7: at(remote, t, (PED[0], PED[1], REMZ))
    else: at(remote, t, OFF)
    dkey(rbtnH, F(t), (0, 0.16, 0.33)); dkey(handUc, F(t), None, None, (0.22, 0.22, 1.5) if t < 38.8 else ((1, 1, 1) if t < 59.0 else (1, 1, -0.75)))
    for u, c_ in UR: dkey(c_, F(t), None, None, (1, 1, 1) if t < 59.0 else (1, 1, -0.75))
    dkey(shop_door, F(t), None, (0, 0, 0) if t < 31.5 else (0, 0, math.radians(-100)))
    dkey(bigUc, F(t), None, None, (1, 1, 1) if t < 59.0 else (1, 1, -0.75))

def stage(t, spots):
    reset(t)
    used = {id(s[0]) for s in spots}
    for q in CAST:
        if id(q) not in used: put(q, t, OFF)
    for s in spots: stand(s[0], t, s[1], s[2], s[3] if len(s) > 3 else None)

def popin(o, t, s=1.0, dur=0.3, loc=None):
    dkey(o, F(t) - 1, loc, None, (0.001,) * 3)
    for f in range(F(t), F(t + dur) + 1):
        u = ((f - 1) / FPS - t) / dur; v = s * eback(u, 2.4); dkey(o, f, loc, None, (max(v, 0.001),) * 3)

def setl(t, sun_e, fill_e, rim_e, amb, sky, col=None):
    for o_, a_, v_ in ((SUNL, "energy", sun_e), (FILLL, "energy", fill_e), (RIML, "energy", rim_e), (WORLD_AMB, "default_value", amb), (WORLD_SKY, "default_value", sky)):
        setattr(o_, a_, v_); o_.keyframe_insert(a_, frame=F(t))
    if col is not None:
        _sky.inputs[0].default_value = (*col, 1); _sky.inputs[0].keyframe_insert("default_value", frame=F(t))
LIT = (2.7, 0.6, 1.4, 0.55, 1.0, (0.12, 0.42, 1.0))
DARK = (1.05, 0.5, 0.55, 0.34, 0.45, (0.25, 0.3, 0.42))
FLASH = (5.0, 2.0, 2.0, 1.4, 2.2, (0.7, 0.75, 1.0))

def env(t, t0, t1, e=0.2): return eio(min(1, (t - t0) / e, (t1 - t) / e)) if t1 > t0 else 0
def groove(p, t0, t1, per=0.5, amp=1.0, arms=True, head=True, seed=0):
    """per-frame party dance: bounce on the beat, hip sway, pumping arms, head bob"""
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; w = env(t, t0, t1) * amp; ph = 2 * math.pi * (t - t0) / per + seed
        b = p["body"]; b.location = (0, 0, 0.09 * w * abs(math.sin(ph))); b.rotation_euler = (math.radians(3 * w), math.radians(9 * w * math.sin(ph / 2)), math.radians(6 * w * math.sin(ph / 2)))
        b.scale = (1, 1, 1 - 0.04 * w * math.cos(ph)); [b.keyframe_insert(x, frame=f) for x in ("location", "rotation_euler", "scale")]
        if arms:
            kf(p["armL"], f, "rotation_euler", R(-30 * w - 95 * w * max(0, math.sin(ph / 2)), 0, 0)); kf(p["armR"], f, "rotation_euler", R(-30 * w - 95 * w * max(0, -math.sin(ph / 2)), 0, 0))
        if head: kf(p["head"], f, "rotation_euler", R(8 * w * math.sin(ph), 0, 6 * w * math.sin(ph / 2)))
        kf(p["legL"], f, "rotation_euler", R(-14 * w * max(0, math.sin(ph / 2)), 0, 0)); kf(p["legR"], f, "rotation_euler", R(-14 * w * max(0, -math.sin(ph / 2)), 0, 0))

def wiggle(p, t0, t1, per=0.42, amp=1.0, arms=True, seed=0.0):
    """the town wiggle: side-to-side hip wiggle with both arms up waving"""
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; w = env(t, t0, t1) * amp; ph = 2 * math.pi * (t - t0) / per + seed
        b = p["body"]; b.location = (0, 0, 0.05 * w * abs(math.sin(ph))); b.rotation_euler = (0, math.radians(14 * w * math.sin(ph)), math.radians(10 * w * math.sin(ph + 0.6)))
        b.scale = (1, 1, 1); [b.keyframe_insert(x, frame=f) for x in ("location", "rotation_euler", "scale")]
        if arms:
            kf(p["armL"], f, "rotation_euler", R(-165 * w, 0, 18 * w * math.sin(ph + 1))); kf(p["armR"], f, "rotation_euler", R(-165 * w, 0, 18 * w * math.sin(ph + 1)))
        kf(p["head"], f, "rotation_euler", R(4 * w * math.sin(2 * ph), -9 * w * math.sin(ph), 0))

def spin(p, t0, t1, loc, rz0, turns, acc=0.6):
    T = t1 - t0
    for f in range(F(t0), F(t1) + 1):
        t = (f - 1) / FPS; x = t - t0
        s = (0.5 * x * x / acc) if x < acc else (0.5 * acc + (x - acc))
        s /= (0.5 * acc + (T - acc)); dkey(p["root"], f, loc, (0, 0, rz0 + 2 * math.pi * turns * s))

def track_to(o, t0, t1, a, b, ez=eio, rot=None, scl=None):
    for f in range(F(t0), F(t1) + 1):
        u = ez(((f - 1) / FPS - t0) / max(1e-3, t1 - t0)); dkey(o, f, lerp(a, b, u), rot, scl)

def float_path(p, t0, t1, a, b, rz, ez=eio, arc=0.0):
    for f in range(F(t0), F(t1) + 1):
        u = ez(((f - 1) / FPS - t0) / max(1e-3, t1 - t0)); q = lerp(a, b, u)
        dkey(p["root"], f, (q[0], q[1], q[2] + arc * math.sin(math.pi * u)), (0, 0, rz))

setl(0, *LIT)
osc(puff["body"], "location", 2, 0.1, 1.7)
osc(puff["body"], "rotation_euler", 1, 0.05, 2.3)
LS = (STG[0], STG[1] + 1.0, SZ); FACE_N = math.pi       # on stage, facing the audience (+y)

# ===== global weather tracks =====
SD = (PZ[0], PZ[1], 0)
for f in range(F(29.6), F(58.6) + 1):
    t = (f - 1) / FPS
    if t < 29.75: dkey(storm, f, OFF, (0, 0, 0), (1, 1, 1)); continue
    if t < 31.2: u = eio((t - 29.75) / 1.45); dkey(storm, f, (SD[0] - 18 * (1 - u), SD[1], 26 * (1 - u)), (0, 0, 0), (1, 1, 1)); continue
    if t < 55.4: dkey(storm, f, (SD[0] + 0.6 * math.sin(t * 0.4), SD[1], 0), (0, 0, 0), (1, 1, 1)); continue
    if t < 57.41:
        w = min(1, (t - 55.4) / 0.4); s = 1 + 0.07 * w * math.sin((t - 55.4) * 14)
        dkey(storm, f, (SD[0] + 0.6 * math.sin(t * 0.4), SD[1], 0.4 * w * math.sin((t - 55.4) * 9)), (0, math.radians(2.5 * w * math.sin((t - 55.4) * 11)), 0), (s, 2 - s, 1 + 0.6 * (s - 1))); continue
    u = eout((t - 57.41) / 0.9)
    if u < 1: dkey(storm, f, (SD[0], SD[1], 30 * u), (0, 0, 0), (1 + 2.2 * u, 1 + 2.2 * u, 1)); continue
    dkey(storm, f, OFF, (0, 0, 0), (1, 1, 1))
setl(29.7, *LIT); setl(31.1, *DARK)
setl(57.3, *DARK); setl(57.9, *LIT)

# ===== A1 0-3.40 HOOK: Leo dances under his own little rain cloud... strikes a pose, rainbow bursts =====
CR_A = [(crowd[0], (26.4, -15.6, 0), face_dir(26.4, -15.6, 32, -21), "grin"), (crowd[3], (37.6, -15.4, 0), face_dir(37.6, -15.4, 32, -21), "smile"),
        (crowd[2], (27.6, -14.2, 0), face_dir(27.6, -14.2, 32, -21), "grin"), (crowd[6], (36.3, -14.0, 0), face_dir(36.3, -14.0, 32, -21), "smile")]
stage(0, [(leo, LS, FACE_N, "worried"), (puff, (29.6, -19.6, SZ + 1.2), FACE_N + 0.4, "grin")] + CR_A)
groove(leo, 0, 2.6, 0.46, 1.0)
track(pcl, 0, 2.76, lambda t: ((LS[0] + 0.15 * math.sin(t * 5), LS[1] - 0.1, SZ + 4.6), (0, 0, 0), (1, 1, 1)))
popb_t = 2.79
dkey(pcl, F(popb_t) - 1, None, None, (1.15, 1.15, 1.15)); hide(pcl, popb_t); at(pcl, popb_t + 0.05, OFF)
burst("bstA1", popb_t, (LS[0], LS[1], SZ + 4.6), 1.2, 12, [WHT, DROP])
bkey(leo, 2.62); bkey(leo, 2.72, -0.12, 0.85); bkey(leo, 2.84, 0.18, 1.12); bkey(leo, 3.0, 0, 0.97); bkey(leo, 3.4, 0, 1.0)
seq(leo, "armL", [(2.62, -40, 0, 0), (2.79, -160, 35, 0), (2.95, -150, 25, 0), (3.4, -155, 30, 0)])
seq(leo, "armR", [(2.62, -40, 0, 0), (2.79, -160, -35, 0), (2.95, -150, -25, 0), (3.4, -155, -30, 0)])
seq(leo, "head", [(2.6, 0, 0, 0), (2.79, -14, 0, 0), (3.4, -10, 0, 0)])
seq(leo, "legL", [(2.6, 0, 0, 0), (2.79, 0, 0, -12)]); seq(leo, "legR", [(2.6, 0, 0, 0), (2.79, 0, 0, 12)])
set_expr(leo, 2.79, "grin")
popin(rbow, 2.79, 1.0, 0.45, (STG[0], STG[1] - 4.8, 0.2)); at(rbow, 3.4, (STG[0], STG[1] - 4.8, 0.2), (0, 0, 0), (1, 1, 1))
sparkle("spkA1", 2.82, (LS[0] - 1.2, LS[1] + 0.5, SZ + 3.6), 1.2); sparkle("spkA1b", 3.0, (LS[0] + 1.4, LS[1] + 0.5, SZ + 3.0), 1.0)
for q, d in ((puff, 0.0), (crowd[0], 0.05), (crowd[2], 0.12), (crowd[6], 0.08)): hop(q, 2.86 + d, 0.6 if q is puff else 0.45, 0.42)
for q in (crowd[0], crowd[2], crowd[3], crowd[6]):
    seq(q, "armL", [(0, -10, 0, 0), (2.8, -10, 0, 0), (2.98, -165, 20, 0), (3.4, -160, 15, 0)]); seq(q, "armR", [(0, -10, 0, 0), (2.8, -10, 0, 0), (2.98, -165, -20, 0), (3.4, -160, -15, 0)])
    set_expr(q, 2.85, "O" if q is crowd[3] else "grin")
seq(puff, "armL", [(0, -60, 0, 0), (0.5, -150, 0, 0), (1.0, -60, 0, 0), (1.5, -150, 0, 0), (2.0, -60, 0, 0), (2.9, -170, 20, 0)])
seq(puff, "armR", [(0, -150, 0, 0), (0.5, -60, 0, 0), (1.0, -150, 0, 0), (1.5, -60, 0, 0), (2.0, -150, 0, 0), (2.9, -170, -20, 0)])
for t in (0.02, 0.48, 0.94, 1.40, 1.86, 2.32): sfx(t, "boop")
sfx(0.0, "rain_s"); sfx(2.79, "pop_big"); sfx(2.82, "chime"); sfx(2.95, "cheer")

# ===== A2 3.40-7.20 the golden weather remote on its pedestal =====
JA2 = (PED[0] - 1.6, PED[1] + 0.3, SZ)
stage(3.4, [(leo, (PED[0] - 4.5, PED[1] + 0.5, SZ), math.pi / 2 + 0.3, "smile")] + CR_A[:2])
at(rbow, 3.4, (STG[0], STG[1] - 4.8, 0.2), (0, 0, 0), (1, 1, 1))
walk(leo, 3.9, 5.3, (PED[0] - 4.5, PED[1] + 0.5, SZ), JA2, -math.pi / 2 + math.pi, 0.3, 28)
for f in range(F(5.3), F(7.2) + 1):
    t = (f - 1) / FPS; u = eio((t - 5.3) / 0.45); dkey(leo["root"], f, JA2, (0, 0, math.pi / 2 + (face_dir(JA2[0], JA2[1], 36.6, -15.9) - math.pi / 2) * u))
seq(leo, "head", [(3.4, 0, 0, 0), (4.9, 0, 0, -30), (5.3, -8, 0, -18), (6.0, -10, 0, -25), (7.2, -12, 0, -28)])
seq(leo, "armL", [(5.3, 0, 0, 0), (6.05, -10, 0, 0), (6.25, -110, 0, -40), (7.2, -115, 0, -45)]); seq(leo, "armR", [(5.3, 0, 0, 0), (6.05, -10, 0, 0), (6.25, -110, 0, 40), (7.2, -115, 0, 45)])
set_expr(leo, 6.15, "grin"); bkey(leo, 6.1); bkey(leo, 6.22, 0.12, 1.06); bkey(leo, 6.4, 0, 0.97); bkey(leo, 6.6, 0, 1)
for f in range(F(3.4), F(7.2) + 1):
    t = (f - 1) / FPS; spinr = 2 * math.pi * eio((t - 6.05) / 0.9)
    dkey(remote, f, (PED[0], PED[1], REMZ + 0.08 * math.sin(t * 2.2) + 0.25 * env(t, 6.0, 7.2, 0.35)), (0, 0, 0.35 * math.sin(t * 0.8) + spinr))
sparkle("spkA2", 6.12, (PED[0] + 0.3, PED[1] + 0.3, REMZ + 1.3), 0.9); sparkle("spkA2b", 6.75, (PED[0] - 0.4, PED[1] + 0.3, REMZ + 0.5), 0.7)
sfx(3.95, "slide"); sfx(6.12, "chime"); sfx(6.75, "ding_big")

# ===== B1 7.20-9.60 my best friend Puff is a tiny cloud =====
LB = (30.0, -12.0, 0); PB = (31.45, -12.25, 1.55)
stage(7.2, [(leo, LB, to_cam(30, -12, 30.6, -7.6) - 0.15, "smile"), (puff, PB, to_cam(31.45, -12.25, 30.6, -7.6), "grin")])
put(puff, 7.2, (PB[0] + 0.3, PB[1], 7.0), to_cam(31.45, -12.25, 30.6, -7.6))
for f in range(F(7.6), F(8.25) + 1):
    t = (f - 1) / FPS; u = eback((t - 7.6) / 0.65, 1.6); dkey(puff["root"], f, (PB[0] + 0.3 * (1 - u), PB[1], 7.0 + (PB[2] - 7.0) * u), (0, 0, to_cam(31.45, -12.25, 30.6, -7.6)))
put(puff, 7.4, (PB[0] + 0.3, PB[1], 7.0), to_cam(31.45, -12.25, 30.6, -7.6))
seq(leo, "armL", [(7.2, 0, 0, 0), (7.9, 0, 0, 0), (8.1, -25, 75, 0), (8.9, -20, 70, 0), (9.2, 0, 0, 0)])
seq(leo, "head", [(7.2, 0, 0, 0), (7.9, 0, 0, 0), (8.1, 0, 0, -25), (8.9, -5, 0, -22), (9.25, 0, 0, 0)])
bkey(puff, 8.7); bkey(puff, 8.85, 0, 0.62); bkey(puff, 9.0, 0, 0.62); bkey(puff, 9.12, 0.15, 1.15); bkey(puff, 9.3, 0, 1)
seq(puff, "armL", [(7.2, -20, 0, 0), (8.1, -170, 30, 0), (8.5, -150, 20, 0), (8.85, -40, 0, 0), (9.27, -170, 20, 0), (9.6, -160, 15, 0)])
seq(puff, "armR", [(7.2, -20, 0, 0), (8.1, -60, 0, 0), (9.27, -170, -20, 0), (9.6, -160, -15, 0)])
set_expr(puff, 8.85, "O"); set_expr(puff, 9.1, "grin")
sfx(7.6, "whoosh_s"); sfx(8.08, "boing"); sfx(8.85, "squish"); sfx(9.27, "boing_s")

# ===== B2 9.60-10.55 Puff: "Wiggle wiggle!" (low angle) =====
stage(9.6, [(puff, PB, to_cam(31.45, -12.25, 31.6, -9.6), "grin"), (leo, LB, face_dir(30, -12, 31.45, -12.25), "smile")])
wiggle(puff, 9.62, 10.55, 0.36, 1.25); talk(puff, 9.68, 10.41, 0.09, 2.1)
sparkle("spkB2", 9.75, (PB[0] + 0.7, PB[1] + 0.3, PB[2] + 1.4), 0.6); sparkle("spkB2b", 10.1, (PB[0] - 0.8, PB[1] + 0.3, PB[2] + 1.1), 0.5)
sfx(9.68, "boing_s"); sfx(10.04, "boing_s")

# ===== B3 10.55-12.90 that's the only dance tip Puff knows (Leo deadpan, Puff wiggles behind) =====
PB3 = (31.7, -13.7, 1.8)
stage(10.55, [(leo, LB, to_cam(30, -12, 30.2, -9.3), "neutral"), (puff, PB3, to_cam(31.7, -13.7, 30.2, -9.3), "grin")])
for a, b in ((10.6, 11.5), (11.7, 12.9)): wiggle(puff, a, b, 0.36, 1.0); talk(puff, a + 0.05, a + 0.6, 0.09, 2.0)
seq(leo, "armL", [(10.55, 0, 0, 0), (12.25, 0, 0, 0), (12.45, -45, 55, 0), (12.9, -45, 55, 0)]); seq(leo, "armR", [(10.55, 0, 0, 0), (12.25, 0, 0, 0), (12.45, -45, -55, 0), (12.9, -45, -55, 0)])
seq(leo, "head", [(10.55, 0, 0, 0), (12.25, 0, 0, 0), (12.45, 0, 14, 0), (12.9, 0, 12, 0)])
bkey(leo, 12.25); bkey(leo, 12.42, 0.05, 1.04); bkey(leo, 12.6, 0, 1)
sfx(12.45, "cricket")

# ===== C1 12.90-15.00 dance move number one... the worm =====
stage(12.9, [(leo, LS, FACE_N, "smile"), (puff, (30.2, -23.0, SZ + 1.4), FACE_N - 0.5, "grin")])
seq(leo, "armL", [(12.9, -20, 0, 0), (13.6, -150, 25, 0), (13.9, -140, 20, 0), (14.3, -150, 25, 0)]); seq(leo, "armR", [(12.9, -20, 0, 0), (13.6, -150, -25, 0), (13.9, -140, -20, 0), (14.3, -150, -25, 0)])
bkey(leo, 13.75); bkey(leo, 13.91, 0.1, 1.05); bkey(leo, 14.1, 0, 1); bkey(leo, 14.3, -0.12, 0.86); bkey(leo, 14.45, 0, 1)
set_expr(leo, 13.9, "grin")
WD = (LS[0], LS[1] + 0.9, SZ)
for f in range(F(14.42), F(15.0) + 1):
    t = (f - 1) / FPS; u = eio((t - 14.42) / 0.24)
    if t < 14.66: dkey(leo["root"], f, (LS[0], LS[1] + 0.9 * u, SZ + 0.3 * math.sin(math.pi * u) + 0.3 * u), (math.radians(90 * u), 0, FACE_N)); continue
    x = t - 14.66; dkey(leo["root"], f, (WD[0], WD[1] + 0.25 * x, SZ + 0.3 + 0.22 * abs(math.sin(x * 9))), (math.radians(90 - 10 * math.sin(x * 9)), 0, FACE_N))
    for side, sg in (("legL", 1), ("legR", 1)): kf(leo[side], f, "rotation_euler", R(-25 * max(0, math.sin(x * 9 - 1.2)), 0, 0))
seq(leo, "armL", [(14.42, -150, 25, 0), (14.66, -170, 10, 0)]); seq(leo, "armR", [(14.42, -150, -25, 0), (14.66, -170, -10, 0)])
hop(puff, 14.7, 0.4, 0.35); set_expr(puff, 14.66, "O")
sfx(13.91, "boing_s"); sfx(14.66, "thud"); sfx(14.8, "boop"); sfx(14.92, "boop")

# ===== C2 15.00-16.85 it rained... but only on me =====
stage(15.0, [(leo, LS, FACE_N, "grin"), (puff, (29.2, -19.8, SZ + 1.2), FACE_N + 0.6, "O")] + CR_A[:2])
for f in range(F(15.0), F(16.85) + 1):
    t = (f - 1) / FPS
    if t < 15.55:
        x = t - 14.66; dkey(leo["root"], f, (WD[0], WD[1] + 0.25 * x, SZ + 0.3 + 0.22 * abs(math.sin(x * 9)) * (1 - eio((t - 15.3) / 0.25))), (math.radians(90 - 10 * math.sin(x * 9) * (1 - eio((t - 15.3) / 0.25))), 0, FACE_N))
    else:
        u = eback((t - 15.55) / 0.45, 1.3); y0 = WD[1] + 0.25 * 0.89
        dkey(leo["root"], f, (WD[0], y0, SZ + 0.3 * (1 - u)), (math.radians(90 * (1 - u)), 0, FACE_N))
popin(pcl, 15.3, 1.0, 0.3, (WD[0], WD[1] + 0.2, SZ + 3.2))
for f in range(F(15.62), F(16.85) + 1):
    t = (f - 1) / FPS; u = eio((t - 15.62) / 0.4); dkey(pcl, f, (WD[0] + 0.1 * math.sin(t * 4), WD[1] + 0.2, SZ + 3.2 + 1.4 * u), None, (1, 1, 1))
set_expr(leo, 15.35, "O"); set_expr(leo, 15.95, "worried"); set_expr(leo, 16.45, "cry"); vis(leo["tears"], 16.45, True); vis(leo["tears"], 16.85, False)
seq(leo, "armL", [(15.55, -170, 10, 0), (15.9, -20, 0, 0), (16.45, -40, 40, 0), (16.85, -40, 45, 0)]); seq(leo, "armR", [(15.55, -170, -10, 0), (15.9, -20, 0, 0), (16.45, -40, -40, 0), (16.85, -40, -45, 0)])
for s_ in ("legL", "legR"): seq(leo, s_, [(15.5, 0, 0, 0)])
seq(leo, "head", [(15.95, 0, 0, 0), (16.2, -20, 0, 0), (16.45, 5, 0, 0), (16.85, 8, 0, 0)])
bkey(leo, 16.4); bkey(leo, 16.5, 0, 0.9); bkey(leo, 16.85, 0, 0.93)
for q in CR_A[:2]: set_expr(q[0], 15.4, "O"); seq(q[0], "armR", [(15.0, -10, 0, 0), (15.5, -10, 0, 0), (15.7, -100, 0, 0)])
sfx(15.32, "fwump"); sfx(15.35, "rain_s"); sfx(16.48, "wah")

# ===== C3 16.85-17.80 Puff: "Wiggle wiggle!" (over the shoulder) =====
PC3 = (33.3, -18.7, SZ + 1.3)
stage(16.85, [(leo, (32.0, -21.0, SZ), face_dir(32, -21, 32.9, -18.9), "worried"), (puff, PC3, face_dir(32.9, -18.9, 32, -21) + 0.35, "grin")])
track(pcl, 16.85, 17.8, lambda t: ((32.0 + 0.1 * math.sin(t * 4), -21.0, SZ + 4.6), (0, 0, 0), (1, 1, 1)))
wiggle(puff, 16.87, 17.8, 0.36, 1.25); talk(puff, 16.93, 17.67, 0.09, 2.1)
sfx(16.93, "boing_s"); sfx(17.3, "boing_s")

# ===== D1 17.80-21.62 dance move number two... I spun so fast I made a tornado =====
stage(17.8, [(leo, LS, FACE_N, "smile"), (puff, (29.4, -19.9, SZ + 1.2), FACE_N + 0.5, "grin")])
seq(leo, "armL", [(17.8, -20, 0, 0), (18.6, -80, 70, 0), (19.2, -85, 80, 0)]); seq(leo, "armR", [(17.8, -20, 0, 0), (18.6, -80, -70, 0), (19.2, -85, -80, 0)])
for f in range(F(17.8), F(19.6) + 1):
    t = (f - 1) / FPS; dkey(leo["root"], f, LS, (0, 0, FACE_N + 0.6 * eio((t - 18.8) / 0.8)))
spin(leo, 19.6 + 1 / 30, 21.62, LS, FACE_N + 0.6, 6.5, 0.7)
bkey(leo, 19.4); bkey(leo, 19.6, -0.08, 0.88); bkey(leo, 19.8, 0.1, 1.06); bkey(leo, 20.1, 0.25, 1.0); bkey(leo, 21.62, 0.35, 1.0)
set_expr(leo, 19.55, "grin"); set_expr(leo, 20.98, "O")
for f in range(F(20.15), F(21.62) + 1):
    t = (f - 1) / FPS; s = 1.0 * eback((t - 20.15) / 0.85, 1.4)
    dkey(torn, f, (LS[0], LS[1], SZ - 0.2), (0, 0, -(t - 20.15) * 9.0), (max(0.001, s), max(0.001, s), max(0.001, s)))
for f in range(F(20.98), F(21.62) + 1):
    t = (f - 1) / FPS; u = eio((t - 20.98) / 0.6); dkey(puff["root"], f, (29.4 - 2.6 * u, -19.9 + 0.5 * u, SZ + 1.2 + 0.8 * math.sin(math.pi * u)), (0, 0, FACE_N + 0.5 + 3.0 * u))
set_expr(puff, 20.98, "O")
seq(puff, "armL", [(20.98, -20, 0, 0), (21.1, -170, 30, 0)]); seq(puff, "armR", [(20.98, -20, 0, 0), (21.1, -170, -30, 0)])
sfx(18.6, "slide"); sfx(19.64, "whoosh"); sfx(20.2, "whoosh_big"); sfx(20.98, "wind"); sfx(21.0, "boing_big")

# ===== D2 21.62-23.65 it stole every sock in town =====
GP = GPAS[0]
stage(21.62, [(GP, (27.0, -16.0, 0), face_dir(27.0, -16.0, 25, -19), "smile"), (KIDS[0], (29.6, -15.6, 0), face_dir(29.6, -15.6, 32, -21), "O")])
put(leo, 21.62, LS); spin(leo, 21.62, 23.65, LS, 0.0, 5.0, 0.01)
bkey(leo, 21.62, 0.35, 1.0); bkey(leo, 23.65, 0.4, 1.0); seq(leo, "armL", [(21.62, -85, 80, 0)]); seq(leo, "armR", [(21.62, -85, -80, 0)]); set_expr(leo, 21.62, "O")
for f in range(F(21.62), F(23.65) + 1):
    t = (f - 1) / FPS; dkey(torn, f, (LS[0], LS[1], SZ - 0.2), (0, 0, -(t - 20.15) * 9.0), (1 + 0.03 * math.sin(t * 13), 1 + 0.03 * math.sin(t * 13), 1))
hide(line_socks, 22.3); show(torn_socks, 22.3)
burst("bstD2", 22.3, (CL[0], CL[1] + 2.5, 2.2), 1.6, 14, SOCKM, 0.6, 0.16)
seq(GP, "head", [(21.62, 0, 0, 0), (22.3, 0, 0, 0), (22.5, 25, 0, 0), (22.85, 30, 0, 0), (23.1, -5, 0, 0)])
set_expr(GP, 22.35, "O"); hop(GP, 22.85, 0.45, 0.4)
seq(GP, "armL", [(21.62, -10, 0, 0), (22.8, -10, 0, 0), (22.95, -160, 25, 0)]); seq(GP, "armR", [(21.62, -10, 0, 0), (22.8, -10, 0, 0), (22.95, -160, -25, 0)])
for q in (KIDS[0],): seq(q, "armL", [(21.62, -150, 20, 0), (23.65, -150, 20, 0)]); seq(q, "armR", [(21.62, -150, -20, 0), (23.65, -150, -20, 0)])
sfx(21.62, "wind"); sfx(22.3, "snatch"); sfx(22.8, "gasp"); sfx(23.25, "boing_s")

# ===== E1 23.65-27.35 dance move number three... the moonwalk. And it rained pancakes =====
MA = (STG[0] + 2.0, STG[1] + 0.9, SZ); MB = (STG[0] - 2.0, STG[1] + 0.9, SZ)
stage(23.65, [(leo, MA, math.pi / 2, "smile"), (puff, (STG[0] + 2.6, STG[1] + 2.6, SZ + 1.2), FACE_N - 0.3, "grin")] + CR_A[:2])
seq(leo, "head", [(23.65, 0, 0, 0), (24.3, 0, 0, 0), (24.6, 0, 0, -45), (25.4, 0, 0, -55), (26.4, 0, 0, -50), (26.6, -30, 0, -20)])
for f in range(F(24.75), F(26.45) + 1):
    t = (f - 1) / FPS; x = (t - 24.75) / 1.7; s = x  # constant glide (moonwalk is smooth)
    s = 0.5 * (x * x / 0.15) if x < 0.15 else (0.075 + (x - 0.15)) if x < 0.85 else 0.775 + (x - 0.85) - 0.5 * (x - 0.85) ** 2 / 0.15
    s /= 0.85; w = env(t, 24.75, 26.45, 0.15); ph = (t - 24.75) / 0.42 * math.pi
    dkey(leo["root"], f, lerp(MA, MB, clamp01(s)), (0, 0, math.pi / 2))
    kf(leo["legL"], f, "rotation_euler", R(-22 * w * max(0, math.sin(ph)), 0, 0)); kf(leo["legR"], f, "rotation_euler", R(-22 * w * max(0, -math.sin(ph)), 0, 0))
    b = leo["body"]; b.location = (0, 0, 0.05 * w * abs(math.sin(ph))); b.rotation_euler = (math.radians(-6 * w), 0, 0); b.scale = (1, 1, 1)
    [b.keyframe_insert(k_, frame=f) for k_ in ("location", "rotation_euler", "scale")]
seq(leo, "armL", [(23.65, -10, 0, 0), (24.6, -40, 20, 0), (26.4, -40, 20, 0), (26.6, -150, 30, 0)]); seq(leo, "armR", [(23.65, -10, 0, 0), (24.6, -25, -15, 0), (26.4, -25, -15, 0), (26.6, -150, -30, 0)])
set_expr(leo, 24.75, "smug"); set_expr(leo, 26.55, "O"); set_expr(leo, 27.0, "grin")
for f in range(F(26.5), F(27.35) + 1): t = (f - 1) / FPS; dkey(cakeG, f, (STG[0], STG[1], 13.0 * (1 - eout((t - 26.5) / 0.5))), None, (1, 1, 1))
hop(puff, 26.85, 0.5, 0.4); set_expr(puff, 26.85, "O"); set_expr(puff, 27.1, "grin")
sfx(24.75, "slide"); sfx(25.2, "slide"); sfx(25.49, "boop"); sfx(26.54, "whoosh_s"); sfx(26.82, "boing")
for k, t in enumerate((26.9, 27.05, 27.2)): sfx(t, "squish")

# ===== E2 27.35-29.60 the mailman caught one with his face =====
MS = (38.4, -10.4, 0); MR = to_cam(38.4, -10.4, 38.6, -6.0)
stage(27.35, [(mail, (35.8, -10.6, 0), math.pi / 2 - 0.0, "smile")])
walk(mail, 27.35, 28.3, (35.8, -10.6, 0), MS, -math.pi / 2 + math.pi * 0 + math.pi, 0.32, 28)
for f in range(F(28.3), F(29.6) + 1):
    t = (f - 1) / FPS; u = eio((t - 28.3) / 0.35); r0 = math.pi / 2
    back = 0.35 * eout((t - 29.02) / 0.25) * (1 - eio((t - 29.3) / 0.3)) if t > 29.02 else 0
    dkey(mail["root"], f, (MS[0], MS[1] - back * math.cos(MR) * 0, MS[2]), (0, 0, r0 + (MR - r0) * u))
seq(mail, "head", [(27.35, 0, 0, 0), (28.15, 0, 0, 0), (28.3, 0, 0, -25), (28.55, -30, 0, 0), (29.0, -32, 0, 0), (29.1, 12, 0, 0), (29.3, -4, 0, 0)])
bkey(mail, 29.0); bkey(mail, 29.06, 0, 0.88, 14); bkey(mail, 29.25, 0, 1.02, -4); bkey(mail, 29.45, 0, 1)
set_expr(mail, 28.55, "O"); set_expr(mail, 29.3, "grin")
seq(mail, "armR", [(28.3, 0, 0, 0), (29.05, 0, 0, 0), (29.15, -60, 0, 20), (29.35, -150, 0, -10), (29.6, -145, 0, -10)])
seq(mail, "armL", [(28.3, 0, 0, 0), (29.05, 0, 0, 0), (29.15, -60, 30, 0), (29.6, -50, 30, 0)])
HW = (MS[0] + 0.42 * math.sin(MR), MS[1] - 0.42 * math.cos(MR), 2.42)
for f in range(F(28.35), F(29.02) + 1):
    t = (f - 1) / FPS; u = ein((t - 28.35) / 0.67); dkey(cake1, f, (HW[0] + 0.3 * (1 - u), HW[1] + 0.2 * (1 - u), HW[2] + 0.35 + 7.0 * (1 - u)), (math.radians(30 * (1 - u)), math.radians(360 * (1 - u)), 0), (1, 1, 1))
at(cake1, 29.02 + 1 / 30, OFF); show(cakeF, 29.02 + 1 / 30)
sfx(28.35, "whoosh_s"); sfx(29.02, "splat"); sfx(29.4, "ding")

# ===== F1 29.60-31.30 then the sky turned gray =====
spotsF = [(leo, (31.0, -12.8, 0), 0.25, "smile"), (puff, (32.6, -13.0, 1.6), -0.15, "grin"), (crowd[0], (27.0, -15.8, 0), 0.6, "smile"), (crowd[3], (36.4, -16.4, 0), -0.5, "smile"),
          (KIDS[0], (29.0, -16.6, 0), 0.2, "grin"), (GPAS[0], (34.6, -17.6, 0), -0.3, "smile"), (crowd[6], (25.4, -18.6, 0), 0.8, "smile")]
stage(29.6, spotsF)
for q, *_ in spotsF:
    seq(q, "head", [(29.6, 0, 0, 0), (30.0, 0, 0, 0), (30.4, -28, 0, 0), (31.3, -32, 0, 0)])
    set_expr(q, 30.75, "O" if q is not leo else "worried")
seq(leo, "armL", [(29.6, 0, 0, 0), (30.7, 0, 0, 0), (30.95, -40, 30, 0)]); seq(leo, "armR", [(29.6, 0, 0, 0), (30.7, 0, 0, 0), (30.95, -40, -30, 0)])
bkey(puff, 30.7); bkey(puff, 30.85, 0, 0.8); bkey(puff, 31.1, 0, 0.9)
sfx(29.75, "scratch"); sfx(30.26, "rumble_s"); sfx(30.81, "dark")

# ===== F2 31.30-34.55 Baron Von Drizzle stepped out of his umbrella shop =====
BX0 = (SFX + 0.9, SHOP[1], 0); BX1 = (SFX - 2.2, SHOP[1], 0)
stage(31.3, [(baron, BX0, -math.pi / 2, "smug"), (crowd[3], (38.6, -18.6, 0), face_dir(38.6, -18.6, 42, -15), "O")])
for f in range(F(31.3), F(32.45) + 1):
    t = (f - 1) / FPS; dkey(shop_door, f, None, (0, 0, math.radians(-100) * eback((t - 31.5) / 0.5, 1.2)))
walk(baron, 32.45, 33.9, BX0, BX1, -math.pi / 2, 0.42, 26, False, 0.35, 0.07)
seq(baron, "armL", [(31.3, 0, 0, 0), (32.45, 0, 0, 0), (32.9, -10, 0, 0), (33.6, 10, 0, 0), (33.9, 0, 0, 0)])
seq(baron, "armR", [(31.3, -15, 0, 0), (33.9, -15, 0, 0), (34.1, -40, 0, 0), (34.3, -15, 0, 0)])
seq(baron, "head", [(31.3, 0, 0, 0), (33.9, 0, 0, 0), (34.1, -12, 0, 15), (34.55, -14, 0, 18)])
set_expr(baron, 34.0, "smug")
seq(crowd[3], "armL", [(31.3, -10, 0, 0), (32.1, -10, 0, 0), (32.3, -120, 0, 30)]); hop(crowd[3], 32.15, 0.3, 0.3)
setl(32.0, *DARK); setl(32.06, *FLASH); setl(32.16, *DARK)
sfx(31.5, "creak"); sfx(32.06, "sting"); sfx(32.5, "stomp"); sfx(32.95, "stomp"); sfx(33.4, "stomp"); sfx(33.85, "stomp")

# ===== F3 34.55-39.80 "When I win, it rains forever... and everyone buys my umbrellas!" =====
stage(34.55, [(baron, BX1, face_dir(BX1[0], BX1[1], 38.9, -14.1), "smug")])
talk(baron, 34.67, 36.9, 0.12, 1.8); talk(baron, 37.08, 39.55, 0.12, 1.8)
seq(baron, "head", [(34.55, -8, 0, 0), (35.3, -4, 0, 8), (36.3, -12, 0, -6), (37.4, -2, 0, 10), (38.8, -18, 0, 0), (39.8, -15, 0, 0)])
seq(baron, "armL", [(34.55, 0, 0, 0), (35.2, -80, 10, 0), (35.6, -70, 0, 0), (37.3, -40, 0, 0), (37.6, -90, 60, 0), (38.3, -90, 70, 0), (38.7, -20, 0, 0)])
seq(baron, "armR", [(34.55, -15, 0, 0), (36.1, -15, 0, 0), (36.35, -60, 0, 0), (36.6, -30, 0, 0), (38.55, -40, 0, 0), (38.83, -175, -10, 0), (39.1, -165, -5, 0), (39.8, -168, -8, 0)])
for f in range(F(36.3), F(37.0) + 1):
    t = (f - 1) / FPS; dkey(handU, f, (0, 0, 0.05), (math.radians(180), 0, 2 * math.pi * eio((t - 36.3) / 0.7)))
for f in range(F(38.8), F(39.2) + 1):
    t = (f - 1) / FPS; u = eback((t - 38.8) / 0.3, 2.0); dkey(handUc, f, None, None, (0.22 + 0.78 * u, 0.22 + 0.78 * u, 1.5 - 0.5 * clamp01(u)))
bkey(baron, 38.6); bkey(baron, 38.75, -0.06, 0.9); bkey(baron, 38.9, 0.08, 1.06); bkey(baron, 39.1, 0, 1)
set_expr(baron, 36.3, "grin"); set_expr(baron, 37.1, "smug"); set_expr(baron, 38.83, "grin")
for f in range(F(38.83), F(39.8) + 1): dkey(rainG, f, (PZ[0], PZ[1], 0), None, (1, 1, 1))
setl(38.8, *DARK); setl(38.86, *FLASH); setl(38.98, *DARK)
sfx(36.33, "whoosh_s"); sfx(38.83, "fwump"); sfx(38.86, "sting_s"); sfx(38.9, "rain")

# ===== G1 39.80-43.62 he danced with ten spinning umbrellas. Honestly? Amazing. =====
stage(39.8, [(baron, LS, FACE_N, "grin"), (leo, (30.8, -14.0, 0), 0.15, "worried"), (puff, (32.9, -13.9, 1.5), -0.2, "O")])
at(rainG, 39.8, (PZ[0], PZ[1], 0))
groove(baron, 39.85, 43.62, 0.5, 1.0, arms=False)
seq(baron, "armL", [(39.8, -90, 60, 0), (43.62, -90, 60, 0)]); seq(baron, "armR", [(39.8, -168, -8, 0), (43.62, -168, -8, 0)])
for f in range(F(39.8), F(43.62) + 1):
    t = (f - 1) / FPS; s = eback((t - 40.4) / 0.5, 1.8) if t > 40.4 else 0.001
    dkey(uring, f, (LS[0], LS[1], LS[2] + 0.3 * math.sin(t * 4)), (0, 0, (t - 39.8) * 3.2), (max(0.001, s),) * 3)
for k, (u, c_) in enumerate(UR):
    for f in range(F(39.8), F(43.62) + 1): t = (f - 1) / FPS; dkey(c_, f, (0, 0, 1.0 + 0.35 * math.sin(t * 6 + k)))
seq(leo, "head", [(39.8, 0, 0, 0), (41.9, -5, 0, 0), (42.1, 0, 0, -35), (42.7, 0, 0, -38), (42.95, -10, 0, 0)])
seq(leo, "armL", [(39.8, 0, 0, 0), (42.8, 0, 0, 0), (42.95, -80, 0, -35), (43.1, -80, 0, -10), (43.25, -80, 0, -35), (43.4, -80, 0, -10)])
seq(leo, "armR", [(39.8, 0, 0, 0), (42.8, 0, 0, 0), (42.95, -80, 0, 35), (43.1, -80, 0, 10), (43.25, -80, 0, 35), (43.4, -80, 0, 10)])
set_expr(leo, 42.1, "neutral"); set_expr(leo, 42.87, "O")
seq(puff, "head", [(39.8, 0, 0, 0), (42.1, 0, 0, 0), (42.3, 0, 0, 30), (42.85, 0, 0, 30), (43.0, 0, 0, 0)])
for f in range(F(39.8), F(43.62) + 1): dkey(rainG, f, (PZ[0], PZ[1], 0), None, (1, 1, 1))
sfx(40.0, "boop"); sfx(40.85, "fwump"); sfx(40.9, "whoosh"); sfx(41.5, "whoosh"); sfx(42.1, "whoosh"); sfx(42.95, "clap"); sfx(43.25, "clap")

# ===== G2 43.62-46.22 thunder boomed... and everybody ran =====
RUN = [(crowd[0], (28.6, -14.0, 0), (21.0, -8.0, 0)), (crowd[3], (35.2, -14.4, 0), (43.0, -8.5, 0)), (KIDS[0], (30.4, -12.6, 0), (26.0, -4.0, 0)),
       (GPAS[0], (33.6, -12.4, 0), (37.6, -3.5, 0)), (crowd[6], (26.6, -16.2, 0), (18.0, -14.0, 0)), (KIDS[1], (37.4, -16.4, 0), (45.0, -18.0, 0))]
stage(43.62, [(q, a, face_dir(a[0], a[1], 32, -21), "worried") for q, a, b in RUN] + [(baron, LS, FACE_N, "smug")])
for f in range(F(43.62), F(46.22) + 1): dkey(rainG, f, (PZ[0], PZ[1], 0), None, (1, 1, 1))
dkey(uring, F(43.62), (LS[0], LS[1], LS[2]), (0, 0, 0), (1, 1, 1))
for f in range(F(43.62), F(46.22) + 1): t = (f - 1) / FPS; dkey(uring, f, (LS[0], LS[1], LS[2] + 0.2 * math.sin(t * 3)), (0, 0, (t - 39.8) * 3.2), (1, 1, 1))
seq(baron, "armL", [(43.62, -90, 60, 0)]); seq(baron, "armR", [(43.62, -168, -8, 0)]); set_expr(baron, 44.4, "grin")
vis(bolt, 44.29, True); vis(bolt, 44.29 + 0.1, False); vis(bolt, 44.29 + 0.2, True); vis(bolt, 44.29 + 0.27, False)
setl(44.25, *DARK); setl(44.3, *FLASH); setl(44.38, *DARK); setl(44.48, *FLASH); setl(44.6, *DARK)
for i, (q, a, b) in enumerate(RUN):
    rz0 = face_dir(a[0], a[1], 32, -21); rz1 = face_dir(a[0], a[1], b[0], b[1])
    set_expr(q, 44.32, "O"); hop(q, 44.36 + 0.03 * i, 0.5, 0.35)
    seq(q, "armL", [(43.62, -10, 0, 0), (44.3, -10, 0, 0), (44.42, -170, 25, 0)]); seq(q, "armR", [(43.62, -10, 0, 0), (44.3, -10, 0, 0), (44.42, -170, -25, 0)])
    seq(q, "head", [(43.62, 0, 0, 0), (44.75, 0, 0, 0), (44.9, 0, 0, math.degrees(rz1 - rz0) * 0.4)])
    for f in range(F(44.85), F(45.1) + 1):
        t = (f - 1) / FPS; dkey(q["root"], f, a, (0, 0, rz0 + (rz1 - rz0) * eio((t - 44.85) / 0.25)))
    walk(q, 45.1 + 0.04 * i, 46.22, a, lerp(a, b, 0.55), rz1, 0.18, 45, False, 0.2, 0.15)
sfx(44.29, "thunder"); sfx(44.4, "gasp"); sfx(45.1, "scramble")

# ===== H1 46.22-48.38 then Puff floated up onto the stage =====
stage(46.22, [(puff, (32.0, -15.2, 1.4), 0.0, "neutral"), (leo, (30.6, -13.8, 0), 0.25, "worried"), (baron, (STG[0] + 3.0, STG[1] + 0.2, SZ), FACE_N - 0.6, "smug")])
for f in range(F(46.22), F(48.38) + 1): dkey(rainG, f, (PZ[0], PZ[1], 0), None, (1, 1, 1))
dkey(uring, F(46.22), (STG[0] + 3.0, STG[1] + 0.2, SZ), (0, 0, 0), (0.8, 0.8, 0.8))
float_path(puff, 46.22, 46.8, (32.0, -15.2, 1.4), (32.0, -15.2, 1.4), 0.0)
float_path(puff, 46.81, 48.1, (32.0, -15.2, 1.4), (32.0, -20.6, SZ + 1.5), 0.0, eio, 1.6)
for f in range(F(48.1) + 1, F(48.38) + 1): dkey(puff["root"], f, (32.0, -20.6, SZ + 1.5), (0, 0, FACE_N * eio(((f - 1) / FPS - 48.0) / 0.3) if False else math.pi * eio(((f - 1) / FPS - 48.05) / 0.3)))
set_expr(puff, 46.9, "angry"); set_expr(puff, 48.2, "grin")
seq(puff, "armL", [(46.22, -10, 0, 0), (46.8, -10, 0, 0), (47.1, -90, 0, 0), (48.0, -100, 0, 0)]); seq(puff, "armR", [(46.22, -10, 0, 0), (46.8, -10, 0, 0), (47.1, -90, 0, 0), (48.0, -100, 0, 0)])
seq(leo, "head", [(46.22, 0, 0, 0), (46.8, 0, 0, 0), (47.3, -18, 0, 0), (48.38, -10, 0, 0)])
seq(baron, "armL", [(46.22, -10, 0, 0)]); seq(baron, "armR", [(46.22, -168, -8, 0)]); seq(baron, "head", [(46.22, 0, 0, 0), (47.6, 0, 0, 0), (47.9, 0, 0, -30)])
sfx(46.81, "rise")

# ===== H2 48.38-49.38 Puff: "Wiggle wiggle!" (heroic low angle on the stage) =====
PH = (32.0, -20.6, SZ + 1.5)
stage(48.38, [(puff, PH, math.pi, "grin")])
for f in range(F(48.38), F(49.38) + 1): dkey(rainG, f, (PZ[0], PZ[1], 0), None, (1, 1, 1))
wiggle(puff, 48.4, 49.38, 0.34, 1.35); talk(puff, 48.44, 49.17, 0.09, 2.2)
sparkle("spkH2", 48.5, (PH[0] + 1.0, PH[1] + 0.3, PH[2] + 1.6), 0.9); sparkle("spkH2b", 48.85, (PH[0] - 1.1, PH[1] + 0.3, PH[2] + 1.0), 0.8)
sfx(48.44, "boing"); sfx(48.8, "boing"); sfx(48.5, "chime")

# ===== H3 49.38-53.42 so the whole town wiggled: kids, grandpas, even the mailman =====
ROW = [(KIDS[0], (27.2, -13.6, 0)), (KIDS[1], (28.4, -13.2, 0)), (KIDS[2], (29.6, -13.7, 0)), (crowd[0], (31.0, -13.2, 0)), (GPAS[0], (32.6, -13.6, 0)), (GPAS[1], (34.0, -13.2, 0)),
       (crowd[3], (35.4, -13.6, 0)), (leo, (36.8, -13.3, 0)), (mail, (38.4, -13.5, 0))]
stage(49.38, [(q, p_, face_dir(p_[0], p_[1], 33.0, -19.6), "grin") for q, p_ in ROW])
show(cakeF, 49.38)
for f in range(F(49.38), F(53.42) + 1): dkey(rainG, f, (PZ[0], PZ[1], 0), None, (1, 1, 1))
for i, (q, p_) in enumerate(ROW):
    st = 49.5 + 0.08 * i
    if q in KIDS: st = 49.5; wiggle(q, st, 53.42, 0.36, 1.2, True, i)
    elif q in GPAS: wiggle(q, 49.5, 51.55, 0.5, 0.5, False, i); wiggle(q, 51.6, 53.42, 0.4, 1.3, True, i)
    elif q is mail: wiggle(q, 49.5, 52.7, 0.5, 0.4, False, i); wiggle(q, 52.72, 53.42, 0.36, 1.4, True, i)
    else: wiggle(q, st, 53.42, 0.42, 1.0, True, i)
for q in GPAS: set_expr(q, 51.62, "grin")
sfx(51.02, "boing_s"); sfx(51.62, "boing"); sfx(52.76, "boing_big"); sfx(49.6, "cheer")

# ===== I1 53.42-58.02 we wiggled so hard the clouds wiggled too... and the sun burst out =====
spotsI = [(leo, (30.2, -11.6, 0), 0.1, "grin"), (puff, (33.6, -11.8, 1.5), -0.1, "grin"), (KIDS[0], (28.4, -12.6, 0), 0.3, "grin"), (GPAS[0], (35.4, -12.4, 0), -0.2, "grin"), (crowd[0], (31.9, -13.2, 0), 0.0, "grin")]
stage(53.42, spotsI)
for f in range(F(53.42), F(57.41) + 1): dkey(rainG, f, (PZ[0], PZ[1], 0), None, (1, 1, 1))
for i, (q, *_r) in enumerate(spotsI): wiggle(q, 53.45, 58.02, 0.4, 1.1, True, i * 0.7)
SUNP = (STG[0], STG[1] - 26.0, 19.0)
popin(sunb, 57.41, 1.0, 0.5, SUNP)
for f in range(F(57.41) + 15, F(58.02) + 1): t = (f - 1) / FPS; dkey(sunb, f, SUNP, (0, (t - 57.9) * 0.6, 0), (1, 1, 1))
for q, *_r in spotsI: set_expr(q, 57.45, "O"); set_expr(q, 57.75, "grin")
sfx(55.65, "wobble"); sfx(57.41, "pop_huge"); sfx(57.45, "chime"); sfx(57.6, "cheer")

# ===== I2 58.02-60.05 every umbrella flipped inside out =====
BI = (37.2, -16.6, 0)
stage(58.02, [(baron, BI, face_dir(BI[0], BI[1], 35.2, -12.8), "smug")])
at(sunb, 58.02, OFF)
dkey(uring, F(58.02), BI, (0, 0, 0), (1, 1, 1))
for f in range(F(58.02), F(60.05) + 1): t = (f - 1) / FPS; dkey(uring, f, BI, (0, 0, (t - 58.02) * 0.8), (1, 1, 1))
seq(baron, "armR", [(58.02, -168, -8, 0), (60.05, -168, -8, 0)]); seq(baron, "armL", [(58.02, -20, 0, 0), (58.9, -20, 0, 0), (59.1, -60, 40, 0)])
for f in range(F(58.95), F(59.45) + 1):
    t = (f - 1) / FPS; u = eback((t - 58.95) / 0.35, 2.2); z = 1 - 1.75 * u
    dkey(handUc, f, None, None, (1, 1, z))
    for k, (u_, c_) in enumerate(UR): dkey(c_, f, None, None, (1, 1, 1 - 1.75 * eback((t - 58.95 - 0.02 * (k % 4)) / 0.35, 2.2)))
hat = [o for o in bpy.data.objects if o.name in ("baron_brim", "baron_hat", "baron_band")]
for o in hat:
    for f in range(F(58.02), F(60.05) + 1):
        t = (f - 1) / FPS; h = 0.9 * math.sin(math.pi * clamp01((t - 59.05) / 0.55)); base = {"baron_brim": 0.8, "baron_hat": 1.22, "baron_band": 0.92}[o.name]
        dkey(o, f, (0, 0, base + h), (0, math.radians(25) * math.sin(math.pi * clamp01((t - 59.05) / 0.55)), 0))
set_expr(baron, 59.08, "O")
bkey(baron, 59.0); bkey(baron, 59.1, 0, 1.1, -8); bkey(baron, 59.35, 0, 0.95, 3); bkey(baron, 59.6, 0, 1)
sfx(58.9, "whoosh"); sfx(59.05, "flip"); sfx(59.12, "boing_s")

# ===== I3 60.05-62.78 "My beautiful umbrellas!" =====
stage(60.05, [(baron, BI, face_dir(BI[0], BI[1], 36.6, -13.9), "cry")])
for f in range(F(60.05), F(62.78) + 1): t = (f - 1) / FPS; dkey(uring, f, BI, (0, 0, (t - 58.02) * 0.8), (1, 1, 1))
for o in hat: base = {"baron_brim": 0.8, "baron_hat": 1.22, "baron_band": 0.92}[o.name]; dkey(o, F(60.05), (0, 0, base), (0, 0, 0))
vis(baron["tears"], 60.05, True); vis(baron["tears"], 62.78, False)
talk(baron, 60.13, 62.52, 0.13, 1.6)
seq(baron, "armR", [(60.05, -150, -8, 0), (62.78, -140, -8, 0)]); seq(baron, "armL", [(60.05, -40, 30, 0), (61.0, -120, 20, 0), (61.6, -100, 20, 0), (62.78, -110, 25, 0)])
seq(baron, "head", [(60.05, -10, 0, 0), (60.6, -24, 0, 6), (61.5, -20, 0, -6), (62.3, 10, 0, 0), (62.78, 12, 0, 0)])
bkey(baron, 60.05); bkey(baron, 61.5, -0.05, 0.94, 4); bkey(baron, 62.2, -0.1, 0.9, 8); bkey(baron, 62.78, -0.12, 0.9, 10)
for f in range(F(60.05), F(62.78) + 1):
    t = (f - 1) / FPS
    for o in baron["tears"]: dkey(o, f, (o.location.x, -0.367, 0.3 - 0.06 * ((t * 2.2) % 1)), None, (1, 1, 1 + 0.5 * ((t * 2.2) % 1)))
sfx(60.13, "wah")

# ===== J1 62.78-64.88 I won the golden weather remote =====
CR_J = [(crowd[0], (29.4, -15.4, 0), face_dir(29.4, -15.4, 32, -21), "grin"), (crowd[3], (35.0, -15.6, 0), face_dir(35, -15.6, 32, -21), "grin"), (KIDS[0], (27.6, -16.6, 0), face_dir(27.6, -16.6, 32, -21), "grin"), (GPAS[1], (36.6, -16.8, 0), face_dir(36.6, -16.8, 32, -21), "grin")]
stage(62.78, [(leo, LS, FACE_N, "grin"), (puff, (29.6, -19.8, SZ + 1.3), FACE_N + 0.4, "grin")] + CR_J)
show(remoteH, 62.78)
at(rbow, 62.78, (STG[0], STG[1] - 4.8, 0.2), (0, 0, 0), (1, 1, 1))
seq(leo, "armR", [(62.78, -70, 0, 0), (63.3, -70, 0, 0), (63.53, -178, -5, 0), (63.8, -165, -5, 0), (64.88, -170, -5, 0)])
seq(leo, "armL", [(62.78, -20, 0, 0), (63.4, -20, 0, 0), (63.6, -150, 35, 0), (64.88, -150, 30, 0)])
bkey(leo, 63.3); bkey(leo, 63.42, -0.1, 0.86); bkey(leo, 63.56, 0.3, 1.1); bkey(leo, 63.85, 0, 0.95); bkey(leo, 64.05, 0, 1)
for q, *_r in CR_J: hop(q, 63.6 + 0.07 * CR_J.index((q, *_r)), 0.5, 0.4); seq(q, "armL", [(62.78, -10, 0, 0), (63.5, -10, 0, 0), (63.7, -165, 20, 0)]); seq(q, "armR", [(62.78, -10, 0, 0), (63.5, -10, 0, 0), (63.7, -165, -20, 0)])
hop(puff, 63.6, 0.7, 0.45)
sparkle("spkJ1", 63.6, (LS[0] - 0.7, LS[1] + 0.3, SZ + 4.4), 1.3); sparkle("spkJ1b", 64.25, (LS[0] + 1.2, LS[1] + 0.3, SZ + 3.4), 1.0)
burst("bstJ1", 63.6, (LS[0], LS[1], SZ + 4.0), 1.6, 16, BAL[1:] + [SPK], 0.8, 0.1)
sfx(63.53, "chime"); sfx(63.6, "cheer"); sfx(64.25, "ding_big")

# ===== K1 64.88-67.15 but when I pressed the big red button... (over the shoulder) =====
stage(64.88, [(leo, LS, FACE_N, "smile")])
show(remoteH, 64.88)
seq(leo, "armR", [(64.88, -80, 0, 0), (67.15, -82, 0, 0)])
seq(leo, "armL", [(64.88, -30, 0, 0), (65.4, -30, 0, 0), (65.75, -82, 0, 32), (66.3, -84, 0, 36), (66.46, -86, 0, 40), (66.7, -84, 0, 36)])
seq(leo, "head", [(64.88, -20, 0, 0), (67.15, -24, 0, 0)])
for f, y in ((F(66.40), 0.16), (F(66.46), 0.08), (F(66.62), 0.11), (F(66.8), 0.16)): dkey(rbtnH, f, (0, y, 0.33))
for f in range(F(66.40), F(66.8) + 1):
    t = (f - 1) / FPS; y = 0.16 - 0.08 * math.sin(math.pi * clamp01((t - 66.4) / 0.4)); dkey(rbtnH, f, (0, y, 0.33))
set_expr(leo, 66.0, "grin"); set_expr(leo, 66.7, "O")
sparkle("spkK1", 66.48, (LS[0] - 0.8, LS[1] + 1.2, SZ + 1.9), 0.5)
sfx(65.6, "boop"); sfx(66.46, "click"); sfx(66.55, "rise")

# ===== K2 67.15-68.65 the clouds opened =====
CAM_K = (32.0, -10.0, 1.2)
dvec = (Vector(CAM_K) - Vector(EYE)).normalized(); QR = dvec.to_track_quat("Y", "Z").to_euler()
stage(67.15, [(leo, (31.0, -12.6, 0), 0.0, "O"), (puff, (33.1, -12.8, 1.6), 0.0, "O")])
for q in (leo, puff): seq(q, "head", [(67.15, -30, 0, 0), (68.65, -35, 0, 0)])
seq(leo, "armL", [(67.15, -20, 0, 0), (67.8, -20, 0, 0), (68.0, -60, 40, 0)]); seq(leo, "armR", [(67.15, -40, 0, 0), (68.65, -40, 0, 0)])
show(remoteH, 67.15)
HC = Vector(EYE) + dvec * 6.0
for f in range(F(67.15), F(71.52) + 1):
    t = (f - 1) / FPS; r = 3.0 + 13.0 * eout((t - 67.7) / 0.9) if t > 67.7 else 3.0 + 0.4 * math.sin(t * 9) * (t > 67.3)
    dkey(hole, f, tuple(HC), QR, (1, 1, 1))
    for k, (o, a) in enumerate(HOLE): dkey(o, f, (r * math.cos(a + 0.05 * t), 0.4 * math.sin(k), r * math.sin(a + 0.05 * t)), None, None)
    dkey(eyeG, f, EYE, QR, (1.55, 1.55, 1.55))
setl(67.2, *LIT); setl(67.8, 1.6, 0.6, 1.8, 0.45, 0.6, (0.2, 0.25, 0.6))
sfx(67.2, "rumble_s"); sfx(67.76, "whoosh_big")

# ===== K3 68.65-71.52 and a giant eye looked down at us =====
stage(68.65, [(leo, (31.0, -12.6, 0), 0.0, "O"), (puff, (33.1, -12.8, 1.6), 0.0, "O")])
for q in (leo, puff): seq(q, "head", [(68.65, -35, 0, 0), (71.52, -38, 0, 0)])
seq(leo, "armL", [(68.65, -60, 40, 0)]); seq(leo, "armR", [(68.65, -40, 0, 0)]); show(remoteH, 68.65)
for f in range(F(67.15), F(71.52) + 1):
    t = (f - 1) / FPS
    look = math.radians(38) * (1 - eio((t - 70.0) / 0.3)) if t < 70.3 else 0.0
    sweep = math.radians(10) * math.sin((t - 68.6) * 1.5) * (t < 70.0)
    rx = math.radians(-12) * (1 - eio((t - 70.0) / 0.3)) if t < 70.3 else 0.0
    blink = 1.0
    for bt in (69.55,):
        if bt <= t < bt + 0.2: blink = 0.08 + 0.92 * abs((t - bt) / 0.1 - 1)
    dkey(eyeb, f, (0, 0, 0), (rx, 0, look + sweep), (1, 1, blink))
set_expr(leo, 70.1, "worried"); set_expr(puff, 70.1, "worried")
bkey(leo, 70.05); bkey(leo, 70.15, 0, 0.9); bkey(leo, 70.4, 0, 0.95)
sfx(69.5, "sting_s"); sfx(70.07, "sting_big")
json.dump(sorted(EV, key=lambda e: e["t"]), open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])) if sys.argv[0].endswith(".py") else ".", "events.json"), "w"), indent=0)

# ---------- cameras: (start, end, keys[(t, loc, target)], lens) ----------
SHOTS = {
    "A1": (0.0, 3.40, [(0, (32.55, -16.3, 2.3), (32.0, -21.0, 3.15)), (1.7, (32.45, -16.55, 2.3), (32.0, -21.0, 3.25)), (3.4, (32.4, -16.2, 2.2), (32.0, -21.0, 4.0))], 26),
    "A2": (3.40, 7.20, [(3.4, (36.7, -15.1, 2.8), (34.0, -20.0, 2.3)), (5.3, (36.5, -15.4, 2.7), (34.0, -20.0, 2.3)), (7.2, (36.2, -15.8, 2.7), (34.2, -20.1, 2.5))], 26),
    "B1": (7.20, 9.60, [(7.2, (30.9, -7.0, 2.4), (30.75, -12.1, 2.7)), (8.2, (30.9, -7.2, 2.25), (30.75, -12.1, 2.25)), (9.6, (30.95, -7.5, 2.2), (30.75, -12.1, 2.2))], 26),
    "B2": (9.60, 10.55, [(9.6, (31.65, -9.8, 0.9), (31.45, -12.25, 2.05)), (10.55, (31.7, -10.0, 0.95), (31.45, -12.25, 2.15))], 26),
    "B3": (10.55, 12.90, [(10.55, (30.25, -9.4, 2.45), (30.2, -12.2, 2.35)), (12.9, (30.3, -9.8, 2.45), (30.3, -12.2, 2.4))], 30),
    "C1": (12.90, 15.00, [(12.9, (33.4, -15.0, 2.5), (32.0, -20.6, 2.2)), (14.4, (33.3, -15.3, 2.3), (32.0, -19.6, 1.3)), (15.0, (33.2, -15.5, 2.2), (32.0, -19.3, 1.1))], 24),
    "C2": (15.00, 16.85, [(15.0, (33.6, -13.9, 2.3), (32.0, -20.5, 2.4)), (16.85, (33.3, -14.6, 2.5), (32.0, -20.6, 3.0))], 24),
    "C3": (16.85, 17.80, [(16.85, (33.7, -23.3, 3.1), (33.2, -18.7, 2.2)), (17.8, (33.65, -23.1, 3.05), (33.2, -18.7, 2.25))], 26),
    "D1": (17.80, 21.62, [(17.8, (32.4, -14.8, 1.1), (32.0, -21.0, 2.6)), (19.6, (32.5, -14.4, 1.2), (32.0, -21.0, 3.0)), (21.62, (32.7, -13.3, 1.4), (32.0, -21.0, 4.0))], 22),
    "D2": (21.62, 23.65, [(21.62, (28.0, -9.8, 4.2), (27.7, -19.5, 2.4)), (23.65, (28.4, -10.2, 4.4), (27.8, -19.5, 2.6))], 20),
    "E1": (23.65, 27.35, [(23.65, (32.6, -14.6, 1.9), (32.4, -21.0, 2.4)), (25.5, (32.2, -14.9, 1.95), (32.0, -21.0, 2.5)), (27.35, (31.8, -15.0, 2.1), (31.5, -21.0, 3.2))], 24),
    "E2": (27.35, 29.60, [(27.35, (37.4, -5.6, 2.4), (37.5, -10.5, 2.4)), (28.4, (38.3, -5.8, 2.5), (38.4, -10.4, 2.6)), (29.6, (38.45, -6.2, 2.5), (38.4, -10.4, 2.5))], 26),
    "F1": (29.60, 31.30, [(29.6, (30.6, -7.0, 1.2), (31.8, -18.0, 4.8)), (31.3, (30.9, -6.6, 1.1), (31.8, -18.0, 6.2))], 20),
    "F2": (31.30, 34.55, [(31.3, (38.8, -13.4, 0.6), (43.2, -15.0, 2.7)), (32.9, (38.6, -13.6, 0.6), (42.4, -15.0, 2.9)), (34.55, (38.4, -13.9, 0.65), (41.2, -15.0, 3.1))], 22),
    "F3": (34.55, 39.80, [(34.55, (38.5, -14.3, 1.5), (40.9, -15.0, 3.1)), (37.2, (38.7, -14.1, 1.4), (40.9, -15.0, 3.2)), (39.8, (38.3, -14.5, 1.2), (40.9, -15.0, 3.9))], 26),
    "G1": (39.80, 43.62, [(39.8, (31.2, -11.2, 2.6), (32.1, -21.0, 2.7)), (41.8, (31.6, -11.5, 2.7), (32.1, -21.0, 2.7)), (43.62, (31.4, -11.9, 2.6), (31.9, -20.0, 2.5))], 24),
    "G2": (43.62, 46.22, [(43.62, (32.0, -6.4, 3.7), (32.0, -16.0, 2.6)), (44.4, (32.05, -6.3, 3.75), (32.0, -16.0, 2.65)), (46.22, (32.2, -5.6, 4.0), (32.0, -15.0, 2.3))], 22),
    "H1": (46.22, 48.38, [(46.22, (32.7, -11.2, 2.0), (32.0, -15.5, 2.0)), (47.3, (32.6, -11.6, 2.4), (32.0, -18.0, 2.6)), (48.38, (32.5, -12.4, 2.7), (32.0, -20.6, 2.6))], 26),
    "H2": (48.38, 49.38, [(48.38, (32.0, -17.4, 1.0), (32.0, -20.6, 2.5)), (49.38, (32.05, -17.2, 0.95), (32.0, -20.6, 2.65))], 22),
    "H3": (49.38, 53.42, [(49.38, (28.6, -19.0, 2.4), (28.6, -13.4, 1.5)), (51.4, (32.4, -19.2, 2.5), (32.4, -13.4, 1.6)), (53.42, (37.0, -19.0, 2.5), (37.6, -13.4, 1.8))], 24),
    "I1": (53.42, 58.02, [(53.42, (32.0, -7.4, 1.0), (32.0, -18.0, 9.0)), (55.6, (32.2, -7.6, 0.95), (32.0, -18.0, 10.0)), (58.02, (32.4, -7.8, 1.0), (32.0, -20.0, 12.0))], 18),
    "I2": (58.02, 60.05, [(58.02, (34.4, -11.3, 2.9), (37.1, -16.6, 2.6)), (60.05, (34.7, -11.6, 3.0), (37.1, -16.6, 2.9))], 24),
    "I3": (60.05, 62.78, [(60.05, (36.55, -14.15, 3.0), (37.15, -16.6, 2.85)), (62.78, (36.5, -14.4, 2.85), (37.15, -16.6, 2.65))], 30),
    "J1": (62.78, 64.88, [(62.78, (32.6, -14.0, 1.6), (32.0, -21.0, 3.0)), (64.88, (32.4, -14.9, 1.9), (32.0, -21.2, 3.6))], 22),
    "K1": (64.88, 67.15, [(64.88, (30.85, -22.75, 3.35), (31.3, -19.9, 2.55)), (66.4, (30.95, -22.55, 3.25), (31.3, -19.9, 2.5)), (67.15, (31.0, -22.4, 3.2), (31.3, -19.9, 2.5))], 30),
    "K2": (67.15, 68.65, [(67.15, CAM_K, (32.0, -55.0, 22.0)), (68.65, (32.1, -10.4, 1.15), tuple(EYE))], 26),
    "K3": (68.65, DUR, [(68.65, (32.2, -10.6, 1.4), tuple(EYE)), (DUR, (32.1, -11.2, 1.35), tuple(Vector(EYE) + Vector((0, 0, -1.5))))], 34),
}
