"""Enemy models: imports the two Mixamo characters that blender_rerig.py moved onto the Manny bones
(Vanguard = brute, Ch18 = rifleman), builds their materials and puts them into the enemy Blueprints.

Before the first run: blender_rerig.py for both source files, so SourceAssets/Rerig holds SKM_*_Manny.fbx and Textures/*.
"""
import unreal, json
from pathlib import Path
ROOT = "D:/Projects/UnrealProjects/UniProjects/Task0"
SRC, DST = ROOT + "/SourceAssets/Rerig", "/Game/Characters/Enemies"
lib, MEL, AT = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary, unreal.AssetToolsHelpers.get_asset_tools()
L = unreal.load_asset
TC, TG, P, ST = unreal.TextureCompressionSettings, unreal.TextureGroup, unreal.MaterialProperty, unreal.MaterialSamplerType
SKEL = L("/Game/Characters/Mannequins/Meshes/SK_Mannequin")
report = {}

# enemy: source name, textures (file, flip green of the normal map), look, scale,
# drop = cm the mesh goes down: these ankles sit higher than Manny's, so with Manny animations the soles would hover
ENEMIES = {
    "Brute": dict(src="Vanguard", d="vanguard_diffuse1", n="vanguard_normal", flip=True, s="vanguard_specular", rough=None,
                  look=dict(RoughnessMin=0.75, RoughnessMax=0.35, Brightness=0.8, AmbientFill=0.02), scale=1.18, drop=7.0),
    "Rifleman": dict(src="Ch18", d="Ch18_1001_Diffuse", n="Ch18_1001_Normal", flip=False, s="Ch18_1001_Specular", rough="Ch18_1001_Glossiness",
                     look=dict(RoughnessMin=0.85, RoughnessMax=0.35, Brightness=1.6, AmbientFill=0.05), scale=1.0, drop=4.0),
}


def task(f, dst, name, opt=None):
    t = unreal.AssetImportTask()
    for k, v in dict(filename=f, destination_path=dst, destination_name=name, automated=True, replace_existing=True, save=False, options=opt).items():
        t.set_editor_property(k, v)
    return t


# ---------------------------------------------------------------- textures: colour, normal, gloss (one channel)
jobs = []
for who, e in ENEMIES.items():
    jobs += [(who, k, f"{SRC}/Textures/{e['src']}/{f}.png") for k, f in (("D", e["d"]), ("N", e["n"]), ("G", e["rough"] or e["s"]))]
AT.import_asset_tasks([task(f, DST + "/Textures", f"T_{who}_{k}") for who, k, f in jobs])
for who, k, _ in jobs:
    t = L(f"{DST}/Textures/T_{who}_{k}")
    t.set_editor_property("srgb", k == "D")
    t.set_editor_property("compression_settings", {"D": TC.TC_DEFAULT, "N": TC.TC_NORMALMAP, "G": TC.TC_MASKS}[k])
    t.set_editor_property("lod_group", TG.TEXTUREGROUP_CHARACTER_NORMAL_MAP if k == "N" else TG.TEXTUREGROUP_CHARACTER)
    t.set_editor_property("flip_green_channel", k == "N" and ENEMIES[who]["flip"])
    lib.save_loaded_asset(t, False)

# ---------------------------------------------------------------- one master material, one instance per enemy
name, folder = "M_Enemy", DST + "/Materials"
m = L(f"{folder}/{name}") if lib.does_asset_exist(f"{folder}/{name}") else AT.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
MEL.delete_all_material_expressions(m)
x = lambda c, a, b: MEL.create_material_expression(m, getattr(unreal, "MaterialExpression" + c), a, b)


def tex(pname, suffix, sampler, y):
    e = x("TextureSampleParameter2D", -900, y)
    for k, v in dict(parameter_name=pname, texture=L(f"{DST}/Textures/T_Brute_{suffix}"), sampler_type=sampler).items():
        e.set_editor_property(k, v)
    return e


def scalar(pname, v, y):
    e = x("ScalarParameter", -900, y); e.set_editor_property("parameter_name", pname); e.set_editor_property("default_value", v)
    return e


def op(cls, y, **pins):
    e = x(cls, -450, y)
    for pin, (src, out) in pins.items():
        MEL.connect_material_expressions(src, out, e, pin)
    return e


d, n, g = tex("BaseColor", "D", ST.SAMPLERTYPE_COLOR, -300), tex("Normal", "N", ST.SAMPLERTYPE_NORMAL, 0), tex("Gloss", "G", ST.SAMPLERTYPE_MASKS, 300)
col = op("Multiply", -300, A=(d, "RGB"), B=(scalar("Brightness", 1.0, -500), ""))
rough = op("LinearInterpolate", 300, A=(scalar("RoughnessMin", 0.8, 600), ""), B=(scalar("RoughnessMax", 0.35, 700), ""), Alpha=(g, "R"))
fill = op("Multiply", 800, A=(col, ""), B=(scalar("AmbientFill", 0.03, 900), ""))   # keeps the shadow side readable, as on the props
for e, o, prop in ((col, "", P.MP_BASE_COLOR), (n, "RGB", P.MP_NORMAL), (rough, "", P.MP_ROUGHNESS), (fill, "", P.MP_EMISSIVE_COLOR)):
    MEL.connect_material_property(e, o, prop)
MEL.set_material_usage(m, unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH)
MEL.layout_material_expressions(m); MEL.recompile_material(m); lib.save_loaded_asset(m, False)

for who, e in ENEMIES.items():
    p = f"{folder}/MI_{who}"
    i = L(p) if lib.does_asset_exist(p) else AT.create_asset(f"MI_{who}", folder, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(i, m)
    for k, s in (("BaseColor", "D"), ("Normal", "N"), ("Gloss", "G")):
        MEL.set_material_instance_texture_parameter_value(i, k, L(f"{DST}/Textures/T_{who}_{s}"))
    for k, v in e["look"].items():
        MEL.set_material_instance_scalar_parameter_value(i, k, v)
    MEL.update_material_instance(i); lib.save_loaded_asset(i, False)

# ---------------------------------------------------------------- meshes on the Manny skeleton
sub = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
for who, e in ENEMIES.items():
    o = unreal.FbxImportUI()
    for k, v in dict(import_mesh=True, import_as_skeletal=True, mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH, skeleton=SKEL,
                     import_animations=False, import_materials=False, import_textures=False, create_physics_asset=False,
                     physics_asset=L("/Game/Characters/Mannequins/Rigs/PA_Mannequin")).items():
        o.set_editor_property(k, v)
    AT.import_asset_tasks([task(f"{SRC}/SKM_{e['src']}_Manny.fbx", DST + "/Meshes", f"SKM_{who}", o)])
    mesh = L(f"{DST}/Meshes/SKM_{who}")
    slots = list(mesh.materials)
    for s in slots:
        s.set_editor_property("material_interface", L(f"{folder}/MI_{who}"))
    mesh.set_editor_property("materials", slots)
    mesh.set_editor_property("physics_asset", L("/Game/Characters/Mannequins/Rigs/PA_Mannequin"))
    sub.remove_lods(mesh, list(range(1, sub.get_lod_count(mesh))))   # full detail everywhere, like the hero: reduced versions tore the cap and the armour
    lib.save_loaded_asset(mesh, False)
    b = mesh.get_bounds()
    report[who] = dict(skeleton=mesh.skeleton.get_path_name(), lods=[sub.get_num_verts(mesh, k) for k in range(sub.get_lod_count(mesh))],
                       slots=[str(s.material_slot_name) for s in slots], top=round(b.origin.z + b.box_extent.z, 1), bottom=round(b.origin.z - b.box_extent.z, 1))

# ---------------------------------------------------------------- enemy types: only default values change
for who, e in ENEMIES.items():
    bp = L(f"{DST}/BP_Enemy_{who}"); c = unreal.get_default_object(bp.generated_class())
    for k, v in dict(BodyMesh=L(f"{DST}/Meshes/SKM_{who}"), MeshScale=e["scale"]).items():
        c.set_editor_property(k, v)
    c.mesh.set_editor_property("relative_location", unreal.Vector(0, 0, -90.0 - e["drop"]))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp); lib.save_loaded_asset(bp, False)
# enemies already placed in the level keep nothing of the old look
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
placed = unreal.GameplayStatics.get_all_actors_of_class(W, L(f"{DST}/BP_EnemyBase").generated_class())
for a in placed:
    a.modify(); a.mesh.set_editor_property("override_materials", [])
    a.mesh.set_editor_property("relative_location", unreal.Vector(0, 0, -90.0 - ENEMIES["Brute" if "Brute" in a.get_class().get_name() else "Rifleman"]["drop"]))
    report[a.get_name()] = [a.mesh.get_editor_property("relative_location").z] + [s.get_name() for s in a.mesh.get_materials()]
if placed:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
report["assets"] = [str(a).split(".")[0] for a in lib.list_assets(DST) if "/AI/" not in str(a)]
Path(ROOT + "/Saved/endterm_out.json").write_text(json.dumps(report, indent=1))
