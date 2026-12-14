import sys, time; sys.argv=['x','B','test','540','960','4','5.0']
exec(open('scene.py').read().split('if __name__')[0])
t0,t1,keys,lens=SHOTS['B']; c=cam('cb',keys,lens); S.camera=c
for n in WF_NAMES: bpy.data.objects[n].hide_render=True
S.render.engine='BLENDER_EEVEE'; S.view_settings.view_transform='Standard'; S.view_settings.exposure=0.6
S.frame_set(F(5.0))
def R(tag):
    S.render.filepath=f'test/bench_{tag}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('BENCH',tag,round(time.time()-t,1),flush=True)
S.render.resolution_x,S.render.resolution_y=540,960
S.eevee.taa_render_samples=4; R('warm')
R('540s4vol')
S.render.resolution_x,S.render.resolution_y=720,1280; R('720s4vol')
S.render.resolution_x,S.render.resolution_y=540,960
W.node_tree.links.remove(W.node_tree.nodes['World Output'].inputs['Volume'].links[0]); R('540s4novol')
for l in bpy.data.lights:
    if l.type=='POINT': l.use_shadow=False
R('540s4novol_noshadow')
