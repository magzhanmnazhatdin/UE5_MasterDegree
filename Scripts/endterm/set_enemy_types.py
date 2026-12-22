import unreal, sys
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import bp_util as u
L = unreal.load_asset
for n, w, hp in [("BP_Enemy_Rifleman", "BP_Weapon_EnemyRifle", 90.0), ("BP_Enemy_Brute", "BP_Weapon_EnemyAxe", 220.0)]:
    bp = L("/Game/Characters/Enemies/" + n); u.BT.compile_blueprint(bp)
    c = u.cdo(bp)
    c.set_editor_property("StartWeapon", L("/Game/Weapons/Blueprints/" + w).generated_class())
    c.set_editor_property("EnemyMaxHealth", hp)
    c.set_editor_property("ScoreName", unreal.Text("Rifleman" if "Rifle" in n else "Brute"))
    u.BT.compile_blueprint(bp); u.lib.save_loaded_asset(bp, False)
