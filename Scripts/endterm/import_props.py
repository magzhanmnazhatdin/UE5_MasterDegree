"""Imports the Blender props into /Game/Props: textures, one master material with an instance per prop, meshes, box collision, LODs."""
import unreal, glob, json, os
from pathlib import Path
ROOT = "D:/Projects/UnrealProjects/UniProjects/Task0"
SRC, DST = ROOT + "/SourceAssets/Props", "/Game/Props"
lib, MEL, AT = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary, unreal.AssetToolsHelpers.get_asset_tools()
L = unreal.load_asset
TC = unreal.TextureCompressionSettings
E = lambda c: getattr(unreal, "MaterialExpression" + c)
P = unreal.MaterialProperty
report = {}


def task(f, dst, opt=None):
    t = unreal.AssetImportTask()
    for k, v in dict(filename=f, destination_path=dst, automated=True, replace_existing=True, replace_existing_settings=True, save=False).items():
        t.set_editor_property(k, v)
    if opt:
        t.set_editor_property("options", opt)
    return t


# ---------------------------------------------------------------- textures
pngs = sorted(glob.glob(SRC + "/Textures/*.png"))
AT.import_asset_tasks([task(f, DST + "/Textures") for f in pngs])
for f in pngs:
    n = os.path.basename(f)[:-4]; t = L(f"{DST}/Textures/{n}"); kind = n.rsplit("_", 1)[1]
    t.set_editor_property("srgb", kind in ("D", "E"))
    t.set_editor_property("compression_settings", {"N": TC.TC_NORMALMAP, "ORM": TC.TC_MASKS}.get(kind, TC.TC_DEFAULT))
    t.set_editor_property("lod_group", {"N": unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP}.get(kind, unreal.TextureGroup.TEXTUREGROUP_WORLD))
    lib.save_loaded_asset(t, False)


# ---------------------------------------------------------------- materials
def material(name, build):
    m = L(f"{DST}/Materials/{name}") or AT.create_asset(name, DST + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m)
    build(m, lambda c, x, y: MEL.create_material_expression(m, E(c), x, y))
    MEL.layout_material_expressions(m); MEL.recompile_material(m); lib.save_loaded_asset(m, False)
    return m


def tex(x, name, default, sampler):
    x.set_editor_property("parameter_name", name); x.set_editor_property("texture", default); x.set_editor_property("sampler_type", sampler)
    return x


def param(x, name, v):
    x.set_editor_property("parameter_name", name); x.set_editor_property("default_value", v)
    return x


ST = unreal.MaterialSamplerType
T = lambda n: L(f"{DST}/Textures/{n}")


def m_prop(m, x):
    d = tex(x("TextureSampleParameter2D", -700, -300), "BaseColor", T("T_Crate_D"), ST.SAMPLERTYPE_COLOR)
    o = tex(x("TextureSampleParameter2D", -700, 0), "ORM", T("T_Crate_ORM"), ST.SAMPLERTYPE_MASKS)
    n = tex(x("TextureSampleParameter2D", -700, 300), "Normal", T("T_Crate_N"), ST.SAMPLERTYPE_NORMAL)
    e = x("VertexColor", -700, 600)         # red = this face glows
    k = param(x("ScalarParameter", -700, 900), "EmissiveStrength", 0.0)
    g = x("Multiply", -450, 700); MEL.connect_material_expressions(e, "R", g, "A"); MEL.connect_material_expressions(k, "", g, "B")
    fill = param(x("ScalarParameter", -700, 1000), "AmbientFill", 0.035)   # a trace of base colour, so the shadow side never turns pitch black
    gf = x("Add", -380, 800); MEL.connect_material_expressions(g, "", gf, "A"); MEL.connect_material_expressions(fill, "", gf, "B")
    mul = x("Multiply", -300, 700); MEL.connect_material_expressions(d, "RGB", mul, "A"); MEL.connect_material_expressions(gf, "", mul, "B")
    ms = param(x("ScalarParameter", -700, 200), "MetallicScale", 0.5)      # the level has few reflections, full metal would look black
    met = x("Multiply", -300, 100); MEL.connect_material_expressions(o, "B", met, "A"); MEL.connect_material_expressions(ms, "", met, "B")
    MEL.connect_material_property(d, "RGB", P.MP_BASE_COLOR); MEL.connect_material_property(o, "R", P.MP_AMBIENT_OCCLUSION)
    MEL.connect_material_property(o, "G", P.MP_ROUGHNESS); MEL.connect_material_property(met, "", P.MP_METALLIC)
    MEL.connect_material_property(n, "RGB", P.MP_NORMAL); MEL.connect_material_property(mul, "", P.MP_EMISSIVE_COLOR)


def m_screen(m, x):
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    e = tex(x("TextureSampleParameter2D", -700, 0), "Picture", T("T_Screen_E"), ST.SAMPLERTYPE_COLOR)
    c = param(x("VectorParameter", -700, 300), "Tint", unreal.LinearColor(0.05, 0.75, 0.9, 1)); k = param(x("ScalarParameter", -700, 500), "Strength", 4.0)
    a = x("Multiply", -400, 100); MEL.connect_material_expressions(e, "G", a, "A"); MEL.connect_material_expressions(c, "", a, "B")
    b = x("Multiply", -200, 200); MEL.connect_material_expressions(a, "", b, "A"); MEL.connect_material_expressions(k, "", b, "B")
    MEL.connect_material_property(b, "", P.MP_EMISSIVE_COLOR)


def m_glass(m, x):
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property("two_sided", True)
    m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE)
    c = param(x("VectorParameter", -700, 0), "Tint", unreal.LinearColor(1.0, 0.45, 0.12, 1)); r = param(x("ScalarParameter", -700, 200), "Roughness", 0.08)
    f = x("Fresnel", -700, 350); f.set_editor_property("exponent", 3.0); f.set_editor_property("base_reflect_fraction", 0.12)
    lo, hi = param(x("ScalarParameter", -700, 500), "OpacityFront", 0.10), param(x("ScalarParameter", -700, 600), "OpacityEdge", 0.55)
    l = x("LinearInterpolate", -400, 450)
    for a, b in ((lo, "A"), (hi, "B"), (f, "Alpha")):
        MEL.connect_material_expressions(a, "", l, b)
    MEL.connect_material_property(c, "", P.MP_BASE_COLOR); MEL.connect_material_property(r, "", P.MP_ROUGHNESS); MEL.connect_material_property(l, "", P.MP_OPACITY)


lib.make_directory(DST + "/Materials")
prop_m, screen_m, glass_m = material("M_Prop", m_prop), material("M_PropScreen", m_screen), material("M_PropGlass", m_glass)


def instance(name, parent, textures=(), scalars=(), vectors=()):
    i = L(f"{DST}/Materials/{name}") or AT.create_asset(name, DST + "/Materials", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.clear_all_material_instance_parameters(i)
    MEL.set_material_instance_parent(i, parent)
    for k, v in textures:
        MEL.set_material_instance_texture_parameter_value(i, k, v)
    for k, v in scalars:
        MEL.set_material_instance_scalar_parameter_value(i, k, v)
    for k, v in vectors:
        MEL.set_material_instance_vector_parameter_value(i, k, unreal.LinearColor(*v, 1))
    MEL.update_material_instance(i); lib.save_loaded_asset(i, False)
    return i


cyan = instance("MI_ScreenCyan", screen_m)
instance("MI_ScreenGreen", screen_m, vectors=[("Tint", (0.08, 0.95, 0.16))])
EXTRA = {"Fuse": [glass_m], "Console": [cyan], "CeilingLamp": [L("/Game/Gameplay/Materials/MI_GlowWhite")]}
GLOW = {"Fuse": 14.0, "Console": 3.0, "ServerRack": 5.0}

# ---------------------------------------------------------------- meshes
fbx = sorted(glob.glob(SRC + "/*.fbx"))
o = unreal.FbxImportUI()
for k, v in dict(import_mesh=True, import_materials=False, import_textures=False, import_as_skeletal=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH).items():
    o.set_editor_property(k, v)
d = o.get_editor_property("static_mesh_import_data")
for k, v in dict(auto_generate_collision=False, combine_meshes=True, generate_lightmap_u_vs=False, reorder_material_to_fbx_order=True,
                 vertex_color_import_option=unreal.VertexColorImportOption.REPLACE,
                 normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():
    d.set_editor_property(k, v)
AT.import_asset_tasks([task(f, DST, o) for f in fbx])
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
BODY = {"Crate": (103, 103, 103), "ServerRack": (59, 102, 210), "Generator": (174, 92, 132), "Console": (74, 66, 142)}     # solid part without latches, corners and pipes


def fit_box(mesh, size):
    """shrinks the collision box to the body of the prop, so nobody gets stuck on a latch or handle"""
    if not size:
        return
    bs = mesh.get_editor_property("body_setup"); agg = bs.get_editor_property("agg_geom"); e = agg.get_editor_property("box_elems")[0]
    c = e.get_editor_property("center")
    e.set_editor_property("center", unreal.Vector(0 if abs(c.x) < 8 else c.x, 0 if abs(c.y) < 8 else c.y, size[2] / 2))
    for k, v in zip("xyz", size):
        e.set_editor_property(k, v)
    agg.set_editor_property("box_elems", [e]); bs.set_editor_property("agg_geom", agg)


for f in fbx:
    n = os.path.basename(f)[3:-4]; a = L(f"{DST}/SM_{n}")
    tx = [("BaseColor", T(f"T_{n}_D")), ("ORM", T(f"T_{n}_ORM")), ("Normal", T(f"T_{n}_N"))]
    mats = [instance("MI_" + n, prop_m, tx, [("EmissiveStrength", GLOW.get(n, 0.0))])] + EXTRA.get(n, [])
    before = [str(s.material_slot_name) for s in a.static_materials]
    a.set_editor_property("static_materials", [unreal.StaticMaterial(material_interface=m, material_slot_name=("Body", "Extra")[min(k, 1)]) for k, m in enumerate(mats)])
    for lod in range(1):
        for sec in range(a.get_num_sections(lod)):
            sms.set_lod_material_slot(a, sec, lod, sec)
    sms.remove_collisions(a)
    if n not in ("LeverHandle", "CeilingLamp"):
        sms.add_simple_collisions(a, unreal.ScriptCollisionShapeType.BOX)   # props block players, AI and bullets
        fit_box(a, BODY.get(n))
    op = unreal.StaticMeshReductionOptions(auto_compute_lod_screen_size=False, reduction_settings=[unreal.StaticMeshReductionSettings(1.0, 1.0), unreal.StaticMeshReductionSettings(0.45, 0.28), unreal.StaticMeshReductionSettings(0.15, 0.11)])
    lods = sms.set_lods(a, op)
    lib.save_loaded_asset(a, False)
    b = a.get_bounding_box()
    report[n] = dict(slots_before=before, sections=a.get_num_sections(0), slots=[m.get_name() for m in mats], lods=lods, tris=[a.get_num_triangles(i) for i in range(lods)],
                     box=[round(v, 1) for v in b.min.to_tuple() + b.max.to_tuple()])
Path(ROOT + "/Saved/endterm_out.json").write_text("\n".join(f"{k} {json.dumps(v)}" for k, v in report.items()))
