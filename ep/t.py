import bpy,time
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
s.render.resolution_x=540;s.render.resolution_y=960
s.render.filepath='/tmp/t.png'
t=time.time();bpy.ops.render.render(write_still=True);print('eevee',time.time()-t)
