"""Second pass: panel/grid materials, shot effects, HUD feedback widgets and the data the polish logic needs (logic lives in dsl/*.dsl)."""
import unreal, json, sys, importlib
from pathlib import Path
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import bp_util as u, ui_util as ui
importlib.reload(u); importlib.reload(ui)
L = unreal.load_asset
lib = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
at = unreal.AssetToolsHelpers.get_asset_tools()
M = "/Game/Gameplay/Materials"
G = "/Game/Gameplay"
out = {}


def new_mat(name):
    p = f"{M}/{name}"
    m = L(p) if lib.does_asset_exist(p) else at.create_asset(name, M, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m)
    return m


def ex(m, cls, x=0, y=0, **props):
    e = MEL.create_material_expression(m, getattr(unreal, "MaterialExpression" + cls), x, y)
    for k, v in props.items():
        e.set_editor_property(k, v)
    return e


def custom(m, code, inputs, desc, x=-500, y=0):
    c = ex(m, "Custom", x, y, code=code, description=desc, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    arr = []
    for n, _ in inputs:
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", n); arr.append(ci)
    c.set_editor_property("inputs", arr)
    for n, e in inputs:
        MEL.connect_material_expressions(e, "", c, n)
    return c


def mul(m, a, b, x, y):
    e = ex(m, "Multiply", x, y)
    MEL.connect_material_expressions(a, "", e, "A"); MEL.connect_material_expressions(b, "", e, "B")
    return e


def param(m, name, v, x, y):
    if isinstance(v, tuple):
        return ex(m, "VectorParameter", x, y, parameter_name=name, default_value=unreal.LinearColor(*v, 1))
    return ex(m, "ScalarParameter", x, y, parameter_name=name, default_value=v)


LINES = """float3 n = abs(N); float3 f = abs(frac(P / Size) - 0.5) * 2.0;
float3 l = smoothstep(1.0 - Width / Size * 2.0, 1.0, f) * (1.0 - step(0.5, n));
return saturate(max(l.x, max(l.y, l.z)));"""
NOISE = """struct F { float h(float3 p) { p = frac(p * 0.3183 + 0.1); p *= 17.0; return frac(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float n(float3 x) { float3 i = floor(x); float3 f = frac(x); f = f * f * (3.0 - 2.0 * f);
return lerp(lerp(lerp(h(i), h(i + float3(1,0,0)), f.x), lerp(h(i + float3(0,1,0)), h(i + float3(1,1,0)), f.x), f.y),
lerp(lerp(h(i + float3(0,0,1)), h(i + float3(1,0,1)), f.x), lerp(h(i + float3(0,1,1)), h(i + float3(1,1,1)), f.x), f.y), f.z); } } o;
return o.n(P / 130.0) * 0.55 + o.n(P / 37.0) * 0.3 + o.n(P / 9.0) * 0.15;"""

# ---------- walls and floors: panel seams + stains, world aligned so scaled cubes look right
m = new_mat("M_Panel")
wp, nn = ex(m, "WorldPosition", -900, 0), ex(m, "VertexNormalWS", -900, 150)
col = param(m, "Color", (0.2, 0.2, 0.21), -900, -200)
size, width = param(m, "PanelSize", 200.0, -900, 250), param(m, "SeamWidth", 3.0, -900, 330)
line = custom(m, LINES, [("P", wp), ("N", nn), ("Size", size), ("Width", width)], "Panel seams")
noise = custom(m, NOISE, [("P", wp)], "Stains", y=200)
shade = ex(m, "LinearInterpolate", -250, 200, const_a=0.55, const_b=1.35); MEL.connect_material_expressions(noise, "", shade, "Alpha")
seam = ex(m, "LinearInterpolate", -250, 0, const_a=1.0, const_b=0.25); MEL.connect_material_expressions(line, "", seam, "Alpha")
c = mul(m, mul(m, col, shade, -100, 0), seam, 50, 0)
MEL.connect_material_property(c, "", MP.MP_BASE_COLOR)
rough = mul(m, param(m, "Roughness", 0.7, -400, 420), ex(m, "LinearInterpolate", -250, 480, const_a=1.2, const_b=0.75), 50, 400)
MEL.connect_material_expressions(noise, "", MEL.get_inputs_for_material_expression(m, rough)[1], "Alpha")
MEL.connect_material_property(rough, "", MP.MP_ROUGHNESS)
MEL.connect_material_property(param(m, "Metallic", 0.0, -100, 560), "", MP.MP_METALLIC)
MEL.recompile_material(m); lib.save_loaded_asset(m, False)
panel = m

# ---------- electrified floor: dark plates with glowing, pulsing grid lines
m = new_mat("M_ElectricGrid")
wp, nn, t = ex(m, "WorldPosition", -900, 0), ex(m, "VertexNormalWS", -900, 150), ex(m, "Time", -900, 250)
size, width = param(m, "PanelSize", 100.0, -900, 330), param(m, "SeamWidth", 6.0, -900, 410)
line = custom(m, LINES, [("P", wp), ("N", nn), ("Size", size), ("Width", width)], "Grid lines")
pulse = custom(m, "float2 c = floor(P.xy / 100.0); return 0.55 + 0.45 * sin(T * 9.0 + c.x * 1.7 + c.y * 2.9);", [("P", wp), ("T", t)], "Pulse", y=200)
g = mul(m, mul(m, line, pulse, -250, 0), param(m, "Glow", 14.0, -400, 300), -100, 0)
MEL.connect_material_property(mul(m, param(m, "Color", (0.1, 0.45, 1.0), -400, -200), g, 50, 0), "", MP.MP_EMISSIVE_COLOR)
MEL.connect_material_property(param(m, "Plate", (0.03, 0.035, 0.045), -100, -250), "", MP.MP_BASE_COLOR)
MEL.connect_material_property(param(m, "Roughness", 0.35, -100, 400), "", MP.MP_ROUGHNESS)
MEL.connect_material_property(param(m, "Metallic", 0.8, -100, 480), "", MP.MP_METALLIC)
MEL.recompile_material(m); lib.save_loaded_asset(m, False)
grid = m

# ---------- bullet hole decal
m = new_mat("M_BulletHole")
m.set_editor_property("material_domain", unreal.MaterialDomain.MD_DEFERRED_DECAL)
m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
uv = ex(m, "TextureCoordinate", -700, 0)
hole = custom(m, "float d = length(UV - 0.5) * 2.0; return saturate((1.0 - d) * 2.5);", [("UV", uv)], "Round hole")
MEL.connect_material_property(hole, "", MP.MP_OPACITY)
MEL.connect_material_property(ex(m, "Constant3Vector", -300, -150, constant=unreal.LinearColor(0.01, 0.01, 0.01, 1)), "", MP.MP_BASE_COLOR)
MEL.connect_material_property(ex(m, "Constant", -300, 150, r=0.9), "", MP.MP_ROUGHNESS)
MEL.recompile_material(m); lib.save_loaded_asset(m, False)


def mi(name, parent, color, rough, metal, **scalars):
    p = f"{M}/{name}"
    i = L(p) if lib.does_asset_exist(p) else at.create_asset(name, M, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(i, parent)
    MEL.set_material_instance_vector_parameter_value(i, "Color", unreal.LinearColor(*color, 1))
    for k, v in dict(Roughness=rough, Metallic=metal, **scalars).items():
        MEL.set_material_instance_scalar_parameter_value(i, k, v)
    lib.save_loaded_asset(i, False)
    return i


mi("MI_Wall", panel, (0.24, 0.25, 0.27), 0.75, 0.0, PanelSize=250.0)
mi("MI_WallDark", panel, (0.10, 0.11, 0.13), 0.6, 0.3, PanelSize=250.0)
mi("MI_Floor", panel, (0.13, 0.13, 0.14), 0.55, 0.0, PanelSize=200.0, SeamWidth=4.0)
mi("MI_Ceiling", panel, (0.09, 0.09, 0.10), 0.85, 0.0, PanelSize=200.0)
mi("MI_CorridorWall", panel, (0.20, 0.22, 0.25), 0.5, 0.5, PanelSize=160.0)
mi("MI_Tracer", L(f"{M}/M_Glow"), (1.0, 0.62, 0.2), 0.5, 0.0, Glow=18.0)
mi("MI_AxeSteel", L(f"{M}/M_Solid"), (0.13, 0.135, 0.145), 0.38, 0.9)
MEL.set_material_instance_parent(L(f"{M}/MI_Electric"), grid); lib.save_loaded_asset(L(f"{M}/MI_Electric"), False)
axe = L("/Game/Weapons/Axe/Meshes/SM_Axe"); axe.set_material(0, L(f"{M}/MI_AxeSteel")); lib.save_loaded_asset(axe, False)
lev = L("/Game/Props/SM_LeverBox")
for k, sm in enumerate(lev.static_materials):
    if sm.material_interface and sm.material_interface.get_name() == "WorldGridMaterial":
        lev.set_material(k, L("/Game/Props/M_Steel"))
lib.save_loaded_asset(lev, False)

# ---------- enemy skins: riflemen in dark blue, the brute in rust red
for who, tint in (("Rifleman", (0.10, 0.19, 0.34)), ("Brute", (0.45, 0.07, 0.03))):
    for k in ("01", "02"):
        n, d = f"MI_{who}_{k}", "/Game/Characters/Enemies/Materials"
        i = L(f"{d}/{n}") if lib.does_asset_exist(f"{d}/{n}") else at.create_asset(n, d, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(i, L(f"/Game/Characters/Mannequins/Materials/Manny/MI_Manny_{k}_New"))
        MEL.set_material_instance_vector_parameter_value(i, "Paint Tint", unreal.LinearColor(*tint, 1))
        lib.save_loaded_asset(i, False)

# ---------- shot effect actors
CUBE, SPH = L("/Engine/BasicShapes/Cube"), L("/Engine/BasicShapes/Sphere")


def comp(bp, cls, name, parent=None, **props):
    u.add_component(bp, cls, name, parent)
    _, c = u.find_component(bp, name)
    for k, v in props.items():
        c.set_editor_property(k, v)
    if isinstance(c, unreal.StaticMeshComponent):
        c.set_collision_profile_name("NoCollision"); c.set_editor_property("cast_shadow", False)
        c.set_material(0, L(f"{M}/MI_Tracer"))
    return c


V = unreal.Vector
AMB = unreal.Color(r=255, g=170, b=80, a=255)
se = u.ensure_bp(G, "BP_ShotEffect", unreal.Actor)
comp(se, unreal.SceneComponent, "Root")
comp(se, unreal.StaticMeshComponent, "Beam", "Root", static_mesh=CUBE)
comp(se, unreal.StaticMeshComponent, "Flash", "Root", static_mesh=SPH, relative_scale3d=V(0.28, 0.09, 0.09), relative_location=V(12, 0, 0))
comp(se, unreal.PointLightComponent, "FlashLight", "Root", intensity=4000.0, attenuation_radius=500.0, light_color=AMB, cast_shadows=False)
u.fn(se, "Setup", [("Start", "Vector Structure"), ("End", "Vector Structure")])
out["shot"] = u.compile_save(se); u.cdo(se).set_editor_property("initial_life_span", 0.05); u.compile_save(se)
ie = u.ensure_bp(G, "BP_ImpactEffect", unreal.Actor)
comp(ie, unreal.SceneComponent, "Root")
comp(ie, unreal.StaticMeshComponent, "Spark", "Root", static_mesh=SPH, relative_scale3d=V(0.09, 0.09, 0.09))
comp(ie, unreal.PointLightComponent, "SparkLight", "Root", intensity=900.0, attenuation_radius=180.0, light_color=AMB, cast_shadows=False, relative_location=V(15, 0, 0))
comp(ie, unreal.DecalComponent, "Hole", "Root", decal_material=L(f"{M}/M_BulletHole"), decal_size=V(6, 5, 5))
u.fn(ie, "SetHoleVisible", [("bVisible", "Boolean")])
u.fn(ie, "HideSpark")
out["impact"] = u.compile_save(ie); u.cdo(ie).set_editor_property("initial_life_span", 10.0); u.compile_save(ie)

# ---------- weapon data
wb = L("/Game/Weapons/Blueprints/BP_WeaponBase")
u.var(wb, "ShotEffectClass", "/Game/Gameplay/BP_ShotEffect Class Reference", "Effects")
u.var(wb, "ImpactEffectClass", "/Game/Gameplay/BP_ImpactEffect Class Reference", "Effects")
u.var(wb, "SlotNumber", "Integer", "Weapon")
u.fn(wb, "SpawnImpact", [("ImpactLocation", "Vector Structure"), ("ImpactNormal", "Vector Structure"), ("HitActor", "Actor Object Reference")])
out["wb"] = u.compile_save(wb)
d = u.cdo(wb); d.set_editor_property("ShotEffectClass", se.generated_class()); d.set_editor_property("ImpactEffectClass", ie.generated_class()); u.compile_save(wb)
for n, s in (("Axe", 1), ("Pistol", 2), ("Rifle", 3), ("EnemyRifle", 3), ("EnemyAxe", 1)):
    b = L("/Game/Weapons/Blueprints/BP_Weapon_" + n); u.BT.compile_blueprint(b); u.cdo(b).set_editor_property("SlotNumber", s); u.compile_save(b)
wh = L("/Game/Core/Components/BPC_WeaponHandler")
u.fn(wh, "EquipSlot", [("SlotNumber", "Integer")])
u.fn(wh, "AddAmmoToWeapons", [("Amount", "Integer")], [("bAdded", "Boolean")])
out["wh"] = u.compile_save(wh)

# ---------- enemies: skin data
eb = L("/Game/Characters/Enemies/BP_EnemyBase")
u.var(eb, "BodyMaterialA", "MaterialInterface Object Reference", "Enemy"); u.var(eb, "BodyMaterialB", "MaterialInterface Object Reference", "Enemy")
out["eb"] = u.compile_save(eb)
for n in ("Rifleman", "Brute"):
    b = L("/Game/Characters/Enemies/BP_Enemy_" + n); u.BT.compile_blueprint(b); d = u.cdo(b)
    d.set_editor_property("BodyMaterialA", L(f"/Game/Characters/Enemies/Materials/MI_{n}_01")); d.set_editor_property("BodyMaterialB", L(f"/Game/Characters/Enemies/Materials/MI_{n}_02"))
    u.compile_save(b)

# ---------- pickups and interactables: no material overrides, props show their own materials
for n in ("BP_InteractableBase", "BP_PickupBase", "BP_KeyItem"):
    b = L(f"{G}/{n}"); _, c = u.find_component(b, "Mesh"); c.set_editor_property("override_materials", []); u.compile_save(b)
pw = L(f"{G}/BP_Pickup_Weapon")
u.var(pw, "PreviewMesh", "SkeletalMesh Object Reference", "Pickup")
unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(pw, "PreviewMesh", True)
c = comp(pw, unreal.SkeletalMeshComponent, "WeaponPreview", "Root", relative_location=V(0, 0, 60), relative_scale3d=V(1.3, 1.3, 1.3)); c.set_collision_profile_name("NoCollision")
out["pw"] = u.compile_save(pw)

# ---------- readable console labels, a door that does not look like a wall
for n, cn, size in (("BP_SequenceConsole", "Label", 34.0), ("BP_SequencePuzzle", "Hint", 44.0)):
    b = L(f"{G}/{n}"); _, c = u.find_component(b, cn)
    c.set_editor_property("text_material", L("/Engine/EngineMaterials/UnlitText")); c.set_editor_property("world_size", size)
    u.compile_save(b)
sc = L(f"{G}/BP_SequenceConsole")  # the prop has its own screen (material slot 2), the placeholder panel is not needed
h, c = u.find_component(sc, "Screen")
if h is not None:
    u.sds.delete_subobject(u.handles(sc)[0], h, sc)
u.find_component(sc, "Label")[1].set_editor_property("relative_location", V(0, 0, 165)); u.compile_save(sc)
gn = L(f"{G}/BP_Generator"); u.find_component(gn, "StatusLight")[1].set_editor_property("relative_location", V(0, -46, 128)); u.compile_save(gn)
dr = L(f"{G}/BP_Door")
u.find_component(dr, "Panel")[1].set_material(0, L(f"{M}/MI_MetalDark"))
for k, z in enumerate((-0.42, -0.02, 0.38)):  # the stripes are children of the panel, so they slide with it
    c = comp(dr, unreal.StaticMeshComponent, f"Stripe{k + 1}", "Panel", static_mesh=CUBE, relative_location=V(0, 0, z * 100), relative_scale3d=V(0.98, 1.15, 0.05))
    c.set_material(0, L(f"{M}/MI_HazardYellow"))
u.compile_save(dr)

# ---------- controller + HUD feedback
pc = L("/Game/Core/Framework/BP_EndtermPlayerController")
u.fn(pc, "ShowHitMarker", [("bKill", "Boolean")])
out["pc"] = u.compile_save(pc)
hud = L("/Game/UI/Endterm/WBP_HUD")
u.var(hud, "LastHealthPercent", "Float (double-precision)", "HUD")
out["hud"] = str(hud.get_editor_property("status"))
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1))
