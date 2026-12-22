"""Moves any Mixamo character onto the UE5 Manny skeleton (same bone names, hierarchy and axes).

Run headless:  blender -b --factory-startup --python blender_rerig.py -- <source.fbx> <Name> [output folder]
Inputs : the character (Mixamo FBX), SourceAssets/Rerig/SKM_Manny_Simple.fbx (exported from UE)
Outputs: SKM_<Name>_Manny.fbx, <Name>_report.json, Textures/<Name>/*

Idea: take Manny's armature, move every joint to the matching Mixamo joint while keeping each bone's
local axes (the bone frame is turned by the smallest rotation that points it at its new child).
The mesh keeps its own skin weights, renamed to Manny bone names; weights of bones Manny does not
have go to the nearest mapped parent. Animations made for Manny then play directly (no retargeting).
"""
import bpy, json, sys
from mathutils import Vector, Matrix
from pathlib import Path

D = Path("D:/Projects/UnrealProjects/UniProjects/Task0/SourceAssets/Rerig")
SRC, NAME = sys.argv[sys.argv.index("--") + 1:][:2]
OUT = Path((sys.argv[sys.argv.index("--") + 3:] or [str(D)])[0])
report = {}

bpy.ops.wm.read_factory_settings(use_empty=True)


def import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(path), use_anim=False, ignore_leaf_bones=False,
                             automatic_bone_orientation=False)
    return [o for o in bpy.data.objects if o not in before]


def flatten(objs):
    """Drop the FBX empties, join all meshes, bake transforms, strip "mixamorig:". Returns (armature, mesh, armature position)."""
    arm = next(o for o in objs if o.type == "ARMATURE")
    meshes = [o for o in objs if o.type == "MESH"]
    root_pos = arm.matrix_world.translation.copy()
    for o in [arm] + meshes:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
    for e in [o for o in objs if o.type == "EMPTY"]:
        bpy.data.objects.remove(e)
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = mesh = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    for o in (arm, mesh):
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for g in mesh.vertex_groups:
        g.name = g.name.split(":")[-1]
    for b in arm.data.bones:      # Blender renames matching groups together with the bone
        b.name = b.name.split(":")[-1]
    return arm, mesh, root_pos


src_objs = import_fbx(SRC)
src_arm, src_mesh, src_hips = flatten(src_objs)
manny_objs = import_fbx(D / "SKM_Manny_Simple.fbx")
manny_arm, manny_mesh, manny_root = flatten(manny_objs)
report["source_hips_world"] = list(src_hips)
report["manny_root_world"] = list(manny_root)


def heads(arm):
    return {b.name: (arm.matrix_world @ b.head_local).copy() for b in arm.data.bones}


sw = heads(src_arm)
sw.setdefault("Hips", src_hips)      # exports from UE turn the root bone into the armature object
src_hips = sw["Hips"]
mn = heads(manny_arm)

# --- face the same way -------------------------------------------------------------------
fwd_m = (mn["ball_l"] - mn["foot_l"]).to_2d().normalized()
fwd_s = (sw["LeftToeBase"] - sw["LeftFoot"]).to_2d().normalized()
report["forward_manny"], report["forward_source"] = list(fwd_m), list(fwd_s)
if fwd_m.dot(fwd_s) < 0:
    rot = Matrix.Rotation(3.14159265, 4, "Z")
    for o in (src_arm, src_mesh):
        o.matrix_world = rot @ o.matrix_world
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    sw = {k: rot @ v for k, v in sw.items()}
    src_hips = sw["Hips"]
    report["source_rotated_180"] = True
side_ok = (mn["thigh_l"].x > 0) == (sw["LeftUpLeg"].x > 0)
report["left_right_consistent"] = side_ok

# --- bone map: Manny <- Mixamo ------------------------------------------------------------
MAP = {"pelvis": "Hips", "spine_01": "Spine", "spine_03": "Spine1", "spine_05": "Spine2",
       "neck_01": "Neck", "neck_02": "Neck1", "head": "Head"}
for s, S in (("l", "Left"), ("r", "Right")):
    MAP.update({f"clavicle_{s}": f"{S}Shoulder", f"upperarm_{s}": f"{S}Arm",
                f"lowerarm_{s}": f"{S}ForeArm", f"hand_{s}": f"{S}Hand",
                f"thigh_{s}": f"{S}UpLeg", f"calf_{s}": f"{S}Leg", f"foot_{s}": f"{S}Foot",
                f"ball_{s}": f"{S}ToeBase"})
    for f, F in (("thumb", "Thumb"), ("index", "Index"), ("middle", "Middle"), ("ring", "Ring"), ("pinky", "Pinky")):
        for i in (1, 2, 3):
            MAP[f"{f}_0{i}_{s}"] = f"{S}Hand{F}{i}"
missing = [m for m, s in MAP.items() if s not in sw or m not in mn]
report["map_missing"] = missing
for m in missing:
    MAP.pop(m)

target = {m: sw[s].copy() for m, s in MAP.items()}
# spine_02 / spine_04 lie between mapped neighbours: keep Manny's fraction along the chain
for mid, a, b in (("spine_02", "spine_01", "spine_03"), ("spine_04", "spine_03", "spine_05")):
    da, db = (mn[mid] - mn[a]).length, (mn[b] - mn[mid]).length
    target[mid] = target[a].lerp(target[b], da / (da + db))

if "neck_02" not in target:
    da, db = (mn["neck_02"] - mn["neck_01"]).length, (mn["head"] - mn["neck_02"]).length
    target["neck_02"] = target["neck_01"].lerp(target["head"], da / (da + db))

AIM = {"pelvis": "spine_01", "spine_01": "spine_02", "spine_02": "spine_03", "spine_03": "spine_04",
       "spine_04": "spine_05", "spine_05": "neck_01", "neck_01": "neck_02", "neck_02": "head"}
for s in ("l", "r"):
    AIM.update({f"clavicle_{s}": f"upperarm_{s}", f"upperarm_{s}": f"lowerarm_{s}",
                f"lowerarm_{s}": f"hand_{s}", f"hand_{s}": f"middle_01_{s}",
                f"thigh_{s}": f"calf_{s}", f"calf_{s}": f"foot_{s}", f"foot_{s}": f"ball_{s}"})
    for f in ("thumb", "index", "middle", "ring", "pinky"):
        AIM[f"{f}_01_{s}"] = f"{f}_02_{s}"
        AIM[f"{f}_02_{s}"] = f"{f}_03_{s}"
        AIM[f"{f}_metacarpal_{s}"] = f"{f}_01_{s}"
    AIM[f"hand_{s}"] = next((f"{f}_01_{s}" for f in ("middle", "index", "ring") if f"{f}_01_{s}" in target), None)
HEAD_TOP = None  # head keeps the neck's frame delta (aiming it at HeadTop rotated the head)

# --- edit Manny armature -----------------------------------------------------------------
bpy.ops.object.select_all(action="DESELECT")
manny_arm.select_set(True)
bpy.context.view_layer.objects.active = manny_arm
bpy.ops.object.mode_set(mode="EDIT")
ebs = manny_arm.data.edit_bones
orig = {}
for eb in ebs:
    orig[eb.name] = {"m": eb.matrix.copy(), "len": eb.length, "parent": eb.parent.name if eb.parent else None}
    eb.use_connect = False

order = []
def walk(b):
    order.append(b.name)
    for c in b.children:
        walk(c)
for b in [b for b in ebs if b.parent is None]:
    walk(b)

new = {}      # name -> (head Vector, rot3 Matrix, length)
delta = {}    # name -> rotation applied to the bone frame
scale = {}    # name -> length ratio
IK = {"ik_foot_l": "foot_l", "ik_foot_r": "foot_r", "ik_hand_l": "hand_l", "ik_hand_r": "hand_r",
      "ik_hand_gun": "hand_r"}
for name in order:
    o = orig[name]
    om = o["m"]
    ohead = om.translation.copy()
    orot = om.to_3x3()
    p = o["parent"]
    if name in IK:
        continue
    # head
    if name in target:
        head = target[name]
    elif p and p in new:
        ph, prot, plen = new[p]
        pm_orig = orig[p]["m"]
        local = pm_orig.inverted() @ ohead
        head = ph + (delta[p] @ pm_orig.to_3x3()) @ (local * scale[p])
        target[name] = head
    else:
        head = ohead
    # orientation
    aim = AIM.get(name)
    aim_pos = target.get(aim) if aim else None
    if name == "head" and HEAD_TOP is not None:
        aim_pos, aim_orig = HEAD_TOP, ohead + orot.col[1] * o["len"]
        d_orig = (aim_orig - ohead)
        # Manny head bone points up; compare with Mixamo head-top direction
    if aim_pos is not None and (aim_pos - head).length > 1e-5:
        if name == "head":
            d_new = aim_pos - head
        else:
            d_orig = mn[aim] - ohead
            d_new = aim_pos - head
        dq = d_orig.normalized().rotation_difference(d_new.normalized()).to_matrix()
        s = d_new.length / max(d_orig.length, 1e-6) if name != "head" else 1.0
    else:
        dq = delta.get(p, Matrix.Identity(3))
        s = scale.get(p, 1.0)
    rot = dq @ orot
    delta[name] = dq
    scale[name] = s
    new[name] = (head, rot, o["len"] * s)

for name, (head, rot, length) in new.items():
    eb = ebs[name]
    eb.head = head
    eb.tail = head + rot.col[1] * max(length, 0.001)
    eb.align_roll(rot.col[2])
# ik bones follow their driver bone rigidly
for ik, drv in IK.items():
    if ik not in ebs or drv not in new:
        continue
    dm_orig = orig[drv]["m"]
    dm_new = Matrix.Translation(new[drv][0]) @ new[drv][1].to_4x4()
    m = dm_new @ dm_orig.inverted() @ orig[ik]["m"]
    eb = ebs[ik]
    eb.head = m.translation
    eb.tail = m.translation + m.to_3x3().col[1].normalized() * orig[ik]["len"]
    eb.align_roll(m.to_3x3().col[2])
bpy.ops.object.mode_set(mode="OBJECT")

# --- reskin: mesh keeps its Mixamo weights, renamed to Manny bones ---------------------
REV = {v: k for k, v in MAP.items()}
PARENT = {b.name: b.parent.name if b.parent else None for b in src_arm.data.bones}
EXTRA = {}
for g in src_mesh.vertex_groups:
    if g.name not in REV:
        p = g.name
        while p and p not in REV:
            p = PARENT.get(p)
        EXTRA[g.name] = REV.get(p, "head" if g.name in ("LeftEye", "RightEye", "Jaw") else "pelvis")
vg = src_mesh.vertex_groups
renamed, merged, unknown = [], [], []
for g in list(vg):
    if g.name in REV:
        g.name = REV[g.name] + "__tmp"
        renamed.append(g.name)
for g in list(vg):
    if g.name.endswith("__tmp"):
        g.name = g.name[:-5]
for src, dst in EXTRA.items():
    if src in vg:
        s_idx = vg[src].index
        d = vg.get(dst) or vg.new(name=dst)
        for v in src_mesh.data.vertices:
            for ge in v.groups:
                if ge.group == s_idx and ge.weight > 0:
                    d.add([v.index], ge.weight, "ADD")
        vg.remove(vg[src])
        merged.append(src)
manny_names = set(b.name for b in manny_arm.data.bones)
unknown = [g.name for g in vg if g.name not in manny_names]
report["groups_renamed"] = len(renamed)
report["groups_merged"] = merged
report["groups_unknown"] = unknown

# rebind
for m in list(src_mesh.modifiers):
    if m.type == "ARMATURE":
        src_mesh.modifiers.remove(m)
mod = src_mesh.modifiers.new("Armature", "ARMATURE")
mod.object = manny_arm
src_mesh.parent = manny_arm
src_mesh.matrix_parent_inverse = manny_arm.matrix_world.inverted()
src_mesh.name = f"SKM_{NAME}"
src_mesh.data.name = f"SKM_{NAME}"

# limit to 8 influences, normalize
bpy.ops.object.select_all(action="DESELECT")
src_mesh.select_set(True)
bpy.context.view_layer.objects.active = src_mesh
bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=8)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)

# remove old armature and Manny mesh
bpy.data.objects.remove(src_arm)
bpy.data.objects.remove(manny_mesh)
manny_arm.name = "root"
manny_arm.data.name = "root"

# report joint error vs targets
err = {}
for m in MAP:
    b = manny_arm.data.bones.get(m)
    if b:
        err[m] = round(((manny_arm.matrix_world @ b.head_local) - sw[MAP[m]]).length, 5)
report["max_joint_error"] = max(err.values()) if err else None
report["bone_count"] = len(manny_arm.data.bones)
report["materials"] = [m.name for m in src_mesh.data.materials]
report["triangles"] = sum(len(p.vertices) - 2 for p in src_mesh.data.polygons)
report["height_mesh"] = round(src_mesh.dimensions.z, 3)

# textures packed inside the FBX go to OUT/Textures/<Name>, which material slot uses which file goes to the report
tex = OUT / "Textures" / NAME
report["textures"] = {}
for m in src_mesh.data.materials:
    for n in (m.node_tree.nodes if m and m.use_nodes else []):
        if n.type == "TEX_IMAGE" and n.image and n.image.packed_file:
            tex.mkdir(parents=True, exist_ok=True)
            f = tex / Path(n.image.filepath.replace("\\", "/") or n.image.name).name
            f.write_bytes(n.image.packed_file.data)
            to = [f"{l.to_node.type}.{l.to_socket.name}" for l in n.outputs[0].links]
            report["textures"].setdefault(m.name, []).append([f.name, to])

# export in centimetres with unit scale 0.01 so the root bone gets scale 1 in UE
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 0.01
for o in (manny_arm, src_mesh):
    o.parent = None
src_mesh.matrix_world = Matrix.Identity(4)
for o in (manny_arm, src_mesh):
    o.scale = (100.0, 100.0, 100.0)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
src_mesh.parent = manny_arm
src_mesh.matrix_parent_inverse = manny_arm.matrix_world.inverted()
bpy.ops.object.select_all(action="DESELECT")
manny_arm.select_set(True)
src_mesh.select_set(True)
bpy.context.view_layer.objects.active = manny_arm
bpy.ops.export_scene.fbx(filepath=str(OUT / f"SKM_{NAME}_Manny.fbx"), use_selection=True,
                         object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False,
                         mesh_smooth_type="FACE", armature_nodetype="NULL", use_armature_deform_only=False,
                         primary_bone_axis="Y", secondary_bone_axis="X",
                         apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", global_scale=1.0)
(OUT / f"{NAME}_report.json").write_text(json.dumps(report, indent=1, default=str))
