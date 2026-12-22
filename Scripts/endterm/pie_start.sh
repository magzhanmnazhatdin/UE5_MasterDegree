#!/bin/bash
# restart PIE and optionally give weapons (asset paths)
cd /d/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm
timeout 60 python -I ue.py -c "unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()" >/dev/null; sleep 2
timeout 60 python -I ue.py -c "unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()" >/dev/null; sleep 7
timeout 60 python -I ue.py -c "w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.SystemLibrary.execute_console_command(w,'t.IdleWhenNotForeground 0')
p=unreal.GameplayStatics.get_player_pawn(w,0)
for a in '$*'.split():
    p.get_editor_property('WeaponHandler').call_method('AddWeapon',(unreal.load_asset(a).generated_class(),))
'started'"
