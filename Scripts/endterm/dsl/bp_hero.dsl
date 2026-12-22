(event `self.ReceiveBeginPlay`
  ; [0.2 0.6 0.3] React to death reported by the health component
  (add `/Game/Core/Components/BPC_Health.OnDied` (`self.Health`) (`|CreateDelegate` :!event `HandleDeath`))
  (`self.UpdateMovementSpeed`))

(event `EnhancedInput|/Game/Input/Actions/IA_Move`
  (params (ActionValue :type "Vector2D Structure") (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Move.IA_Move"))
  (:`Triggered`
    (`self.MoveInput` ActionValue)))

(event `EnhancedInput|/Game/Input/Actions/IA_Look`
  (params (ActionValue :type "Vector2D Structure") (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Look.IA_Look"))
  (:`Triggered`
    (`self.LookInput` ActionValue)))

(event `EnhancedInput|/Game/Input/Actions/IA_MouseLook`
  (params (ActionValue :type "Vector2D Structure") (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_MouseLook.IA_MouseLook"))
  (:`Triggered`
    (`self.LookInput` ActionValue)))

(event `EnhancedInput|/Game/Input/Actions/IA_Jump`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Jump.IA_Jump"))
  (:`Started`
    (`self.Jump`))
  (:`Completed`
    (`self.StopJumping`)))

(event `EnhancedInput|/Game/Input/Actions/IA_Sprint`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Sprint.IA_Sprint"))
  (:`Started`
    (set `self.bIsSprinting` true)
    (`self.UpdateMovementSpeed`))
  (:`Completed`
    (set `self.bIsSprinting` false)
    (`self.UpdateMovementSpeed`)))

(event `EnhancedInput|/Game/Input/Actions/IA_Aim`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Aim.IA_Aim"))
  (:`Started`
    (`self.SetAiming` true))
  (:`Completed`
    (`self.SetAiming` false)))

(event `EnhancedInput|/Game/Input/Actions/IA_Attack`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Attack.IA_Attack"))
  (:`Started`
    (`/Game/Core/Components/BPC_WeaponHandler.StartFire` (`self.WeaponHandler`)))
  (:`Completed`
    (`/Game/Core/Components/BPC_WeaponHandler.StopFire` (`self.WeaponHandler`))))

(event `EnhancedInput|/Game/Input/Actions/IA_Reload`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Reload.IA_Reload"))
  (:`Started`
    (`/Game/Core/Components/BPC_WeaponHandler.Reload` (`self.WeaponHandler`))))

(event `EnhancedInput|/Game/Input/Actions/IA_Interact`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Interact.IA_Interact"))
  (:`Started`
    (`/Game/Core/Components/BPC_Interaction.TryInteract` (`self.Interaction`))))

(event `EnhancedInput|/Game/Input/Actions/IA_SelectSlot`
  (params (ActionValue :type "Float (double-precision)") (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_SelectSlot.IA_SelectSlot"))
  (:`Started`
    (`/Game/Core/Components/BPC_Inventory.SelectSlot` (`self.Inventory`) (- (`KismetMathLibrary.Round` ActionValue) 1))))

(event `EnhancedInput|/Game/Input/Actions/IA_CycleSlot`
  (params (ActionValue :type "Float (double-precision)") (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_CycleSlot.IA_CycleSlot"))
  (:`Started`
    (`/Game/Core/Components/BPC_Inventory.CycleSlot` (`self.Inventory`) ActionValue)))

(event `EnhancedInput|/Game/Input/Actions/IA_Use`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Use.IA_Use"))
  (:`Started`
    (`/Game/Core/Components/BPC_Inventory.UseSelected` (`self.Inventory`))))

(event `EnhancedInput|/Game/Input/Actions/IA_Drop`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Drop.IA_Drop"))
  (:`Started`
    (`/Game/Core/Components/BPC_Inventory.DropSelected` (`self.Inventory`))))

(event `self.ReceiveAnyDamage`
  (params (Damage :type "Float (single-precision)") (DamageType :type "DamageType Object Reference") (InstigatedBy :type "Controller Object Reference") (DamageCauser :type "Actor Object Reference"))
  ; [0.8 0.2 0.2] Additive flinch; the health itself is handled by the Health component
  (if (and (not (`self.bIsDead`)) (> (`KismetArrayLibrary.Array_Length` (`self.HitReactMontages`)) 0))
    (`self.PlayAnimMontage` (`KismetArrayLibrary.Array_Random` (`self.HitReactMontages`)) 1.0 "None")))

(fn `MoveInput`
  ; [0.3 0.5 0.8] Move relative to the camera yaw
  (bind ControlYaw (`KismetMathLibrary.MakeRotator` 0.0 0.0 (.yaw (`self.GetControlRotation`))))
  (`self.AddMovementInput` (`KismetMathLibrary.GetRightVector` ControlYaw) (.x Axis) false)
  (`self.AddMovementInput` (`KismetMathLibrary.GetForwardVector` ControlYaw) (.y Axis) false))

(fn `LookInput`
  (`self.AddControllerYawInput` (.x Axis))
  (`self.AddControllerPitchInput` (.y Axis)))

(fn `SetAiming`
  ; [0.6 0.3 0.7] Aiming slows down and pulls the camera closer
  (set `self.bIsAiming` bAim)
  (set `SpringArmComponent.TargetArmLength` (`self.CameraBoom`) (select `bool` bAim :true (`self.AimArmLength`) :false (`self.DefaultArmLength`)))
  (`self.UpdateMovementSpeed`))

(fn `UpdateMovementSpeed`
  (bind Speed (select `bool` (`self.bIsAiming`) :true (`self.AimSpeed`) :false (select `bool` (`self.bIsSprinting`) :true (`self.SprintSpeed`) :false (`self.WalkSpeed`))))
  (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) Speed))

(fn `HandleDeath`
  ; [0.8 0.2 0.2] Ragdoll, stop input and tell the game mode
  (if (`self.bIsDead`)
    (return))
  (set `self.bIsDead` true)
  (`/Game/Core/Components/BPC_WeaponHandler.StopFire` (`self.WeaponHandler`))
  (`self.DisableInput` (`GameplayStatics.GetPlayerController` 0))
  (`PrimitiveComponent.SetCollisionEnabled` (`self.CapsuleComponent`) "NoCollision")
  (`PrimitiveComponent.SetCollisionProfileName` (`self.Mesh`) "Ragdoll" true)
  (`PrimitiveComponent.SetSimulatePhysics` (`self.Mesh`) true)
  (message `/Game/Core/Interfaces/BPI_GameFlow.ReportPlayerDied` (`GameplayStatics.GetGameMode`)))

(fn `GetWeaponPose`
  (if (not (`KismetSystemLibrary.IsValid` (`self.WeaponHandler`)))
    (return 0))
  (return (`/Game/Core/Components/BPC_WeaponHandler.GetWeaponPose` (`self.WeaponHandler`))))

(fn `ReceiveHealth`
  (return (`/Game/Core/Components/BPC_Health.Heal` (`self.Health`) Amount)))

(fn `ReceiveAmmo`
  (return (`/Game/Core/Components/BPC_WeaponHandler.AddAmmoToWeapons` (`self.WeaponHandler`) Amount)))

(event `self.ReceiveTick` :!delete)
(event `self.ReceiveActorBeginOverlap` :!delete)
