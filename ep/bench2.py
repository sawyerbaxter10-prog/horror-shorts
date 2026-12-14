import sys, time; sys.argv=['x','B','test','540','960','4','5.0']
exec(open('scene.py').read().split('if __name__')[0])
t0,t1,keys,lens=SHOTS['B']; c=cam('cb',keys,lens); S.camera=c
for n in WF_NAMES: bpy.data.objects[n].hide_render=True
S.view_settings.view_transform='Standard'; S.view_settings.exposure=0.6
S.frame_set(F(5.0))
S.render.resolution_x,S.render.resolution_y=540,960
def R(tag):
    S.render.filepath=f'test/bench_{tag}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('BENCH',tag,round(time.time()-t,1),flush=True)
S.render.engine='BLENDER_EEVEE'; S.eevee.taa_render_samples=1; R('ee1a'); R('ee1b')
S.render.engine='CYCLES'; cy=S.cycles; cy.samples=8; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
cy.max_bounces=3; cy.volume_bounces=0; cy.use_adaptive_sampling=False
try: cy.volume_step_rate=4
except: pass
R('cy8vol')
W.node_tree.links.remove(W.node_tree.nodes['World Output'].inputs['Volume'].links[0]); R('cy8novol')
cy.samples=16; R('cy16novol')
