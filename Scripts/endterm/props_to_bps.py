"""Fits the Blender props into the gameplay Blueprints: mesh, moving parts and status lamps sit exactly on the sockets of the models.

A prop looks along +Y after import, the Blueprints face -Y, so interactables turn the mesh by 180 degrees.
"""
import unreal, sys, json
from pathlib import Path
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import bp_util as u
L = unreal.load_asset
P = lambda n: L("/Game/Props/" + n)
G = lambda n: L("/Game/Gameplay/" + n)
V = unreal.Vector
out = {}


def place(bp, comp, loc, scale, mesh=None, mats=None, rot=(0, 0, 0)):
    _, c = u.find_component(bp, comp)
    c.set_editor_property("relative_location", V(*loc))
    c.set_editor_property("relative_scale3d", V(*(scale if isinstance(scale, tuple) else (scale,) * 3)))
    if hasattr(c, "relative_rotation"):
        c.set_editor_property("relative_rotation", unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]))
    if mesh:
        c.set_editor_property("static_mesh", mesh)
    if mats is not None:
        c.set_editor_property("override_materials", mats)
    return c


for n, m in (("BP_Generator", "SM_Generator"), ("BP_Switch", "SM_LeverBox"), ("BP_SequenceConsole", "SM_Console")):
    bp = G(n); d = u.cdo(bp)
    out[n] = [str(d.get_editor_property("DisplayMesh").get_name()), str(d.get_editor_property("MeshTransform").rotation.rotator().yaw)]
    d.set_editor_property("DisplayMesh", P(m))
    d.set_editor_property("MeshTransform", unreal.Transform(V(0, 0, 0), unreal.Rotator(roll=0, pitch=0, yaw=180), V(1, 1, 1)))

gen, sw, pl = G("BP_Generator"), G("BP_Switch"), G("BP_PowerLight")
place(gen, "StatusLight", (-57, -46.5, 86.5), 0.066)
_, g = u.find_component(gen, "Glow"); g.set_editor_property("relative_location", V(-57, -95, 95))
place(sw, "Handle", (0, -12.5, 121.5), 1.0, P("SM_LeverHandle"), [])
place(sw, "Lamp", (-22.2, -8.6, 122), 0.056)
place(pl, "Fixture", (0, 0, 10), 1.0, P("SM_CeilingLamp"), []).set_editor_property("cast_shadow", False)     # the light source hangs right under it
for bp in (gen, sw, G("BP_SequenceConsole"), pl):
    u.compile_save(bp)
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out))
