import sys, time
T = [x.split(':') for x in sys.argv[1].split(',')]; out = sys.argv[2]; RW, RH, SPP = map(int, sys.argv[3:6])
sys.argv = ['scene.py']
exec(open(__import__('os').environ.get('SCENE','scene.py')).read().split('if __name__')[0])
for shot, ts in T:
    setup(shot, RW, RH, SPP)
    for t in ts.split('/'):
        S.frame_set(F(float(t)))
        S.render.filepath = f"{out}/{shot}_{t}.png"; t0 = time.time(); bpy.ops.render.render(write_still=True); print('TIME', shot, t, round(time.time() - t0, 1), flush=True)
