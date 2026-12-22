"""Generates the AnimGraph DSL for ABP_Humanoid (written to the asset through the MCP DSL Write tool)."""
import json
from pathlib import Path

L = "/Game/Characters/Heroes/Mannequin/Animations/Locomotion"
AO = "/Game/Characters/Heroes/Mannequin/Animations/AimOffsets"
BS = "/Game/Characters/Shared/Animations"
WEAPONS = {"U": "Unarmed", "R": "Rifle", "P": "Pistol"}


def obj(path):
    return f'"{path}.{path.split("/")[-1]}"'


def by_weapon(prefix, clip, loop):
    lines = []
    for w, folder in WEAPONS.items():
        lines.append(f"    (bind {prefix}{w} (`SequencePlayer` :`Sequence` {obj(f'{L}/{folder}/MM_{folder}_{clip}')}"
                     f" :`bLoopAnimation` {'true' if loop else 'false'}))")
    lines.append(f"    (bind {prefix} (`BlendListByInt` :`BlendPose_0` {prefix}U :`BlendPose_1` {prefix}R :`BlendPose_2` {prefix}P"
                 f" :`BlendTime` [0.2 0.2 0.2] :`ActiveChildIndex` (`self.WeaponPose`)))")
    return "\n".join(lines)


def by_weapon_bs():
    lines = []
    for w, folder in WEAPONS.items():
        lines.append(f"    (bind Move{w} (`BlendSpacePlayer` :`BlendSpace` {obj(f'{BS}/BS_{folder}_Locomotion')}"
                     f" :`X` (`self.Direction`) :`Y` (`self.Speed`)))")
    lines.append("    (bind Move (`BlendListByInt` :`BlendPose_0` MoveU :`BlendPose_1` MoveR :`BlendPose_2` MoveP"
                 " :`BlendTime` [0.2 0.2 0.2] :`ActiveChildIndex` (`self.WeaponPose`)))")
    return "\n".join(lines)


ANIMGRAPH = f"""(animgraph `AnimGraph`
  (bind Loco (`StateMachine` :`Machine` `Locomotion`))
  (bind LocoSave (`SaveCachedPose` :`Pose` Loco :`CacheName` "Locomotion"))
  (bind LocoA (`UseCachedPose` :`Cache` "Locomotion"))
  (bind LocoB (`UseCachedPose` :`Cache` "Locomotion"))
  (bind UpperSlot (`Slot` :`Source` LocoB :`SlotName` "UpperBody"))
  (bind UpperBlend (`LayeredBoneBlend` :`BasePose` LocoA :`BlendPoses_0` UpperSlot :`BlendWeights` [1.0] :`LayerSetup` [(struct :`BranchFilters` [(struct :`BoneName` "spine_01" :`BlendDepth` 0)])] :`bMeshSpaceRotationBlend` true))
  (bind FireSlot (`Slot` :`Source` UpperBlend :`SlotName` "FullBodyAdditivePreAim"))
  (bind AimSave (`SaveCachedPose` :`Pose` FireSlot :`CacheName` "PreAim"))
  (bind PreAimU (`UseCachedPose` :`Cache` "PreAim"))
  (bind PreAimR (`UseCachedPose` :`Cache` "PreAim"))
  (bind PreAimP (`UseCachedPose` :`Cache` "PreAim"))
  (bind AimU (`RotationOffsetBlendSpace` :`BasePose` PreAimU :`BlendSpace` {obj(f'{AO}/AO_MM_Unarmed_Idle_Ready')} :`X` (`self.AimYaw`) :`Y` (`self.AimPitch`) :`Alpha` 0.5))
  (bind AimR (`RotationOffsetBlendSpace` :`BasePose` PreAimR :`BlendSpace` {obj(f'{AO}/AO_MM_Rifle_Idle_Hipfire')} :`X` (`self.AimYaw`) :`Y` (`self.AimPitch`) :`Alpha` 1.0))
  (bind AimP (`RotationOffsetBlendSpace` :`BasePose` PreAimP :`BlendSpace` {obj(f'{AO}/AO_MM_Pistol_Idle_ADS')} :`X` (`self.AimYaw`) :`Y` (`self.AimPitch`) :`Alpha` 1.0))
  (bind Aim (`BlendListByInt` :`BlendPose_0` AimU :`BlendPose_1` AimR :`BlendPose_2` AimP :`BlendTime` [0.2 0.2 0.2] :`ActiveChildIndex` (`self.WeaponPose`)))
  (bind AimCS (`LocalToComponentSpace` :`LocalPose` Aim))
  (bind GunBone (`CopyBone` :`ComponentPose` AimCS :`SourceBone` (struct :`BoneName` "hand_r") :`TargetBone` (struct :`BoneName` "ik_hand_gun") :`bCopyTranslation` true :`bCopyRotation` true :`ControlSpace` "BCS_ComponentSpace" :`Alpha` 1.0))
  (bind LeftHand (`TwoBoneIK` :`ComponentPose` GunBone :`IKBone` (struct :`BoneName` "hand_l") :`EffectorLocation` (0.0 0.0 0.0) :`EffectorTarget` (struct :`bUseSocket` false :`BoneReference` (struct :`BoneName` "ik_hand_l")) :`EffectorLocationSpace` "BCS_BoneSpace" :`bTakeRotationFromEffectorSpace` true :`JointTargetLocation` (0.0 0.0 0.0) :`JointTarget` (struct :`bUseSocket` false :`BoneReference` (struct :`BoneName` "lowerarm_l")) :`JointTargetLocationSpace` "BCS_BoneSpace" :`AlphaInputType` "Bool" :`bAlphaBoolEnabled` (`self.bLeftHandOnWeapon`) :`AlphaBoolBlend` (struct :`BlendInTime` 0.2 :`BlendOutTime` 0.1)))
  (bind AimLS (`ComponentToLocalSpace` :`ComponentPose` LeftHand))
  (bind HitSlot (`Slot` :`Source` AimLS :`SlotName` "AdditiveHitReact"))
  (bind FullSlot (`Slot` :`Source` HitSlot :`SlotName` "FullBody"))
  (bind Output (`Root` :`Result` FullSlot))
  (comment "Locomotion: state machine, cached so the layers can reuse it" Loco LocoSave LocoA LocoB)
  (comment "Upper body: reload and melee montages drive spine and arms only" UpperSlot UpperBlend)
  (comment "Fire recoil (additive) and aim offset per weapon pose: 0 unarmed, 1 rifle, 2 pistol" FireSlot AimSave PreAimU PreAimR PreAimP AimU AimR AimP Aim)
  (comment "Left hand IK: the gun bone follows the right hand, the left hand stays on the handguard" AimCS GunBone LeftHand AimLS)
  (comment "Hit reactions (additive) and full body actions on top" HitSlot FullSlot))"""

MACHINE = f"""(statemachine `Locomotion`
  (entry `Grounded`)
  (state `Grounded`
{by_weapon_bs()}
    (bind Out (`StateResult` :`Result` Move)))
  (state `JumpStart`
{by_weapon("Start", "Jump_Start", False)}
    (bind Out (`StateResult` :`Result` Start)))
  (state `Falling`
{by_weapon("Fall", "Jump_Fall_Loop", True)}
    (bind Out (`StateResult` :`Result` Fall)))
  (state `Land`
{by_weapon("Land", "Jump_Fall_Land", False)}
    (bind Out (`StateResult` :`Result` Land)))
  (transition `Grounded` `JumpStart` :`CrossfadeDuration` 0.1 :`PriorityOrder` 1 (rule (and (`self.bIsFalling`) (> (`self.VelocityZ`) 100.0))))
  (transition `Grounded` `Falling` :`CrossfadeDuration` 0.2 :`PriorityOrder` 2 (rule (`self.bIsFalling`)))
  (transition `JumpStart` `Land` :`CrossfadeDuration` 0.1 :`PriorityOrder` 1 (rule (not (`self.bIsFalling`))))
  (transition `JumpStart` `Falling` :`CrossfadeDuration` 0.2 :`PriorityOrder` 2 (rule (< (`TransitionGetter|TimeRemainingRatio@StartU`) 0.15)))
  (transition `Falling` `Land` :`CrossfadeDuration` 0.1 (rule (not (`self.bIsFalling`))))
  (transition `Land` `Falling` :`CrossfadeDuration` 0.2 :`PriorityOrder` 1 (rule (`self.bIsFalling`)))
  (transition `Land` `Grounded` :`CrossfadeDuration` 0.25 :`PriorityOrder` 2 (rule (or (> (`self.Speed`) 150.0) (< (`TransitionGetter|TimeRemainingRatio@LandU`) 0.3)))))"""

doc = ANIMGRAPH + "\n" + MACHINE + "\n"
here = Path(__file__).parent
(here / "abp_humanoid_anim.dsl").write_text(doc, encoding="utf-8")
print(len(doc))
