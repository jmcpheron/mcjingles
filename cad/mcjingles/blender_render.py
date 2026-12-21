"""Render one STL to a picture (JPEG or PNG, by file extension). Run by Blender, not by Python directly:

    blender --background --factory-startup --python blender_render.py -- \
        model.stl picture.jpg [width] [samples]

``mcjingles render`` does this for you.
"""

import math
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1 :]
model, target = argv[0], argv[1]
width = int(argv[2]) if len(argv) > 2 else 1400
samples = int(argv[3]) if len(argv) > 3 else 96

# Colour by what the file is: cookies are dough, everything else is printed plastic.
name = model.replace("\\", "/").rsplit("/", 1)[-1]
if name.startswith(("cookie-", "stamped-")):
    colour, roughness = (0.76, 0.52, 0.27, 1.0), 0.85
elif name.startswith("master-"):
    colour, roughness = (0.80, 0.80, 0.78, 1.0), 0.45
else:
    colour, roughness = (0.55, 0.07, 0.06, 1.0), 0.40  # holiday-red filament

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

bpy.ops.wm.stl_import(filepath=model)
part = bpy.context.selected_objects[0]

# Centre the part on the origin, sitting on the floor.
corners = [part.matrix_world @ Vector(c) for c in part.bound_box]
low = Vector(tuple(min(c[i] for c in corners) for i in range(3)))
high = Vector(tuple(max(c[i] for c in corners) for i in range(3)))
size = high - low
part.location -= Vector(((low.x + high.x) / 2, (low.y + high.y) / 2, low.z))

material = bpy.data.materials.new("part")
material.use_nodes = True
shader = material.node_tree.nodes["Principled BSDF"]
shader.inputs["Base Color"].default_value = colour
shader.inputs["Roughness"].default_value = roughness
part.data.materials.append(material)

# A big matte floor to catch shadows.
reach = max(size.x, size.y)
bpy.ops.mesh.primitive_plane_add(size=reach * 40)
floor = bpy.context.active_object
floor_material = bpy.data.materials.new("floor")
floor_material.use_nodes = True
floor_shader = floor_material.node_tree.nodes["Principled BSDF"]
floor_shader.inputs["Base Color"].default_value = (0.93, 0.89, 0.82, 1.0)
floor_shader.inputs["Roughness"].default_value = 0.9
floor.data.materials.append(floor_material)

# Camera: looking down at the part from the front, backed off just far enough
# that every corner of its bounding box is in frame.
aspect = 3 / 2
wide_angle = math.radians(28)
tall_angle = 2 * math.atan(math.tan(wide_angle / 2) / aspect)
# Tall stacks of parts are seen from lower down and a little to one side.
stack = name.startswith("assembly-")
elevation = math.radians(22 if stack else 52)
turn = math.radians(-38 if stack else 0)
centre = Vector((0, 0, size.z * 0.5))
toward_camera = Vector(
    (math.sin(turn) * math.cos(elevation), -math.cos(turn) * math.cos(elevation), math.sin(elevation))
)
right = Vector((math.cos(turn), math.sin(turn), 0))
up = toward_camera.cross(right) * -1
distance = 0.0
for sx in (-0.5, 0.5):
    for sy in (-0.5, 0.5):
        for sz in (-0.5, 0.5):
            corner = Vector((sx * size.x, sy * size.y, sz * size.z))
            near = corner.dot(toward_camera)
            distance = max(
                distance,
                near + abs(corner.dot(right)) / math.tan(wide_angle / 2),
                near + abs(corner.dot(up)) / math.tan(tall_angle / 2),
            )
distance *= 1.25
camera_data = bpy.data.cameras.new("camera")
camera_data.angle = wide_angle
camera_data.clip_end = distance * 10
camera = bpy.data.objects.new("camera", camera_data)
scene.collection.objects.link(camera)
camera.location = centre + toward_camera * distance
camera.rotation_euler = (centre - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = camera

# A low sun from the upper left makes shallow relief readable; the sky fills the shadows.
sun_data = bpy.data.lights.new("sun", "SUN")
sun_data.energy = 2.0
sun_data.angle = math.radians(12)
sun = bpy.data.objects.new("sun", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = Vector((0.55, -0.45, -0.70)).to_track_quat("-Z", "Y").to_euler()

world = bpy.data.worlds.new("world")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.93, 0.89, 0.82, 1.0)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55
scene.world = world

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = samples
scene.cycles.use_denoising = True
scene.render.resolution_x = width
scene.render.resolution_y = int(width / aspect)
scene.render.resolution_percentage = 100
if target.lower().endswith((".jpg", ".jpeg")):
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90
else:
    scene.render.image_settings.file_format = "PNG"
scene.render.filepath = target
scene.view_settings.view_transform = "Standard"

bpy.ops.render.render(write_still=True)
