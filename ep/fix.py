s=open('scene.py').read()
rep=[
("""    key(mb["flag"], "rotation_euler", F(t0 + dur), (math.radians(-90), 0, 0))
def flag_down""","""    key(mb["flag"], "rotation_euler", F2(t0, dur), (math.radians(-90), 0, 0))
def flag_down"""),
("""def flag_up(mb""","""def F2(t0, dur): return F(t0) + max(1, int(round(dur * FPS)))
def flag_up(mb"""),
("""    key(mb["flag"], "rotation_euler", F(t0 + dur), (0, 0, 0))""","""    key(mb["flag"], "rotation_euler", F2(t0, dur), (0, 0, 0))"""),
("""    a, b = (0, math.radians(-100)) if opn else (math.radians(-100), 0)""","""    a, b = (0, math.radians(100)) if opn else (math.radians(100), 0)"""),
("""    key(mb["door"], "rotation_euler", F(t0 + dur), (b, 0, 0))""","""    key(mb["door"], "rotation_euler", F2(t0, dur), (b, 0, 0))"""),
("""def walk(p,""","""def appear(p, t, loc, rz, prev=None, prz=None):
    r = p["root"]; pl = prev or OFF
    r.location = pl; r.keyframe_insert("location", frame=F(t) - 1)
    r.rotation_euler.z = rz if prz is None else prz; r.keyframe_insert("rotation_euler", frame=F(t) - 1)
    r.location = loc; r.keyframe_insert("location", frame=F(t))
    r.rotation_euler.z = rz; r.keyframe_insert("rotation_euler", frame=F(t))
OFF = (0, 0, -50)

def walk(p,"""),
("""place(dale, 0, OFF); place(dale, 4.3, OFF)
place(dale, 4.4, (dx - 0.9, dy - 1.2, 0), math.pi * 0.7)""","""DL = (dx - 0.9, dy - 1.2, 0); DR = math.pi * 0.7
place(dale, 0, OFF); appear(dale, 4.45, DL, DR)"""),
("""place(dale, 9.35, (dx - 0.9, dy - 1.2, 0), math.pi * 0.7)
place(dale, 9.4, OFF)""","""appear(dale, 9.4, OFF, DR, prev=DL)"""),
("""place(penn, 0, OFF); place(penn, 11.45, OFF)
place(penn, 11.5, (px - 0.9, py - 1.2, 0), math.pi * 0.7)""","""PL = (px - 0.9, py - 1.2, 0); PR = math.pi * 0.7
place(penn, 0, OFF); appear(penn, 11.55, PL, PR)"""),
("""place(penn, 13.39, (px - 0.9, py - 1.2, 0), math.pi * 0.7)
walk(penn, 13.4, 15.2, (BX + 2, 4.2, 0), (BX + 0.4, 1.6, 0), math.pi * 0.15 + math.pi * 0)""",
"""appear(penn, 13.4, (BX + 2, 4.2, 0), -0.55, prev=PL, prz=PR)
walk(penn, 13.4, 15.2, (BX + 2, 4.2, 0), (BX + 0.4, 1.6, 0), -0.55)"""),
("""place(penn, 16.1, (BX + 0.4, 1.6, 0), math.pi * 0.15); place(penn, 16.15, OFF)""","""appear(penn, 16.15, OFF, -0.55, prev=(BX + 0.4, 1.6, 0))"""),
("""place(gus, 0, OFF); place(gus, 16.1, OFF)
place(gus, 16.15, (gx - 0.9, gy - 1.2, 0), math.pi * 0.7)""","""place(gus, 0, OFF); appear(gus, 16.15, (gx - 0.9, gy - 1.2, 0), math.pi * 0.7)"""),
("""place(milo, 0, OFF); place(milo, 21.9, OFF)
door(mG, 21.9, True, 0.01)  # reset (hidden anyway)
for x in NX:
    m = MB[x]
    if x in (-12, 12): continue
for x in NX:
    m = MB[x]
    if x == -12: continue
    if x == 12:
        continue
    flag_down(m, 0, 0.01)
walk(milo, 22.0, 25.35, (-31, 1.9, 0), (-17.5, 1.9, 0), -math.pi / 2, step=0.4)""",
"""place(milo, 0, OFF); appear(milo, 22.0, (-31, 1.9, 0), math.pi / 2)
walk(milo, 22.0, 25.35, (-31, 1.9, 0), (-17.5, 1.9, 0), math.pi / 2, step=0.4)"""),
("""place(milo, 25.38, (-15.2, 1.7, 0), -math.pi / 2)""","""appear(milo, 25.4, (-15.2, 1.7, 0), math.pi / 2, prev=(-17.5, 1.9, 0))"""),
("""place(milo, 28.65, (-15.2, 1.7, 0), -math.pi / 2)
# G""","""# G"""),
("""flag_down(yb, 0, 0.01)
place(milo, 28.7, (9.3, -8.3, 0), 0)""","""appear(milo, 28.7, (9.3, -8.3, 0), 0, prev=(-15.2, 1.7, 0), prz=math.pi / 2)"""),
("""place(milo, 30.95, (9.3, -8.3, 0), 0); place(milo, 31.0, OFF)""","""appear(milo, 31.0, OFF, 0, prev=(9.3, -8.3, 0))
flag_down(mD, 30.95, 0.01); door(mD, 30.95, False, 0.01)"""),
("""            if o.name.startswith("hS4") or o.name.startswith("hS3") and False: o.hide_render = True""","""            if o.name.startswith("hS4"): o.hide_render = True"""),
('# ---------- story animation ----------\nOFF = (0, 0, -50)\n','# ---------- story animation ----------\n'),
]
for a,b in rep:
    assert s.count(a)==1,a[:70]; s=s.replace(a,b)
open('scene.py','w').write(s)
