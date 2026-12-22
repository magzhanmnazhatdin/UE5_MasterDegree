"""Inventory icons of the prop items: renders the finished models (FBX + baked textures) on a transparent background.

Run: blender.exe -b --factory-startup --python prop_icons.py      (weapon icons: icon_dump.py + icon_render.py)
"""
import sys
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
from prop_kit import *

ICONS = ROOT + "/SourceAssets/Icons"
VIEW = {"Medkit": (22, 14, 0), "AmmoBox": (30, 20, 0), "Fuse": (25, 10, 32)}      # yaw, pitch, roll of the camera
for name, (yaw, pitch, roll) in VIEW.items():
    reset()
    bpy.ops.import_scene.fbx(filepath=f"{OUT}/SM_{name}.fbx")
    o = [q for q in bpy.context.scene.objects if q.type == "MESH"][0]
    im = {p: bpy.data.images.load(f"{TEX}/T_{name}_{p}.png") for p in ("D", "ORM")}
    im["ORM"].colorspace_settings.name = "Non-Color"
    m = bpy.data.materials.new("Icon"); m.use_nodes = True; g = G(m)
    d = g.n("ShaderNodeTexImage", image=im["D"]).outputs[0]
    orm = g.n("ShaderNodeSeparateColor", {0: g.n("ShaderNodeTexImage", image=im["ORM"]).outputs[0]})
    glow = g.n("ShaderNodeSeparateColor", {0: g.n("ShaderNodeVertexColor", layer_name=o.data.color_attributes[0].name).outputs[0]}).outputs[0]
    b = g.n("ShaderNodeBsdfPrincipled", {"Base Color": g.n("ShaderNodeGamma", {0: d, 1: 0.8}).outputs[0], "Roughness": orm.outputs[1], "Metallic": g.math("MULTIPLY", orm.outputs[2], 0.4),
                                         "Emission Color": d, "Emission Strength": g.math("MULTIPLY", glow, 2.0)})
    g.n("ShaderNodeOutputMaterial", {"Surface": b.outputs[0]})
    o.data.materials[0] = m
    if len(o.data.materials) > 1:
        t = bpy.data.materials.new("Glass"); t.use_nodes = True; q = t.node_tree.nodes["Principled BSDF"]
        q.inputs["Base Color"].default_value = (1, 0.55, 0.2, 1); q.inputs["Alpha"].default_value = 0.22; o.data.materials[1] = t
    s = bpy.context.scene; s.render.film_transparent = True
    s.world.use_nodes = True; s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.8, 0.85, 0.9, 1); s.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    a, e, r = R5 / 5 * yaw, R5 / 5 * pitch, R5 / 5 * roll
    f = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); s.collection.objects.link(cam); cam.data.type = "ORTHO"; s.camera = cam
    cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (-f).to_track_quat("-Z", "Y") @ Euler((0, 0, r)).to_quaternion()
    bpy.context.view_layer.update()
    pts = [cam.rotation_quaternion.inverted() @ (o.matrix_world @ v.co) for v in o.data.vertices]
    x0, x1, y0, y1 = min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts)
    cam.location = cam.rotation_quaternion @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, 3)); cam.data.ortho_scale = max(x1 - x0, y1 - y0) / 0.92
    l = bpy.data.objects.new("Key", bpy.data.lights.new("Key", "SUN")); s.collection.objects.link(l); l.data.energy = 3.5; l.data.angle = 0.3
    l.rotation_mode = "QUATERNION"; l.rotation_quaternion = (-(f + Vector((-0.5, 0, 0.7)))).to_track_quat("-Z", "Y")
    s.render.resolution_x = s.render.resolution_y = 128; s.cycles.samples = 128; s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"
    s.render.filepath = f"{ICONS}/T_Icon_{name}.png"; bpy.ops.render.render(write_still=True); print("ICON", name, flush=True)
