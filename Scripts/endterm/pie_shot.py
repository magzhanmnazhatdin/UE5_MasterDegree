"""In PIE: optionally give a weapon, swing the hero's camera boom to look from the side, take a screenshot."""
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
p = unreal.GameplayStatics.get_player_pawn(w, 0)
WEAPON = globals().get("WEAPON")
if WEAPON:
    p.get_editor_property("WeaponHandler").call_method("AddWeapon", (unreal.load_asset(WEAPON).generated_class(),))
boom = p.get_editor_property("CameraBoom")
boom.set_editor_property("use_pawn_control_rotation", False)
boom.set_editor_property("enable_camera_lag", False)
boom.set_editor_property("target_arm_length", globals().get("DIST", 220.0))
boom.set_editor_property("socket_offset", unreal.Vector(0, 0, 0))
boom.set_relative_rotation(unreal.Rotator(0, globals().get("PITCH", -10.0), globals().get("YAW", 120.0)), False, False)
unreal.SystemLibrary.execute_console_command(w, "HighResShot 1")
