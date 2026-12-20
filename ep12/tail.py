def fcs_of(act):
    try: return list(act.fcurves)
    except AttributeError: return [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
# eased motion: short gaps ease (bezier); long holds stay put, then ease over the last 8 frames;
# never ease across a cut or for visibility/light switches
CUTS = {F(v[0]) for v in SHOTS.values()}
for act in bpy.data.actions:
    for fc in fcs_of(act):
        kps = fc.keyframe_points
        if fc.data_path in ("hide_render", "energy") or len(kps) < 2:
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
            if int(k1.co[0]) in CUTS or (g > 15 and abs(k1.co[1] - k0.co[1]) > 1e-6) or abs(k1.co[1] - k0.co[1]) < 1e-9:
                k0.interpolation = "CONSTANT"
            else:
                k0.interpolation = "BEZIER"; k0.handle_right_type = "AUTO_CLAMPED"; k1.handle_left_type = "AUTO_CLAMPED"
        pts[-1].interpolation = "CONSTANT"
        fc.update()

# toy-like bevelled edges on every block
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith(("cloud", "bunting", "fences", "ground", "road")) or len(o.data.vertices) != 8: continue
    d = min(o.dimensions) if min(o.dimensions) > 0 else 0.1
    sc = max(min(o.scale), 1e-3)
    bv = o.modifiers.new("bev", "BEVEL"); bv.width = min(0.06, 0.22 * d) / sc; bv.segments = 2; bv.limit_method = "NONE"; bv.use_clamp_overlap = True

# ---------- cameras ----------
def cam(name, keys, lens=28):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 600
    o = bpy.data.objects.new(name, cd); S.collection.objects.link(o)
    prev = None
    for t, loc, tgt in keys:
        o.location = loc
        q = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
        prev = q.to_euler("XYZ", prev) if prev is not None else q.to_euler()
        o.rotation_euler = prev
        o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", frame=F(t))
    return o

def setup(shot, w, h, spp):
    t0, t1, keys, lens = SHOTS[shot]
    S.camera = cam("cam_" + shot, keys, lens)
    for o in bpy.data.objects:
        pass
    try: S.render.engine = "BLENDER_EEVEE_NEXT"
    except Exception: S.render.engine = "BLENDER_EEVEE"
    S.eevee.taa_render_samples = spp
    for k, v in (("use_raytracing", False), ("shadow_ray_count", 1), ("shadow_step_count", 1), ("shadow_resolution_scale", 0.5), ("use_shadows", True), ("use_gtao", False), ("use_bloom", False)):
        try: setattr(S.eevee, k, v)
        except Exception as e: print("skip", k)
    try: S.eevee.volumetric_tile_size = "8"; S.eevee.volumetric_samples = 24; S.eevee.use_volumetric_shadows = False
    except Exception as e: print(e)
    S.render.resolution_x, S.render.resolution_y = w, h
    S.view_settings.view_transform = "Standard"; S.view_settings.exposure = 0.0
    S.render.image_settings.file_format = "PNG"
    return F(t0), F(t1) - 1

if __name__ == "__main__":
    # python3 scene.py SHOTS out_dir w h spp step [single_time]
    shots = sys.argv[1].split(","); out = sys.argv[2]
    w, h, spp, step = map(int, sys.argv[3:7])
    one = float(sys.argv[7]) if len(sys.argv) > 7 else None
    for shot in shots:
        a, b = setup(shot, w, h, spp)
        if one is not None:
            S.frame_set(F(one)); S.render.filepath = f"{out}/{shot}_{one}.png"; bpy.ops.render.render(write_still=True); continue
        S.frame_start, S.frame_end, S.frame_step = a, b, step; S.render.use_overwrite = False; S.render.use_placeholder = True
        os.makedirs(f"{out}/{shot}", exist_ok=True)
        S.render.filepath = f"{out}/{shot}/f_"
        bpy.ops.render.render(animation=True)
        print("DONE", shot, flush=True)
