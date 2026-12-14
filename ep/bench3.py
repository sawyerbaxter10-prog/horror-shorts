import sys, time; sys.argv=['x','B','test','540','960','4','5.0']
exec(open('scene.py').read().split('if __name__')[0])
t0,t1,keys,lens=SHOTS['B']; c=cam('cb',keys,lens); S.camera=c
for n in WF_NAMES: bpy.data.objects[n].hide_render=True
print('BENCH nobj',len(bpy.data.objects))
st=[o for o in S.objects if o.type=='MESH' and o.parent is None and o.animation_data is None and not o.name.startswith(('wf_','ww_','cur_','hS4','b_'))]
bpy.ops.object.select_all(action='DESELECT')
for o in st: o.select_set(True)
bpy.context.view_layer.objects.active=st[0]; bpy.ops.object.join()
print('BENCH nobj',len(bpy.data.objects))
S.view_settings.view_transform='Standard'; S.view_settings.exposure=0.6
S.frame_set(F(5.0)); S.render.resolution_x,S.render.resolution_y=540,960
def R(tag):
    S.render.filepath=f'test/bench_{tag}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('BENCH',tag,round(time.time()-t,1),flush=True)
S.render.engine='BLENDER_EEVEE'; S.eevee.taa_render_samples=1; R('j1a'); R('j1b')
S.eevee.taa_render_samples=4; R('j4')
S.render.resolution_x,S.render.resolution_y=720,1280; R('j4_720')
S.eevee.use_shadows=False if hasattr(S.eevee,'use_shadows') else None; R('j4_720_ns')
