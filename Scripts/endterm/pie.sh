#!/bin/bash
# quick PIE restart for tests; $1 = weapons to give (0/1)
cd /d/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm
U="timeout 60 python -I ue.py"
$U -c "unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()" >/dev/null; sleep 1
$U tmp/pre.py >/dev/null
for i in $(seq 20); do sleep 0.5; [ "$($U -c "w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
bool(w and unreal.GameplayStatics.get_player_pawn(w,0))")" = "true" ] && break; done
$U -c "unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(),'t.IdleWhenNotForeground 0')" >/dev/null
[ "$1" = 1 ] && $U tmp/give.py >/dev/null; sleep 1; echo pie
