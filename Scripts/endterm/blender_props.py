"""Blender (headless) prop builder for BLACKOUT - Sector 7.
Models each prop from simple bevelled primitives following the ChatGPT reference sheet
(SourceAssets/Props/PropSheet.png) and exports one FBX per prop to SourceAssets/Props/.

Run: blender.exe -b --factory-startup --python blender_props.py
"""
import bpy, math, os
from mathutils import Vector

OUT = "D:/Projects/UnrealProjects/UniProjects/Task0/SourceAssets/Props"
os.makedirs(OUT, exist_ok=True)
MATS = {}


def mat(name, color, metal=0.0, rough=0.6, emit=None, strength=6.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    MATS[name] = m
    return m


def clear():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()


def bevel(o, w=0.02, seg=2):
    md = o.modifiers.new("Bevel", "BEVEL")
    md.width = w
    md.segments = seg
    md.limit_method = "ANGLE"


def box(size, loc, m, bev=0.02, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bev:
        bevel(o, bev)
    o.data.materials.append(m)
    return o


def cyl(r, depth, loc, m, rot=(0, 0, 0), verts=24, bev=0.01):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object
    if bev:
        bevel(o, bev)
    o.data.materials.append(m)
    return o


def export(name):
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    for o in objs:
        bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)) if hasattr(bpy.ops.object, "shade_smooth_by_angle") else None
    bpy.ops.export_scene.fbx(filepath=f"{OUT}/{name}.fbx", use_selection=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_UNITS", mesh_smooth_type="FACE", axis_forward="-Y", axis_up="Z")
    clear()


# palette (sampled by eye from the reference sheet)
steel = mat("M_Steel", (0.32, 0.34, 0.36), 0.9, 0.4)
dark = mat("M_DarkMetal", (0.06, 0.065, 0.07), 0.8, 0.5)
olive = mat("M_Olive", (0.2, 0.24, 0.12), 0.2, 0.6)
yellow = mat("M_HazardYellow", (0.85, 0.55, 0.02), 0.3, 0.5)
black = mat("M_Black", (0.015, 0.015, 0.015), 0.1, 0.7)
rust = mat("M_RustSteel", (0.35, 0.08, 0.04), 0.5, 0.75)
red = mat("M_PaintRed", (0.45, 0.04, 0.03), 0.2, 0.5)
green = mat("M_PaintGreen", (0.05, 0.35, 0.12), 0.1, 0.5)
white = mat("M_White", (0.85, 0.85, 0.85), 0.0, 0.5)
glass_amber = mat("M_GlowAmber", (1.0, 0.45, 0.05), 0.0, 0.3, (1.0, 0.45, 0.05), 8)
glass_cyan = mat("M_GlowCyan", (0.05, 0.6, 1.0), 0.0, 0.2, (0.05, 0.6, 1.0), 5)
glass_red = mat("M_GlowRed", (1.0, 0.05, 0.02), 0.0, 0.3, (1.0, 0.05, 0.02), 8)
glass_green = mat("M_GlowGreen", (0.1, 1.0, 0.2), 0.0, 0.3, (0.1, 1.0, 0.2), 6)

clear()
# 1 generator: chassis on skids, radiator grille, control panel with lamp, exhaust pipe
box((1.6, 0.9, 1.0), (0, 0, 0.62), yellow, 0.04)
for y in (-0.38, 0.38):
    box((1.75, 0.12, 0.12), (0, y, 0.06), dark, 0.01)
for i in range(7):
    box((0.03, 0.8, 0.6), (-0.79, 0, 0.6), dark, 0) if i == 0 else box((0.02, 0.82, 0.04), (-0.81, 0, 0.36 + i * 0.08), dark, 0)
box((0.45, 0.06, 0.5), (0.45, -0.47, 0.75), dark, 0.01)
cyl(0.05, 0.03, (0.45, -0.51, 0.9), glass_red, rot=(math.pi / 2, 0, 0))
cyl(0.035, 0.03, (0.33, -0.51, 0.68), glass_green, rot=(math.pi / 2, 0, 0))
cyl(0.035, 0.03, (0.57, -0.51, 0.68), glass_amber, rot=(math.pi / 2, 0, 0))
cyl(0.07, 0.5, (0.55, 0.25, 1.35), dark)
box((1.0, 0.7, 0.06), (0.1, 0, 1.14), steel, 0.01)
box((0.25, 0.92, 0.08), (-0.2, 0, 1.0), dark, 0.005)
export("SM_Generator")

# 2 fuse: amber glass core between steel caps
cyl(0.055, 0.22, (0, 0, 0.17), glass_amber, verts=20)
for z in (0.035, 0.305):
    cyl(0.075, 0.08, (0, 0, z), steel, verts=6)
for z in (0.0, 0.34):
    cyl(0.03, 0.03, (0, 0, z), dark, verts=12)
export("SM_Fuse")

# 3 lever box on a post: hazard striped box, slot, lamp
box((0.12, 0.12, 0.9), (0, 0, 0.45), dark, 0.01)
box((0.55, 0.3, 0.6), (0, 0, 1.15), dark, 0.02)
for i in range(5):
    box((0.11, 0.31, 0.08), (-0.22 + i * 0.11, 0, 0.88), yellow if i % 2 == 0 else black, 0)
box((0.08, 0.32, 0.12), (0, 0, 1.2), black, 0)
box((0.06, 0.06, 0.3), (0, -0.2, 1.33), steel, 0.01)
box((0.14, 0.12, 0.1), (0, -0.2, 1.5), red, 0.02)
export("SM_LeverBox")

# 4 console: pedestal, angled desk, cyan screen, keyboard
box((0.3, 0.3, 0.8), (0, 0, 0.42), steel, 0.03)
box((0.6, 0.5, 0.06), (0, 0, 0.03), yellow, 0.01)
box((0.9, 0.6, 0.08), (0, -0.05, 0.86), steel, 0.02, rot=(math.radians(-15), 0, 0))
box((0.75, 0.06, 0.5), (0, 0.18, 1.18), dark, 0.02, rot=(math.radians(10), 0, 0))
box((0.66, 0.02, 0.4), (0, 0.145, 1.18), glass_cyan, 0, rot=(math.radians(10), 0, 0))
box((0.6, 0.25, 0.03), (0, -0.12, 0.92), black, 0.005, rot=(math.radians(-15), 0, 0))
export("SM_Console")

# 5 crate: frame + panels
box((1.0, 1.0, 1.0), (0, 0, 0.5), mat("M_CrateSteel", (0.12, 0.13, 0.14), 0.7, 0.5), 0.02)
for x in (-0.48, 0.48):
    for y in (-0.48, 0.48):
        box((0.08, 0.08, 1.02), (x, y, 0.5), dark, 0.01)
for z in (0.02, 0.98):
    for y in (-0.48, 0.48):
        box((1.02, 0.08, 0.08), (0, y, z), dark, 0.01)
    for x in (-0.48, 0.48):
        box((0.08, 1.02, 0.08), (x, 0, z), dark, 0.01)
box((0.3, 0.02, 0.15), (0, -0.51, 0.7), yellow, 0)
export("SM_Crate")

# 6 barrel with ribs
cyl(0.3, 0.9, (0, 0, 0.45), rust, verts=32)
for z in (0.22, 0.68):
    cyl(0.315, 0.04, (0, 0, z), dark, verts=32)
cyl(0.05, 0.03, (0.15, 0, 0.91), dark, verts=12)
export("SM_Barrel")

# 7 server rack with blinking lights
box((0.6, 1.0, 2.1), (0, 0, 1.05), dark, 0.02)
for i in range(10):
    z = 0.25 + i * 0.18
    box((0.02, 0.9, 0.14), (-0.31, 0, z), black, 0.003)
    cyl(0.012, 0.02, (-0.325, -0.35, z), glass_green if i % 3 else glass_amber, rot=(0, math.pi / 2, 0), verts=8, bev=0)
    cyl(0.012, 0.02, (-0.325, -0.3, z), glass_cyan, rot=(0, math.pi / 2, 0), verts=8, bev=0)
export("SM_ServerRack")

# 8 medkit
box((0.4, 0.15, 0.3), (0, 0, 0.15), green, 0.02)
box((0.06, 0.02, 0.2), (0, -0.08, 0.15), white, 0)
box((0.2, 0.02, 0.06), (0, -0.08, 0.15), white, 0)
box((0.12, 0.04, 0.03), (0, 0, 0.31), dark, 0.005)
export("SM_Medkit")

# 9 ammo box
box((0.45, 0.25, 0.22), (0, 0, 0.11), olive, 0.015)
box((0.47, 0.27, 0.04), (0, 0, 0.23), olive, 0.01)
box((0.16, 0.04, 0.03), (0, 0, 0.27), dark, 0.005)
box((0.2, 0.01, 0.08), (0, -0.13, 0.12), yellow, 0)
export("SM_AmmoBox")

# 10 ceiling lamp housing
box((1.2, 0.25, 0.08), (0, 0, 0.04), dark, 0.01)
box((1.1, 0.18, 0.02), (0, 0, -0.005), white, 0)
export("SM_CeilingLamp")
print("PROPS_DONE")
