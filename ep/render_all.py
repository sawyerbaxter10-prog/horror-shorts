import sys, os
sys.argv = ['x', 'A', 'fr']
exec(open('scene.py').read().split('if __name__')[0])
order = sys.stdin.read().split() if False else os.environ.get('SHOTS', 'A B C1 C2 D1 D2 E1 E2 F1 F2 G').split()
S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = int(os.environ.get('SPP', '1'))
S.render.resolution_x, S.render.resolution_y = 540, 960
S.view_settings.view_transform = 'Standard'; S.view_settings.exposure = 0.6
S.render.image_settings.file_format = 'PNG'
S.frame_step = 2
if os.environ.get('NOVOL'):
    lk=W.node_tree.nodes['World Output'].inputs['Volume'].links
    if lk: W.node_tree.links.remove(lk[0])
    bpy.data.objects['b_skirt'].hide_render=True
    cl=bpy.data.lights.new('ceil','POINT'); cl.energy=150; cl.color=(1,0.7,0.45); co=bpy.data.objects.new('ceil',cl); S.collection.objects.link(co); co.location=(BX-0.5,3.5,4.5)
for shot in order:
    t0, t1, keys, lens = SHOTS[shot]
    c = cam('cam_' + shot, keys, lens); S.camera = c
    for n in WF_NAMES: bpy.data.objects[n].hide_render = (shot != 'G')
    for o in bpy.data.objects:
        if o.name.startswith('hS4'): o.hide_render = (shot == 'G')
    a, b = F(t0), F(t1) - 1
    if os.environ.get('ONE'): a = b = F(float(os.environ['ONE_T'] if shot == order[0] else t0) ) if False else int((a + b) / 2)
    S.frame_start, S.frame_end = a, b
    os.makedirs(f'fr/{shot}', exist_ok=True)
    S.render.filepath = f'fr/{shot}/f_'
    bpy.ops.render.render(animation=True)
    print('DONE', shot, flush=True)
