import bpy, json, sys
from pathlib import Path

D = Path("D:/Projects/UnrealProjects/UniProjects/Task0/SourceAssets/Rerig")
bpy.ops.wm.read_factory_settings(use_empty=True)
out = {"version": bpy.app.version_string, "ops": [o for o in dir(bpy.ops.import_scene)] + ["wm:" + o for o in dir(bpy.ops.wm) if "fbx" in o]}

def imp(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(path), use_anim=False, ignore_leaf_bones=True, automatic_bone_orientation=False)
    return [o for o in bpy.data.objects if o not in before]

for name in ["Swat_Original.fbx", "SKM_Manny_Simple.fbx"]:
    objs = imp(D / name)
    info = []
    for o in objs:
        d = {"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
             "scale": list(o.scale), "rot": list(o.rotation_euler), "loc": list(o.location),
             "dims": list(o.dimensions)}
        if o.type == "ARMATURE":
            d["bones"] = [(b.name, b.parent.name if b.parent else None,
                           [round(v, 3) for v in (o.matrix_world @ b.head_local)],
                           [round(v, 3) for v in (o.matrix_world @ b.tail_local)]) for b in o.data.bones]
        if o.type == "MESH":
            d["verts"] = len(o.data.vertices)
            d["groups"] = [g.name for g in o.vertex_groups]
            d["materials"] = [m.name if m else None for m in o.data.materials]
        info.append(d)
    out[name] = info

(D / "blender_inspect.json").write_text(json.dumps(out, indent=1))
