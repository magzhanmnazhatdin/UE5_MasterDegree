"""After copying Lyra animation .uasset files into Task0, point them at Task0's SK_Mannequin."""
import unreal, json
from pathlib import Path

out = {}
ar = unreal.AssetRegistryHelpers.get_asset_registry()
ar.scan_paths_synchronous(["/Game/Characters/Heroes", "/Game/Weapons"], True)
TARGET = "/Game/Characters/Mannequins/Meshes/SK_Mannequin"
SOURCES = [p for p in globals().get("SRC_SKELETONS", ["/Game/Characters/Heroes/Mannequin/Meshes/SK_Mannequin"])]
target = unreal.load_asset(TARGET)
srcs = [unreal.load_asset(p) for p in SOURCES]
srcs = [s for s in srcs if s]
out["sources_loaded"] = [s.get_path_name() for s in srcs]
# load every referencer so consolidation can fix them in memory
refs = set()
for p in SOURCES:
    for r in ar.get_referencers(unreal.Name(p), unreal.AssetRegistryDependencyOptions()) or []:
        refs.add(str(r))
out["referencers"] = len(refs)
for r in refs:
    unreal.load_package(r)
ok = unreal.EditorAssetLibrary.consolidate_assets(target, srcs)
out["consolidated"] = ok
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1))
