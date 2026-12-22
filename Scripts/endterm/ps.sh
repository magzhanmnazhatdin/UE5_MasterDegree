#!/bin/bash
# ps.sh name -> player view screenshot with UI, copied to Saved/cap/name.png
cd /d/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm; D=/d/Projects/UnrealProjects/UniProjects/Task0/Saved/Screenshots/WindowsEditor
b=$(ls -t $D | head -1)
timeout 60 python -I ue.py -c "w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
p=pc.get_controlled_pawn()
if p: pc.set_view_target_with_blend(p,0.0)
unreal.SystemLibrary.execute_console_command(w,'${2:-Shot showui}')" >/dev/null
for i in 1 2 3 4 5 6 7 8 9 10; do sleep 0.4; n=$(ls -t $D | head -1); [ "$n" != "$b" ] && break; done; sleep 0.3; cp "$D/$n" ../../Saved/cap/$1.png; echo $n
