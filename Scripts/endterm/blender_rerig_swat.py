"""Re-rig the Swat mesh onto the UE5 Manny skeleton (same bone names, hierarchy and axes).

Run headless:  blender -b --factory-startup --python blender_rerig_swat.py
Inputs : SourceAssets/Rerig/Swat_Original.fbx, SourceAssets/Rerig/SKM_Manny_Simple.fbx (exported from UE)
Outputs: SourceAssets/Rerig/SKM_Swat_Manny.fbx, SourceAssets/Rerig/Swat_Manny_Rerig.blend, rerig_report.json

Idea: take Manny's armature, move every joint to the matching Swat (Mixamo) joint while keeping
each bone's local axes (we rotate the bone frame by the smallest rotation that points it at its
new child). Then the Swat mesh keeps its own Mixamo skin weights, renamed to Manny bone names.
Animations made for Manny then play on Swat directly (no retargeting).
"""
import bpy, json
from mathutils import Vector, Matrix
from pathlib import Path

D = Path("D:/Projects/UnrealProjects/UniProjects/Task0/SourceAssets/Rerig")
report = {}

bpy.ops.wm.read_factory_settings(use_empty=True)


def import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(path), use_anim=False, ignore_leaf_bones=False,
                             automatic_bone_orientation=False)
    return [o for o in bpy.data.objects if o not in before]


def flatten(objs):
    """Remove the 0.01 FBX empty, bake all transforms. Returns (armature, mesh, root_bone_world_pos)."""
    arm = next(o for o in objs if o.type == "ARMATURE")
    mesh = next(o for o in objs if o.type == "MESH")
    empties = [o for o in objs if o.type == "EMPTY"]
    root_pos = arm.matrix_world.translation.copy()
    for o in (arm, mesh):
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
    for e in empties:
        bpy.data.objects.remove(e)
    bpy.context.view_layer.update()
    for o in (arm, mesh):
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return arm, mesh, root_pos


swat_objs = import_fbx(D / "Swat_Original.fbx")
swat_arm, swat_mesh, swat_hips = flatten(swat_objs)
manny_objs = import_fbx(D / "SKM_Manny_Simple.fbx")
manny_arm, manny_mesh, manny_root = flatten(manny_objs)
report["swat_hips_world"] = list(swat_hips)
report["manny_root_world"] = list(manny_root)


def heads(arm):
    return {b.name: (arm.matrix_world @ b.head_local).copy() for b in arm.data.bones}


sw = heads(swat_arm)
sw["Hips"] = swat_hips
mn = heads(manny_arm)

# --- face the same way -------------------------------------------------------------------
fwd_m = (mn["ball_l"] - mn["foot_l"]).to_2d().normalized()
fwd_s = (sw["LeftToeBase"] - sw["LeftFoot"]).to_2d().normalized()
report["forward_manny"], report["forward_swat"] = list(fwd_m), list(fwd_s)
if fwd_m.dot(fwd_s) < 0:
    rot = Matrix.Rotation(3.14159265, 4, "Z")
    for o in (swat_arm, swat_mesh):
        o.matrix_world = rot @ o.matrix_world
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    sw = {k: rot @ v for k, v in sw.items()}
    swat_hips = sw["Hips"]
    report["swat_rotated_180"] = True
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

# --- reskin: Swat mesh keeps its Mixamo weights, renamed to Manny bones ---------------------
REV = {v: k for k, v in MAP.items()}
EXTRA = {"LeftEye": "head", "RightEye": "head", "Jaw": "head", "HeadTop_End": "head"}
vg = swat_mesh.vertex_groups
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
        for v in swat_mesh.data.vertices:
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
for m in list(swat_mesh.modifiers):
    if m.type == "ARMATURE":
        swat_mesh.modifiers.remove(m)
mod = swat_mesh.modifiers.new("Armature", "ARMATURE")
mod.object = manny_arm
swat_mesh.parent = manny_arm
swat_mesh.matrix_parent_inverse = manny_arm.matrix_world.inverted()
swat_mesh.name = "SKM_Swat"
swat_mesh.data.name = "SKM_Swat"

# limit to 8 influences, normalize
bpy.ops.object.select_all(action="DESELECT")
swat_mesh.select_set(True)
bpy.context.view_layer.objects.active = swat_mesh
bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=8)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)

# remove old Swat armature and Manny mesh
bpy.data.objects.remove(swat_arm)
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
report["height_mesh"] = round(swat_mesh.dimensions.z, 3)

bpy.ops.wm.save_as_mainfile(filepath=str(D / "Swat_Manny_Rerig.blend"))

# export in centimetres with unit scale 0.01 so the root bone gets scale 1 in UE
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 0.01
for o in (manny_arm, swat_mesh):
    o.parent = None
swat_mesh.matrix_world = Matrix.Identity(4)
for o in (manny_arm, swat_mesh):
    o.scale = (100.0, 100.0, 100.0)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
swat_mesh.parent = manny_arm
swat_mesh.matrix_parent_inverse = manny_arm.matrix_world.inverted()
bpy.ops.object.select_all(action="DESELECT")
manny_arm.select_set(True)
swat_mesh.select_set(True)
bpy.context.view_layer.objects.active = manny_arm
bpy.ops.export_scene.fbx(filepath=str(D / "SKM_Swat_Manny.fbx"), use_selection=True,
                         object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False,
                         mesh_smooth_type="FACE", armature_nodetype="NULL", use_armature_deform_only=False,
                         primary_bone_axis="Y", secondary_bone_axis="X",
                         apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", global_scale=1.0)
(D / "rerig_report.json").write_text(json.dumps(report, indent=1, default=str))
