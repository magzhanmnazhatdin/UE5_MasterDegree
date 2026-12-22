"""SM_Axe was imported 45 times too big and shrunk only by the build scale, so its bounds stayed 34 m long.
Bakes the scale into the vertices: same look in the hands, correct bounds and collision.
SM_Rifle had no collision at all, so a rifle on the floor could not be aimed at or picked up."""
import unreal, json
from pathlib import Path
S = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
m = unreal.load_asset("/Game/Weapons/Axe/Meshes/SM_Axe")
b = S.get_lod_build_settings(m, 0); k = b.build_scale3d.x
if abs(k - 1) > 0.001:
    d = m.get_static_mesh_description(0)
    for i in range(d.get_vertex_count()):
        v = unreal.VertexID(i); d.set_vertex_position(v, d.get_vertex_position(v) * k)
    b.set_editor_property("build_scale3d", unreal.Vector(1, 1, 1)); S.set_lod_build_settings(m, 0, b)
    m.build_from_static_mesh_descriptions([d])
S.remove_collisions(m); S.add_simple_collisions(m, unreal.ScriptCollisionShapeType.BOX)
rifle = unreal.load_asset("/Game/Weapons/Rifle/Meshes/SM_Rifle")
S.remove_collisions(rifle); S.add_simple_collisions(rifle, unreal.ScriptCollisionShapeType.BOX); unreal.EditorAssetLibrary.save_loaded_asset(rifle, False)
x = m.get_bounding_box()
unreal.EditorAssetLibrary.save_loaded_asset(m, False)
v = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(m, 0, 0)[0]
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps([str(x.min), str(x.max), [max(p.z for p in v), min(p.z for p in v)], str(m.get_material(0).get_name()), str(S.get_lod_build_settings(m, 0).build_scale3d)]))
