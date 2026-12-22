import unreal, json
from pathlib import Path
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
res = {"world": str(w.get_name()) if w else None}
if w:
    gm = unreal.GameplayStatics.get_game_mode(w)
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    p = pc.get_controlled_pawn() if pc else None
    res.update(gm=gm.get_class().get_name(), pc=pc.get_class().get_name() if pc else None, pawn=p.get_class().get_name() if p else None)
    if p and p.get_class().get_name().startswith("BP_Hero"):
        wh = p.get_editor_property("WeaponHandler")
        res["weapons"] = [(x.get_class().get_name(), str(x.get_attach_parent_socket_name()), x.get_editor_property("hidden")) for x in wh.get_editor_property("Weapons")]
        res["loc"] = str(p.get_actor_location())
        res["anim"] = p.mesh.get_anim_instance().get_class().get_name()
        res["hp"] = p.get_editor_property("Health").get_editor_property("Health")
        res["hud"] = str(pc.get_editor_property("HUDWidget"))
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(res, indent=1))
