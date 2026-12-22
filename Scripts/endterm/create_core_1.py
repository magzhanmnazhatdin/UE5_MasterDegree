"""Core gameplay classes, part 1: interfaces, health component, weapons, weapon handler, interaction."""
import unreal, json, sys
from pathlib import Path
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
import importlib, bp_util
importlib.reload(bp_util)
from bp_util import *

out = {}
I = "/Game/Core/Interfaces"
# ---------- interfaces
bpi = ensure_bp(I, "BPI_Interactable", unreal.Interface)
fn(bpi, "Interact", [("Interactor", "Actor Object Reference")])
fn(bpi, "GetInteractPrompt", [], [("Prompt", "Text")])
fn(bpi, "CanInteract", [("Interactor", "Actor Object Reference")], [("bCanInteract", "Boolean")])
out["BPI_Interactable"] = compile_save(bpi)

bpa = ensure_bp(I, "BPI_Activatable", unreal.Interface)
fn(bpa, "SetActivated", [("bActivated", "Boolean")])
out["BPI_Activatable"] = compile_save(bpa)

bpg = ensure_bp(I, "BPI_GameFlow", unreal.Interface)
fn(bpg, "ReportObjectiveCompleted", [("ObjectiveId", "Name")])
fn(bpg, "ReportPlayerDied", [])
fn(bpg, "ReportPlayerReachedExit", [])
fn(bpg, "ReportEnemyKilled", [("Enemy", "Actor Object Reference")])
out["BPI_GameFlow"] = compile_save(bpg)

bpp = ensure_bp(I, "BPI_PickupReceiver", unreal.Interface)
fn(bpp, "ReceiveHealth", [("Amount", "Float")], [("bAccepted", "Boolean")])
fn(bpp, "ReceiveAmmo", [("Amount", "Integer")], [("bAccepted", "Boolean")])
fn(bpp, "ReceiveWeapon", [("WeaponClass", "Actor Class Reference")], [("bAccepted", "Boolean")])
out["BPI_PickupReceiver"] = compile_save(bpp)

# ---------- health component
C = "/Game/Core/Components"
h = ensure_bp(C, "BPC_Health", unreal.ActorComponent)
var(h, "MaxHealth", "Float", "Health", "Health at spawn and the cap for healing")
var(h, "Health", "Float", "Health")
var(h, "bIsDead", "Boolean", "Health")
fn(h, "HandleDamage", [("DamagedActor", "Actor Object Reference"), ("Damage", "Float"), ("DamageType", "DamageType Object Reference"), ("InstigatedBy", "Controller Object Reference"), ("DamageCauser", "Actor Object Reference")])
fn(h, "Heal", [("Amount", "Float")], [("bHealed", "Boolean")])
fn(h, "GetHealthPercent", [], [("Percent", "Float")], pure=True)
out["BPC_Health"] = compile_save(h)
unreal.get_default_object(h.generated_class()).set_editor_property("MaxHealth", 100.0)
out["BPC_Health_save"] = compile_save(h)

# ---------- weapon base
W = "/Game/Weapons/Blueprints"
wb = ensure_bp(W, "BP_WeaponBase", unreal.Actor)
add_component(wb, unreal.SceneComponent, "Root")
mesh = add_component(wb, unreal.SkeletalMeshComponent, "Mesh", "Root")
smesh = add_component(wb, unreal.StaticMeshComponent, "StaticMesh", "Root")
for m in (mesh, smesh):
    m.set_editor_property("collision_enabled", unreal.CollisionEnabled.NO_COLLISION) if hasattr(m, "collision_enabled") else None
for n, t in [("WeaponName", "Text"), ("WeaponPose", "Integer"), ("bIsMelee", "Boolean"), ("bAutomatic", "Boolean"),
             ("Damage", "Float"), ("FireInterval", "Float"), ("Range", "Float"), ("Spread", "Float"),
             ("ClipSize", "Integer"), ("AmmoInClip", "Integer"), ("ReserveAmmo", "Integer"), ("MaxReserveAmmo", "Integer"),
             ("MuzzleSocket", "Name"), ("LastFireTime", "Float")]:
    var(wb, n, t, "Weapon")
for n, t in [("CharacterFireMontage", "AnimMontage Object Reference"), ("CharacterReloadMontage", "AnimMontage Object Reference"),
             ("WeaponFireAnim", "AnimSequence Object Reference"), ("FireSound", "SoundBase Object Reference"),
             ("ImpactSound", "SoundBase Object Reference"), ("MuzzleFlash", "NiagaraSystem Object Reference"),
             ("ImpactEffect", "NiagaraSystem Object Reference")]:
    var(wb, n, t, "Weapon|Assets")
fn(wb, "CanFire", [], [("bCanFire", "Boolean")], pure=True)
fn(wb, "Fire", [("Shooter", "Pawn Object Reference"), ("AimStart", "Vector"), ("AimDirection", "Vector")], [("bFired", "Boolean")])
fn(wb, "Reload", [], [("bReloaded", "Boolean")])
fn(wb, "AddAmmo", [("Amount", "Integer")], [("bAdded", "Boolean")])
fn(wb, "GetMuzzleLocation", [], [("Location", "Vector")], pure=True)
fn(wb, "ApplyHit", [("Shooter", "Pawn Object Reference"), ("Hit", "HitResult")]) if False else None
out["BP_WeaponBase"] = compile_save(wb)

# ---------- weapon handler component
wh = ensure_bp(C, "BPC_WeaponHandler", unreal.ActorComponent)
var(wh, "StartingWeapons", "Actor Class Reference", "Weapons", "Weapons given on BeginPlay", container="Array")
var(wh, "Weapons", "Actor Object Reference", "Weapons", container="Array")
var(wh, "CurrentIndex", "Integer", "Weapons")
var(wh, "bTriggerHeld", "Boolean", "Weapons")
var(wh, "bIsReloading", "Boolean", "Weapons")
var(wh, "AttachSocket", "Name", "Weapons")
fn(wh, "AddWeapon", [("WeaponClass", "Actor Class Reference")], [("bAdded", "Boolean")])
fn(wh, "EquipIndex", [("Index", "Integer")])
fn(wh, "GetCurrentWeapon", [], [("Weapon", "/Game/Weapons/Blueprints/BP_WeaponBase Object Reference")], pure=True)
fn(wh, "GetWeaponPose", [], [("Pose", "Integer")], pure=True)
fn(wh, "StartFire", [])
fn(wh, "StopFire", [])
fn(wh, "FireOnce", [])
fn(wh, "Reload", [])
fn(wh, "FinishReload", [])
fn(wh, "AddAmmoToCurrent", [("Amount", "Integer")], [("bAdded", "Boolean")])
fn(wh, "GetAim", [], [("Start", "Vector"), ("Direction", "Vector")], pure=True)
out["BPC_WeaponHandler"] = compile_save(wh)

# ---------- interaction component
ic = ensure_bp(C, "BPC_Interaction", unreal.ActorComponent)
var(ic, "TraceDistance", "Float", "Interaction")
var(ic, "TraceRadius", "Float", "Interaction")
var(ic, "FocusedActor", "Actor Object Reference", "Interaction")
fn(ic, "UpdateFocus", [])
fn(ic, "TryInteract", [], [("bInteracted", "Boolean")])
out["BPC_Interaction"] = compile_save(ic)
Path("D:/Projects/UnrealProjects/UniProjects/Task0/Saved/endterm_out.json").write_text(json.dumps(out, indent=1))
