"""Puts an in-game shot of the power lab behind the main menu (run after create_ui.py)."""
import unreal
HERE = "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm"
t = unreal.AssetImportTask()
for k, v in dict(filename=f"{HERE}/src/T_MenuBackground.jpg", destination_path="/Game/UI/Endterm", destination_name="T_MenuBackground",
                 automated=True, replace_existing=True, save=False).items():
    t.set_editor_property(k, v)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
tex = unreal.load_asset("/Game/UI/Endterm/T_MenuBackground")
tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
tex.set_editor_property("never_stream", True)
unreal.EditorAssetLibrary.save_loaded_asset(tex, False)
wbp = unreal.load_asset("/Game/UI/Endterm/WBP_MainMenu")
W = "/Game/UI/Endterm/WBP_MainMenu.WBP_MainMenu:WidgetTree."
bg = unreal.find_object(None, W + "BG")
b = bg.get_editor_property("background")
b.set_editor_property("resource_object", tex)
b.set_editor_property("draw_as", unreal.SlateBrushDrawType.IMAGE)
b.set_editor_property("image_size", unreal.DeprecateSlateVector2D(1920, 1080) if hasattr(unreal, "DeprecateSlateVector2D") else unreal.Vector2D(1920, 1080))
bg.set_editor_property("background", b)
bg.set_editor_property("brush_color", unreal.LinearColor(0.55, 0.55, 0.55, 1.0))
unreal.find_object(None, W + "Stripe").set_editor_property("brush_color", unreal.LinearColor(0.0, 0.0, 0.0, 0.55))
unreal.get_editor_subsystem(unreal.WidgetBlueprintEditorSubsystem).compile_widget_blueprint(wbp)
unreal.EditorAssetLibrary.save_loaded_asset(wbp, False)
