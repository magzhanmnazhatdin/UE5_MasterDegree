(fn `CanFire`
  ; [0.3 0.5 0.8] Fire-rate gate; ranged weapons also need a round in the clip
  (bind Ready (>= (- (`GameplayStatics.GetTimeSeconds`) (`self.LastFireTime`)) (`self.FireInterval`)))
  (if (`self.bIsMelee`)
    (return Ready))
  (return (and Ready (> (`self.AmmoInClip`) 0))))

(fn `Fire`
  (if (not (`self.CanFire`))
    (return false))
  (set `self.LastFireTime` (`GameplayStatics.GetTimeSeconds`))
  ; [0.8 0.5 0.2] Melee: damage is applied a moment later, when the swing connects
  (if (`self.bIsMelee`)
    (set `self.MeleeShooter` Shooter)
    (`KismetSystemLibrary.K2_SetTimer` self "ApplyMeleeDamage" (`self.MeleeHitDelay`) false)
    (return true))
  ; [0.8 0.2 0.2] Hitscan: trace static world + pawns only (triggers and pickups must not stop bullets)
  (set `self.AmmoInClip` (- (`self.AmmoInClip`) 1))
  (bind ShotDir (`KismetMathLibrary.RandomUnitVectorInConeInDegrees` AimDirection (`self.Spread`)))
  (bind TraceEnd (+ AimStart (* ShotDir (`self.Range`))))
  (bind (Hit bHit) (`KismetSystemLibrary.LineTraceSingleForObjects` AimStart TraceEnd (`|MakeArray` "ObjectTypeQuery1" "ObjectTypeQuery3" :!type "EObjectTypeQuery Enum") false (`|MakeArray` Shooter self :!type "Actor Object Reference") "None" true))
  (bind (_bh _io _t _d _loc ImpactPoint _n ImpactNormal _pm HitActor) (`GameplayStatics.BreakHitResult` Hit))
  (if bHit
    (`GameplayStatics.ApplyPointDamage` HitActor (`self.Damage`) ShotDir Hit (`Pawn.GetController` Shooter) self null)
    (`self.PlayShotEffects` ImpactPoint ImpactNormal true)
    (else
      (`self.PlayShotEffects` TraceEnd (0.0 0.0 1.0) false)))
  (return true))

(fn `ApplyMeleeDamage`
  ; [0.8 0.5 0.2] Everything in a sphere in front of the attacker takes damage once
  (bind Attacker (`self.MeleeShooter`))
  (if (not (`KismetSystemLibrary.IsValid` Attacker))
    (return))
  (bind Center (+ (`Actor.K2_GetActorLocation` Attacker) (* (`Actor.GetActorForwardVector` Attacker) 100.0)))
  (bind (Victims _any) (`KismetSystemLibrary.SphereOverlapActors` Center (`self.MeleeRadius`) (`|MakeArray` "ObjectTypeQuery3" "ObjectTypeQuery2" :!type "EObjectTypeQuery Enum") null (`|MakeArray` Attacker self :!type "Actor Object Reference")))
  (for Victim Victims
    (`GameplayStatics.ApplyDamage` Victim (`self.Damage`) (`Pawn.GetController` Attacker) self null))
  (if (`KismetSystemLibrary.IsValid` (`self.ImpactSound`))
    (`GameplayStatics.PlaySoundAtLocation` (`self.ImpactSound`) Center (struct) 1.0 1.0 0.0 null null null null)))

(fn `PlayShotEffects`
  ; [0.5 0.5 0.5] Muzzle flash, gun animation, sound and impact effect; every asset is optional
  (bind Muzzle (`self.GetMuzzleLocation`))
  (if (`KismetSystemLibrary.IsValid` (`self.WeaponFireAnim`))
    (`SkeletalMeshComponent.PlayAnimation` (`self.Mesh`) (`self.WeaponFireAnim`) false))
  (if (`KismetSystemLibrary.IsValid` (`self.FireSound`))
    (`GameplayStatics.PlaySoundAtLocation` (`self.FireSound`) Muzzle (struct) 1.0 1.0 0.0 null null null null))
  (if (`KismetSystemLibrary.IsValid` (`self.MuzzleFlash`))
    (`NiagaraFunctionLibrary.SpawnSystemAtLocation` (`self.MuzzleFlash`) Muzzle (`Actor.K2_GetActorRotation` self) (1.0 1.0 1.0) true true "None" true))
  (if (and bHit (`KismetSystemLibrary.IsValid` (`self.ImpactEffect`)))
    (`NiagaraFunctionLibrary.SpawnSystemAtLocation` (`self.ImpactEffect`) ImpactLocation (`KismetMathLibrary.MakeRotFromX` ImpactNormal) (1.0 1.0 1.0) true true "None" true))
  (if (and bHit (`KismetSystemLibrary.IsValid` (`self.ImpactSound`)))
    (`GameplayStatics.PlaySoundAtLocation` (`self.ImpactSound`) ImpactLocation (struct) 1.0 1.0 0.0 null null null null)))

(fn `Reload`
  ; [0.3 0.7 0.3] Move rounds from the reserve into the clip
  (if (`self.bIsMelee`)
    (return false))
  (bind Take (`KismetMathLibrary.Min` (- (`self.ClipSize`) (`self.AmmoInClip`)) (`self.ReserveAmmo`)))
  (if (<= Take 0)
    (return false))
  (set `self.AmmoInClip` (+ (`self.AmmoInClip`) Take))
  (set `self.ReserveAmmo` (- (`self.ReserveAmmo`) Take))
  (return true))

(fn `AddAmmo`
  (if (or (`self.bIsMelee`) (>= (`self.ReserveAmmo`) (`self.MaxReserveAmmo`)))
    (return false))
  (set `self.ReserveAmmo` (`KismetMathLibrary.Min` (+ (`self.ReserveAmmo`) Amount) (`self.MaxReserveAmmo`)))
  (return true))

(fn `GetMuzzleLocation`
  (if (`SceneComponent.DoesSocketExist` (`self.Mesh`) (`self.MuzzleSocket`))
    (return (`SceneComponent.GetSocketLocation` (`self.Mesh`) (`self.MuzzleSocket`))))
  (return (`Actor.K2_GetActorLocation` self)))

(event `self.ReceiveTick` :!delete)

(fn `UserConstructionScript`
  ; [0.5 0.5 0.5] Each weapon class only picks its meshes and grip offset; components stay in the base class
  (`SkinnedMeshComponent.SetSkinnedAssetAndUpdate` (`self.Mesh`) (`self.WeaponMesh`) true)
  (`StaticMeshComponent.SetStaticMesh` (`self.StaticMesh`) (`self.WeaponStaticMesh`))
  (`SceneComponent.K2_SetRelativeTransform` (`self.Root`) (`self.MeshOffset`) false false))
