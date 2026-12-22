(event `self.ReceiveBeginPlay`
  ; [0.3 0.5 0.8] Weapons given without an inventory (enemies); the first one is equipped
  (for WeaponClass (`self.StartingWeapons`)
    (`self.AddWeapon` WeaponClass))
  (`self.EquipIndex` 0))

(fn `AddWeapon`
  ; [0.3 0.5 0.8] A weapon that was dropped earlier is still here with its ammo: just take it back
  (bind OwnedIndex (`self.FindWeapon` WeaponClass))
  (if (>= OwnedIndex 0)
    (set `/Game/Weapons/Blueprints/BP_WeaponBase.bCarried` (`KismetArrayLibrary.Array_Get` (`self.Weapons`) OwnedIndex) true)
    (return true))
  (bind (OwnerChar bIsChar) (cast `Character` (`self.GetOwner`) :!pure true))
  (if (not bIsChar)
    (return false))
  ; [0.5 0.5 0.5] Spawn, attach to the hand and keep hidden until equipped
  (bind NewWeapon (`|SpawnActorFromClass` WeaponClass (`Actor.GetTransform` OwnerChar) "AlwaysSpawn" "MultiplyWithRoot" OwnerChar OwnerChar))
  (`Actor.K2_AttachToComponent` NewWeapon (`Character.Mesh` OwnerChar) (`self.AttachSocket`) "SnapToTarget" "SnapToTarget" "KeepWorld" true)
  (`Actor.SetActorHiddenInGame` NewWeapon true)
  (`KismetArrayLibrary.Array_Add` (`self.Weapons`) NewWeapon)
  (return true))

(fn `FindWeapon`
  ; [0.5 0.5 0.5] Index of the weapon of this class, or -1
  (for (Owned WeaponIndex) (`self.Weapons`)
    (if (== (`GameplayStatics.GetObjectClass` Owned) WeaponClass)
      (return WeaponIndex)))
  (return -1))

(fn `EquipWeapon`
  (`self.EquipIndex` (`self.FindWeapon` WeaponClass)))

(fn `ReleaseWeapon`
  ; [0.8 0.5 0.2] The weapon was dropped: it can no longer be used or receive ammo until it is picked up again
  (bind OwnedIndex (`self.FindWeapon` WeaponClass))
  (if (< OwnedIndex 0)
    (return))
  (set `/Game/Weapons/Blueprints/BP_WeaponBase.bCarried` (`KismetArrayLibrary.Array_Get` (`self.Weapons`) OwnedIndex) false)
  (if (== OwnedIndex (`self.CurrentIndex`))
    (`self.Holster`)
    (`self.OnWeaponChanged` null)))

(fn `Holster`
  ; [0.3 0.7 0.3] Empty the hands; this also cancels a burst or a reload in progress
  (`self.StopFire`)
  (if (`self.bIsReloading`)
    (`KismetSystemLibrary.K2_ClearTimer` self "FinishReload")
    (set `self.bIsReloading` false)
    (bind (OwnerChar bIsChar) (cast `Character` (`self.GetOwner`) :!pure true))
    (if bIsChar
      (`Character.StopAnimMontage` OwnerChar null)))
  (if (`KismetSystemLibrary.IsValid` (`self.GetCurrentWeapon`))
    (`Actor.SetActorHiddenInGame` (`self.GetCurrentWeapon`) true)
    (`GameplayStatics.PlaySoundAtLocation` (`self.SwapSound`) (`Actor.K2_GetActorLocation` (`self.GetOwner`)) (struct) 0.7 1.0 0.0 null null null null))
  (set `self.CurrentIndex` -1))

(fn `BroadcastAmmo`
  (bind Current (`self.GetCurrentWeapon`))
  (`self.OnAmmoChanged` (`/Game/Weapons/Blueprints/BP_WeaponBase.AmmoInClip` Current) (`/Game/Weapons/Blueprints/BP_WeaponBase.ReserveAmmo` Current)))

(fn `EquipIndex`
  (if (or (== Index (`self.CurrentIndex`)) (not (`KismetArrayLibrary.Array_IsValidIndex` (`self.Weapons`) Index)))
    (return))
  (`self.Holster`)
  ; [0.3 0.5 0.8] Show the new weapon and tell the HUD
  (set `self.CurrentIndex` Index)
  (`Actor.SetActorHiddenInGame` (`self.GetCurrentWeapon`) false)
  (`self.OnWeaponChanged` (`self.GetCurrentWeapon`)))

(fn `GetCurrentWeapon`
  ; [0.5 0.5 0.5] None when the hands are empty
  (if (`KismetArrayLibrary.Array_IsValidIndex` (`self.Weapons`) (`self.CurrentIndex`))
    (return (`KismetArrayLibrary.Array_Get` (`self.Weapons`) (`self.CurrentIndex`))))
  (return null))

(fn `GetWeaponPose`
  (bind Current (`self.GetCurrentWeapon`))
  (if (`KismetSystemLibrary.IsValid` Current)
    (return (`/Game/Weapons/Blueprints/BP_WeaponBase.WeaponPose` Current)))
  (return 0))

(fn `StartFire`
  ; [0.8 0.2 0.2] One shot now; automatic weapons keep firing on a timer while the trigger is held
  (`self.FireOnce`)
  (bind Current (`self.GetCurrentWeapon`))
  (if (and (`KismetSystemLibrary.IsValid` Current) (`/Game/Weapons/Blueprints/BP_WeaponBase.bAutomatic` Current))
    (`KismetSystemLibrary.K2_SetTimer` self "FireOnce" (`/Game/Weapons/Blueprints/BP_WeaponBase.FireInterval` Current) true)))

(fn `StopFire`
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
    (`self.BroadcastAmmo`)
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
    (`self.BroadcastAmmo`)))

(fn `AddAmmoToWeapons`
  ; [0.3 0.7 0.3] The weapon in hand is refilled first, then any other gun that still has room
  (bind Current (`self.GetCurrentWeapon`))
  (if (`KismetSystemLibrary.IsValid` Current)
    (if (`/Game/Weapons/Blueprints/BP_WeaponBase.AddAmmo` Current Amount)
      (`self.BroadcastAmmo`)
      (return true)))
  (for Owned (`self.Weapons`)
    (if (`/Game/Weapons/Blueprints/BP_WeaponBase.bCarried` Owned)
      (if (`/Game/Weapons/Blueprints/BP_WeaponBase.AddAmmo` Owned Amount)
        (return true))))
  (return false))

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

