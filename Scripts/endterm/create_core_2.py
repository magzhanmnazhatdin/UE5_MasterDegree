"""Core gameplay classes, part 2: weapon variants and the hero character (structure + defaults)."""
import unreal, json, sys
from pathlib import Path
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import importlib, bp_util
importlib.reload(bp_util)
from bp_util import *

out = {}
W = "/Game/Weapons/Blueprints"
base_cls = unreal.load_asset(f"{W}/BP_WeaponBase").generated_class()
L = unreal.load_asset

WEAPONS = {
    "BP_Weapon_Rifle": dict(mesh="/Game/Weapons/Rifle/Meshes/SKM_Rifle", static=None, WeaponName="Assault Rifle", WeaponPose=1,
                            bAutomatic=True, bIsMelee=False, Damage=12.0, FireInterval=0.11, Range=8000.0, Spread=1.2,
                            ClipSize=30, AmmoInClip=30, ReserveAmmo=90, MaxReserveAmmo=240, MuzzleSocket="Muzzle",
                            fire="/Game/Weapons/Rifle/Animations/AM_MM_Rifle_Fire", reload="/Game/Weapons/Rifle/Animations/AM_MM_Rifle_Reload"),
    "BP_Weapon_Pistol": dict(mesh="/Game/Weapons/Pistol/Meshes/SKM_Pistol", static=None, WeaponName="Pistol", WeaponPose=2,
                             bAutomatic=False, bIsMelee=False, Damage=24.0, FireInterval=0.22, Range=6000.0, Spread=0.6,
                             ClipSize=12, AmmoInClip=12, ReserveAmmo=48, MaxReserveAmmo=120, MuzzleSocket="Muzzle",
                             fire="/Game/Weapons/Pistol/Animations/AM_MM_Pistol_Fire", reload="/Game/Weapons/Pistol/Animations/AM_MM_Pistol_Reload"),
    "BP_Weapon_Axe": dict(mesh=None, static="/Game/Weapons/Axe/Meshes/SM_Axe", WeaponName="Fire Axe", WeaponPose=0,
                          bAutomatic=False, bIsMelee=True, Damage=45.0, FireInterval=0.9, Range=0.0, Spread=0.0,
                          ClipSize=0, AmmoInClip=0, ReserveAmmo=0, MaxReserveAmmo=0, MuzzleSocket="None",
                          fire="/Game/Characters/Heroes/Mannequin/Animations/Actions/AM_MM_Pistol_Melee", reload=None),
}
for name, d in WEAPONS.items():
    bp = ensure_bp(W, name, base_cls)
    BT.compile_blueprint(bp)
    _, mesh = find_component(bp, "Mesh")
    _, smesh = find_component(bp, "StaticMesh")
    if d["mesh"] and mesh:
        mesh.set_editor_property("skeletal_mesh_asset", L(d["mesh"]))
    if d["static"] and smesh:
        smesh.set_editor_property("static_mesh", L(d["static"]))
    for comp in (mesh, smesh):
        if comp:
            comp.set_collision_profile_name("NoCollision")
            comp.set_editor_property("cast_shadow", True)
    c = cdo(bp)
    for k in ["WeaponPose", "bAutomatic", "bIsMelee", "Damage", "FireInterval", "Range", "Spread", "ClipSize",
              "AmmoInClip", "ReserveAmmo", "MaxReserveAmmo"]:
        c.set_editor_property(k, d[k])
    c.set_editor_property("WeaponName", unreal.Text(d["WeaponName"]))
    c.set_editor_property("MuzzleSocket", d["MuzzleSocket"])
    c.set_editor_property("MeleeRadius", 110.0)
    c.set_editor_property("MeleeHitDelay", 0.35)
    c.set_editor_property("CharacterFireMontage", L(d["fire"]))
    if d["reload"]:
        c.set_editor_property("CharacterReloadMontage", L(d["reload"]))
    c.set_editor_property("FireSound", L("/Game/Weapons/GrenadeLauncher/Audio/FirstPersonTemplateWeaponFire02") if not d["bIsMelee"] else None)
    lib.save_loaded_asset(bp, False)
    out[name] = str(bp.get_editor_property("status"))

# ---------- hero character
H = "/Game/Characters/Hero"
hero = ensure_bp(H, "BP_HeroCharacter", unreal.Character)
boom = add_component(hero, unreal.SpringArmComponent, "CameraBoom")
cam = add_component(hero, unreal.CameraComponent, "FollowCamera", "CameraBoom")
health = add_component(hero, unreal.load_asset("/Game/Core/Components/BPC_Health").generated_class(), "Health")
weapons = add_component(hero, unreal.load_asset("/Game/Core/Components/BPC_WeaponHandler").generated_class(), "WeaponHandler")
interact = add_component(hero, unreal.load_asset("/Game/Core/Components/BPC_Interaction").generated_class(), "Interaction")
boom.set_editor_property("target_arm_length", 320.0)
boom.set_editor_property("socket_offset", unreal.Vector(0, 55, 65))
boom.set_editor_property("use_pawn_control_rotation", True)
boom.set_editor_property("enable_camera_lag", True)
boom.set_editor_property("camera_lag_speed", 18.0)
boom.set_relative_location(unreal.Vector(0, 0, 40), False, False) if False else boom.set_editor_property("relative_location", unreal.Vector(0, 0, 40))
for n, t in [("bIsAiming", "Boolean"), ("bIsSprinting", "Boolean"), ("bIsDead", "Boolean"),
             ("WalkSpeed", "Float"), ("SprintSpeed", "Float"), ("AimSpeed", "Float"),
             ("DefaultArmLength", "Float"), ("AimArmLength", "Float")]:
    var(hero, n, t, "Hero")
var(hero, "HitReactMontages", "AnimMontage Object Reference", "Hero", container="Array")
fn(hero, "UpdateMovementSpeed")
fn(hero, "HandleDeath", [("Killer", "Actor Object Reference")])
fn(hero, "MoveInput", [("Axis", "Vector2D")])
fn(hero, "LookInput", [("Axis", "Vector2D")])
fn(hero, "SetAiming", [("bAim", "Boolean")])
BT.compile_blueprint(hero)
_, mesh = find_component(hero, "CharacterMesh0")
if mesh is None:
    _, mesh = find_component(hero, "Mesh")
out["mesh_found"] = mesh is not None
if mesh:
    mesh.set_editor_property("skeletal_mesh_asset", L("/Game/Characters/Swat/Mesh/SKM_Swat"))
    mesh.set_editor_property("anim_class", L("/Game/Characters/Shared/Animations/ABP_Humanoid").generated_class())
    mesh.set_editor_property("relative_location", unreal.Vector(0, 0, -96))   # the soldier's ankles sit higher than Manny's, 6 cm lower puts the soles on the floor
    mesh.set_editor_property("relative_rotation", unreal.Rotator(0, 0, -90))
_, move = find_component(hero, "CharMoveComp")
out["move_found"] = move is not None
if move:
    move.set_editor_property("max_walk_speed", 380.0)
    move.set_editor_property("orient_rotation_to_movement", False)
    move.set_editor_property("jump_z_velocity", 520.0)
    move.set_editor_property("air_control", 0.35)
    move.set_editor_property("braking_deceleration_walking", 1400.0)
c = cdo(hero)
c.set_editor_property("bUseControllerRotationYaw", True)
for k, v in [("WalkSpeed", 380.0), ("SprintSpeed", 560.0), ("AimSpeed", 230.0), ("DefaultArmLength", 320.0), ("AimArmLength", 170.0)]:
    c.set_editor_property(k, v)
c.set_editor_property("HitReactMontages", [L(f"/Game/Characters/Heroes/Mannequin/Animations/Actions/AM_MM_HitReact_{n}")
                                           for n in ("Front_Lgt_01", "Back_Lgt_01", "Left_Lgt_01", "Right_Lgt_01")])
lib.save_loaded_asset(hero, False)
out["hero"] = str(hero.get_editor_property("status"))
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1))
