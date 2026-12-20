import unreal, json, sys
from pathlib import Path
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import importlib, bp_util
importlib.reload(bp_util)
from bp_util import *
L = unreal.load_asset
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "WeaponTest":
        eas.destroy_actor(a)
base = L("/Game/Weapons/Blueprints/BP_WeaponBase")
_, m = find_component(base, "Mesh"); _, s = find_component(base, "StaticMesh")
m.set_editor_property("skeletal_mesh_asset", None); s.set_editor_property("static_mesh", None)
BT.compile_blueprint(base); lib.save_loaded_asset(base, False)
data = {"BP_Weapon_Rifle": ("/Game/Weapons/Rifle/Meshes/SKM_Rifle", None),
        "BP_Weapon_Pistol": ("/Game/Weapons/Pistol/Meshes/SKM_Pistol", None),
        "BP_Weapon_Axe": (None, "/Game/Weapons/Axe/Meshes/SM_Axe")}
out = {}
for n, (sk, st) in data.items():
    bp = L(f"/Game/Weapons/Blueprints/{n}")
    BT.compile_blueprint(bp)
    c = cdo(bp)
    c.set_editor_property("WeaponMesh", L(sk) if sk else None)
    c.set_editor_property("WeaponStaticMesh", L(st) if st else None)
    BT.compile_blueprint(bp); lib.save_loaded_asset(bp, False)
    out[n] = str(cdo(bp).get_editor_property("WeaponMesh"))
whc = L("/Game/Core/Components/BPC_WeaponHandler")
cdo(whc).set_editor_property("AttachSocket", "ik_hand_gun"); BT.compile_blueprint(whc); lib.save_loaded_asset(whc, False)
hero = L("/Game/Characters/Hero/BP_HeroCharacter")
_, wh = find_component(hero, "WeaponHandler"); wh.set_editor_property("AttachSocket", "ik_hand_gun")
BT.compile_blueprint(hero); lib.save_loaded_asset(hero, False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1))
