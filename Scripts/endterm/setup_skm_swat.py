"""Assign materials and physics asset to the re-rigged SKM_Swat (Manny skeleton)."""
import unreal, json
from pathlib import Path

out = {}
mesh = unreal.load_asset("/Game/Characters/Swat/Mesh/SKM_Swat")
old = unreal.load_asset("/Game/Characters/Swat/Mesh/Swat")
mats_old = [(str(m.material_slot_name), m.get_editor_property("material_interface")) for m in old.materials]
out["old_slots"] = [(n, m.get_path_name() if m else None) for n, m in mats_old]
new_mats = list(mesh.materials)
by_name = {n: m for n, m in mats_old}
res = []
for i, sm in enumerate(new_mats):
    n = str(sm.material_slot_name)
    m = by_name.get(n)
    if m is None and i < len(mats_old):
        m = mats_old[i][1]
    sm.set_editor_property("material_interface", m)
    new_mats[i] = sm
    res.append((n, m.get_path_name() if m else None))
mesh.set_editor_property("materials", new_mats)
out["new_slots"] = res
pa = unreal.load_asset("/Game/Characters/Mannequins/Rigs/PA_Mannequin")
mesh.set_editor_property("physics_asset", pa)
b = mesh.get_bounds()
out["bounds"] = [b.origin.z, b.box_extent.x, b.box_extent.y, b.box_extent.z]
out["skeleton"] = mesh.skeleton.get_path_name()
unreal.EditorAssetLibrary.save_loaded_asset(mesh)
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1))
