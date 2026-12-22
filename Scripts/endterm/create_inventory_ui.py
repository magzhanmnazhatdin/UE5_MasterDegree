"""Inventory UI: slot widget, slot bar on the HUD, one end screen, click sounds inside the button style. Also variables used by the DSL."""
import unreal, json, sys
from pathlib import Path
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import importlib, ui_util, bp_util as u
importlib.reload(ui_util); importlib.reload(u)
from ui_util import *
L = unreal.load_asset
E = unreal.BlueprintEditorLibrary
U = "/Game/UI/Endterm"
out = {}
ITEM = "/Game/Core/Items/BP_ItemBase Object Reference"
FILL = {"h": "H_ALIGN_FILL", "v": "V_ALIGN_FILL"}


def size_box(w):
    w.set_editor_property("width_override", 84.0)
    w.set_editor_property("height_override", 84.0)


def tile(w):
    w.set_editor_property("brush_color", color(0.05, 0.06, 0.075, 1))
    w.set_editor_property("padding", unreal.Margin(0, 0, 0, 0))


# ---------- one slot
if not lib.does_asset_exist(f"{U}/WBP_InventorySlot"):
    s = recreate(U, "WBP_InventorySlot")
    build(s, (unreal.SizeBox, "Root", {"_": size_box}, None, [
        border("Frame", (0.2, 0.22, 0.26, 0.6), [
            (unreal.Border, "Tile", {"_": tile}, FILL, [
                (unreal.Overlay, "Layers", {}, FILL, [
                    (unreal.Image, "IMG_Icon", {}, {"pad": 9, **FILL}, [], True),
                    text("TXT_Number", "1", 14, (0.62, 0.66, 0.72, 1), slot={"pad": (6, 2, 0, 0), "h": "H_ALIGN_LEFT", "v": "V_ALIGN_TOP"}, var=True),
                ])])], pad=3, var=True)]))
    finish(s)
s = L(f"{U}/WBP_InventorySlot")
u.var(s, "SelectedColor", "LinearColor", "Slot"); u.var(s, "NormalColor", "LinearColor", "Slot")
u.fn(s, "ShowItem", [("Item", ITEM), ("SlotIndex", "Integer"), ("bSelected", "Boolean")])
u.compile_save(s)
u.cdo(s).set_editor_property("SelectedColor", color(0.98, 0.64, 0.14, 1)); u.cdo(s).set_editor_property("NormalColor", color(0.2, 0.22, 0.26, 0.6))
out["slot"] = u.compile_save(s)

# ---------- slot bar on the HUD
hud = L(f"{U}/WBP_HUD")
root = unreal.find_object(None, f"{U}/WBP_HUD.WBP_HUD:WidgetTree.Root")
if unreal.find_object(None, f"{U}/WBP_HUD.WBP_HUD:WidgetTree.HB_Slots") is None:
    build(hud, (unreal.VerticalBox, "InventoryPanel", {}, {"anchors": (0.5, 1, 0.5, 1), "align": (0.5, 1), "pos": (0, -28), "auto": True}, [
        text("TXT_SelectedItem", "", 18, (0.93, 0.95, 0.97, 1), slot={"h": "H_ALIGN_CENTER", "pad": (0, 0, 0, 6)}, var=True, just="Center", typeface="Regular"),
        (unreal.HorizontalBox, "HB_Slots", {}, {"h": "H_ALIGN_CENTER"}, [], True)]), root, {})
u.var(hud, "Inventory", "/Game/Core/Components/BPC_Inventory Object Reference", "HUD")
u.var(hud, "SlotClass", f"{U}/WBP_InventorySlot Class Reference", "HUD")
u.var(hud, "SlotWidgets", f"{U}/WBP_InventorySlot Object Reference", "HUD", container="Array")
u.compile_save(hud)
u.cdo(hud).set_editor_property("SlotClass", s.generated_class())
out["hud"] = u.compile_save(hud)

# ---------- end screen
es = L(f"{U}/WBP_EndScreen")
u.var(es, "VictoryColor", "SlateColor", "Screen"); u.var(es, "DefeatColor", "SlateColor", "Screen")
u.fn(es, "SetResult", [("bVictory", "Boolean")])
u.compile_save(es)
u.cdo(es).set_editor_property("VictoryColor", slate(color(0.35, 0.9, 0.45, 1))); u.cdo(es).set_editor_property("DefeatColor", slate(color(0.92, 0.22, 0.2, 1)))
out["end"] = u.compile_save(es)

# ---------- the click sound belongs to the button style, so no graph has to play it
snd = L("/Game/Audio/Sounds/UI/Lyra_UI_MainMenu_Select")
for w, bs in (("WBP_MainMenu", ("Play", "Quit")), ("WBP_Pause", ("Resume", "Restart", "MainMenu")), ("WBP_EndScreen", ("Restart", "MainMenu"))):
    for b in bs:
        o = unreal.find_object(None, f"{U}/{w}.{w}:WidgetTree.BTN_{b}")
        st = o.get_editor_property("widget_style"); ss = st.get_editor_property("pressed_slate_sound")
        ss.set_editor_property("resource_object", snd); st.set_editor_property("pressed_slate_sound", ss); o.set_editor_property("widget_style", st)
    if w == "WBP_MainMenu":
        t = unreal.find_object(None, f"{U}/{w}.{w}:WidgetTree.TXT_Controls")
        t.set_editor_property("text", unreal.Text("WASD move   Mouse look   Shift sprint   Space jump   LMB attack   RMB aim   R reload   E interact   Wheel or 1-6 select slot   F use   G drop   Esc pause"))
    u.compile_save(L(f"{U}/{w}"))

# ---------- controller, messages, interaction, hero
pc = L("/Game/Core/Framework/BP_EndtermPlayerController")
u.var(pc, "EndScreenClass", f"{U}/WBP_EndScreen Class Reference", "UI")
unreal.BlueprintToolset.change_variable_type(pc, "EndScreenWidget", f"{U}/WBP_EndScreen Object Reference")
try:  # the first run changes the variable types, then the DSL has to be written, then this script runs once more
    u.compile_save(pc); u.cdo(pc).set_editor_property("EndScreenClass", es.generated_class()); u.compile_save(pc)
except RuntimeError as e:
    out["pc"] = "write dsl/bp_playercontroller.dsl and run again: " + str(e)[:120]
msg = L("/Game/Core/Framework/BFL_Messages")
u.fn(msg, "GetGameController", [], [("Controller", "/Game/Core/Framework/BP_EndtermPlayerController Object Reference")], pure=True)
u.fn(msg, "ShowHitMarker", [("bKill", "Boolean")]); u.compile_save(msg)
it = L("/Game/Core/Components/BPC_Interaction"); u.var(it, "NewFocus", "Actor Object Reference", "Interaction"); u.compile_save(it)
inv = L("/Game/Core/Components/BPC_Inventory"); c = u.cdo(inv)
c.set_editor_property("Capacity", 6); c.set_editor_property("PickupClass", L("/Game/Gameplay/BP_ItemPickup").generated_class()); u.compile_save(inv)
hero = L("/Game/Characters/Hero/BP_HeroCharacter")
u.find_component(hero, "WeaponHandler")[1].set_editor_property("StartingWeapons", [])
hi = u.find_component(hero, "Inventory")[1]
hi.set_editor_property("Capacity", 6); hi.set_editor_property("PickupClass", L("/Game/Gameplay/BP_ItemPickup").generated_class())
hi.set_editor_property("StartingItems", [L("/Game/Core/Items/Data/DA_Item_Axe")])
lib.save_loaded_asset(hero, False)
# the pickup keeps the camera trace working but does not block anybody
pk = L("/Game/Gameplay/BP_ItemPickup"); m = u.find_component(pk, "Mesh")[1]
out["mesh"] = [str(m), str(m.get_outer())]
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1))
