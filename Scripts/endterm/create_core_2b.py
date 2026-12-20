import unreal, json, sys
from pathlib import Path
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import importlib, bp_util
importlib.reload(bp_util)
from bp_util import *
out = {}
hero = unreal.load_asset("/Game/Characters/Hero/BP_HeroCharacter")
_, move = find_component(hero, "CharacterMovement")
move.set_editor_property("max_walk_speed", 380.0)
move.set_editor_property("orient_rotation_to_movement", False)
move.set_editor_property("jump_z_velocity", 520.0)
move.set_editor_property("air_control", 0.35)
move.set_editor_property("braking_deceleration_walking", 1400.0)
_, wh = find_component(hero, "WeaponHandler")
wh.set_editor_property("AttachSocket", "weapon_r")
wh.set_editor_property("StartingWeapons", [unreal.load_asset("/Game/Weapons/Blueprints/BP_Weapon_Axe").generated_class()])
_, ic = find_component(hero, "Interaction")
ic.set_editor_property("TraceDistance", 260.0)
ic.set_editor_property("TraceRadius", 18.0)
_, hc = find_component(hero, "Health")
hc.set_editor_property("MaxHealth", 150.0)
whc = unreal.get_default_object(unreal.load_asset("/Game/Core/Components/BPC_WeaponHandler").generated_class())
whc.set_editor_property("AttachSocket", "weapon_r")
lib.save_loaded_asset(unreal.load_asset("/Game/Core/Components/BPC_WeaponHandler"), False)
ich = unreal.get_default_object(unreal.load_asset("/Game/Core/Components/BPC_Interaction").generated_class())
ich.set_editor_property("TraceDistance", 260.0); ich.set_editor_property("TraceRadius", 18.0)
lib.save_loaded_asset(unreal.load_asset("/Game/Core/Components/BPC_Interaction"), False)
lib.save_loaded_asset(hero, False)
out["ok"] = [move.get_editor_property("max_walk_speed"), str(wh.get_editor_property("AttachSocket"))]
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out))
