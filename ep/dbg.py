import sys; sys.argv=['x','A','fr']
exec(open('scene.py').read().split('if __name__')[0])
from mathutils import Vector
S.frame_set(F(17.0)); bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type=='MESH' and (o.name.startswith('mbN12') or o.name.startswith('gus_head') or o.name.startswith('gus_torso')):
        bb=[o.matrix_world@Vector(c) for c in o.bound_box]
        print(o.name, [round(min(v[i] for v in bb),2) for i in range(3)], [round(max(v[i] for v in bb),2) for i in range(3)])
