"""Gameplay actors (structure only; logic lives in dsl/*.dsl): materials, inventory, interactables, puzzles, pickups, exit."""
import unreal, json, sys
from pathlib import Path
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import importlib, bp_util as u
importlib.reload(u)

L = unreal.load_asset
out = {}
G = "/Game/Gameplay"
M = "/Game/Gameplay/Materials"
MEL = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()


# ---------- materials: one lit, one glowing; colours come from instances / dynamic instances
def material(name, glow):
    path = f"{M}/{name}"
    if u.lib.does_asset_exist(path):
        return L(path)
    m = at.create_asset(name, M, unreal.Material, unreal.MaterialFactoryNew())
    col = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -600, 0)
    col.set_editor_property("parameter_name", "Color")
    col.set_editor_property("default_value", unreal.LinearColor(0.5, 0.5, 0.5, 1))
    MEL.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    rough = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -600, 200)
    rough.set_editor_property("parameter_name", "Roughness"); rough.set_editor_property("default_value", 0.6)
    MEL.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    metal = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -600, 300)
    metal.set_editor_property("parameter_name", "Metallic"); metal.set_editor_property("default_value", 0.0)
    MEL.connect_material_property(metal, "", unreal.MaterialProperty.MP_METALLIC)
    if glow:
        inten = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -600, 420)
        inten.set_editor_property("parameter_name", "Glow"); inten.set_editor_property("default_value", 20.0)
        mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 420)
        MEL.connect_material_expressions(col, "", mul, "A")
        MEL.connect_material_expressions(inten, "", mul, "B")
        MEL.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    u.lib.save_loaded_asset(m, False)
    return m


m_solid = material("M_Solid", False)
m_glow = material("M_Glow", True)


def mi(name, parent, color, rough=0.6, metal=0.0, glow=None):
    path = f"{M}/{name}"
    inst = L(path) if u.lib.does_asset_exist(path) else at.create_asset(name, M, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    inst.set_editor_property("parent", parent)
    MEL.set_material_instance_vector_parameter_value(inst, "Color", unreal.LinearColor(*color, 1))
    MEL.set_material_instance_scalar_parameter_value(inst, "Roughness", rough)
    MEL.set_material_instance_scalar_parameter_value(inst, "Metallic", metal)
    if glow is not None:
        MEL.set_material_instance_scalar_parameter_value(inst, "Glow", glow)
    u.lib.save_loaded_asset(inst, False)
    return inst


mats = {
    "MI_Concrete": (m_solid, (0.18, 0.18, 0.19), 0.9, 0.0, None),
    "MI_ConcreteDark": (m_solid, (0.07, 0.07, 0.08), 0.85, 0.0, None),
    "MI_Metal": (m_solid, (0.35, 0.36, 0.38), 0.35, 1.0, None),
    "MI_MetalDark": (m_solid, (0.08, 0.085, 0.09), 0.45, 1.0, None),
    "MI_HazardYellow": (m_solid, (0.8, 0.5, 0.02), 0.5, 0.2, None),
    "MI_Rubber": (m_solid, (0.02, 0.02, 0.02), 0.95, 0.0, None),
    "MI_GlowRed": (m_glow, (1.0, 0.04, 0.02), 0.5, 0.0, 30.0),
    "MI_GlowGreen": (m_glow, (0.05, 1.0, 0.25), 0.5, 0.0, 30.0),
    "MI_GlowAmber": (m_glow, (1.0, 0.45, 0.02), 0.5, 0.0, 30.0),
    "MI_GlowCyan": (m_glow, (0.05, 0.6, 1.0), 0.5, 0.0, 40.0),
    "MI_GlowWhite": (m_glow, (1.0, 0.95, 0.85), 0.5, 0.0, 25.0),
    "MI_Electric": (m_glow, (0.2, 0.55, 1.0), 0.5, 0.0, 12.0),
}
for n, (p, c, r, mt, g) in mats.items():
    mi(n, p, c, r, mt, g)

CUBE = L("/Engine/BasicShapes/Cube")
CYL = L("/Engine/BasicShapes/Cylinder")
SPHERE = L("/Engine/BasicShapes/Sphere")
PLANE = L("/Engine/BasicShapes/Plane")
MAT = lambda n: L(f"{M}/{n}")

# ---------- inventory component
inv = u.ensure_bp("/Game/Core/Components", "BPC_Inventory", unreal.ActorComponent)
u.var(inv, "Items", "Name", "Inventory", container="Array")
u.fn(inv, "AddItem", [("Item", "Name")])
u.fn(inv, "HasItem", [("Item", "Name")], [("bHas", "Boolean")], pure=True)
u.fn(inv, "RemoveItem", [("Item", "Name")], [("bRemoved", "Boolean")])
out["BPC_Inventory"] = u.compile_save(inv)
hero = L("/Game/Characters/Hero/BP_HeroCharacter")
u.add_component(hero, inv.generated_class(), "Inventory")
out["hero"] = u.compile_save(hero)


def comp(bp, cls, name, parent=None, mesh=None, mat=None, loc=None, rot=None, scale=None, **props):
    c = u.add_component(bp, cls, name, parent)
    _, c = u.find_component(bp, name)
    if mesh is not None:
        c.set_editor_property("static_mesh", mesh)
    if mat is not None:
        c.set_material(0, MAT(mat))
    if loc is not None:
        c.set_editor_property("relative_location", unreal.Vector(*loc))
    if rot is not None:
        c.set_editor_property("relative_rotation", unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]))
    if scale is not None:
        c.set_editor_property("relative_scale3d", unreal.Vector(*scale))
    for k, v in props.items():
        c.set_editor_property(k, v)
    return c


def nocol(c):
    c.set_collision_profile_name("NoCollision")


# ---------- interactable base: prompt + single use + sound; children override OnInteracted
ib = u.ensure_bp(G, "BP_InteractableBase", unreal.Actor)
comp(ib, unreal.SceneComponent, "Root")
comp(ib, unreal.StaticMeshComponent, "Mesh", "Root", mesh=CUBE, mat="MI_MetalDark", scale=(0.5, 0.5, 1.0), loc=(0, 0, 50))
for n, t in [("Prompt", "Text"), ("bEnabled", "Boolean"), ("bSingleUse", "Boolean"), ("bUsed", "Boolean"), ("ObjectiveId", "Name"), ("TargetTag", "Name")]:
    u.var(ib, n, t, "Interactable")
u.var(ib, "UseSound", "SoundBase Object Reference", "Interactable")
u.fn(ib, "OnInteracted", [("Interactor", "Actor Object Reference")], [("bHandled", "Boolean")])
u.fn(ib, "ActivateTargets", [("bActivate", "Boolean")])
u.fn(ib, "ShowMessage", [("Message", "Text"), ("Duration", "Float")])
u.fn(ib, "SetGlow", [("Target", "PrimitiveComponent Object Reference"), ("Material", "MaterialInterface Object Reference")])
out["BP_InteractableBase"] = u.compile_save(ib)
c = u.cdo(ib)
c.set_editor_property("bEnabled", True); c.set_editor_property("Prompt", unreal.Text("Use"))
c.set_editor_property("UseSound", L("/Game/Weapons/GrenadeLauncher/Audio/FirstPersonTemplateWeaponFire02")) if False else None
u.compile_save(ib)


def child(name, parent=ib, folder=G):
    bp = u.ensure_bp(folder, name, parent.generated_class())
    u.BT.compile_blueprint(bp)
    return bp


# generator: needs an item (optional), turns green, completes an objective, powers its zone
gen = child("BP_Generator")
comp(gen, unreal.StaticMeshComponent, "StatusLight", "Root", mesh=SPHERE, mat="MI_GlowRed", loc=(0, -60, 150), scale=(0.18, 0.18, 0.18))
comp(gen, unreal.PointLightComponent, "Glow", "Root", loc=(0, -90, 150), intensity=1500.0, attenuation_radius=500.0, light_color=unreal.Color(b=10, g=20, r=255, a=255))
u.var(gen, "RequiredItem", "Name", "Generator")
u.var(gen, "bOnline", "Boolean", "Generator")
u.var(gen, "MissingItemMessage", "Text", "Generator")
out["BP_Generator"] = u.compile_save(gen)
nocol(u.find_component(gen, "StatusLight")[1])
c = u.cdo(gen)
c.set_editor_property("Prompt", unreal.Text("Restart generator")); c.set_editor_property("bSingleUse", True)
c.set_editor_property("MissingItemMessage", unreal.Text("The generator needs a replacement fuse"))
u.compile_save(gen)

# key item: picked up into the inventory
item = child("BP_KeyItem")
comp(item, unreal.PointLightComponent, "Glow", "Root", loc=(0, 0, 60), intensity=800.0, attenuation_radius=300.0, light_color=unreal.Color(b=20, g=140, r=255, a=255))
comp(item, unreal.RotatingMovementComponent, "Spin", rotation_rate=unreal.Rotator(0, 0, 90))
u.var(item, "ItemId", "Name", "Item")
u.var(item, "ItemName", "Text", "Item")
out["BP_KeyItem"] = u.compile_save(item)
_, m = u.find_component(item, "Mesh")
m.set_editor_property("relative_scale3d", unreal.Vector(0.15, 0.15, 0.35)); m.set_editor_property("relative_location", unreal.Vector(0, 0, 60))
m.set_material(0, MAT("MI_GlowAmber"))
c = u.cdo(item)
c.set_editor_property("Prompt", unreal.Text("Take fuse")); c.set_editor_property("bSingleUse", True)
c.set_editor_property("ItemId", "Fuse"); c.set_editor_property("ItemName", unreal.Text("Fuse"))
u.compile_save(item)

# lever switch: toggles everything tagged TargetTag (e.g. electrified floor)
sw = child("BP_Switch")
comp(sw, unreal.StaticMeshComponent, "Handle", "Root", mesh=CYL, mat="MI_HazardYellow", loc=(0, -30, 110), rot=(0, 0, 0), scale=(0.08, 0.08, 0.5))
comp(sw, unreal.StaticMeshComponent, "Lamp", "Root", mesh=SPHERE, mat="MI_GlowRed", loc=(0, -30, 170), scale=(0.1, 0.1, 0.1))
u.var(sw, "bOn", "Boolean", "Switch")
u.var(sw, "OnMessage", "Text", "Switch")
out["BP_Switch"] = u.compile_save(sw)
for n in ("Handle", "Lamp"):
    nocol(u.find_component(sw, n)[1])
c = u.cdo(sw)
c.set_editor_property("Prompt", unreal.Text("Pull lever")); c.set_editor_property("bSingleUse", True)
c.set_editor_property("OnMessage", unreal.Text("Power to the floor grid cut"))
u.compile_save(sw)

# sequence console: forwards its index to the puzzle actor
con = child("BP_SequenceConsole")
comp(con, unreal.StaticMeshComponent, "Screen", "Root", mesh=CUBE, mat="MI_GlowCyan", loc=(0, -26, 105), scale=(0.4, 0.02, 0.3))
comp(con, unreal.TextRenderComponent, "Label", "Root", loc=(0, -30, 150), rot=(0, 0, -90), world_size=40.0, horizontal_alignment=unreal.HorizTextAligment.EHTA_CENTER)
u.var(con, "ConsoleIndex", "Integer", "Console")
u.var(con, "Symbol", "Text", "Console")
out["BP_SequenceConsole"] = u.compile_save(con)
nocol(u.find_component(con, "Screen")[1])
c = u.cdo(con)
c.set_editor_property("Prompt", unreal.Text("Enter symbol"))
u.compile_save(con)

# sequence puzzle: checks the order the consoles are used in
pz = u.ensure_bp(G, "BP_SequencePuzzle", unreal.Actor)
comp(pz, unreal.SceneComponent, "Root")
comp(pz, unreal.TextRenderComponent, "Hint", "Root", world_size=60.0, horizontal_alignment=unreal.HorizTextAligment.EHTA_CENTER, text_render_color=unreal.Color(b=255, g=200, r=40, a=255))
u.var(pz, "Consoles", "/Game/Gameplay/BP_SequenceConsole Object Reference", "Puzzle", container="Array")
u.var(pz, "CorrectOrder", "Integer", "Puzzle", container="Array")
u.var(pz, "Progress", "Integer", "Puzzle")
u.var(pz, "bSolved", "Boolean", "Puzzle")
u.var(pz, "TargetTag", "Name", "Puzzle")
u.var(pz, "ObjectiveId", "Name", "Puzzle")
u.fn(pz, "SubmitInput", [("ConsoleIndex", "Integer")])
u.fn(pz, "ResetPuzzle")
out["BP_SequencePuzzle"] = u.compile_save(pz)

# door: slides up when activated
door = u.ensure_bp(G, "BP_Door", unreal.Actor)
comp(door, unreal.SceneComponent, "Root")
comp(door, unreal.StaticMeshComponent, "Frame", "Root", mesh=CUBE, mat="MI_MetalDark", loc=(0, 0, 320), scale=(4.4, 0.6, 0.4))
comp(door, unreal.StaticMeshComponent, "Panel", "Root", mesh=CUBE, mat="MI_Metal", loc=(0, 0, 150), scale=(4.0, 0.3, 3.0))
comp(door, unreal.StaticMeshComponent, "Lamp", "Root", mesh=CUBE, mat="MI_GlowRed", loc=(0, 0, 345), scale=(1.0, 0.65, 0.08))
for n, t in [("bOpen", "Boolean"), ("OpenHeight", "Float"), ("OpenTime", "Float"), ("bStartOpen", "Boolean")]:
    u.var(door, n, t, "Door")
u.var(door, "MoveSound", "SoundBase Object Reference", "Door")
out["BP_Door"] = u.compile_save(door)
nocol(u.find_component(door, "Lamp")[1])
c = u.cdo(door)
c.set_editor_property("OpenHeight", 290.0); c.set_editor_property("OpenTime", 1.2)
u.compile_save(door)

# electrified floor: damages pawns standing on it while powered
hz = u.ensure_bp(G, "BP_HazardField", unreal.Actor)
comp(hz, unreal.SceneComponent, "Root")
comp(hz, unreal.BoxComponent, "Zone", "Root", loc=(0, 0, 60), box_extent=unreal.Vector(200, 200, 60))
comp(hz, unreal.StaticMeshComponent, "Surface", "Root", mesh=PLANE, mat="MI_Electric", loc=(0, 0, 2), scale=(4, 4, 1))
comp(hz, unreal.PointLightComponent, "Glow", "Root", loc=(0, 0, 80), intensity=4000.0, attenuation_radius=700.0, light_color=unreal.Color(b=255, g=140, r=60, a=255))
for n, t in [("bActive", "Boolean"), ("DamagePerTick", "Float"), ("TickInterval", "Float")]:
    u.var(hz, n, t, "Hazard")
u.var(hz, "ZapSound", "SoundBase Object Reference", "Hazard")
u.fn(hz, "DamageTick")
out["BP_HazardField"] = u.compile_save(hz)
nocol(u.find_component(hz, "Surface")[1])
c = u.cdo(hz)
c.set_editor_property("bActive", True); c.set_editor_property("DamagePerTick", 18.0); c.set_editor_property("TickInterval", 0.3)
u.compile_save(hz)

# power light: emergency red until its zone gets power, then bright white
pl = u.ensure_bp(G, "BP_PowerLight", unreal.Actor)
comp(pl, unreal.SceneComponent, "Root")
comp(pl, unreal.StaticMeshComponent, "Fixture", "Root", mesh=CUBE, mat="MI_GlowRed", scale=(1.2, 0.25, 0.06))
comp(pl, unreal.PointLightComponent, "Light", "Root", loc=(0, 0, -30), intensity=2500.0, attenuation_radius=900.0, light_color=unreal.Color(b=20, g=30, r=255, a=255), cast_shadows=True)
for n, t in [("bPowered", "Boolean"), ("OffIntensity", "Float"), ("OnIntensity", "Float"), ("OnRadius", "Float")]:
    u.var(pl, n, t, "Light")
out["BP_PowerLight"] = u.compile_save(pl)
nocol(u.find_component(pl, "Fixture")[1])
c = u.cdo(pl)
c.set_editor_property("OffIntensity", 15000.0); c.set_editor_property("OnIntensity", 9000.0); c.set_editor_property("OnRadius", 1500.0)
u.compile_save(pl)

# pickups: overlap, apply to a BPI_PickupReceiver, disappear
pk = u.ensure_bp(G, "BP_PickupBase", unreal.Actor)
comp(pk, unreal.SceneComponent, "Root")
comp(pk, unreal.SphereComponent, "Trigger", "Root", loc=(0, 0, 50), sphere_radius=110.0)
comp(pk, unreal.StaticMeshComponent, "Mesh", "Root", mesh=CUBE, mat="MI_GlowGreen", loc=(0, 0, 50), scale=(0.3, 0.3, 0.3))
comp(pk, unreal.PointLightComponent, "Glow", "Root", loc=(0, 0, 70), intensity=600.0, attenuation_radius=250.0, light_color=unreal.Color(b=90, g=255, r=40, a=255))
comp(pk, unreal.RotatingMovementComponent, "Spin", rotation_rate=unreal.Rotator(0, 0, 120))
u.var(pk, "PickupSound", "SoundBase Object Reference", "Pickup")
u.var(pk, "PickupMessage", "Text", "Pickup")
u.fn(pk, "ApplyTo", [("Receiver", "Actor Object Reference")], [("bApplied", "Boolean")])
out["BP_PickupBase"] = u.compile_save(pk)
nocol(u.find_component(pk, "Mesh")[1])
for name, extra in (("BP_Pickup_Health", [("Amount", "Float")]), ("BP_Pickup_Ammo", [("Amount", "Integer")]),
                    ("BP_Pickup_Weapon", [("WeaponClass", "/Game/Weapons/Blueprints/BP_WeaponBase Class Reference")])):
    p = child(name, pk)
    for n, t in extra:
        u.var(p, n, t, "Pickup")
    out[name] = u.compile_save(p)
p = L(f"{G}/BP_Pickup_Health"); c = u.cdo(p); c.set_editor_property("Amount", 50.0); c.set_editor_property("PickupMessage", unreal.Text("+50 health")); u.compile_save(p)
p = L(f"{G}/BP_Pickup_Ammo"); c = u.cdo(p); c.set_editor_property("Amount", 30); c.set_editor_property("PickupMessage", unreal.Text("Ammo")); u.compile_save(p)
_, m = u.find_component(p, "Mesh") if False else (None, None)
p = L(f"{G}/BP_Pickup_Weapon"); c = u.cdo(p); c.set_editor_property("PickupMessage", unreal.Text("New weapon")); u.compile_save(p)

# exit lift: opens when the game mode activates actors tagged Exit, then the player steps in to win
ex = u.ensure_bp(G, "BP_ExitLift", unreal.Actor)
comp(ex, unreal.SceneComponent, "Root")
comp(ex, unreal.StaticMeshComponent, "Floor", "Root", mesh=CUBE, mat="MI_HazardYellow", loc=(0, 0, 5), scale=(4, 4, 0.1))
comp(ex, unreal.StaticMeshComponent, "Beacon", "Root", mesh=CYL, mat="MI_GlowRed", loc=(0, 0, 420), scale=(0.4, 0.4, 0.2))
comp(ex, unreal.PointLightComponent, "Light", "Root", loc=(0, 0, 350), intensity=6000.0, attenuation_radius=900.0, light_color=unreal.Color(b=20, g=30, r=255, a=255))
comp(ex, unreal.BoxComponent, "Trigger", "Root", loc=(0, 0, 100), box_extent=unreal.Vector(150, 150, 100))
u.var(ex, "bActive", "Boolean", "Exit")
out["BP_ExitLift"] = u.compile_save(ex)
nocol(u.find_component(ex, "Beacon")[1])
c = u.cdo(ex)
c.set_editor_property("tags", ["Exit"])
u.compile_save(ex)

# message trigger: one-shot hint on the HUD
mt = u.ensure_bp(G, "BP_MessageTrigger", unreal.Actor)
comp(mt, unreal.BoxComponent, "Trigger", box_extent=unreal.Vector(150, 150, 120))
u.var(mt, "Message", "Text", "Message")
u.var(mt, "Duration", "Float", "Message")
u.var(mt, "bTriggered", "Boolean", "Message")
out["BP_MessageTrigger"] = u.compile_save(mt)
c = u.cdo(mt); c.set_editor_property("Duration", 5.0); u.compile_save(mt)

# player controller: forwards messages to the HUD so gameplay actors never touch widgets
pc = L("/Game/Core/Framework/BP_EndtermPlayerController")
u.fn(pc, "ShowMessage", [("Message", "Text"), ("Duration", "Float")])
out["pc"] = u.compile_save(pc)
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1))
