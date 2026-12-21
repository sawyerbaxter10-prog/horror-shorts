# ================= TIMELINE (word-timed) =================
SPX, SPY = SP
PZ = 0.16                     # plate top
def at(o, t, loc, rot=(0, 0, 0), scl=None): dkey(o, F(t), loc, rot, scl)
PROPS = [tw1["root"], tw2["root"], LAD, mega, TRUCK, gull, tumble, pile, fork, bulb]
for o in PROPS: at(o, 0, OFF)
def props(t, **kw):
    """place listed props, send every other prop off-stage at shot start t"""
    m = dict(tw1=tw1["root"], tw2=tw2["root"], lad=LAD, mega=mega, truck=TRUCK, gull=gull, tumble=tumble, pile=pile, fork=fork, bulb=bulb)
    for k, o in m.items():
        if k in kw: v = kw[k]; at(o, t, v[0], v[1] if len(v) > 1 else (0, 0, 0), v[2] if len(v) > 2 else (1, 1, 1))
        else: at(o, t, OFF)

def stage(t, spots):
    used = {id(s[0]) for s in spots}
    for q in CAST:
        if id(q) not in used: put(q, t, OFF)
    for s in spots: stand(s[0], t, s[1], s[2], s[3] if len(s) > 3 else None)

def show(o, t, on=True): dkey(o, F(t), None, None, (1, 1, 1) if on else (0.001, 0.001, 0.001))
def popin(o, t, s=1.0, dur=0.3):
    dkey(o, F(t) - 1, None, None, (0.001,) * 3)
    for f in range(F(t), F(t + dur) + 1):
        u = ((f - 1) / FPS - t) / dur; v = s * eback(u, 2.4); dkey(o, f, None, None, (max(v, 0.001),) * 3)
def tears(p, t, on): vis(p["tears"], t, on)
LAD_ROT = (-LADANG, 0, 0)
TW2_ON = ((SPX, SPY, PZ),)
def ladder_pos(p, s, sc=1.0):
    x, y, z = on_ladder(s); return (x, y, z)
BABY_SEAT = (HC[0], HC[1], SEATZ - 0.39)
def baby_sit(t, expr="smile"):
    stand(baby, t, BABY_SEAT, math.pi, expr); sit(baby, t)

EV = []   # (time, sfx kind)
def sfx(t, k): EV.append(dict(t=round(t, 3), k=k))

# ===== A1 0-4.25 HOOK: Theo teeters on a ladder atop a wobbling sandwich tower =====
props(0, tw2=TW2_ON[0:1] + ((0, 0, 0),), lad=(LADB, LAD_ROT))
last = tw2["layers"][-1][0]
for o, z in tw2["layers"]: show(o, 0)
show(last, 0, False); drop_in(last, tw2["layers"][-1][1] - tw2["layers"][CUTI][1], 2.37, 1.2, 0.18)
stage(0, [(theo, on_ladder(4.3), 0, "worried"), (pip, (SPX + 1.9, SPY - 3.7, 0), face_dir(SPX + 1.9, SPY - 3.7, SPX + 1.8, SPY - 8.8), "grin")])
show(theo_bread, 0); show(theo_bread, 2.3); show(theo_bread, 2.37, False)
seq(theo, "armR", [(0, -165, 0, 10), (1.9, -175, 0, 15), (2.2, -150, 0, 5), (2.37, -120, 0, 0), (2.6, -110, 0, -10)])
seq(theo, "armL", [(0, -120, 0, -5), (2.6, -120, 0, -5), (3.55, -110, 0, -5), (3.75, -175, 25, 0), (4.25, -168, 20, 0)])
seq(theo, "armR", [(3.55, -110, 0, -10), (3.75, -175, -25, 0), (4.25, -168, -20, 0)])
bkey(theo, 0, 0, 1, 0, -6); bkey(theo, 0.6, 0, 1, 0, 7); bkey(theo, 1.2, 0, 1, 0, -6); bkey(theo, 1.8, 0, 1, 0, 5); bkey(theo, 2.4, 0, 1, 0, -3)
set_expr(theo, 2.37, "smile"); set_expr(theo, 3.63, "grin")
popin(theo_sash, 3.63, 1.0); sparkle("spkA1", 3.63, (on_ladder(4.3)[0], on_ladder(4.3)[1] - 0.7, on_ladder(4.3)[2] + 1.7), 1.4)
bkey(theo, 3.5, 0, 1); bkey(theo, 3.63, 0.1, 1.08); bkey(theo, 3.8, 0, 0.95); bkey(theo, 3.95, 0, 1)
show(pip_pk, 0); seq(pip, "armR", [(0, -165, 0, 0), (4.25, -165, 0, 0)]); seq(pip, "armL", [(0, -20, 0, -10), (3.5, -20, 0, -10), (3.75, -170, 15, 0)])
hop(pip, 0.5, 0.5, 0.45); hop(pip, 1.6, 0.5, 0.45); hop(pip, 3.63, 0.9, 0.5)
wobble(tw2["root"], 0, 4.25, 2.5, 4.0, 0.95, loc=(SPX, SPY, PZ))
sfx(0.05, "wobble"); sfx(2.37, "pop"); sfx(3.63, "chime"); sfx(3.63, "pop"); sfx(1.6, "boing_s")

# ===== B1 4.25-6.40 the mayor is a baby =====
props(4.25)
stage(4.25, [(baby, BABY_SEAT, math.pi, "smile")]); sit(baby, 4.25); show(theo_sash, 4.25, False)
seq(baby, "armL", [(4.25, -60, 0, 0), (5.45, -60, 0, 0), (5.6, -150, 20, 0), (5.8, -70, 0, 0), (5.95, -150, 20, 0), (6.15, -70, 0, 0)])
seq(baby, "armR", [(4.25, -60, 0, 0), (5.45, -60, 0, 0), (5.6, -150, -20, 0), (5.8, -70, 0, 0), (5.95, -150, -20, 0), (6.15, -70, 0, 0)])
bkey(baby, 5.5); bkey(baby, 5.67, 0.18, 1.1); bkey(baby, 5.85, 0, 0.9); bkey(baby, 6.0, 0, 1)
set_expr(baby, 5.67, "grin"); sfx(5.67, "squeak")

# ===== B2 6.40-8.12 her sandwich is one cracker =====
baby_sit(6.40, "smile"); show(cracker, 6.40)
seq(baby, "armR", [(6.40, -30, 0, 15), (7.4, -30, 0, 15), (7.65, -175, 0, 0), (8.12, -170, 0, 0)])
seq(baby, "armL", [(6.40, -50, 0, 0), (7.5, -50, 0, 0), (7.7, -120, 0, -20)])
set_expr(baby, 7.65, "grin"); sparkle("spkB2", 7.68, (HC[0] + 0.25, HC[1] + 0.2, 3.95), 0.7)
bkey(baby, 7.5); bkey(baby, 7.65, 0.1, 1.08); bkey(baby, 7.85, 0, 1)
sfx(7.65, "chime")

# ===== B3 8.12-9.62 slow year: a tumbleweed rolls through the empty square =====
baby_sit(8.12, "neutral"); show(cracker, 8.12)
seq(baby, "armR", [(8.12, -80, 0, 0)]); set_expr(baby, 8.7, "O"); set_expr(baby, 9.3, "neutral")
track(tumble, 8.12, 9.62, lambda t: ((38.0 - 12.0 * (t - 8.12) / 1.5 * 1.0, -19.0, 0.55 + 0.35 * abs(math.sin((t - 8.12) * 5.5))), (0, math.radians(-480 * (t - 8.12)), 0), (1, 1, 1)))
sfx(8.2, "wind"); sfx(8.93, "whoosh_s")

# ===== C1 9.62-12.48 me and Pip decided to run =====
props(9.62)
TH_A, TH_B = (8.0, 1.7, 0), (13.6, 1.7, 0); PI_A, PI_B = (8.4, 0.75, 0), (14.0, 0.75, 0)
stage(9.62, [(theo, TH_A, math.pi / 2, "smile"), (pip, PI_A, math.pi / 2, "grin")])
show(pip_pk, 9.62); show(pip_jar, 9.62, False); show(cracker, 9.62, False)
walk(theo, 9.62, 11.85, TH_A, TH_B, math.pi / 2, 0.34)
walk(pip, 9.62, 11.85, PI_A, PI_B, math.pi / 2, 0.27, 34, arms=False, bob=0.12)
seq(pip, "armR", [(9.62, -40, 0, 0), (11.85, -40, 0, 0)])
seq(pip, "armL", [(9.62, 10, 0, 0), (10.95, 10, 0, 0), (11.17, -160, 30, 0), (11.32, -150, 0, 0), (11.47, -165, 35, 0), (11.62, -150, 0, 0), (11.85, -20, 0, 0)])
seq(pip, "head", [(11.0, 0, 0, 0), (11.17, 0, 0, -30), (11.7, 0, 0, -30), (11.9, 0, 0, 0)])
# "run": anticipation crouch, then a heroic hop with fists up
hop(theo, 12.12, 0.55, 0.45); hop(pip, 12.15, 0.75, 0.45)
seq(theo, "armR", [(11.95, 0, 0, 0), (12.05, 20, 0, 0), (12.25, -170, 0, 5), (12.48, -165, 0, 5)])
seq(theo, "armL", [(11.95, 0, 0, 0), (12.05, 20, 0, 0), (12.25, -40, 0, -20)])
seq(pip, "armR", [(12.0, 10, 0, 0), (12.25, -170, -15, 0)]); seq(pip, "armL", [(12.0, 10, 0, 0), (12.25, -170, 15, 0)])
set_expr(theo, 12.17, "grin"); sfx(12.17, "whoosh_s"); sfx(11.17, "pop_s")

# ===== C2 12.48-13.50 Pip: "Extra pickles!" =====
stage(12.48, [(pip, PI_B, face_dir(PI_B[0], PI_B[1], 16.1, -0.6), "grin")])
seq(pip, "armR", [(12.48, -170, -15, 0), (13.5, -170, -15, 0)]); seq(pip, "armL", [(12.48, -60, 0, 0), (12.6, -175, 25, 0), (13.5, -170, 20, 0)])
hop(pip, 12.62, 0.9, 0.5); talk(pip, 12.57, 13.36, 0.1, 2.0)
sfx(12.6, "boing")

# ===== C3 13.50-15.40 Pip says that about everything (Theo turns to us, deadpan) =====
T3, P3 = (13.0, 1.5, 0), (14.3, 1.3, 0)
stage(13.50, [(theo, T3, face_dir(13.0, 1.5, 14.3, 1.3), "neutral"), (pip, P3, face_dir(14.3, 1.3, 13.0, 1.5), "grin")])
show(pip_jar, 13.50); show(pip_pk, 13.50, False)
seq(pip, "armL", [(13.5, -70, 0, 25), (15.4, -70, 0, 25)]); seq(pip, "armR", [(13.5, -70, 0, -25), (15.4, -70, 0, -25)])
talk(pip, 13.6, 14.45, 0.1, 2.0); hop(pip, 13.75, 0.35, 0.35); hop(pip, 14.3, 0.35, 0.35)
seq(theo, "head", [(13.5, 0, 0, 0), (14.3, 0, 0, 0), (14.55, 0, 0, -78), (15.4, 0, 0, -80)])
put(theo, 14.6, T3, face_dir(13.0, 1.5, 14.3, 1.3))
track(theo["root"], 14.6, 15.0, lambda t: (T3, (0, 0, face_dir(13.0, 1.5, 14.3, 1.3) - math.radians(25) * eio((t - 14.6) / 0.4)), None))
seq(theo, "head", [(14.6, 0, 0, -78), (15.0, 0, 0, -55)])
sfx(14.75, "cricket")

# ===== D1 15.40-19.25 try one: ham, cheese, twelve slices of bread =====
props(15.40, tw1=((SPX, SPY, PZ),))
for o, z in tw1["layers"]: show(o, 15.40, False)
DT = [15.55, 16.74, 17.02] + [17.68 + 0.105 * k for k in range(12)]
for (o, z), t in zip(tw1["layers"], DT): drop_in(o, z, t, 1.6, 0.16); sfx(t, "pop" if t < 17.5 else "pop_s")
TD1, PD1 = (SPX - 1.9, SPY - 1.0, 0), (SPX + 1.9, SPY - 1.0, 0)
stage(15.40, [(theo, TD1, math.radians(-15), "smile"), (pip, PD1, math.radians(15), "grin")])
show(pip_jar, 15.40, False); show(pip_pk, 15.40)
k_ = []
for t in DT: k_ += [(t - 0.14, -150, 0, -30), (t - 0.02, -60, 0, -40)]
seq(theo, "armR", [(15.4, -20, 0, 0)] + k_ + [(19.25, -40, 0, -20)])
seq(theo, "armL", [(15.4, -10, 0, 0), (17.6, -10, 0, 0), (17.8, -100, 0, 20), (19.25, -100, 0, 20)])
for t in (16.74, 17.02, 18.0, 18.6): hop(pip, t, 0.4, 0.35)
seq(pip, "armR", [(15.4, -160, 0, 0)]); seq(pip, "armL", [(15.4, -150, 20, 0), (16.6, -150, 20, 0), (16.8, -100, 0, 20), (17.0, -160, 25, 0)])
set_expr(theo, 18.4, "worried")
wobble(tw1["root"], 15.40, 19.25, 0.0, 4.5, 0.8, loc=(SPX, SPY, PZ))

# ===== D2 19.25-21.10 it tips over onto the mailman =====
props(19.25, tw1=((SPX, SPY, PZ),))
for o, z in tw1["layers"]: show(o, 19.25)
MY = SPY + 4.4
stage(19.25, [(theo, TD1, math.radians(-15), "worried"), (pip, PD1, math.radians(15), "O"), (mail, (SPX - 3.6, MY, 0), math.pi / 2, "smile")])
dkey(mail["root"], 1, None, None, (1, 1, 1)); dkey(mail["root"], F(20.54) - 1, None, None, (1, 1, 1))
walk(mail, 19.25, 20.54, (SPX - 2.8, MY, 0), (SPX + 0.9, MY, 0), math.pi / 2, 0.32, 26, ease=0.15)
PIV_L, PIV_W = Vector((0, 1.15, 0)), Vector((SPX, SPY + 1.15, PZ))
def tip(t):
    if t < 19.75: a = math.radians(4.5) * math.sin(2 * math.pi * t / 0.8)
    elif t < 19.95: a = math.radians(5) * eio((t - 19.75) / 0.2)
    elif t < 20.54: a = math.radians(5) - math.radians(95) * ein((t - 19.95) / 0.59)
    elif t < 20.66: a = math.radians(-90) + math.radians(7) * math.sin(math.pi * (t - 20.54) / 0.12)
    else: a = math.radians(-90)
    rot = Euler((a, 0, 0)); loc = PIV_W - rot.to_matrix() @ PIV_L
    return (tuple(loc), (a, 0, 0), None)
track(tw1["root"], 19.25, 21.10, tip)
track(mail["root"], 20.54, 21.10, lambda t: ((SPX + 0.9, MY, 0), (0, 0, math.pi / 2), (1.25, 1.25, 0.4)))
set_expr(mail, 20.3, "O"); seq(mail, "head", [(20.2, 0, 0, 0), (20.4, -25, 0, 30)])
seq(theo, "armL", [(19.25, -10, 0, 0), (20.3, -10, 0, 0), (20.5, -110, 0, -20)]); seq(theo, "armR", [(19.25, -10, 0, 0), (20.3, -10, 0, 0), (20.5, -110, 0, 20)])
set_expr(theo, 20.54, "O"); seq(pip, "armL", [(19.25, 0, 0, 0), (20.4, 0, 0, 0), (20.6, -160, 0, 40)]); seq(pip, "armR", [(19.25, 0, 0, 0), (20.4, 0, 0, 0), (20.6, -160, 0, -40)])
sfx(19.75, "creak"); sfx(20.15, "whoosh"); sfx(20.54, "crash")

# ===== D3 21.10-22.75 he delivered it anyway =====
props(21.10, tw1=((SPX, SPY, PZ), (math.radians(-90), 0, 0)))
at(tw1["root"], 21.10, tuple(PIV_W - Euler((math.radians(-90), 0, 0)).to_matrix() @ PIV_L), (math.radians(-90), 0, 0))
MD = (MB[0] + 0.85, MB[1], 0)
stage(21.10, [(mail, MD, -math.pi / 2, "smile")]); dkey(mail["root"], F(21.10), None, None, (1, 1, 1)); vis([mail_bread], 21.10, True); vis([mail_bread], 22.75, False)
show(mail_slice, 21.10); show(mail_slice, 21.55); show(mail_slice, 21.6, False)
seq(mail, "armR", [(21.10, -60, 0, 0), (21.3, -70, 0, 0), (21.42, -95, 0, 0), (21.6, -90, 0, 0), (21.9, -20, 0, 0)])
track(mail["root"], 21.95, 22.3, lambda t: (MD, (0, 0, -math.pi / 2 - (math.pi / 2) * eio((t - 21.95) / 0.35)), None))
seq(mail, "head", [(21.8, 0, 0, 0), (21.98, 0, 0, -45), (22.3, 0, 0, 0)])
seq(mail, "armL", [(21.10, 0, 0, 0), (22.05, 0, 0, 0), (22.25, -150, 0, 30), (22.45, -140, 0, 30), (22.75, -150, 0, 30)])
set_expr(mail, 22.06, "grin"); sfx(21.42, "slide"); sfx(22.1, "ding")

# ===== E1 22.75-24.98 try two: we climbed a ladder =====
props(22.75, tw2=((SPX, SPY, PZ),), lad=(LADB, LAD_ROT))
for o, z in tw2["layers"]: show(o, 22.75)
stage(22.75, [(theo, on_ladder(0), math.pi, "smile"), (pip, (SPX - 1.6, SPY - 3.7, 0), face_dir(SPX - 1.6, SPY - 3.7, SPX, SPY - 2.6), "grin")])
show(pip_pk, 22.75); show(pip_jar, 22.75, False)
def climb(t):
    s = 4.3 * eio((t - 22.85) / 1.55); return (on_ladder(s), (0, 0, math.pi), None)
track(theo["root"], 22.75, 24.98, climb)
for f in range(F(22.75), F(24.98) + 1):
    t = (f - 1) / FPS; w = 1.0 if 22.85 < t < 24.4 else 0.0
    if 24.4 <= t < 24.6: w = 1 - (t - 24.4) / 0.2
    ph = (t - 22.85) / 0.3 * math.pi; s_ = math.sin(ph) * w
    for part, v in (("armL", (-135 + 30 * s_, 0, 0)), ("armR", (-135 - 30 * s_, 0, 0)), ("legL", (-35 - 30 * s_ * 1 if w else -10, 0, 0)), ("legR", (-35 + 30 * s_ if w else -10, 0, 0))):
        p_ = theo[part]; p_.rotation_euler = R(*v); p_.keyframe_insert("rotation_euler", frame=f)
seq(theo, "head", [(22.75, -15, 0, 0), (24.98, -20, 0, 0)])
for k in range(6): sfx(23.0 + 0.27 * k, "clank")
sfx(24.46, "pop_s")

# ===== E2 24.98-25.95 Pip: "Extra pickles!" =====
PE2 = (SPX - 1.5, SPY - 3.7, 0)
stage(24.98, [(pip, PE2, face_dir(PE2[0], PE2[1], SPX - 0.3, SPY - 6.2), "grin"), (theo, on_ladder(4.3), math.pi, "smile")])
seq(theo, "armL", [(24.98, -120, 0, 0)]); seq(theo, "armR", [(24.98, -120, 0, 0)])
seq(pip, "armR", [(24.98, -90, 0, 0), (25.1, -175, -10, 0)]); seq(pip, "armL", [(24.98, -30, 0, 0), (25.12, -170, 20, 0)])
hop(pip, 25.08, 0.8, 0.45); talk(pip, 25.07, 25.86, 0.1, 2.0); sfx(25.1, "boing")

# ===== E3 25.95-28.28 a seagull stole the whole top half =====
stage(25.95, [(theo, on_ladder(4.3), 0, "grin"), (pip, PE2, face_dir(PE2[0], PE2[1], SPX, SPY), "grin")])
track(theo["root"], 26.68, 27.2, lambda t: (on_ladder(4.3), (0, 0, math.radians(-150) * eio((t - 26.68) / 0.5)), None))
ZC = tw2["layers"][CUTI][1]; TOPZ = PZ + TW2H
GRAB = Vector((SPX + 0.1, SPY, TOPZ + 0.55))
def gpos(t):
    if t < 26.59:
        u = eout((t - 25.95) / 0.64); a = Vector((SPX + 9.0, SPY + 1.5, 10.0))
        p_ = a.lerp(GRAB, u); p_.z += -1.5 * math.sin(math.pi * u) * 0.0; return p_
    u = ein((t - 26.59) / 1.7) * 0.75 + 0.25 * ((t - 26.59) / 1.7)
    return GRAB.lerp(Vector((SPX - 13.0, SPY + 3.0, 14.5)), u) + Vector((0, 0, 0.6 * math.sin(math.pi * clamp01((t - 26.59) / 0.5))))
track(gull, 25.95, 28.28, lambda t: (tuple(gpos(t)), (0, math.radians(8 * math.sin(t * 6)), math.radians(6) if t > 26.59 else 0), (1.2, 1.2, 1.2)))
for f in range(F(25.95), F(28.28) + 1):
    t = (f - 1) / FPS; a = math.radians(40 * math.sin(2 * math.pi * t / 0.3))
    for i, wp in enumerate(GW): wp.rotation_euler = (a * (1 if i else -1), 0, 0); wp.keyframe_insert("rotation_euler", frame=f)
at(t2top, 25.95, (0, 0, ZC))
track(t2top, 26.59, 28.28, lambda t: (tuple(gpos(t) - Vector((SPX, SPY, PZ)) - Vector((0, 0, TW2H - ZC + 0.55))), (0, 0, math.radians(-25) * eio((t - 26.6) / 1.5)), None))
at(tw2["root"], 25.95, (SPX, SPY, PZ))
seq(theo, "armL", [(25.95, 0, 95, 0), (26.5, 0, 95, 0), (26.7, -175, 20, 0), (28.28, -170, 20, 0)]); seq(theo, "armR", [(25.95, 0, -95, 0), (26.5, 0, -95, 0), (26.75, -160, -20, 0)])
seq(theo, "head", [(25.95, 0, 0, 0), (26.55, 0, 0, 0), (26.7, -20, 0, -60), (27.0, -35, 0, -30), (28.28, -40, 0, -20)])
set_expr(theo, 26.6, "O"); set_expr(theo, 27.6, "worried")
sfx(26.23, "squawk"); sfx(26.0, "whoosh"); sfx(26.59, "snatch"); sfx(27.1, "whoosh_s")

# ===== F1 28.28-30.30 try three: a trampoline =====
props(28.28, tw2=((SPX, SPY, PZ),))
at(t2top, 28.28, (0, 0, ZC))
TF1 = (SPX - 1.6, SPY - 2.2, 0)
stage(28.28, [(theo, TF1, math.radians(-50), "smile"), (pip, (TRP[0], TRP[1], TRZ), math.radians(-20), "grin")])
show(pip_pk, 28.28, False); show(pip_jar, 28.28)
LAND = [28.58, 29.18, 29.73]
def bounce(t):
    if t < LAND[0]: u = (t - 28.28) / (LAND[0] - 28.28); z = 1.1 * (1 - u * u)
    elif t < LAND[1]: u = (t - LAND[0]) / (LAND[1] - LAND[0]); z = 1.5 * 4 * u * (1 - u)
    elif t < LAND[2]: u = (t - LAND[1]) / (LAND[2] - LAND[1]); z = 1.6 * 4 * u * (1 - u)
    elif t < 29.88: z = -0.25 * math.sin(math.pi * (t - LAND[2]) / 0.15)
    else: z = 9.0 * eout((t - 29.88) / 0.9) * 1.0
    return ((TRP[0], TRP[1], TRZ + z), (0, 0, math.radians(-20)), None)
track(pip["root"], 28.28, 30.30, bounce)
for t in LAND[:2]: bkey(pip, t - 0.06); bkey(pip, t, 0, 0.8); bkey(pip, t + 0.08, 0, 1.1); bkey(pip, t + 0.18, 0, 1)
bkey(pip, 29.66); bkey(pip, 29.8, 0, 0.62); bkey(pip, 29.95, 0, 1.25); bkey(pip, 30.2, 0, 1.05)
seq(pip, "armL", [(28.28, -150, 20, 0), (29.7, -150, 20, 0), (29.8, -40, 0, 0), (30.0, -175, 15, 0)]); seq(pip, "armR", [(28.28, -150, -20, 0), (29.7, -150, -20, 0), (29.8, -40, 0, 0), (30.0, -175, -15, 0)])
seq(pip, "legL", [(28.28, -10, 0, 0)]); seq(pip, "legR", [(28.28, 10, 0, 0)])
set_expr(pip, 29.8, "O")
seq(theo, "head", [(28.28, 0, 0, 0), (29.8, 0, 0, 0), (30.1, -30, 0, 0)])
set_expr(theo, 29.9, "O")
for t in LAND[:2]: sfx(t, "boing_s")
sfx(29.73, "boing_big")

# ===== F2 30.30-32.95 he bounced so high he landed on the roof =====
stage(30.30, [(pip, (TRP[0], TRP[1], TRZ + 9), math.radians(-20), "O")])
LANDP = (CAFE[0] + 0.8, CAFE[1] - 0.6, ROOFZ - 0.555)
def fly(t):
    a = (TRP[0], TRP[1], TRZ + 9.0); pk = 31.35
    if t < pk: u = eout((t - 30.30) / (pk - 30.30)); z = a[2] + (15.5 - a[2]) * u
    else: u = ein((t - pk) / (32.66 - pk)); z = 15.5 + (LANDP[2] - 15.5) * u
    w = eio((t - 30.30) / (32.66 - 30.30))
    x = a[0] + (LANDP[0] - a[0]) * w; y = a[1] + (LANDP[1] - a[1]) * w
    if t >= 32.66:
        x, y, z = LANDP; z += 0.25 * math.sin(math.pi * clamp01((t - 32.66) / 0.18)) * (t < 32.84)
    spin = math.radians(-360) * eio((t - 30.45) / 1.95)
    rz = math.radians(-20) + (math.pi / 2 - math.radians(-20)) * eio((t - 31.8) / 0.8)
    return ((x, y, z), (spin, 0, rz), None)
track(pip["root"], 30.30, 32.95, fly)
seq(pip, "armL", [(30.3, -175, 15, 0), (31.3, -175, 40, 0), (32.6, -160, 30, 0), (32.66, -40, 0, 0)]); seq(pip, "armR", [(30.3, -175, -15, 0), (31.3, -175, -40, 0), (32.6, -160, -30, 0), (32.66, -40, 0, 0)])
seq(pip, "legL", [(30.3, 0, 0, 0), (31.0, -40, 0, 0), (32.4, -40, 0, 0), (32.66, -88, 0, 0)]); seq(pip, "legR", [(30.3, 0, 0, 0), (31.0, 20, 0, 0), (32.4, 20, 0, 0), (32.66, -88, 0, 0)])
bkey(pip, 32.6); bkey(pip, 32.66, 0, 0.7); bkey(pip, 32.8, 0, 1.1); bkey(pip, 32.95, 0, 1)
sfx(30.4, "boing_big"); sfx(30.6, "whoosh"); sfx(32.66, "thud")

# ===== F3 32.95-34.95 ...still holding the pickles =====
stage(32.95, [(pip, LANDP, math.pi / 2, "O")]); sit(pip, 32.95)
show(pip_jar, 32.95)
for f in range(F(32.95), F(33.95) + 1):
    t = (f - 1) / FPS; w = 1 - eio((t - 32.95) / 1.0)
    pip["head"].rotation_euler = (math.radians(10 * math.sin(t * 13) * w), math.radians(14 * math.cos(t * 13) * w), 0); pip["head"].keyframe_insert("rotation_euler", frame=f)
seq(pip, "armL", [(32.95, -40, 0, 0), (33.9, -40, 0, 0), (34.2, -178, 10, 0), (34.95, -172, 10, 0)]); seq(pip, "armR", [(32.95, -40, 0, 0), (33.95, -40, 0, 0), (34.25, -150, -30, 0)])
set_expr(pip, 33.95, "grin"); sparkle("spkF3", 34.25, (LANDP[0] + 0.2, LANDP[1], LANDP[2] + 2.6), 0.8)
bkey(pip, 34.1); bkey(pip, 34.22, 0.12, 1.08); bkey(pip, 34.4, 0, 1)
sfx(33.0, "tweet"); sfx(34.2, "chime")

# ===== G1 34.95-36.50 then the music stopped =====
props(34.95, tw2=((SPX, SPY, PZ),))
TG, PG = (SPX - 1.5, SPY - 2.2, 0), (SPX + 0.3, SPY - 2.5, 0)
stage(34.95, [(theo, TG, 0, "grin"), (pip, PG, 0, "grin")])
show(pip_jar, 34.95, False); show(pip_pk, 34.95)
for i, t in enumerate([35.0, 35.25, 35.5, 35.75]):
    s = 1 if i % 2 else -1
    seq(theo, "armL", [(t, -150 if s > 0 else -40, 20, 0)]); seq(theo, "armR", [(t, -40 if s > 0 else -150, -20, 0)])
    seq(pip, "armL", [(t, -40 if s > 0 else -160, 20, 0)]); seq(pip, "armR", [(t, -160 if s > 0 else -40, -20, 0)])
    bkey(theo, t, 0.12 * (i % 2), 1, 0, 8 * s); bkey(pip, t, 0.2 * ((i + 1) % 2), 1, 0, -8 * s)
for p_ in (theo, pip):
    bkey(p_, 35.91); seq(p_, "head", [(35.91, 0, 0, 0), (36.05, 0, 0, 55), (36.5, 0, 0, 60)])
    set_expr(p_, 36.0, "worried")
track(theo["root"], 36.08, 36.5, lambda t: (TG, (0, 0, math.radians(25) * eio((t - 36.08) / 0.4)), None))
track(pip["root"], 36.12, 36.5, lambda t: (PG, (0, 0, math.radians(25) * eio((t - 36.12) / 0.38)), None))
sfx(35.91, "scratch")

# ===== G2 36.50-38.85 Baron Crumbsworth rolled into town =====
props(36.50, truck=((72, -2.5, 0),))
TX0, TX1 = 72.0, 40.5
def tx(t): return TX0 + (TX1 - TX0) * eout((t - 36.55) / 1.9)
def truck_at(t):
    a = 0.0
    if t > 38.45: d = t - 38.45; a = math.radians(-3.0) * math.exp(-d * 6) * math.cos(d * 22)
    return ((tx(t), -2.5, 0), (0, a, 0), None)
track(TRUCK, 36.50, 38.85, truck_at)
for f in range(F(36.5), F(38.85) + 1):
    t = (f - 1) / FPS
    for wp in WHEELS: wp.rotation_euler = (0, -(TX0 - tx(t)) / 0.55, 0); wp.keyframe_insert("rotation_euler", frame=f)
    d = max(0, t - 38.45); CRUMBT.rotation_euler = (0, math.radians(2.5) * math.exp(-d * 3) * math.sin(d * 9) if t > 38.45 else 0, 0); CRUMBT.keyframe_insert("rotation_euler", frame=f)
stage(36.50, [(baron, (TX0 - 2.4, -2.5, CABZ), -math.pi / 2, "smug")])
track(baron["root"], 36.50, 38.85, lambda t: ((tx(t) - 2.4, -2.5, CABZ), (0, 0, -math.pi / 2), (1.08,) * 3))
seq(baron, "armL", [(36.5, -75, 0, -55)]); seq(baron, "armR", [(36.5, -75, 0, 55)])
show(cane, 36.50, False)
sfx(36.55, "engine"); sfx(37.6, "horn"); sfx(38.4, "brake")

# ===== G3 38.85-41.60 "Step aside, peasants. Behold..." =====
props(38.85, truck=((TX1, -2.5, 0),))
BZ = (TX1 - 2.4, -2.5, CABZ)
stage(38.85, [(baron, BZ, face_dir(BZ[0], BZ[1], 36.2, -6.6), "smug")]); show(cane, 38.85)
talk(baron, 38.95, 42.86, 0.12, 1.8)
seq(baron, "armR", [(38.85, -30, 0, 0), (39.8, -30, 0, 0), (40.02, -95, 0, 0), (40.4, -90, 0, 0), (40.6, -120, -60, 0), (40.8, -150, -80, 0), (41.6, -150, -80, 0)])
seq(baron, "armL", [(38.85, -60, 0, -50), (40.5, -60, 0, -50), (40.8, -150, 75, 0), (41.6, -150, 75, 0)])
seq(baron, "head", [(38.85, 0, 0, 0), (39.3, 12, 0, -15), (40.0, -5, 0, 0), (40.66, -15, 0, 0)])
bkey(baron, 40.55); bkey(baron, 40.66, -0.05, 0.9); bkey(baron, 40.85, 0.05, 1.08); bkey(baron, 41.1, 0, 1)
sfx(40.02, "whoosh_s"); sfx(40.66, "sting_s")

# ===== G4 41.60-43.12 ...the Crumb Tower! (tilt up) =====
props(41.60, truck=((TX1, -2.5, 0),))
stage(41.60, [(baron, BZ, face_dir(BZ[0], BZ[1], 36.2, -6.6), "smug")]); show(cane, 41.6)
seq(baron, "armR", [(41.6, -150, -75, 0)]); seq(baron, "armL", [(41.6, -150, 75, 0)])
sfx(42.34, "sting")

# ===== H1 43.12-45.68 taller than the water tower =====
props(43.12, truck=((TX1, -2.5, 0),))
TH1, PH1 = (34.8, -13.6, 0), (35.9, -13.0, 0)
stage(43.12, [(theo, TH1, face_dir(34.8, -13.6, 41.5, -2.5), "O"), (pip, PH1, face_dir(35.9, -13.0, 41.5, -2.5), "O"), (baron, BZ, face_dir(BZ[0], BZ[1], 34.8, -13.6), "smug")])
for p_ in (theo, pip): seq(p_, "head", [(43.12, 0, 0, 0), (43.5, -28, 0, 0), (45.68, -32, 0, 0)])
seq(baron, "armL", [(43.12, -75, 0, -55)]); seq(baron, "armR", [(43.12, -75, 0, 55)])
sfx(43.4, "gasp")

# ===== H2 45.68-47.62 I looked closer... all bread =====
props(45.68, truck=((TX1, -2.5, 0),))
stage(45.68, [(baron, BZ, face_dir(BZ[0], BZ[1], 37.0, -8.4), "smug")])
seq(baron, "armL", [(45.68, -75, 0, -55)]); seq(baron, "armR", [(45.68, -75, 0, 55)])
sfx(47.68, "boop")

# ===== H3 47.62-48.82 no filling (Theo smirks at us) =====
stage(47.62, [(theo, TH1, face_dir(34.8, -13.6, 34.0, -16.9), "O")])
set_expr(theo, 47.88, "smug"); talk(theo, 47.91, 48.5, 0.11, 1.6)
seq(theo, "head", [(47.62, 0, 0, 0), (47.85, 0, 0, 0), (48.05, 0, 12, 8), (48.82, 0, 12, 8)])
seq(theo, "armR", [(47.62, 0, 0, 0), (47.9, 0, 0, 0), (48.15, -20, 0, 25), (48.82, -20, 0, 25)])
sfx(47.95, "ding")

# ===== I1 48.82-51.20 Pip had the best idea of his life =====
stage(48.82, [(pip, PH1, face_dir(35.9, -13.0, 35.6, -15.4), "worried")])
show(pip_pk, 48.82, False); show(pip_jar, 48.82, False)
seq(pip, "armR", [(48.82, -120, 0, -40), (49.9, -120, 0, -40), (50.1, -170, -10, 0)])
seq(pip, "head", [(48.82, 0, 15, 0), (49.6, 0, -15, 0), (50.0, 0, 0, 0)])
at(bulb, 48.82, (PH1[0], PH1[1], 2.95), (0, 0, 0), (0.001,) * 3)
for f in range(F(50.07), F(51.2) + 1):
    t = (f - 1) / FPS; u = (t - 50.07) / 0.35; s = eback(u, 2.6)
    dkey(bulb, f, (PH1[0], PH1[1], 2.95 + 0.06 * math.sin(t * 7)), (0, 0, math.radians(8 * math.sin(t * 5))), (max(s, 0.001),) * 3)
set_expr(pip, 50.07, "grin"); bkey(pip, 49.95); bkey(pip, 50.07, 0.2, 1.1); bkey(pip, 50.3, 0, 0.92); bkey(pip, 50.45, 0, 1)
sfx(50.07, "ding_big")

# ===== I2 51.20-52.28 "Extra pickles!" =====
props(51.20, truck=((TX1, -2.5, 0),))
stage(51.20, [(pip, PH1, face_dir(35.9, -13.0, 36.1, -15.5), "grin")])
show(pip_pk, 51.20); show(pip_jar, 51.20)
seq(pip, "armR", [(51.2, -90, 0, 0), (51.32, -175, -20, 0)]); seq(pip, "armL", [(51.2, -90, 0, 0), (51.32, -175, 20, 0)])
hop(pip, 51.32, 1.0, 0.5); talk(pip, 51.29, 52.08, 0.1, 2.0); sfx(51.3, "boing")

# ===== J1 52.28-54.40 everyone in town brought one thing =====
props(52.28, tw2=((SPX, SPY, PZ),))
at(t2top, 52.28, (0, 0, ZC))
TJ = (SPX - 1.8, SPY - 1.6, 0)
CR_PATH = [((21.5, -17.5), (25.6, -14.6)), ((22.0, -9.5), (25.8, -11.0)), ((37.5, -9.5), (32.4, -10.8)), ((37.8, -16.5), (32.6, -14.8)),
           ((24.0, -21.0), (27.0, -16.0)), ((35.0, -21.5), (31.6, -16.4)), ((19.5, -13.5), (24.6, -12.9)), ((39.0, -13.0), (33.4, -12.9))]
CARRY = ["lettuce", "tomato", "wheel", "loaf", "tomato", "lettuce", "loaf", "wheel"]
spots = [(theo, TJ, 0, "grin"), (pip, (SPX + 1.6, SPY - 2.2, 0), 0, "grin")]
for q, (a, b) in zip(crowd, CR_PATH): spots.append((q, (a[0], a[1], 0), face_dir(a[0], a[1], b[0], b[1]), "smile"))
stage(52.28, spots)
for i, (q, (a, b), kind) in enumerate(zip(crowd, CR_PATH, CARRY)):
    rz = face_dir(a[0], a[1], b[0], b[1]); t0 = 52.28 + 0.07 * i
    walk(q, t0, 54.2, (a[0], a[1], 0), (b[0], b[1], 0), rz, 0.3 + 0.02 * (i % 3), 30, arms=False)
    it = item(f"carry{i}", kind); it.parent = q["body"]; it["dense"] = 1
    dkey(it, 1, (0, -0.75, 2.35 if kind != "wheel" else 2.2), (math.radians(90), 0, 0) if kind == "wheel" else (0, 0, 0), (0.001,) * 3)
    show(it, 52.28); show(it, 54.4, False)
    seq(q, "armL", [(52.28, -150, 0, 20)]); seq(q, "armR", [(52.28, -150, 0, -20)])
for t in (52.4, 52.75, 53.1, 53.45, 53.8, 54.15):
    seq(theo, "armR", [(t, -170, -20, 0), (t + 0.17, -120, -40, 0)]); seq(theo, "armL", [(t, -120, 40, 0), (t + 0.17, -170, 20, 0)])
hop(pip, 52.6, 0.5, 0.4); hop(pip, 53.5, 0.5, 0.4)
sfx(52.4, "cheer")

# ===== J2 54.40-57.36 lettuce. tomatoes. a whole wheel of cheese =====
props(54.40, tw2=((SPX, SPY, PZ),))
at(t2top, 54.40, (0, 0, ZC))
EXTRA = []; z = TW2H
for i, (k, t) in enumerate((("lettuce", 54.54), ("tomato", 55.08), ("wheel", 56.96))):
    o = layer_obj(f"extra{i}", k, tw2["root"], z, 2.3, 50 + i); o["dense"] = 1
    dkey(o, 1, (0, 0, z), None, (0.001,) * 3); dkey(o, F(54.40) - 1, (0, 0, z), None, (0.001,) * 3)
    src = Vector((-3.5 + 2.5 * i, -4.0, -1.0)); dst = Vector((0, 0, z)); dur = 0.5 if k != "wheel" else 0.7
    def toss(t, src=src, dst=dst, t1=t, dur=dur):
        u = clamp01((t - (t1 - dur)) / dur); p_ = src.lerp(dst, u); p_.z += 3.5 * 4 * u * (1 - u) * (1 if u < 1 else 0)
        sq = 1.0 if u < 1 else (0.6 if t - t1 < 0.05 else (1.12 if t - t1 < 0.12 else 1.0))
        return (tuple(p_), (0, 0, (1 - u) * 6), (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq))
    track(o, t - dur, 57.36, toss); dkey(o, F(t - dur) - 1, tuple(src), None, (0.001,) * 3)
    sfx(t, "splat" if k != "wheel" else "thud"); sfx(t - dur, "whoosh_s")
    z += TH[k]; EXTRA.append((o, z))
stage(54.40, [(theo, (SPX - 2.6, SPY - 2.6, 0), face_dir(SPX - 2.6, SPY - 2.6, SPX, SPY), "grin")])
seq(theo, "head", [(54.4, -35, 0, 0)]); seq(theo, "armR", [(54.4, -165, 0, 0)]); seq(theo, "armL", [(54.4, -165, 0, 0)])

# ===== J3 57.36-59.22 Pip brought... a lot of pickles =====
props(57.36, tw2=((SPX, SPY, PZ),), pile=((SPX + 4.4, SPY - 0.2, 0.0), (0, 0, 0), (0.001,) * 3))
at(t2top, 57.36, (0, 0, ZC))
for o, z in EXTRA: show(o, 57.36, False)
for f in range(F(58.29), F(59.22) + 1):
    t = (f - 1) / FPS; u = (t - 58.29) / 0.4; dkey(pile, f, (SPX + 4.4, SPY - 0.2, 0.0), (0, 0, 0), (max(eback(u, 2.0), 0.001),) * 3)
PJ = (SPX + 2.5, SPY - 2.9, 0)
stage(57.36, [(pip, PJ, face_dir(PJ[0], PJ[1], SPX + 2.3, SPY - 9.0), "grin"), (theo, (SPX + 0.6, SPY - 3.1, 0), math.radians(-60), "smile")])
show(pip_pk, 57.36, False); show(pip_jar, 57.36, False)
seq(pip, "armL", [(57.36, -20, 0, 0), (58.1, -20, 0, 0), (58.35, -120, 0, -50), (59.22, -120, 0, -50)]); seq(pip, "armR", [(57.36, -20, 0, 0), (58.1, -20, 0, 0), (58.35, -60, 70, 0)])
seq(theo, "head", [(57.36, 0, 0, 0), (58.3, 0, 0, 0), (58.45, -15, 0, 30)]); set_expr(theo, 58.35, "O")
bkey(theo, 58.3); bkey(theo, 58.42, 0.15, 1.1); bkey(theo, 58.6, 0, 1)
sfx(58.29, "pop_big"); sfx(58.35, "rumble_s")

# ===== K1 59.22-61.58 our sandwich went right through the clouds =====
def mz(t): return PZ - (MEGAH - 6.5) * (1 - eio((t - 59.3) / 1.85))
track(mega, 59.22, 61.58, lambda t: ((SPX, SPY, mz(t)), (0, 0, 0), (1, 1, 1)))
props(59.22, mega=((SPX, SPY, mz(59.22)),))
track(mega, 59.22, 61.58, lambda t: ((SPX, SPY, mz(t)), (0, 0, 0), (1, 1, 1)))
stage(59.22, [(theo, (SPX - 0.5, SPY - 0.3, 0), face_dir(0, 0, 5, -6.5), "grin"), (pip, (SPX + 0.45, SPY - 0.45, 0), face_dir(0, 0, 5, -6.5), "grin")])
track(theo["root"], 59.22, 61.58, lambda t: ((SPX - 0.5, SPY - 0.3, mz(t) + MEGAH), (0, 0, face_dir(0, 0, 5, -6.5)), None))
track(pip["root"], 59.22, 61.58, lambda t: ((SPX + 0.45, SPY - 0.45, mz(t) + MEGAH), (0, 0, face_dir(0, 0, 5, -6.5)), (0.74,) * 3))
for p_, s in ((theo, 1), (pip, -1)):
    seq(p_, "armL", [(59.22, -40, 0, 0), (59.5, -170, 25, 0), (61.0, -170, 25, 0), (61.1, -150, 35, 0), (61.25, -175, 25, 0)])
    seq(p_, "armR", [(59.22, -40, 0, 0), (59.5, -170, -25, 0), (61.0, -170, -25, 0), (61.1, -150, -35, 0), (61.25, -175, -25, 0)])
    hop(p_, 61.1, 0.6, 0.45)
sfx(59.3, "rise"); sfx(61.1, "whoosh"); sfx(61.15, "cheer")

# ===== K2 61.58-63.76 the baby handed me her mayor sash =====
props(61.58, mega=((SPX, SPY, PZ),))
TK = (HC[0] + 1.45, HC[1] + 0.45, 1.06)
spots = [(theo, TK, face_dir(TK[0], TK[1], HC[0], HC[1]), "smile"), (pip, (HC[0] - 1.45, HC[1] + 0.7, 1.06), face_dir(HC[0] - 1.45, HC[1] + 0.7, HC[0] + 0.7, HC[1] + 4.6), "cry"), (baby, BABY_SEAT, math.pi, "grin")]
for i, q in enumerate(crowd[:6]): spots.append((q, ([27.5, 29.0, 30.4, 36.6, 38.0, 39.4][i], STG[1] + 3.6 + 0.4 * (i % 2), 0), math.pi, "grin"))
stage(61.58, spots); sit(baby, 61.58); tears(pip, 61.58, True); tears(pip, 63.76, False)
track(theo["root"], 63.4, 63.76, lambda t: (TK, (0, 0, face_dir(TK[0], TK[1], HC[0], HC[1]) + (math.radians(-20) - face_dir(TK[0], TK[1], HC[0], HC[1])) * eio((t - 63.4) / 0.3)), None))
show(cracker, 61.58, False)
for i, q in enumerate(crowd[:6]):
    seq(q, "armL", [(61.58, -160 + 10 * (i % 2), 15, 0)]); seq(q, "armR", [(61.58, -160, -15, 0)]); hop(q, 62.0 + 0.13 * i, 0.35, 0.4); hop(q, 63.4 + 0.1 * i, 0.45, 0.4)
seq(baby, "armL", [(61.58, -60, 0, 0), (62.1, -60, 0, 0), (62.3, -85, 0, 0), (62.9, -85, 0, 0), (63.1, -60, 0, 0)]); seq(baby, "armR", [(61.58, -60, 0, 0), (63.4, -60, 0, 0), (63.55, -160, 0, 0)])
dkey(bpy.data.objects["baby_sash"], F(61.58), None, None, (1, 1, 1))
for f in range(F(62.6), F(62.9) + 1): dkey(bpy.data.objects["baby_sash"], f, None, None, (max(1 - eio(((f - 1) / FPS - 62.6) / 0.3), 0.001),) * 3)
show(theo_sash, 61.58, False); popin(theo_sash, 63.37)
bkey(theo, 62.2); bkey(theo, 62.5, 0, 1, 20); bkey(theo, 63.2, 0, 1, 20); bkey(theo, 63.37, 0.1, 1.06); bkey(theo, 63.55, 0, 1)
seq(theo, "armL", [(61.58, 0, 0, 0), (63.3, 0, 0, 0), (63.5, -170, 25, 0)]); seq(theo, "armR", [(61.58, 0, 0, 0), (63.3, 0, 0, 0), (63.5, -170, -25, 0)])
set_expr(theo, 63.37, "grin"); sparkle("spkK2", 63.4, (TK[0], TK[1], 2.8), 1.3)
sfx(63.37, "chime"); sfx(63.4, "cheer")
dkey(bpy.data.objects["baby_sash"], F(63.76), None, None, (0.001,) * 3)

# ===== L1 63.76-67.25 "This isn't over! I'll be back... with toast!" =====
props(63.76, truck=((TX1, -2.5, 0),), mega=((SPX, SPY, PZ),))
BL = (40.0, -5.9, 0)
stage(63.76, [(baron, BL, face_dir(40.0, -5.9, 38.3, -8.6), "angry")]); show(cane, 63.76, False); show(theo_sash, 63.76)
talk(baron, 63.85, 66.91, 0.12, 1.8)
for t in (63.85, 64.25): bkey(baron, t); bkey(baron, t + 0.08, 0.25, 1.05); bkey(baron, t + 0.18, 0, 0.85); bkey(baron, t + 0.28, 0, 1)
seq(baron, "armR", [(63.76, -20, 0, 0), (64.2, -20, 0, 0), (64.4, -165, 0, 0), (64.55, -140, 0, 0), (64.7, -165, 0, 0), (64.85, -140, 0, 0), (65.0, -165, 0, 0), (65.4, -110, 0, -20), (65.6, -95, 0, -10), (66.4, -30, 0, 0)])
show(toast, 63.76, False); popin(toast, 66.47, 1.0)
seq(baron, "armL", [(63.76, -20, 0, 0), (66.3, -20, 0, 0), (66.47, -175, 10, 0), (66.62, -160, 10, 0), (66.77, -175, 10, 0), (67.25, -170, 10, 0)])
seq(baron, "head", [(63.76, 0, 0, 0), (64.4, -10, 0, 0), (66.47, -15, 0, 10)])
sfx(63.93, "stomp"); sfx(64.33, "stomp"); sfx(66.47, "pop")

# ===== M1 67.25-69.00 then the sky went dark =====
props(67.25, truck=((TX1, -2.5, 0),), mega=((SPX, SPY, PZ),))
spots = [(theo, (SPX - 1.2, SPY - 3.0, 0), 0, "O"), (pip, (SPX + 0.4, SPY - 3.2, 0), 0, "O")]
for i, q in enumerate(crowd): spots.append((q, (SPX - 6 + 1.7 * i, SPY - 6.0 - 0.8 * (i % 3), 0), math.radians(20 * (i % 3 - 1)), "O"))
stage(67.25, spots)
for q in [theo, pip] + crowd: seq(q, "head", [(67.25, 0, 0, 0), (67.9, 0, 0, 0), (68.3, -30, 0, 0)])
def dim(path_o, attr, a, b, t0=68.0, t1=68.6):
    for f in (1, F(t0)): setattr(path_o, attr, a); path_o.keyframe_insert(attr, frame=f)
    for f in range(F(t0), F(t1) + 1):
        u = eio(((f - 1) / FPS - t0) / (t1 - t0)); setattr(path_o, attr, a + (b - a) * u); path_o.keyframe_insert(attr, frame=f)
dim(SUNL, "energy", 2.7, 0.7); dim(FILLL, "energy", 0.6, 0.2); dim(RIML, "energy", 1.4, 0.3)
dim(WORLD_AMB, "default_value", 0.55, 0.18); dim(WORLD_SKY, "default_value", 1.0, 0.3)
sfx(68.31, "dark")

# ===== M2a 69.00-70.90 a giant fork came down from the clouds =====
props(69.00, mega=((SPX, SPY, PZ),))
FZ1 = PZ + MEGAH + 2.2 - 1.4
def fz(t):
    if t < 69.45: return 130.0
    u = (t - 69.45) / 1.15; return 130.0 + (FZ1 - 130.0) * eback(u, 1.2)
track(fork, 69.00, 70.90, lambda t: ((SPX - 0.1, SPY, fz(t)), (0, 0, math.radians(20)), (1, 1, 1)))
stage(69.00, [])
sfx(69.6, "whoosh_big"); sfx(70.55, "sting_big")

# ===== M2b 70.90-72.30 Theo and Pip look up, frozen =====
props(70.90, mega=((SPX, SPY, PZ),))
at(fork, 70.90, (SPX - 0.1, SPY, FZ1), (0, 0, math.radians(20)))
TM, PM = (SPX - 0.9, SPY - 2.4, 0), (SPX + 0.5, SPY - 2.6, 0)
stage(70.90, [(theo, TM, face_dir(TM[0], TM[1], SPX - 0.2, SPY - 5.6), "O"), (pip, PM, face_dir(PM[0], PM[1], SPX - 0.2, SPY - 5.6), "O")])
show(pip_jar, 70.90); show(pip_pk, 70.90, False)
for p_ in (theo, pip):
    seq(p_, "head", [(70.9, -38, 0, 0), (72.3, -40, 0, 0)])
    for f in range(F(70.9), F(72.3) + 1):
        b = p_["body"]; b.location = (0.02 * math.sin(f * 2.1), 0, 0); b.keyframe_insert("location", frame=f)
seq(pip, "armL", [(70.9, -45, 0, 30)]); seq(pip, "armR", [(70.9, -45, 0, -30)])
seq(theo, "armL", [(70.9, -20, 0, -10), (71.3, -35, 0, -30)]); seq(theo, "armR", [(70.9, -20, 0, 10), (71.3, -35, 0, 30)])
sfx(71.0, "gasp")
json.dump(sorted(EV, key=lambda e: e["t"]), open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])) if sys.argv[0].endswith(".py") else ".", "events.json"), "w"), indent=0)

# ---------- cameras: (start, end, keys[(t, loc, target)], lens) ----------
def kcam(t, loc, tgt): return (t, loc, tgt)
K1K = []
for f in range(F(59.22), F(61.58) + 1, 2):
    t = (f - 1) / FPS; top = mz(t) + MEGAH; ang = math.radians(-52) + math.radians(18) * eio((t - 59.22) / 2.36)
    K1K.append((t, (SPX + 6.0 * math.cos(ang), SPY + 6.0 * math.sin(ang), top + 1.0 + 0.6 * eio((t - 59.22) / 2.36)), (SPX, SPY, top + 1.7)))
F2K = []
for f in range(F(30.30), F(32.95) + 1, 3):
    t = (f - 1) / FPS; p_ = fly(min(t, 32.95))[0]; u = eio((t - 30.3) / 2.65)
    F2K.append((t, (p_[0] + 4.6, p_[1] - 7.0, max(2.0, p_[2] - 0.5)), (p_[0], p_[1], p_[2] + 0.9)))
SHOTS = {
    "A1": (0.0, 4.25, [(0, (SPX + 1.5, SPY - 7.4, 1.5), (SPX + 0.3, SPY - 2.0, 4.7)), (4.25, (SPX + 1.2, SPY - 6.7, 1.8), (SPX + 0.2, SPY - 2.0, 5.0))], 22),
    "B1": (4.25, 6.40, [(4.25, (HC[0] + 0.4, HC[1] + 7.2, 2.8), (HC[0], HC[1], 2.75)), (6.40, (HC[0] + 0.2, HC[1] + 4.8, 2.95), (HC[0], HC[1], 2.85))], 36),
    "B2": (6.40, 8.12, [(6.40, (HC[0] - 0.8, HC[1] + 2.9, 3.2), (HC[0], HC[1], 3.05)), (8.12, (HC[0] - 0.5, HC[1] + 2.5, 3.15), (HC[0], HC[1], 3.1))], 32),
    "B3": (8.12, 9.62, [(8.12, (27.0, -10.6, 1.3), (33.6, -24.0, 2.6)), (9.62, (27.4, -10.9, 1.35), (33.4, -24.0, 2.7))], 26),
    "C1": (9.62, 12.48, [(9.62, (13.9, 0.9, 2.0), (8.4, 1.2, 1.9)), (11.9, (18.0, 0.8, 2.0), (13.2, 1.15, 1.8)), (12.48, (18.1, 0.8, 1.95), (13.3, 1.15, 1.85))], 26),
    "C2": (12.48, 13.50, [(12.48, (16.1, -0.6, 0.8), (14.0, 0.75, 1.75)), (13.5, (15.8, -0.4, 0.85), (14.0, 0.75, 1.9))], 26),
    "C3": (13.50, 15.40, [(13.5, (13.7, -3.3, 2.1), (13.65, 1.4, 1.85)), (15.4, (13.7, -2.9, 2.1), (13.6, 1.4, 1.9))], 28),
    "D1": (15.40, 19.25, [(15.4, (SPX + 0.3, SPY - 8.2, 2.3), (SPX, SPY, 2.4)), (19.25, (SPX + 0.1, SPY - 7.4, 2.7), (SPX, SPY, 2.6))], 24),
    "D2": (19.25, 21.10, [(19.25, (SPX + 8.2, SPY + 2.3, 2.1), (SPX, SPY + 2.4, 2.0)), (21.1, (SPX + 7.6, SPY + 2.5, 1.9), (SPX, SPY + 2.6, 1.7))], 22),
    "D3": (21.10, 22.75, [(21.1, (25.3, -4.5, 2.1), (25.5, -8.0, 1.8)), (22.75, (25.5, -4.9, 2.05), (25.6, -8.0, 1.85))], 30),
    "E1": (22.75, 24.98, [(22.75, (SPX + 6.4, SPY - 4.8, 1.0), (SPX, SPY - 2.4, 2.0)), (24.98, (SPX + 5.9, SPY - 4.3, 1.6), (SPX, SPY - 1.9, 5.0))], 22),
    "E2": (24.98, 25.95, [(24.98, (SPX - 0.3, SPY - 6.3, 0.7), (SPX - 1.5, SPY - 3.7, 1.7)), (25.95, (SPX - 0.4, SPY - 6.0, 0.75), (SPX - 1.5, SPY - 3.7, 1.85))], 26),
    "E3": (25.95, 28.28, [(25.95, (SPX + 0.4, SPY - 10.6, 4.4), (SPX, SPY - 1.0, 5.2)), (28.28, (SPX - 0.2, SPY - 10.0, 4.8), (SPX - 0.8, SPY - 1.0, 5.8))], 26),
    "F1": (28.28, 30.30, [(28.28, (TRP[0] + 1.9, TRP[1] - 7.9, 1.8), (TRP[0] + 1.6, TRP[1], 2.5)), (30.3, (TRP[0] + 1.6, TRP[1] - 7.4, 2.1), (TRP[0] + 1.3, TRP[1], 3.2))], 24),
    "F2": (30.30, 32.95, F2K, 34),
    "F3": (32.95, 34.95, [(32.95, (CAFE[0] + 3.8, CAFE[1] - 1.6, ROOFZ + 1.3), (LANDP[0], LANDP[1], ROOFZ + 0.9)), (34.95, (CAFE[0] + 3.4, CAFE[1] - 1.4, ROOFZ + 1.4), (LANDP[0], LANDP[1], ROOFZ + 1.0))], 28),
    "G1": (34.95, 36.50, [(34.95, (SPX - 0.5, SPY - 8.4, 2.0), (SPX - 0.6, SPY - 2.2, 2.0)), (36.5, (SPX - 0.4, SPY - 7.7, 2.1), (SPX - 0.5, SPY - 2.2, 2.1))], 28),
    "G2": (36.50, 38.85, [(36.5, (34.0, -9.6, 0.7), (45.5, -2.5, 6.5)), (38.85, (34.3, -9.4, 0.8), (41.5, -2.5, 8.0))], 20),
    "G3": (38.85, 41.60, [(38.85, (36.2, -6.6, 2.0), (38.1, -2.5, 4.4)), (41.6, (36.5, -6.2, 2.1), (38.1, -2.5, 4.6))], 26),
    "G4": (41.60, 43.12, [(41.6, (35.6, -9.6, 2.6), (41.5, -2.5, 5.5)), (42.4, (35.5, -9.7, 2.5), (41.5, -2.5, 19.5)), (43.12, (35.45, -9.75, 2.5), (41.5, -2.5, 20.0))], 22),
    "H1": (43.12, 45.68, [(43.12, (31.6, -17.6, 1.4), (43.5, -7.6, 9.0)), (45.68, (31.9, -17.0, 1.6), (43.5, -7.6, 9.6))], 18),
    "H2": (45.68, 47.62, [(45.68, (36.8, -8.6, 3.8), (41.5, -2.5, 4.6)), (47.62, (39.4, -5.2, 4.8), (41.5, -2.5, 5.2))], 30),
    "H3": (47.62, 48.82, [(47.62, (34.0, -16.9, 2.55), (34.8, -13.6, 2.3)), (48.82, (34.1, -16.6, 2.5), (34.8, -13.6, 2.35))], 32),
    "I1": (48.82, 51.20, [(48.82, (35.55, -15.5, 1.95), (35.9, -13.0, 2.15)), (51.2, (35.6, -15.2, 1.95), (35.9, -13.0, 2.25))], 30),
    "I2": (51.20, 52.28, [(51.2, (36.1, -15.6, 0.8), (35.9, -13.0, 1.9)), (52.28, (36.15, -15.4, 0.85), (35.9, -13.0, 2.0))], 24),
    "J1": (52.28, 54.40, [(52.28, (29.5, -0.8, 7.6), (29.5, -14.0, 1.4)), (54.4, (29.4, -1.8, 7.0), (29.3, -14.0, 1.6))], 22),
    "J2": (54.40, 57.36, [(54.4, (SPX + 1.1, SPY - 6.3, 6.6), (SPX, SPY, 5.4)), (57.36, (SPX + 0.8, SPY - 5.7, 7.4), (SPX, SPY, 6.1))], 28),
    "J3": (57.36, 59.22, [(57.36, (SPX + 2.4, SPY - 9.4, 2.0), (SPX + 3.1, SPY - 1.6, 2.2)), (59.22, (SPX + 2.5, SPY - 8.7, 2.3), (SPX + 3.2, SPY - 1.6, 2.4))], 24),
    "K1": (59.22, 61.58, K1K, 26),
    "K2": (61.58, 63.76, [(61.58, (HC[0] + 0.05, HC[1] + 5.4, 2.75), (HC[0], HC[1] + 0.3, 2.55)), (63.76, (HC[0], HC[1] + 4.8, 2.8), (HC[0], HC[1] + 0.3, 2.65))], 22),
    "L1": (63.76, 67.25, [(63.76, (38.3, -8.7, 1.0), (40.0, -5.9, 2.7)), (67.25, (38.55, -8.35, 1.05), (40.0, -5.9, 2.8))], 26),
    "M1": (67.25, 69.00, [(67.25, (21.0, -41.0, 5.0), (29.0, -12.5, 25.0)), (69.0, (21.4, -40.3, 6.0), (29.0, -12.5, 26.0))], 20),
    "M2a": (69.00, 70.90, [(69.0, (SPX + 6.5, SPY - 7.6, PZ + MEGAH - 2.2), (SPX, SPY, PZ + MEGAH + 5.0)), (70.9, (SPX + 6.0, SPY - 7.0, PZ + MEGAH - 1.6), (SPX, SPY, PZ + MEGAH + 3.2))], 22),
    "M2b": (70.90, DUR, [(70.9, (SPX - 0.2, SPY - 5.2, 6.8), (SPX - 0.2, SPY - 2.5, 1.7)), (DUR, (SPX - 0.2, SPY - 4.9, 6.3), (SPX - 0.2, SPY - 2.5, 1.8))], 26),
}
