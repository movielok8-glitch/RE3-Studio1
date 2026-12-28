import bpy, math, os
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT = os.path.join(ROOT, 'output', 'frames')
os.makedirs(OUT, exist_ok=True)

# Clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def mat(name, color, metal=0.0, rough=0.45):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Metallic'].default_value = metal
    shader.inputs['Roughness'].default_value = rough
    return material

# Ground and animated hero object
bpy.ops.mesh.primitive_plane_add(size=24)
bpy.context.object.data.materials.append(mat('Ground', (0.025, 0.04, 0.07), 0, 0.8))

bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(0, 0, 1))
hero = bpy.context.object
hero.name = 'Hero'
hero.data.materials.append(mat('Blue_PBR', (0.02, 0.18, 0.6), 0.45, 0.25))
bpy.ops.object.shade_smooth()

# 10 seconds at 24 FPS = 240 frames
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 240
hero.location.z = 1
hero.keyframe_insert(data_path='location', frame=1)
hero.location.z = 1.5
hero.rotation_euler[2] = math.pi
hero.keyframe_insert(data_path='location', frame=240)
hero.keyframe_insert(data_path='rotation_euler', frame=240)

def add_area_light(name, location, power, size, color):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = power
    data.shape = 'DISK'
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector((0, 0, 1)) - obj.location).to_track_quat('-Z', 'Y').to_euler()

add_area_light('Key', (3, -4, 6), 900, 5, (0.7, 0.82, 1))
add_area_light('Fill', (-4, -2, 3), 350, 4, (0.3, 0.5, 1))
add_area_light('Rim', (1, 4, 5), 1000, 3, (0.3, 0.65, 1))

bpy.ops.object.camera_add(location=(5, -8, 4))
camera = bpy.context.object
camera.rotation_euler = (Vector((0, 0, 1)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = camera

# Engine name changed in Blender 4.2; support older packaged versions too.
try:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception:
    scene.render.engine = 'BLENDER_EEVEE'

scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 50
scene.render.fps = 24
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(OUT, 'frame_')
scene.view_settings.view_transform = 'AgX'

bpy.ops.render.render(animation=True)
print('RE3 benchmark complete: expected 240 frames (10 seconds at 24 FPS).')
