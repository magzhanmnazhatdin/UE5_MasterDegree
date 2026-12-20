"""Puts the Blender props on the gameplay blueprints through DisplayMesh/MeshTransform data (base components stay generic)."""
import unreal, sys
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import bp_util as u
L = unreal.load_asset
P = lambda n: L("/Game/Props/" + n)
G = lambda n: L("/Game/Gameplay/" + n)


def T(loc=(0, 0, 0), s=1.0, yaw=0.0):
    return unreal.Transform(unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=0, yaw=yaw), unreal.Vector(s, s, s))


# reset the shared base templates
for base, loc, sc in (("BP_InteractableBase", (0, 0, 50), (0.5, 0.5, 1.0)), ("BP_PickupBase", (0, 0, 50), (0.3, 0.3, 0.3))):
    bp = G(base)
    _, c = u.find_component(bp, "Mesh")
    c.set_editor_property("static_mesh", L("/Engine/BasicShapes/Cube"))
    c.set_editor_property("relative_location", unreal.Vector(*loc))
    c.set_editor_property("relative_scale3d", unreal.Vector(*sc))
    c.set_editor_property("relative_rotation", unreal.Rotator(0, 0, 0))
    c.set_material(0, L("/Game/Gameplay/Materials/MI_MetalDark" if base == "BP_InteractableBase" else "/Game/Gameplay/Materials/MI_GlowGreen"))
    u.compile_save(bp)
    d = u.cdo(bp)
    d.set_editor_property("MeshTransform", unreal.Transform(unreal.Vector(*loc), unreal.Rotator(0, 0, 0), unreal.Vector(*sc)))
    u.compile_save(bp)

data = {
    "BP_Generator": ("SM_Generator", T()),
    "BP_KeyItem": ("SM_Fuse", T((0, 0, 40), 1.4)),
    "BP_Switch": ("SM_LeverBox", T()),
    "BP_SequenceConsole": ("SM_Console", T()),
    "BP_Pickup_Health": ("SM_Medkit", T((0, 0, 25), 1.3)),
    "BP_Pickup_Ammo": ("SM_AmmoBox", T((0, 0, 25), 1.3)),
}
for n, (m, t) in data.items():
    bp = G(n)
    u.BT.compile_blueprint(bp)
    d = u.cdo(bp)
    d.set_editor_property("DisplayMesh", P(m))
    d.set_editor_property("MeshTransform", t)
    u.compile_save(bp)
# weapon pickups keep the base glowing block but smaller
bp = G("BP_Pickup_Weapon"); u.BT.compile_blueprint(bp)
d = u.cdo(bp); d.set_editor_property("MeshTransform", T((0, 0, 40), 0.25)); u.compile_save(bp)
for n in ("BP_Generator", "BP_KeyItem", "BP_Switch", "BP_SequenceConsole"):
    u.compile_save(G(n))
