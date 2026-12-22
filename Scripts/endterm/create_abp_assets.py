"""Create the shared humanoid AnimBP, its variables and the anim-state interface."""
import unreal, json
from pathlib import Path

out = {}
BT = unreal.BlueprintToolset
lib = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

# --- interface: anything the AnimBP animates tells it which weapon pose to use
IFACE = "/Game/Core/Interfaces/BPI_AnimState"
if not lib.does_asset_exist(IFACE):
    bpi = BT.create("/Game/Core/Interfaces", "BPI_AnimState", unreal.Interface.static_class())
else:
    bpi = unreal.load_asset(IFACE)
g = BT.add_function_graph(bpi, "GetWeaponPose", unreal.BlueprintFunctionFlags())
try:
    BT.add_function_param(g, "PoseIndex", "Integer", False, unreal.BlueprintFunctionParamOptions())
except Exception as e:
    out["param_err"] = str(e)
BT.compile_blueprint(bpi)
lib.save_loaded_asset(bpi, False)

# --- anim blueprint
ABP = "/Game/Characters/Shared/Animations/ABP_Humanoid"
if not lib.does_asset_exist(ABP):
    f = unreal.AnimBlueprintFactory()
    f.set_editor_property("target_skeleton", unreal.load_asset("/Game/Characters/Mannequins/Meshes/SK_Mannequin"))
    f.set_editor_property("parent_class", unreal.AnimInstance)
    abp = tools.create_asset("ABP_Humanoid", "/Game/Characters/Shared/Animations", unreal.AnimBlueprint, f)
else:
    abp = unreal.load_asset(ABP)
VARS = [("Speed", "Float"), ("Direction", "Float"), ("VelocityZ", "Float"), ("bIsFalling", "Boolean"),
        ("bIsAccelerating", "Boolean"), ("WeaponPose", "Integer"), ("AimPitch", "Float"), ("AimYaw", "Float")]
for name, t in VARS:
    try:
        BT.add_variable(abp, name, t, unreal.BlueprintAddVariableOptions())
    except Exception as e:
        out.setdefault("var_err", []).append(f"{name}: {e}")
BT.compile_blueprint(abp)
lib.save_loaded_asset(abp, False)
out["abp"] = abp.get_path_name()
out["ok"] = True
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1, default=str))
