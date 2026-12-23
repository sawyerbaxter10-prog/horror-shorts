# ================= TIMELINE (word-timed) =================
def at(o, t, loc, rot=(0, 0, 0), scl=None): dkey(o, F(t), loc, rot, scl)
def hide(o, t): dkey(o, F(t), None, None, (0.001,) * 3)
def show(o, t, on=True, s=1.0): dkey(o, F(t), None, None, (s, s, s) if on else (0.001, 0.001, 0.001))
def kf(o, f, path, val): setattr(o, path, val); o.keyframe_insert(path, frame=f)
EV = []
def sfx(t, k): EV.append(dict(t=round(t, 3), k=k))
def tt(f): return (f - 1) / FPS
def frames(t0, t1): return range(F(t0), F(t1) + 1)

BOWL0 = (TAB[0] + 0.95, TAB[1] + 0.35, 1.24)
TRK_DOWN = (29.0, -3.4, 0.0)
def reset(t):
    at(bowl, t, BOWL0, (0, 0, 0), (1, 1, 1)); at(cer, t, OFF); at(spoon, t, OFF); at(gig, t, OFF)
    if 18.7 < t < 25.4: at(truck, t, TRK, (0, 0, 0), (1, 1, 1))
    elif t < 18.7: at(truck, t, OFF)
    elif t < 42.3: at(truck, t, OFF)
    elif t < 66.0: at(truck, t, TRK_DOWN, (0, 0, math.radians(8)), (1, 1, 1))
    else: at(truck, t, OFF)
    at(grump, t, OFF); dkey(gb, F(t), (0, 0, 0), (0, 0, 0), (1, 1, 1)); dkey(funnel, F(t), None, (0, 0, 0), (1, 1, 1))
    at(moon, t, MOONP, (0, 0, 0), (1, 1, 1)); dkey(chair, F(t), None, (0, 0, 0), (0.001,) * 3)
    vis(MF["laugh"], t, False); vis(MF["sleep"], t, True)
    dkey(handcone, F(t), None, None, (0.001,) * 3)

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
DARK = (1.3, 0.55, 0.75, 0.38, 0.5, (0.28, 0.3, 0.42))
def env(t, t0, t1, e=0.2): return eio(min(1, (t - t0) / e, (t1 - t) / e)) if t1 > t0 else 0

def track_to(o, t0, t1, a, b, ez=eio, rot=None, scl=None):
    for f in frames(t0, t1):
        u = ez((tt(f) - t0) / max(1e-3, t1 - t0)); dkey(o, f, lerp(a, b, u), rot, scl)

def hold(p, t0, t1, loc, rz=0.0, rx=0.0):
    for f in frames(t0, t1): dkey(p["root"], f, loc, (rx, 0, rz))

def laughshake(p, t0, t1, amp=1.0, lean=-9.0, rate=6.5):
    """per-frame belly laugh: fast bounce, lean back, side wobble (eased in/out)"""
    for f in frames(t0, t1):
        t = tt(f); w = env(t, t0, t1, 0.18) * amp; ph = 2 * math.pi * rate * (t - t0)
        b = p["body"]; b.location = (0, 0, 0.05 * w * abs(math.sin(ph))); b.rotation_euler = (math.radians(lean * w + 2.5 * w * math.sin(ph)), math.radians(4 * w * math.sin(ph * 0.5)), 0)
        b.scale = (1, 1, 1 + 0.03 * w * math.sin(ph)); [b.keyframe_insert(x, frame=f) for x in ("location", "rotation_euler", "scale")]

def headlaugh(p, t0, t1, amp=1.0, back=-14):
    for f in frames(t0, t1):
        t = tt(f); w = env(t, t0, t1, 0.2) * amp
        kf(p["head"], f, "rotation_euler", R(back * w + 5 * w * math.sin(2 * math.pi * 6.5 * (t - t0)), 0, 6 * w * math.sin(2 * math.pi * 0.9 * (t - t0))))

def flail(p, t0, t1, amp=1.0, seed=0.0, up=-120, spread=35, rate=2.2):
    for f in frames(t0, t1):
        t = tt(f); w = env(t, t0, t1, 0.25) * amp; ph = 2 * math.pi * rate * (t - t0) + seed
        kf(p["armL"], f, "rotation_euler", R((up + 35 * math.sin(ph)) * w, 0, -spread * w * (0.6 + 0.4 * math.sin(ph * 1.3))))
        kf(p["armR"], f, "rotation_euler", R((up + 35 * math.sin(ph + 2.1)) * w, 0, spread * w * (0.6 + 0.4 * math.sin(ph * 1.3 + 1))))

def bellyhold(p, t0, t1, amp=1.0):
    for f in frames(t0, t1):
        t = tt(f); w = env(t, t0, t1, 0.2) * amp; j = 6 * math.sin(2 * math.pi * 6.5 * (t - t0))
        kf(p["armL"], f, "rotation_euler", R((-48 + j) * w, 0, 38 * w)); kf(p["armR"], f, "rotation_euler", R((-48 - j) * w, 0, -38 * w))

def dangle(p, t0, t1, amp=1.0, seed=0.0, rate=1.6):
    for f in frames(t0, t1):
        t = tt(f); w = env(t, t0, t1, 0.25) * amp; ph = 2 * math.pi * rate * (t - t0) + seed
        kf(p["legL"], f, "rotation_euler", R((-12 + 22 * math.sin(ph)) * w, 0, -6 * w)); kf(p["legR"], f, "rotation_euler", R((-12 + 22 * math.sin(ph + 2.4)) * w, 0, 6 * w))

def fly(p, t0, t1, fn, rz=0.0, tumble=4.0, seed=0.0):
    """per-frame float path with soft bob + tumble"""
    for f in frames(t0, t1):
        t = tt(f); x, y, z = fn(t)
        dkey(p["root"], f, (x, y, z + 0.08 * math.sin(2 * math.pi * 0.7 * t + seed)),
             (math.radians(tumble * math.sin(1.3 * t + seed)), math.radians(tumble * 1.4 * math.sin(0.9 * t + seed * 2)), rz + math.radians(tumble * 0.8 * math.sin(0.7 * t + seed))))

def laugh(p, t0, t1, amp=1.0, mouth=True, arms="belly", seed=0.0):
    set_expr(p, t0, "grin"); laughshake(p, t0, t1, amp); headlaugh(p, t0, t1, amp)
    if mouth: talk(p, t0 + 0.05, t1 - 0.1, 0.085, 1.7)
    if arms == "belly": bellyhold(p, t0, t1, amp)
    elif arms == "flail": flail(p, t0, t1, amp, seed)

def tickle(p, t0, t1, up=-75, rate=9.0):
    """hamster tickle attack: both paws wiggle fast"""
    for f in frames(t0, t1):
        t = tt(f); w = env(t, t0, t1, 0.12); ph = 2 * math.pi * rate * (t - t0)
        kf(p["armL"], f, "rotation_euler", R((up + 30 * math.sin(ph)) * w, 0, (-20 + 15 * math.sin(ph * 1.5)) * w))
        kf(p["armR"], f, "rotation_euler", R((up + 30 * math.sin(ph + 3.1)) * w, 0, (20 + 15 * math.sin(ph * 1.5 + 2)) * w))
        b = p["body"]; b.location = (0, 0, 0.04 * w * abs(math.sin(ph * 0.5))); b.rotation_euler = (0, math.radians(6 * w * math.sin(ph * 0.5)), 0); b.scale = (1, 1, 1)
        [b.keyframe_insert(x, frame=f) for x in ("location", "rotation_euler", "scale")]

def hopto(p, t0, t1, a, b, rz, h=0.9, rz1=None):
    """arc hop with anticipation squash and landing squash (per-frame root + body)"""
    rz1 = rz if rz1 is None else rz1
    bkey(p, t0 - 0.12); bkey(p, t0 - 0.02, 0, 0.78); bkey(p, t0 + 0.06, 0, 1.15)
    for f in frames(t0, t1):
        u = clamp01((tt(f) - t0) / (t1 - t0)); q = lerp(a, b, eio(u) * 0.3 + u * 0.7)
        dkey(p["root"], f, (q[0], q[1], q[2] + h * 4 * u * (1 - u)), (math.radians(-10 * math.sin(math.pi * u)), 0, rz + (rz1 - rz) * eio(u)))
    bkey(p, t1 - 0.08, 0, 1.08); bkey(p, t1 + 0.02, 0, 0.8); bkey(p, t1 + 0.14, 0, 1.06); bkey(p, t1 + 0.26, 0, 1.0)

def turnto(p, t0, t1, loc, rz0, rz1):
    """head leads, body follows: head turns over the first half, root eases"""
    for f in frames(t0, t1):
        u = eio((tt(f) - t0) / (t1 - t0)); dkey(p["root"], f, loc, (0, 0, rz0 + (rz1 - rz0) * u))

def squash_obj(o, t, loc, rot=(0, 0, 0), s=1.0, amt=0.35, dur=0.45):
    for f in frames(t, t + dur):
        u = (tt(f) - t) / dur; k = amt * math.exp(-5 * u) * math.cos(14 * u)
        dkey(o, f, loc, rot, (s * (1 + k * 0.6), s * (1 + k * 0.6), s * (1 - k)))

setl(0, *LIT)
dkey(bis["root"], 1, None, None, (0.85,) * 3)
FN_ = lambda x, y, z: (lambda t: (x, y, z))

# ===== A1 0-3.00 HOOK: Ollie floats laughing over the sidewalk, Biscuit tickles a neighbor who pops up =====
O1 = (30.4, 0.9, 2.1)
stage(0, [(ollie, O1, 0.15, "grin"), (bis, (28.3, 0.6, 0), 0.35, "grin"), (crowd[0], (32.3, 1.1, 0), -0.25, "smile"), (crowd[1], (33.9, 1.6, 4.6), -0.3, "grin"),
          (crowd[2], (26.4, 1.6, 0), 0.3, "smile")])
fly(ollie, 0, 3.0, lambda t: (O1[0] - 0.12 * t, O1[1], O1[2] + 0.18 * t), 0.15, 9, 0.5)
laugh(ollie, 0, 3.0, 1.0, True, "flail", 0.3); dangle(ollie, 0, 3.0, 1.0)
fly(crowd[1], 0, 3.0, lambda t: (33.9, 1.6, 4.6 + 0.25 * t), -0.3, 7, 2.0); laugh(crowd[1], 0, 3.0, 0.8, False, "flail", 1.0); dangle(crowd[1], 0, 3.0)
tickle(bis, 0, 1.2)
hopto(bis, 1.25, 1.75, (28.3, 0.6, 0), (31.4, 0.9, 0), 0.35, 0.8, -0.9)
tickle(bis, 1.8, 2.5, -40)
seq(crowd[0], "head", [(0, 0, 0, 0), (1.5, 0, 0, 25), (2.0, -10, 0, 18)])
set_expr(crowd[0], 1.95, "O")
hold(crowd[0], 0, 2.0, (32.3, 1.1, 0), -0.25)
fly(crowd[0], 2.03, 3.0, lambda t: (32.3, 1.1, 2.2 * eback(clamp01((t - 2.03) / 0.55), 1.4)), -0.25, 6, 1.2)
laugh(crowd[0], 2.03, 3.0, 1.0, True, "flail", 2.0); dangle(crowd[0], 2.05, 3.0)
seq(crowd[2], "head", [(0, 0, 0, 0), (1.0, -18, 0, -10), (3.0, -22, 0, -12)]); set_expr(crowd[2], 2.1, "O")
seq(crowd[2], "armL", [(0, 0, 0, 0), (2.1, 0, 0, 0), (2.35, -95, 0, -20), (3.0, -90, 0, -20)])
sparkle("spkA1", 2.15, (32.3, 1.2, 3.2), 0.9)
sfx(0.05, "giggle"); sfx(0.4, "squeak"); sfx(1.25, "boing_s"); sfx(1.8, "tickle"); sfx(2.03, "laugh_m"); sfx(2.1, "rise"); sfx(2.49, "pop")

# ===== A2 3.00-6.45 a little giggle floats you a little... a big belly laugh: bye-bye =====
K2 = (23.0, 0.9, 0); BG2 = (25.6, 1.3, 0)
stage(3.0, [(crowd[3], K2, 0.2, "smile"), (BIG, BG2, -0.2, "smile"), (crowd[5], (27.6, 1.5, 0), -0.4, "smile"), (bis, (24.3, 0.2, 0), 0.0, "grin")])
tickle(bis, 3.05, 3.5)
set_expr(crowd[3], 3.45, "grin"); talk(crowd[3], 3.5, 4.6, 0.08, 1.4)
fly(crowd[3], 3.45, 6.45, lambda t: (K2[0], K2[1], 0.7 * eback(clamp01((t - 3.45) / 0.6), 1.6) + 0.1 * math.sin((t - 3.45) * 3)), 0.2, 5, 0.4)
laughshake(crowd[3], 3.45, 6.45, 0.5); dangle(crowd[3], 3.5, 6.45, 0.7)
hold(BIG, 3.0, 5.0, BG2, -0.2)
hopto(bis, 4.5, 4.95, (24.3, 0.2, 0), (25.1, 0.4, 0), 0.0, 0.6, -0.5); tickle(bis, 5.0, 5.6, -55)
set_expr(BIG, 5.1, "O"); seq(BIG, "head", [(3.0, 0, 0, 0), (5.0, 0, 0, 0), (5.15, 10, 0, 0)])
laugh(BIG, 5.4, 6.45, 1.3, True, "flail", 0.5)
fly(BIG, 5.0, 6.45, lambda t: (BG2[0], BG2[1], 0 if t < 5.55 else 13 * ein(clamp01((t - 5.55) / 0.9)) - 0.25 * math.sin(clamp01((t - 5.55) / 0.15) * math.pi)), -0.2, 4, 0.3)
dangle(BIG, 5.6, 6.45, 1.2, 0, 3.0)
set_expr(crowd[5], 5.9, "O"); seq(crowd[5], "head", [(3.0, 0, 0, 0), (5.7, 0, 0, 0), (5.95, -35, 0, 15), (6.45, -40, 0, 15)])
sfx(3.45, "giggle"); sfx(3.5, "rise"); sfx(5.1, "tickle"); sfx(5.5, "laugh_big"); sfx(5.73, "whoosh_big"); sfx(5.95, "pop_s")

# ===== A3 6.45-9.30 that's why everybody here wears heavy boots (low close on stomping boots) =====
stage(6.45, [(ollie, (17.0, 1.2, 0), -math.pi / 2), (crowd[2], (15.6, 1.6, 0), -math.pi / 2), (gma, (18.6, 1.4, 0), -math.pi / 2, "smile"), (crowd[3], (14.4, 1.0, 0), -math.pi / 2, "smile")])
for q, a, b, ph in ((ollie, (17.0, 1.2, 0), (21.4, 1.2, 0), 0.0), (crowd[2], (15.6, 1.6, 0), (20.0, 1.6, 0), 0.1), (gma, (18.6, 1.6, 0), (22.8, 1.6, 0), 0.05), (crowd[3], (14.4, 0.9, 0), (18.7, 0.9, 0), 0.15)):
    walk(q, 6.45 + ph, 8.7, a, b, -math.pi / 2, 0.36, 30, True, 0.35, 0.12)
for q, d in ((ollie, 0.0), (crowd[2], 0.03), (gma, 0.05), (crowd[3], 0.02)):
    seq(q, "legR", [(8.62 + d, 0, 0, 0), (8.74 + d, -45, 0, 0), (8.86 + d, 2, 0, 0), (9.0 + d, 0, 0, 0)])
    bkey(q, 8.7 + d); bkey(q, 8.8 + d, 0.12, 1.06); bkey(q, 8.88 + d, -0.05, 0.86); bkey(q, 9.05 + d, 0, 1.03); bkey(q, 9.25, 0, 1.0)
for x in (20.0, 21.6, 23.0): burst(f"dustA3{x}", 8.88, (x, 1.3, 0.1), 0.7, 8, [mat("dust", (0.85, 0.8, 0.72), rough=0.8)], 0.45, 0.14)
for k in range(5): sfx(6.55 + k * 0.36, "clank")
sfx(8.88, "stomp"); sfx(8.9, "clank")

# ===== B1 9.30-12.40 I'm Ollie... and this is Biscuit, my tiny hamster =====
OB = (21.8, -11.0, 0)
stage(9.3, [(ollie, OB, 0.25, "smile"), (bis, (23.75, -9.6, 0.5), 0.0, "grin")])
hide(bis["root"], 9.3)
seq(ollie, "armR", [(9.3, 0, 0, 0), (9.5, -10, 0, 0), (9.66, -170, 0, 8), (9.9, -158, 0, -10), (10.15, -170, 0, 8), (10.4, -160, 0, -6), (10.7, -15, 0, 0)])
seq(ollie, "head", [(9.3, 0, 0, 0), (9.64, -6, 0, 8), (10.6, -4, 0, 0), (10.9, 0, 0, -25), (12.4, -4, 0, -22)])
bkey(ollie, 9.55); bkey(ollie, 9.66, 0.08, 1.05); bkey(ollie, 9.8, 0, 0.98); bkey(ollie, 10.0, 0, 1.0)
set_expr(ollie, 9.6, "grin"); set_expr(ollie, 10.9, "smile")
for f in frames(9.3, 12.4):
    t = tt(f)
    if t < 10.85: dkey(bis["root"], f, (23.75, -9.6, 0.5), (0, 0, 0), (0.001,) * 3)
    else:
        u = clamp01((t - 10.85) / 0.45); z = 1.24 + 1.0 * 4 * u * (1 - u) if u < 1 else 1.24
        dkey(bis["root"], f, (23.75, -9.65 - 0.2 * u, z if u > 0 else 0.9), (0, 0, 0), (0.85 * eback(clamp01((t - 10.85) / 0.25), 2.0),) * 3)
bkey(bis, 11.28); bkey(bis, 11.34, 0, 0.8); bkey(bis, 11.46, 0, 1.08); bkey(bis, 11.6, 0, 1.0)
seq(bis, "armR", [(10.85, 0, 0, 0), (11.45, -160, 0, 10), (11.65, -150, 0, -15), (11.85, -160, 0, 10), (12.05, -150, 0, -15), (12.4, -155, 0, 5)])
seq(ollie, "armL", [(9.3, 0, 0, 0), (11.7, 0, 0, 0), (11.95, -78, 0, 28), (12.4, -80, 0, 30)])
sparkle("spkB1", 11.0, (23.75, -9.85, 1.9), 0.6)
sfx(9.64, "pop_s"); sfx(10.92, "boing"); sfx(11.0, "chime"); sfx(11.35, "squeak")

# ===== B2 12.40-13.45 Biscuit: "Tickle time!" (low angle on the table) =====
BIS_T = (23.75, -9.85, 1.24)
stage(12.4, [(bis, BIS_T, 0.0, "grin")])
talk(bis, 12.5, 13.2, 0.09, 1.9)
tickle(bis, 12.45, 13.45, -100, 10)
hopto(bis, 12.9, 13.25, BIS_T, BIS_T, 0.0, 0.45)
sparkle("spkB2", 12.95, (BIS_T[0] - 0.7, BIS_T[1] - 0.2, 2.4), 0.6); sparkle("spkB2b", 13.05, (BIS_T[0] + 0.7, BIS_T[1] - 0.2, 2.2), 0.5)
sfx(12.5, "squeak"); sfx(12.95, "boing_s"); sfx(13.0, "chime")

# ===== C1 13.45-15.45 tickle number one... at breakfast (Biscuit sneaks up behind) =====
OS = (24.0, -8.05, -0.11); BOWLC = (24.05, -9.05, 1.24)
stage(13.45, [(ollie, OS, 0.0, "smile"), (bis, (27.0, -7.6, 0), -math.pi / 2, "smug")])
sit(ollie, 13.45); at(bowl, 13.45, BOWLC, (0, 0, 0), (1, 1, 1))
for f in frames(13.45, 15.45):
    t = tt(f); s = math.sin(2 * math.pi * 1.1 * (t - 13.45))
    kf(ollie["armR"], f, "rotation_euler", R(-62 - 16 * max(0, s), 0, 6)); kf(ollie["armL"], f, "rotation_euler", R(-50, 0, -18))
    kf(ollie["head"], f, "rotation_euler", R(14 - 6 * max(0, s), 0, 0))
    talk_ = None
BSN = (25.45, -7.85, 0.64)
walk(bis, 13.55, 14.3, (27.0, -7.6, 0), (26.1, -7.7, 0), -math.pi / 2, 0.17, 22, False, 0.25, 0.05)
hopto(bis, 14.35, 14.72, (26.1, -7.7, 0), BSN, -math.pi / 2, 0.6, -math.pi / 2 + 0.5)
seq(bis, "armL", [(13.45, -30, 0, 0), (14.85, -30, 0, 0), (14.95, -150, 0, -20)]); seq(bis, "armR", [(13.45, -30, 0, 0), (14.85, -30, 0, 0), (14.95, -150, 0, 20)])
for t_ in (13.7, 14.0, 14.3, 14.6): sfx(t_, "tiptoe")
sfx(14.24, "boop"); sfx(14.93, "sting_s")

# ===== C2 15.45-18.75 I floated straight up... my cereal floated with me =====
stage(15.45, [(ollie, OS, 0.0, "O"), (bis, BSN, -math.pi / 2 + 0.5, "grin")])
at(bowl, 15.45, BOWLC, (0, 0, 0), (1, 1, 1))
tickle(bis, 15.45, 16.1, -60, 11)
def oz(t): return -0.11 + (0 if t < 15.72 else 3.6 * eback(clamp01((t - 15.72) / 0.75), 1.2) + 0.5 * clamp01((t - 16.5) / 2.2))
fly(ollie, 15.45, 18.75, lambda t: (OS[0], OS[1] + 0.45 * eout(clamp01((t - 15.72) / 0.35)), oz(t)), 0.0, 5, 0.8)
seq(ollie, "legL", [(15.45, -88, 0, 0), (15.72, -88, 0, 0), (16.1, -40, 0, 0)]); seq(ollie, "legR", [(15.45, -88, 0, 0), (15.72, -88, 0, 0), (16.1, -40, 0, 0)])
dangle(ollie, 16.15, 18.75, 0.8, 1.0)
laugh(ollie, 15.6, 18.75, 1.1, True, "flail", 0.0)
# bowl lifts on "cereal", rings spill upward on "floated"
for f in frames(15.45, 18.75):
    t = tt(f); u = clamp01((t - 17.15) / 0.9)
    bz = BOWLC[2] + eio(u) * (oz(t) + 1.9 - BOWLC[2]) if t > 17.15 else BOWLC[2]
    dkey(bowl, f, (BOWLC[0] + 0.4 * eio(u), BOWLC[1] + 0.6 * eio(u), bz + 0.06 * math.sin(t * 4) * u), (math.radians(10 * math.sin(t * 2.2) * u), math.radians(14 * math.sin(t * 1.7) * u), 0), (1, 1, 1))
    v = clamp01((t - 17.65) / 1.0)
    dkey(cer, f, (BOWLC[0] + 0.4 * eio(u), BOWLC[1] + 0.6 * eio(u), bz + 0.3) if t > 17.6 else OFF, None, (1, 1, 1))
    for o, (dx, dy, dz), ph in CER: dkey(o, f, (dx * eout(v) * 1.6, dy * eout(v) * 1.6, dz * eout(v) * 1.5 + 0.08 * math.sin(t * 3 + ph)), (t * 1.5 + ph, t + ph, 0), (eout(clamp01(v * 3)),) * 3)
hopto(bis, 16.3, 16.75, BSN, (25.3, -9.5, 1.24), -math.pi / 2 + 0.5, 0.7, 0.35)
seq(bis, "head", [(16.8, 0, 0, 0), (17.0, -30, 0, 0), (18.75, -35, 0, 0)])
seq(bis, "armL", [(16.8, -20, 0, 0), (17.1, -150, 0, -20), (18.75, -150, 0, -10)]); seq(bis, "armR", [(16.8, -20, 0, 0), (17.1, -150, 0, 20), (18.75, -150, 0, 10)])
sfx(15.5, "tickle"); sfx(15.6, "laugh_m"); sfx(15.75, "rise"); sfx(16.33, "boing"); sfx(17.23, "pop_s"); sfx(17.73, "bubbles"); sfx(17.75, "chime")

# ===== C3 18.75-19.75 Biscuit: "Tickle time!" (low angle, the ice cream truck behind) =====
BC3 = (32.2, -6.7, 0)
stage(18.75, [(bis, BC3, -0.15, "grin")])
talk(bis, 18.86, 19.55, 0.09, 1.9); tickle(bis, 18.8, 19.75, -105, 10)
hopto(bis, 19.2, 19.55, BC3, BC3, -0.15, 0.5)
sparkle("spkC3", 19.3, (BC3[0] + 0.8, BC3[1], 1.5), 0.55)
sfx(18.86, "squeak"); sfx(19.25, "boing_s")

# ===== D1 19.75-22.30 tickle number two... the ice cream man =====
CNT = (TRK[0] + 0.9, TRK[1] - 2.0, 1.56)
stage(19.75, [(ice, ICE_IN, 0.0, "smile"), (bis, (33.2, -7.2, 0), -0.6, "smug")])
show(handcone, 19.75)
seq(ice, "armR", [(19.75, -60, 0, 0), (20.4, -75, 0, 0), (20.9, -95, 0, 5), (21.4, -85, 0, 0), (22.3, -90, 0, 0)])
seq(ice, "armL", [(19.75, -40, 0, -10), (21.0, -45, 0, -10), (21.6, -150, 0, -20), (21.9, -140, 0, -10), (22.3, -150, 0, -20)])
seq(ice, "head", [(19.75, 0, 0, 0), (20.8, 10, 0, 10), (21.5, 14, 0, -5), (22.3, 16, 0, 0)])
talk(ice, 20.0, 20.9, 0.12, 1.4)
walk(bis, 19.85, 21.0, (33.2, -7.2, 0), (34.6, -6.9, 0), -0.6, 0.17, 22, False, 0.25, 0.05)
hopto(bis, 21.5, 21.93, (34.6, -6.9, 0), (CNT[0] + 0.4, CNT[1] - 0.05, CNT[2]), -0.6, 1.0, 0.0)
set_expr(ice, 21.95, "O")
sfx(20.58, "boop"); sfx(21.6, "boing"); sfx(21.93, "pop"); sfx(21.95, "gasp")

# ===== D2 22.30-25.42 he laughed so hard his whole truck floated away =====
stage(22.3, [(ice, ICE_IN, 0.0, "O"), (bis, (CNT[0] + 0.4, CNT[1] - 0.05, CNT[2]), 0.0, "grin"), (ollie, (30.6, -8.2, 0), face_dir(30.6, -8.2, 34.5, -4), "smile"), (crowd[3], (29.0, -9.0, 0), face_dir(29.0, -9.0, 34.5, -4), "smile")])
show(handcone, 22.3)
tickle(bis, 22.3, 23.3, -60, 11)
laugh(ice, 22.55, 25.42, 1.3, True, "flail", 0.4)
hopto(bis, 23.4, 23.85, (CNT[0] + 0.4, CNT[1] - 0.05, CNT[2]), (33.4, -7.3, 0), 0.0, 0.9, 0.4)
def trk(t):
    u = clamp01((t - 24.15) / 1.3); sh = 0.04 * math.sin(t * 40) * clamp01((t - 22.7) / 0.3) * (t < 24.3)
    return (TRK[0] + 2.0 * ein(u) + sh, TRK[1], 6.5 * (eio(u) * 0.6 + ein(u) * 0.4) - 0.12 * math.sin(math.pi * clamp01((t - 24.0) / 0.2)))
for f in frames(22.3, 25.42):
    t = tt(f); u = clamp01((t - 24.15) / 1.3)
    dkey(truck, f, trk(t), (math.radians(4 * math.sin(t * 2.3) * u), math.radians(-6 * u + 1.2 * math.sin(t * 30) * (0.7 < t - 22.0 < 2.3)), math.radians(5 * u)), (1, 1, 1))
for q, d in ((ollie, 0.0), (crowd[3], 0.08)):
    set_expr(q, 24.25 + d, "O")
    seq(q, "head", [(22.3, 0, 0, 0), (24.0 + d, 0, 0, 0), (24.6 + d, -22, 0, 0), (25.42, -30, 0, 0)])
    seq(q, "armL", [(22.3, 0, 0, 0), (24.2 + d, 0, 0, 0), (24.4 + d, -100, 0, -30), (25.42, -95, 0, -25)]); seq(q, "armR", [(22.3, 0, 0, 0), (24.2 + d, 0, 0, 0), (24.4 + d, -100, 0, 30), (25.42, -95, 0, 25)])
    bkey(q, 24.2 + d); bkey(q, 24.3 + d, 0.06, 1.05, -6); bkey(q, 24.5 + d, 0, 0.97, -4); bkey(q, 24.7 + d, 0, 1.0, -3)
sfx(22.4, "tickle"); sfx(22.61, "laugh_m"); sfx(23.5, "boing_s"); sfx(24.2, "rise"); sfx(24.44, "whoosh"); sfx(24.9, "horn")

# ===== E1 25.42-27.05 tickle number three... Grandma (porch, rocking and knitting) =====
GP = (PORCH[0], PORCH[1], 0.24)
stage(25.42, [(gma, GP, 0.0, "smile"), (bis, (GP[0] + 1.6, GP[1] - 1.4, 0.24), -0.9, "smug")])
sit(gma, 25.42); show(chair, 25.42)
def knit(p, t0, t1, amp=1.0):
    for f in frames(t0, t1):
        t = tt(f); s = math.sin(2 * math.pi * 2.2 * t)
        kf(p["armL"], f, "rotation_euler", R(-62 + 8 * s * amp, 0, -22)); kf(p["armR"], f, "rotation_euler", R(-62 - 8 * s * amp, 0, 22))
def rock(p, t0, t1, loc, amp=5.0, rz=0.0, zfn=None):
    for f in frames(t0, t1):
        t = tt(f); z = zfn(t) if zfn else 0
        dkey(p["root"], f, (loc[0], loc[1], loc[2] + z), (math.radians(amp * math.sin(2 * math.pi * 0.55 * t)), 0, rz))
knit(gma, 25.42, 27.05); rock(gma, 25.42, 27.05, GP)
seq(gma, "head", [(25.42, 16, 0, 0), (27.05, 16, 0, 0)])
hopto(bis, 25.6, 26.05, (GP[0] + 1.6, GP[1] - 1.4, 0.24), (GP[0] + 0.85, GP[1] - 0.35, 1.2), -0.9, 0.7, -0.5)
tickle(bis, 26.15, 27.05, -65, 11)
set_expr(gma, 26.7, "O"); set_expr(gma, 26.85, "grin"); talk(gma, 26.85, 27.0, 0.07, 1.4)
laughshake(gma, 26.82, 27.05, 0.6)
sfx(26.0, "boing_s"); sfx(26.2, "tickle"); sfx(26.82, "giggle_o")

# ===== E2 27.05-30.25 she floated over the rooftops... and kept knitting =====
stage(27.05, [(gma, GP, 0.0, "grin"), (bis, (GP[0] + 0.85, GP[1] - 0.35, 1.2), -0.5, "grin")])
sit(gma, 27.05); show(chair, 27.05)
gz = lambda t: 0 if t < 27.3 else 9.4 * eio(clamp01((t - 27.3) / 2.1)) + 0.25 * math.sin((t - 27.3) * 2.0) * clamp01((t - 27.3) / 0.5)
for f in frames(27.05, 30.25):
    t = tt(f); dkey(gma["root"], f, (GP[0] + 1.2 * eio(clamp01((t - 27.3) / 2.6)), GP[1] + 0.5 * eio(clamp01((t - 27.3) / 2.6)), GP[2] + gz(t)), (math.radians(5 * math.sin(2 * math.pi * 0.55 * t)), math.radians(3 * math.sin(t * 1.3)), 0))
knit(gma, 27.05, 30.25)
laughshake(gma, 27.05, 28.6, 0.6); talk(gma, 27.1, 28.3, 0.08, 1.4)
set_expr(gma, 28.6, "smile")
seq(gma, "head", [(27.05, 10, 0, 0), (28.6, 10, 0, 0), (29.0, 18, 0, 0), (29.6, 22, 0, -8), (30.25, 20, 0, 6)])
hopto(bis, 27.5, 27.95, (GP[0] + 0.85, GP[1] - 0.35, 1.2), (GP[0] + 1.6, GP[1] - 1.6, 0.24), -0.5, 0.6, -0.2)
seq(bis, "head", [(28.0, 0, 0, 0), (28.4, -35, 0, 0), (30.25, -45, 0, 0)])
seq(bis, "armL", [(28.0, 0, 0, 0), (28.3, -160, 0, -20), (28.6, -140, 0, -10), (28.9, -160, 0, -20), (30.25, -150, 0, -15)])
seq(bis, "armR", [(28.0, 0, 0, 0), (28.3, -160, 0, 20), (28.6, -140, 0, 10), (28.9, -160, 0, 20), (30.25, -150, 0, 15)])
sparkle("spkE2", 29.6, (GP[0] + 1.0, GP[1] - 0.6, GP[2] + 10.6), 0.7)
sfx(27.1, "giggle_o"); sfx(27.37, "rise"); sfx(28.49, "whoosh_s"); sfx(29.58, "knit"); sfx(29.7, "chime")

# ===== F1 30.25-31.85 then the giggles stopped (sky darkens, everyone looks) =====
OF = (29.0, 0.9, 0); BF = (30.4, 0.5, 0)
stage(30.25, [(ollie, OF, 0.1, "grin"), (bis, BF, -0.1, "grin"), (crowd[3], (27.2, 1.8, 2.4), 0.2, "grin"), (crowd[0], (32.4, 1.9, 3.2), -0.2, "grin")])
setl(30.25, *LIT); setl(31.2, *DARK)
laughshake(ollie, 30.25, 30.95, 0.5); laughshake(bis, 30.25, 30.95, 0.5)
for q, z0, sd in ((crowd[3], 2.4, 0.3), (crowd[0], 3.2, 1.1)):
    q0 = [s for s in [(crowd[3], (27.2, 1.8)), (crowd[0], (32.4, 1.9))] if s[0] is q][0][1]
    fly(q, 30.25, 31.85, lambda t, q0=q0, z0=z0: (q0[0], q0[1], z0 if t < 31.0 else z0 - 0.7 * eio(clamp01((t - 31.0) / 0.85))), 0.0, 4, sd)
    set_expr(q, 31.05, "worried"); dangle(q, 30.25, 31.85, 0.6, sd)
for q, d in ((ollie, 0.0), (bis, 0.06)):
    set_expr(q, 30.95 + d, "neutral"); set_expr(q, 31.36 + d, "worried")
    seq(q, "head", [(30.25, 0, 0, 0), (31.18 + d, 4, 0, 0), (31.3 + d, -6, 0, -55), (31.42 + d, -6, 0, -46), (31.85, -6, 0, -48)])
    turnto(q, 31.36 + d, 31.85, OF if q is ollie else BF, 0.1 if q is ollie else -0.1, -0.5)
    bkey(q, 31.25 + d); bkey(q, 31.34 + d, 0, 0.9); bkey(q, 31.45 + d, 0.05, 1.06); bkey(q, 31.6 + d, 0, 1.0)
sfx(31.0, "dark"); sfx(31.34, "thud"); sfx(31.4, "rumble_s")

# ===== F2 31.85-35.05 Doctor Frown rolled in on his giant Grump Machine (low angle) =====
GM = (40.5, -2.5, 0)
stage(31.85, [(doc, DOC_ON, -math.pi / 2, "angry")])
setl(31.85, *DARK)
gx = lambda t: 64.0 - (64.0 - GM[0]) * (0.0 if t < 31.85 else eout(clamp01((t - 31.85) / 2.5)))
for f in frames(31.85, 35.05):
    t = tt(f); dkey(grump, f, (gx(t), GM[1], 0.05 * abs(math.sin(t * 14)) * (t < 34.3)), (0, 0, 0), (1, 1, 1))
    k = 0 if t < 34.3 else math.exp(-5 * (t - 34.3)) * math.sin(11 * (t - 34.3))
    dkey(gb, f, (0, 0, 0), (0, math.radians(-5 * k), 0), (1, 1, 1))
seq(doc, "armL", [(31.85, -20, 0, 20), (33.3, -20, 0, 20), (33.6, -100, 0, 30), (34.45, -105, 0, 30), (35.05, -100, 0, 30)])
seq(doc, "armR", [(31.85, -60, 0, -10), (35.05, -60, 0, -10)])
seq(doc, "head", [(31.85, -8, 0, 0), (34.2, -8, 0, 0), (34.45, -14, 0, 18), (35.05, -14, 0, 14)])
set_expr(doc, 34.4, "smug")
for f in [F(30.0), F(34.29)]: GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4; GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
for f in frames(34.3, 34.9):
    t = tt(f); g = 4 + 8 * math.exp(-6 * (t - 34.3))
    GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = g; GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
sfx(31.9, "engine"); sfx(32.67, "rumble_s"); sfx(34.3, "brake"); sfx(34.46, "sting")

# ===== F3 35.05-39.80 "No more laughing! Everyone stays on the ground... forever!" =====
stage(35.05, [(doc, DOC_ON, -math.pi / 2, "angry")])
for f in frames(35.05, 39.8): dkey(grump, f, GM, (0, 0, 0), (1, 1, 1))
talk(doc, 35.25, 39.45, 0.11, 1.7)
seq(doc, "armR", [(35.05, -40, 0, -10), (35.7, -40, 0, -10), (35.86, -95, 0, -5), (36.4, -92, 0, -5), (36.6, -150, 0, -40), (37.7, -145, 0, -35), (38.0, -45, 0, -10), (38.14, -30, 0, -5), (38.7, -120, 0, 0), (38.83, -20, 0, 0), (39.8, -25, 0, 0)])
seq(doc, "armL", [(35.05, -30, 0, 10), (36.4, -30, 0, 10), (36.6, -150, 0, 40), (37.7, -145, 0, 35), (38.0, -40, 0, 10), (39.8, -40, 0, 10)])
seq(doc, "head", [(35.05, -10, 0, 0), (35.86, -4, 0, 0), (36.61, -14, 0, 10), (37.4, -14, 0, -10), (38.14, 12, 0, 0), (38.8, -6, 0, 0), (39.8, -10, 0, 0)])
bkey(doc, 35.7); bkey(doc, 35.86, 0, 1.04, 6); bkey(doc, 36.2, 0, 1.0, 3); bkey(doc, 38.7, 0, 1.0, 0); bkey(doc, 38.78, 0.1, 1.06, -4); bkey(doc, 38.88, -0.05, 0.9, 8); bkey(doc, 39.1, 0, 1.0, 3)
set_expr(doc, 38.83, "angry")
for f in frames(38.83, 39.8):
    t = tt(f); k = math.exp(-6 * (t - 38.83)) * math.sin(16 * (t - 38.83))
    dkey(gb, f, (0, 0, 0.06 * k), (math.radians(1.5 * k), 0, 0), (1, 1, 1)); dkey(funnel, f, None, (0, 0, (t - 38.83) * 5), (1 + 0.1 * k, 1 + 0.1 * k, 1))
sfx(35.86, "sting_s"); sfx(38.83, "clank"); sfx(38.85, "sting_big"); sfx(39.0, "vacuum_on")

# ===== G1 39.80-42.33 his machine sucked every giggle out of town =====
FUN_W = (GM[0] + 1.6, GM[1], 5.5 + 1.4)
spotsG = [(ollie, (31.6, 1.2, 0), -0.6, "grin"), (bis, (32.9, 0.8, 0), -0.6, "grin"), (KIDS[0], (29.6, 1.7, 1.6), -0.3, "grin"), (BIG, (35.0, 1.8, 0), -0.4, "grin"), (crowd[0], (33.5, -7.0, 0), -2.6, "grin"), (crowd[5], (31.0, -7.4, 0), -2.3, "grin")]
stage(39.8, spotsG)
for f in frames(39.8, 42.33): t = tt(f); dkey(grump, f, GM, (0, 0, 0), (1, 1, 1)); dkey(funnel, f, None, (0, 0, (t - 38.83) * 5), (1, 1, 1))
fly(KIDS[0], 39.8, 42.33, lambda t: (29.6, 1.7, 1.6 if t < 40.5 else 1.6 * (1 - eio(clamp01((t - 40.5) / 1.0)))), -0.3, 4, 0.7)
for i, (q, *_r) in enumerate(spotsG):
    laughshake(q, 39.8, 40.6 + 0.12 * i, 0.5)
    set_expr(q, 40.6 + 0.12 * i, "worried")
    seq(q, "head", [(39.8, 0, 0, 0), (40.5 + 0.1 * i, 0, 0, 0), (40.75 + 0.1 * i, -8, 0, 0), (42.33, -12, 0, 0)])
GS = [((31.6, 1.2, 2.6), 0), ((32.9, 0.8, 1.2), 1), ((29.6, 1.7, 3.2), 2), ((35.0, 1.8, 3.0), 3), ((33.5, -7.0, 2.6), 4), ((31.0, -7.4, 2.6), 5)]
gig_dense = []
for f in frames(39.8, 42.33):
    t = tt(f); dkey(gig, f, (0, 0, 0), None, (1, 1, 1))
    for k, (o, off, ph) in enumerate(GIGS):
        src = Vector(GS[k % 6][0]) + Vector((math.sin(k) * 0.6, math.cos(k) * 0.4, (k // 6) * 0.5))
        t0 = 40.45 + 0.06 * k; u = clamp01((t - t0) / 1.2)
        if t < t0: dkey(o, f, src, None, (0.001,) * 3); continue
        sw = 1.4 * math.sin(math.pi * u); p_ = src.lerp(Vector(FUN_W), ein(u) * 0.7 + u * 0.3) + Vector((sw * math.cos(k + 6 * u), sw * math.sin(k + 6 * u), 1.5 * math.sin(math.pi * u)))
        dkey(o, f, tuple(p_), (0, 0, 0), ((max(0.001, eback(clamp01((t - t0) / 0.2), 2) * (1 - u ** 4))),) * 3)
for k in range(6): sfx(40.45 + 0.36 * k, "pop_s")
sfx(40.45, "vacuum"); sfx(41.98, "slurp")

# ===== G2 42.33-45.00 even the ice cream truck came crashing down =====
stage(42.33, [(ollie, (30.2, -7.2, 0), face_dir(30.2, -7.2, 29.0, -3.4), "worried"), (bis, (31.0, -7.7, 0), face_dir(31.0, -7.7, 29.0, -3.4), "worried"), (ice, ICE_IN, 0.0, "worried")])
show(handcone, 42.33, False)
TZ = lambda t: 15.0 * (1 - ein(clamp01((t - 43.15) / 0.9)))
for f in frames(42.33, 45.0):
    t = tt(f)
    if t < 43.15: dkey(truck, f, OFF, (0, 0, 0), (1, 1, 1)); continue
    if t < 44.05: dkey(truck, f, (TRK_DOWN[0], TRK_DOWN[1], TZ(t)), (math.radians(6 * math.sin(t * 5)), math.radians(-8), math.radians(8 * (t - 43.15))), (1, 1, 1)); continue
    u = t - 44.05; k = math.exp(-5 * u) * math.cos(13 * u); hb = 0.6 * abs(math.sin(u * 7)) * math.exp(-6 * u)
    dkey(truck, f, (TRK_DOWN[0], TRK_DOWN[1], hb), (math.radians(2 * k), math.radians(-3 * k), math.radians(8)), (1 + 0.12 * k, 1 + 0.12 * k, 1 - 0.2 * k))
flail(ice, 43.15, 44.05, 1.0, 0.5, -150, 30, 4); set_expr(ice, 44.1, "O"); set_expr(ice, 44.6, "angry")
burst("dustG2", 44.06, (TRK_DOWN[0], TRK_DOWN[1] - 1.5, 0.3), 1.8, 14, [mat("dust", (0.85, 0.8, 0.72), rough=0.8), PINK, MINT], 0.6, 0.2)
burst("dustG2b", 44.08, (TRK_DOWN[0] - 2, TRK_DOWN[1] + 1.0, 0.3), 1.4, 10, [mat("dust", (0.85, 0.8, 0.72), rough=0.8)], 0.55, 0.2)
for q, d in ((ollie, 0.0), (bis, 0.04)):
    seq(q, "head", [(42.33, -20, 0, 0), (43.0, -30, 0, 0), (43.6, -10, 0, 0), (44.05, 0, 0, 0)])
    set_expr(q, 44.06 + d, "O"); hop(q, 44.08 + d, 0.5 if q is ollie else 0.7, 0.4)
    seq(q, "armL", [(42.33, 0, 0, 0), (44.0, 0, 0, 0), (44.15, -150, 0, -35), (45.0, -140, 0, -30)]); seq(q, "armR", [(42.33, 0, 0, 0), (44.0, 0, 0, 0), (44.15, -150, 0, 35), (45.0, -140, 0, 30)])
sfx(43.2, "whistle"); sfx(44.05, "crash"); sfx(44.1, "thud"); sfx(44.45, "boing_big")

# ===== H1 45.00-47.22 then Biscuit climbed up onto the machine... (Doctor doesn't notice) =====
B_H1 = [(38.6, -5.4, 0), (40.2, -4.35, 1.2), (41.3, -3.5, 3.6)]
stage(45.0, [(doc, DOC_ON, -math.pi / 2, "smug"), (bis, B_H1[0], -0.4, "smug")])
for f in frames(45.0, 47.22): t = tt(f); dkey(grump, f, GM, (0, 0, 0), (1, 1, 1)); dkey(funnel, f, None, (0, 0, (t - 38.83) * 5), (1, 1, 1))
seq(doc, "armL", [(45.0, -70, 0, 50), (47.22, -70, 0, 50)]); seq(doc, "armR", [(45.0, -70, 0, -50), (47.22, -70, 0, -50)])
seq(doc, "head", [(45.0, -12, 0, 0), (46.0, -12, 0, 8), (47.22, -12, 0, -6)])
hopto(bis, 45.55, 45.95, B_H1[0], B_H1[1], -0.4, 0.9, 0.3)
hopto(bis, 46.3, 46.8, B_H1[1], B_H1[2], 0.3, 1.5, 0.6)
sfx(45.6, "boing_s"); sfx(45.95, "clank"); sfx(46.35, "boing"); sfx(46.8, "clank")

# ===== H2 47.22-48.25 Biscuit: "Tickle time!" (heroic low angle on top of the machine) =====
stage(47.22, [(bis, B_H1[2], 0.25, "grin"), (doc, DOC_ON, -math.pi / 2, "smug")])
for f in frames(47.22, 48.25): t = tt(f); dkey(grump, f, GM, (0, 0, 0), (1, 1, 1)); dkey(funnel, f, None, (0, 0, (t - 38.83) * 5), (1, 1, 1))
talk(bis, 47.33, 48.0, 0.09, 1.9); tickle(bis, 47.25, 48.25, -110, 10)
hopto(bis, 47.72, 48.05, B_H1[2], B_H1[2], 0.25, 0.55)
seq(doc, "armL", [(47.22, -70, 0, 50)]); seq(doc, "armR", [(47.22, -70, 0, -50)])
sparkle("spkH2", 47.8, (B_H1[2][0] + 0.9, B_H1[2][1] - 0.3, 5.2), 0.7)
sfx(47.33, "squeak"); sfx(47.8, "boing_s"); sfx(47.85, "ding_big")

# ===== H3 48.25-50.85 he tickled Doctor Frown, right on his feet =====
DOCW = (GM[0] - 0.2, GM[1], 3.6)
B_F = (40.05, -3.15, 3.6)
stage(48.25, [(doc, DOC_ON, -math.pi / 2, "smug"), (bis, B_H1[2], 0.25, "smug")])
for f in frames(48.25, 50.85): t = tt(f); dkey(grump, f, GM, (0, 0, 0), (1, 1, 1)); dkey(funnel, f, None, (0, 0, (t - 38.83) * 5), (1, 1, 1))
walk(bis, 48.3, 49.2, B_H1[2], B_F, math.radians(70), 0.15, 22, False, 0.25, 0.05)
for f in frames(49.2, 49.5): u = eio((tt(f) - 49.2) / 0.3); dkey(bis["root"], f, B_F, (0, 0, math.radians(70 + 40 * u)))
tickle(bis, 49.5, 50.85, -70, 12)
seq(doc, "armL", [(48.25, -70, 0, 50), (50.4, -70, 0, 50), (50.6, -40, 0, 20), (50.85, -60, 0, 30)]); seq(doc, "armR", [(48.25, -70, 0, -50), (50.4, -70, 0, -50), (50.6, -40, 0, -20), (50.85, -60, 0, -30)])
seq(doc, "legR", [(48.25, 0, 0, 0), (50.45, 0, 0, 0), (50.56, -35, 0, 0), (50.7, -10, 0, 0), (50.85, -20, 0, 0)])
seq(doc, "head", [(48.25, -12, 0, 0), (50.4, -12, 0, 0), (50.55, 10, 0, 0), (50.85, 16, 0, 0)])
set_expr(doc, 50.5, "O")
bkey(doc, 50.42); bkey(doc, 50.52, 0.1, 1.08); bkey(doc, 50.68, 0, 0.95); bkey(doc, 50.85, 0, 1.0)
sfx(49.5, "tickle"); sfx(50.51, "boing_s"); sfx(50.55, "gasp")

# ===== I1 50.85-55.55 snorted... giggled... laughed his biggest laugh ever (close on the Doctor) =====
stage(50.85, [(doc, DOC_ON, -math.pi / 2, "O")])
for f in frames(50.85, 55.55): t = tt(f); dkey(grump, f, GM, (0, 0, 0), (1, 1, 1)); dkey(funnel, f, None, (0, 0, (t - 38.83) * 5), (1, 1, 1))
set_expr(doc, 51.6, "worried")
seq(doc, "head", [(50.85, 8, 0, 0), (51.6, 6, 0, 0), (51.7, -16, 0, 0), (51.85, 4, 0, 0), (52.6, 0, 0, 0)])
bkey(doc, 51.6); bkey(doc, 51.7, 0.06, 1.06, -6); bkey(doc, 51.85, 0, 0.97, 2); bkey(doc, 52.1, 0, 1.0)
set_expr(doc, 52.8, "smile"); laughshake(doc, 52.8, 53.75, 0.35, -3, 8); talk(doc, 52.85, 53.6, 0.08, 1.2)
seq(doc, "armL", [(50.85, -40, 0, 20), (52.7, -40, 0, 20), (52.9, -60, 0, 35), (53.75, -60, 0, 35)]); seq(doc, "armR", [(50.85, -40, 0, -20), (52.7, -40, 0, -20), (52.9, -60, 0, -35), (53.75, -60, 0, -35)])
laugh(doc, 53.85, 55.55, 1.4, True, "flail", 0.2)
sparkle("spkI1", 54.8, (DOCW[0] - 0.6, DOCW[1] - 0.8, 7.4), 0.8)
sfx(51.7, "snort"); sfx(52.8, "giggle"); sfx(53.88, "laugh_big"); sfx(55.0, "laugh_m")

# ===== I2 55.55-59.70 he floated up, machine and all... every giggle burst back out =====
spotsI = [(ollie, (32.2, -7.8, 0), face_dir(32.2, -7.8, 40.5, -2.5), "worried"), (bis, (33.4, -8.3, 0), face_dir(33.4, -8.3, 40.5, -2.5), "worried"),
          (KIDS[0], (30.7, -8.6, 0), face_dir(30.7, -8.6, 40.5, -2.5), "worried"), (BIG, (34.9, -9.4, 0), face_dir(34.9, -9.4, 40.5, -2.5), "worried"), (doc, DOC_ON, -math.pi / 2, "grin")]
stage(55.55, spotsI)
gz2 = lambda t: 0 if t < 55.8 else 7.5 * eio(clamp01((t - 55.8) / 2.8))
for f in frames(55.55, 59.7):
    t = tt(f); dkey(grump, f, (GM[0], GM[1], gz2(t) + 0.2 * math.sin((t - 55.8) * 2.4) * (t > 56.5)), (math.radians(3 * math.sin(t * 1.7)) * (t > 55.8), math.radians(4 * math.sin(t * 1.3)) * (t > 55.8), 0), (1, 1, 1))
    k = math.exp(-5 * max(0, t - 58.84)) * math.sin(14 * max(0, t - 58.84))
    dkey(funnel, f, None, (0, 0, (t - 38.83) * 5), (1 + 0.35 * k, 1 + 0.35 * k, 1 - 0.25 * k))
laugh(doc, 55.55, 59.7, 1.2, True, "flail", 0.6); dangle(doc, 55.9, 59.7, 0.8)
FUN_I = lambda t: Vector((GM[0] + 1.6, GM[1], gz2(t) + 7.0))
GD = [(30.7, -8.6, 2.0), (32.2, -7.8, 2.6), (33.4, -8.3, 1.2), (34.9, -9.4, 2.8), (26.0, 5.0, 4.0), (38.0, 5.0, 5.0)]
for f in frames(55.55, 59.7):
    t = tt(f); dkey(gig, f, (0, 0, 0), None, (1, 1, 1))
    for k, (o, off, ph) in enumerate(GIGS):
        t0 = 58.82 + 0.015 * k; u = clamp01((t - t0) / 0.85)
        if t < t0: dkey(o, f, tuple(FUN_I(t)), None, (0.001,) * 3); continue
        dst = Vector(GD[k % 6]) + Vector((math.sin(k * 2) * 1.0, math.cos(k) * 0.6, (k // 6) * 0.4))
        p_ = FUN_I(t).lerp(dst, eout(u)) + Vector((0, 0, 3.0 * math.sin(math.pi * u)))
        dkey(o, f, tuple(p_), (0, 0, t * 2), ((eback(clamp01((t - t0) / 0.2), 2) * (1 - 0.6 * clamp01((u - 0.85) / 0.15))),) * 3)
for i, (q, *_r) in enumerate(spotsI[:4]):
    seq(q, "head", [(55.55, -10, 0, 0), (56.0, -20, 0, 0), (57.0, -35, 0, 0), (58.8, -30, 0, 0), (59.3, -5, 0, 0)])
    set_expr(q, 56.1, "O"); set_expr(q, 59.25 + 0.05 * i, "grin")
    laughshake(q, 59.3 + 0.05 * i, 59.7, 0.7)
sparkle("spkI2", 58.86, tuple(FUN_I(58.86) + Vector((0, 0, 0.6))), 1.4)
setl(58.85, *DARK); setl(59.55, *LIT)
sfx(55.83, "rise"); sfx(56.4, "laugh_m"); sfx(57.14, "boing"); sfx(58.84, "pop_huge"); sfx(58.9, "bubbles"); sfx(59.3, "cheer")

# ===== I3 59.70-63.15 "Put me down! This is... actually fun!" =====
GMH = (GM[0], GM[1], 7.6)
stage(59.7, [(doc, DOC_ON, -math.pi / 2, "O")])
for f in frames(59.7, 63.15):
    t = tt(f); dkey(grump, f, (GMH[0] - 0.3 * (t - 59.7), GMH[1], GMH[2] + 0.4 * (t - 59.7) + 0.2 * math.sin((t - 55.8) * 2.4)), (math.radians(3 * math.sin(t * 1.7)), math.radians(4 * math.sin(t * 1.3)), 0), (1, 1, 1))
talk(doc, 59.82, 62.95, 0.1, 1.7)
flail(doc, 59.7, 61.0, 1.0, 0.1, -130, 30, 3.0); dangle(doc, 59.7, 63.15, 1.0, 0.2, 2.2)
set_expr(doc, 60.85, "neutral"); seq(doc, "head", [(59.7, 10, 0, 0), (60.9, 10, 0, 0), (61.2, -6, 0, 18), (61.9, -6, 0, -12), (62.5, -16, 0, 0), (63.15, -18, 0, 0)])
seq(doc, "armL", [(61.0, -40, 0, 20), (61.8, -40, 0, 20), (62.6, -40, 0, 20), (62.72, -175, 0, -30), (63.15, -168, 0, -25)])
seq(doc, "armR", [(61.0, -40, 0, -20), (62.6, -40, 0, -20), (62.72, -175, 0, 30), (63.15, -168, 0, 25)])
set_expr(doc, 62.62, "grin"); laughshake(doc, 62.68, 63.15, 0.9)
bkey(doc, 62.55); bkey(doc, 62.64, 0, 0.88); bkey(doc, 62.75, 0.1, 1.1); bkey(doc, 62.95, 0, 1.0)
sparkle("spkI3", 62.75, (GMH[0] - 0.8, GMH[1] - 0.8, GMH[2] + 6.6), 0.9)
sfx(60.52, "boing_s"); sfx(61.18, "boop"); sfx(62.68, "chime"); sfx(62.75, "laugh_m")

# ===== J1 63.15-66.25 the whole town laughed... and floated, all together =====
spotsJ = [(ollie, (29.6, -0.6, 1.0), 0.05), (bis, (31.1, -1.0, 1.8), -0.1), (gma, (33.4, 0.4, 4.2), -0.2), (ice, ICE_IN, 0.0), (KIDS[0], (27.4, 0.2, 2.2), 0.25), (KIDS[1], (32.0, 1.6, 5.6), -0.1),
          (BIG, (26.0, 1.5, 4.6), 0.3), (crowd[0], (34.4, 1.8, 2.0), -0.3), (crowd[2], (28.6, 2.6, 6.2), 0.15)]
stage(63.15, [(q, l, r, "grin") for q, l, r in spotsJ])
sit(gma, 63.15); show(chair, 63.15)
for f in frames(63.15, 66.25): t = tt(f); dkey(truck, f, (TRK_DOWN[0] + 7.5, 3.2, 2.0 + 1.2 * eio(clamp01((t - 64.8) / 1.5))), (math.radians(3 * math.sin(t)), math.radians(-6), math.radians(-10)), (1, 1, 1))
for i, (q, l, r) in enumerate(spotsJ):
    if q is ice:
        laugh(ice, 63.2, 66.25, 1.0, True, "flail", 1.0); continue
    rise = 1.4 + 0.3 * (i % 3)
    fly(q, 63.15, 66.25, lambda t, l=l, rise=rise: (l[0], l[1], l[2] + 0.15 * (t - 63.15) + rise * eio(clamp01((t - 64.7) / 1.4))), r, 8, i * 0.9)
    if q is gma:
        knit(gma, 63.15, 66.25); laughshake(gma, 63.2, 66.25, 0.6); set_expr(gma, 63.15, "grin"); talk(gma, 63.3, 66.0, 0.09, 1.4)
    else:
        laugh(q, 63.2 + 0.05 * i, 66.25, 1.0, i % 2 == 0, "flail", i * 0.8); dangle(q, 63.2, 66.25, 1.0, i * 0.5)
burst("bstJ1", 64.9, (30.5, -0.2, 5.0), 2.0, 18, GIG + [SPK], 0.9, 0.14)
sparkle("spkJ1", 65.4, (28.6, -0.8, 3.4), 1.0); sparkle("spkJ1b", 65.6, (32.6, -0.8, 4.6), 0.9)
for f in frames(63.15, 66.25):
    t = tt(f); dkey(gig, f, (0, 0, 0), None, (1, 1, 1))
    for k, (o, off, ph) in enumerate(GIGS[:18]):
        dkey(o, f, (30.5 + off[0] * 0.7 + 0.4 * math.sin(t + ph), off[1] * 0.4 + 0.3 * math.cos(t * 1.3 + ph), 1.5 + off[2] * 0.9 + 0.5 * (t - 63.15)), (0, 0, t + ph), (0.8,) * 3)
    for o, off, ph in GIGS[18:]: dkey(o, f, OFF, None, (0.001,) * 3)
sfx(63.3, "cheer"); sfx(64.16, "laugh_big"); sfx(64.9, "rise"); sfx(64.92, "pop_big"); sfx(65.4, "chime")

# ===== K1 66.25-69.82 Doctor Frown floated so high... he bumped the moon =====
MOONV = Vector(MOONP); CAMK = Vector((33.0, -6.0, 3.0))
HIT = MOONV + (Vector((40.5, -2.5, 12.0)) - MOONV).normalized() * 15.8
stage(66.25, [(doc, DOC_ON, -math.pi / 2, "grin")])
setl(66.25, *LIT)
def gmk(t):
    u = clamp01((t - 66.25) / (68.97 - 66.25)); a = Vector((40.5, -2.5, 12.0))
    if t < 68.97: return a.lerp(HIT, eio(u) * 0.35 + u * 0.65)
    v = t - 68.97; back = (a - HIT).normalized()
    return HIT + back * (4.0 * eout(clamp01(v / 0.6))) + Vector((0, 0, -1.5 * clamp01(v / 0.85) ** 2))
for f in frames(66.25, 69.82):
    t = tt(f); p_ = gmk(t); spin = 0 if t < 68.97 else math.radians(160) * eout(clamp01((t - 68.97) / 0.85))
    dkey(grump, f, tuple(p_), (math.radians(4 * math.sin(t * 1.7)), math.radians(4 * math.sin(t * 1.3)) + spin * 0.3, math.radians(90) + spin), (1, 1, 1))
    k = math.exp(-4 * max(0, t - 68.97)) * math.sin(10 * max(0, t - 68.97))
    dkey(moon, f, MOONP, (math.radians(4 * k), 0, math.radians(3 * k)), (1 + 0.04 * k, 1 + 0.04 * k, 1 - 0.04 * k))
laugh(doc, 66.25, 68.9, 1.0, True, "flail", 0.3)
set_expr(doc, 68.98, "O"); flail(doc, 68.98, 69.82, 1.0, 1.0, -150, 40, 4)
sparkle("spkK1", 68.97, tuple(HIT + (CAMK - HIT).normalized() * 2.0), 3.0)
sfx(66.3, "laugh_m"); sfx(67.2, "whoosh"); sfx(68.97, "bonk"); sfx(69.0, "boing_big")

# ===== K2 69.82-72.20 and the moon... started laughing =====
O_K = (29.7, -3.6, 2.0); B_K = (33.2, -3.4, 2.4)
stage(69.82, [(ollie, O_K, 0.15, "O"), (bis, B_K, -0.2, "O")])
for q, l, sd in ((ollie, O_K, 0.4), (bis, B_K, 1.3)):
    fly(q, 69.82, 72.2, lambda t, l=l: (l[0], l[1], l[2] + 0.1 * (t - 69.82)), (0.15 if q is ollie else -0.2), 3, sd); dangle(q, 69.82, 72.2, 0.5, sd)
    seq(q, "head", [(69.82, -28, 0, 0), (71.0, -30, 0, 0), (71.5, -24, 0, 0), (71.75, -10, 0, -110 if q is ollie else 110), (72.2, -10, 0, -100 if q is ollie else 100)])
vis(MF["sleep"], 71.05, False); vis(MF["laugh"], 71.05, True)
for f in frames(69.82, 72.2):
    t = tt(f); w = clamp01((t - 71.05) / 0.25); ph = 2 * math.pi * 3.2 * (t - 71.05)
    pre = 0.04 * math.sin(math.pi * clamp01((t - 70.85) / 0.2)) * (t < 71.05)
    dkey(moon, f, (MOONP[0], MOONP[1], MOONP[2] + 0.6 * w * abs(math.sin(ph))), (math.radians(3 * w * math.sin(ph)), 0, math.radians(5 * w * math.sin(ph * 0.5))), tuple(1.8 * v for v in (1 - pre + 0.03 * w * math.sin(ph), 1 - pre + 0.03 * w * math.sin(ph), 1 + pre - 0.04 * w * math.sin(ph))))
lm = [o for o in MF["laugh"] if o.name in ("moon_lm", "moon_lt", "moon_ltt")]
for f in frames(71.05, 72.2):
    t = tt(f); s = 1 + 0.35 * math.sin(2 * math.pi * 6 * (t - 71.05))
    for o in lm: o["dense"] = 1; dkey(o, f, None, None, (1, 1, s))
for q in (ollie, bis): set_expr(q, 71.75, "worried"); bkey(q, 71.7); bkey(q, 71.8, 0, 0.9); bkey(q, 71.95, 0, 1.03); bkey(q, 72.1, 0, 1.0)
sfx(70.34, "sting_s"); sfx(71.1, "moon_laugh"); sfx(71.75, "sting_big")
json.dump(sorted(EV, key=lambda e: e["t"]), open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])) if sys.argv[0].endswith(".py") else ".", "events.json"), "w"), indent=0)

# ---------- cameras: (start, end, keys[(t, loc, target)], lens) ----------
MT = tuple(MOONP)
SHOTS = {
    "A1": (0.0, 3.00, [(0, (30.6, -7.4, 2.6), (30.6, 1.0, 2.9)), (1.5, (30.9, -7.1, 2.7), (30.9, 1.0, 3.0)), (3.0, (31.2, -6.9, 2.9), (31.4, 1.0, 3.3))], 26),
    "A2": (3.00, 6.45, [(3.0, (24.6, -6.2, 1.8), (24.6, 1.0, 2.2)), (5.5, (24.7, -6.0, 1.8), (24.8, 1.0, 2.4)), (6.45, (24.8, -5.6, 1.7), (25.1, 1.0, 6.4))], 26),
    "A3": (6.45, 9.30, [(6.45, (16.4, -3.3, 0.4), (16.8, 1.3, 0.75)), (7.8, (18.5, -3.2, 0.38), (18.9, 1.3, 0.72)), (9.3, (20.6, -3.0, 0.36), (20.9, 1.3, 0.72))], 38),
    "B1": (9.30, 12.40, [(9.3, (22.4, -16.4, 2.4), (22.6, -9.8, 2.1)), (12.4, (22.7, -16.0, 2.3), (22.8, -9.8, 2.0))], 28),
    "B2": (12.40, 13.45, [(12.4, (23.6, -11.9, 1.25), (23.75, -9.85, 1.85)), (13.45, (23.65, -11.75, 1.2), (23.75, -9.85, 1.9))], 28),
    "C1": (13.45, 15.45, [(13.45, (24.6, -14.0, 3.1), (24.5, -8.2, 2.1)), (15.45, (24.5, -13.5, 3.0), (24.5, -8.2, 2.1))], 28),
    "C2": (15.45, 18.75, [(15.45, (24.4, -14.4, 2.2), (24.3, -8.4, 2.4)), (16.4, (24.4, -14.6, 2.5), (24.2, -8.4, 4.0)), (18.75, (24.6, -15.0, 2.9), (24.3, -8.6, 4.7))], 26),
    "C3": (18.75, 19.75, [(18.75, (32.0, -9.1, 0.55), (32.3, -6.4, 1.35)), (19.75, (32.05, -8.95, 0.55), (32.3, -6.4, 1.4))], 26),
    "D1": (19.75, 22.30, [(19.75, (34.3, -11.6, 2.5), (34.9, -5.4, 2.1)), (22.3, (34.6, -10.9, 2.5), (35.2, -5.6, 2.3))], 28),
    "D2": (22.30, 25.42, [(22.3, (32.4, -15.2, 2.0), (34.2, -4.5, 2.6)), (24.1, (32.3, -15.5, 2.0), (34.4, -4.5, 3.2)), (25.42, (32.2, -15.9, 2.0), (35.8, -4.5, 6.8))], 30),
    "E1": (25.42, 27.05, [(25.42, (34.8, 0.4, 2.7), (34.8, 3.8, 1.75)), (27.05, (34.85, 0.7, 2.65), (34.8, 3.8, 1.8))], 22),
    "E2": (27.05, 30.25, [(27.05, (33.6, -4.6, 2.2), (34.8, 3.6, 2.4)), (28.0, (33.6, -4.6, 3.4), (35.0, 3.8, 5.6)), (30.25, (34.0, -2.4, 8.0), (35.6, 4.3, 10.4))], 26),
    "F1": (30.25, 31.85, [(30.25, (29.7, -5.0, 2.2), (29.7, 1.0, 2.2)), (31.85, (29.8, -4.6, 2.1), (29.9, 1.0, 2.1))], 26),
    "F2": (31.85, 35.05, [(31.85, (33.4, -1.2, 0.5), (43.0, -2.6, 3.6)), (33.4, (33.6, -1.0, 0.5), (41.8, -2.6, 3.8)), (35.05, (33.8, -0.9, 0.55), (40.6, -2.6, 4.2))], 24),
    "F3": (35.05, 39.80, [(35.05, (35.0, -3.4, 4.3), (40.3, -2.5, 5.7)), (37.4, (35.2, -3.2, 4.3), (40.3, -2.5, 5.7)), (39.8, (34.9, -3.4, 4.2), (40.3, -2.5, 6.0))], 26),
    "G1": (39.80, 42.33, [(39.8, (30.6, -16.5, 6.0), (36.2, -2.0, 3.6)), (42.33, (31.4, -16.0, 6.3), (37.5, -2.0, 4.0))], 22),
    "G2": (42.33, 45.00, [(42.33, (25.2, -13.4, 2.0), (29.4, -3.6, 5.0)), (43.6, (25.3, -13.2, 1.9), (29.4, -3.6, 3.6)), (45.0, (25.4, -12.8, 2.0), (29.2, -3.6, 2.6))], 24),
    "H1": (45.00, 47.22, [(45.0, (39.6, -13.2, 2.8), (40.3, -2.5, 3.2)), (47.22, (39.9, -12.6, 3.1), (40.5, -2.5, 3.6))], 26),
    "H2": (47.22, 48.25, [(47.22, (41.6, -6.6, 3.2), (41.3, -3.5, 4.45)), (48.25, (41.65, -6.45, 3.15), (41.3, -3.5, 4.5))], 28),
    "H3": (48.25, 50.85, [(48.25, (37.2, -6.8, 5.2), (40.4, -2.8, 5.0)), (50.85, (37.5, -6.4, 5.1), (40.3, -2.7, 5.2))], 28),
    "I1": (50.85, 55.55, [(50.85, (37.3, -3.0, 6.3), (40.3, -2.5, 6.15)), (53.8, (37.6, -2.9, 6.25), (40.3, -2.5, 6.2)), (55.55, (37.4, -3.1, 6.3), (40.3, -2.5, 6.3))], 32),
    "I2": (55.55, 59.70, [(55.55, (32.6, -15.0, 2.4), (38.6, -3.5, 5.0)), (57.5, (32.5, -15.3, 2.6), (38.6, -3.5, 8.0)), (59.7, (32.4, -15.6, 2.8), (37.6, -4.0, 8.0))], 22),
    "I3": (59.70, 63.15, [(59.7, (35.3, -5.0, 13.0), (40.0, -2.5, 13.6)), (63.15, (34.9, -5.2, 14.2), (39.0, -2.5, 15.0))], 28),
    "J1": (63.15, 66.25, [(63.15, (32.0, -9.8, 1.8), (30.6, 0.0, 5.0)), (66.25, (32.1, -10.2, 1.9), (30.6, 0.0, 6.4))], 22),
    "K1": (66.25, 69.82, [(66.25, (34.5, 4.0, 9.0), (40.0, -8.0, 14.0)), (67.6, (35.0, 0.0, 12.0), (38.0, -40.0, 28.0)), (69.82, (35.0, -4.0, 14.0), (34.0, -80.0, 42.0))], 34),
    "K2": (69.82, DUR, [(69.82, (31.4, 1.5, 1.2), (31.6, -60.0, 40.0)), (DUR, (31.4, 1.9, 1.15), (31.7, -60.0, 38.5))], 28),
}
