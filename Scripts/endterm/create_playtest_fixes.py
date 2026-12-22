"""Fixes found by playing the packaged build: enemy sight, mouse wheel weapon switching, ammo spending."""
import sys, json
from pathlib import Path
import unreal
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import bp_util as u
L = unreal.load_asset
out = {}

# ---------- sight: the config has to be owned by the component, or it is lost on save
ctrl = L("/Game/Characters/Enemies/AI/BP_EnemyController")
_, perc = u.find_component(ctrl, "Perception")
sight = unreal.new_object(unreal.AISenseConfig_Sight, outer=perc)
sight.set_editor_property("sight_radius", 2600.0)
sight.set_editor_property("lose_sight_radius", 3200.0)
sight.set_editor_property("peripheral_vision_angle_degrees", 70.0)
aff = sight.get_editor_property("detection_by_affiliation")
for k in ("detect_enemies", "detect_neutrals", "detect_friendlies"):
    aff.set_editor_property(k, True)
sight.set_editor_property("detection_by_affiliation", aff)
sight.set_editor_property("max_age", 4.0)
perc.set_editor_property("senses_config", [sight])
u.compile_save(ctrl)
_, perc = u.find_component(ctrl, "Perception")
out["sight"] = [str(s.get_path_name()) if s else None for s in perc.get_editor_property("senses_config")]

# ---------- mouse wheel (number keys do not reach the game with the Kazakh keyboard layout)
path = "/Game/Input/Actions/IA_CycleWeapon"
ia = L(path) if u.lib.does_asset_exist(path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(
    "IA_CycleWeapon", "/Game/Input/Actions", unreal.InputAction, unreal.InputAction_Factory())
ia.set_editor_property("value_type", unreal.InputActionValueType.AXIS1D)
u.lib.save_loaded_asset(ia, False)
imc = L("/Game/Input/IMC_Default")
have = [m.get_editor_property("action") for m in imc.get_editor_property("default_key_mappings").get_editor_property("mappings")]
if ia not in have:
    key = unreal.Key(); key.set_editor_property("key_name", "MouseWheelAxis")
    imc.map_key(ia, key)
    u.lib.save_loaded_asset(imc, False)
out["imc"] = [str(m.get_editor_property("key").get_editor_property("key_name")) for m in imc.get_editor_property("default_key_mappings").get_editor_property("mappings")][-2:]

# ---------- weapon graph helpers
wb = L("/Game/Weapons/Blueprints/BP_WeaponBase")
u.var(wb, "RoundsToLoad", "Integer", "Ammo")
u.var(wb, "ShotEnd", "Vector Structure", "Effects")
u.compile_save(wb)
wh = L("/Game/Core/Components/BPC_WeaponHandler")
try:
    u.fn(wh, "CycleWeapon", [("Direction", "Float (double-precision)")])
except Exception as e:
    out["fn"] = str(e)[:120]
u.compile_save(wh)
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1))
