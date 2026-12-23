# ================= TAIL: easing pass, bevels, cameras, render =================
def all_fcurves():
    out = []
    for o in list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.worlds):
        ad = getattr(o, "animation_data", None)
        holders = [(o, ad)]
        if hasattr(o, "node_tree") and o.node_tree and o.node_tree.animation_data: holders.append((o, o.node_tree.animation_data))
        for own, ad in holders:
            if not ad or not ad.action: continue
            for l in ad.action.layers:
                for st in l.strips:
                    cb = st.channelbag(ad.action_slot)
                    if cb:
                        for fc in cb.fcurves: out.append((own, fc))
    return out

CUTS = {F(v[0]) for v in SHOTS.values()}
for own, fc in all_fcurves():
    kps = fc.keyframe_points
    if isinstance(own, bpy.types.Object) and own.get("cyc"): continue
    if len(kps) < 2 or fc.data_path == "hide_render" or (isinstance(own, bpy.types.Object) and own.get("dense") and fc.data_path in ("location", "rotation_euler", "scale")):
        for kp in kps: kp.interpolation = "CONSTANT"
        continue
    pts = sorted((kp.co[0], kp.co[1]) for kp in kps)
    add = []
    for (f0, v0), (f1, v1) in zip(pts, pts[1:]):
        if f1 - f0 > 15 and int(f1) not in CUTS and abs(v1 - v0) > 1e-6: add.append((f1 - 8, v0))
    for f, v in add: kps.insert(f, v, options={"FAST"})
    fc.update()
    pts = list(kps)
    for k0, k1 in zip(pts, pts[1:]):
        g = k1.co[0] - k0.co[0]
        if int(round(k1.co[0])) in CUTS or g <= 1.01 or abs(k1.co[1] - k0.co[1]) < 1e-9:
            k0.interpolation = "CONSTANT"
        else:
            k0.interpolation = "BEZIER"; k0.handle_right_type = "AUTO_CLAMPED"; k1.handle_left_type = "AUTO_CLAMPED"
    pts[-1].interpolation = "CONSTANT"
    fc.update()

# ---------- rounded toy bevels, applied into the meshes (no per-frame modifier cost) ----------
def mdims(o):
    vs = [v.co for v in o.data.vertices]
    return [max(v[i] for v in vs) - min(v[i] for v in vs) for i in range(3)]
targets = []
for o in bpy.data.objects:
    if o.type != "MESH": continue
    n = len(o.data.vertices)
    if n == 8:
        d = min(mdims(o))
        if d < 0.05: continue
        bv = o.modifiers.new("bev", "BEVEL"); bv.width = min(0.075, 0.2 * d); bv.segments = 3; bv.limit_method = "NONE"; bv.use_clamp_overlap = True
        try: bv.harden_normals = True
        except Exception: pass
        o.data.shade_smooth(); targets.append(o)
    elif o.get("layer"):
        bv = o.modifiers.new("bev", "BEVEL"); bv.width = 0.035; bv.segments = 2; bv.limit_method = "ANGLE"; bv.use_clamp_overlap = True
        try: bv.harden_normals = True
        except Exception: pass
        o.data.shade_smooth(); targets.append(o)
    elif o.get("cyl"):
        bv = o.modifiers.new("bev", "BEVEL"); bv.width = 0.03; bv.segments = 2; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(50); bv.use_clamp_overlap = True
        targets.append(o)
dg = bpy.context.evaluated_depsgraph_get()
for o in targets:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear(); o.data = me

# ---------- cameras ----------
def cam(name, keys, lens=28):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = 0.1; cd.clip_end = 900; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36 * 1.0
    o = bpy.data.objects.new(name, cd); S.collection.objects.link(o)
    prev = None
    for t, loc, tgt in keys:
        o.location = loc
        q = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
        prev = q.to_euler("XYZ", prev) if prev is not None else q.to_euler()
        o.rotation_euler = prev
        o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", frame=F(t))
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for fc in st.channelbag(o.animation_data.action_slot).fcurves:
                for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
                fc.update()
    return o

CULLED = []
NOHIDE = ("cloud", "hill", "ground", "sun", "fill", "rim", "moon")
def setup(shot, w, h, spp):
    t0, t1, keys, lens = SHOTS[shot]
    for o in CULLED: o.hide_render = False
    CULLED.clear()
    S.camera = cam("cam_" + shot, keys, lens)
    d = Vector(keys[0][2]) - Vector(keys[0][1]); light_for(d)
    for k_ in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try: S.render.engine = k_; break
        except Exception: pass
    S.eevee.taa_render_samples = spp
    for k, v in (("use_raytracing", False), ("shadow_ray_count", 1), ("shadow_step_count", 1), ("shadow_resolution_scale", 0.5), ("use_shadows", True)):
        try: setattr(S.eevee, k, v)
        except Exception as e: print("skip", k)
    S.render.resolution_x, S.render.resolution_y = w, h; S.render.resolution_percentage = 100
    S.view_settings.view_transform = "Standard"; S.view_settings.exposure = 0.0
    S.render.image_settings.file_format = "PNG"
    S.render.film_transparent = False
    # cull: everything that stays far below ground for the whole shot, and far-away clutter
    camp = [Vector(k[1]) for k in keys]
    fs = [F(t0), (F(t0) + F(t1)) // 2, F(t1) - 1]
    low = None
    for f in fs:
        S.frame_set(f)
        cur = {o.name for o in bpy.data.objects if o.type in ("MESH", "FONT") and o.matrix_world.translation.z < -20}
        low = cur if low is None else (low & cur)
    nh = 0
    for o in bpy.data.objects:
        if o.type not in ("MESH", "FONT") or o.name.startswith(NOHIDE): continue
        ad = o.animation_data
        if ad and ad.action and any(fc.data_path == "hide_render" for _, fc in [(o, f_) for l in ad.action.layers for st in l.strips for f_ in st.channelbag(ad.action_slot).fcurves]): continue
        far = min((o.matrix_world.translation - c).length for c in camp) > 140
        if o.name in low or far: o.hide_render = True; CULLED.append(o); nh += 1
    print("culled", nh, flush=True)
    return F(t0), F(t1) - 1

open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])) if sys.argv[0].endswith(".py") else ".", "shots_list.py"), "w").write("SH = " + repr([(k, v[0], v[1]) for k, v in SHOTS.items()]) + "\n")
if __name__ == "__main__":
    # python3 scene.py SHOTS out_dir w h spp step [single_time]
    shots = sys.argv[1].split(","); out = sys.argv[2]
    w, h, spp, step = map(int, sys.argv[3:7])
    one = [float(x) for x in sys.argv[7].split("/")] if len(sys.argv) > 7 else None
    for shot in shots:
        a, b = setup(shot, w, h, spp)
        if one is not None:
            for tt in one:
                S.frame_set(F(tt)); S.render.filepath = f"{out}/{shot}_{tt}.png"; bpy.ops.render.render(write_still=True)
            continue
        S.frame_start, S.frame_end, S.frame_step = a, b, step; S.render.use_overwrite = False; S.render.use_placeholder = True
        os.makedirs(f"{out}/{shot}", exist_ok=True)
        S.render.filepath = f"{out}/{shot}/f_"
        bpy.ops.render.render(animation=True)
        print("DONE", shot, flush=True)
