"""Compare animated segment directions of RigTest_Swat and RigTest_Manny (same animation)."""
import unreal, json, math
from pathlib import Path

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("RigTest_")}
SEG = [("pelvis", "spine_01"), ("spine_03", "spine_05"), ("neck_01", "head"),
       ("clavicle_l", "upperarm_l"), ("upperarm_l", "lowerarm_l"), ("lowerarm_l", "hand_l"),
       ("clavicle_r", "upperarm_r"), ("upperarm_r", "lowerarm_r"), ("lowerarm_r", "hand_r"),
       ("thigh_l", "calf_l"), ("calf_l", "foot_l"), ("hand_l", "middle_01_l")]
AX = ["head", "hand_l", "hand_r", "lowerarm_l", "upperarm_l", "spine_05", "foot_l"]


def seg_dirs(a):
    c = a.skeletal_mesh_component
    base = a.get_actor_location()
    d = {}
    for p, ch in SEG:
        v = c.get_socket_location(ch) - c.get_socket_location(p)
        n = v.length()
        d[f"{p}->{ch}"] = (v.x / n, v.y / n, v.z / n) if n > 0 else (0, 0, 0)
    for b in AX:
        t = c.get_socket_transform(b, unreal.RelativeTransformSpace.RTS_ACTOR)
        r = t.rotation
        fx, fz = r.get_axis_x(), r.get_axis_z()
        d["ax_" + b] = ((fx.x, fx.y, fx.z), (fz.x, fz.y, fz.z))
    return d


s, m = seg_dirs(acts["RigTest_Swat"]), seg_dirs(acts["RigTest_Manny"])
out = {"pos": [acts[k].skeletal_mesh_component.get_position() for k in ("RigTest_Swat", "RigTest_Manny")]}
for k in s:
    if k.startswith("ax_"):
        a1 = math.degrees(math.acos(max(-1, min(1, sum(x * y for x, y in zip(s[k][0], m[k][0]))))))
        a2 = math.degrees(math.acos(max(-1, min(1, sum(x * y for x, y in zip(s[k][1], m[k][1]))))))
        out[k] = (round(a1, 1), round(a2, 1))
    else:
        out[k] = round(math.degrees(math.acos(max(-1, min(1, sum(x * y for x, y in zip(s[k], m[k])))))), 1)
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=0))
