"""Spawn SKM_Swat and Manny side by side playing the same Manny animation, for a visual check."""
import unreal, json
from pathlib import Path

ANIM = globals().get("ANIM_PATH", "/Game/Characters/Mannequins/Anims/Unarmed/Jog/MF_Unarmed_Jog_Fwd")
TIME = globals().get("ANIM_TIME", 0.3)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("RigTest_"):
        eas.destroy_actor(a)
base = unreal.Vector(0, 0, 20000)
out = {"world": world.get_path_name()}
anim = unreal.load_asset(ANIM)
for i, (mesh_path, label) in enumerate([("/Game/Characters/Swat/Mesh/SKM_Swat", "RigTest_Swat"),
                                        ("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple", "RigTest_Manny")]):
    loc = base + unreal.Vector(i * 120.0, 0, 0)
    act = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, loc, unreal.Rotator(0, 0, 0))
    act.set_actor_label(label)
    comp = act.skeletal_mesh_component
    comp.set_skinned_asset_and_update(unreal.load_asset(mesh_path))
    comp.set_update_animation_in_editor(True)
    comp.override_animation_data(anim, False, True, TIME, 0.0)
    comp.set_position(TIME, False)
out["base"] = [base.x, base.y, base.z]
# a floor and a light so the capture is readable
floor = eas.spawn_actor_from_class(unreal.StaticMeshActor, base + unreal.Vector(60, 0, -2), unreal.Rotator(0, 0, 0))
floor.set_actor_label("RigTest_Floor")
floor.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
floor.set_actor_scale3d(unreal.Vector(6, 6, 1))
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out))
