"""First procedural 3D scene prototype driven by the RE3 scene recipe.

Builds a stylized-realistic aircraft lavatory set, ashtray prop, guide mannequin,
three camera beats and a short preview render. It is a procedural blockout:
not a finished photoreal human, rig, or production-quality animation.
"""
import bpy
import json
import math
import os
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RECIPE_PATH = os.path.join(ROOT, "output", "scene_recipe.json")
OUT_DIR = os.path.join(ROOT, "output", "production_frames")
os.makedirs(OUT_DIR, exist_ok=True)

with open(RECIPE_PATH, encoding="utf-8") as handle:
    recipe = json.load(handle)

if recipe.get("selected_format") != "explainer":
    raise RuntimeError("This first scene prototype currently supports the explainer sample only.")

# Reset scene.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights, bpy.data.materials):
    for block in list(datablocks):
        if block.users == 0:
            datablocks.remove(block)

def material(name, color, metallic=0.0, roughness=0.45):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    return mat

def cube(name, loc, scale, mat, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Soft manufactured edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj

def cylinder(name, loc, radius, depth, mat, vertices=48, rotation=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    obj = bpy.context.object
    obj.name = name
    if rotation:
        obj.rotation_euler = rotation
    if mat:
        obj.data.materials.append(mat)
    bevel = obj.modifiers.new("Edge highlights", "BEVEL")
    bevel.width = 0.025
    bevel.segments = 3
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj

def sphere(name, loc, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    if mat:
        obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj

def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

# Palette.
wall = material("Warm ivory aircraft composite", (0.62, 0.68, 0.72), 0.08, 0.34)
panel = material("Cool grey cabin panels", (0.20, 0.27, 0.32), 0.18, 0.38)
floor_mat = material("Dark non-slip floor", (0.055, 0.075, 0.09), 0.05, 0.72)
metal = material("Brushed stainless steel", (0.48, 0.55, 0.60), 0.82, 0.24)
mirror = material("Mirror glass", (0.22, 0.32, 0.38), 0.72, 0.12)
navy = material("Guide navy uniform", (0.025, 0.07, 0.16), 0.05, 0.55)
skin = material("Guide warm skin tone", (0.48, 0.28, 0.19), 0.0, 0.62)
dark = material("Dark details", (0.012, 0.018, 0.024), 0.15, 0.35)

# Compact lavatory set.
cube("Lavatory floor", (0, 0, -0.12), (4.2, 4.8, 0.24), floor_mat, 0.08)
cube("Rear wall", (0, 2.25, 1.55), (4.2, 0.18, 3.1), wall)
cube("Left wall", (-2.05, 0, 1.55), (0.18, 4.5, 3.1), wall)
cube("Right wall", (2.05, 0, 1.55), (0.18, 4.5, 3.1), wall)
cube("Ceiling panel", (0, 0, 3.08), (4.2, 4.5, 0.16), panel)
cube("Lavatory door", (1.95, -1.25, 1.48), (0.12, 1.35, 2.75), panel, 0.06)
cube("Door trim", (1.86, -1.25, 1.48), (0.07, 1.48, 2.9), metal, 0.025)
cube("Door handle", (1.77, -1.65, 1.42), (0.08, 0.24, 0.07), metal, 0.025)

# Sink and mirror.
cube("Sink counter", (-1.35, 1.65, 0.92), (1.05, 0.72, 0.16), metal, 0.10)
sphere("Sink basin", (-1.35, 1.62, 0.99), (0.40, 0.25, 0.09), dark)
cylinder("Faucet", (-1.35, 1.86, 1.15), 0.045, 0.32, metal)
cube("Mirror", (-1.35, 2.12, 2.05), (0.95, 0.035, 1.05), mirror, 0.025)
cube("Mirror frame top", (-1.35, 2.08, 2.60), (1.04, 0.07, 0.05), metal)
cube("Mirror frame bottom", (-1.35, 2.08, 1.50), (1.04, 0.07, 0.05), metal)

# Ashtray compartment on door-side wall: a fixed safety fixture, not a smoking demonstration.
cube("Ashtray mounting plate", (1.82, -0.05, 1.62), (0.08, 0.48, 0.40), dark, 0.035)
cube("Ashtray metal rim", (1.765, -0.05, 1.62), (0.045, 0.40, 0.30), metal, 0.035)
cube("Ashtray dark recess", (1.735, -0.05, 1.62), (0.025, 0.29, 0.20), dark, 0.02)
for y in (-0.14, 0.04):
    cube("Ashtray slot detail", (1.716, y, 1.62), (0.018, 0.025, 0.13), metal, 0.008)

# Simple guide mannequin blockout (not a finished rigged character).
sphere("Guide head", (-0.35, -0.55, 2.05), (0.25, 0.23, 0.31), skin)
cube("Guide torso", (-0.35, -0.55, 1.48), (0.55, 0.32, 0.72), navy, 0.12)
cylinder("Guide neck", (-0.35, -0.55, 1.82), 0.10, 0.16, skin)
for x in (-0.62, -0.08):
    cylinder("Guide leg", (x, -0.55, 0.65), 0.12, 0.68, navy)
    sphere("Guide shoe", (x, -0.68, 0.28), (0.14, 0.24, 0.09), dark)
for x in (-0.68, -0.02):
    cylinder("Guide arm", (x, -0.55, 1.49), 0.085, 0.58, navy, rotation=(0, 0, math.radians(12 if x < -0.3 else -12)))

# Lighting.
world = bpy.data.worlds.new("Cabin ambient") if not bpy.data.worlds else bpy.data.worlds[0]
scene = bpy.context.scene
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.20, 0.25, 0.31, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35

def area_light(name, location, target, power, size, color):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.shape = "DISK"
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    look_at(obj, target)

area_light("Soft cabin key", (0.0, -1.0, 2.85), (0, 0.5, 1.2), 420, 3.0, (0.78, 0.86, 1.0))
area_light("Warm sink fill", (-1.2, 1.0, 2.6), (-0.5, 0, 1.4), 180, 2.0, (1.0, 0.82, 0.65))
area_light("Door rim", (1.2, 1.3, 2.7), (1.4, 0, 1.5), 260, 1.5, (0.55, 0.72, 1.0))

# Animated camera coverage across three beats.
bpy.ops.object.camera_add()
camera = bpy.context.object
camera.name = "RE3 Cinematic Camera"
scene.camera = camera
shots = recipe.get("shots", [])
duration = float(recipe.get("duration_seconds", 12))
fps = int(recipe.get("fps", 24))
scene.frame_start = 1
scene.frame_end = max(2, int(duration * fps))
views = [
    ((4.8, -5.8, 3.0), (0.0, 0.0, 1.35)),       # establish room
    ((3.0, -2.2, 2.0), (1.72, -0.05, 1.62)),    # close-up fixture
    ((4.5, -4.4, 2.65), (0.1, 0.1, 1.45)),      # pull back
]
for idx, shot in enumerate(shots[:3]):
    start_frame = max(1, int(float(shot["start_seconds"]) * fps) + 1)
    end_frame = min(scene.frame_end, int(float(shot["end_seconds"]) * fps))
    pos, target = views[min(idx, len(views)-1)]
    camera.location = pos
    look_at(camera, target)
    camera.keyframe_insert(data_path="location", frame=start_frame)
    camera.keyframe_insert(data_path="rotation_euler", frame=start_frame)
    camera.keyframe_insert(data_path="location", frame=end_frame)
    camera.keyframe_insert(data_path="rotation_euler", frame=end_frame)

# Smooth transitions.
if camera.animation_data and camera.animation_data.action:
    for fc in camera.animation_data.action.fcurves:
        for key in fc.keyframe_points:
            key.interpolation = "BEZIER"

camera.data.lens = 42
try:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
except Exception:
    scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = int(recipe["resolution"]["width"])
scene.render.resolution_y = int(recipe["resolution"]["height"])
scene.render.resolution_percentage = 50
scene.render.fps = fps
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(OUT_DIR, "frame_")
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.color_mode = "RGBA"

# Render a preview with the same duration as the brief.
bpy.ops.render.render(animation=True)
print("RE3 procedural scene preview complete.")
print("Format:", recipe["selected_format"])
print("Frames:", scene.frame_end)
print("Output:", OUT_DIR)
print("Limitations: blockout geometry and mannequin only; no rigged human animation or voiceover.")
