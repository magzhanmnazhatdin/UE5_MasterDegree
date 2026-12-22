"""Inventory: item definitions (data assets), slot component, world pickup, HUD slot. Structure only; logic lives in dsl/*.dsl."""
import unreal, json, sys
from pathlib import Path
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import importlib, bp_util as u
importlib.reload(u)
L = unreal.load_asset
E = unreal.BlueprintEditorLibrary
lib = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
out = {}
I, C, G = "/Game/Core/Items", "/Game/Core/Components", "/Game/Gameplay"
ACTOR = "Actor Object Reference"

# ---------- icons
IC = "/Game/UI/Icons"
for n in ("Axe", "Pistol", "Rifle", "Medkit", "AmmoBox", "Fuse"):
    t = unreal.AssetImportTask()
    for k, v in dict(filename=f"D:/Projects/UnrealProjects/UniProjects/Task0/SourceAssets/Icons/T_Icon_{n}.png", destination_path=IC, automated=True, replace_existing=True, save=False).items():
        t.set_editor_property(k, v)
    at.import_asset_tasks([t])
    tex = L(f"{IC}/T_Icon_{n}")
    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    lib.save_loaded_asset(tex, False)

# ---------- item definitions: the base knows nothing about concrete items, children decide what "use" means
base = u.ensure_bp(I, "BP_ItemBase", unreal.PrimaryDataAsset)
for n, t, tip in (("ItemId", "Name", "Id used by quest objects, e.g. the generator"), ("DisplayName", "Text", None), ("Icon", "Texture2D Object Reference", None),
                  ("WorldMesh", "StaticMesh Object Reference", "Model shown when the item lies in the world"),
                  ("WorldMeshTransform", "Transform", None), ("CannotUseMessage", "Text", "Shown when the item refuses to be used"),
                  ("bSelectOnPickup", "Boolean", "Weapons go straight to the hands")):
    u.var(base, n, t, "Item", tip)
u.fn(base, "UseItem", [("User", ACTOR)], [("bConsumed", "Boolean")])
u.fn(base, "OnAdded", [("User", ACTOR)])
u.fn(base, "OnSelected", [("User", ACTOR)])
u.fn(base, "OnRemoved", [("User", ACTOR)])
out["BP_ItemBase"] = u.compile_save(base)
cls = base.generated_class()
for n, vs in (("BP_Item_Health", [("Amount", "Float (double-precision)")]), ("BP_Item_Ammo", [("Amount", "Integer")]),
              ("BP_Item_Weapon", [("WeaponClass", "/Game/Weapons/Blueprints/BP_WeaponBase Class Reference")])):
    b = u.ensure_bp(I, n, cls)
    for vn, vt in vs:
        u.var(b, vn, vt, "Item")
    out[n] = u.compile_save(b)
wi = L(f"{I}/BP_Item_Weapon")
u.fn(wi, "GetWeaponHandler", [("User", ACTOR)], [("Handler", "/Game/Core/Components/BPC_WeaponHandler Object Reference")], pure=True)
out["BP_Item_Weapon"] = u.compile_save(wi)


def T(z, s=1.0, rot=(0, 0, 0)):
    return unreal.Transform(unreal.Vector(0, 0, z), unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]), unreal.Vector(s, s, s))


W = lambda n: L(f"/Game/Weapons/Blueprints/BP_Weapon_{n}").generated_class()
P = lambda n: L("/Game/Props/" + n)
M = lambda n: L(f"/Game/Weapons/{n}/Meshes/SM_{n}")
READY = "This weapon is already in your hands"
data = [
    ("DA_Item_Axe", "BP_Item_Weapon", dict(ItemId="Axe", DisplayName="Fire Axe", WorldMesh=M("Axe"), WorldMeshTransform=T(40, 1.15, (90, 0, 0)), CannotUseMessage=READY, bSelectOnPickup=True, WeaponClass=W("Axe"))),
    ("DA_Item_Pistol", "BP_Item_Weapon", dict(ItemId="Pistol", DisplayName="Pistol", WorldMesh=M("Pistol"), WorldMeshTransform=T(45, 1.6), CannotUseMessage=READY, bSelectOnPickup=True, WeaponClass=W("Pistol"))),
    ("DA_Item_Rifle", "BP_Item_Weapon", dict(ItemId="Rifle", DisplayName="Rifle", WorldMesh=M("Rifle"), WorldMeshTransform=T(45, 1.2), CannotUseMessage=READY, bSelectOnPickup=True, WeaponClass=W("Rifle"))),
    ("DA_Item_Medkit", "BP_Item_Health", dict(ItemId="Medkit", DisplayName="Medkit", WorldMesh=P("SM_Medkit"), WorldMeshTransform=T(25, 1.3), CannotUseMessage="Health is already full", Amount=50.0)),
    ("DA_Item_AmmoBox", "BP_Item_Ammo", dict(ItemId="AmmoBox", DisplayName="Ammo box", WorldMesh=P("SM_AmmoBox"), WorldMeshTransform=T(25, 1.3), CannotUseMessage="No gun needs ammo right now", Amount=30)),
    ("DA_Item_Fuse", "BP_ItemBase", dict(ItemId="Fuse", DisplayName="Fuse", WorldMesh=P("SM_Fuse"), WorldMeshTransform=T(30, 1.4), CannotUseMessage="The fuse goes into generator A")),
]
for n, c, props in data:
    path = f"{I}/Data/{n}"
    if not lib.does_asset_exist(path):
        f = unreal.DataAssetFactory(); f.set_editor_property("data_asset_class", L(f"{I}/{c}").generated_class())
        at.create_asset(n, f"{I}/Data", None, f)
    a = L(path)
    a.set_editor_property("Icon", L(f"{IC}/T_Icon_{props['ItemId']}"))
    for k, v in props.items():
        a.set_editor_property(k, unreal.Text(v) if k in ("DisplayName", "CannotUseMessage") else v)
    lib.save_loaded_asset(a, False)

# ---------- world item: an interactable (E) that shows whatever item it holds
ITEM = "/Game/Core/Items/BP_ItemBase Object Reference"
pk = u.ensure_bp(G, "BP_ItemPickup", L(f"{G}/BP_InteractableBase").generated_class())
u.var(pk, "Item", ITEM, "Item", "What lies here; set per instance")
E.set_blueprint_variable_instance_editable(pk, "Item", True)
u.add_component(pk, unreal.RotatingMovementComponent, "Spin").set_editor_property("rotation_rate", unreal.Rotator(roll=0, pitch=0, yaw=60))
gl = u.add_component(pk, unreal.PointLightComponent, "Glow")
for k, v in dict(relative_location=unreal.Vector(0, 0, 70), intensity=600.0, attenuation_radius=250.0, cast_shadows=False, light_color=unreal.Color(r=255, g=190, b=90, a=255)).items():
    gl.set_editor_property(k, v)
u.find_component(pk, "Mesh")[1].set_editor_property("can_ever_affect_navigation", False)   # items spin, so the nav mesh would be rebuilt forever
u.fn(pk, "SetItem", [("NewItem", ITEM)])
out["BP_ItemPickup"] = u.compile_save(pk)

# ---------- slot component (replaces the old list of names)
inv = L(f"{C}/BPC_Inventory")
for g in ("AddItem", "HasItem", "RemoveItem"):
    if g in [str(x) for x in E.list_graph_names(inv)] and "Slots" not in [str(x) for x in E.list_member_variable_names(inv)]:
        E.remove_function_graph(inv, g)
u.var(inv, "Capacity", "Integer", "Inventory", "Fixed number of slots")
u.var(inv, "Slots", ITEM, "Inventory", "One entry per slot, empty slots hold None", container="Array")
u.var(inv, "StartingItems", ITEM, "Inventory", "Items the owner has from the start", container="Array")
u.var(inv, "SelectedIndex", "Integer", "Inventory")
u.var(inv, "CycleIndex", "Integer", "Inventory")
u.var(inv, "PickupClass", "/Game/Gameplay/BP_ItemPickup Class Reference", "Inventory", "Spawned when an item is dropped")
u.fn(inv, "GetSelectedItem", [], [("Item", ITEM)], pure=True)
u.fn(inv, "FindSlot", [("ItemId", "Name")], [("Index", "Integer")])
u.fn(inv, "RemoveItem", [("ItemId", "Name")], [("bRemoved", "Boolean")])
u.fn(inv, "TryAddItem", [("Item", ITEM)], [("bAdded", "Boolean")])
u.fn(inv, "StoreItem", [("Item", ITEM), ("Index", "Integer")])
u.fn(inv, "ClearSlot", [("Index", "Integer")])
u.fn(inv, "SelectSlot", [("Index", "Integer")])
u.fn(inv, "CycleSlot", [("Direction", "Float (double-precision)")])
u.fn(inv, "FindNextFilled", [("Direction", "Float (double-precision)")], [("Index", "Integer")])
u.fn(inv, "UseSelected")
u.fn(inv, "DropSelected")
u.fn(inv, "GetDropLocation", [], [("Location", "Vector")])
have = [str(x) for x in E.list_event_dispatchers(inv)]
if "OnInventoryChanged" not in have:
    E.add_event_dispatcher(inv, "OnInventoryChanged")
out["disp_doc"] = E.add_event_dispatcher_parameter.__doc__[:600]
out["BPC_Inventory"] = u.compile_save(inv)
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1))

# ---------- overrides: child graphs that replace functions of the parent (bodies are in the DSL files)
for path, fns in ((f"{I}/BP_Item_Health", ["UseItem"]), (f"{I}/BP_Item_Ammo", ["UseItem"]), (f"{I}/BP_Item_Weapon", ["OnAdded", "OnSelected", "OnRemoved"]),
                  (f"{G}/BP_ItemPickup", ["ApplyDisplayMesh", "GetInteractPrompt", "OnInteracted"])):
    b = L(path)
    for f in fns:
        u.fn(b, f)
    u.compile_save(b)
