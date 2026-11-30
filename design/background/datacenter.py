"""Data center aisle: the home page background scene.

Builds the whole scene from code (nothing is hand-modelled) and renders a still.
Colors come from palette A "Night operation" (see AGENTS.md).

Run from the repo root:
  blender --background --factory-startup --python design/background/datacenter.py -- \
      --out src/assets/backgrounds/datacenter.png --width 1920 --height 1080 --samples 128
"""

import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

# ---------------------------------------------------------------- arguments
argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
args = dict(zip(argv[::2], argv[1::2]))
OUT = os.path.abspath(args.get("--out", "datacenter.png"))
WIDTH = int(args.get("--width", 1920))
HEIGHT = int(args.get("--height", 1080))
SAMPLES = int(args.get("--samples", 64))
SAVE_BLEND = args.get("--save-blend")

random.seed(7)


# ---------------------------------------------------------------- palette
def srgb(hex_value, alpha=1.0):
    """sRGB hex -> linear RGBA, which is what Blender color inputs expect."""
    h = hex_value.lstrip("#")
    channels = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return (*linear, alpha)


NIGHT = srgb("070B11")
FOG = srgb("1E3247")
SIGNAL_WHITE = srgb("EAF0F5")
STEEL = srgb("8796A6")
TRACER_ORANGE = srgb("F0731E")
COOL_LIGHT = (0.72, 0.84, 1.0)  # light color for lamps, a colder Signal white

# ---------------------------------------------------------------- scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def link(obj):
    scene.collection.objects.link(obj)
    return obj


# ---------------------------------------------------------------- materials
def principled(name, color, roughness=0.5, metallic=0.0, emission=None, strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def emissive(name, color, strength):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    emit = nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = color
    emit.inputs["Strength"].default_value = strength
    mat.node_tree.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


rack_mat = principled("Rack", srgb("0B1017"), roughness=0.35, metallic=0.6)
server_mat = principled("ServerFace", srgb("111821"), roughness=0.45, metallic=0.4)
floor_mat = principled("Floor", srgb("05070A"), roughness=0.12, metallic=0.35)  # dark and glossy: reflects, never glows
ceiling_mat = principled("Ceiling", srgb("06090D"), roughness=0.8)
tray_mat = principled("CableTray", srgb("0E141C"), roughness=0.5, metallic=0.5)
led_white = emissive("LedWhite", SIGNAL_WHITE, 22.0)
led_steel = emissive("LedSteel", STEEL, 9.0)
led_orange = emissive("LedOrange", TRACER_ORANGE, 45.0)
panel_light = emissive("CeilingPanel", (*COOL_LIGHT, 1.0), 0.04)


# ---------------------------------------------------------------- geometry
def boxes_object(name, boxes, material):
    """Many axis-aligned boxes merged into one mesh. boxes: [((cx, cy, cz), (sx, sy, sz))]."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for (cx, cy, cz), (sx, sy, sz) in boxes:
        cube = bmesh.ops.create_cube(bm, size=1.0)
        for v in cube["verts"]:
            v.co.x = v.co.x * sx + cx
            v.co.y = v.co.y * sy + cy
            v.co.z = v.co.z * sz + cz
    bm.to_mesh(mesh)
    bm.free()
    obj = link(bpy.data.objects.new(name, mesh))
    mesh.materials.append(material)
    return obj


AISLE_HALF = 0.9  # aisle is 1.8 m wide, along +Y
RACK_DEPTH = 1.0
RACK_WIDTH = 0.6
RACK_HEIGHT = 2.2
RACKS_PER_ROW = 44  # long enough for the far end to dissolve in the fog
START_Y = 0.0

racks, servers = [], []
leds = {"white": [], "steel": [], "orange": []}

for side in (-1, 1):  # -1 = left row, +1 = right row
    front_x = side * AISLE_HALF
    center_x = side * (AISLE_HALF + RACK_DEPTH / 2)
    for i in range(RACKS_PER_ROW):
        y = START_Y + i * (RACK_WIDTH + 0.02) + RACK_WIDTH / 2
        racks.append(((center_x, y, RACK_HEIGHT / 2), (RACK_DEPTH, RACK_WIDTH, RACK_HEIGHT)))
        # servers: thin slabs on the front face, leaving some empty slots
        z = 0.15
        while z < RACK_HEIGHT - 0.2:
            unit = random.choice((0.045, 0.09, 0.09, 0.18))
            # the racks nearest the camera on the left sit behind the menu: keep them quieter
            quiet = side == -1 and i < 7
            if random.random() > (0.5 if quiet else 0.12):
                servers.append(
                    ((front_x - side * 0.01, y, z + unit / 2), (0.02, RACK_WIDTH - 0.06, unit - 0.008))
                )
                # 0-2 status LEDs near the edge of some servers, so the racks don't read as a starfield
                for _ in range(random.choice((0, 0, 1, 1, 1, 2))):
                    roll = random.random()
                    kind = "orange" if roll < 0.03 else "white" if roll < 0.35 else "steel"
                    ly = y - RACK_WIDTH / 2 + 0.05 + random.random() * 0.12
                    leds[kind].append(
                        ((front_x - side * 0.022, ly, z + unit / 2), (0.004, 0.012, 0.006))
                    )
            z += unit

boxes_object("Racks", racks, rack_mat)
boxes_object("Servers", servers, server_mat)
boxes_object("LedsWhite", leds["white"], led_white)
boxes_object("LedsSteel", leds["steel"], led_steel)
boxes_object("LedsOrange", leds["orange"], led_orange)

ROW_LENGTH = RACKS_PER_ROW * (RACK_WIDTH + 0.02)

# floor, ceiling, cable trays, ceiling light panels
boxes_object("Floor", [((0, ROW_LENGTH / 2, -0.01), (12, ROW_LENGTH + 20, 0.02))], floor_mat)
boxes_object("Ceiling", [((0, ROW_LENGTH / 2, 3.4), (12, ROW_LENGTH + 20, 0.02))], ceiling_mat)
boxes_object(
    "CableTrays",
    [((side * (AISLE_HALF + 0.5), ROW_LENGTH / 2, 2.75), (0.5, ROW_LENGTH + 4, 0.08)) for side in (-1, 1)],
    tray_mat,
)
panels = [((0, 2.0 + k * 3.0, 3.38), (0.5, 1.2, 0.01)) for k in range(int(ROW_LENGTH / 3.0) + 1)]
boxes_object("CeilingPanels", panels, panel_light)

# end wall: dark. The glow at the end of the aisle comes only from EndLight scattering in the fog,
# because an emissive wall reads as a hard-edged rectangle.
boxes_object("EndWall", [((0, ROW_LENGTH + 4.0, 1.6), (12, 0.05, 3.4))], ceiling_mat)


# ---------------------------------------------------------------- tracer trail
def tracer_trail(name, start, end, radius, segments=48):
    """A thin tube from start to end whose glow fades toward the tail (start)."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    # radius1 is the tail (bottom, z = -0.5), radius2 the head (top, z = +0.5)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=radius * 0.2, radius2=radius, depth=1.0)
    bm.to_mesh(mesh)
    bm.free()
    obj = link(bpy.data.objects.new(name, mesh))
    sx, sy, sz = start
    ex, ey, ez = end
    length = math.dist(start, end)
    obj.location = ((sx + ex) / 2, (sy + ey) / 2, (sz + ez) / 2)
    obj.scale = (1, 1, length)
    direction = (ex - sx, ey - sy, ez - sz)
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(direction))

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links_ = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    emit = nodes.new("ShaderNodeEmission")
    coords = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    mult = nodes.new("ShaderNodeMath")
    mult.operation = "MULTIPLY"
    mult.inputs[1].default_value = 140.0
    emit.inputs["Color"].default_value = TRACER_ORANGE
    links_.new(coords.outputs["Generated"], sep.inputs["Vector"])
    links_.new(sep.outputs["Z"], ramp.inputs["Fac"])
    links_.new(ramp.outputs["Color"], mult.inputs[0])
    links_.new(mult.outputs["Value"], emit.inputs["Strength"])
    links_.new(emit.outputs["Emission"], out.inputs["Surface"])
    mesh.materials.append(mat)
    return obj


TRAIL_START = (0.32, 2.6, 1.66)
TRAIL_END = (0.02, 6.8, 1.58)
tracer_trail("TracerTrail", TRAIL_START, TRAIL_END, radius=0.018)

# ---------------------------------------------------------------- lights
def area_light(name, location, size, power, color, rotation=(0, 0, 0), surfaces=1.0):
    """surfaces < 1 dims what the light does to surfaces while keeping its glow in the fog."""
    data = bpy.data.lights.new(name, "AREA")
    data.size = size
    data.energy = power
    data.color = color
    data.diffuse_factor = surfaces
    data.specular_factor = surfaces
    data.volume_factor = 1.0
    obj = link(bpy.data.objects.new(name, data))
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def point_light(name, location, power, color, radius=0.05):
    data = bpy.data.lights.new(name, "POINT")
    data.energy = power
    data.color = color
    data.shadow_soft_size = radius
    obj = link(bpy.data.objects.new(name, data))
    obj.location = location
    return obj


# ceiling lights: dim near the camera, brighter deep in the aisle for depth
for k, ((px, py, pz), _) in enumerate(panels):
    depth = py / ROW_LENGTH
    area_light(f"Ceiling{k}", (px, py, pz - 0.05), 1.0, 2 + 26 * depth, COOL_LIGHT)

# far end glow that lights the fog
# area lights shine along local -Z; -90 deg on X turns that toward the camera (-Y)
area_light(
    "EndLight", (0, ROW_LENGTH + 2.0, 1.8), 6.0, 2600, COOL_LIGHT, rotation=(math.radians(-90), 0, 0), surfaces=0.08
)
# orange light at the head of the trail, so it scatters in the fog
point_light("TracerHead", TRAIL_END, 90, TRACER_ORANGE[:3], radius=0.02)

# ---------------------------------------------------------------- atmosphere
world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = NIGHT
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

fog_mesh = bpy.data.meshes.new("FogVolume")
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bm.to_mesh(fog_mesh)
bm.free()
fog = link(bpy.data.objects.new("FogVolume", fog_mesh))
fog.location = (0, ROW_LENGTH / 2, 1.7)
fog.scale = (10, ROW_LENGTH + 12, 3.5)
fog_mat = bpy.data.materials.new("Fog")
fog_mat.use_nodes = True
fog_nodes = fog_mat.node_tree.nodes
fog_nodes.remove(fog_nodes["Principled BSDF"])
volume = fog_nodes.new("ShaderNodeVolumePrincipled")
# Scatter color is a lighter, bluer Fog: a dark scatter color only absorbs light and reads as murk.
volume.inputs["Color"].default_value = (0.42, 0.58, 0.85, 1.0)
volume.inputs["Density"].default_value = 0.13
volume.inputs["Anisotropy"].default_value = 0.5
fog_mat.node_tree.links.new(volume.outputs["Volume"], fog_nodes["Material Output"].inputs["Volume"])
fog_mesh.materials.append(fog_mat)

# ---------------------------------------------------------------- camera
cam_data = bpy.data.cameras.new("Camera")
cam_data.lens = 32
cam_data.shift_y = 0.05  # horizon a little below the middle
cam_data.dof.use_dof = True
cam_data.dof.focus_distance = 9.0  # near racks (behind the menu) fall out of focus
cam_data.dof.aperture_fstop = 1.4
camera = link(bpy.data.objects.new("Camera", cam_data))
camera.location = (-0.25, -1.2, 1.5)
# yaw left a little so the aisle vanishes on the right two thirds of the frame
camera.rotation_euler = (math.radians(90.5), 0, math.radians(9))
scene.camera = camera

# ---------------------------------------------------------------- render
engines = {item.identifier for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
eevee = scene.eevee
eevee.taa_render_samples = SAMPLES
for attr, value in (
    ("volumetric_start", 0.1),
    ("volumetric_end", 45.0),
    ("volumetric_tile_size", "4"),
    ("volumetric_samples", 96),
    ("use_volumetric_shadows", True),
    ("use_shadows", True),
    ("use_raytracing", True),
):
    if hasattr(eevee, attr):
        setattr(eevee, attr, value)

scene.render.resolution_x = WIDTH
scene.render.resolution_y = HEIGHT
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = OUT
view = scene.view_settings
try:
    view.view_transform = "AgX"
    view.look = "AgX - Medium High Contrast"
except TypeError:
    pass
view.exposure = 0.45  # just enough to read the rack silhouettes

os.makedirs(os.path.dirname(OUT), exist_ok=True)
if SAVE_BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAVE_BLEND))
bpy.ops.render.render(write_still=True)
print(f"[datacenter] engine={scene.render.engine} wrote {OUT}")
