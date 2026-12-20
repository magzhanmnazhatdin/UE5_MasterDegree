import unreal, json, sys
from pathlib import Path
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import importlib, bp_util
importlib.reload(bp_util)
from bp_util import *
out = {}
L = unreal.load_asset
# pause action
path = "/Game/Input/Actions/IA_Pause"
ia = L(path) if lib.does_asset_exist(path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset("IA_Pause", "/Game/Input/Actions", unreal.InputAction, unreal.InputAction_Factory() if hasattr(unreal, "InputAction_Factory") else None)
ia.set_editor_property("value_type", unreal.InputActionValueType.BOOLEAN)
ia.set_editor_property("trigger_when_paused", True)
lib.save_loaded_asset(ia, False)
imc = L("/Game/Input/IMC_Default")
have = [str(m.key.key_name) for m in imc.get_editor_property("mappings") if m.action == ia]
for k in ("Escape", "P"):
    if k not in have:
        key = unreal.Key(); key.set_editor_property("key_name", k)
        imc.map_key(ia, key)
lib.save_loaded_asset(imc, False)
out["imc"] = [(str(m.action.get_name()), str(m.key.key_name)) for m in imc.get_editor_property("mappings")]
# controller vars retype handled via MCP; set class defaults here
F = "/Game/Core/Framework"
pc = L(f"{F}/BP_EndtermPlayerController")
c = cdo(pc)
c.set_editor_property("HUDClass", L("/Game/UI/Endterm/WBP_HUD").generated_class())
c.set_editor_property("VictoryClass", L("/Game/UI/Endterm/WBP_Victory").generated_class())
c.set_editor_property("GameOverClass", L("/Game/UI/Endterm/WBP_GameOver").generated_class())
c.set_editor_property("PauseClass", L("/Game/UI/Endterm/WBP_Pause").generated_class())
c.set_editor_property("MainMenuLevel", "L_MainMenu")
lib.save_loaded_asset(pc, False)
gm = L(f"{F}/BP_EndtermGameMode")
g = cdo(gm)
g.set_editor_property("RequiredObjectives", 3)
g.set_editor_property("EndDelay", 2.5)
g.set_editor_property("ExitTag", "Exit")
g.set_editor_property("default_pawn_class", L("/Game/Characters/Hero/BP_HeroCharacter").generated_class())
g.set_editor_property("player_controller_class", pc.generated_class())
lib.save_loaded_asset(gm, False)
# menu game mode
mgm = ensure_bp(F, "BP_MenuGameMode", unreal.GameModeBase)
var(mgm, "MenuClass", "UserWidget Class Reference", "UI")
BT.compile_blueprint(mgm)
m = cdo(mgm)
m.set_editor_property("MenuClass", L("/Game/UI/Endterm/WBP_MainMenu").generated_class())
m.set_editor_property("default_pawn_class", None)
lib.save_loaded_asset(mgm, False)
out["ok"] = True
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1))
