"""Enemy classes: base character, two enemy types, AI controller, BT tasks, enemy weapons (structure + defaults)."""
import unreal, json, sys
from pathlib import Path
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import importlib, bp_util
importlib.reload(bp_util)
from bp_util import *

L = unreal.load_asset
out = {}
E = "/Game/Characters/Enemies"
AI = "/Game/Characters/Enemies/AI"

# ---------- enemy weapons (weaker, less accurate than the player's)
W = "/Game/Weapons/Blueprints"
for name, parent, vals in (("BP_Weapon_EnemyRifle", "BP_Weapon_Rifle", dict(Damage=5.0, Spread=3.5, FireInterval=0.14, ReserveAmmo=9999, MaxReserveAmmo=9999)),
                           ("BP_Weapon_EnemyAxe", "BP_Weapon_Axe", dict(Damage=22.0, FireInterval=1.2))):
    bp = ensure_bp(W, name, L(f"{W}/{parent}").generated_class())
    BT.compile_blueprint(bp)
    c = cdo(bp)
    for k, v in vals.items():
        c.set_editor_property(k, v)
    BT.compile_blueprint(bp); lib.save_loaded_asset(bp, False)

# ---------- blackboard keys are referenced by name from tasks/controller
# ---------- base enemy
base = ensure_bp(E, "BP_EnemyBase", unreal.Character)
add_component(base, L("/Game/Core/Components/BPC_Health").generated_class(), "Health")
add_component(base, L("/Game/Core/Components/BPC_WeaponHandler").generated_class(), "WeaponHandler")
for n, t in [("AttackRange", "Float"), ("AttackCooldown", "Float"), ("BurstCount", "Integer"), ("BurstLeft", "Integer"),
             ("PatrolRadius", "Float"), ("WalkSpeed", "Float"), ("ChaseSpeed", "Float"), ("bIsDead", "Boolean"),
             ("MeshScale", "Float")]:
    var(base, n, t, "Enemy")
var(base, "BodyMesh", "SkeletalMesh Object Reference", "Enemy|Visual")
var(base, "BodyMaterial", "MaterialInterface Object Reference", "Enemy|Visual")
var(base, "HitReactMontages", "AnimMontage Object Reference", "Enemy", container="Array")
var(base, "DeathMontages", "AnimMontage Object Reference", "Enemy", container="Array")
fn(base, "PerformAttack", [("Target", "Actor Object Reference")], [("bStarted", "Boolean")])
fn(base, "FireBurstShot")
fn(base, "HandleDeath", [("Killer", "Actor Object Reference")])
fn(base, "SetChasing", [("bChasing", "Boolean")])
fn(base, "IsInAttackRange", [("Target", "Actor Object Reference")], [("bInRange", "Boolean")], pure=True)
BT.compile_blueprint(base)
_, mesh = find_component(base, "Mesh")
mesh.set_editor_property("skeletal_mesh_asset", L("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"))
mesh.set_editor_property("anim_class", L("/Game/Characters/Shared/Animations/ABP_Humanoid").generated_class())
mesh.set_editor_property("relative_location", unreal.Vector(0, 0, -90))
mesh.set_editor_property("relative_rotation", unreal.Rotator(0, 0, -90))
_, move = find_component(base, "CharacterMovement")
move.set_editor_property("max_walk_speed", 250.0)
move.set_editor_property("orient_rotation_to_movement", True)
move.set_editor_property("use_controller_desired_rotation", True)
move.set_editor_property("rotation_rate", unreal.Rotator(0, 0, 420))
_, wh = find_component(base, "WeaponHandler")
wh.set_editor_property("AttachSocket", "HandGrip_R")
c = cdo(base)
c.set_editor_property("bUseControllerRotationYaw", False)
c.set_editor_property("auto_possess_ai", unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
for k, v in [("AttackRange", 1400.0), ("AttackCooldown", 1.2), ("BurstCount", 4), ("PatrolRadius", 900.0),
             ("WalkSpeed", 220.0), ("ChaseSpeed", 380.0), ("MeshScale", 1.0)]:
    c.set_editor_property(k, v)
A = "/Game/Characters/Heroes/Mannequin/Animations/Actions"
c.set_editor_property("HitReactMontages", [L(f"{A}/AM_MM_HitReact_{n}") for n in ("Front_Lgt_01", "Back_Lgt_01", "Left_Lgt_01", "Right_Lgt_01")])
tags = c.get_editor_property("tags"); c.set_editor_property("tags", list(tags) + ["Enemy"]) if "Enemy" not in [str(t) for t in tags] else None
lib.save_loaded_asset(base, False)
out["base"] = str(base.get_editor_property("status"))

# ---------- AI controller
ctrl = ensure_bp(AI, "BP_EnemyController", unreal.AIController)
perc = add_component(ctrl, unreal.AIPerceptionComponent, "Perception")
for n, t in [("TargetKey", "Name"), ("HomeKey", "Name"), ("PatrolKey", "Name"), ("LoseSightTime", "Float")]:
    var(ctrl, n, t, "AI")
var(ctrl, "Tree", "BehaviorTree Object Reference", "AI")
fn(ctrl, "SetTarget", [("NewTarget", "Actor Object Reference")])
fn(ctrl, "ForgetTarget")
BT.compile_blueprint(ctrl)
_, perc = find_component(ctrl, "Perception")
sight = unreal.new_object(unreal.AISenseConfig_Sight, outer=perc)  # must live inside the component, otherwise it is not saved
sight.set_editor_property("sight_radius", 2600.0)
sight.set_editor_property("lose_sight_radius", 3200.0)
sight.set_editor_property("peripheral_vision_angle_degrees", 70.0)
aff = sight.get_editor_property("detection_by_affiliation")
for k in ("detect_enemies", "detect_neutrals", "detect_friendlies"):
    aff.set_editor_property(k, True)
sight.set_editor_property("detection_by_affiliation", aff)
sight.set_editor_property("max_age", 4.0)
perc.set_editor_property("senses_config", [sight])
perc.set_editor_property("dominant_sense", unreal.AISense_Sight.static_class())
cc = cdo(ctrl)
cc.set_editor_property("TargetKey", "TargetActor"); cc.set_editor_property("HomeKey", "HomeLocation")
cc.set_editor_property("PatrolKey", "PatrolLocation"); cc.set_editor_property("LoseSightTime", 5.0)
lib.save_loaded_asset(ctrl, False)
c.set_editor_property("ai_controller_class", ctrl.generated_class())
lib.save_loaded_asset(base, False)
out["ctrl"] = str(ctrl.get_editor_property("status"))

# ---------- BT tasks
for tname in ("BTT_FindPatrolPoint", "BTT_ApproachTarget", "BTT_Attack"):
    t = ensure_bp(AI, tname, unreal.BTTask_BlueprintBase)
    for n in ("TargetKey", "HomeKey", "PatrolKey"):
        var(t, n, "Name", "AI")
    BT.compile_blueprint(t)
    tc = cdo(t)
    tc.set_editor_property("TargetKey", "TargetActor"); tc.set_editor_property("HomeKey", "HomeLocation"); tc.set_editor_property("PatrolKey", "PatrolLocation")
    lib.save_loaded_asset(t, False)
    out[tname] = str(t.get_editor_property("status"))

# ---------- enemy types
types = {
    "BP_Enemy_Rifleman": dict(weapon="BP_Weapon_EnemyRifle", hp=90.0, AttackRange=1500.0, AttackCooldown=1.4, BurstCount=4,
                              WalkSpeed=200.0, ChaseSpeed=330.0, mesh="/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple", scale=1.0),
    "BP_Enemy_Brute": dict(weapon="BP_Weapon_EnemyAxe", hp=220.0, AttackRange=170.0, AttackCooldown=1.3, BurstCount=1,
                           WalkSpeed=240.0, ChaseSpeed=470.0, mesh="/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple", scale=1.18),
}
for n, d in types.items():
    bp = ensure_bp(E, n, base.generated_class())
    BT.compile_blueprint(bp)
    ec = cdo(bp)
    for k in ("AttackRange", "AttackCooldown", "BurstCount", "WalkSpeed", "ChaseSpeed"):
        ec.set_editor_property(k, d[k])
    ec.set_editor_property("MeshScale", d["scale"])
    ec.set_editor_property("BodyMesh", L(d["mesh"]))
    ec.set_editor_property("ai_controller_class", ctrl.generated_class())
    BT.compile_blueprint(bp); lib.save_loaded_asset(bp, False)
    out[n] = [str(bp.get_editor_property("status")), d["weapon"], d["hp"]]
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1))
