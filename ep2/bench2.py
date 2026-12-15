import sys, time
sys.argv=['x']
exec(open('scene.py').read().split('if __name__')[0])
def R(tag):
    S.render.filepath=f'test/bench_{tag}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('BENCH',tag,round(time.time()-t,1),flush=True)
setup('A1',540,960,2); S.frame_set(F(1.0)); R('warm'); R('vol2')
for l in bpy.data.lights:
    if l.type=='POINT': l.use_shadow=False
R('vol2_noshadow')
S.frame_set(F(1.1)); R('vol2_noshadow_nextframe')
