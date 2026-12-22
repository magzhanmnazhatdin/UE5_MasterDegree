"""Builds /Game/Maps/L_MainMenu: dark backdrop with the operative under an emergency light; menu game mode shows WBP_MainMenu."""
import unreal
L = unreal.load_asset
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
lib = unreal.EditorAssetLibrary
MAP = "/Game/Maps/L_MainMenu"
if lib.does_asset_exist(MAP):
    les.load_level("/Game/Maps/L_Sandbox")
    lib.delete_asset(MAP)
les.new_level(MAP)
CUBE = L("/Engine/BasicShapes/Cube")
MAT = lambda n: L(f"/Game/Gameplay/Materials/{n}")


def box(c, s, mat):
    a = eas.spawn_actor_from_object(CUBE, unreal.Vector(*c))
    a.set_actor_scale3d(unreal.Vector(*s))
    a.static_mesh_component.set_material(0, MAT(mat))
    return a


box((0, 0, -20), (40, 40, 0.4), "MI_ConcreteDark")          # floor
box((600, 0, 400), (0.4, 40, 8), "MI_Concrete")             # back wall
box((560, -500, 150), (1.2, 1.2, 1.2), "MI_MetalDark")      # crates
box((560, -380, 90), (0.8, 0.8, 0.8), "MI_MetalDark")
box((560, 520, 200), (1.0, 2.0, 4.0), "MI_MetalDark")       # generator block
box((500, 520, 330), (0.1, 0.5, 0.1), "MI_GlowRed")
hero = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(300, 120, 0), unreal.Rotator(roll=0, pitch=0, yaw=125))
sk = hero.skeletal_mesh_component
sk.set_skinned_asset_and_update(L("/Game/Characters/Swat/Mesh/SKM_Swat"))
idle = None
for p in ("/Game/Characters/Heroes/Mannequin/Animations/Locomotion/Unarmed/MM_Unarmed_Idle_Ready",
          "/Game/Characters/Heroes/Mannequin/Animations/Locomotion/Unarmed/MM_Unarmed_Idle"):
    if lib.does_asset_exist(p):
        idle = L(p)
        break
if idle:
    sk.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    sk.override_animation_data(idle, True, True, 0.0, 1.0)
spot = eas.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(150, 300, 420), unreal.Rotator(roll=0, pitch=-55, yaw=-60))
lc = spot.spot_light_component
lc.set_editor_property("intensity", 2500.0); lc.set_editor_property("outer_cone_angle", 35.0)
lc.set_editor_property("light_color", unreal.Color(r=255, g=60, b=40, a=255))
rim = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(520, 100, 250))
rim.point_light_component.set_editor_property("intensity", 250.0)
rim.point_light_component.set_editor_property("light_color", unreal.Color(r=60, g=140, b=255, a=255))
fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
fog.component.set_editor_property("fog_density", 0.02)
pp = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
pp.set_editor_property("unbound", True)
s = pp.settings
for k, v in [("override_auto_exposure_min_brightness", True), ("auto_exposure_min_brightness", 1.0),
             ("override_auto_exposure_max_brightness", True), ("auto_exposure_max_brightness", 1.0),
             ("override_vignette_intensity", True), ("vignette_intensity", 0.8), ("override_auto_exposure_bias", True), ("auto_exposure_bias", -2.5)]:
    s.set_editor_property(k, v)
pp.set_editor_property("settings", s)
# camera: the menu has no pawn; a camera auto-activates for the player
cam = eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(-60, -40, 150), unreal.Rotator(roll=0, pitch=-4, yaw=18))
cam.set_editor_property("auto_activate_for_player", unreal.AutoReceiveInput.PLAYER0)
cam.camera_component.set_editor_property("field_of_view", 70.0)
cam.camera_component.set_editor_property("constrain_aspect_ratio", False)
eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-300, 0, 100))
ws = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings()
ws.set_editor_property("default_game_mode", L("/Game/Core/Framework/BP_MenuGameMode").generated_class())
les.save_current_level()
# project maps (GameDefaultMap / EditorStartupMap) are set in Config/DefaultEngine.ini
