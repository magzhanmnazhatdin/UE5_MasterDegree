"""Create 2D locomotion blend spaces (Direction x Speed) from the Lyra animations."""
import unreal, json
from pathlib import Path

LOCO = "/Game/Characters/Heroes/Mannequin/Animations/Locomotion"
DEST = "/Game/Characters/Shared/Animations"
out = {}
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary


def anim(path):
    a = unreal.load_asset(path)
    if not a:
        raise RuntimeError("missing " + path)
    return a


def make_axis(name, lo, hi, grid):
    p = unreal.BlendParameter()
    p.set_editor_property("display_name", name)
    p.set_editor_property("min", lo)
    p.set_editor_property("max", hi)
    p.set_editor_property("grid_num", grid)
    return p


def make_sample(a, x, y):
    s = unreal.BlendSample()
    s.set_editor_property("animation", a)
    s.set_editor_property("sample_value", unreal.Vector(x, y, 0))
    s.set_editor_property("rate_scale", 1.0)
    return s


def build(name, idle, walk, jog, crouch=False):
    path = f"{DEST}/{name}"
    if lib.does_asset_exist(path):
        lib.delete_asset(path)
    f = unreal.BlendSpaceFactoryNew()
    f.set_editor_property("target_skeleton", unreal.load_asset("/Game/Characters/Mannequins/Meshes/SK_Mannequin"))
    bs = tools.create_asset(name, DEST, unreal.BlendSpace, f)
    axes = [make_axis("Direction", -180.0, 180.0, 4), make_axis("Speed", 0.0, 500.0 if not crouch else 300.0, 4)]
    samples = []
    for d in (-180.0, -90.0, 0.0, 90.0, 180.0):
        samples.append(make_sample(anim(idle), d, 0.0))
    dirs = {0.0: "Fwd", 90.0: "Right", -90.0: "Left", 180.0: "Bwd", -180.0: "Bwd"}
    rows = [(walk, 250.0 if not crouch else 150.0)] if crouch else [(walk, 250.0), (jog, 500.0)]
    if crouch:
        rows = [(walk, 300.0)]
    for pattern, spd in rows:
        for d, suffix in dirs.items():
            samples.append(make_sample(anim(pattern.format(suffix)), d, spd))
    n = unreal.BlendSpaceScriptingLibrary.setup(bs, axes, samples)
    lib.save_loaded_asset(bs, False)
    out[name] = {"samples": bs.get_num_samples(), "setup": n}


build("BS_Unarmed_Locomotion", f"{LOCO}/Unarmed/MM_Unarmed_Idle_Ready",
      f"{LOCO}/Unarmed/MM_Unarmed_Walk_{{}}", f"{LOCO}/Unarmed/MM_Unarmed_Jog_{{}}")
build("BS_Rifle_Locomotion", f"{LOCO}/Rifle/MM_Rifle_Idle_Hipfire",
      f"{LOCO}/Rifle/MM_Rifle_Walk_{{}}", f"{LOCO}/Rifle/MM_Rifle_Jog_{{}}")
build("BS_Pistol_Locomotion", f"{LOCO}/Pistol/MM_Pistol_Idle_Hipfire",
      f"{LOCO}/Pistol/MM_Pistol_Walk_{{}}", f"{LOCO}/Pistol/MM_Pistol_Jog_{{}}")
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1))
