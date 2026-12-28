import bpy, math, os
from mathutils import Vector
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
OUT=os.path.join(ROOT,'output','frames'); os.makedirs(OUT,exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def mat(name,color,metal=0.0,rough=.45):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough; return m
bpy.ops.mesh.primitive_plane_add(size=24); bpy.context.object.data.materials.append(mat('Ground',(0.025,.04,.07),0,.8))
bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1,location=(0,0,1)); hero=bpy.context.object; hero.name='Hero'; hero.data.materials.append(mat('Blue_PBR',(.02,.18,.6),.45,.25)); bpy.ops.object.shade_smooth()
hero.location.z=1; hero.keyframe_insert(data_path='location',frame=1); hero.location.z=1.5; hero.rotation_euler[2]=math.pi; hero.keyframe_insert(data_path='location',frame=120); hero.keyframe_insert(data_path='rotation_euler',frame=120)
def light(name,loc,power,size,color):
 d=bpy.data.lights.new(name,'AREA'); d.energy=power; d.shape='DISK'; d.size=size; d.color=color; o=bpy.data.objects.new(name,d); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
light('Key',(3,-4,6),900,5,(.7,.82,1)); light('Fill',(-4,-2,3),350,4,(.3,.5,1)); light('Rim',(1,4,5),1000,3,(.3,.65,1))
bpy.ops.object.camera_add(location=(5,-8,4)); cam=bpy.context.object; cam.rotation_euler=(Vector((0,0,1))-cam.location).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=cam
s=bpy.context.scene; s.render.engine='BLENDER_EEVEE_NEXT'; s.render.resolution_x=720; s.render.resolution_y=1280; s.render.resolution_percentage=50; s.render.fps=24; s.frame_start=1; s.frame_end=120; s.render.image_settings.file_format='PNG'; s.render.filepath=os.path.join(OUT,'frame_'); s.view_settings.view_transform='AgX'; bpy.ops.render.render(animation=True)
