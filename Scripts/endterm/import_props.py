"""Imports SourceAssets/Props/*.fbx into /Game/Props (static meshes + their materials, with collision)."""
import unreal, glob, os, json
from pathlib import Path
SRC = "D:/Projects/UnrealProjects/UniProjects/Task0/SourceAssets/Props"
DST = "/Game/Props"
tasks = []
for f in sorted(glob.glob(SRC + "/*.fbx")):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", f)
    t.set_editor_property("destination_path", DST)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    o = unreal.FbxImportUI()
    o.set_editor_property("import_mesh", True)
    o.set_editor_property("import_materials", True)
    o.set_editor_property("import_textures", False)
    o.set_editor_property("import_as_skeletal", False)
    o.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    sm = o.get_editor_property("static_mesh_import_data")
    sm.set_editor_property("auto_generate_collision", True)
    sm.set_editor_property("combine_meshes", True)
    t.set_editor_property("options", o)
    tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
res = []
for p in unreal.EditorAssetLibrary.list_assets(DST, True, False):
    a = unreal.load_asset(p)
    if isinstance(a, unreal.StaticMesh):
        b = a.get_bounding_box()
        res.append([p.split(".")[-1], str(b.max - b.min)])
        # box collision so props block players, AI and bullets
        unreal.EditorStaticMeshLibrary.remove_collisions(a)
        unreal.EditorStaticMeshLibrary.add_simple_collisions(a, unreal.ScriptCollisionShapeType.BOX)
        unreal.EditorAssetLibrary.save_loaded_asset(a, False)
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(res, indent=0))
