"""Step 1 of the inventory icons: dump the triangles of the item meshes to Saved/icons/*.json (runs in the editor)."""
import unreal, json
from pathlib import Path
OUT = Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/icons")
MESHES = {"Axe": "/Game/Weapons/Axe/Meshes/SM_Axe", "Pistol": "/Game/Weapons/Pistol/Meshes/SM_Pistol", "Rifle": "/Game/Weapons/Rifle/Meshes/SM_Rifle",
          "Medkit": "/Game/Props/SM_Medkit", "AmmoBox": "/Game/Props/SM_AmmoBox", "Fuse": "/Game/Props/SM_Fuse"}
info = {}
for name, path in MESHES.items():
    sm = unreal.load_asset(path)
    dm = unreal.DynamicMesh()
    r = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    Q = unreal.GeometryScript_MeshQueries
    vl = unreal.GeometryScript_List.convert_vector_list_to_array(Q.get_all_vertex_positions(dm, True)[1])
    tl = unreal.GeometryScript_List.convert_triangle_list_to_array(Q.get_all_triangle_indices(dm, True)[1])
    ids = unreal.GeometryScript_List.convert_index_list_to_array(unreal.GeometryScript_Materials.get_all_triangle_material_i_ds(dm)[1])
    mats = [str(m.material_interface.get_name()) for m in sm.static_materials]
    b = sm.get_bounding_box()
    json.dump({"v": [[round(p.x, 3), round(p.y, 3), round(p.z, 3)] for p in vl], "t": [[t.x, t.y, t.z] for t in tl], "m": list(ids), "mats": mats}, open(OUT / f"{name}.json", "w"))
    info[name] = [len(vl), len(tl), str(b.min.to_tuple()), str(b.max.to_tuple()), mats]
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(info, indent=1))
