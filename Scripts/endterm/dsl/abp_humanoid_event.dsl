(event `self.BlueprintUpdateAnimation`
  ; [0.2 0.5 0.9] Read movement state from the owning pawn
  (bind Pawn (`AnimInstance.TryGetPawnOwner`))
  (if (`KismetSystemLibrary.IsValid` Pawn)
    (bind Vel (`Actor.GetVelocity` Pawn))
    (bind ActorRot (`Actor.K2_GetActorRotation` Pawn))
    (set `self.Speed` (`KismetMathLibrary.VSizeXY` Vel))
    (set `self.VelocityZ` (.z Vel))
    (set `self.Direction` (`KismetAnimationLibrary.CalculateDirection` Vel ActorRot))
    (set `self.bIsFalling` (`NavMovementComponent.IsFalling` (`Pawn.GetMovementComponent` Pawn)))
    ;; [0.6 0.3 0.8] Aim offset: control rotation relative to the body
    (bind AimDelta (`KismetMathLibrary.NormalizedDeltaRotator` (`Pawn.GetBaseAimRotation` Pawn) ActorRot))
    (set `self.AimPitch` (.pitch AimDelta))
    (set `self.AimYaw` (.yaw AimDelta))
    ;; [0.8 0.5 0.2] Weapon pose comes from the pawn's weapon component (0 when unarmed)
    (bind Handler (`Actor.GetComponentByClass` Pawn "/Game/Core/Components/BPC_WeaponHandler.BPC_WeaponHandler_C"))
    (if (`KismetSystemLibrary.IsValid` Handler)
      (set `self.WeaponPose` (`/Game/Core/Components/BPC_WeaponHandler.GetWeaponPose` Handler))
      ;; [0.8 0.5 0.2] The left hand lets go of the gun only while reloading
      (set `self.bLeftHandOnWeapon` (and (!= (`self.WeaponPose`) 0) (not (`/Game/Core/Components/BPC_WeaponHandler.bIsReloading` Handler))))
      (else
        (set `self.WeaponPose` 0)))))
