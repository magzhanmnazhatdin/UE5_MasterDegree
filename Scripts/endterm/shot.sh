#!/bin/bash
# usage: shot.sh yaw_deg dist height -> PIE screenshot from a camera orbiting the player (needs ShotCam actor in level)
cd /d/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm
timeout 60 python -I ue.py -c "import math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0); p=pc.get_controlled_pawn()
cam=[a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.CameraActor) if a.get_actor_label()=='ShotCam'][0]
yaw=math.radians(p.get_actor_rotation().yaw+${1:-150})
tgt=p.get_actor_location()+unreal.Vector(0,0,${4:-30})
loc=tgt+unreal.Vector(math.cos(yaw)*${2:-220}, math.sin(yaw)*${2:-220}, ${3:-30})
cam.set_actor_location(loc,False,False)
cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(loc,tgt),False)
pc.set_view_target_with_blend(cam,0.0)" > /dev/null
sleep 1
timeout 60 python -I ue.py -c "w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.SystemLibrary.execute_console_command(w,'HighResShot 1')" > /dev/null
sleep 4
echo "D:/Projects/UnrealProjects/UniProjects/Task0/Saved/Screenshots/WindowsEditor/$(ls -t /d/Projects/UnrealProjects/UniProjects/Task0/Saved/Screenshots/WindowsEditor/ | head -1)"
