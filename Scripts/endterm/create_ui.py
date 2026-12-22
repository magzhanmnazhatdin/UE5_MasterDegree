"""Builds the widget trees of the endterm UI (logic is added afterwards with the Blueprint DSL)."""
import unreal, json, sys
from pathlib import Path
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import importlib, ui_util
importlib.reload(ui_util)
from ui_util import *

U = "/Game/UI/Endterm"
AMBER = (0.98, 0.64, 0.14, 1)
WHITE = (0.93, 0.95, 0.97, 1)
GREY = (0.62, 0.66, 0.72, 1)
RED = (0.92, 0.22, 0.2, 1)
GREEN = (0.35, 0.9, 0.45, 1)
out = {}
FULL = {"anchors": (0, 0, 1, 1), "pos": (0, 0), "size": (0, 0)}


def canvas(children):
    return (unreal.CanvasPanel, "Root", {}, None, children)


def vbox(name, children, slot=None):
    return (unreal.VerticalBox, name, {}, slot, children)


def hbox(name, children, slot=None):
    return (unreal.HorizontalBox, name, {}, slot, children)


def spacer(name, h):
    return (unreal.Spacer, name, {"size": unreal.Vector2D(1, h)}, None, [])


def menu_column(buttons, title, subtitle, title_col):
    rows = [text("TXT_Title", title, 92, title_col, slot={"h": "H_ALIGN_CENTER"}, just="Center"),
            text("TXT_Subtitle", subtitle, 26, GREY, slot={"h": "H_ALIGN_CENTER", "pad": (0, 0, 0, 36)}, just="Center", typeface="Regular")]
    for b in buttons:
        rows.append((*button(*b)[:3], {"pad": (0, 8, 0, 8), "h": "H_ALIGN_FILL"}, *button(*b)[4:]))
    return vbox("Column", rows, {"anchors": (0.5, 0.5, 0.5, 0.5), "align": (0.5, 0.5), "auto": True})


# ---------------- main menu
wbp = recreate(U, "WBP_MainMenu")
build(wbp, canvas([
    border("BG", (0.015, 0.02, 0.028, 1), [], FULL),
    border("Stripe", (0.98, 0.64, 0.14, 0.08), [], {"anchors": (0, 0.30, 1, 0.30), "pos": (0, 0), "size": (0, 330)}),
    menu_column([("BTN_Play", "PLAY"), ("BTN_Quit", "QUIT")], "BLACKOUT", "SECTOR 7  //  RESTORE THE POWER, REACH EXTRACTION", AMBER),
    text("TXT_Controls", "WASD move   Mouse look   Shift sprint   Space jump   LMB attack   RMB aim   R reload   E interact   Wheel or 1-6 select slot   F use   G drop   Esc pause",
         16, GREY, {"anchors": (0.5, 1, 0.5, 1), "align": (0.5, 1), "pos": (0, -28), "auto": True}, just="Center", typeface="Regular"),
]))
out["WBP_MainMenu"] = finish(wbp)

# ---------------- end screen (one widget for victory and defeat, texts are set by SetResult)
wbp = recreate(U, "WBP_EndScreen")
col_spec = menu_column([("BTN_Restart", "RESTART"), ("BTN_MainMenu", "MAIN MENU")], "EXTRACTED", "SECTOR 7 IS BACK ONLINE. MISSION COMPLETE.", GREEN)
for k in (0, 1):  # title and subtitle are changed at runtime
    col_spec[4][k] = (*col_spec[4][k][:5], True)
col_spec[4].insert(2, text("TXT_Stats", "", 24, WHITE, slot={"h": "H_ALIGN_CENTER", "pad": (0, 0, 0, 30)}, var=True, just="Center", typeface="Regular"))
build(wbp, canvas([border("BG", (0.0, 0.0, 0.0, 0.78), [], FULL), col_spec]))
out["WBP_EndScreen"] = finish(wbp)

# ---------------- pause
wbp = recreate(U, "WBP_Pause")
build(wbp, canvas([border("BG", (0.0, 0.0, 0.0, 0.65), [], FULL),
                   menu_column([("BTN_Resume", "RESUME"), ("BTN_Restart", "RESTART"), ("BTN_MainMenu", "MAIN MENU")], "PAUSED", "", WHITE)]))
out["WBP_Pause"] = finish(wbp)


# ---------------- HUD
def bar(w):
    w.set_editor_property("percent", 1.0)
    w.set_editor_property("fill_color_and_opacity", color(0.35, 0.9, 0.45, 1))
    st = w.get_editor_property("widget_style")
    bg = st.get_editor_property("background_image")
    bg.set_editor_property("tint_color", slate(color(0, 0, 0, 0.55)))
    st.set_editor_property("background_image", bg)
    w.set_editor_property("widget_style", st)


wbp = recreate(U, "WBP_HUD")
build(wbp, canvas([
    border("DamageFlash", (0.75, 0.0, 0.0, 0.18), [], FULL, var=True),
    text("TXT_HitMarker", "\u00d7", 44, WHITE, {"anchors": (0.5, 0.5, 0.5, 0.5), "align": (0.5, 0.5), "auto": True}, var=True, just="Center"),
    border("ObjectivePanel", (0.02, 0.025, 0.03, 0.6), [
        vbox("ObjectiveBox", [
            text("TXT_ObjectiveHeader", "OBJECTIVE", 16, AMBER),
            text("TXT_Objective", "Restore power: 0 / 3 generators", 22, WHITE, var=True, typeface="Regular"),
        ])], {"anchors": (0, 0, 0, 0), "pos": (32, 32), "auto": True}, pad=14),
    text("TXT_Message", "", 30, AMBER, {"anchors": (0.5, 0, 0.5, 0), "align": (0.5, 0), "pos": (0, 110), "auto": True}, var=True, just="Center"),
    text("TXT_Crosshair", "+", 30, (1, 1, 1, 0.85), {"anchors": (0.5, 0.5, 0.5, 0.5), "align": (0.5, 0.5), "auto": True}, var=True, just="Center", typeface="Regular"),
    text("TXT_Prompt", "", 22, WHITE, {"anchors": (0.5, 0.5, 0.5, 0.5), "align": (0.5, 0), "pos": (0, 70), "auto": True}, var=True, just="Center"),
    border("HealthPanel", (0.02, 0.025, 0.03, 0.6), [
        vbox("HealthBox", [
            text("TXT_HealthHeader", "HEALTH", 16, AMBER),
            (unreal.ProgressBar, "PB_Health", {"_": bar}, {"pad": (0, 6, 0, 0)}, [], True),
        ])], {"anchors": (0, 1, 0, 1), "align": (0, 1), "pos": (32, -32), "size": (360, 74)}, pad=12),
    border("WeaponPanel", (0.02, 0.025, 0.03, 0.6), [
        vbox("WeaponBox", [
            text("TXT_Weapon", "FIRE AXE", 20, AMBER, var=True, just="Right"),
            text("TXT_Ammo", "", 40, WHITE, var=True, just="Right"),
        ])], {"anchors": (1, 1, 1, 1), "align": (1, 1), "pos": (-32, -32), "auto": True}, pad=14),
]))
for n in ("DamageFlash", "TXT_HitMarker"):
    unreal.find_object(None, f"{U}/WBP_HUD.WBP_HUD:WidgetTree.{n}").set_visibility(unreal.SlateVisibility.HIDDEN)
out["WBP_HUD"] = finish(wbp)
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1))
