"""Helpers that build widget blueprint trees from a nested spec (runs inside the editor)."""
import unreal

WS = unreal.get_editor_subsystem(unreal.WidgetBlueprintEditorSubsystem)
lib = unreal.EditorAssetLibrary

FONT = "/Engine/EngineFonts/Roboto.Roboto"


def color(r, g, b, a=1.0):
    return unreal.LinearColor(r, g, b, a)


def slate(c):
    return unreal.SlateColor(specified_color=c)


def recreate(folder, name, parent=unreal.UserWidget):
    path = f"{folder}/{name}"
    if lib.does_asset_exist(path):
        lib.delete_asset(path)
    return WS.create_widget_blueprint(folder, name, parent)


def font(size, typeface="Bold"):
    f = unreal.SlateFontInfo()
    f.set_editor_property("font_object", unreal.load_asset(FONT))
    f.set_editor_property("typeface_font_name", typeface)
    f.set_editor_property("size", size)
    return f


def _apply_slot(w, s):
    slot = w.get_editor_property("slot")
    if slot is None or not s:
        return
    if isinstance(slot, unreal.CanvasPanelSlot):
        if "anchors" in s:
            a = s["anchors"]
            slot.set_anchors(unreal.Anchors(minimum=unreal.Vector2D(a[0], a[1]), maximum=unreal.Vector2D(a[2], a[3])))
        if "align" in s:
            slot.set_alignment(unreal.Vector2D(*s["align"]))
        if "pos" in s:
            slot.set_position(unreal.Vector2D(*s["pos"]))
        if "size" in s:
            slot.set_size(unreal.Vector2D(*s["size"]))
        if s.get("auto"):
            slot.set_auto_size(True)
        if "z" in s:
            slot.set_z_order(s["z"])
    else:
        if "pad" in s:
            p = s["pad"]
            p = (p, p, p, p) if isinstance(p, (int, float)) else p
            slot.set_padding(unreal.Margin(*p))
        if "h" in s and hasattr(slot, "set_horizontal_alignment"):
            slot.set_horizontal_alignment(getattr(unreal.HorizontalAlignment, s["h"]))
        if "v" in s and hasattr(slot, "set_vertical_alignment"):
            slot.set_vertical_alignment(getattr(unreal.VerticalAlignment, s["v"]))
        if "fill" in s and hasattr(slot, "set_size"):
            sz = unreal.SlateChildSize()
            sz.set_editor_property("size_rule", unreal.SlateSizeRule.FILL)
            sz.set_editor_property("value", s["fill"])
            slot.set_size(sz)


def build(wbp, spec, parent=None, created=None):
    """spec = (WidgetClass, name, props: dict, slot: dict, children: list, is_variable)"""
    created = {} if created is None else created
    cls, name, props, slot, children = spec[:5]
    is_var = spec[5] if len(spec) > 5 else False
    info = WS.create_and_add_widget(wbp, cls, name, parent, -1)
    w = info.get_editor_property("widget")
    for k, v in (props or {}).items():
        if callable(v):
            v(w)
        else:
            w.set_editor_property(k, v)
    _apply_slot(w, slot)
    WS.toggle_widget_as_variable(wbp, w, bool(is_var), True)
    created[name] = w
    for ch in children or []:
        build(wbp, ch, w, created)
    return created


def text(name, txt, size=24, col=(1, 1, 1, 1), slot=None, var=False, just="Left", typeface="Bold", shadow=True):
    def setup(w):
        w.set_editor_property("text", unreal.Text(txt))
        w.set_editor_property("font", font(size, typeface))
        w.set_editor_property("color_and_opacity", slate(color(*col)))
        w.set_editor_property("justification", getattr(unreal.TextJustify, just.upper()))
        if shadow:
            w.set_editor_property("shadow_offset", unreal.Vector2D(2, 2))
            w.set_editor_property("shadow_color_and_opacity", color(0, 0, 0, 0.75))
    return (unreal.TextBlock, name, {"_": setup}, slot, [], var)


def border(name, col, children, slot=None, pad=12, var=False):
    def setup(w):
        w.set_editor_property("brush_color", color(*col))
        w.set_editor_property("padding", unreal.Margin(pad, pad, pad, pad))
    return (unreal.Border, name, {"_": setup}, slot, children, var)


def button(name, label, slot=None, base=(0.08, 0.09, 0.11, 0.92), hover=(0.95, 0.62, 0.12, 1.0), size=28):
    def setup(w):
        st = w.get_editor_property("widget_style")
        for state, c in (("normal", base), ("hovered", hover), ("pressed", (0.7, 0.42, 0.05, 1.0))):
            b = st.get_editor_property(state)
            b.set_editor_property("tint_color", slate(color(*c)))
            b.set_editor_property("draw_as", unreal.SlateBrushDrawType.ROUNDED_BOX)
            st.set_editor_property(state, b)
        st.set_editor_property("normal_padding", unreal.Margin(24, 12, 24, 12))
        st.set_editor_property("pressed_padding", unreal.Margin(24, 14, 24, 10))
        w.set_editor_property("widget_style", st)
    return (unreal.Button, name, {"_": setup}, slot,
            [text(f"{name}_Label", label, size, slot={"h": "H_ALIGN_CENTER", "v": "V_ALIGN_CENTER"}, just="Center")], True)


def finish(wbp):
    ok = WS.compile_widget_blueprint(wbp)
    lib.save_loaded_asset(wbp, False)
    return ok
