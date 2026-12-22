(event `self.ReceiveBeginPlay`
  ; [0.3 0.5 0.8] Give the owner its starting weapons; the first one is equipped
  (for WeaponClass (`self.StartingWeapons`)
    (`self.AddWeapon` WeaponClass))
  (if (> (`KismetArrayLibrary.Array_Length` (`self.Weapons`)) 0)
    (`self.EquipIndex` 0)))

(fn `AddWeapon`
  ; [0.3 0.5 0.8] A weapon of a class already carried only refills its ammo
  (for Owned (`self.Weapons`)
    (if (== (`GameplayStatics.GetObjectClass` Owned) WeaponClass)
      (return (`/Game/Weapons/Blueprints/BP_WeaponBase.AddAmmo` Owned (`/Game/Weapons/Blueprints/BP_WeaponBase.ClipSize` Owned)))))
  (bind (OwnerChar bIsChar) (cast `Character` (`self.GetOwner`) :!pure true))
  (if (not bIsChar)
    (return false))
  ; [0.5 0.5 0.5] Spawn, attach to the hand bone and keep hidden until equipped
  (bind NewWeapon (`|SpawnActorFromClass` WeaponClass (`Actor.GetTransform` OwnerChar) "AlwaysSpawn" "MultiplyWithRoot" OwnerChar OwnerChar))
  (`Actor.K2_AttachToComponent` NewWeapon (`Character.Mesh` OwnerChar) (`self.AttachSocket`) "SnapToTarget" "SnapToTarget" "KeepWorld" true)
  (`Actor.SetActorHiddenInGame` NewWeapon true)
  (`KismetArrayLibrary.Array_Add` (`self.Weapons`) NewWeapon)
  (`self.EquipIndex` (- (`KismetArrayLibrary.Array_Length` (`self.Weapons`)) 1))
  (return true))

(fn `EquipIndex`
  (if (or (< Index 0) (>= Index (`KismetArrayLibrary.Array_Length` (`self.Weapons`))))
    (return))
  (`self.StopFire`)
  ; [0.3 0.7 0.3] Changing weapon cancels a reload in progress
  (if (`self.bIsReloading`)
    (`KismetSystemLibrary.K2_ClearTimer` self "FinishReload")
    (bind (OwnerChar bIsChar) (cast `Character` (`self.GetOwner`) :!pure true))
    (if bIsChar
      (`Character.StopAnimMontage` OwnerChar null)))
  (bind Old (`self.GetCurrentWeapon`))
  (if (`KismetSystemLibrary.IsValid` Old)
    (`Actor.SetActorHiddenInGame` Old true))
  (set `self.CurrentIndex` Index)
  (set `self.bIsReloading` false)
  (bind NewWeapon (`self.GetCurrentWeapon`))
  (`Actor.SetActorHiddenInGame` NewWeapon false)
  (if (and (`KismetSystemLibrary.IsValid` Old) (`KismetSystemLibrary.IsValid` (`self.SwapSound`)))
    (`GameplayStatics.PlaySoundAtLocation` (`self.SwapSound`) (`Actor.K2_GetActorLocation` (`self.GetOwner`)) (struct) 0.7 1.0 0.0 null null null null))
  (`self.OnWeaponChanged` NewWeapon)
  (`self.OnAmmoChanged` (`/Game/Weapons/Blueprints/BP_WeaponBase.AmmoInClip` NewWeapon) (`/Game/Weapons/Blueprints/BP_WeaponBase.ReserveAmmo` NewWeapon)))

(fn `GetCurrentWeapon`
  (if (and (>= (`self.CurrentIndex`) 0) (< (`self.CurrentIndex`) (`KismetArrayLibrary.Array_Length` (`self.Weapons`))))
    (return (`KismetArrayLibrary.Array_Get` (`self.Weapons`) (`self.CurrentIndex`))))
  (return null))

(fn `GetWeaponPose`
  (bind Current (`self.GetCurrentWeapon`))
  (if (`KismetSystemLibrary.IsValid` Current)
    (return (`/Game/Weapons/Blueprints/BP_WeaponBase.WeaponPose` Current)))
  (return 0))

(fn `StartFire`
  ; [0.8 0.2 0.2] One shot now; automatic weapons keep firing on a timer while the trigger is held
  (set `self.bTriggerHeld` true)
  (`self.FireOnce`)
  (bind Current (`self.GetCurrentWeapon`))
  (if (and (`KismetSystemLibrary.IsValid` Current) (`/Game/Weapons/Blueprints/BP_WeaponBase.bAutomatic` Current))
    (`KismetSystemLibrary.K2_SetTimer` self "FireOnce" (`/Game/Weapons/Blueprints/BP_WeaponBase.FireInterval` Current) true)))

(fn `StopFire`
  (set `self.bTriggerHeld` false)
  (`KismetSystemLibrary.K2_ClearTimer` self "FireOnce"))

(fn `FireOnce`
  (bind Current (`self.GetCurrentWeapon`))
  (if (or (not (`KismetSystemLibrary.IsValid` Current)) (`self.bIsReloading`))
    (return))
  (bind (OwnerChar bIsChar) (cast `Character` (`self.GetOwner`) :!pure true))
  (if (not bIsChar)
    (return))
  (bind (AimStart AimDir) (`self.GetAim`))
  (bind bFired (`/Game/Weapons/Blueprints/BP_WeaponBase.Fire` Current OwnerChar AimStart AimDir))
  (if bFired
    (`Character.PlayAnimMontage` OwnerChar (`/Game/Weapons/Blueprints/BP_WeaponBase.CharacterFireMontage` Current) 1.0 "None")
    (`self.OnAmmoChanged` (`/Game/Weapons/Blueprints/BP_WeaponBase.AmmoInClip` Current) (`/Game/Weapons/Blueprints/BP_WeaponBase.ReserveAmmo` Current))
    (else
      ; [0.3 0.7 0.3] Empty clip: reload automatically when there is reserve ammo
      (if (and (not (`/Game/Weapons/Blueprints/BP_WeaponBase.bIsMelee` Current)) (<= (`/Game/Weapons/Blueprints/BP_WeaponBase.AmmoInClip` Current) 0))
        (`self.Reload`)))))

(fn `Reload`
  (bind Current (`self.GetCurrentWeapon`))
  (if (or (not (`KismetSystemLibrary.IsValid` Current)) (`self.bIsReloading`))
    (return))
  (if (or (`/Game/Weapons/Blueprints/BP_WeaponBase.bIsMelee` Current) (<= (`/Game/Weapons/Blueprints/BP_WeaponBase.ReserveAmmo` Current) 0) (>= (`/Game/Weapons/Blueprints/BP_WeaponBase.AmmoInClip` Current) (`/Game/Weapons/Blueprints/BP_WeaponBase.ClipSize` Current)))
    (return))
  (bind (OwnerChar bIsChar) (cast `Character` (`self.GetOwner`) :!pure true))
  (if (not bIsChar)
    (return))
  (set `self.bIsReloading` true)
  (bind Duration (`Character.PlayAnimMontage` OwnerChar (`/Game/Weapons/Blueprints/BP_WeaponBase.CharacterReloadMontage` Current) 1.0 "None"))
  (`KismetSystemLibrary.K2_SetTimer` self "FinishReload" (`KismetMathLibrary.FMax` Duration 0.8) false))

(fn `FinishReload`
  (bind Current (`self.GetCurrentWeapon`))
  (set `self.bIsReloading` false)
  (if (`KismetSystemLibrary.IsValid` Current)
    (`/Game/Weapons/Blueprints/BP_WeaponBase.Reload` Current)
    (`self.OnAmmoChanged` (`/Game/Weapons/Blueprints/BP_WeaponBase.AmmoInClip` Current) (`/Game/Weapons/Blueprints/BP_WeaponBase.ReserveAmmo` Current))))

(fn `AddAmmoToWeapons`
  ; [0.3 0.7 0.3] The weapon in hand is refilled first, then any other gun that still has room
  (bind Current (`self.GetCurrentWeapon`))
  (if (`KismetSystemLibrary.IsValid` Current)
    (if (`/Game/Weapons/Blueprints/BP_WeaponBase.AddAmmo` Current Amount)
      (`self.OnAmmoChanged` (`/Game/Weapons/Blueprints/BP_WeaponBase.AmmoInClip` Current) (`/Game/Weapons/Blueprints/BP_WeaponBase.ReserveAmmo` Current))
      (return true)))
  (for Owned (`self.Weapons`)
    (if (`/Game/Weapons/Blueprints/BP_WeaponBase.AddAmmo` Owned Amount)
      (return true)))
  (return false))

(fn `EquipSlot`
  ; [0.3 0.5 0.8] Keys 1-3: each weapon has a fixed slot, whatever order it was found in
  (for Owned (`self.Weapons`)
    (if (and (== (`/Game/Weapons/Blueprints/BP_WeaponBase.SlotNumber` Owned) SlotNumber) (!= Owned (`self.GetCurrentWeapon`)))
      (`self.EquipIndex` (`KismetArrayLibrary.Array_Find` (`self.Weapons`) Owned))
      (return))))

(fn `CycleWeapon`
  ; [0.3 0.5 0.8] Mouse wheel: next or previous carried weapon, wrapping around
  (bind Count (`KismetArrayLibrary.Array_Length` (`self.Weapons`)))
  (if (< Count 2)
    (return))
  (`self.EquipIndex` (`KismetMathLibrary.Percent_IntInt` (+ (`self.CurrentIndex`) Count (select `bool` (> Direction 0.0) :true 1 :false -1)) Count)))

(fn `GetAim`
  ; [0.6 0.3 0.7] Players aim from the camera, AI from its eyes along the control rotation
  (bind (OwnerPawn bIsPawn) (cast `Pawn` (`self.GetOwner`) :!pure true))
  (if (and bIsPawn (`Pawn.IsPlayerControlled` OwnerPawn))
    (bind Cam (`GameplayStatics.GetPlayerCameraManager` 0))
    (bind CamLoc (`PlayerCameraManager.GetCameraLocation` Cam))
    (bind Fwd (`KismetMathLibrary.GetForwardVector` (`PlayerCameraManager.GetCameraRotation` Cam)))
    ; start level with the player, so nothing between the camera and the hero stops the bullet
    (return (+ CamLoc (* Fwd (`KismetMathLibrary.Dot_VectorVector` (- (`Actor.K2_GetActorLocation` OwnerPawn) CamLoc) Fwd))) Fwd))
  (bind (EyeLoc EyeRot) (`Actor.GetActorEyesViewPoint` OwnerPawn))
  (return EyeLoc (`KismetMathLibrary.GetForwardVector` EyeRot)))

(event `self.ReceiveTick` :!delete)

(fn `SetStartingWeapon`
  (params (WeaponClass :type "/Game/Weapons/Blueprints/BP_WeaponBase Class Reference"))
  ; [0.5 0.5 0.5] Replace the starting loadout with a single weapon (used by enemy types)
  (`KismetArrayLibrary.Array_Clear` (`self.StartingWeapons`))
  (`KismetArrayLibrary.Array_Add` (`self.StartingWeapons`) WeaponClass))

