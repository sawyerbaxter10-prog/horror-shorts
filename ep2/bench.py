import sys, time
sys.argv=['x']
exec(open('scene.py').read().split('if __name__')[0])
def R(tag):
    S.render.filepath=f'test/bench_{tag}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('BENCH',tag,round(time.time()-t,1),flush=True)
setup('A1',540,960,4); S.frame_set(F(1.0)); R('warm'); R('vol4')
S.eevee.taa_render_samples=1; R('vol1')
lk=W.node_tree.nodes['World Output'].inputs['Volume'].links; W.node_tree.links.remove(lk[0])
R('novol1'); S.eevee.taa_render_samples=4; R('novol4')
S.render.resolution_x,S.render.resolution_y=720,1280; R('novol4_720')
