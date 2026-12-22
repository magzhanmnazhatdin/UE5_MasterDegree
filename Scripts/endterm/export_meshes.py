"""Export the Swat and Manny skeletal meshes to FBX for re-rigging in Blender."""
import unreal
import json
from pathlib import Path

OUT = Path("D:/Projects/UnrealProjects/UniProjects/Task0/SourceAssets/Rerig")
OUT.mkdir(parents=True, exist_ok=True)
result = {}
for asset_path, name in [
    ("/Game/Characters/Swat/Mesh/Swat", "Swat_Original.fbx"),
    ("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple", "SKM_Manny_Simple.fbx"),
]:
    asset = unreal.load_asset(asset_path)
    task = unreal.AssetExportTask()
    task.object = asset
    task.filename = str(OUT / name)
    task.automated = True
    task.prompt = False
    task.replace_identical = True
    opts = unreal.FbxExportOption()
    opts.ascii = False
    opts.collision = False
    opts.level_of_detail = False
    opts.export_morph_targets = False
    task.options = opts
    ok = unreal.Exporter.run_asset_export_task(task)
    result[asset_path] = {"ok": ok, "file": task.filename, "errors": [str(e) for e in task.errors]}

# bone list of both meshes for mapping
for asset_path in ["/Game/Characters/Swat/Mesh/Swat", "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"]:
    sk = unreal.load_asset(asset_path)
    skel = sk.skeleton
    names = []
    i = 0
    while True:
        n = skel.get_bone_name(i) if hasattr(skel, "get_bone_name") else None
        if n is None or str(n) == "None":
            break
        names.append(str(n))
        i += 1
        if i > 400:
            break
    result[asset_path + "_bones"] = names

(OUT / "export_result.json").write_text(json.dumps(result, indent=1))
